<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 3 IO Plugin · fetched 2026-11-16 -->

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

