# Page: Overview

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

# Page: Architecture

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

# Page: Communication Flow

# Communication Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/lib/debug/index.ts](src/agent/lib/debug/index.ts)
- [src/agent/lib/debug/trace.ts](src/agent/lib/debug/trace.ts)
- [src/io_frida.c](src/io_frida.c)

</details>



This document explains how commands and data flow between radare2, the r2frida IO plugin, and the Frida agent. It focuses on the communication mechanisms that enable remote debugging and analysis of processes using r2frida.

## Overview

r2frida establishes a communication bridge between radare2 and target processes through a two-part system:

1. An IO plugin (`io_frida.c`) that interfaces with radare2
2. A Frida agent (TypeScript/JavaScript) that runs within the target process

These components communicate through a structured messaging system, allowing commands issued in radare2 to be executed in the context of the target process and results to be returned back to radare2.

Sources: [src/io_frida.c:1-1054](), [src/agent/index.ts:1-40]()

## Architecture

The following diagram illustrates the high-level architecture of the r2frida communication system:

```mermaid
flowchart LR
    subgraph "radare2"
        r2["radare2 CLI"]
    end
    
    subgraph "r2frida IO Plugin"
        iop["io_frida.c"]
        system["__system()"]
        perform["perform_request()"]
        onMessage["on_message()"]
    end
    
    subgraph "Frida Agent"
        agent["index.ts"]
        onStanza["onStanza()"]
        requestHandlers["requestHandlers"]
        cmdHandlers["commandHandlers"]
    end
    
    subgraph "Target Process"
        memory["Process Memory"]
        code["Code Execution"]
    end
    
    r2 --"command (:cmd)"--> system
    system --"builds request"--> perform
    perform --"JSON message"--> agent
    agent --"processes message"--> onStanza
    onStanza --"dispatches to"--> requestHandlers
    requestHandlers --"may invoke"--> cmdHandlers
    cmdHandlers --"interacts with"--> memory
    cmdHandlers --"interacts with"--> code
    memory --"data"--> cmdHandlers
    code --"results"--> cmdHandlers
    cmdHandlers --"results"--> requestHandlers
    requestHandlers --"response message"--> onStanza
    onStanza --"JSON response"--> onMessage
    onMessage --"processed result"--> r2
```

Sources: [src/io_frida.c:80-95](), [src/io_frida.c:1428-1499](), [src/agent/index.ts:507-540]()

## Message Format

r2frida uses JSON-based messages for communication between the IO plugin and the agent. Each message has a specific structure:

```mermaid
classDiagram
    class Request {
        type: String
        payload: Object
    }
    
    class CommandRequest {
        type: "perform"
        payload: {
            command: String
        }
    }
    
    class EvaluateRequest {
        type: "evaluate"
        payload: {
            code: String
        }
    }
    
    class ReadRequest {
        type: "read"
        payload: {
            offset: String
            count: Number
        }
    }
    
    class WriteRequest {
        type: "write"
        payload: {
            offset: String
        }
    }
    
    class Response {
        type: "reply"
        payload: {
            value?: String
            error?: String
        }
    }
    
    Request <|-- CommandRequest
    Request <|-- EvaluateRequest
    Request <|-- ReadRequest
    Request <|-- WriteRequest
```

Sources: [src/io_frida.c:1411-1419](), [src/io_frida.c:1432-1437]()

## Command Execution Flow

The following sequence diagram shows how a command is processed from radare2 to the target process and back:

```mermaid
sequenceDiagram
    participant User
    participant r2 as radare2
    participant system as __system()
    participant perform as perform_request()
    participant agent as Frida Agent
    participant target as Target Process
    
    User->>r2: Enters command (:cmd args)
    r2->>system: Passes command
    system->>perform: Builds JSON request
    Note over perform: {<br>  "type": "perform",<br>  "payload": {<br>    "command": "cmd args"<br>  }<br>}
    perform->>agent: Sends request via frida_script_post()
    agent->>agent: onStanza() processes request
    agent->>agent: Dispatches to requestHandlers["perform"]
    agent->>agent: Executes command via commandHandlers
    agent->>target: Interacts with target as needed
    target->>agent: Returns data/results
    agent->>perform: Sends response
    Note over agent,perform: {<br>  "type": "reply",<br>  "payload": {<br>    "value": "result data"<br>  }<br>}
    perform->>system: Returns processed result
    system->>r2: Formats and displays result
    r2->>User: Shows output
```

Sources: [src/io_frida.c:447-705](), [src/agent/index.ts:384-439](), [src/agent/index.ts:507-540]()

## IO Plugin Request Handling

When a user issues a command in radare2 with the `:` prefix (e.g., `:i` for information), the command is processed by the IO plugin's `__system` function, which delegates to `__system_continuation`. This function determines how to handle different types of commands:

1. **Standard commands**: Converted to "perform" requests
2. **JavaScript evaluation**: Converted to "evaluate" requests
3. **Memory operations**: Handled through specialized read/write requests
4. **Special commands**: Some commands are handled directly in the IO plugin

```mermaid
flowchart TD
    start["__system()"] --> continuation["__system_continuation()"]
    
    continuation --> commandCheck{"Command type?"}
    
    commandCheck -->|"Javascript (.)" | eval["evaluate JS code"]
    commandCheck -->|"Standard command" | perform["perform command"]
    commandCheck -->|"Special command (dc, dkr, etc.)" | special["handle in C code"]
    
    eval --> buildEval["build_request('evaluate')"]
    perform --> buildPerform["build_request('perform')"]
    
    buildEval --> request["perform_request()"]
    buildPerform --> request
    special --> result["return result to r2"]
    
    request --> wait["wait for reply"]
    wait --> process["process reply"]
    process --> result
```

Sources: [src/io_frida.c:1050-1053](), [src/io_frida.c:447-705](), [src/io_frida.c:1428-1499]()

## Agent Request Handling

The Frida agent receives requests through the `onStanza` function, which dispatches them to the appropriate handler based on the request type:

```mermaid
flowchart TD
    start["onStanza()"] --> check{"Request type?"}
    
    check -->|"perform" | perform["requestHandlers.perform()"]
    check -->|"evaluate" | eval["requestHandlers.evaluate()"]
    check -->|"read" | read["requestHandlers.read()"]
    check -->|"write" | write["requestHandlers.write()"]
    check -->|"state" | state["requestHandlers.state()"]
    check -->|"safeio/unsafeio" | safeio["requestHandlers.safeio()/unsafeio()"]
    
    perform --> parseCommand["Parse command from 'command' field"]
    parseCommand --> findHandler["Find handler in commandHandlers"]
    findHandler --> executeHandler["Execute command handler"]
    
    eval --> evalCode["Evaluate JavaScript code"]
    read --> readMemory["Read target process memory"]
    write --> writeMemory["Write to target process memory"]
    state --> updateState["Update agent state"]
    safeio --> configIO["Configure IO safety"]
    
    executeHandler --> formatResult["Format result"]
    evalCode --> formatResult
    readMemory --> formatResult
    writeMemory --> formatResult
    updateState --> formatResult
    configIO --> formatResult
    
    formatResult --> sendReply["Send reply back to IO plugin"]
```

Sources: [src/agent/index.ts:507-540](), [src/agent/index.ts:314-326](), [src/agent/index.ts:384-439]()

## Command Handlers

The agent contains an extensive set of command handlers that implement the functionality exposed by r2frida. These handlers are stored in the `commandHandlers` object:

```mermaid
flowchart TD
    commandHandlers["commandHandlers{} Object"]
    
    commandHandlers --> debug["Debug Commands (dt, db, dc, dr, etc.)"]
    commandHandlers --> info["Information Commands (i, ii, il, is, etc.)"]
    commandHandlers --> memory["Memory Commands (dm, dma, etc.)"]
    commandHandlers --> search["Search Commands (/, /x, /z, etc.)"]
    commandHandlers --> fs["File System Commands (ls, cat, etc.)"]
    commandHandlers --> trace["Trace Commands (dt, dtr, etc.)"]
    commandHandlers --> interceptor["Interceptor Commands (di, dif, etc.)"]
    commandHandlers --> config["Configuration Commands (e)"]
    commandHandlers --> eval["Evaluation Commands (eval)"]
    
    debug --> breakpoints["Breakpoint Management"]
    debug --> registers["Register Access"]
    debug --> threads["Thread Management"]
    
    info --> process["Process Information"]
    info --> modules["Module Information"]
    info --> symbols["Symbol Information"]
    
    memory --> list["Memory Map Listing"]
    memory --> alloc["Memory Allocation"]
    memory --> protect["Memory Protection"]
    
    search --> string["String Search"]
    search --> hex["Hex Pattern Search"]
    search --> value["Value Search"]
```

Sources: [src/agent/index.ts:52-293]()

## Data Flow for Memory Operations

Memory operations (read/write) follow a specialized path in the communication flow:

```mermaid
sequenceDiagram
    participant r2 as radare2
    participant io as IO Plugin
    participant agent as Frida Agent
    participant mem as Target Memory
    
    r2->>io: Read/write request
    io->>io: __read()/__write()
    io->>io: build_request("read"/"write")
    io->>agent: perform_request() with offset and count/data
    agent->>agent: io.read()/io.write()
    agent->>mem: Memory.readByteArray()/Memory.writeByteArray()
    mem->>agent: Returns data (for read)
    agent->>io: Send response with data or success indicator
    io->>r2: Return data or status
```

Sources: [src/io_frida.c:337-369](), [src/io_frida.c:423-441]()

## Message Synchronization

The IO plugin uses mutex locks and condition variables to synchronize the communication with the Frida agent:

```mermaid
flowchart TD
    start["perform_request()"] --> lock["g_mutex_lock(&rf->lock)"]
    lock --> checkCmd["exec_pending_cmd_if_needed()"]
    checkCmd --> waitLoop{"rf->detached or\nrf->received_reply?"}
    waitLoop -->|"No"| wait["g_cond_wait(&rf->cond, &rf->lock)"]
    wait --> checkCmd
    waitLoop -->|"Yes"| checkReply{"rf->received_reply?"}
    checkReply -->|"Yes"| getReply["Get reply from rf->reply_stanza"]
    checkReply -->|"No"| handleDetach["Handle detach reason"]
    getReply --> unlock["g_mutex_unlock(&rf->lock)"]
    handleDetach --> returnNull["Return NULL"]
    unlock --> checkError{"reply has error?"}
    checkError -->|"Yes"| logError["Log error and return NULL"]
    checkError -->|"No"| returnReply["Return reply object"]
    
    returnNull --> end["End"]
    logError --> end
    returnReply --> end
```

Sources: [src/io_frida.c:1428-1499]()

## Error Handling

r2frida implements error handling at several levels:

1. **IO Plugin**: Checks for errors in Frida API calls and response messages
2. **Agent**: Implements exception handling and error reporting
3. **Communication**: Reports errors from the agent back to the IO plugin

```mermaid
flowchart TD
    error1["IO Plugin Error"] -->|"g_error_free()"| logC["Log error in C"]
    error2["Agent Exception"] -->|"try/catch"| logJS["Log error in JavaScript"]
    logJS --> formatErr["Format error message"]
    formatErr --> sendErrMsg["Send error message to IO plugin"]
    sendErrMsg --> displayErr["Display error in r2"]
```

Sources: [src/io_frida.c:1484-1489](), [src/agent/index.ts:529-531](), [src/agent/index.ts:589-620]()

## Initialization Sequence

The communication flow begins with the initialization of the IO plugin and the injection of the Frida agent into the target process:

```mermaid
sequenceDiagram
    participant r2 as radare2
    participant io as IO Plugin
    participant frida as Frida Core
    participant target as Target Process
    participant agent as Frida Agent
    
    r2->>io: __open() with frida:// URI
    io->>io: Parse URI
    io->>frida: frida_init()
    io->>frida: Create FridaDeviceManager
    io->>frida: Resolve target process
    io->>frida: Attach to or spawn process
    frida->>target: Attach/spawn
    io->>frida: Create FridaSession
    io->>io: Prepare agent code
    io->>frida: Create script with agent code
    frida->>target: Inject agent
    io->>frida: Connect signal handlers
    io->>frida: Load script
    agent->>io: Ready to receive commands
    io->>r2: Return RIODesc
```

Sources: [src/io_frida.c:729-1004]()

## Special Cases

### 1. Breakpoints and Debugging

When using breakpoints, the communication flow includes special handling for continuing execution:

```mermaid
sequenceDiagram
    participant r2 as radare2
    participant io as IO Plugin
    participant agent as Frida Agent
    participant target as Target Process
    
    r2->>io: :db <address> (set breakpoint)
    io->>agent: Send "perform" with "db <address>"
    agent->>target: Interceptor.attach() at address
    target-->>agent: Hit breakpoint
    agent->>io: Send breakpoint hit notification
    io->>r2: Notify breakpoint hit
    r2->>io: :dc (continue)
    io->>agent: Send "breakpoint-action" with "resume"
    agent->>target: Continue execution
```

Sources: [src/io_frida.c:160-181](), [src/agent/lib/debug/trace.ts:16-21](), [src/agent/lib/debug/breakpoints.ts]()

### 2. Evaluating JavaScript

r2frida allows executing arbitrary JavaScript in the context of the agent:

```mermaid
sequenceDiagram
    participant r2 as radare2
    participant io as IO Plugin
    participant agent as Frida Agent
    
    r2->>io: :. code.js (load and run script)
    io->>io: Read script content
    io->>agent: Send "evaluate" request
    agent->>agent: eval() the script code
    agent->>io: Send back results
    io->>r2: Display results
```

Sources: [src/io_frida.c:578-649](), [src/agent/index.ts:441-473]()

## Connection and Disconnection

The communication cycle concludes when r2frida disconnects from the target process:

```mermaid
sequenceDiagram
    participant r2 as radare2
    participant io as IO Plugin
    participant agent as Frida Agent
    participant target as Target Process
    
    r2->>io: Close request
    io->>io: __close()
    io->>io: Mark as detached
    io->>io: Resume target if suspended
    io->>io: Signal condition variable
    io->>io: Clean up resources
    agent->>agent: (Eventually garbage collected)
    io->>r2: Return success
```

Sources: [src/io_frida.c:321-335]()

## Conclusion

The communication flow in r2frida enables seamless interaction between radare2 and target processes through a structured messaging system. The IO plugin translates radare2 commands into JSON messages that are sent to the Frida agent, which executes them in the context of the target process and returns the results. This architecture provides a powerful and flexible framework for dynamic analysis and debugging of applications using radare2.

---

# Page: IO Plugin

# IO Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/io_frida.c](src/io_frida.c)

</details>



The IO Plugin is the core bridge component of r2frida that connects radare2 with the Frida dynamic instrumentation toolkit. It implements radare2's IO interface to allow transparent interaction with processes via Frida, enabling memory reading/writing, command execution, and device management. This page documents the internal structure and functionality of the IO plugin.

For information about the Agent System that runs inside the target process, see [Agent System](#4).

## Overview

The r2frida IO plugin enables radare2 to use Frida's capabilities by implementing the radare2 IO interface. When a user references a `frida://` URI, radare2 loads this plugin which then handles communication with Frida's API, manages device connections, and injects the agent script into target processes.

```mermaid
graph TB
    subgraph "radare2"
        r2core["RCore"]
        r2io["RIO"]
    end
    
    subgraph "r2frida IO Plugin"
        io_frida["r_io_plugin_frida"]
        uri_handler["URI Handler"]
        frida_comm["Frida Communication"]
        mem_ops["Memory Operations"]
        cmd_system["Command System"]
    end
    
    subgraph "Frida"
        device_manager["FridaDeviceManager"]
        session["FridaSession"]
        script["FridaScript"]
    end
    
    subgraph "Target"
        process["Target Process"]
        agent["Frida Agent"]
    end
    
    r2core --> r2io
    r2io --> io_frida
    
    io_frida --> uri_handler
    io_frida --> frida_comm
    io_frida --> mem_ops
    io_frida --> cmd_system
    
    frida_comm --> device_manager
    device_manager --> session
    session --> script
    script --> agent
    agent --> process
```

Sources: [src/io_frida.c:2042-2079]()

## Plugin Registration

The IO plugin registers itself with radare2 using the standard plugin interface. It defines callback functions for opening, reading, writing, and closing files, as well as a command execution interface.

```mermaid
graph LR
    subgraph "Plugin Registration"
        plugin["r_io_plugin_frida"]
        meta["Plugin Metadata"]
        callbacks["IO Callbacks"]
    end
    
    plugin --> meta
    plugin --> callbacks
    
    meta --> name["name: 'frida'"]
    meta --> desc["desc: 'io plugin for Frida'"]
    meta --> uri["uris: 'frida://'"]
    
    callbacks --> open["__open()"]
    callbacks --> close["__close()"]
    callbacks --> read["__read()"]
    callbacks --> write["__write()"]
    callbacks --> check["__check()"]
    callbacks --> system["__system()"]
    callbacks --> lseek["__lseek()"]
```

Sources: [src/io_frida.c:2042-2079](), [src/io_frida.c:729-1012](), [src/io_frida.c:297-299](), [src/io_frida.c:321-335](), [src/io_frida.c:337-369](), [src/io_frida.c:423-441]()

## Key Data Structures

### RIOFrida

The `RIOFrida` structure maintains the state of the plugin, including references to Frida objects, communication channels, and synchronization primitives.

```
RIOFrida
├── FridaDevice *device         # Connected Frida device
├── FridaSession *session       # Frida session with target process
├── FridaScript *script         # Injected agent script
├── GCancellable *cancellable   # Cancellation token
├── guint pid                   # Target process ID
├── GMutex lock                 # Synchronization lock
├── GCond cond                  # Condition variable for signaling
├── bool suspended              # Process suspension state
├── RCore *r2core               # Reference to radare2 core
├── RFPendingCmd *pending_cmd   # Pending command to execute
└── RIO *io                     # Reference to radare2 IO
```

Sources: [src/io_frida.c:16-58]()

### R2FridaLaunchOptions

This structure stores information about how to connect to a target process:

```
R2FridaLaunchOptions
├── char *device_id             # Device identifier
├── char *process_specifier     # Process name or identifier
├── guint pid                   # Process ID
├── bool pid_valid              # Whether PID is valid
├── bool spawn                  # Whether to spawn a new process
└── bool run                    # Whether to run process after spawn
```

Sources: [src/io_frida.c:22-29]()

## URI Scheme and Connection

The IO plugin implements a rich URI scheme for connecting to processes via Frida. The URI format is:

```
frida://[action]/[link]/[device]/[target]
```

Where:
- `action`: attach, spawn, launch, list, apps
- `link`: local, usb, remote
- `device`: device identifier or host:port
- `target`: process ID, application name, or path to executable

The plugin parses this URI to determine how to connect to the target process.

Sources: [src/io_frida.c:99-131](), [src/io_frida.c:1056-1101](), [src/io_frida.c:1276-1343]()

## Connection Process

The connection process begins when radare2 calls the `__open` function with a `frida://` URI. The plugin then:

1. Parses the URI to determine connection parameters
2. Initializes Frida and creates a device manager
3. Resolves the target device and process
4. Attaches to the process or spawns a new one
5. Creates a Frida session and injects the agent script
6. Sets up signal handlers for communication

```mermaid
sequenceDiagram
    participant r2 as "radare2"
    participant plugin as "r_io_plugin_frida"
    participant frida as "Frida API"
    participant device as "Frida Device"
    participant process as "Target Process"
    
    r2->>plugin: __open("frida://...")
    plugin->>plugin: Parse URI
    plugin->>frida: frida_init()
    plugin->>frida: frida_device_manager_new()
    plugin->>plugin: resolve_target()
    plugin->>plugin: resolve_device()
    
    alt spawn new process
        plugin->>device: frida_device_spawn_sync()
    else attach to existing
        plugin->>device: frida_device_attach_sync()
    end
    
    plugin->>process: frida_session_create_script_sync()
    plugin->>process: frida_script_load_sync()
    plugin->>plugin: Setup message handlers
    plugin->>r2: Return RIODesc
```

Sources: [src/io_frida.c:729-1012](), [src/io_frida.c:1276-1343](), [src/io_frida.c:1345-1359](), [src/io_frida.c:1361-1409]()

## Memory Operations

The IO plugin implements memory reading and writing by forwarding requests to the Frida agent running in the target process.

### Reading Memory

When radare2 requests to read memory, the plugin:

1. Builds a "read" request with offset and count parameters
2. Sends the request to the agent via the Frida script
3. Waits for a response and extracts the data
4. Returns the data to radare2

Sources: [src/io_frida.c:337-369]()

### Writing Memory

Similarly, for writing memory:

1. Builds a "write" request with offset parameter
2. Attaches the data to write
3. Sends the request to the agent
4. Returns the number of bytes written

Sources: [src/io_frida.c:423-441]()

## Command Execution

The plugin implements the `__system` function to execute commands in the target process. Commands are forwarded to the agent script, which processes them and returns results.

```mermaid
graph TB
    subgraph "Command Execution"
        system["__system()"]
        system_continuation["__system_continuation()"]
        perform_request["perform_request()"]
        on_message["on_message()"]
    end
    
    system --> system_continuation
    system_continuation --> perform_request
    perform_request --> script["FridaScript.post()"]
    script --> agent["Agent Command Handler"]
    agent --> on_message
    on_message --> rf_sb["rf->sb (result buffer)"]
```

Special command types:
- Commands starting with `.` for script loading
- Commands starting with `j` for Java interaction
- Commands starting with `:` for internal operations

Sources: [src/io_frida.c:1050-1053](), [src/io_frida.c:447-705](), [src/io_frida.c:1428-1499]()

## Communication Protocol

The plugin communicates with the Frida agent using a JSON-based protocol. Messages are exchanged via the Frida script API and include:

1. **Requests**: JSON objects with type and payload
2. **Responses**: JSON objects with results or error information
3. **Events**: Notifications from the agent to the plugin

```mermaid
sequenceDiagram
    participant plugin as "IO Plugin"
    participant script as "Frida Script"
    participant agent as "Agent"
    
    plugin->>script: build_request() + json_to_string()
    script->>agent: frida_script_post()
    
    agent-->>script: Message via on_message()
    script-->>plugin: Parse JSON response
    
    alt normal response
        plugin->>plugin: Extract value/data
    else error
        plugin->>plugin: Log error
    end
```

Sources: [src/io_frida.c:1411-1426](), [src/io_frida.c:1428-1499](), [src/io_frida.c:1712-1751]()

## Device and Process Management

The plugin includes functionality to:

1. List available devices (local, USB, remote)
2. List processes on a device
3. List applications on a device (especially useful for mobile)
4. Resolve process names and IDs

These capabilities are exposed through the URI scheme and provide a way for users to discover available targets.

```mermaid
graph TB
    subgraph "Device Management"
        device_manager["FridaDeviceManager"]
        resolve_device["resolve_device()"]
        get_device_manager["get_device_manager()"]
    end
    
    subgraph "Process Management"
        resolve_process["resolve_process()"]
        dumpProcesses["dumpProcesses()"]
        dumpApplications["dumpApplications()"]
    end
    
    device_manager --> get_device_manager
    get_device_manager --> resolve_device
    resolve_device --> resolve_process
    resolve_process --> dumpProcesses
    resolve_process --> dumpApplications
```

Sources: [src/io_frida.c:1014-1048](), [src/io_frida.c:1753-1781](), [src/io_frida.c:1902-1935](), [src/io_frida.c:1866-1900]()

## Event Handling

The plugin sets up signal handlers to receive events from the Frida agent:

- `on_message`: Processes messages from the agent
- `on_detached`: Handles session termination
- `on_breakpoint_event`: Processes debugging breakpoints
- `on_cmd`: Handles command execution requests from the agent

Sources: [src/io_frida.c:1712-1751](), [src/io_frida.c:1557-1575](), [src/io_frida.c:1577-1589](), [src/io_frida.c:1591-1601]()

## Integration with radare2

The plugin integrates with radare2 by:

1. Implementing the radare2 IO plugin interface
2. Providing command autocompletions
3. Loading r2frida scripts
4. Executing r2 commands via the `COREBIND` macro

This ensures a seamless experience for users who are familiar with radare2 commands.

Sources: [src/io_frida.c:2042-2079](), [src/io_frida.c:894-972]()

## Summary

The IO plugin is the crucial bridge component that enables radare2 to utilize Frida's capabilities. It manages the connection to target processes, implements memory operations, and provides a command execution interface. Understanding this component is essential for anyone working with or extending r2frida.

---

# Page: URI Scheme

# URI Scheme

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.mk.acr](config.mk.acr)
- [r2frida.1](r2frida.1)
- [r2frida.png](r2frida.png)
- [src/io_frida.c](src/io_frida.c)

</details>



