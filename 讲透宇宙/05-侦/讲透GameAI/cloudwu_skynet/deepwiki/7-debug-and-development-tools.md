<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 7 Debug and Development Tools · fetched 2026-11-12 -->

# Debug and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/clustername.lua
- lualib/skynet/debug.lua
- lualib/skynet/inject.lua
- service/dbg.lua
- service/debug_console.lua
- service/launcher.lua
- service/service_mgr.lua

</details>



## Purpose and Scope

This document details the debugging and development tools available in the Skynet framework. These tools allow developers to monitor, inspect, and modify a running Skynet instance for debugging, performance analysis, and runtime manipulation. The primary focus is on the debug console service, debug protocol, and related utilities that enable runtime inspection and modification of Skynet services.

For information about memory management in Skynet, see [Memory Management](#6).

## Debug Console Service

The debug console is the primary interface for interacting with a running Skynet instance. It provides a command-line interface accessible via a TCP socket, allowing developers to monitor and control services, check system status, and perform debugging operations.

### Architecture and Initialization

The debug console is implemented as a standard Skynet service that listens on a specified IP address and port. By default, it binds to 127.0.0.1 with a configurable port.

```mermaid
graph TD
    subgraph "Debug Console Architecture"
        A["Debug Console Service"] --> B["Socket Listener"]
        B --> C["Command Processor"]
        
        C --> D["Command Registry"]
        C --> E["Response Formatter"]
        
        F["Client Connection"] --> B
        
        G["Skynet Core"] <--> A
        H["Services"] <--> G
    end
```

Sources: [service/debug_console.lua:126-141]()

### Starting the Debug Console

To launch the debug console, you need to start it as a service when initializing your Skynet instance:

```
skynet.newservice("debug_console", [ip], port)
```

If only one argument is provided, it's treated as the port number, and the IP defaults to 127.0.0.1.

Sources: [service/debug_console.lua:10-14]()

### Available Commands

The debug console provides numerous commands for inspecting and controlling a Skynet instance:

| Command | Description |
|---------|-------------|
| help | Displays help message with available commands |
| list | Lists all running services |
| stat | Dumps statistics for all services |
| info | Gets information about a specific service |
| exit | Terminates a Lua service |
| kill | Kills a service |
| mem | Shows memory usage status |
| gc | Forces garbage collection on all Lua services |
| start | Launches a new Lua service |
| snax | Launches a new SNAX service |
| clearcache | Clears Lua code cache |
| service | Lists unique services |
| task | Shows service task details |
| inject | Injects Lua code into a running service |
| debug | Debugs a Lua service interactively |
| cmem | Shows C memory allocation information |
| jmem | Shows jemalloc memory statistics |
| netstat | Shows network statistics |
| profactive | Activates/deactivates heap profiling |
| dumpheap | Dumps heap profiling information |

Sources: [service/debug_console.lua:143-177]()

### Command Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Console as "Debug Console"
    participant CommandRegistry as "Command Registry"
    participant Target as "Target Service"
    
    Client->>Console: Send Command
    Console->>CommandRegistry: Look up command
    alt Command exists
        Console->>Target: Execute command
        Target->>Console: Return result
        Console->>Client: Format and return response
    else Command not found
        Console->>Client: "Invalid command"
    end
```

Sources: [service/debug_console.lua:59-90]()

## Debug Protocol

The debug protocol is a core mechanism in Skynet that allows services to receive and handle debug-related messages. It's implemented by registering a special "debug" protocol handler that processes debug commands.

### Debug Protocol Registration

```mermaid
graph TD
    subgraph "Debug Protocol System"
        A["skynet.debug.init()"] --> B["Register Debug Protocol"]
        B --> C["Protocol Dispatch Function"]
        
        C --> D["Built-in Debug Commands"]
        C --> E["External Debug Commands"]
        
        F["Service"] --> G["Handle Debug Messages"]
        G --> C
        
        H["debug.reg_debugcmd()"] --> E
    end
```

Sources: [lualib/skynet/debug.lua:133-140]()

### Built-in Debug Commands

The debug protocol supports the following built-in commands:

| Command | Description |
|---------|-------------|
| MEM | Returns memory usage information |
| GC | Forces garbage collection |
| STAT | Returns service statistics |
| KILLTASK | Kills a specific thread |
| TASK | Returns task information |
| UNIQTASK | Returns unique task information |
| INFO | Returns custom service information |
| EXIT | Exits the service |
| RUN | Runs code in the service context |
| TRACELOG | Enables/disables trace logging |

Sources: [lualib/skynet/debug.lua:16-121]()

### Custom Debug Commands

You can extend the debug protocol with custom commands using the `reg_debugcmd` function:

```lua
local debug = require "skynet.debug"
debug.reg_debugcmd("MYCMD", function(...)
    -- Command implementation
    return result
end)
```

Sources: [lualib/skynet/debug.lua:142-144]()

## Code Injection

The code injection mechanism allows you to dynamically evaluate Lua code in the context of a running service. This is particularly useful for debugging and inspecting service state.

### Injection Process

```mermaid
graph TD
    subgraph "Code Injection Process"
        A["RUN Command"] --> B["Load Source Code"]
        B --> C["Create Modified Environment"]
        C --> D["Expose Service Upvalues"]
        D --> E["Execute in Service Context"]
        E --> F["Return Output"]
    end
```

Sources: [lualib/skynet/inject.lua:21-66]()

### Usage Example

Using the debug console, you can inject code with the `inject` command:

```
inject address script.lua [args...]
```

Or programmatically:

```lua
skynet.call(address, "debug", "RUN", source_code, filename, ...)
```

The injected code has access to:
- The service's global environment
- A specialized `print` function that captures output
- Internal service upvalues through the `_U` table

Sources: [service/debug_console.lua:270-282]()

## Performance Monitoring

Skynet provides several tools for monitoring performance and resource usage.

### Memory Monitoring

The debug console offers commands for checking memory usage:

- `mem` - Shows Lua memory usage for all services
- `cmem` - Shows C memory allocation information
- `jmem` - Shows jemalloc memory statistics
- `gc` - Forces garbage collection and shows memory usage

Sources: [service/debug_console.lua:254-256](), [service/debug_console.lua:363-382]()

### Service Statistics

The `stat` command provides detailed statistics for all services:

- Task information
- Message queue length
- CPU usage
- Message counts

Sources: [service/debug_console.lua:250-252](), [lualib/skynet/debug.lua:38-45]()

### Network Statistics

The `netstat` command displays statistics for all active socket connections:

- Connection addresses
- Bytes read/written
- Buffer sizes
- Connection times

Sources: [service/debug_console.lua:459-465]()

## Service Management

Skynet provides various commands for managing services during development and debugging.

### Service Lifecycle Management

```mermaid
graph TD
    subgraph "Service Lifecycle Management"
        A["start/snax/log"] --> B["Create New Service"]
        C["list/service"] --> D["List Services"]
        E["info"] --> F["Get Service Info"]
        G["exit/kill"] --> H["Terminate Service"]
        I["task"] --> J["View Service Tasks"]
    end
```

Sources: [service/debug_console.lua:184-222](), [service/debug_console.lua:259-268]()

### Service Information

The `info` command allows you to retrieve detailed information about a specific service. The actual information returned depends on the service implementation.

Sources: [service/debug_console.lua:302-304]()

### Task Management

The `task` and `uniqtask` commands show information about coroutines running in a service, which is useful for identifying blocked or hanging services.

Sources: [service/debug_console.lua:290-300]()

## Advanced Debugging Features

### Interactive Debugging

The `debug` command launches an interactive debugging session with a service:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Console as "Debug Console"
    participant DebugAgent as "Debug Agent"
    participant Target as "Target Service"
    
    Client->>Console: debug <address>
    Console->>DebugAgent: Create new debug_agent
    DebugAgent->>Target: Attach to target
    DebugAgent->>Console: Ready
    
    loop Debug Session
        Client->>Console: Enter commands
        Console->>DebugAgent: Forward commands
        DebugAgent->>Target: Execute commands
        Target->>DebugAgent: Return results
        DebugAgent->>Console: Forward results
        Console->>Client: Display results
    end
    
    Client->>Console: "cont" or disconnect
    Console->>DebugAgent: Terminate
```

Sources: [service/debug_console.lua:306-342]()

### Tracing

The `trace` command enables or disables message tracing for a service:

```
trace <address> [protocol] [on|off]
```

When tracing is enabled, message sending and receiving is logged, which helps in understanding the message flow between services.

Sources: [service/debug_console.lua:396-406]()

### Profiling

Skynet includes heap profiling capabilities with jemalloc:

- `profactive [on|off]` - Activates or deactivates heap profiling
- `dumpheap` - Dumps the current heap profile

Sources: [service/debug_console.lua:467-480]()

## Integration with System Services

The debug tools integrate with several core system services to provide comprehensive debugging capabilities.

### Launcher Service Integration

Many debug commands are implemented by communicating with the launcher service, which manages service creation and termination.

Sources: [service/launcher.lua:17-77]()

### Service Manager Integration

The debug console can communicate with the service manager to get information about unique services.

Sources: [service/service_mgr.lua:98-130]()

## Conclusion

Skynet's debug and development tools provide a comprehensive set of capabilities for monitoring, inspecting, and controlling a running Skynet instance. From the versatile debug console to the powerful code injection mechanism, these tools enable developers to effectively debug and optimize their Skynet applications.

For more information about memory management, which is closely related to some debugging commands, see [Memory Management](#6).

---

