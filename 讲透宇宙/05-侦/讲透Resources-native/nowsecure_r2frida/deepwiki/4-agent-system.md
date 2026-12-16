<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 4 Agent System · fetched 2026-11-16 -->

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