The r2frida URI scheme defines how radare2 connects to processes through the Frida instrumentation toolkit. It specifies the connection method, device, and target process in a structured format that r2frida parses to establish the appropriate connection. This page documents the URI format and its components, as well as how to use it effectively.

## Format Overview

The general format of r2frida URIs follows this pattern:

```
frida://[action]/[link]/[device]/[target]
```

Where:
- `action` - What operation to perform (attach, spawn, etc.)
- `link` - How to connect (local, USB, remote)
- `device` - Which device to target
- `target` - Which process to instrument

Not all components are required in every case, as r2frida supports various shorter URI formats for common use cases.

Sources: [src/io_frida.c:99-131]()

## URI Components

### Actions

The action component defines the operation r2frida should perform:

| Action | Description |
|--------|-------------|
| `list` | List processes in the specified device |
| `apps` | List applications in the specified device |
| `attach` | Attach to an existing process |
| `spawn` | Create a new process but pause it before execution |
| `launch` | Create a new process and let it run immediately |

If no action is specified, r2frida defaults to `attach` if the target is a numeric PID, or `spawn` if it's a process name or path.

Sources: [src/io_frida.c:1073-1090](), [src/io_frida.c:1124-1169]()

### Links

The link component specifies how r2frida should connect to the target:

| Link | Description |
|------|-------------|
| `local` | Connect to a process on the local machine |
| `usb` | Connect to a process on a USB-connected device (iOS/Android) |
| `remote` | Connect to a remote frida-server at specified host:port |

When omitted, `local` is assumed.

Sources: [src/io_frida.c:1091-1101](), [src/io_frida.c:1189-1211]()

### Device

The device component identifies which device to connect to:

- For `local` link: empty or not used
- For `usb` link: device ID or empty (first USB device)
- For `remote` link: host:port of the frida-server (e.g., `10.0.0.3:9999`)

The device can also be overridden using environment variables (`FRIDA_DEVICE` or `FRIDA_HOST`).

Sources: [src/io_frida.c:1014-1027](), [src/io_frida.c:1202-1212]()

### Target

The target component specifies which process to connect to:

- PID number (e.g., `12345`) - attaches to a specific process ID
- Process name (e.g., `rax2`) - attaches to the first process with this name
- Path to executable (e.g., `/bin/ls`) - spawns this executable
- Bundle ID (for mobile apps) - launches or attaches to the app

For spawn/launch actions with a path, you can include arguments: `frida://"/bin/ls -al"`

Sources: [src/io_frida.c:1103-1118](), [src/io_frida.c:1143-1169]()

## URI Parsing Flow

```mermaid
flowchart TD
    subgraph "URI Parsing Process"
        uri["frida://[action]/[link]/[device]/[target]"]
        check["__check()"]
        resolve["resolve_target()"]
        parse1["parse_action()"]
        parse2["parse_link()"]
        resolve1["resolve1() - 1 component"]
        resolve2["resolve2() - 2 components"]
        resolve3["resolve3() - 3 components"]
        resolve4["resolve4() - 4 components"]
        resolveDevice["resolve_device()"]
        resolveProcess["resolve_process()"]
        createSession["Create Session"]
        
        uri --> check
        check --> resolve
        resolve --> |"Split by /"| countComponents
        
        countComponents{{"Component Count"}}
        
        countComponents --> |"1"| resolve1
        countComponents --> |"2"| resolve2
        countComponents --> |"3"| resolve3
        countComponents --> |"4"| resolve4
        
        resolve2 --> parse1
        resolve3 --> parse1
        resolve4 --> parse1
        
        resolve3 --> parse2
        resolve4 --> parse2
        
        resolve1 --> resolveDevice
        resolve2 --> resolveDevice
        resolve3 --> resolveDevice
        resolve4 --> resolveDevice
        
        resolveDevice --> resolveProcess
        resolveProcess --> createSession
    end
```

Sources: [src/io_frida.c:70-72](), [src/io_frida.c:1103-1211](), [src/io_frida.c:729-1005]()

## Environment Variables

Several environment variables can modify how r2frida interprets and handles URIs:

| Variable | Purpose |
|----------|---------|
| `FRIDA_DEVICE` | Override the device specified in the URI |
| `FRIDA_HOST` | Override the host:port for remote connections |
| `R2FRIDA_DEBUG_URI` | Enable debugging of URI parsing (set to 1) |

Sources: [src/io_frida.c:139-141](), [src/io_frida.c:1014-1027]()

## URI Component Relationships

```mermaid
graph TD
    subgraph "R2Frida URI Structure"
        uri["frida://[action]/[link]/[device]/[target]"]
        
        subgraph "Actions"
            attach["attach"]
            spawn["spawn"]
            launch["launch"]
            list["list"]
            apps["apps"]
        end
        
        subgraph "Links"
            local["local"]
            usb["usb"]
            remote["remote host:port"]
        end
        
        subgraph "Devices"
            empty["'' (default)"]
            deviceId["device-id"]
            hostPort["host:port"]
        end
        
        subgraph "Targets"
            pid["pid"]
            appName["app-name"]
            processName["process-name"]
            path["program-path"]
        end
        
        uri --> attach
        uri --> spawn
        uri --> launch
        uri --> list
        uri --> apps
        
        uri --> local
        uri --> usb
        uri --> remote
        
        uri --> empty
        uri --> deviceId
        uri --> hostPort
        
        uri --> pid
        uri --> appName
        uri --> processName
        uri --> path
    end
```

Sources: [src/io_frida.c:99-131](), [README.md:103-125]()

## Common Use Cases and Examples

### Local Process Interaction

```
frida://0                        # Attach to frida-helper process (for testing)
frida:///usr/local/bin/rax2      # Spawn a program using its absolute path
frida://rax2                     # Spawn a program found in PATH
frida://spawn/rax2               # Explicitly spawn a program
frida://attach/1234              # Attach to process with PID 1234
```

### Mobile Device Interaction

```
frida://list/usb//               # List processes in the first USB device
frida://apps/usb//               # List applications in the first USB device
frida://attach/usb//12345        # Attach to process with PID 12345 on USB device
frida://spawn/usb//com.example.app  # Spawn an app on the USB device
frida://launch/usb//Weather      # Launch the Weather app on USB device
```

### Remote Interaction

```
frida://attach/remote/10.0.0.3:9999/558  # Attach to PID 558 on remote frida-server
```

Sources: [README.md:112-125](), [src/io_frida.c:99-131]()

## Implementation Details

The URI parsing logic is primarily implemented in the following C functions:

- `__check`: Verifies if a pathname starts with "frida://"
- `resolve_target`: Main function that processes the URI and calls the appropriate resolver
- `resolve1`, `resolve2`, `resolve3`, `resolve4`: Handle URIs with 1, 2, 3, or 4 components respectively
- `parse_action`: Converts action string to R2FridaAction enum
- `parse_link`: Converts link string to R2FridaLink enum

When a valid URI is provided, r2frida:
1. Parses the URI components
2. Creates a session with the target
3. Injects the Frida agent into the target process
4. Establishes communication between radare2 and the agent

Sources: [src/io_frida.c:297-299](), [src/io_frida.c:69-83](), [src/io_frida.c:1073-1211]()

## Related Pages

For information about how memory operations are handled once connected, see [Memory Operations](#3.2).

For details about the IO Plugin architecture that implements the URI scheme, see [IO Plugin](#3).

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/io.ts](src/agent/io.ts)
- [src/agent/lib/darwin/swift.ts](src/agent/lib/darwin/swift.ts)
- [src/agent/lib/debug/memory.ts](src/agent/lib/debug/memory.ts)
- [src/agent/lib/disasm.ts](src/agent/lib/disasm.ts)
- [src/agent/lib/info/lookup.ts](src/agent/lib/info/lookup.ts)
- [src/io_frida.c](src/io_frida.c)

</details>



This page documents how r2frida handles memory operations between radare2 and the target process. Memory operations include reading from and writing to the target process memory, seeking within the memory space, and managing memory allocations and protections. For information about information gathering from memory, see [Information Gathering](#4.4).

## Overview

r2frida's memory operations are implemented at two levels:

1. **IO Plugin Level** - The C code in the r2frida plugin that interfaces with radare2's IO system
2. **Agent Level** - The JavaScript/TypeScript code that runs inside the target process via Frida

These components work together to provide memory access capabilities necessary for analysis and debugging.

```mermaid
flowchart TD
    r2["radare2"] --> iof["r2frida IO Plugin"]
    iof --> agent["Frida Agent"]
    agent --> memory["Target Process Memory"]
    
    subgraph "Memory Operations"
        read["__read()"]
        write["__write()"]
        seek["__lseek()"]
    end

    iof --- read
    iof --- write
    iof --- seek
    
    subgraph "Agent Memory Operations"
        aread["read()"]
        awrite["write()"]
        ranges["Memory Ranges"]
        alloc["Memory Allocation"]
    end
    
    agent --- aread
    agent --- awrite
    agent --- ranges
    agent --- alloc
```

Sources: [src/io_frida.c:337-441](), [src/agent/io.ts:14-119]()

## IO Plugin Memory Operations

The r2frida IO plugin implements the standard radare2 IO interface functions for memory operations:

### Memory Reading

The `__read` function in the IO plugin is responsible for reading memory from the target process:

```mermaid
sequenceDiagram
    participant r2 as "radare2"
    participant iop as "IO Plugin"
    participant agent as "Frida Agent"
    participant proc as "Target Process"
    
    r2->>iop: __read(fd, buf, count)
    iop->>iop: build_request("read")
    iop->>agent: perform_request()
    agent->>agent: read()
    agent->>proc: Memory.readByteArray()
    proc-->>agent: byte array data
    agent-->>iop: data response
    iop-->>r2: bytes copied to buf
```

Sources: [src/io_frida.c:337-369](), [src/agent/io.ts:14-78]()

When radare2 requests to read memory, the plugin creates a "read" request with the offset and count parameters, then sends it to the agent via `perform_request()`. The agent handles the actual memory access through Frida's Memory API and returns the data back to the plugin, which then copies it to the provided buffer.

The plugin's read implementation also supports a 'fast' parameter, though it's currently always set to false:

```c
// Excerpt from src/io_frida.c
json_builder_set_member_name (builder, "fast");
json_builder_add_boolean_value (builder, false);
```

### Memory Writing

Writing to memory follows a similar pattern to reading:

```mermaid
sequenceDiagram
    participant r2 as "radare2"
    participant iop as "IO Plugin"
    participant agent as "Frida Agent"
    participant proc as "Target Process"
    
    r2->>iop: __write(fd, buf, count)
    iop->>iop: build_request("write")
    iop->>agent: perform_request()
    agent->>agent: write()
    agent->>proc: Memory.writeByteArray() or Memory.patchCode()
    proc-->>agent: operation result
    agent-->>iop: result response
    iop-->>r2: count of bytes written
```

Sources: [src/io_frida.c:423-441](), [src/agent/io.ts:99-119]()

The `__write` function builds a "write" request with the offset and data, then sends it to the agent. The agent decides whether to use `Memory.writeByteArray()` or `Memory.patchCode()` based on whether the target address is in executable memory and whether code patching is enabled.

### Memory Seeking

Memory seeking is handled by the `__lseek` function, which updates the IO offset based on the whence parameter:

```c
static ut64 __lseek(RIO* io, RIODesc *fd, ut64 offset, int whence) {
    R_LOG_DEBUG ("lseek %d @ 0x%08"PFMT64x, whence, offset);
    switch (whence) {
    case SEEK_SET:
        io->off = offset;
        break;
    case SEEK_CUR:
        io->off += (int)offset;
        break;
    case SEEK_END:
        io->off = UT64_MAX;
        break;
    }
    return io->off;
}
```

Sources: [src/io_frida.c:407-421]()

## Agent Memory Operations

The Frida agent implements more sophisticated memory operations that are used by the IO plugin.

### Memory Reading in the Agent

The agent's `read` function in `io.ts` implements several strategies for reading memory:

1. **Hooked Reading**: Allows for custom read implementations via `r2frida.hookedRead`
2. **Volatile Reading**: For reading volatile memory if configured
3. **Safe IO Reading**: A more cautious approach that verifies memory ranges before reading
4. **Direct Reading**: Attempts to read directly using `readByteArray`
5. **Range-Based Reading**: Falls back to checking memory range information first if direct reading fails

```mermaid
flowchart TD
    start["read(offset, count)"] --> hook{"Is hookedRead defined?"}
    hook -->|Yes| hookRead["Call hookedRead"]
    hook -->|No| vol{"Is io.volatile enabled?"}
    
    vol -->|Yes| vread["Use readVolatile"]
    vol -->|No| safe{"Is io.safe enabled?"}
    
    safe -->|Yes| crange["Check cached ranges"]
    safe -->|No| direct["Direct readByteArray"]
    
    crange --> inrange{"Address in valid range?"}
    inrange -->|Yes| safeRead["Read within valid range"]
    inrange -->|No| empty["Return empty array"]
    
    direct --> success{"Success?"}
    success -->|Yes| retData["Return data"]
    success -->|No| fallback["Try with getRangeByAddress"]
```

Sources: [src/agent/io.ts:14-78]()

The agent maintains a cache of memory ranges to improve performance when using safe IO mode:

```typescript
let cachedRanges: PointerPair[] = [];

// ...

if (cachedRanges.length === 0) {
    const foo = (map: RangeDetails) : PointerPair => [map.base, map.base.add(map.size)];
    cachedRanges = Process.enumerateRanges('').map(foo);
}
```

### Memory Writing in the Agent

The agent's `write` function handles writing to memory with special consideration for writing to executable memory:

```typescript
export function write(params: R2FIOWriteParameters, data: any) {
    const ptroff = ptr(params.offset);
    if (typeof r2frida.hookedWrite === 'function') {
        return r2frida.hookedWrite(ptroff, data);
    }
    if (config.getBoolean('patch.code') && isExecutable(ptroff)) {
        if (typeof Memory.patchCode === 'function') {
            Memory.patchCode(ptroff, 1, function (p: NativePointer) {
                p.writeByteArray(data);
            });
        } else {
            ptroff.writeByteArray(data);
        }
    } else {
        if (!isWriteable(ptroff)) {
            console.error(`ERROR: The page at ${ptroff} is not writeable. Run ':dmp ${ptroff} 4096 rwx' to fix that error.`);
        }
        ptroff.writeByteArray(data);
    }
    return [{}, null];
}
```

Sources: [src/agent/io.ts:99-119]()

When writing to executable memory with `patch.code` enabled, the agent uses `Memory.patchCode()`, which handles any necessary cache flushing to ensure the code changes take effect. For non-executable memory, it checks if the memory is writable and issues a warning if it's not, suggesting how to change the memory protection.

## Memory Range Operations

The agent provides several commands for listing and manipulating memory ranges of the target process.

### Memory Range Listing

Memory range operations are implemented in `memory.ts` and include:

| Command | Function | Description |
|---------|----------|-------------|
| `:dm` | `listMemoryRanges()` | List all memory ranges |
| `:dmr` | `listMemoryRangesR2()` | List memory ranges in r2 command format |
| `:dmh` | `listMemoryRangesHere()` | List memory ranges at current offset |
| `:dmm` | `listMemoryMaps()` | List memory-mapped files |
| `:dmmr` | `listMemoryMapsR2()` | List memory-mapped files in r2 format |
| `:dmal` | `listAllocs()` | List memory allocations made by r2frida |

Sources: [src/agent/lib/debug/memory.ts:8-196]()

These functions use Frida's `Process.enumerateRanges()` API to get information about memory ranges and their properties such as base address, size, and protection.

### Memory Protection

The agent allows changing memory protection flags:

```typescript
export async function changeMemoryProtection(args: string[]): Promise<string> {
    const [addr, size, protection] = args;
    if (args.length !== 3 || protection.length > 3) {
        return 'Usage: :dmp [address] [size] [rwx]';
    }
    const address = getPtr(addr);
    const mapsize = await expr.numEval(size);
    Memory.protect(address, mapsize.toUInt32(), protection);
    return '';
}
```

Sources: [src/agent/lib/debug/memory.ts:36-45]()

This allows changing a memory region to be readable, writable, and/or executable, which is important for patching code or writing to protected memory.

## Memory Allocation

The agent provides several commands for allocating memory in the target process:

| Command | Function | Description |
|---------|----------|-------------|
| `:dma [size]` | `allocSize()` | Allocate memory of specified size |
| `:dmas [string]` | `allocString()` | Allocate and initialize memory with a string |
| `:dmaw [string]` | `allocWstring()` | Allocate and initialize memory with a wide string |
| `:dmad [addr] [size]` | `allocDup()` | Duplicate memory region |
| `:dma-` | `removeAlloc()` | Remove allocations |

Sources: [src/agent/lib/debug/memory.ts:144-207]()

The agent maintains a map of allocations to prevent them from being garbage collected:

```typescript
const allocPool: Map<string, NativePointer> = new Map<string, NativePointer>();
```

When an allocation is made, it's stored in this map with the pointer address as the key:

```typescript
function _addAlloc(allocPtr: NativePointer): string {
    const key = allocPtr.toString();
    if (!allocPtr.isNull()) {
        allocPool.set(key, allocPtr);
    }
    return key;
}
```

## Safe IO Mode

r2frida includes a "Safe IO" mode that provides additional protection against memory access errors that could crash the target process. This mode can be enabled or disabled:

```mermaid
flowchart TD
    req["request_safe_io()"] --> build["build_request()"]
    build -->|"safeio" or "unsafeio"| req2["perform_request()"]
    req2 --> agent["Agent processes request"]
    agent --> set["Sets io.safe config"]
```

Sources: [src/io_frida.c:213-221](), [src/agent/io.ts:32-52]()

Safe IO mode is often required when analyzing mobile applications on platforms like iOS, where memory constraints are stricter. When enabled, every memory read operation first checks if the address is within a valid memory range.

The IO plugin can automatically enable Safe IO mode based on the device characteristics:

```c
static bool user_wants_safe_io(FridaDevice *device) {
    bool SAFE_IO_required = false;
#if 0
    /* Requesting safe_io on iOS15 until https://github.com/frida/frida-gum/commit/72c5c84a424e40336489ee0624e46a7ff31807b8 */
    GError *error = NULL;
    GHashTable * params;
    GVariant * os;
    gchar * version;
    params = frida_device_query_system_parameters_sync (device, NULL, &error);
    if (!error) {
        os = g_hash_table_lookup (params, "os");
        g_variant_lookup (os, "version", "s", &version);
        g_hash_table_unref (params);
        SAFE_IO_required = r_str_startswith(version, "15") || r_str_startswith(version, "16");
        g_free (version);
    }
#endif
    return r_sys_getenv_asbool ("R2FRIDA_SAFE_IO") || SAFE_IO_required;
}
```

Sources: [src/io_frida.c:301-319]()

This feature can be controlled via the `R2FRIDA_SAFE_IO` environment variable.

## Conclusion

Memory operations are a critical part of r2frida, enabling radare2 to interact with the memory of the target process. These operations are implemented at both the plugin and agent levels, with the plugin providing the interface to radare2 and the agent performing the actual memory access through Frida's APIs.

The system provides several safety features, such as Safe IO mode, to prevent crashes when accessing invalid memory addresses, and special handling for writing to executable memory to ensure code patches take effect properly.

Understanding these memory operations is essential for effective debugging and analysis with r2frida, as they form the foundation for many higher-level features such as disassembly, patching, and data analysis.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/lib/debug/index.ts](src/agent/lib/debug/index.ts)
- [src/agent/lib/debug/trace.ts](src/agent/lib/debug/trace.ts)

</details>



The Agent System is the component that runs inside the target process after being injected by Frida. It serves as the execution environment for commands issued through radare2, providing a bridge between the r2 interface and the target process's memory and execution environment.

For information about how the agent communicates with the IO plugin, see [Communication Flow](#2.1).

## Architecture

The Agent System is implemented in TypeScript and compiled to JavaScript using frida-compile. The main entry point is `src/agent/index.ts`, which serves as the central coordination point for commands, requests, and messaging between r2 and the target process.

```mermaid
graph TD
    subgraph "Agent System Architecture"
        AgentIndex["index.ts - Main Entry"]
        CommandSystem["Command System"]
        RequestHandlers["Request Handlers"]
        LogSystem["Logging System"]
        ConfigSystem["Configuration"]
        
        AgentIndex --> CommandSystem
        AgentIndex --> RequestHandlers
        AgentIndex --> LogSystem
        AgentIndex --> ConfigSystem
        
        CommandSystem --> DebugModule["debug/ - Debugging"]
        CommandSystem --> MemoryModule["memory.ts - Memory Ops"]
        CommandSystem --> InfoModule["info/ - System Info"]
        CommandSystem --> FSModule["fs.ts - FileSystem"]
        CommandSystem --> SearchModule["search.ts - Memory Searching"]
        CommandSystem --> PlatformModules["Platform-specific"]
        
        PlatformModules --> DarwinModule["darwin/ - iOS/macOS"]
        PlatformModules --> AndroidModule["java/ - Android"]
        PlatformModules --> SwiftModule["swift.ts - Swift Support"]
    end
```

Sources:
- [src/agent/index.ts]()
- [package.json]()

## Initialization Process

When injected into a target process, the agent performs these initialization steps:

1. Sets up the global `r2frida` object with utility functions and state
2. Initializes platform-specific components (e.g., Foundation on Darwin)
3. Registers command handlers (the most extensive collection of functionality)
4. Registers request handlers for IO operations
5. Sets up exception handling to prevent agent crashes
6. Starts listening for messages from the r2frida plugin

```mermaid
sequenceDiagram
    participant Plugin as io_frida Plugin
    participant Agent as Agent System
    participant Platform as Platform-specific
    
    Plugin->>Agent: Inject agent code
    Agent->>Agent: Setup global r2frida object
    
    alt Darwin platform
        Agent->>Platform: Initialize Foundation
    end
    
    Agent->>Agent: Register command handlers
    Agent->>Agent: Register request handlers
    Agent->>Agent: Setup exception handling
    Agent->>Agent: Start message receiver
    Agent->>Plugin: Ready
```

Sources:
- [src/agent/index.ts:311-313]() - Platform initialization
- [src/agent/index.ts:52-293]() - Command handlers
- [src/agent/index.ts:314-326]() - Request handlers
- [src/agent/index.ts:589-620]() - Exception handling
- [src/agent/index.ts:622]() - Message receiver

## Command System

The command system is the primary interface between r2 and the agent. Commands in r2frida typically start with a colon (`:`) followed by the command name and arguments. The agent processes these commands and returns the results to r2.

The command handlers are defined in the `commandHandlers` object, which maps command names to their implementation functions. This is an extensive collection with over 200 commands.

```mermaid
graph LR
    subgraph "Command Processing Flow"
        Command["r2 Command"] --> Parser["Command Parser"]
        Parser --> Dispatch["Handler Lookup"]
        Dispatch --> Handler["Command Handler"]
        Handler --> Formatting["Response Formatter"]
        Formatting --> Output["Output to r2"]
    end
```

Command handlers are organized by functionality:

| Category | Prefix | Examples | Purpose |
|----------|--------|----------|---------|
| Debug | `d` | `db`, `dr`, `dt` | Breakpoints, registers, tracing |
| Memory | `dm` | `dm`, `dma`, `dmp` | Memory maps, allocation, protection |
| Information | `i` | `il`, `is`, `iE` | Libraries, symbols, exports |
| File System | - | `ls`, `cat`, `pwd` | File operations |
| Search | `/` | `/`, `/x`, `/w` | Memory searching |
| Evaluation | - | `eval`, `?` | Code evaluation, calculations |
| Classes | `ic` | `ic`, `icm` | Class and method information |

Sources:
- [src/agent/index.ts:52-293]() - Command handlers
- [src/agent/index.ts:384-439]() - Command processing

## Request Handling

The agent handles various types of requests from the IO plugin through the `requestHandlers` object:

```typescript
const requestHandlers = {
    safeio: () => { config.set("io.safe", true); },
    unsafeio: () => { config.set("io.safe", false); },
    read: io.read,
    write: io.write,
    state: state,
    perform: perform,
    evaluate: evaluate,
};
```

These handlers support the core operations needed by radare2, such as:
- Reading and writing memory
- Executing commands
- Evaluating JavaScript code
- Managing agent state

Requests are processed by the `onStanza` function, which dispatches them to the appropriate handler.

Sources:
- [src/agent/index.ts:314-326]() - Request handlers
- [src/agent/index.ts:507-540]() - Message handling

## Debug and Trace System

The debug and trace system is one of the most powerful features of the Agent System. It provides capabilities for setting breakpoints, tracing function calls, inspecting registers, and monitoring execution.

```mermaid
graph TD
    subgraph "Debug and Trace Components"
        BP["breakpoints.ts - Breakpoints"]
        Trace["trace.ts - Function Tracing"]
        Memory["memory.ts - Memory Operations"]
        Interceptor["interceptor.ts - Function Interception"]
        Stalker["stalker.ts - Execution Tracing"]
        System["system.ts - System Commands"]
        
        BP --> Breakpoints["Breakpoints (db)"]
        BP --> Watchpoints["Watchpoints (dbw)"]
        BP --> Commands["Breakpoint Commands (dbc)"]
        
        Trace --> FunctionTrace["Function Tracing (dt)"]
        Trace --> FormatTrace["Format Tracing (dtf)"]
        Trace --> RegisterTrace["Register Tracing (dtr)"]
        Trace --> ModuleTrace["Module Tracing (dtm)"]
        Trace --> ThreadTrace["Thread Tracing (dtt)"]
        
        Interceptor --> FunctionReplacement["Function Replacement (di)"]
        Interceptor --> ReturnModification["Return Value Modification (dif)"]
    end
```

### Breakpoint System

The breakpoint system allows setting breakpoints at specific addresses. When a breakpoint is hit, the agent can execute custom commands or log information. Breakpoints are implemented using Frida's `Interceptor.attach()` API.

Example commands:
- `db [addr]` - Set a breakpoint
- `dbw [addr] [size] [r|w|rw]` - Set a watchpoint
- `dbc [addr] [cmd]` - Set a command to run when breakpoint is hit

### Tracing System

The tracing system monitors function calls, including arguments and return values. It supports various output formats and can track:

- Function entries/exits
- Arguments/return values
- Register states
- Module loading/unloading
- Thread creation/termination

Example commands:
- `dt [addr]` - Trace function calls
- `dtf [addr] [fmt]` - Trace with format string
- `dtr [addr] [reg...]` - Trace registers
- `dtm` - Trace module loading/unloading
- `dtt` - Trace thread creation/termination

Sources:
- [src/agent/lib/debug/index.ts]()
- [src/agent/lib/debug/trace.ts]()
- [src/agent/lib/debug/breakpoints.ts]()

## Memory Operations

The Agent System provides extensive memory operations, including:

- Listing memory regions (`dm`, `dmm`)
- Changing memory protection (`dmp`)
- Allocating memory (`dma`)
- Dumping memory contents (`px`, `x`)
- Searching memory (`/`, `/x`, `/w`)

These operations use Frida's memory-related APIs to safely access the target process's memory.

Example commands:
- `dm` - List memory ranges
- `dmp [addr] [size] [rwx]` - Change memory protection
- `dma [size]` - Allocate memory
- `px [size]` - Hexdump memory
- `/x [hex]` - Search for hex pattern

Sources:
- [src/agent/lib/debug/memory.ts]()
- [src/agent/index.ts:101-119]() - Memory commands

## Platform-specific Features

The Agent System includes specialized modules for different platforms:

### Darwin/iOS Module

The Darwin module provides support for Apple platforms:

- Objective-C method tracing
- Objective-C class and method enumeration
- Swift type information
- CoreFoundation integration

### Android/Java Module

The Java module provides support for Android applications:

- Java method tracing
- Class loading monitoring
- Java object inspection
- Dalvik/ART integration

Sources:
- [src/agent/lib/darwin/index.ts]()
- [src/agent/lib/java/index.ts]()

## Configuration System

The configuration system allows customizing agent behavior through the `e` command. Settings include:

- Trace output format
- Backtrace options
- Memory safety settings
- Hook behavior

Example commands:
- `e hook.backtrace=true` - Enable backtrace for hooks
- `e hook.output=json` - Set hook output format to JSON
- `e io.safe=true` - Enable safe IO operations

Sources:
- [src/agent/index.ts:189-191]() - Configuration commands

## Error Handling

Error handling is implemented through a global exception handler, which captures unhandled exceptions and returns them to the plugin as error messages. This prevents the agent from crashing when errors occur, maintaining the stability of the debugging session.

```typescript
global._setUnhandledExceptionCallback((error: Error) => {
  const message = {
    type: 'error',
    error: '' + error,
    message: '' + error,
    /* ... */
  };
  send(utils.wrapStanza('reply', message), []);
});
```

Sources:
- [src/agent/index.ts:589-620]() - Exception handling

## Communication

The agent communicates with the r2frida plugin through Frida's messaging system. Messages are sent as JSON "stanzas" with a type and payload. The `onStanza` function handles incoming messages and dispatches them to the appropriate handler.

The primary communication functions are:
- `send` - Send a message to the plugin
- `recv` - Receive a message from the plugin
- `onStanza` - Process received messages

Sources:
- [src/agent/index.ts:507-540]() - Message handling

## Conclusion

The Agent System is the core execution environment of r2frida, providing a powerful bridge between radare2 and the target process. Its modular architecture, extensive command set, and platform-specific features make it a versatile tool for reverse engineering and binary analysis across different platforms.

---

# Page: Command Handlers

# Command Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autogen.sh](autogen.sh)
- [configure.bat](configure.bat)
- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/lib/debug/index.ts](src/agent/lib/debug/index.ts)
- [src/agent/lib/debug/trace.ts](src/agent/lib/debug/trace.ts)
- [src/agent/plugin.ts](src/agent/plugin.ts)

</details>



The Command Handlers system is the core mechanism that processes and executes commands in r2frida. It serves as the command interpreter that translates text commands from radare2 into actions executed by the Frida agent inside the target process.

This document explains how commands are defined, processed, and executed within the r2frida agent. For information about the agent system as a whole, see [Agent System](#4).

## Overview

Command handlers in r2frida provide a unified interface for interacting with target processes. Each command follows a specific format and is processed through a central dispatch system that routes commands to their appropriate handler functions.

```mermaid
flowchart TB
    subgraph "Command Flow"
        command["User Command Input (:command args)"] --> parser["Command Parser"]
        parser --> lookup["Handler Lookup"]
        lookup --> execution["Handler Execution"]
        execution --> formatting["Result Formatting"]
        formatting --> response["Response to radare2"]
    end
```

Sources: [src/agent/index.ts:384-439]()

## Command Handler Structure

Command handlers are defined in a dictionary structure where each key is a command string and the value is an array containing the handler function, description, and optional argument format.

```mermaid
classDiagram
    class "commandHandlers" {
        "commandName": [handlerFunction, description, argFormat]
    }
    class "handlerFunction" {
        function(args: string[]) : string|Promise
    }
    class "Command Entry" {
        handlerFunction
        "Command description"
        "[argument format]"
    }
    "commandHandlers" --> "Command Entry"
    "Command Entry" --> "handlerFunction"
```

Here's the basic structure of a command handler definition:

```
'command': [handlerFunction, 'command description', '[optional argument format]']
```

For example, the definition for the file listing command:

```
ls: [fs.fsList, 'list files in current directory as seen by the target'],
```

Sources: [src/agent/index.ts:52-292]()

## Command Processing Flow

When a command is sent from radare2 to the Frida agent, it undergoes the following process:

1. The command string is received through an IPC mechanism
2. The `perform()` function parses the command string into a name and arguments
3. The system looks for a matching handler in the `commandHandlers` dictionary
4. If found, the handler function is executed with the parsed arguments
5. The result is formatted and returned to radare2

```mermaid
sequenceDiagram
    participant r2 as "radare2"
    participant plugin as "io_frida Plugin"
    participant agent as "Frida Agent"
    participant handlers as "Command Handlers"
    
    r2->>plugin: :command args
    plugin->>agent: send("command args")
    agent->>agent: onStanza()
    agent->>agent: perform()
    agent->>agent: parse command
    agent->>handlers: lookup handler
    handlers-->>agent: handler function
    agent->>agent: execute handler(args)
    agent-->>plugin: response
    plugin-->>r2: formatted output
```

Sources: [src/agent/index.ts:384-439](), [src/agent/index.ts:507-540]()

### Handler Execution

The core of command processing happens in the `perform()` function, which:

1. Splits the command string into tokens
2. Extracts the command name and arguments
3. Looks up the handler in both user plugins and built-in handlers
4. Executes the handler with arguments
5. Handles both synchronous and asynchronous (Promise-based) results

Sources: [src/agent/index.ts:384-439]()

## Command Help System

r2frida provides a built-in help system that generates documentation for all commands. Help can be accessed using:

- `:?` - Show all available commands
- `:command?` - Show help for a specific command
- `:prefix?` - Show all commands that start with a prefix

The help system automatically detects and displays command variants (JSON output, r2 format, etc.) alongside their descriptions.

Sources: [src/agent/index.ts:338-382]()

## Command Types and Categories

Commands in r2frida follow a consistent naming pattern and are organized into functional categories:

| Prefix | Category | Examples | Purpose |
|--------|----------|----------|---------|
| `i` | Information | `i`, `il`, `is` | Process/binary information |
| `dm` | Memory | `dm`, `dmm`, `dma` | Memory operations |
| `db` | Breakpoints | `db`, `dbw`, `dbc` | Debugging operations |
| `dt` | Tracing | `dt`, `dtr`, `dtf` | Function/API tracing |
| `dr` | Registers | `dr`, `drj`, `drp` | CPU register operations |
| `/` | Search | `/`, `/x`, `/z` | Memory searching |
| `eval` | Evaluation | `eval` | JavaScript evaluation |
| `e` | Configuration | `e`, `e?`, `e/` | Agent configuration |

Each command category implements specialized functionality while maintaining a consistent interface.

Sources: [src/agent/index.ts:52-292]()

## Command Naming Conventions

Commands follow specific naming conventions for consistency:

1. **Basic commands**: Single characters or short identifiers (e.g., `i`, `dm`, `dt`)
2. **Variations with modifiers**:
   - `j` suffix - Output in JSON format (e.g., `ij`, `dmj`)
   - `*` suffix - Output in r2 command format (e.g., `i*`, `dm*`)
   - `.` suffix - Operation on current address (e.g., `dm.`, `is.`)
   - `-` prefix or suffix - Remove or undo operation (e.g., `db-`, `dt-*`)

Sources: [src/agent/index.ts:52-292](), [src/agent/index.ts:338-382]()

## Plugin System for Custom Commands

r2frida supports extending its command set through a plugin system. This allows developers to add new commands without modifying the core codebase.

```mermaid
flowchart LR
    cmd["Command Input"] --> core["Command Processor"]
    core --> lookup["Handler Lookup"]
    lookup --> plugins["Plugin Handlers"]
    lookup --> built["Built-in Handlers"]
    plugins --> result["Result"]
    built --> result
```

Plugins can register new command handlers using the `r2frida.pluginRegister()` function. When a command is executed, r2frida first checks for plugin handlers before falling back to built-in handlers.

Sources: [src/agent/index.ts:414-418](), [src/agent/plugin.ts:1-35]()

## Trace Command Example

To illustrate a specific command implementation, let's look at the tracing functionality. The `dt` command is used to trace function calls in the target process.

```mermaid
flowchart TD
    dt["dt (trace)"] --> dtj["dtj (JSON output)"]
    dt --> dtq["dtq (quiet output)"]
    dt --> dt_star["dt* (r2 commands)"]
    dt --> dt_dot["dt. (trace at current offset)"]
    dt --> dt_minus["dt- (remove trace)"]
    dt --> dt_minus_star["dt-* (remove all traces)"]
    
    subgraph "Specialized Trace Commands"
        dtr["dtr (trace registers)"]
        dtf["dtf (trace with format)"]
        dts["dts (stalk trace)"]
        dth["dth (trace hook)"]
    end
```

When a trace command is executed, it creates a listener using Frida's Interceptor API that will be triggered whenever the specified function is called, capturing arguments and return values.

Sources: [src/agent/lib/debug/trace.ts:16-185](), [src/agent/index.ts:143-169]()

## Creating Custom Command Handlers

Adding new command handlers can be done in two ways:

1. **Adding a built-in command**: Extending the `commandHandlers` object directly
2. **Creating a plugin command**: Using the plugin registration API

For plugin commands, developers use the plugin registration function:

```javascript
r2frida.pluginRegister('myPlugin', function(name) {
    if (name === 'mycmd') {
        return function(args) {
            // Implementation
            return result;
        };
    }
    return undefined;
});
```

This allows for modular extension of r2frida's capabilities.

Sources: [src/agent/plugin.ts:1-35]()

## Conclusion

The Command Handlers system serves as the interface between radare2 and Frida's capabilities. It provides a consistent, extensible way to control and interact with target processes. Understanding this system is essential for effectively using r2frida and extending it with custom functionality.

For information about specific features implemented by command handlers, see [Debug Features](#4.3), [Information Gathering](#4.4), and [Memory Operations](#4.5).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.mk.acr](config.mk.acr)
- [r2frida.1](r2frida.1)
- [src/agent/config.ts](src/agent/config.ts)
- [src/agent/lib/darwin/index.ts](src/agent/lib/darwin/index.ts)
- [src/agent/lib/debug/breakpoints.ts](src/agent/lib/debug/breakpoints.ts)
- [src/agent/lib/debug/stalker.ts](src/agent/lib/debug/stalker.ts)
- [test/db/extras/settings](test/db/extras/settings)

</details>



The Configuration System in r2frida provides a centralized way to manage settings that control the agent's behavior. This system allows users to customize r2frida's functionality without modifying code. All configuration settings are accessible through the `:e` command in the r2frida interface.

For information on command handlers, see [Command Handlers](#4.1).

## Configuration System Architecture

The Configuration System consists of four main components that work together to provide a flexible and user-friendly way to manage settings.

```mermaid
graph TD
    User["User"] -->|":e option=value"| EvalConfig["evalConfig()"]
    User -->|":e option"| EvalConfig
    User -->|":e option=?"| EvalConfig
    User -->|":e"| EvalConfig
    
    EvalConfig -->|"if value is '?'"| HelpFor["helpFor()"]
    HelpFor -->|"lookup"| ConfigHelp["configHelp"]
    
    EvalConfig -->|"if value provided"| Set["set()"]
    EvalConfig -->|"if no value provided"| Get["get()"]
    EvalConfig -->|"if no option provided"| AsR2Script["asR2Script()"]
    
    Set -->|"validate"| Validator["configValidator"]
    Validator -->|"use"| ValidationFuncs["Validation Functions"]
    
    Set -->|"store"| ConfigVals["config (values)"]
    Get -->|"retrieve"| ConfigVals
    AsR2Script -->|"format all"| ConfigVals
```

Sources: [src/agent/config.ts:21-358]()

## Configuration Options

The Configuration System organizes options into logical categories that affect different parts of the r2frida agent. Below are the available configuration options:

### Runtime Environment Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `java.wait` | Wait for Java classloader to be ready | `false` | Boolean |
| `want.swift` | Use Swift.Frida if available | `false` | Boolean |

### IO and Memory Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `io.safe` | Use safe IO operations | `false` | Boolean |
| `io.volatile` | Use Volatile IO API (requires Frida 16.1.0) | `true` if available | Boolean |
| `patch.code` | Enable code patching | `true` | Boolean |

### Search Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `search.bigendian` | Use big-endian mode for searches | `false` | Boolean |
| `search.in` | Specify memory ranges to search | `perm:r--` | Specific values |
| `search.from` | Start address for search | First readable range start | Valid address |
| `search.to` | End address for search | First readable range end | Valid address |
| `search.kwidx` | Keyword index | `0` | Number |
| `search.align` | Alignment for matches | `0` | Number |
| `search.quiet` | Suppress search output | `false` | Boolean |

### Stalker Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `stalker.event` | Event type for stalking | `compile` | `call`, `ret`, `exec`, `block`, `compile` |
| `stalker.timeout` | Timeout in seconds | `300` (5 minutes) | Non-negative number |
| `stalker.in` | Origin restriction for results | `raw` | `raw`, `app`, `modules` |

### Hook Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `hook.backtrace` | Include backtrace in trace hooks | `false` | Boolean |
| `hook.verbose` | Show trace messages in console | `true` | Boolean |
| `hook.time` | Include timestamps in logs | `true` | Boolean |
| `hook.logs` | Save logs internally | `true` | Boolean |
| `hook.output` | Output format | `simple` | String |
| `hook.usecmd` | Command for new traces | `''` | String |

### File and Symbols Options

| Option | Description | Default | Validation |
|--------|-------------|---------|------------|
| `file.log` | Filename for trace logs | `''` | String |
| `symbols.module` | Module to use for symbols | `''` | String |
| `symbols.unredact` | Unredact symbol names | `true` on Darwin | Boolean |
| `dbg.hwbp` | Use hardware breakpoints | `true` | Boolean |

Sources: [src/agent/config.ts:21-47](), [test/db/extras/settings:3-29]()

## Configuration Option Validation

Each configuration option has an associated validation function that ensures the value being set is appropriate for that option. The system supports different types of validation:

```mermaid
classDiagram
    class ConfigValidator {
        +_configValidateBoolean(val): boolean
        +_configValidateString(val): string
        +_configValidateNumber(val): number
        +_configValidateSearchIn(val): boolean
        +_configValidateSearchFrom(addr): boolean
        +_configValidateSearchTo(addr): boolean
        +_configValidateStalkerEvent(val): boolean
        +_configValidateStalkerTimeout(val): boolean
        +_configValidateStalkerIn(val): boolean
    }
```

Sources: [src/agent/config.ts:73-94](), [src/agent/config.ts:209-274]()

## Help System

The Configuration System includes detailed help documentation for each option, explaining its purpose and valid values. This information is displayed when a user appends `=?` to a configuration option.

```mermaid
classDiagram
    class ConfigHelp {
        +_configHelpWantSwift(): string
        +_configHelpIoVolatile(): string
        +_configHelpIoSafe(): string
        +_configHelpJavaWait(): string
        +_configHelpSearchEndian(): string
        +_configHelpSearchIn(): string
        +_configHelpSearchFrom(): string
        +_configHelpSearchTo(): string
        +_configHelpSearchAlign(): string
        +_configHelpStalkerEvent(): string
        +_configHelpStalkerTimeout(): string
        +_configHelpFileLog(): string
        +_configHelpHookUseCmd(): string
        +_configHelpHookVerbose(): string
        +_configHelpHookTime(): string
        +_configHelpHookLogs(): string
        +_configHelpHookOutput(): string
        +_configHelpHookBacktrace(): string
        +_configHelpStalkerIn(): string
        +_configHelpSymbolsModule(): string
        +_configHelpSymbolsUnredact(): string
    }
```

Sources: [src/agent/config.ts:49-71](), [src/agent/config.ts:96-207]()

## Command Interface

The Configuration System exposes several functions to interact with configuration options:

```javascript
// Get configuration value
get(key: string): any

// Set configuration value
set(key: string, value: any): void

// Get configuration value as boolean
getBoolean(key: string): boolean

// Get configuration value as number
getNumber(key: string): number

// Get configuration value as string
getString(key: string): string

// Process configuration command
evalConfig(args: string[]): string

// Export configuration as r2 commands
evalConfigR2(args: string[]): string

// Configure search based on current memory range
evalConfigSearch(args: string[]): string
```

Sources: [src/agent/config.ts:345-372]()

## Using the Configuration System

### Getting Configuration Values

To get the current value of a configuration option:

```
:e option
```

To list all configuration options and their values:

```
:e
```

To list all options starting with a specific prefix:

```
:e prefix.
```

### Setting Configuration Values

To set the value of a configuration option:

```
:e option=value
```

### Getting Help for Options

To get help for a configuration option:

```
:e option=?
```

### Example: Search Configuration

Setting the search range to the current memory range:

```
:exs
```

This command sets `search.in`, `search.from`, `search.to`, and corresponding analysis settings based on the current memory range.

Sources: [src/agent/config.ts:332-343]()

## Integration with Other Subsystems

The Configuration System interacts with various r2frida subsystems that read configuration values to adjust their behavior.

```mermaid
graph TB
    ConfigSystem["Configuration System"]
    subgraph "Agent Components"
        DebugSystem["Debug System"]
        StalkerSystem["Stalker System"]
        HookSystem["Hook System"]
        SearchSystem["Search System"]
        DarwinSystem["Darwin System"]
    end
    
    ConfigSystem -->|"dbg.hwbp"| DebugSystem
    ConfigSystem -->|"stalker.* options"| StalkerSystem
    ConfigSystem -->|"hook.* options"| HookSystem
    ConfigSystem -->|"search.* options"| SearchSystem
    ConfigSystem -->|"symbols.unredact"| DarwinSystem
```

### Debug System Integration

The Debug System uses the `dbg.hwbp` option to determine whether to use hardware or software breakpoints:

```javascript
if (config.getBoolean("dbg.hwbp")) {
    // Use hardware breakpoints
} else {
    // Use software breakpoints
}
```

Sources: [src/agent/lib/debug/breakpoints.ts:556-568]()

### Stalker System Integration

The Stalker System uses configuration options to control its behavior:

```javascript
const conf = {
    event: config.get('stalker.event'),
    timeout: config.get('stalker.timeout'),
    stalkin: config.get('stalker.in')
};
```

Sources: [src/agent/lib/debug/stalker.ts:317-321]()

## Common Configuration Scenarios

### Enabling Safe IO for Unstable Environments

```
:e io.safe=true
```

### Configuring Stalker for Call Tracing

```
:e stalker.event=call
:e stalker.timeout=60
:e stalker.in=modules
```

### Optimizing Search Parameters

```
:e search.in=heap
:e search.align=4
:e search.quiet=true
```

### Using Software Breakpoints Instead of Hardware

```
:e dbg.hwbp=false
```

## Conclusion

The Configuration System provides a flexible foundation for customizing r2frida's behavior. By adjusting configuration options, users can fine-tune the agent to suit their specific needs across different platforms and debugging scenarios.

---

# Page: Debug Features

# Debug Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/config.ts](src/agent/config.ts)
- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/lib/darwin/index.ts](src/agent/lib/darwin/index.ts)
- [src/agent/lib/debug/breakpoints.ts](src/agent/lib/debug/breakpoints.ts)
- [src/agent/lib/debug/index.ts](src/agent/lib/debug/index.ts)
- [src/agent/lib/debug/stalker.ts](src/agent/lib/debug/stalker.ts)
- [src/agent/lib/debug/trace.ts](src/agent/lib/debug/trace.ts)
- [test/db/extras/settings](test/db/extras/settings)

</details>



This page documents the debugging capabilities provided by r2frida, including breakpoints, watchpoints, tracing, and code stalking functionalities. These features allow for dynamic analysis of target processes by monitoring execution, memory access, and program state.

For information on command handling, see [Command Handlers](#4.1). For memory operations, see [Memory Operations](#4.5).

## Overview

The debug features in r2frida leverage Frida's instrumentation capabilities to provide breakpoints, watchpoints, execution tracing, and more, all accessible through radare2's command interface. The system allows you to pause execution, inspect state, trace code execution, and monitor memory access patterns.

```mermaid
graph TD
    subgraph "Debug Subsystem Architecture"
        user["User"]
        bp["Breakpoint Manager"]
        wp["Watchpoint Manager"]
        tr["Tracer"]
        stlk["Stalker"]
        exc["Exception Handler"]
        regs["Register Controller"]
    
        user -->|"db [addr]"| bp
        user -->|"dbw [addr]"| wp
        user -->|"dt [addr]"| tr
        user -->|"dts [addr]"| stlk
        user -->|"dr"| regs
        
        bp -->|"set/unset/toggle"| exc
        wp -->|"set/unset/toggle"| exc
        exc -->|"handle exceptions"| bp
        exc -->|"handle exceptions"| wp
    end
    
    subgraph "Target Process"
        target["Target Code"]
        memory["Memory"]
    end
    
    bp -->|"instrument"| target
    wp -->|"monitor"| memory
    tr -->|"trace"| target
    stlk -->|"follow"| target
    regs -->|"read/write"| target
```

Sources: [src/agent/index.ts:83-93](), [src/agent/lib/debug/breakpoints.ts:11-91]()

## Breakpoint System

r2frida supports both hardware and software breakpoints. Hardware breakpoints use CPU debug registers and don't modify code, while software breakpoints modify instructions to trigger interrupts when hit.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "r2frida Agent"
    participant Target as "Target Process"
    
    User->>Agent: db 0x1234
    Agent->>Target: Set breakpoint at 0x1234
    Note over Target: Execution continues
    Note over Target: Breakpoint hit
    Target->>Agent: Breakpoint notification
    Agent->>User: Display "Breakpoint hit"
    User->>Agent: dc (continue)
    Agent->>Target: Resume execution
```

Sources: [src/agent/lib/debug/breakpoints.ts:83-139](), [src/agent/lib/debug/breakpoints.ts:150-187](), [src/agent/index.ts:83-93]()

### Breakpoint Commands

| Command | Description |
|---------|-------------|
| `db [addr]` | Set a native breakpoint at the specified address |
| `dbj` | List breakpoints in JSON format |
| `dbc [addr] [cmd]` | Set an r2 command to execute when the breakpoint is hit |
| `dbs [addr]` | Toggle a breakpoint's state (enable/disable) |
| `db- [addr]` | Remove a breakpoint at the specified address |
| `db-*` | Remove all breakpoints |
| `dc` | Continue execution after a breakpoint |
| `dcu [addr]` | Continue execution until reaching the specified address |

Sources: [src/agent/index.ts:83-93](), [src/agent/lib/debug/breakpoints.ts:83-206]()

### Breakpoint Implementation

r2frida implements breakpoints by registering an exception handler that intercepts breakpoint events. When a breakpoint is hit, execution is suspended and control is returned to the user interface.

Hardware breakpoints are implemented using thread-specific breakpoint capabilities:

```typescript
// Setting a hardware breakpoint
thread.setHardwareBreakpoint(id, address);

// Setting a software breakpoint
Memory.patchCode(address, data.byteLength, code => {
    code.writeByteArray(data);
});
```

Sources: [src/agent/lib/debug/breakpoints.ts:395-846]()

## Watchpoint System

Watchpoints allow monitoring of memory access patterns. They trigger when a specific memory location is read from or written to.

```mermaid
graph TD
    subgraph "Watchpoint Flow"
        set["dbw [addr] [size] [perm]"]
        hit["Memory Access"]
        handle["Exception Handler"]
        notify["Notification"]
        
        set --> |"registers watchpoint"| watch["Watchpoint Active"]
        watch --> |"memory access occurs"| hit
        hit --> |"triggers"| handle
        handle --> |"suspends execution"| notify
    end
```

Sources: [src/agent/lib/debug/breakpoints.ts:411-480]()

### Watchpoint Commands

| Command | Description |
|---------|-------------|
| `dbw [addr] [size] [r/w/rw]` | Set a native watchpoint with read/write condition |
| `dbwj` | List watchpoints in JSON format |
| `dbwc [addr] [cmd]` | Set r2 command to run when the watchpoint is hit |
| `dbws [addr]` | Toggle a watchpoint's state |
| `dbw- [addr]` | Remove a watchpoint |
| `dbw-*` | Remove all watchpoints |

Sources: [src/agent/index.ts:86-91](), [src/agent/lib/debug/breakpoints.ts:269-380]()

### Watchpoint Implementation

Watchpoints are implemented using thread-specific watchpoint capabilities and are managed by the exception handler:

```typescript
// Setting a watchpoint
thread.setHardwareWatchpoint(id, address, size, condition);
```

Sources: [src/agent/lib/debug/breakpoints.ts:737-775]()

## Tracing System

The tracing system allows monitoring function calls, their arguments, and return values. It can capture function parameters based on type specifications and optionally record backtraces.

```mermaid
graph TD
    subgraph "Tracing Architecture"
        cmd["dt/dtf [addr] [fmt]"]
        interceptor["Interceptor.attach()"]
        onEnter["onEnter Handler"]
        onLeave["onLeave Handler"]
        format["Format Arguments"]
        log["Log Traces"]
        
        cmd --> |"creates"| interceptor
        interceptor --> |"registers"| onEnter
        interceptor --> |"registers"| onLeave
        onEnter --> |"captures args"| format
        format --> log
        onLeave --> |"captures return value"| format
    end
```

Sources: [src/agent/lib/debug/trace.ts:16-185](), [src/agent/index.ts:143-162]()

### Tracing Commands

| Command | Description |
|---------|-------------|
| `dt [addr]` | Trace a native function at the specified address |
| `dtj` | List traces in JSON format |
| `dt*` | List traces as r2 commands |
| `dtf [addr] [fmt]` | Trace with format string to parse arguments |
| `dtr [addr] [reg ...]` | Trace register values when calling a function |
| `dtl` | Dump trace log |
| `dtlj` | Dump trace log in JSON format |
| `dtl-` | Clear trace logs |
| `dt- [addr]` | Remove a trace at the given address |
| `dt-*` | Clear all traces |

Sources: [src/agent/index.ts:143-162](), [src/agent/lib/debug/trace.ts:16-550]()

### Format Specifiers

Tracing can format arguments based on type specifications:

| Specifier | Description |
|-----------|-------------|
| `x` | Address/pointer |
| `i` | Integer |
| `z` | Null-terminated string |
| `S` | String pointer |
| `w` | Wide string (UTF-16) |
| `c` | Character |
| `o` | Objective-C object |

Example: `dtf 0x1234abcd zi` would format the first argument as a string and the second as an integer.

Sources: [src/agent/lib/debug/trace.ts:581-701]()

## Stalker

The Frida Stalker provides fine-grained execution tracking, allowing you to follow code as it executes. This is more comprehensive than simple tracing and is useful for detailed analysis.

```mermaid
graph TD
    subgraph "Stalker Operation"
        cmd["dts/dtsf [addr]"]
        follow["Stalker.follow()"]
        events["Event Collection"]
        parse["Parse Events"]
        output["Format Output"]
        
        cmd --> |"begins stalking"| follow
        follow --> |"generates"| events
        events --> |"processes"| parse
        parse --> |"formats"| output
    end
```

Sources: [src/agent/lib/debug/stalker.ts:11-72](), [src/agent/index.ts:163-170]()

### Stalker Commands

| Command | Description |
|---------|-------------|
| `dts [symbol]` | Trace everything using the stalker |
| `dtsj` | Stalk with JSON output |
| `dts*` | Stalk with r2 command output |
| `dtsf [func]` | Stalk trace a specific function |
| `dtsfj` | Stalk a function with JSON output |
| `dtsf*` | Stalk a function with r2 command output |

Sources: [src/agent/index.ts:163-170](), [src/agent/lib/debug/stalker.ts:194-233]()

### Stalker Events

Stalker can track different event types, configurable through the `e stalker.event=` setting:

| Event | Description |
|-------|-------------|
| `call` | Trace function calls |
| `ret` | Trace function returns |
| `exec` | Trace every instruction execution |
| `block` | Trace basic block execution (every time) |
| `compile` | Trace basic blocks once (default) |

Sources: [src/agent/config.ts:34-36](), [src/agent/lib/debug/stalker.ts:153-162]()

## Register Operations

r2frida provides commands to view and manipulate CPU registers during debugging.

```mermaid
graph TD
    subgraph "Register Operations"
        cmd["dr/drj/dr*"]
        enumerate["Process.enumerateThreads()"]
        context["Thread Context"]
        format["Format Register Values"]
        output["Display Result"]
        
        cmd --> enumerate
        enumerate --> |"gets"| context
        context --> |"formats"| format
        format --> output
    end
```

Sources: [src/agent/lib/debug/index.ts:160-189](), [src/agent/index.ts:128-135]()

### Register Commands

| Command | Description |
|---------|-------------|
| `dr` | Show register values |
| `dr.` | Show register values of the current thread |
| `dr*` | Import register values as flags for r2 |
| `dre` | Show register values as ESIL expressions |
| `drr` | Show register values recursively (telescope) |
| `drp` | Display register profile of target CPU |
| `dr8` | Dump register arena contents in hex pairs |
| `drj` | Display register values in JSON format |

Sources: [src/agent/index.ts:128-135](), [src/agent/lib/debug/index.ts:147-329]()

### Register Profiles

r2frida provides register profiles for different architectures:

```typescript
// Example of ARM64 register profile alias
=PC pc
=SP sp
=BP x29
=A0 x0
=A1 x1
...
```

Sources: [src/agent/lib/debug/index.ts:6-61](), [src/agent/lib/debug/index.ts:274-291]()

## Configuration Options

r2frida offers several configuration options to control debugging behavior:

```mermaid
graph TD
    subgraph "Debug Configuration"
        hook["Hook Settings"]
        stalk["Stalker Settings"]
        io["I/O Settings"]
        hook --> |"hook.backtrace"| trace["Trace With Backtrace"]
        hook --> |"hook.verbose"| verbose["Verbose Output"]
        hook --> |"hook.time"| time["Show Timestamps"]
        stalk --> |"stalker.event"| event["Event Type"]
        stalk --> |"stalker.timeout"| timeout["Stalker Timeout"]
        stalk --> |"stalker.in"| scope["Stalking Scope"]
        io --> |"io.volatile"| vol["Use Volatile Memory API"]
    end
```

Sources: [src/agent/config.ts:21-373]()

### Debug-Related Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `dbg.hwbp` | Use hardware breakpoints when available | `true` |
| `hook.backtrace` | Include backtrace in hooks | `false` |
| `hook.verbose` | Show verbose trace messages | `true` |
| `hook.time` | Show timestamps in trace logs | `true` |
| `hook.logs` | Save hook trace logs internally | `true` |
| `hook.output` | Output format (simple/json) | `simple` |
| `stalker.event` | Stalker event type | `compile` |
| `stalker.timeout` | Maximum stalking time in seconds | `300` (5 minutes) |
| `stalker.in` | Restrict stalking scope (raw/app/modules) | `raw` |

Sources: [src/agent/config.ts:21-47](), [src/test/db/extras/settings:1-30]()

## Thread and Module Operations

r2frida includes commands for monitoring threads and modules, which are essential for comprehensive debugging.

### Thread Commands

| Command | Description |
|---------|-------------|
| `dpt` | Display threads of the target process |
| `dptj` | List threads in JSON format |
| `dpw` | Wait until a new thread is created |

Sources: [src/agent/index.ts:126-127](), [src/agent/lib/debug/index.ts:147-158]()

### Module Tracing Commands

| Command | Description |
|---------|-------------|
| `dtm` | Show modules when loaded or unloaded |
| `dtm-` | Stop tracing modules |
| `dtt` | Show threads when created or destroyed |
| `dtt-` | Stop tracing threads |

Sources: [src/agent/index.ts:144-147](), [src/agent/lib/debug/trace.ts:23-69]()

## Interceptor

The interceptor allows replacing function implementations or modifying return values, which is useful for testing and debugging.

```mermaid
graph TD
    subgraph "Interceptor Operations"
        replace["di* Commands"]
        intercept["dif* Commands"]
        target["Target Function"]
        
        replace --> |"replace implementation"| target
        intercept --> |"intercept return value"| target
    end
```

Sources: [src/agent/index.ts:170-188]()

### Interceptor Commands

| Command | Description |
|---------|-------------|
| `dis [addr] [str]` | Replace implementation and return a string |
| `di0 [addr]` | Replace implementation and return 0 |
| `di1 [addr]` | Replace implementation and return 1 |
| `dii [addr] [num]` | Replace implementation and return an integer |
| `div [addr]` | Replace implementation and return void |
| `dir [addr]` | Revert an intercepted function |
| `difs [addr] [str]` | Intercept return value and replace with string |
| `dif0 [addr]` | Intercept return value and replace with 0 |
| `dif1 [addr]` | Intercept return value and replace with 1 |

Sources: [src/agent/index.ts:170-188]()

## Integration with Other r2frida Systems

The debug features integrate with other r2frida systems to provide a comprehensive analysis environment:

1. **Memory Operations**: Debug features work closely with memory operations for reading/writing memory
2. **File System**: Access to file system for logging and configuration
3. **Information Gathering**: Debug features leverage process information for more effective debugging
4. **Configuration System**: Debug behavior is configurable through the central configuration system

Sources: [src/agent/index.ts:1-27](), [src/agent/config.ts:21-47]()

---

# Page: Information Gathering

# Information Gathering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/lib/elf/elf_h.ts](src/agent/lib/elf/elf_h.ts)
- [src/agent/lib/elf/index.ts](src/agent/lib/elf/index.ts)
- [src/agent/lib/info/index.ts](src/agent/lib/info/index.ts)

</details>



The Information Gathering system in r2frida provides comprehensive mechanisms to collect and analyze detailed information about the target process. This system is responsible for extracting runtime data about process attributes, loaded modules, symbols, memory maps, and binary format details (ELF, Mach-O) in a platform-independent way.

This page documents the core information gathering capabilities in r2frida. For related topics, see [Debug Features](#4.3) for breakpoint functionality and [Memory Operations](#4.5) for memory search and manipulation.

## Overview

The Information Gathering system provides functions to extract various types of process data that are essential for analysis and debugging. These functions can output data in multiple formats:

- Human-readable format (plain text)
- JSON format (for programmatic use)
- r2 commands format (for direct use in radare2)

```mermaid
graph TD
    InfoGathering["Information Gathering System"]
    Process["Process Info"]
    Modules["Modules/Libraries"]
    Symbols["Symbols and Exports"]
    Sections["Binary Layout"]
    BinaryHeaders["Binary Headers"]
    Strings["Memory Strings"]
    
    InfoGathering --> Process
    InfoGathering --> Modules
    InfoGathering --> Symbols
    InfoGathering --> Sections
    InfoGathering --> BinaryHeaders
    InfoGathering --> Strings
    
    Process --> BasicInfo["Basic Info (arch, PID, etc.)"]
    Process --> PlatformInfo["Platform-Specific Info"]
    
    Modules --> ModuleList["List Modules"]
    Modules --> ModuleExports["Module Exports"]
    Modules --> ModuleImports["Module Imports"]
    
    Symbols --> GlobalSymbols["Global Symbols"]
    Symbols --> EntryPoints["Entry Points"]
    
    Sections --> BinarySections["Sections"]
    Sections --> BinarySegments["Segments"]
    
    BinarySections --> ELFSections["ELF Sections"]
    BinarySections --> MachoSections["Mach-O Sections"]
    
    BinarySegments --> ELFSegments["ELF Segments"]
    BinarySegments --> MachoSegments["Mach-O Segments"]
```

Sources: [src/agent/lib/info/index.ts:17-134]()

## Process Information

The system can collect basic information about the process through the `dumpInfo*` family of functions. This includes architecture, pointer size, platform, process ID, and more.

### Core Process Information

The core information available across all platforms includes:

| Property | Description |
|----------|-------------|
| arch | CPU architecture (x86, arm, etc.) |
| bits | Architecture bit width (32 or 64) |
| os | Operating system platform |
| pid | Process ID |
| uid | User ID running the process |
| pageSize | Memory page size |
| pointerSize | Size of memory pointers |
| modulename | Name of the main module |
| modulebase | Base address of the main module |
| cwd | Current working directory |

Sources: [src/agent/lib/info/index.ts:36-56]()

### Platform-Specific Information

The system also collects platform-specific information based on the target environment:

```mermaid
graph TD
    PlatformInfo["Platform-Specific Information"]
    
    PlatformInfo --> Darwin["iOS/macOS"]
    PlatformInfo --> Android["Android"]
    
    Darwin --> ObjC["ObjC Runtime Info"]
    Darwin --> Swift["Swift Runtime Info"]
    Darwin --> Bundle["Bundle Information"]
    Darwin --> Paths["System Paths"]
    
    Bundle --> BundleID["Bundle Identifier"]
    Bundle --> AppName["App Name"]
    Bundle --> AppVersion["App Version"]
    Bundle --> MinOS["Minimum OS Version"]
    
    Paths --> HomeDir["Home Directory"]
    Paths --> TmpDir["Temp Directory"]
    Paths --> BundleDir["Bundle Directory"]
    
    Android --> JavaRuntime["Java VM Runtime"]
    Android --> AppContext["Application Context"]
    Android --> AndroidStorage["Storage Paths"]
    Android --> DeviceID["Android ID"]
    
    AndroidStorage --> DataDir["Data Directory"]
    AndroidStorage --> CacheDir["Cache Directory"]
    AndroidStorage --> ExternalStorage["External Storage"]
    AndroidStorage --> FilesDir["Files Directory"]
```

Sources: [src/agent/lib/info/index.ts:57-122]()

## Module Enumeration

The Information Gathering system provides various functions to enumerate and analyze modules loaded in the process:

### Module Listing Functions

| Function | Description |
|----------|-------------|
| listModules | Lists all loaded modules with their base addresses and sizes |
| listModulesJson | Returns module information in JSON format |
| listModulesR2 | Returns module information as r2 commands |
| listModulesHere | Shows which module is loaded at the current offset |

Example output of `listModules`:
```
0x000000010a7c8000 0x000000010a88c000 example.app
0x00000001854e8000 0x0000000185584000 libSystem.B.dylib
0x000000018e43c000 0x000000018e444000 libsystem_pthread.dylib
...
```

Sources: [src/agent/lib/info/index.ts:422-452]()

## Symbols and Exports

The system provides functions to enumerate symbols, exports, and imports from modules:

### Symbol-Related Functions

| Function | Description |
|----------|-------------|
| listExports | Lists exports from the current module |
| listExportsJson | Returns exports in JSON format |
| listAllExports | Lists exports from all modules |
| listImports | Lists imports in the current module |
| listSymbols | Lists symbols in the current module |
| listAllSymbols | Lists symbols from all modules |

Sources: [src/agent/lib/info/index.ts:454-699]()

## Binary Format Analysis

R2frida can analyze binary formats like ELF and Mach-O to extract information about their structure:

### Entry Points

Entry points in the binary can be listed with:

| Function | Description |
|----------|-------------|
| listEntrypoint | Lists main entry points |
| listEntrypointJson | Returns entry points in JSON format |
| listEntrypointR2 | Returns entry points as r2 commands |
| listEntrypointSymbols | Identifies and lists potential entry point methods in ObjC and Java |

```mermaid
graph TD
    EntryPoints["Entry Point Detection"]
    
    EntryPoints --> Generic["Generic Entry Points"]
    EntryPoints --> Platform["Platform-Specific Entry Points"]
    
    Generic --> Main["main()"]
    Generic --> Start["_start()"]
    
    Platform --> ObjC["ObjC Entry Points"]
    Platform --> Java["Java Entry Points"]
    Platform --> JNI["JNI Entry Points"]
    
    ObjC --> AppDelegate["Application Delegate Methods"]
    ObjC --> ViewLifecycle["View Lifecycle Methods"]
    
    Java --> Activities["Activity Lifecycle Methods"]
    Java --> Receivers["Broadcast Receivers"]
    Java --> Services["Service Lifecycle Methods"]
    
    JNI --> JNIOnLoad["JNI_OnLoad"]
    JNI --> JavaNativeMethods["Java_* Native Methods"]
```

Sources: [src/agent/lib/info/index.ts:126-332](), [src/agent/lib/info/index.ts:195-230]()

### Binary Headers

Binary headers can be parsed and analyzed:

| Function | Description |
|----------|-------------|
| listHeaders | Lists binary headers |
| listHeadersJson | Returns headers in JSON format |
| listHeadersR2 | Returns headers as r2 commands |

For ELF binaries, the system extracts information like:
- Machine type
- Entry point address
- Section header information
- Program header information

Sources: [src/agent/lib/info/index.ts:164-188](), [src/agent/lib/elf/index.ts:189-215]()

### Sections and Segments

Binary sections and segments can be analyzed to understand the memory layout:

| Function | Description |
|----------|-------------|
| listSections | Lists sections in the binary |
| listSectionsJson | Returns sections in JSON format |
| listSegments | Lists segments in the binary |
| listSegmentsJson | Returns segments in JSON format |

For ELF binaries, sections include:
- DT_HASH (Symbol hash table)
- DT_STRTAB (String table)
- DT_SYMTAB (Symbol table)
- DT_INIT_ARRAY (Initialization functions)
- DT_FINI_ARRAY (Finalization functions)

For ELF segments, types include:
- PT_LOAD (Loadable segment)
- PT_DYNAMIC (Dynamic linking information)
- PT_INTERP (Interpreter information)
- Other segment types specific to ELF format

Sources: [src/agent/lib/info/index.ts:540-617](), [src/agent/lib/elf/index.ts:17-157]()

## Memory String Extraction

The Information Gathering system can extract strings from memory:

| Function | Description |
|----------|-------------|
| listStrings | Extracts strings from memory at the current offset |
| listStringsJson | Returns extracted strings in JSON format |

Source: [src/agent/lib/info/index.ts:706-741]()

## Command Flow

The following diagram illustrates how information gathering commands flow through the r2frida system:

```mermaid
sequenceDiagram
    participant User
    participant r2 as "radare2"
    participant plugin as "io_frida Plugin"
    participant agent as "Frida Agent"
    participant info as "Info Gathering Module"
    participant target as "Target Process"
    
    User->>r2: Execute info command (e.g., :i)
    r2->>plugin: Forward command to plugin
    plugin->>agent: Send command to agent
    agent->>info: Parse and execute info command
    info->>target: Query process information
    target->>info: Return requested data
    info->>agent: Format result (text/JSON/r2)
    agent->>plugin: Return formatted result
    plugin->>r2: Display result to user
```

Sources: [src/agent/lib/info/index.ts:16-32]()

## Platform Support

The Information Gathering system provides specialized support for different platforms:

### Platform Detection

```mermaid
graph TD
    InfoSystem["Information Gathering System"]
    
    InfoSystem -- "Process.platform == 'darwin'" --> Darwin["Darwin/iOS/macOS Support"]
    InfoSystem -- "Process.platform == 'linux'" --> Linux["Linux Support"]
    InfoSystem -- "ObjCAvailable == true" --> ObjC["Objective-C Support"]
    InfoSystem -- "JavaAvailable == true" --> Java["Java/Android Support"]
    InfoSystem -- "SwiftAvailable() == true" --> Swift["Swift Support"]
    
    Darwin --> MachoParser["Mach-O Parser"]
    Linux --> ELFParser["ELF Parser"]
    
    MachoParser --> MachoSegments["listMachoSegments()"]
    MachoParser --> MachoSections["listMachoSections()"]
    
    ELFParser --> ELFSegments["listELFSegments()"]
    ELFParser --> ELFSections["listELFSections()"]
    
    ObjC --> NSBundle["Bundle Information"]
    ObjC --> ObjCClasses["ObjC Class Listing"]
    
    Java --> ActivityThread["Android Context"]
    Java --> JNIEnv["JNI Environment"]
```

Sources: [src/agent/lib/info/index.ts:36-122](), [src/agent/lib/info/index.ts:541-562]()

## Implementation Notes

The Information Gathering system is implemented with these key design aspects:

1. **Platform Abstraction**: Functions check the current platform and use appropriate methods for each OS
2. **Format Flexibility**: Most functions have three variants (plain, JSON, R2) for different use cases
3. **Context Awareness**: Many functions can work with the current module or a specified one
4. **Error Handling**: Functions include error handling for unavailable features on certain platforms

The core functionality is implemented in `src/agent/lib/info/index.ts`, with platform-specific parsers in separate modules like `src/agent/lib/elf/index.ts` for ELF binary support.

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/io.ts](src/agent/io.ts)
- [src/agent/lib/darwin/swift.ts](src/agent/lib/darwin/swift.ts)
- [src/agent/lib/debug/interceptor.ts](src/agent/lib/debug/interceptor.ts)
- [src/agent/lib/debug/memory.ts](src/agent/lib/debug/memory.ts)
- [src/agent/lib/disasm.ts](src/agent/lib/disasm.ts)
- [src/agent/lib/info/lookup.ts](src/agent/lib/info/lookup.ts)
- [src/agent/lib/r2.ts](src/agent/lib/r2.ts)
- [src/agent/lib/search.ts](src/agent/lib/search.ts)
- [src/agent/lib/utils.ts](src/agent/lib/utils.ts)

</details>



## Purpose and Scope

This page documents the memory operations available in r2frida, including memory reading, writing, searching, allocation, and protection modification. These operations allow you to inspect and manipulate the memory of target processes during dynamic analysis.

For information about debugging features like breakpoints and tracing, see [Debug Features](#4.3). For filesystem operations, see [File System Access](#4.6).

## Memory Architecture Overview

The memory operations in r2frida provide a bridge between radare2 commands and Frida's memory manipulation capabilities. They allow users to read from, write to, search within, and allocate memory in the target process.

```mermaid
graph TD
    subgraph "r2frida Memory Operations"
        io["IO System"]
        mem["Memory Management"]
        search["Memory Search"]
        alloc["Memory Allocation"]
    end
    
    subgraph "External Systems"
        r2["radare2"]
        frida["Frida API"]
        target["Target Process Memory"]
    end
    
    r2 --> io
    io --> frida
    frida --> target
    
    mem --> io
    search --> io
    alloc --> io
    
    subgraph "Memory Operations Types"
        read["Read Operations"]
        write["Write Operations"]
        prot["Protection Changes"]
        ranges["Memory Range Listing"]
        searches["Pattern Searching"]
        allocations["Memory Allocations"]
    end
    
    io --> read
    io --> write
    mem --> ranges
    mem --> prot
    search --> searches
    alloc --> allocations
```

Sources: [src/agent/io.ts:1-120](), [src/agent/lib/debug/memory.ts:1-258](), [src/agent/lib/search.ts:1-381]()

## Memory Reading and Writing

The core memory operations are reading and writing, implemented in the IO system. These operations handle the low-level interaction with the target process memory.

### Reading Memory

Memory reading is implemented in the `read` function in `io.ts`. It supports several options:

- **Volatile Reading**: For memory that might change while reading
- **Safe Reading**: Checks if memory is accessible before reading
- **Error Handling**: Tries to read as much as possible even when encountering errors

The function returns both status information and the actual bytes read.

```mermaid
flowchart TD
    start["Read Request"] --> volatile{"Is io.volatile\nenabled?"}
    volatile -- "Yes" --> readVolatile["Read using\nreadVolatile()"]
    volatile -- "No" --> safe{"Is io.safe\nenabled?"}
    
    safe -- "Yes" --> checkRange["Check if address\nis in valid range"]
    safe -- "No" --> directRead["Read directly\nfrom memory"]
    
    checkRange --> inRange{"Is address\nin range?"}
    inRange -- "Yes" --> checkBounds["Calculate how many\nbytes can be read"]
    inRange -- "No" --> returnEmpty["Return\nempty result"]
    
    checkBounds --> readBytes["Read bytes\nfrom memory"]
    directRead --> handleError{"Error\noccurred?"}
    
    handleError -- "Yes" --> fallback["Try fallback\nread method"]
    handleError -- "No" --> returnData["Return data"]
    
    readBytes --> returnData
    fallback --> returnData
    readVolatile --> returnData
```

Sources: [src/agent/io.ts:14-78]()

### Writing Memory

Memory writing handles special cases for:

- Writing to executable memory (using `Memory.patchCode` when available)
- Checking write permissions
- Custom write hooks for plugin extensions

```javascript
// Example of memory writing process
1. Convert offset to pointer
2. Check for write hooks
3. Check if writing to executable memory
4. Verify write permissions
5. Perform the write operation
```

Sources: [src/agent/io.ts:99-119]()

## Memory Ranges and Maps

r2frida provides several commands for examining memory layouts in the target process. These are critical for understanding the memory space and locating regions of interest.

### Memory Range Functions

| Function | Description | Output Format |
|----------|-------------|---------------|
| `listMemoryRanges` | Lists all memory ranges | Plain text |
| `listMemoryRangesR2` | Lists memory ranges | r2 command format |
| `listMemoryRangesJson` | Lists memory ranges | JSON format |
| `listMemoryMaps` | Lists memory maps (squashed ranges) | Plain text |
| `listMemoryMapsHere` | Lists memory maps at current offset | Plain text |
| `listMallocRanges` | Lists heap allocations | Plain text |

Memory ranges include details such as:
- Base address
- Size
- Protection flags (read/write/execute)
- Associated file path (if mapped from a file)

```mermaid
graph TD
    subgraph "Memory Range Operations"
        enumerate["Process.enumerateRanges()\nProcess.enumerateMallocRanges()"]
        filter["Filter by criteria\n(protection, path, etc.)"]
        format["Format for output\n(text, JSON, r2)"]
        squash["Squash contiguous ranges\n_squashRanges()"]
    end
    
    enumerate --> filter
    filter --> squash
    squash --> format
    
    subgraph "Memory Range Types"
        all["All Memory Ranges"]
        malloc["Malloc Ranges (Heap)"]
        maps["Memory Maps (Files)"]
        current["Ranges at Current Offset"]
    end
    
    enumerate --> all
    enumerate --> malloc
    filter --> maps
    filter --> current
```

Sources: [src/agent/lib/debug/memory.ts:8-142]()

## Memory Allocation

r2frida provides functions to allocate memory in the target process and manage these allocations.

### Allocation Functions

| Function | Description | 
|----------|-------------|
| `allocSize` | Allocate a block of memory of given size |
| `allocString` | Allocate memory and write a UTF-8 string |
| `allocWstring` | Allocate memory and write a UTF-16 string |
| `allocDup` | Duplicate an existing memory block |
| `listAllocs` | List all active allocations |
| `removeAlloc` | Remove allocations |

All allocations are tracked in the `allocPool` map, which maps address strings to `NativePointer` objects.

```mermaid
graph LR
    subgraph "Allocation Process"
        allocRequest["Allocation Request"] --> allocMem["Memory.alloc/allocUtf8String/\nallocUtf16String/dup"]
        allocMem --> trackAlloc["Track in allocPool"]
        trackAlloc --> returnAddr["Return pointer address"]
    end
    
    subgraph "Allocation Management"
        listAllocs["listAllocs()"] --> iteratePool["Iterate allocPool"]
        iteratePool --> displayAllocs["Display allocations\nwith preview content"]
        
        removeReq["Remove allocation request"] --> checkArgs{"Arguments\nprovided?"}
        checkArgs -- "Yes" --> removeSpecific["Remove specific allocation(s)"]
        checkArgs -- "No" --> clearAll["Clear all allocations"]
    end
```

Sources: [src/agent/lib/debug/memory.ts:144-223]()

## Memory Searching

r2frida provides powerful memory search capabilities to find patterns, strings, and values in the target process memory.

### Search Types

| Search Function | Description |
|-----------------|-------------|
| `searchHex` | Search for hex patterns |
| `searchStrings` | Search for ASCII strings |
| `searchWide` | Search for UTF-16 strings |
| `searchValue1/2/4/8` | Search for values of specific sizes |
| `searchInstances` | Search for ObjC/Java instances |

The search system follows this general workflow:

```mermaid
flowchart TD
    subgraph "Search Configuration"
        config["Configure search parameters\n(from, to, align, etc.)"]
        ranges["Determine ranges to search\n_getRangesToSearch()"]
    end
    
    subgraph "Search Execution"
        pattern["Create search pattern"]
        scan["Memory.scanSync() for each range"]
        process["Process matches"]
        flag["Create flags for matches"]
        format["Format results"]
    end
    
    config --> ranges
    ranges --> pattern
    pattern --> scan
    scan --> process
    process --> flag
    flag --> format
    
    subgraph "Search Types"
        hex["Hex Pattern"]
        strings["Strings"]
        wide["Wide Strings"]
        values["Values (1/2/4/8 bytes)"]
        instances["ObjC/Java Instances"]
    end
    
    hex --> pattern
    strings --> pattern
    wide --> pattern
    values --> pattern
    instances --> process
```

Sources: [src/agent/lib/search.ts:9-282]()

### String Finder

The `StringFinder` class in `search.ts` is specifically designed to efficiently find strings in memory. It works by scanning memory blocks and detecting valid string patterns.

```javascript
// String finding process:
1. Iterate through memory blocks
2. For each byte, check if it's a printable character
3. Accumulate characters into a potential string
4. When a null byte is encountered, save the completed string
5. Return all found strings meeting minimum/maximum length criteria
```

Sources: [src/agent/lib/search.ts:79-125]()

## Memory Protection

r2frida allows changing memory protection flags (read/write/execute) for memory regions using the `changeMemoryProtection` function.

The function takes an address, size, and protection string (e.g., "rwx", "r--") and applies the new protection using Frida's `Memory.protect` API.

```javascript
// Example of protection change process:
1. Parse address, size, and protection flags
2. Convert address string to pointer
3. Evaluate size expression
4. Call Memory.protect() with the parameters
```

Sources: [src/agent/lib/debug/memory.ts:36-45](), [src/agent/lib/utils.ts:153-164]()

## Utilities for Memory Operations

r2frida includes several utility functions that support memory operations:

| Utility Function | Description |
|-----------------|-------------|
| `hexPtr` | Format a pointer as a hex string |
| `padPointer` | Pad a pointer value to consistent width |
| `rwxstr` | Convert numeric protection flags to string (e.g., "rwx") |
| `rwxint` | Convert string protection flags to numeric value |
| `toHexPairs` | Convert raw bytes to hex pairs for display |
| `byteArrayToHex` | Convert a byte array to hex string |
| `renderEndian` | Handle endianness in value representation |
| `getPtr` | Resolve various pointer formats (addresses, symbols, etc.) |

These utilities help format data, convert between different representations, and resolve pointers across the codebase.

Sources: [src/agent/lib/utils.ts:28-126](), [src/agent/lib/utils.ts:149-264]()

## Integration with Other Systems

Memory operations integrate with several other r2frida systems:

1. **IO Plugin**: Memory operations form the core of the IO plugin that bridges radare2 and Frida
2. **Debug Features**: Memory operations support breakpoints, watchpoints, and tracing
3. **Command System**: Memory commands are exposed through the r2frida command interface
4. **Information Gathering**: Memory operations help collect information about the target process
5. **Platform Support**: Memory operations adapt to platform-specific requirements

```mermaid
graph TD
    subgraph "Memory Operations"
        read["Read Operations"]
        write["Write Operations"]
        search["Search Operations"]
        alloc["Allocation"]
        prot["Protection Changes"]
    end
    
    subgraph "Related Systems"
        io["IO Plugin"]
        debug["Debug Features"]
        cmd["Command System"]
        info["Information Gathering"]
        platform["Platform Support"]
    end
    
    read --> io
    write --> io
    search --> cmd
    alloc --> cmd
    prot --> debug
    
    io --> cmd
    debug --> cmd
    info --> cmd
    platform --> read
    platform --> write
```

Sources: [src/agent/io.ts:1-120](), [src/agent/lib/debug/memory.ts:1-258](), [src/agent/lib/search.ts:1-381](), [src/agent/lib/debug/interceptor.ts:1-155]()

## Memory Operation Performance Considerations

Memory operations in r2frida include several optimizations:

1. **Cached Ranges**: Memory ranges can be cached to avoid repeated enumeration
2. **Safe Reading**: Optional safety checks to prevent crashes when reading invalid memory
3. **Volatile Reading**: Special handling for memory that might change during reads
4. **Memory Protection**: Automatic handling of executable memory when patching
5. **Squashed Ranges**: Contiguous memory ranges with the same properties are combined to reduce complexity

```javascript
// Examples of performance optimizations:
- Caching memory ranges: cachedRanges used in io.ts
- Safe reading: config.getBoolean('io.safe') to check before reading
- Memory patching: Memory.patchCode() for executable memory
- Range squashing: _squashRanges() to combine similar ranges
```

Sources: [src/agent/io.ts:7-12](), [src/agent/io.ts:32-50](), [src/agent/io.ts:104-111](), [src/agent/lib/debug/memory.ts:225-258]()

---

# Page: File System Access

# File System Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/lib/base64.ts](src/agent/lib/base64.ts)
- [src/agent/lib/fs.ts](src/agent/lib/fs.ts)
- [src/agent/lib/sys.ts](src/agent/lib/sys.ts)

</details>



This page documents how r2frida provides access to the target process's file system. The file system functionality enables users to navigate directories, read files, and manipulate file descriptors within the context of the target process.

For information about memory operations, see [Memory Operations](#4.5). For information about platform-specific features, see [Platform Support](#4.7).

## Overview of File System Access

r2frida allows users to interact with the file system of the target process through a set of commands and API functions. This provides the ability to browse directories, read files, and manage file descriptors, all from within the target process's context.

```mermaid
graph TD
    subgraph "r2frida Command System"
        cmdHandler["Command Handlers"]
        fsCommands["File System Commands"]
    end
    
    subgraph "File System Access Layer"
        fridaFS["FridaFS Class"]
        pathTransform["PathTransform Classes"]
        posixAPI["PosixFSApi Class"]
    end
    
    subgraph "Native File System"
        sysFunc["System Functions"]
        fileDesc["File Descriptors"]
        filesDir["Files & Directories"]
    end
    
    cmdHandler --> fsCommands
    fsCommands --> fridaFS
    fridaFS --> pathTransform
    fridaFS --> posixAPI
    posixAPI --> sysFunc
    sysFunc --> fileDesc
    sysFunc --> filesDir
```

Sources: [src/agent/lib/fs.ts:63-128]()

## Core Components

The file system access functionality in r2frida is built around several key components:

### FridaFS Class

The `FridaFS` class is the core component that provides file system operations. It uses the `PosixFSApi` class to interact with the native file system and supports path transformations for platform-specific behavior.

### PathTransform System

r2frida implements a path transformation system to handle virtual paths and platform-specific path mappings, particularly for iOS. The system includes:

- `PathTransform`: Base class for path transformations
- `NULLTransform`: Default implementation that doesn't modify paths
- `IOSPathTransform`: iOS-specific path transformation (imported from darwin/index.js)

### PosixFSApi Class

This class wraps native POSIX file system functions using Frida's NativeFunction to interact with the underlying file system.

```mermaid
classDiagram
    class "FridaFS" {
        -_api: PosixFSApi
        -_transform: PathTransform
        +exist(srcPath): boolean
        +ls(srcPath): string
        +cat(srcPath, mode, offset, size): string
        +open(srcPath): string
        +transformVirtualPath(srcPath): string
    }
    
    class "PathTransform" {
        -_virtualDirs: Object
        -_mappedPrefixes: Array
        +toActual(virtualPath): string|null
        +getVirtualDir(virtualPath): Array
    }
    
    class "NULLTransform" {
        +toActual(virtualPath): string
    }
    
    class "IOSPathTransform" {
        // iOS-specific implementation
    }
    
    class "PosixFSApi" {
        -_api: Object
        +opendir(srcPath): Pointer
        +readdir(dir, entryBuf, resultPtr): DirEnt
        +closedir(dir): number
        +fopen(srcPath, mode): Pointer
        +fclose(f): number
        +fread(buf, size, nitems, f): number
        +fseek(f, offset, whence): number
        +getFileSize(srcPath): number
    }
    
    class "DirEnt" {
        +type: any
        +name: string
    }
    
    PathTransform <|-- NULLTransform
    PathTransform <|-- IOSPathTransform
    FridaFS --> PathTransform
    FridaFS --> PosixFSApi
    PosixFSApi --> DirEnt
```

Sources: [src/agent/lib/fs.ts:144-449]()

## File System Commands

r2frida provides a set of commands to interact with the file system. These commands are exposed to the user through the command system and are implemented as functions in the fs.ts module.

| Command | Function | Description |
|---------|----------|-------------|
| `:ls [path]` | `fsList` | List files and directories |
| `:cat [path]` | `fsCat` | Display file contents |
| `:get [path] [offset] [size]` | `fsGet` | Get file contents with options for offset and size |
| `:open [path]` | `fsOpen` | Open a file and return its size |
| `:cd [path]` | `chDir` | Change current directory |
| `:pwd` | `getCwd` | Get current working directory |
| `:fd` | `listFileDescriptors` | List file descriptors |
| `:fdc [fd]` | `closeFileDescriptors` | Close a file descriptor |

Sources: [src/agent/lib/fs.ts:63-109](), [src/agent/lib/fs.ts:552-609]()

## Implementation Details

### Path Handling

r2frida implements several path handling mechanisms:

1. **Path Normalization**: The `normalize` function ensures paths are in a consistent format.
2. **Path Transformation**: The `PathTransform` class and its subclasses convert between virtual and actual file paths.
3. **Base64 Path Handling**: The `_debase` function allows paths to be specified in base64 encoding.

```mermaid
flowchart TD
    input["Input Path"]
    debase["_debase()"]
    normalize["normalize()"]
    transform["PathTransform.toActual()"]
    actual["Actual Path"]
    
    input --> debase
    debase --> normalize
    normalize --> transform
    transform --> actual
    
    subgraph "Platform Specific"
        nullTransform["NULLTransform.toActual()"]
        iosTransform["IOSPathTransform.toActual()"]
    end
    
    transform --> nullTransform
    transform --> iosTransform
```

Sources: [src/agent/lib/fs.ts:130-135](), [src/agent/lib/fs.ts:296-327](), [src/agent/lib/fs.ts:611-621]()

### Directory Listing

The directory listing functionality is implemented through the `ls` method of the `FridaFS` class. It uses the POSIX `opendir` and `readdir` functions to iterate through directory entries.

The implementation handles both actual file system paths and virtual paths, providing a consistent interface for directory listing regardless of the path type.

Sources: [src/agent/lib/fs.ts:159-184]()

### File Reading

File reading is implemented in the `cat` method of the `FridaFS` class. It supports:

1. Reading entire files or specific ranges (using offset and size parameters)
2. Different output formats (hex or UTF-8)
3. Handling large files by limiting the maximum read size

The implementation uses POSIX `fopen`, `fread`, and `fclose` functions to read file data.

Sources: [src/agent/lib/fs.ts:186-226]()

## Platform-Specific Considerations

### Platform Detection and Adaptation

r2frida adapts its file system access implementation based on the target platform:

1. It uses different directory entry (dirent) and stat structure specifications for different operating systems and architectures.
2. It provides platform-specific path transformation, particularly for iOS.
3. It adjusts the way system functions are resolved and called based on the platform.

```mermaid
flowchart TD
    platform["Process.platform"]
    
    platform -- "darwin" --> darwinSpecs["Darwin/macOS Specs"]
    platform -- "linux" --> linuxSpecs["Linux Specs"]
    platform -- "windows" --> windowsSpecs["Windows Specs"]
    
    platform -- "iOS detected" --> iosTransform["IOSPathTransform"]
    platform -- "Other platforms" --> nullTransform["NULLTransform"]
    
    darwinSpecs --> direntSpec["direntSpec"]
    linuxSpecs --> direntSpec
    windowsSpecs --> direntSpec
    
    darwinSpecs --> statSpec["statSpec"]
    linuxSpecs --> statSpec
    windowsSpecs --> statSpec
```

Sources: [src/agent/lib/fs.ts:11-61](), [src/agent/lib/fs.ts:256-265]()

### iOS Path Transformation

For iOS, r2frida implements special path transformation through the `IOSPathTransform` class. This allows it to handle iOS-specific path structures and limitations, mapping between virtual paths that users interact with and actual paths in the iOS file system.

Sources: [src/agent/lib/fs.ts:256-260]()

## File Descriptor Operations

r2frida provides capabilities to list and manipulate file descriptors in the target process:

### Listing File Descriptors

The `listFileDescriptors` function iterates through possible file descriptor values (0-1023) and checks if they are valid using the `fstat` system call. For each valid file descriptor, it attempts to retrieve the associated file path.

On Linux, it uses the `/proc/[pid]/fd/[fd]` symlinks to get the file path.
On macOS, it uses the `fcntl` function with `F_GETPATH` command.

### Closing File Descriptors

The `closeFileDescriptors` function allows closing specific file descriptors using the `close` system call.

Sources: [src/agent/lib/fs.ts:552-609]()

## Native System Function Integration

r2frida's file system access relies on several native system functions, which are imported from the `sys.ts` module:

| Function | Purpose |
|----------|---------|
| `_readlink` | Reads the value of a symbolic link |
| `_fstat` | Gets information about a file descriptor |
| `_dup2` | Duplicates a file descriptor |
| `_close` | Closes a file descriptor |
| `sym` | Utility function to create NativeFunction wrappers |

These functions are resolved differently depending on the platform (Windows, Linux, macOS).

Sources: [src/agent/lib/sys.ts:1-38](), [src/agent/lib/fs.ts:3]()

## Working with Base64-Encoded Paths

r2frida supports base64-encoded paths using the `_debase` function, which decodes paths that start with `base64:` prefix. This is useful for handling paths with special characters or binary data.

Sources: [src/agent/lib/fs.ts:611-621](), [src/agent/lib/base64.ts:50-89]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/lib/info/classes.ts](src/agent/lib/info/classes.ts)
- [src/agent/lib/java/android.ts](src/agent/lib/java/android.ts)
- [src/agent/lib/java/index.ts](src/agent/lib/java/index.ts)

</details>



This page documents the platform-specific features and implementation details in r2frida. It covers how r2frida supports different operating systems and execution environments, allowing forensic analysis and debugging across various target platforms. For information about building r2frida for different platforms, see [Cross-Platform Building](#5.2).

## Platform Detection and Architecture

r2frida implements a platform-agnostic core with platform-specific extensions to support various operating systems. Platform detection happens during runtime when the Frida agent is injected into a target process.

**Platform Detection Architecture**

```mermaid
graph TD
    subgraph "r2frida Platform Detection"
        agent["Agent Script"]
        detect["Platform Detection"]
        agent --> detect
        
        detect --> javaCheck["JavaAvailable Check"]
        detect --> objcCheck["ObjCAvailable Check"]
        
        javaCheck --> |"true"| androidImpl["Android Implementation"]
        objcCheck --> |"true"| darwinImpl["iOS/Darwin Implementation"]
        
        javaCheck --> |"false"|
        objcCheck --> |"false"| genericImpl["Generic Implementation"]
    end
    
    subgraph "Platform-Specific Features"
        androidImpl --> javaFeatures["Java API Access<br>Android Features"]
        darwinImpl --> objcFeatures["Objective-C API Access<br>iOS/macOS Features"]
        genericImpl --> coreFeatures["Core Features<br>Process Memory<br>System APIs"]
    end
```

The platform detection system relies on Frida's built-in global variables to determine the environment:
- `JavaAvailable`: Indicates if Java/Android APIs are available
- `ObjCAvailable`: Indicates if Objective-C/iOS/macOS APIs are available

Sources: [src/agent/lib/java/index.ts:4](src/agent/lib/java/index.ts:4), [src/agent/lib/info/classes.ts:1-2](src/agent/lib/info/classes.ts:1-2)

## Supported Platforms

r2frida can operate on a variety of platforms thanks to Frida's cross-platform capabilities. Here's a breakdown of the supported platforms and their specific features:

| Platform | Runtime Environment | Special Features |
|----------|---------------------|-----------------|
| Android  | Java Virtual Machine | Java class enumeration, method hooking, package inspection |
| iOS/macOS | Objective-C Runtime | Objective-C class enumeration, method tracing, instance inspection |
| Linux    | Native              | Process memory operations, function hooking |
| Windows  | Native              | Process memory operations, function hooking |

### Android Support

r2frida provides extensive support for analyzing Android applications through Frida's Java API.

**Android-Specific Features**

```mermaid
graph LR
    subgraph "r2frida Android Support"
        javaAPI["JavaAvailable"]
        javaAPI --> javaPerform["javaPerform()"]
        
        javaPerform --> classList["listJavaClassesJson()"]
        javaPerform --> methodTrace["traceJava()"]
        javaPerform --> methodIntercept["interceptRetJava()"]
        javaPerform --> pkgInfo["getPackageName()"]
        
        classList --> classes["Java Classes"]
        methodTrace --> methods["Java Methods"]
        methodIntercept --> hooks["Method Hooks"]
        pkgInfo --> package["Package Info"]
    end
```

Key Android features include:
- Java class enumeration and inspection
- Java method tracing and interception
- Android package information retrieval
- UI interaction (alerts and dialogs)

Sources: [src/agent/lib/java/index.ts:4-314](src/agent/lib/java/index.ts:4-314), [src/agent/lib/java/android.ts:1-68](src/agent/lib/java/android.ts:1-68)

### iOS/macOS (Darwin) Support

For iOS and macOS applications, r2frida leverages Frida's Objective-C bridge to interact with the Objective-C runtime.

**iOS/macOS-Specific Features**

```mermaid
graph LR
    subgraph "r2frida iOS/macOS Support"
        objcAPI["ObjCAvailable"]
        
        objcAPI --> classList["ObjC.enumerateLoadedClasses()"]
        objcAPI --> methodAccess["ObjC.classes[className]"]
        objcAPI --> instanceSearch["searchInstancesJson()"]
        
        classList --> classes["ObjC Classes"]
        methodAccess --> methods["ObjC Methods"]
        instanceSearch --> instances["ObjC Instances"]
    end
```

Key iOS/macOS features include:
- Objective-C class enumeration 
- Method listing and hooking
- Instance search and inspection
- Protocol listing

Sources: [src/agent/lib/info/classes.ts:1-388](src/agent/lib/info/classes.ts:1-388)

## Cross-Platform Implementation

r2frida has a unified command interface that adapts to the target platform, providing consistent functionality regardless of the underlying system.

**Command Abstraction Layer**

```mermaid
graph TD
    subgraph "r2frida Command Layer"
        cmd["r2frida Command"]
        platformCheck["Platform Detection"]
        
        cmd --> platformCheck
        
        platformCheck --> |"Android"| javaImpl["Java Implementation"]
        platformCheck --> |"iOS/macOS"| objcImpl["ObjC Implementation"] 
        platformCheck --> |"Other"| genericImpl["Generic Implementation"]
        
        javaImpl --> result["Command Result"]
        objcImpl --> result
        genericImpl --> result
    end
```

For example, when listing classes with the `ic` command:
- On Android, it lists Java classes
- On iOS/macOS, it lists Objective-C classes
- On other platforms, it may provide limited or alternative functionality

Sources: [src/agent/lib/info/classes.ts:8-23](src/agent/lib/info/classes.ts:8-23)

## Platform-Specific Commands

r2frida provides platform-specific commands to leverage the unique capabilities of each supported platform:

### Android/Java Commands

| Command | Description | Function |
|---------|-------------|----------|
| `icj` | List Java classes (JSON) | `listJavaClassesJson()` |
| `icL` | List Java class loaders | `listClassesLoaders()` |
| `ic*` | List Java classes (r2 commands) | `listClassesR2()` |
| `icN` | List classes with native methods | `listClassesNatives()` |
| `dt java:className.method` | Trace Java method | `traceJava()` |
| `ire java:class.method` | Intercept method return | `interceptRetJava()` |

Sources: [src/agent/lib/java/index.ts:152-269](src/agent/lib/java/index.ts:152-269)

### iOS/macOS/Objective-C Commands

| Command | Description | Function |
|---------|-------------|----------|
| `ic` | List Objective-C classes | `listClassesLoaded()` |
| `icw` | Find class where | `listClassesWhere()` |
| `icm` | List class methods | `listClassMethods()` |
| `ich` | Generate class hooking commands | `listClassesHooks()` |
| `iP` | List protocols | `listProtocols()` |
| `ii` | List instances of class | `searchInstancesJson()` |

Sources: [src/agent/lib/info/classes.ts:183-387](src/agent/lib/info/classes.ts:183-387)

## Unified Platform Interfaces

To provide a consistent user experience across different platforms, r2frida implements abstraction interfaces that unify platform-specific behaviors:

**Class Listing Interface**

```mermaid
graph TD
    subgraph "Class Listing Implementation"
        command["ic Command"]
        
        command --> platformCheck["Platform Check"]
        
        platformCheck --> |"JavaAvailable"| javaImpl["listJavaClassesJson()"]
        platformCheck --> |"ObjCAvailable"| objcImpl["ObjC.enumerateLoadedClassesSync()"]
        platformCheck --> |"Not Available"| empty["Return Empty"]
        
        javaImpl --> result["Command Output"]
        objcImpl --> result
        empty --> result
    end
```

This unified approach ensures commands work seamlessly across platforms while utilizing platform-specific APIs when available.

Sources: [src/agent/lib/info/classes.ts:307-359](src/agent/lib/info/classes.ts:307-359)

## Performance Considerations

Platform-specific implementations may have different performance characteristics. For example, on Android, Java method tracing can be more resource-intensive than native code tracing.

The `javaPerform()` function has configuration options that affect performance:

```typescript
export function javaPerform(fn: any): void {
    if (config.getBoolean('java.wait')) {
        return Java.perform(fn);
    }
    return Java.performNow(fn);
}
```

This allows users to choose between `Java.perform()` (which waits for the Java VM to be ready) and `Java.performNow()` (which executes immediately but might fail if the VM isn't ready).

Sources: [src/agent/lib/java/index.ts:152-157](src/agent/lib/java/index.ts:152-157)

## Platform Detection Best Practices

When developing r2frida scripts or commands that need to work cross-platform:

1. Always check platform availability first:
   ```javascript
   if (JavaAvailable) {
       // Android-specific code
   } else if (ObjCAvailable) {
       // iOS/macOS-specific code
   } else {
       // Generic implementation
   }
   ```

2. Provide fallback implementations for unsupported platforms when possible
3. Use r2frida's platform abstraction functions rather than direct Frida APIs

Sources: [src/agent/lib/info/classes.ts:8-23](src/agent/lib/info/classes.ts:8-23), [src/agent/lib/info/classes.ts:55-68](src/agent/lib/info/classes.ts:55-68)

## Cross-Platform Example: Listing Classes

Below is an example of how platform support is implemented for the class listing feature:

```typescript
export function listClassesLoadedJson(args: string[]) {
    if (JavaAvailable) {
        return listJavaClassesJson(args);
    }
    if (ObjCAvailable) {
        return JSON.stringify(ObjC.enumerateLoadedClassesSync());
    }
}
```

This function checks for platform availability and calls the appropriate implementation for each supported platform.

Sources: [src/agent/lib/info/classes.ts:8-15](src/agent/lib/info/classes.ts:8-15)

## Platform-Specific Limitations

Each platform has certain limitations that users should be aware of:

| Platform | Limitations |
|----------|-------------|
| Android  | - Some Java methods may not be accessible<br>- Performance impact when tracing many Java methods<br>- Limited access to system classes on newer Android versions |
| iOS/macOS | - Some methods might be swizzled or obfuscated<br>- Newer iOS versions have additional security that might limit access |
| Linux    | - Some system calls might be restricted depending on permissions |
| Windows  | - Limited support for certain system components |

Understanding these limitations can help users develop more effective analysis strategies for specific target platforms.

Sources: [src/agent/lib/java/index.ts:6-32](src/agent/lib/java/index.ts:6-32), [src/agent/lib/info/classes.ts:54-68](src/agent/lib/info/classes.ts:54-68)

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autogen.sh](autogen.sh)
- [configure.bat](configure.bat)
- [plugins/cmodule-hello.c](plugins/cmodule-hello.c)
- [plugins/echo-log.js](plugins/echo-log.js)
- [plugins/example.js](plugins/example.js)
- [plugins/gnuboy.js](plugins/gnuboy.js)
- [plugins/hook-urls.js](plugins/hook-urls.js)
- [plugins/libc.js](plugins/libc.js)
- [plugins/qemu.js](plugins/qemu.js)
- [src/agent/plugin.ts](src/agent/plugin.ts)

</details>



This page documents the plugin system of r2frida, which allows extending r2frida functionality through custom JavaScript (or C) plugins. The plugin system provides a way to add new commands and features without modifying the core codebase.

For information about the overall agent architecture, see [Agent System](#4).

## Overview

The r2frida plugin system enables users to create reusable extensions that can be loaded at runtime. Plugins can introduce new commands, hook into process memory operations, interact with the host r2 instance, and more. They are typically written in JavaScript (or TypeScript) and can be loaded directly from the r2frida command line.

```mermaid
graph TD
    subgraph "r2frida Plugin System"
        r2frida["r2frida Agent"]
        pluginRegistry["Plugin Registry"]
        commandHandler["Command Handler"]
        
        r2frida --> pluginRegistry
        r2frida --> commandHandler
        pluginRegistry --> commandHandler
    end
    
    subgraph "Plugins"
        echo["echo plugin"]
        hookurl["hookurl plugin"]
        libc["libc plugin"]
        gnuboy["gnuboy plugin"]
        custom["Custom plugins"]
    end
    
    subgraph "User Interface"
        loadCmd[":. plugin.js"]
        unloadCmd[":.-plugin"]
        executeCmd[":plugin args"]
    end
    
    loadCmd --> pluginRegistry
    unloadCmd --> pluginRegistry
    executeCmd --> commandHandler
    
    pluginRegistry --> echo
    pluginRegistry --> hookurl
    pluginRegistry --> libc
    pluginRegistry --> gnuboy
    pluginRegistry --> custom
```

Sources: [src/agent/plugin.ts:1-85](src/agent/plugin.ts:1-85)

## Plugin Architecture

The plugin system consists of three main components:

1. **Plugin Registry**: Stores references to all registered plugin handlers
2. **Command Handler System**: Routes commands to the appropriate plugin handler
3. **Plugin API**: Exposes r2frida functionality to plugins

```mermaid
graph LR
    subgraph "Plugin Registration"
        pluginRegister["r2frida.pluginRegister()"]
        pluginUnregister["r2frida.pluginUnregister()"]
        registry["commandHandlers{}"]
        
        pluginRegister --> registry
        pluginUnregister --> registry
    end
    
    subgraph "Command Processing"
        cmdHandler["commandHandler()"]
        pluginHandler["Plugin Handler Function"]
        registry --> cmdHandler
        cmdHandler --> pluginHandler
    end
    
    subgraph "Plugin API"
        r2fridaAPI["r2frida API Object"]
        hookedIO["hookedRead/Write"]
        hostCmds["hostCmd/hostCmds"]
        logs["logs[]"]
        
        r2fridaAPI --> hookedIO
        r2fridaAPI --> hostCmds
        r2fridaAPI --> logs
    end
    
    pluginHandler --> r2fridaAPI
```

Sources: [src/agent/plugin.ts:1-31](src/agent/plugin.ts:1-31), [src/agent/plugin.ts:36-85](src/agent/plugin.ts:36-85)

## Plugin Registration and Lifecycle

When r2frida loads a plugin, the plugin registers itself with the plugin system. The plugin system maintains a registry of all loaded plugins and their command handlers.

### Plugin Registration Process

1. A plugin is loaded using the `:. filename.js` command
2. The plugin calls `r2frida.pluginRegister(name, handler)` to register itself
3. The plugin handler is added to the command handlers registry
4. When a command is issued with `:name args`, the plugin's handler is called with the arguments

A plugin can be unregistered using the `:.-name` command, which calls `r2frida.pluginUnregister(name)` internally.

Sources: [src/agent/plugin.ts:3-18](src/agent/plugin.ts:3-18), [plugins/example.js:1-12](plugins/example.js:1-12)

## Plugin API

Plugins have access to the `r2frida` object, which provides the following capabilities:

| API Member | Type | Description |
|------------|------|-------------|
| `version` | string | Current version of r2frida |
| `pluginRegister` | function | Register a new plugin |
| `pluginUnregister` | function | Unregister a plugin |
| `pluginList` | function | List all registered plugins |
| `hookedRead` | function | Custom memory read handler |
| `hookedWrite` | function | Custom memory write handler |
| `hookedRanges` | function | Custom memory ranges handler |
| `hookedScan` | function | Custom memory scan handler |
| `offset` | string | Current offset |
| `logs` | array | Log messages array |
| `hostCmd` | function | Execute r2 command and get result |
| `hostCmds` | function | Execute multiple r2 commands |
| `hostCmdj` | function | Execute r2 command and parse JSON result |
| `log` | function | Log a message |
| `emit` | function | Emit an event |
| `puts` | function | Print to console |

Sources: [src/agent/plugin.ts:36-85](src/agent/plugin.ts:36-85)

## Creating Plugins

Creating a r2frida plugin involves registering a command handler function that processes commands and returns results. Below is the basic structure of a plugin:

```javascript
// Register a plugin named 'example'
r2frida.pluginRegister('example', function(name) {
  // Only handle commands for this plugin
  if (name === 'example') {
    // Return a function that processes arguments
    return function(args) {
      // Process the arguments and return a result
      return 'Processing args: ' + args.join(' ');
    }
  }
});
```

### Plugin Handler Structure

The plugin registration requires two nested functions:

1. **Outer Function**: Takes the command name and determines if this plugin should handle it
2. **Inner Function**: Takes the command arguments and performs the actual operation

This design allows the command system to efficiently route commands to the appropriate plugin handler.

Sources: [plugins/example.js:4-11](plugins/example.js:4-11), [plugins/echo-log.js:6-17](plugins/echo-log.js:6-17)

## Using I/O Hooks

Plugins can intercept and customize memory operations by setting the `hookedRead` and `hookedWrite` functions. This allows plugins to present virtual memory views or interact with external systems.

```mermaid
graph TD
    subgraph "Memory I/O Flow"
        ioCommand["Memory I/O Command"]
        checkHooks["Check for I/O Hooks"]
        standardIO["Standard Process Memory I/O"]
        customIO["Custom Plugin I/O Handler"]
        
        ioCommand --> checkHooks
        checkHooks -->|"No hooks"| standardIO
        checkHooks -->|"Hooks present"| customIO
    end
    
    subgraph "Plugin I/O Hooks"
        setHook["Set hookedRead/Write"]
        clearHook["Clear hooks"]
        
        setHook --> customIO
        clearHook --> standardIO
    end
```

The Gnuboy and QEMU plugins demonstrate how to implement custom memory I/O handlers:

Sources: [plugins/gnuboy.js:96-112](plugins/gnuboy.js:96-112), [plugins/qemu.js:36-49](plugins/qemu.js:36-49)

## Example Plugins

r2frida comes with several example plugins that demonstrate different capabilities:

### 1. Echo Plugin

A simple plugin that logs messages:

```javascript
r2frida.pluginRegister('echo', function(name) {
  if (name === 'echo') {
    return function(args) {
      const message = args.join(' ');
      r2frida.log(message);
      return '';
    }
  }
});
```

Used with: `:echo Hello World`

Sources: [plugins/echo-log.js:6-17](plugins/echo-log.js:6-17)

### 2. Libc Plugin

Provides access to libc functions:

```javascript
var libcCommands = {
  'getuid': sym('getuid', 'int', []),
  'getgid': sym('getgid', 'int', []),
  'setuid': sym('setuid', 'int', ['int']),
  // ...
};

r2frida.pluginRegister('libc', function(name) {
  if (name === 'libc') {
    return function(args) {
      // ...
      return libcCommands[command].apply(null, args);
    }
  }
});
```

Used with: `:libc getuid`

Sources: [plugins/libc.js:13-41](plugins/libc.js:13-41)

### 3. Gnuboy Plugin

A complex plugin for interacting with a Gameboy emulator:

```javascript
r2frida.pluginRegister('gb', function(name) {
  if (name === 'gb') {
    return function(args) {
      // Process various Gameboy-related commands
      switch(command) {
        case 'io':
          r2frida.hookedRead = hookedRead;
          r2frida.hookedWrite = hookedWrite;
          return 'io is hooked now';
          // ...
      }
    }
  }
});
```

Used with: `:gb io`, `:gb cpu`, `:gb step`, etc.

Sources: [plugins/gnuboy.js:185-230](plugins/gnuboy.js:185-230)

### 4. Hook URLs Plugin

Hooks NSURL methods to extract and process URLs:

```javascript
r2frida.pluginRegister('hookurl', hookUrl);

function hookUrl (command) {
  return (command === 'hookurl')
    ? hookUrlCommand: undefined;
}

function hookUrlCommand(args) {
  // Process URL-related commands
  // ...
}
```

Used with: `:hookurl urls`, `:hookurl qrs`

Sources: [plugins/hook-urls.js:4-38](plugins/hook-urls.js:4-38)

## Using Plugins

### Loading Plugins

Plugins can be loaded using the `:. filename.js` command:

```
[r2frida]> :. plugins/example.js
```

### Listing Plugins

To list all loaded plugins:

```
[r2frida]> :.
```

### Unloading Plugins

To unload a plugin:

```
[r2frida]> :.-plugin_name
```

### Executing Plugin Commands

To execute a plugin command:

```
[r2frida]> :plugin_name argument1 argument2
```

Sources: [plugins/example.js:1-2](plugins/example.js:1-2)

## Best Practices

When creating r2frida plugins, consider these best practices:

1. **Unique Command Names**: Choose unique plugin names to avoid conflicts with other plugins or built-in commands
2. **Error Handling**: Implement proper error handling to avoid crashes
3. **Help Text**: Provide clear help text when a plugin is called without arguments
4. **Clean Unregistration**: Ensure plugins can be safely unregistered
5. **Modular Design**: Keep plugins focused on specific functionality
6. **Documentation**: Include comments that explain your plugin's usage

Sources: [plugins/gnuboy.js:70-91](plugins/gnuboy.js:70-91), [plugins/qemu.js:22-26](plugins/qemu.js:22-26)

## Advanced Features

### Native Functions

Plugins can use Frida's `NativeFunction` to call native functions from the target process:

```javascript
function sym(name, ret, arg) {
  try {
    return new NativeFunction(Module.findExportByName(null, name), ret, arg);
  } catch (e) {
    console.error(name, ':', e);
  }
}

var libcCommands = {
  'getuid': sym('getuid', 'int', []),
  // ...
};
```

Sources: [plugins/libc.js:5-11](plugins/libc.js:5-11)

### Interacting with radare2

Plugins can execute radare2 commands using `r2frida.hostCmd`, `r2frida.hostCmds`, and `r2frida.hostCmdj`:

```javascript
r2frida.hostCmd('pqz@s:' + url).then(res => {
  console.error('WINS', res);
  resolve('Smile');
}).catch(reject);
```

Sources: [plugins/hook-urls.js:20-24](plugins/hook-urls.js:20-24)

## Conclusion

The r2frida plugin system provides a powerful way to extend functionality through JavaScript plugins. By leveraging the r2frida API, plugins can interact with the target process, modify memory operations, execute radare2 commands, and implement custom features.

For more information about the overall agent architecture, refer to the [Agent System](#4) page.

---

# Page: Building r2frida

# Building r2frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [config.h.w64](config.h.w64)
- [configure](configure)
- [configure.acr](configure.acr)
- [make.bat](make.bat)
- [test/db/extras/version](test/db/extras/version)

</details>



This page explains how to build r2frida from source code. It covers the build process across different platforms, dependencies, configuration options, and installation steps. For detailed information about using r2frida after installation, see the [Overview](#1) page.

## Build System Overview

r2frida uses different build systems depending on the target platform:

1. **Unix-like systems** (Linux, macOS): Uses a Makefile with a configuration script
2. **Windows**: Uses a batch script (`make.bat`)
3. **Mobile platforms** (Android, iOS): Requires special build procedures in the Makefile

The build system needs to compile both the C-based plugin (`io_frida.so`/`.dll`/`.dylib`) and the TypeScript agent, which gets bundled into the plugin.

```mermaid
graph TD
    subgraph "Build System Components"
        config["./configure"]
        makefile["Makefile"]
        makebat["make.bat"]
        r2compile["r2frida-compile"]
    end
    
    subgraph "Dependencies"
        r2["radare2"]
        frida["Frida SDK"]
        nodejs["Node.js / npm"]
        compiler["C Compiler"]
    end
    
    subgraph "Build Outputs"
        plugin["io_frida.so/dll/dylib"]
        agent["_agent.js"]
        tool["r2frida-compile"]
    end
    
    config --> makefile
    makefile --> frida
    makefile --> tool
    makefile --> agent
    makefile --> plugin
    makebat --> frida
    makebat --> agent
    makebat --> plugin
    
    r2 --> makefile
    r2 --> makebat
    nodejs --> agent
    compiler --> plugin
    compiler --> tool
    frida --> plugin
    
    tool --> agent
```

Sources: [Makefile:175-181](), [make.bat:57-108]()

## Build Dependencies

Before building r2frida, you need to install the following dependencies:

| Dependency | Purpose | Required By |
|------------|---------|-------------|
| radare2    | Base framework | All components |
| C compiler (gcc/clang) | Compiling C code | io_frida plugin |
| pkg-config | Finding library paths | Build system |
| git        | Source code management | Build system |
| curl or wget | Downloading Frida SDK | Build system |
| xz         | Extracting Frida SDK | Build system |
| Node.js & npm | Compiling agent TypeScript | Agent (unless using precompiled) |

The build system automatically downloads the Frida SDK, which is a core dependency.

Sources: [configure:232-501](), [Makefile:390-407]()

## Build Process Flow

The build process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Configure as "./configure"
    participant Make as "make"
    participant SDK as "Frida SDK"
    participant Agent as "TypeScript Agent"
    participant R2Compile as "r2frida-compile"
    participant Plugin as "io_frida plugin"
    
    User->>Configure: ./configure
    Configure->>User: config.mk & config.h
    User->>Make: make
    Make->>SDK: Download if missing
    Make->>R2Compile: Build r2frida-compile
    Make->>Agent: Compile TypeScript to JavaScript
    Agent->>Agent: Generate _agent.h
    Make->>Plugin: Compile C code
    Plugin->>Plugin: Link with Frida SDK
    Make->>User: io_frida.so/dll/dylib
    User->>Make: make install
    Make->>User: Install files
```

Sources: [Makefile:175-245](), [make.bat:57-112]()

## Building on Unix-like Systems

### Prerequisites

Ensure you have the following installed:
- radare2
- pkg-config
- build-essential (gcc, make)
- curl or wget
- git
- xz-utils
- Node.js and npm (unless using precompiled agent)

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/nowsecure/r2frida
   cd r2frida
   ```

2. Run the configuration script:
   ```
   ./configure
   ```

3. Build r2frida:
   ```
   make
   ```

4. Install (system-wide or user):
   ```
   sudo make install     # System-wide
   make user-install     # User-only
   ```

### Configuration Options

You can customize the build with various options passed to `./configure`:

| Option | Description |
|--------|-------------|
| `--prefix=DIR` | Set installation prefix (default: /usr/local) |
| `--with-precompiled-agent` | Use precompiled agent instead of building it |

Sources: [configure:119-168](), [Makefile:331-372]()

## Building on Windows

### Prerequisites

- Visual Studio with C/C++ compiler
- radare2 for Windows
- git
- PowerShell

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/nowsecure/r2frida
   cd r2frida
   ```

2. Open a Visual Studio Developer Command Prompt

3. Run the build script:
   ```
   make.bat
   ```

4. The script will:
   - Download the Frida SDK for Windows
   - Build r2frida-compile.exe
   - Compile the agent
   - Build io_frida.dll
   - Create a distribution ZIP file
   - Install to the radare2 plugins directory

Sources: [make.bat:1-137]()

## Building for Mobile Platforms

### Android

r2frida supports building for Android ARM and ARM64 architectures:

```
make android
```

This will:
1. Download radare2 Android libraries
2. Build for ARM64 using the NDK
3. Build for ARM using the NDK
4. Create output files in /tmp/

Sources: [Makefile:266-315]()

### iOS

Building for iOS requires macOS with Xcode:

```
make ios
```

This will:
1. Download the r2 iOS SDK
2. Cross-compile r2frida for iOS
3. Create a plugin compatible with jailbroken iOS devices

Sources: [Makefile:194-219]()

## The r2frida-compile Tool

The `r2frida-compile` tool is a key component that compiles the TypeScript agent into JavaScript. It's built during the r2frida build process.

```mermaid
graph LR
    subgraph "r2frida-compile"
        input["Agent TypeScript"]
        compile["TypeScript Compiler"]
        output["_agent.js"]
        header["_agent.h"]
    end
    
    input --> compile
    compile --> output
    output --> header
    
    subgraph "Plugin Build"
        source["io_frida.c"]
        header --> compilation["Compilation"]
        compilation --> plugin["io_frida.so"]
    end
```

The tool handles:
1. Compiling TypeScript to JavaScript
2. Optionally generating a C header file for embedding
3. Optimizing the resulting JavaScript

Sources: [Makefile:385-388](), [make.bat:57-88]()

## Advanced Build Options

### Cross-Compilation

The Makefile supports cross-compilation by setting appropriate environment variables:

```
CC=aarch64-linux-gnu-gcc make
```

### Build with Address Sanitizer

For development and debugging, you can build with Address Sanitizer:

```
make asan
```

Sources: [Makefile:109-115](), [Makefile:222-224]()

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing radare2 | Install radare2 or set correct R2_BASE path |
| Failed to download Frida SDK | Check network connection or download manually |
| Node.js errors | Ensure Node.js and npm are installed |
| Compilation errors | Check compiler and required headers are installed |

## Installation

After building, use one of these commands to install:

1. System-wide installation:
   ```
   sudo make install
   ```

2. User-only installation:
   ```
   make user-install
   ```

3. Symbolic link installation (for development):
   ```
   make symstall      # System-wide symlinks
   make user-symstall # User-only symlinks
   ```

This will install:
- The plugin (`io_frida.so`) to the radare2 plugin directory
- The `r2frida-compile` tool to the radare2 bin directory
- Man pages

Sources: [Makefile:331-372]()

## Packaging and Distribution

r2frida can be packaged in various formats:

- Debian: `make deb`
- Android binaries: `make android STRIP_SYMBOLS=yes`
- Windows ZIP: Created automatically by make.bat

For a complete release build:
```
make release
```

Sources: [Makefile:182-183](), [Makefile:374-376](), [make.bat:115-133]()

---

# Page: Build Dependencies

# Build Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Attic/package.json](Attic/package.json)
- [Makefile](Makefile)
- [make.bat](make.bat)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [test/db/extras/version](test/db/extras/version)

</details>



This page documents the dependencies required to build r2frida from source. If you're looking for how to build r2frida on specific platforms, see [Cross-Platform Building](#5.2). For information on the build compiler utility, see [r2frida-compile](#5.3).

## Core Dependencies

r2frida has two primary dependencies, each with its own set of requirements:

1. **radare2 (r2)**: The reverse engineering framework
2. **Frida**: The dynamic instrumentation toolkit

### radare2

r2frida requires a relatively recent version of radare2. The current build targets r2 version 5.9.4 by default.

Requirements:

- radare2 libraries and headers
- r2pm (radare2 package manager)

The build system checks for radare2's presence and will fail with a clear error message if it cannot be found.

```mermaid
graph TD
    r2frida["r2frida"] --> r2["radare2"]
    r2 --> r2libs["r2 Libraries"]
    r2 --> r2headers["r2 Headers"]
    r2 --> r2pm["r2pm"]
    r2libs --> r_core["r_core"]
    r2libs --> r_io["r_io"]
    r2libs --> r_util["r_util"]
```

Sources: [Makefile:3-105](), [make.bat:13-33]()

### Frida

r2frida depends on Frida's core SDK. The build system automatically downloads the appropriate Frida SDK version for your platform.

Current Frida version: 16.7.9

The Frida SDK is downloaded from:
`https://github.com/frida/frida/releases/download/$(frida_version)/frida-core-devkit-$(frida_version)-$(frida_os_arch).tar.xz`

Sources: [Makefile:6-8](), [Makefile:122-126](), [make.bat:3](), [make.bat:47-54]()

## Build Tools

### Common Build Tools

- **C Compiler**: gcc/clang (Unix/Linux) or cl.exe (Windows)
- **Make**: GNU make or compatible build system
- **Download Tools**: Either wget or curl
- **pkg-config**: For finding library locations and compiler flags

### Node.js Environment

r2frida's agent is written in TypeScript and requires Node.js for the build process:

- **Node.js**: Version 20.0 or higher
- **npm**: For managing JavaScript dependencies

Sources: [package.json:17-19](), [package.json:20-28]()

## Platform Detection & Configuration

The build system automatically detects the host platform and architecture to download the appropriate Frida SDK.

```mermaid
flowchart TD
    start["Build Process Start"] --> detect["Detect Platform & Architecture"]
    detect --> platform{"Platform Type?"}
    platform -- "Windows" --> win["Windows Build (make.bat)"]
    platform -- "macOS" --> mac["macOS Build (.dylib)"]
    platform -- "Linux" --> linux["Linux Build (.so)"]
    platform -- "Android" --> android["Android Build (.so)"]
    platform -- "iOS" --> ios["iOS Build"]
    
    win --> download_win["Download Windows Frida SDK"]
    mac --> download_mac["Download macOS Frida SDK"]
    linux --> download_linux["Download Linux Frida SDK"]
    android --> download_android["Download Android Frida SDK"]
    ios --> download_ios["Download iOS Frida SDK"]
    
    download_win --> compile_win["Compile Windows Plugin"]
    download_mac --> compile_mac["Compile macOS Plugin"]
    download_linux --> compile_linux["Compile Linux Plugin"]
    download_android --> compile_android["Compile Android Plugin"]
    download_ios --> compile_ios["Compile iOS Plugin"]
    
    compile_win --> finalize["Finalize Build"]
    compile_mac --> finalize
    compile_linux --> finalize
    compile_android --> finalize
    compile_ios --> finalize
```

Sources: [Makefile:25-52](), [make.bat:5]()

## Dependencies Table

Here's a comprehensive table of all dependencies required to build r2frida:

| Dependency | Version | Required For | Notes |
|------------|---------|--------------|-------|
| radare2 | ≥ 5.9.4 | Core functionality | Required for all platforms |
| Frida SDK | 16.7.9 | Core functionality | Downloaded automatically |
| C Compiler | - | Building native plugin | gcc/g++ (Unix), cl.exe (Windows) |
| Make | - | Build system | GNU make on Unix/Linux |
| Node.js | ≥ 20.0 | Building agent | For TypeScript compilation |
| wget/curl | - | Downloading dependencies | Either one is sufficient |
| TypeScript | 5.7.2 | Agent development | For type checking |
| frida-compile | 16.2.2 | Agent compilation | Compiles TS to JS |

Sources: [Makefile:4-8](), [package.json:20-28](), [make.bat:3-4]()

## JavaScript Dependencies

The r2frida agent is written in TypeScript and has several JavaScript dependencies:

```mermaid
graph TD
    agent["r2frida-agent"] --> typescript["typescript 5.7.2"]
    agent --> frida_compile["frida-compile 16.2.2"]
    agent --> frida_types["@types/frida-gum 18.8.0"]
    agent --> frida_events["@frida/events 4.0.4"]
    agent --> eslint["eslint and plugins"]
    
    typescript --> node["Node.js ≥20.0"]
    frida_compile --> node
    eslint --> node
```

Sources: [package.json:20-28](), [package-lock.json:11-22]()

## Platform-Specific Dependencies

### Linux

- Standard development tools (`build-essential`)
- Additional handling for musl libc vs glibc

### macOS

- Xcode Command Line Tools
- Additional frameworks:
  - Foundation
  - IOKit (macOS)
  - UIKit (iOS)
  - CoreGraphics (iOS)
  - Security (macOS)
  - AppKit (macOS)

### Windows

- Visual Studio Build Tools with C/C++ compiler
- Windows SDK
- PowerShell (for download scripts)

### Android

- Android NDK
- Additional libraries:
  - android
  - log
  - m (math)

### iOS

- Xcode with iOS SDK
- iOS certificate for signing

Sources: [Makefile:129-173](), [make.bat:8-22]()

## Dependency Management Strategy

r2frida uses a hybrid approach to dependency management:

1. **Native dependencies**:
   - Core dependencies (radare2, Frida) are version-locked
   - The Frida SDK is automatically downloaded during build
   - radare2 is expected to be installed separately

2. **JavaScript dependencies**:
   - Managed via npm
   - Versions are locked in package-lock.json for reproducibility

3. **Platform-specific dependencies**:
   - Build scripts detect and adapt to the platform
   - Special handling for cross-compilation (e.g., for Android, iOS)

```mermaid
flowchart TD
    build["Build Process"] --> check_r2["Check radare2 Installation"]
    build --> download_frida["Download Frida SDK"]
    build --> npm_deps["Install npm Dependencies"]
    
    check_r2 -- "Not Found" --> error_r2["Error: Install radare2"]
    check_r2 -- "Found" --> compile_plugin["Compile IO Plugin"]
    
    download_frida --> extract_frida["Extract Frida SDK"]
    extract_frida --> compile_plugin
    
    npm_deps --> compile_agent["Compile TypeScript Agent"]
    compile_agent --> embed_agent["Embed Agent in Plugin"]
    
    compile_plugin --> embed_agent
    embed_agent --> final["Finalized Plugin"]
```

Sources: [Makefile:175-259](), [make.bat:80-112]()

## Troubleshooting Dependencies

Common dependency issues you might encounter:

1. **Missing radare2**: Ensure radare2 is installed and in your PATH
2. **Node.js version mismatch**: Ensure Node.js ≥ 20.0 is installed
3. **Compiler errors**: Install appropriate development tools for your platform
4. **Download failures**: Check your network connection or use alternative download methods

The build system will generally provide informative error messages when dependencies are missing.

Sources: [Makefile:101-105](), [make.bat:8-12]()

---

# Page: Cross-Platform Building

# Cross-Platform Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [config.h.w64](config.h.w64)
- [dist/build.sh](dist/build.sh)
- [dist/cydia/CONFIG](dist/cydia/CONFIG)
- [make.bat](make.bat)
- [test/db/extras/version](test/db/extras/version)

</details>



This document describes the build system of r2frida, focusing on how to build the project across different operating systems and architectures. For information about general build dependencies, see [Build Dependencies](#5.1), and for packaging information, see [Packaging](#5.4).

## Overview

r2frida supports multiple platforms through a unified build system that handles platform-specific requirements and configurations. The build system detects the host platform, configures appropriate compilers and flags, downloads the correct Frida SDK version, and produces native binary outputs for the target system.

```mermaid
graph TD
    subgraph "Build System Components"
        unix["Unix Build System (Makefile)"]
        win["Windows Build System (make.bat)"]
        ci["CI/CD Pipeline"]
    end
    
    subgraph "Platform-Specific Builds"
        linux["Linux Build"]
        macos["macOS Build"]
        windows["Windows Build"]
        ios["iOS Build"]
        android["Android Build"]
    end
    
    unix --> linux
    unix --> macos
    unix --> ios
    unix --> android
    win --> windows
    ci --> unix
    ci --> win
    
    subgraph "Build Artifacts"
        plugin["io_frida.so/dylib/dll"]
        agent["_agent.js"]
        r2fc["r2frida-compile"]
    end
    
    linux --> plugin
    macos --> plugin
    windows --> plugin
    ios --> plugin
    android --> plugin
    
    linux --> agent
    macos --> agent
    windows --> agent
    ios --> agent
    android --> agent
    
    linux --> r2fc
    macos --> r2fc
    windows --> r2fc
```

Sources: [Makefile:1-407](), [make.bat:1-138]()

## Platform Detection

The build system automatically detects the host platform to configure the appropriate build environment.

```mermaid
flowchart TD
    start["Build Starts"]
    detect["Platform Detection"]
    
    subgraph "OS Detection"
        isAndroid{"Android?"}
        isMacOS{"macOS?"}
        isLinux{"Linux?"}
        isWindows{"Windows?"}
    end
    
    subgraph "Architecture Detection"
        x86["x86"]
        x64["x64/x86_64"]
        arm["ARM/armhf"]
        arm64["ARM64/aarch64"]
    end
    
    subgraph "Special Cases"
        musl{"Using musl?"}
        ios{"iOS Build?"}
    end
    
    start --> detect
    detect --> isAndroid
    detect --> isMacOS
    detect --> isLinux
    detect --> isWindows
    
    isAndroid --> |Yes| android["Configure Android Build"]
    isMacOS --> |Yes| macos["Configure macOS Build"]
    isLinux --> |Yes| linux["Configure Linux Build"]
    isWindows --> |Yes| windows["Configure Windows Build"]
    
    linux --> musl
    musl --> |Yes| muslBuild["Configure musl Build"]
    musl --> |No| glibcBuild["Configure glibc Build"]
    
    android --> arm
    android --> arm64
    macos --> x64
    macos --> ios
    ios --> arm64
    linux --> x86
    linux --> x64
    linux --> arm
    linux --> arm64
    windows --> x86
    windows --> x64
```

Sources: [Makefile:25-51](), [make.bat:3-6]()

## Building on Unix-like Systems

Unix-like systems (Linux, macOS) use a unified Makefile-based build system with platform-specific sections.

### Common Build Steps

1. Platform and architecture detection
2. Downloading the Frida SDK for the current platform
3. Compiling the r2frida-compile utility
4. Compiling the agent JavaScript code
5. Compiling the IO plugin

The basic build command on Unix-like systems:

```
make
```

To install the built binaries:

```
make user-install    # Install for current user
make install         # System-wide installation
```

Sources: [Makefile:175-181](), [Makefile:332-371]()

### Linux-Specific Configuration

r2frida's build system supports various Linux distributions, including those using musl libc (like Alpine Linux).

| Configuration | Description |
|---------------|-------------|
| HAVE_MUSL | Detected automatically for musl-based Linux distributions |
| frida_os_arch | Set to either linux-x86, linux-x86_64, linux-armhf, linux-arm64, or variants with -musl suffix |
| R2FRIDA_COMPILE_FLAGS | Sets specific linker flags for Linux builds |

Sources: [Makefile:33-39](), [Makefile:47-51]()

### macOS-Specific Configuration

macOS builds have special configuration for handling dynamic libraries and frameworks.

| Configuration | Description |
|---------------|-------------|
| SO_EXT | Set to "dylib" for macOS |
| PLUGIN_LDFLAGS | Includes macOS-specific export flags |
| FRIDA_LIBS | Includes macOS-specific frameworks (Foundation, IOKit, Security, AppKit) |

Sources: [Makefile:67-73](), [Makefile:132-150]()

### iOS Build

iOS builds require special cross-compilation setup:

```
make ios
```

This builds r2frida for iOS devices, handling the appropriate architecture (arm64) and using the iOS SDK.

Sources: [Makefile:187-209](), [Makefile:211-219]()

### Android Build

Android builds also require cross-compilation:

```
make android
```

This builds r2frida for Android devices, supporting both arm and arm64 architectures.

Sources: [Makefile:269-287](), [Makefile:299-315]()

## Building on Windows

Windows builds use a batch script (`make.bat`) instead of a Makefile, utilizing Visual Studio's build tools.

```mermaid
flowchart TD
    start["make.bat execution"]
    checkVS["Check Visual Studio availability"]
    findR2["Find radare2 installation"]
    configureEnvironment["Configure build environment"]
    buildR2FC["Build r2frida-compile"]
    buildAgent["Build agent JavaScript"]
    buildPlugin["Build io_frida.dll"]
    createPackage["Create distribution ZIP"]
    
    start --> checkVS
    checkVS --> findR2
    findR2 --> configureEnvironment
    configureEnvironment --> buildR2FC
    buildR2FC --> buildAgent
    buildAgent --> buildPlugin
    buildPlugin --> createPackage
```

Sources: [make.bat:1-138](), [config.h.w64:1-8]()

Key steps in the Windows build process:

1. Check for Visual Studio environment
2. Locate radare2 installation
3. Download Frida Core SDK for Windows
4. Build r2frida-compile.exe
5. Build the agent JavaScript
6. Compile the IO plugin (io_frida.dll)
7. Create a distribution package

To build on Windows, run:

```
make.bat
```

Add `debug` parameter to enable debug symbols:

```
make.bat debug
```

Sources: [make.bat:8-36](), [make.bat:57-109]()

## Platform-Specific Build Artifacts

The build system produces slightly different outputs depending on the target platform:

| Platform | IO Plugin | Extension | Additional Files |
|----------|-----------|-----------|------------------|
| Linux    | io_frida.so | .so | r2frida-compile |
| macOS    | io_frida.dylib | .dylib | r2frida-compile |
| Windows  | io_frida.dll | .dll | r2frida-compile.exe |
| iOS      | io_frida.dylib | .dylib | r2frida-compile |
| Android  | io_frida.so | .so | r2frida-compile |

All platforms generate the `_agent.js` JavaScript code which is embedded in the IO plugin.

Sources: [Makefile:233-239](), [make.bat:105-133]()

## Cross-Platform Frida SDK Integration

A critical part of the r2frida build system is its integration with the Frida SDK. The build system automatically downloads the appropriate Frida SDK for the target platform.

```mermaid
flowchart TD
    start["Build Process"]
    needFrida{"Frida SDK\nAvailable?"}
    downloadFrida["Download Frida SDK"]
    extractFrida["Extract Frida SDK"]
    linkFrida["Link to Frida SDK"]
    buildProcess["Continue Build Process"]
    
    start --> needFrida
    needFrida --> |No| downloadFrida
    needFrida --> |Yes| buildProcess
    downloadFrida --> extractFrida
    extractFrida --> linkFrida
    linkFrida --> buildProcess
    
    subgraph "Platform-Specific SDKs"
        linux["frida-linux-$(frida_version)"]
        macos["frida-macos-$(frida_version)"]
        windows["frida-windows-$(frida_version)"]
        ios["frida-ios-$(frida_version)"]
        android["frida-android-$(frida_version)"]
    end
    
    downloadFrida --> linux
    downloadFrida --> macos
    downloadFrida --> windows
    downloadFrida --> ios
    downloadFrida --> android
```

Sources: [Makefile:121-124](), [Makefile:390-407](), [make.bat:47-54]()

## Version Handling

r2frida maintains compatibility with specific versions of Frida. The build system defines the Frida version to use:

```
frida_version=16.7.9
```

This ensures that the correct Frida SDK is downloaded and used during the build process.

Sources: [Makefile:6-8](), [make.bat:3](), [test/db/extras/version:1-29]()

## Building with Different Configurations

The build system supports various configuration options:

| Option | Description |
|--------|-------------|
| USE_ASAN | Enable Address Sanitizer for debugging |
| R2FRIDA_PRECOMPILED_AGENT | Use precompiled agent instead of building it |
| WANT_SESSION_DEBUGGER | Enable session debugger features |
| STRIP_SYMBOLS | Strip symbols from binaries (enabled by default for Android) |

Example for building with Address Sanitizer:

```
make asan
```

Sources: [Makefile:109-115](), [Makefile:117-119](), [Makefile:166-169]()

## CI/CD Integration

The build system integrates with CI/CD pipelines for automated builds. The main release command:

```
make release
```

This builds Android binaries with stripped symbols and creates Debian packages.

Sources: [Makefile:374-376]()

---

# Page: r2frida-compile

# r2frida-compile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [config.h.acr](config.h.acr)
- [make.bat](make.bat)
- [preconfigure.bat](preconfigure.bat)
- [src/r2frida-compile.c](src/r2frida-compile.c)
- [test/db/extras/version](test/db/extras/version)

</details>



r2frida-compile is a utility within the r2frida project that serves as a bridge between radare2 and Frida's compiler infrastructure. It enables the compilation of TypeScript/JavaScript files, particularly for the Frida agent that runs inside target processes. This tool is essential for both building r2frida itself and for developers who want to create custom scripts for r2frida.

## Purpose and Functionality

r2frida-compile provides a simplified interface to Frida's compiler functionality, allowing users to:

1. Compile TypeScript/JavaScript source files
2. Generate C headers for embedding compiled scripts in C code
3. Control compilation options such as source maps and compression
4. Specify project roots for resolving imports

Sources: [src/r2frida-compile.c:1-241]()

## Architecture and Workflow

The following diagram illustrates how r2frida-compile fits into the larger r2frida ecosystem:

```mermaid
graph TD
    subgraph "Build Process"
        src["TypeScript/JavaScript Source Files"]
        r2fc["r2frida-compile"]
        js["Compiled JavaScript"]
        header["C Header Files (_agent.h)"]
    end
    
    subgraph "r2frida Components"
        plugin["io_frida Plugin"]
        agent["Frida Agent"]
    end
    
    subgraph "Dependencies"
        frida_api["Frida Compiler API"]
        r2_utils["radare2 Utilities"]
    end
    
    src --> r2fc
    r2fc --> js
    r2fc --> header
    r2fc --> |"Used during build"| plugin
    js --> agent
    header --> plugin
    frida_api --> r2fc
    r2_utils --> r2fc
```

Sources: [Makefile:176-180](), [Makefile:245-258](), [src/r2frida-compile.c:60-241]()

## Internal Architecture

This diagram shows the internal architecture of r2frida-compile and how it processes files:

```mermaid
sequenceDiagram
    participant User
    participant r2frida_compile as "r2frida-compile"
    participant frida_compiler as "FridaCompiler"
    participant frida_device as "FridaDevice"
    participant output as "Output Files"
    
    User->>r2frida_compile: Invoke with source file(s)
    r2frida_compile->>r2frida_compile: Parse command line options
    r2frida_compile->>frida_compiler: Initialize compiler
    r2frida_compile->>frida_device: Get local device
    
    loop For each input file
        r2frida_compile->>frida_compiler: Build source file
        frida_compiler->>frida_compiler: Process TypeScript/JavaScript
        frida_compiler-->>r2frida_compile: Return compiled JavaScript
        
        alt Output to file
            r2frida_compile->>output: Write compiled JS to output file
        else Output to stdout
            r2frida_compile->>User: Print compiled JS to stdout
        end
        
        alt Generate header
            r2frida_compile->>r2frida_compile: Convert JS to C header format
            r2frida_compile->>output: Write header file
        end
    end
```

Sources: [src/r2frida-compile.c:60-241]()

## Command Line Options

r2frida-compile provides several command-line options to control how files are compiled:

| Option | Description |
|--------|-------------|
| `-S` | Disable source maps (enabled by default) |
| `-c` | Enable compression |
| `-h` | Show help message |
| `-H [file]` | Output in C-friendly hexadecimal bytes as header file |
| `-o [file]` | Specify output file (defaults to stdout) |
| `-r [dir]` | Specify the project root directory |
| `-q` | Be quiet (minimal output) |
| `-v` | Display version information |

Sources: [src/r2frida-compile.c:28-43]()

## Implementation Details

r2frida-compile is implemented in C and leverages both the Frida API and radare2 utilities. Here's how the key components interact:

```mermaid
graph TD
    subgraph "r2frida-compile"
        main["main()"]
        parse_opts["Parse Options"]
        frida_init["frida_init()"]
        get_device["Get Frida Device"]
        compiler["Create FridaCompiler"]
        build["frida_compiler_build_sync()"]
        output["Output Handling"]
        to_header["to_header()"]
    end
    
    subgraph "External Libraries"
        frida_core["Frida Core API"]
        r2_utils["r2 Utilities"]
    end
    
    main --> parse_opts
    parse_opts --> frida_init
    frida_init --> get_device
    get_device --> compiler
    compiler --> build
    build --> output
    
    alt["Need Header?"] --> to_header
    output --> alt
    
    frida_core --> frida_init
    frida_core --> get_device
    frida_core --> compiler
    frida_core --> build
    
    r2_utils --> parse_opts
    r2_utils --> to_header
    r2_utils --> output
```

Key functions:
- `main()`: Entry point that processes arguments and controls workflow
- `to_header()`: Converts JavaScript code to C-friendly hex format
- `frida_compiler_build_sync()`: Invokes Frida's compiler to build source files

Sources: [src/r2frida-compile.c:45-58](), [src/r2frida-compile.c:60-241]()

## Building r2frida-compile

r2frida-compile is built as part of the r2frida build process. The compilation involves linking against both Frida and radare2 libraries.

```mermaid
graph LR
    subgraph "Build Dependencies"
        frida_sdk["Frida SDK"]
        r2_libs["radare2 Libraries"]
    end
    
    subgraph "Build Process"
        src["r2frida-compile.c"]
        compiler["C Compiler"]
        executable["r2frida-compile executable"]
    end
    
    frida_sdk --> compiler
    r2_libs --> compiler
    src --> compiler
    compiler --> executable
```

Build command (simplified from the Makefile):

```
$(CC) -g src/r2frida-compile.c $(FRIDA_CFLAGS) $(R2FRIDA_COMPILE_FLAGS) $(shell pkg-config --cflags --libs r_util) $(FRIDA_LIBS) $(CFLAGS) $(LDFLAGS) -pthread -Iext/frida -o src/r2frida-compile
```

Sources: [Makefile:385-388]()

## Usage in r2frida Build Process

r2frida-compile plays a crucial role in the r2frida build process, especially for generating the Frida agent code:

```mermaid
graph TD
    subgraph "r2frida Build Process"
        agent_src["src/agent/index.ts"]
        r2fc["r2frida-compile"]
        agent_js["src/_agent.js"]
        agent_h["src/_agent.h"]
        io_frida["io_frida.c"]
        plugin["io_frida.so/dll"]
    end
    
    agent_src --> r2fc
    r2fc --> |"Compiles to"| agent_js
    r2fc --> |"Generates"| agent_h
    agent_h --> |"Included in"| io_frida
    io_frida --> |"Compiled to"| plugin
```

The process:
1. The TypeScript agent code (src/agent/index.ts) is compiled to JavaScript using r2frida-compile
2. r2frida-compile also generates a C header file with the agent code encoded as hex values
3. This header file is included in io_frida.c, which allows the plugin to embed the agent code
4. The io_frida plugin is then compiled with the embedded agent code

Sources: [Makefile:251-258](), [make.bat:80-88]()

## Platform Support

r2frida-compile is built and used on multiple platforms:

- Linux: Built using the standard Makefile
- macOS: Built using the standard Makefile with platform-specific flags
- Windows: Built using make.bat with MSVC compiler
- Android: Cross-compiled using appropriate toolchains

The implementation accommodates platform differences, particularly in file handling between Windows and Unix-like systems.

Sources: [Makefile:385-388](), [make.bat:57-58](), [src/r2frida-compile.c:195-219]()

## Conclusion

r2frida-compile is a critical utility in the r2frida ecosystem, serving both as a build tool and a runtime utility for developers. It bridges the gap between radare2 and Frida's compiler infrastructure, enabling the seamless integration of TypeScript/JavaScript code into the r2frida framework.

For more information about building r2frida from source, please see [Building r2frida](#5), and for information about the overall packaging process, refer to [Packaging](#5.4).

---

# Page: Packaging

# Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [dist/debian/CONFIG](dist/debian/CONFIG)
- [dist/debian/Makefile](dist/debian/Makefile)
- [dist/macos/Makefile](dist/macos/Makefile)
- [dist/macos/make-macos-pkg.sh](dist/macos/make-macos-pkg.sh)
- [sys/release-notes.sh](sys/release-notes.sh)

</details>



This document outlines the packaging system for r2frida, explaining how the software is bundled for distribution on different platforms. It covers the build processes, file structures, and automation used to create packages for Linux, macOS, and Windows environments. For information about the CI/CD pipeline that includes these packaging steps, see [CI/CD Pipeline](#5.5).

## Overview

The r2frida packaging system creates platform-specific packages that can be easily installed by end users. The system supports:

- Debian packages (`.deb`) for Linux
- macOS packages (`.pkg`)
- Windows packages (`.zip`)

The packaging process is integrated into the project's build system and CI/CD pipeline, allowing for automated package creation during releases.

Sources: [.github/workflows/ci.yml:32-33](), [.github/workflows/ci.yml:63-64](), [.github/workflows/ci.yml:94](), [.github/workflows/ci.yml:127-131]()

## Packaging Architecture

The r2frida packaging system follows a modular approach with platform-specific scripts and configurations.

```mermaid
flowchart TD
    subgraph "Source Code"
        src["r2frida Source"]
    end

    subgraph "Build System"
        build["Build Process"]
        config["configure script"]
        src --> config
        config --> build
    end

    subgraph "Packaging System"
        debian["Debian Packaging"]
        macos["macOS Packaging"]
        windows["Windows Packaging"]
        
        build --> debian
        build --> macos
        build --> windows
    end

    subgraph "Output Packages"
        deb[".deb Package"]
        pkg[".pkg Package"]
        zip[".zip Package"]
        
        debian --> deb
        macos --> pkg
        windows --> zip
    end

    subgraph "Distribution"
        release["GitHub Release"]
        
        deb --> release
        pkg --> release
        zip --> release
    end
```

Sources: [.github/workflows/ci.yml:32-190](), [dist/debian/Makefile:1-42](), [dist/macos/make-macos-pkg.sh:1-63]()

## Platform-Specific Packaging

### Debian/Linux Packaging

The Debian packaging process creates `.deb` packages for Linux distributions. The process is managed by Makefiles and configuration files in the `dist/debian/` directory.

```mermaid
flowchart TD
    subgraph "Debian Packaging Process"
        config["CONFIG file\nPackage metadata"]
        makefile["Debian Makefile"]
        root["Create root/ directory"]
        data["Copy files to data/"]
        control["Generate control file"]
        deb["Build .deb package"]
        
        config --> makefile
        makefile --> root
        root --> data
        data --> control
        control --> deb
    end

    subgraph "Files Packaged"
        plugin["io_frida.so Plugin\n→ /usr/lib/radare2/VERSION/"]
        r2frida_compile["r2frida-compile\n→ /usr/bin/"]
        
        root --> plugin
        root --> r2frida_compile
    end
```

The Debian packaging uses a configuration file to define package metadata:

| Parameter | Value | Description |
|-----------|-------|-------------|
| PACKAGE   | r2frida | Package name |
| DEPENDS   | radare2 | Package dependencies |
| SECTION   | user/shell | Package section |
| PRIORITY  | optional | Package priority |
| ARCH      | amd64/aarch64 | Package architecture (determined automatically) |

Sources: [dist/debian/Makefile:1-42](), [dist/debian/CONFIG:1-14]()

### macOS Packaging

The macOS packaging process creates `.pkg` files using Apple's packaging tools. The process is handled by a shell script in the `dist/macos/` directory.

```mermaid
flowchart TD
    subgraph "macOS Packaging Process"
        detect["Detect Architecture\n(x64 or m1)"]
        version["Get Version"]
        build["Build r2frida"]
        install["Install to Temporary Directory"]
        payload["Create Package Payload"]
        bom["Create BOM\n(Bill of Materials)"]
        flatten["Flatten Package"]
        
        detect --> version
        version --> build
        build --> install
        install --> payload
        install --> bom
        payload --> flatten
        bom --> flatten
    end

    subgraph "Output"
        pkg["r2frida-VERSION-ARCH.pkg"]
        
        flatten --> pkg
    end
```

The macOS packaging script handles architecture detection to create platform-specific packages for Intel (x64) and Apple Silicon (m1) processors.

Sources: [dist/macos/make-macos-pkg.sh:1-63](), [dist/macos/Makefile:1-3]()

### Windows Packaging

The Windows packaging process creates `.zip` files containing the compiled binaries. The process is simpler than the other platforms and is handled directly in the CI/CD pipeline.

```mermaid
flowchart TD
    subgraph "Windows Packaging Process"
        build["Build Process\n(make.bat)"]
        zip["Create ZIP Archive"]
    end

    subgraph "Files Packaged"
        r2frida_compile["r2frida-compile.exe"]
        
        build --> r2frida_compile
        r2frida_compile --> zip
    end

    subgraph "Output"
        package["r2frida-VERSION-w64.zip"]
        
        zip --> package
    end
```

Sources: [.github/workflows/ci.yml:101-135]()

## Release Process

The release process combines the packaging steps with version management and release notes generation. When a tagged commit is pushed to the master branch, the CI/CD pipeline automatically creates packages for all platforms and publishes them as GitHub releases.

```mermaid
sequenceDiagram
    participant Developer
    participant Git as "Git Repository"
    participant CI as "CI/CD Pipeline"
    participant GH as "GitHub Releases"
    
    Developer->>Git: Push tagged commit
    Git->>CI: Trigger workflow
    CI->>CI: Build r2frida
    CI->>CI: Run tests
    
    par Platform-specific packaging
        CI->>CI: Create Debian package
        CI->>CI: Create macOS package
        CI->>CI: Create Windows package
    end
    
    CI->>CI: Generate release notes
    CI->>CI: Check if commit is a release tag
    CI->>GH: Create GitHub release
    CI->>GH: Upload packages
```

The release notes are generated automatically using the `sys/release-notes.sh` script, which extracts information from git commit history.

Sources: [.github/workflows/ci.yml:137-190](), [sys/release-notes.sh:1-79]()

## Package Contents

The contents of the packages vary slightly by platform, but generally include:

1. **IO Plugin**: The `io_frida.so` plugin for radare2
2. **r2frida-compile**: Utility for compiling Frida agent scripts

These packages leverage the packaging formats native to each platform to ensure they integrate well with standard installation tools.

Sources: [dist/debian/Makefile:31-34](), [dist/macos/make-macos-pkg.sh:39-47](), [.github/workflows/ci.yml:127-131]()

## Relationship to Build System

The packaging system is tightly integrated with the build system. The diagram below shows how the build and packaging processes interact:

```mermaid
flowchart TD
    subgraph "Build System"
        configure["./configure\nConfiguration Parameters"]
        make["make\nBuild Process"]
        install["make install\nInstallation"]
        
        configure --> make
        make --> install
    end

    subgraph "Packaging System"
        debian["make -C dist/debian\nDebian Packaging"]
        macos["make -C dist/macos\nmacOS Packaging"]
        windows["make.bat + zip\nWindows Packaging"]
        
        install --> debian
        install --> macos
        install --> windows
    end

    subgraph "CI/CD Integration"
        ci["GitHub Actions"]
        
        ci --> configure
        debian --> ci
        macos --> ci
        windows --> ci
    end
```

The build system configures and compiles the necessary components, which are then picked up by the packaging system to create distributable packages. The CI/CD pipeline orchestrates this entire process for automated releases.

Sources: [.github/workflows/ci.yml:28-33](), [.github/workflows/ci.yml:91-94](), [.github/workflows/ci.yml:124-131]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [dist/macos/Makefile](dist/macos/Makefile)
- [dist/macos/make-macos-pkg.sh](dist/macos/make-macos-pkg.sh)
- [sys/release-notes.sh](sys/release-notes.sh)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) pipeline for r2frida. The pipeline automates building, testing, packaging, and releasing r2frida across multiple platforms. For information about the actual build process, see [Building r2frida](#5), and for packaging details, see [Packaging](#5.4).

## CI Pipeline Overview

The r2frida project uses GitHub Actions for its CI/CD pipeline, which automatically builds and tests the codebase on multiple platforms whenever changes are committed or a release is created.

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to master"] --> workflow
        pr["Pull request"] --> workflow
    end
    
    subgraph "CI Workflow"
        workflow["GitHub Actions workflow"]
        workflow --> lin22["Linux Build (Ubuntu 22.04)"]
        workflow --> lin24["Linux Build (Ubuntu 24.04)"]
        workflow --> agent["Agent Build"]
        workflow --> mac["macOS Build"]
        workflow --> win["Windows Build"]
    end
    
    subgraph "Artifacts"
        lin22 --> deb22["Debian package (.deb)"]
        lin24 --> deb24["Debian package (.deb)"]
        agent --> js["_agent.js"]
        mac --> pkg["macOS package (.pkg)"]
        win --> zip["Windows package (.zip)"]
    end
    
    subgraph "Release Check"
        workflow --> check["Check for release tag"]
        check --> isRelease{"Is release?"}
        isRelease -->|"Yes"| release["Create GitHub Release"]
        isRelease -->|"No"| skip["Skip release process"]
    end
    
    subgraph "Release Process"
        release --> notes["Generate release notes"]
        notes --> publish["Publish GitHub release"]
        deb24 --> publish
        js --> publish
        pkg --> publish
        zip --> publish
    end
```

Sources: [.github/workflows/ci.yml:1-191]()

## Workflow Triggers

The CI pipeline is triggered by two types of events:

1. **Push to master branch**: Runs the workflow and potentially creates a release if the commit is tagged
2. **Pull Request**: Runs the workflow to validate changes before merging

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant CI
    
    Developer->>GitHub: Push to master
    GitHub->>CI: Trigger workflow
    CI->>CI: Run all build jobs
    CI->>CI: Check for release tag
    alt Has release tag
        CI->>GitHub: Create release
    end
    
    Developer->>GitHub: Create pull request
    GitHub->>CI: Trigger workflow
    CI->>CI: Run all build jobs
    CI->>GitHub: Report build status
```

Sources: [.github/workflows/ci.yml:6-11]()

## Build Jobs

The CI pipeline includes several build jobs for different platforms and configurations:

| Job Name | Platform | Description |
|----------|----------|-------------|
| build-linux22 | Ubuntu 22.04 | Standard build, includes testing and packaging |
| build-linux22-precompiled | Ubuntu 22.04 | Build with precompiled agent |
| build-linux24 | Ubuntu 24.04 | Build with latest Ubuntu, packages used for release |
| build-agent | Ubuntu 22.04 | Builds just the agent component |
| build-macos | macOS 14 | macOS build and packaging |
| build-windows | Windows | Windows build and packaging |

Each build job follows these general steps:
1. Check out the code repository
2. Install dependencies (including radare2)
3. Configure and build r2frida
4. Package the build for the platform
5. Upload artifacts

Sources: [.github/workflows/ci.yml:14-135]()

## Testing

Testing is integrated into the build process for Linux platforms. The CI pipeline performs:

1. Testing for frida-fs functionality:
   ```
   make -C dist/docker test
   ```

2. Running the r2frida test suite:
   ```
   make -C test
   ```

These tests ensure that both the Frida agent and the r2frida integration work correctly before packaging.

Sources: [.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:31]()

## Release Process

The release process is an extension of the CI pipeline that activates when a commit with a version tag is pushed to the master branch.

```mermaid
flowchart TD
    commit["Commit with version tag"] --> push["Push to master branch"]
    push --> ci["CI Workflow runs"]
    ci --> build["Build all platforms"]
    build --> artifacts["Generate artifacts"]
    artifacts --> check["check_release job"]
    check --> isTag{"Is tagged commit?"}
    isTag -->|"No"| end["End workflow"]
    isTag -->|"Yes"| release["release job"]
    release --> extract["Extract r2frida version"]
    extract --> notes["Generate release notes"]
    notes --> download["Download all artifacts"]
    download --> create["Create GitHub release"]
    create --> publish["Publish release with artifacts"]
```

The release detection is done by the `check_release` job, which determines if the current commit is tagged with a version number:

```
git describe --exact-match --tags ${{ github.sha }}
```

If it is a release, the following actions occur:
1. The r2frida version is extracted
2. Release notes are generated using `sys/release-notes.sh`
3. Artifacts from all build jobs are downloaded
4. A GitHub release is created with the artifacts and release notes

Sources: [.github/workflows/ci.yml:137-190](), [sys/release-notes.sh:1-79]()

## Release Notes Generation

The release notes are automatically generated by analyzing git commits between the previous tag and the current one. The script extracts:

1. Version information
2. Commit count
3. Contributors list
4. Related versions (radare2 and Frida)
5. Changes and highlights

```mermaid
flowchart TD
    script["sys/release-notes.sh"] --> find["Find latest tags"]
    find --> log["Extract git log between tags"]
    log --> parse["Parse commit messages"]
    parse --> authors["Extract authors"]
    parse --> changes["Extract changes"]
    parse --> versions["Extract related versions"]
    authors --> format["Format as Markdown"]
    changes --> format
    versions --> format
    format --> notes["Release notes"]
```

Sources: [sys/release-notes.sh:1-79]()

## Artifact Management

Each build job generates platform-specific artifacts that are uploaded to GitHub:

| Build Job | Artifact | Description |
|-----------|----------|-------------|
| build-linux24 | r2frida_*_amd64.deb | Debian package for Linux |
| build-agent | _agent.js | The compiled Frida agent |
| build-macos | r2frida-*-x64.pkg | macOS package |
| build-windows | r2frida-*-w64.zip | Windows ZIP package |

These artifacts are automatically attached to GitHub releases when they are created.

Sources: [.github/workflows/ci.yml:32-38](), [.github/workflows/ci.yml:65-69](), [.github/workflows/ci.yml:95-100](), [.github/workflows/ci.yml:131-135](), [.github/workflows/ci.yml:186-190]()

## Cross-Platform Packaging

The CI pipeline includes packaging steps for each supported platform:

### Linux (Debian)

Debian packages are created using:
```
make -C dist/debian
```

These packages contain the r2frida plugin and associated files for installation on Debian-based systems.

Sources: [.github/workflows/ci.yml:33](), [.github/workflows/ci.yml:52](), [.github/workflows/ci.yml:64]()

### macOS

macOS packages are created using the `make-macos-pkg.sh` script:
```
make -C dist/macos
```

This creates a standard macOS .pkg installer that handles installation of r2frida components to `/usr/local`.

Sources: [.github/workflows/ci.yml:94](), [dist/macos/Makefile:1-3](), [dist/macos/make-macos-pkg.sh:1-63]()

### Windows

Windows packaging:
```
zip -r r2frida-${{env.R2V}}-w64.zip src\r2frida-compile.exe
```

This creates a ZIP file containing the r2frida Windows components.

Sources: [.github/workflows/ci.yml:130]()

## Integration with radare2

The r2frida CI/CD pipeline is tied to specific radare2 versions. The environment variable `R2V` (set to a specific version like 5.9.4) ensures compatibility between r2frida and radare2.

```mermaid
flowchart LR
    subgraph "Version Coordination"
        r2v["R2V environment variable"] --> build["Build process"]
        r2v --> package["Packaging"]
        r2v --> release["Release naming"]
    end
    
    subgraph "Dependency Installation"
        build -->|"Linux"| apt["apt package installation"]
        build -->|"Windows"| zip["radare2 zip download"]
        build -->|"macOS/Linux24"| git["Build from source"]
    end
    
    subgraph "Version Tracking"
        notes["Release notes"] --> r2version["Include radare2 version"]
        notes --> fridaversion["Include Frida version"]
    end
```

Sources: [.github/workflows/ci.yml:3-4](), [.github/workflows/ci.yml:23-27](), [.github/workflows/ci.yml:43-48](), [.github/workflows/ci.yml:89-90](), [.github/workflows/ci.yml:120-122](), [sys/release-notes.sh:55-58]()

## Conclusion

The r2frida CI/CD pipeline provides automated building, testing, and deployment across multiple platforms. It handles the complexity of cross-platform compatibility and ensures that releases are properly versioned, documented, and packaged. The pipeline is triggered by code changes and automatically determines when to create releases based on git tags.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/cmodule-hello.c](plugins/cmodule-hello.c)
- [plugins/echo-log.js](plugins/echo-log.js)
- [plugins/example.js](plugins/example.js)
- [plugins/gnuboy.js](plugins/gnuboy.js)
- [plugins/hook-urls.js](plugins/hook-urls.js)
- [plugins/libc.js](plugins/libc.js)
- [plugins/qemu.js](plugins/qemu.js)

</details>



This page documents the testing methodologies and approaches used for validating r2frida's functionality. It covers manual testing procedures, automated testing, and plugin testing strategies to ensure the tool works correctly across different platforms and use cases.

## Overview of Testing in r2frida

r2frida represents a complex bridge between radare2 and Frida, requiring comprehensive testing approaches to verify its functionality. Testing in r2frida encompasses several dimensions:

1. **Functionality testing** - Verifying that core features work as expected
2. **Platform testing** - Ensuring compatibility across different operating systems 
3. **Plugin testing** - Validating the plugin system and individual plugins
4. **Integration testing** - Testing r2frida's interaction with radare2 and Frida
5. **End-to-end testing** - Testing complete workflows from a user perspective

Sources: [plugins/gnuboy.js:1-20]()

## Manual Testing Procedures

### Basic Functionality Testing

Before advanced testing, it's essential to verify that r2frida can perform its basic operations:

1. Connect to a process using the frida:// URI scheme
2. Execute commands through the r2 interface
3. Read and write process memory
4. Set breakpoints and tracing
5. Load and execute plugins

Each of these operations should be tested individually to ensure proper functionality.

```mermaid
flowchart TD
    subgraph "Basic Testing Flow"
        A["Install r2frida"] --> B["Launch target process"]
        B --> C["Connect with 'r2 frida://...'"]
        C --> D["Verify basic commands"]
        D --> E["Test memory operations"]
        E --> F["Test debug features"]
        F --> G["Test plugin loading"]
    end
```

Sources: [plugins/gnuboy.js:10-19]()

### Plugin Testing

Plugins provide extended functionality to r2frida and require specific testing procedures. Each plugin should be tested by:

1. Loading the plugin with `:. plugin.js`
2. Verifying the plugin registers correctly
3. Testing each plugin command with various arguments
4. Verifying the plugin can be unloaded with `:.-plugin`

Example testing flow for the gnuboy plugin:

```mermaid
flowchart TD
    A["Install gnuboy: 'r2pm -ci gnuboy'"] --> B["Run gnuboy: 'r2pm -r gnuboy sml.gb'"]
    B --> C["Attach with r2frida: 'r2 frida://attach/gnuboy'"]
    C --> D["Load plugin: ':. gnuboy.js'"]
    D --> E["Test 'gb' commands"]
    E --> F1["Test CPU commands (gb cpu, gb step, etc.)"]
    E --> F2["Test I/O operations (gb io, gb noio)"]
    E --> F3["Test sound commands (gb mute)"]
    E --> F4["Test display commands (gb cls)"]
```

Sources: [plugins/gnuboy.js:13-26](), [plugins/gnuboy.js:70-91](), [plugins/echo-log.js:1-5](), [plugins/example.js:1-3]()

## Automated Testing

### Test Infrastructure

The automated testing infrastructure for r2frida should include:

1. **Unit tests** for individual components
2. **Integration tests** for interactions between components
3. **Cross-platform tests** to ensure functionality on all supported platforms
4. **Regression tests** to prevent issues from reappearing

```mermaid
flowchart TD
    subgraph "Automated Test Infrastructure"
        A["Unit Tests"] --> E["Test Runner"]
        B["Integration Tests"] --> E
        C["Platform Tests"] --> E
        D["Regression Tests"] --> E
        E --> F["Test Reports"]
        E --> G["Coverage Analysis"]
    end
```

### Test Cases

Automated tests should cover the following areas:

1. **Command System**: Verify all r2frida commands function correctly
2. **Memory Operations**: Test reading from and writing to process memory
3. **Plugin System**: Test plugin loading, execution, and unloading
4. **Platform-specific Features**: Test functionality unique to each supported platform
5. **Error Handling**: Verify appropriate error messages for invalid operations

## Testing Plugins

The plugin system is a critical component of r2frida that requires thorough testing. The repository contains several example plugins that demonstrate different testing patterns.

### Plugin Registration Testing

All plugins must correctly register and unregister with r2frida's plugin system:

```mermaid
flowchart TD
    A["Load plugin with ':. plugin.js'"] --> B["Check registration with ':'"]
    B --> C["Test plugin commands"]
    C --> D["Unregister with ':.-plugin'"]
    D --> E["Verify plugin is unloaded"]
```

Sources: [plugins/example.js:1-11](), [plugins/echo-log.js:6-17](), [plugins/gnuboy.js:183-230]()

### Plugin Types and Testing Approaches

Different types of plugins require specialized testing approaches:

| Plugin Type | Example | Testing Focus |
|-------------|---------|--------------|
| Memory Manipulation | gnuboy.js, qemu.js | Verify hooking of read/write operations |
| Command Extension | libc.js | Test command execution with various arguments |
| Tracing/Hooking | hook-urls.js | Verify correct interception and data capture |
| Utility | echo-log.js | Test basic functionality and integration |

Sources: [plugins/gnuboy.js:96-112](), [plugins/qemu.js:36-49](), [plugins/libc.js:13-41](), [plugins/hook-urls.js:1-79]()

## Platform-Specific Testing

r2frida supports multiple platforms including Linux, macOS, Windows, iOS, and Android, each requiring platform-specific testing.

### Cross-Platform Testing Matrix

```mermaid
graph TD
    subgraph "Platform Testing Matrix"
        R2F["r2frida Core"]
        
        R2F --> L["Linux Testing"]
        R2F --> M["macOS Testing"]
        R2F --> W["Windows Testing"]
        R2F --> I["iOS Testing"]
        R2F --> A["Android Testing"]
        
        L --> LN["Native processes"]
        L --> LD["Debugger features"]
        
        M --> MN["Native processes"]
        M --> MO["Objective-C support"]
        
        W --> WN["Native processes"]
        W --> WD["DLL handling"]
        
        I --> IO["Objective-C support"]
        I --> IS["Sandbox interaction"]
        
        A --> AJ["Java/Android support"]
        A --> AS["System services"]
    end
```

### Platform Detection Testing

Test that r2frida correctly identifies the platform and enables appropriate features. The platform detection logic should be verified on each supported operating system.

Sources: [plugins/gnuboy.js:40-46]() (Example of platform detection for symbol resolution)

## Testing Communication Flow

The communication between radare2, the IO plugin, and the Frida agent is critical and should be thoroughly tested.

```mermaid
sequenceDiagram
    participant "r2" as radare2
    participant "Plugin" as io_frida
    participant "Agent" as frida_agent
    participant "Target" as process
    
    r2->>Plugin: "Command request"
    Plugin->>Agent: "Translate command"
    Agent->>Process: "Execute in target"
    Process->>Agent: "Return result"
    Agent->>Plugin: "Format result"
    Plugin->>r2: "Display to user"
    
    Note over r2,Plugin: Test this flow with various commands
    Note over Plugin,Agent: Verify correct translation
    Note over Agent,Process: Ensure proper execution
    Note over Process,r2: Check result formatting
```

Testing should verify that each step in this communication flow works correctly and handles errors appropriately.

Sources: Based on the System Architecture and Component Relationships diagrams

## End-to-End Testing

End-to-end testing verifies complete user workflows, simulating real-world usage of r2frida.

### Sample End-to-End Test Scenarios

1. **Memory Analysis Workflow**:
   - Connect to a target process
   - Search for specific patterns in memory
   - Analyze memory regions
   - Modify memory values
   - Verify changes take effect

2. **Debugging Workflow**:
   - Set breakpoints on target functions
   - Execute until breakpoint is hit
   - Inspect memory and registers
   - Step through code
   - Resume execution

3. **Plugin Workflow**:
   - Load a plugin
   - Execute plugin-specific commands
   - Verify plugin behavior
   - Unload the plugin

```mermaid
graph TD
    subgraph "End-to-End Plugin Test"
        A["Launch target application"]
        B["Connect with r2frida"]
        C["Load plugin with ':. plugin.js'"]
        D["Execute plugin commands"]
        E["Verify expected behavior"]
        F["Unload plugin with ':.-plugin'"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [plugins/gnuboy.js:3-19](), [plugins/echo-log.js:1-5]()

## Integration with CI/CD

Automated tests should be integrated into the CI/CD pipeline to ensure that new code changes don't break existing functionality.

```mermaid
flowchart TD
    A["Code changes pushed"] --> B["CI pipeline triggered"]
    B --> C["Build r2frida"]
    C --> D["Run unit tests"]
    D --> E["Run integration tests"]
    E --> F["Run platform tests"]
    F --> G{All tests pass?}
    G -->|Yes| H["Deploy"]
    G -->|No| I["Report failures"]
```

The CI/CD pipeline should test r2frida on all supported platforms and provide clear feedback on test failures.

## Debugging Test Failures

When tests fail, it's important to have a systematic approach to debugging:

1. **Isolate the issue** by identifying the specific command, platform, or feature that's failing
2. **Check logs** for error messages or unexpected behavior
3. **Use tracing** to follow the execution path through r2frida
4. **Verify environment** to ensure the test environment is correctly set up
5. **Reproduce manually** to confirm the issue and understand its parameters

## Contributing New Tests

When adding new features to r2frida, corresponding tests should be added to verify the functionality. Test contributions should follow these guidelines:

1. Create specific, focused tests for the new feature
2. Include both positive tests (expected behavior) and negative tests (error handling)
3. Ensure tests run on all supported platforms
4. Document any special requirements or setup for the tests

## Test Documentation

All tests should be well-documented to ensure they can be understood and maintained by the development team. Documentation should include:

1. The purpose of the test
2. Prerequisites for running the test
3. Expected outcomes
4. Known limitations or edge cases

By following these testing practices, the r2frida project can maintain high quality and reliability across its diverse feature set and supported platforms.