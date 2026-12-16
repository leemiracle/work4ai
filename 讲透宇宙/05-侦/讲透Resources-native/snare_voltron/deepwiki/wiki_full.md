# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/Vagrantfile](tests/Vagrantfile)

</details>



Voltron is an extensible debugger UI toolkit written in Python that improves the user experience of various debuggers (LLDB, GDB, VDB, and WinDbg) by providing customizable views of debugging information. Instead of replacing your debugger's command-line interface, Voltron complements it by allowing you to attach specialized views in separate terminals or panes, creating a multi-window debugging environment tailored to your needs.

For detailed information about installing and configuring Voltron, see [Getting Started](#3). For information about Voltron's architecture and design, see [Architecture](#2).

## What is Voltron?

Voltron embeds itself into your debugger host and provides a client-server architecture that enables views to retrieve and display debug information. This approach allows you to build a personalized debugging environment ranging from a simple setup with one or two views alongside your debugger to a comprehensive multi-window interface resembling traditional GUI debuggers.

```mermaid
graph TD
    subgraph "User Interface"
        rv["Register View"]
        mv["Memory View"]
        dv["Disassembly View"]
        sv["Stack View"]
        bv["Breakpoint View"]
        bkv["Backtrace View"]
    end

    subgraph "Core Components"
        client["Client"]
        server["Server"]
        pluginmgr["Plugin Manager"]
    end

    subgraph "Debugger Integration"
        lldb["LLDB Adaptor"]
        gdb["GDB Adaptor"]
        vdb["VDB Adaptor"]
        windbg["WinDbg Adaptor"]
    end

    rv --> client
    mv --> client
    dv --> client
    sv --> client
    bv --> client
    bkv --> client
    
    client --> server
    server --> pluginmgr
    
    pluginmgr --> lldb
    pluginmgr --> gdb
    pluginmgr --> vdb
    pluginmgr --> windbg
```

Sources: [README.md:6-8]()

## Built-in Views

Voltron provides several built-in views to display different aspects of the debugging state:

| View Type | Description |
|-----------|-------------|
| Register | Displays CPU register values |
| Disassembly | Shows disassembled code around the current instruction |
| Stack | Displays memory contents of the stack |
| Memory | Shows arbitrary memory regions in various formats |
| Breakpoints | Lists active breakpoints |
| Backtrace | Shows the current call stack |

These views update automatically each time your debugger stops (at breakpoints, after stepping, etc.), providing real-time information without manual refreshing.

Sources: [README.md:10-17]()

## Debugger Support

Voltron supports multiple debuggers and architectures:

```mermaid
graph TB
    subgraph "Supported Debuggers"
        lldb["LLDB"]
        gdb["GDB"]
        vdb["VDB"]
        windbg["WinDbg/CDB"]
    end
    
    subgraph "Architecture Support Matrix"
        x86["x86"]
        x86_64["x86_64"]
        arm["ARM"]
        arm64["ARM64"]
        ppc["PowerPC"]
    end
    
    lldb --- x86
    lldb --- x86_64
    lldb --- arm
    lldb --- arm64
    
    gdb --- x86
    gdb --- x86_64
    gdb --- arm
    gdb --- ppc
    
    vdb --- x86
    vdb --- x86_64
    vdb --- arm
    
    windbg --- x86
    windbg --- x86_64
```

Voltron runs on macOS, Linux, and Windows. However, the WinDbg support requires a Linux userland (typically via Git Bash or similar environment).

Sources: [README.md:32-44]()

## System Architecture

Voltron employs a client-server architecture with a powerful plugin system, allowing for extensibility and customization:

```mermaid
classDiagram
    class Entry{
        entry.py
        +loads Voltron into debugger
    }
    
    class Server{
        +dispatch_request()
        +start()
        +stop()
    }
    
    class Client{
        +send_request()
        +update_views()
    }
    
    class PluginManager{
        +register_plugins()
        +api_plugin_for_request()
        +debugger_plugin_for_host()
        +view_plugin_with_name()
    }
    
    class VoltronView{
        +render()
        +build_requests()
    }
    
    class DebuggerAdaptor{
        +registers()
        +memory()
        +disassemble()
        +capabilities()
    }
    
    Entry --> Server
    Entry --> PluginManager
    Server --> DebuggerAdaptor
    Client --> Server
    VoltronView --> Client
    PluginManager --> DebuggerAdaptor
```

The key components are:

1. **Entry Point**: Voltron's `entry.py` script is loaded by the debugger and initializes the system.
2. **Server**: Handles communication between views and the debugger.
3. **Client**: Used by views to send requests to the server.
4. **Plugin Manager**: Manages the various plugins that extend Voltron's functionality.
5. **Views**: Display debugging information to the user.
6. **Debugger Adaptors**: Interface with specific debuggers to retrieve information.

Sources: [README.md:67-115](), [setup.py:75-84]()

## Communication Flow

When using Voltron, information flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant View as "VoltronView"
    participant Client as "Client"
    participant Server as "Server"
    participant Adaptor as "DebuggerAdaptor"
    participant Debugger as "Debugger (LLDB/GDB/etc)"
    
    User->>View: Interaction/Start View
    View->>Client: build_requests()
    Client->>Server: send_request()
    Server->>Adaptor: dispatch_request()
    Adaptor->>Debugger: API Calls (registers/memory/etc)
    Debugger-->>Adaptor: Results
    Adaptor-->>Server: Formatted Data
    Server-->>Client: Response
    Client-->>View: Update with data
    View-->>User: Display Information
    
    Note over Debugger,Adaptor: When debugger stops (breakpoint/step)
    Debugger->>Adaptor: Stop Event
    Adaptor->>Server: update_state()
    Server->>Client: Notify all clients
    Client->>View: Refresh views
    View-->>User: Updated Display
```

This architecture allows Voltron to provide a consistent interface regardless of which debugger you're using. The adaptor layer translates between Voltron's standardized API and each debugger's specific interface.

Sources: [README.md:104-116]()

## Use Cases

Voltron is particularly useful for:

1. **Low-level debugging** - When you need to constantly monitor registers, memory, and code during debugging sessions
2. **Reverse engineering** - When analyzing unknown code and needing multiple views simultaneously
3. **Educational settings** - When teaching or learning about assembly language or operating systems
4. **Complex debugging environments** - When a traditional GUI debugger is unavailable or insufficient

Voltron complements other debugging tools and extensions like GEF, PEDA, PwnDbg, and others by focusing on the multi-window view aspect while letting these tools provide their specialized commands.

Sources: [README.md:130-132]()

## Requirements and Dependencies

Voltron depends on several Python packages:

- scruffington: configuration management
- flask/flask_restful: web interface capabilities
- blessed: terminal handling
- pygments: syntax highlighting
- requests/requests_unixsocket: HTTP communication
- pysigset: signal handling
- Additional platform-specific dependencies

Sources: [setup.py:59-72]()

## License and Credits

Voltron is released under the MIT License. It was created by snare with significant contributions from richo, Willi (VDB support), and grazfather. It now uses Capstone for disassembly in addition to the debuggers' internal disassembly mechanisms.

Sources: [LICENSE:1-21](), [README.md:153-174]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api_message_tests.py](tests/api_message_tests.py)
- [voltron/__init__.py](voltron/__init__.py)
- [voltron/api.py](voltron/api.py)
- [voltron/core.py](voltron/core.py)
- [voltron/plugin.py](voltron/plugin.py)
- [voltron/view.py](voltron/view.py)

</details>



This document explains the overall system design and architecture of Voltron, a debugger UI toolkit. It provides a comprehensive overview of how Voltron's components interact to create a flexible and extensible framework for building debugger user interfaces. For information on how to use Voltron, see [Getting Started](#3).

## High-Level System Overview

**System Architecture Diagram**
```mermaid
graph TD
    subgraph "Debugger Host"
        LLDB["LLDB"]
        GDB["GDB"]
        VDB["VDB"]
        WinDbg["WinDbg/CDB"]
        entry["entry.py"]
        LLDB --> entry
        GDB --> entry
        VDB --> entry
        WinDbg --> entry
    end

    subgraph "Voltron Core"
        Server["Server"]
        Client["Client"]
        PluginMgr["Plugin Manager"]
        entry --> Server
        entry --> PluginMgr
    end

    subgraph "Plugin System"
        PluginMgr --> APIPlugins["API Plugins"]
        PluginMgr --> DebPlugins["Debugger Adaptors"]
        PluginMgr --> ViewPlugins["View Plugins"]
        PluginMgr --> WebPlugins["Web Plugins"]
        PluginMgr --> CmdPlugins["Command Plugins"]
    end

    subgraph "Views"
        Client --> RegisterView["Register View"]
        Client --> MemoryView["Memory View"]
        Client --> DisasmView["Disassembly View"]
        Client --> StackView["Stack View"]
        Client --> BreakpointView["Breakpoint View"]
        Client --> BacktraceView["Backtrace View"]
    end

    DebPlugins --> LLDB
    DebPlugins --> GDB
    DebPlugins --> VDB
    DebPlugins --> WinDbg
    
    APIPlugins --> Server
    ViewPlugins --> Client
    
    User["User"] --> Views
    Views --> Client
    Client --> Server
    Server --> DebPlugins
```

Sources: [voltron/core.py](), [voltron/plugin.py](), [voltron/view.py]()

Voltron employs a client-server architecture with a plugin-based design. It integrates with various debuggers (LLDB, GDB, VDB, WinDbg) through a uniform interface. The system consists of:

1. **Debugger Host Integration**: Voltron embeds itself into the debugger through `entry.py`
2. **Core Components**: Server, Client, and Plugin Manager
3. **Plugin System**: Extensible system supporting multiple plugin types
4. **Views**: User interfaces that display debugging information

## Core Components

The core of Voltron consists of three primary components: the Server, Client, and Plugin Manager.

**Core Components Diagram**
```mermaid
classDiagram
    class Server {
        +threads
        +listeners
        +is_running
        +queue
        +start()
        +stop()
        +handle_request()
        +dispatch_queue()
        +dispatch_request()
    }
    
    class Client {
        +session
        +url
        +block
        +send_request()
        +send_requests()
        +create_request()
        +perform_request()
        +update()
        +run()
    }
    
    class PluginManager {
        +register_plugins()
        +api_plugin_for_request()
        +debugger_plugin_for_host()
        +view_plugin_with_name()
        +web_plugin_with_name()
    }
    
    class APIMessage {
        +_fields
        +type
        +to_dict()
        +from_dict()
        +to_json()
        +from_json()
        +validate()
    }
    
    class APIRequest {
        +request
        +block
        +timeout
        +dispatch()
        +wait()
        +signal()
    }
    
    class APIResponse {
        +status
        +is_success
        +is_error
    }
    
    APIMessage <|-- APIRequest
    APIMessage <|-- APIResponse
    
    Server --> APIRequest: "handles"
    Server --> APIResponse: "generates"
    Server --> PluginManager: "uses"
    Client --> APIRequest: "creates"
    Client --> APIResponse: "processes"
```

Sources: [voltron/core.py:122-304](), [voltron/core.py:391-588](), [voltron/api.py:170-313]()

### Server

The `Server` class [voltron/core.py:122-304]() manages communication between the views and the debugger. Key responsibilities include:

- Managing background threads for client communication
- Processing API requests from clients
- Dispatching requests to appropriate debugger adaptors
- Queuing and processing blocking requests
- Notifying clients of debugger state changes

The server implements both TCP and Unix domain socket interfaces using WSGI.

```python
# Server dispatch method
def dispatch_request(self, req):
    """
    Dispatch a request object.
    """
    log.debug("Dispatching request: {}".format(str(req)))

    # make sure it's valid
    res = None
    try:
        req.validate()
    except MissingFieldError as e:
        res = APIMissingFieldErrorResponse(str(e))

    # dispatch the request
    if not res:
        try:
            res = req.dispatch()
        except Exception as e:
            msg = "Exception raised while dispatching request: {}".format(repr(e))
            log.exception(msg)
            res = APIGenericErrorResponse(msg)

    log.debug("Response: {}".format(str(res)))

    return res
```

### Client

The `Client` class [voltron/core.py:391-588]() enables views to communicate with the server. Key features include:

- Sending API requests to the server
- Processing responses from the server
- Supporting both synchronous and asynchronous communication
- Running in a background thread for continuous updates
- Handling connection errors and reconnection

```python
# Client send request method
def send_request(self, request):
    """
    Send a request to the server.

    `request` is an APIRequest subclass.

    Returns an APIResponse or subclass instance.
    """
    # perform the request
    log.debug("Client sending request: " + str(request))
    response = self.session.post(self.url, data=str(request))
    data = response.text
    # process and return response...
```

### API Communication System

The API communication is based on JSON messages with three core classes:

- `APIMessage` [voltron/api.py:170-266](): Base class for all API messages
- `APIRequest` [voltron/api.py:268-313](): Base class for requests
- `APIResponse` [voltron/api.py:322-353](): Base class for responses

The API system ensures type safety and validation through field definitions and provides serialization/deserialization to JSON.

## Communication Flow

**Communication Sequence Diagram**
```mermaid
sequenceDiagram
    participant User
    participant View
    participant Client
    participant Server
    participant DebuggerAdaptor
    participant Debugger
    
    User->>View: Interaction
    View->>Client: build_requests()
    Client->>Server: send_request()
    Server->>DebuggerAdaptor: dispatch_request()
    DebuggerAdaptor->>Debugger: API Calls
    Debugger-->>DebuggerAdaptor: Results
    DebuggerAdaptor-->>Server: Response Data
    Server-->>Client: Response
    Client-->>View: render(results)
    View-->>User: Display
    
    Debugger->>DebuggerAdaptor: Stop Event
    DebuggerAdaptor->>Server: update_state()
    Server->>Client: Notify
    Client->>View: Update
    View-->>User: Display
```

Sources: [voltron/core.py](), [voltron/view.py]()

Voltron has two primary communication patterns:

1. **User-initiated flow**: User interactions with views generate requests that flow through the system to the debugger and back.

2. **Debugger event flow**: When the debugger stops (e.g., at a breakpoint), the event propagates through the system to update all views.

The communication system supports two modes:

- **Blocking mode**: Required for GDB, which cannot be queried from a background thread
- **Asynchronous mode**: Used with LLDB, which supports background thread queries

## Plugin System

**Plugin System Architecture**
```mermaid
classDiagram
    class PluginManager {
        +_api_plugins
        +_debugger_plugins
        +_view_plugins
        +_web_plugins
        +_command_plugins
        +register_plugins()
        +api_plugin_for_request()
        +debugger_plugin_for_host()
        +view_plugin_with_name()
        +web_plugin_with_name()
        +command_plugin_with_name()
    }
    
    class VoltronPlugin {
        +initialise()
    }
    
    class APIPlugin {
        +plugin_type="api"
        +request
        +request_class
        +response_class
        +supported_hosts
    }
    
    class DebuggerAdaptorPlugin {
        +plugin_type="debugger"
        +host
        +adaptor_class
        +command_class
    }
    
    class ViewPlugin {
        +plugin_type="view"
        +name
        +view_class
    }
    
    class WebPlugin {
        +plugin_type="web"
        +name
        +app
    }
    
    class CommandPlugin {
        +plugin_type="command"
        +name
    }
    
    VoltronPlugin <|-- APIPlugin
    VoltronPlugin <|-- DebuggerAdaptorPlugin
    VoltronPlugin <|-- ViewPlugin
    VoltronPlugin <|-- WebPlugin
    VoltronPlugin <|-- CommandPlugin
    
    PluginManager --> APIPlugin: "manages"
    PluginManager --> DebuggerAdaptorPlugin: "manages"
    PluginManager --> ViewPlugin: "manages"
    PluginManager --> WebPlugin: "manages"
    PluginManager --> CommandPlugin: "manages"
```

Sources: [voltron/plugin.py:13-187](), [voltron/plugin.py:190-300]()

Voltron's plugin system is central to its extensibility. The `PluginManager` class [voltron/plugin.py:13-187]() manages five types of plugins:

1. **API Plugins** [voltron/plugin.py:196-221](): Handle specific API requests
   - Define request and response classes
   - Implement request dispatching

2. **Debugger Adaptor Plugins** [voltron/plugin.py:229-246](): Interface with debuggers
   - Define adaptor classes for specific debuggers
   - Translate between debugger APIs and Voltron's API

3. **View Plugins** [voltron/plugin.py:249-268](): Provide UI views
   - Define view classes for displaying debugging data
   - Handle user interaction

4. **Web Plugins** [voltron/plugin.py:270-286](): Provide web interfaces
   - Define Flask apps or routes
   - Serve static content

5. **Command Plugins** [voltron/plugin.py:288-300](): Add commands to debuggers
   - Define command classes
   - Register commands with the debugger

Plugins are loaded from the plugin directories and registered with the `PluginManager` during initialization.

## Debugger Adaptor System

**Debugger Adaptor Class Hierarchy**
```mermaid
classDiagram
    class DebuggerAdaptor {
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +add_listener()
        +remove_listener()
        +update_state()
        +capabilities()
        +registers()
        +memory()
        +disassemble()
        +dereference()
        +command()
        +breakpoints()
        +backtrace()
    }
    
    class LLDBAdaptor {
        -host
        +registers()
        +memory()
        +disassemble()
        +dereference()
        +command()
        +breakpoints()
        +backtrace()
    }
    
    class GDBAdaptor {
        -listeners
        -host_lock
        -host
        -busy
        +registers()
        +memory()
        +disassemble()
        +command()
        +capabilities()
    }
    
    class VDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class WinDbgAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    DebuggerAdaptor <|-- LLDBAdaptor
    DebuggerAdaptor <|-- GDBAdaptor
    DebuggerAdaptor <|-- VDBAdaptor
    DebuggerAdaptor <|-- WinDbgAdaptor
```

Sources: [voltron/plugin.py:229-246]()

The debugger adaptor system provides a unified interface to different debuggers. The `DebuggerAdaptor` base class defines methods for querying debugger state and executing commands. Specific adaptor classes implement these methods for each supported debugger:

- `LLDBAdaptor`: For LLDB debugger
- `GDBAdaptor`: For GDB debugger
- `VDBAdaptor`: For VDB debugger
- `WinDbgAdaptor`: For WinDbg/CDB debugger

Each adaptor translates between Voltron's API and the specific debugger's API, providing a consistent interface for the rest of Voltron.

## View System

**View System Class Hierarchy**
```mermaid
classDiagram
    class VoltronView {
        +view_type
        +block
        +supports_blocking
        +add_generic_arguments()
        +configure_subparser()
        +build_config()
        +render()
        +setup()
        +cleanup()
        +build_requests()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +window_size()
        +colour()
        +format_header_footer()
        +pad_body()
        +truncate_body()
        +run()
        +handle_key()
    }
    
    class RegisterView {
        +configure_subparser()
        +build_requests()
        +render()
        +format_address()
        +format_flags()
        +format_jump()
    }
    
    class MemoryView {
        +configure_subparser()
        +build_requests()
        +generate_tokens()
        +render()
        +format_address()
    }
    
    class StackView {
        +configure_subparser()
        +build_requests()
        +render()
    }
    
    class DisasmView {
        +configure_subparser()
        +build_requests()
        +render()
    }
    
    class BreakpointsView {
        +build_requests()
        +render()
    }
    
    class BacktraceView {
        +build_requests()
        +render()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- RegisterView
    TerminalView <|-- MemoryView
    MemoryView <|-- StackView
    TerminalView <|-- DisasmView
    TerminalView <|-- BreakpointsView
    TerminalView <|-- BacktraceView
```

Sources: [voltron/view.py:126-464]()

The view system provides the user interface for Voltron. The class hierarchy includes:

### Base View Classes

- `VoltronView` [voltron/view.py:126-241](): Base class for all views
  - Handles configuration, command-line arguments
  - Defines lifecycle methods (setup, cleanup)
  - Supports both blocking and non-blocking modes

- `TerminalView` [voltron/view.py:243-464](): Extends VoltronView with terminal capabilities
  - Handles terminal rendering and formatting
  - Processes keyboard input
  - Implements scrolling and formatting

### Specialized Views

Specialized views extend these base classes to display specific types of debugging information:

- `RegisterView`: Displays CPU registers
- `MemoryView`: Displays memory contents
- `StackView`: Specialized memory view for stack contents
- `DisasmView`: Displays disassembled code
- `BreakpointsView`: Shows active breakpoints
- `BacktraceView`: Displays call stack information

Each view implements:
- `build_requests()`: Creates API requests for the data it needs
- `render()`: Displays the data in the appropriate format

## Summary

Voltron employs a well-structured, extensible architecture with several key design patterns:

1. **Client-Server Architecture**: Separates UI from debugger interaction
2. **Plugin System**: Enables extension through various plugin types
3. **Adaptor Pattern**: Provides uniform access to different debuggers
4. **Command Pattern**: Encapsulates requests as objects for processing
5. **Observer Pattern**: Notifies views of debugger state changes

This architecture allows Voltron to support multiple debuggers and view types while remaining flexible and extensible. For more detailed information about the plugin system, see [Plugin System](#2.1).

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/__init__.py](voltron/__init__.py)
- [voltron/plugin.py](voltron/plugin.py)

</details>



The Plugin System is a core architectural component of Voltron that enables extensibility through a modular design. It allows various parts of the debugger UI toolkit to be customized, replaced, or extended without modifying the core codebase. This page explains how the plugin system works, the different types of plugins, and how they're managed.

For information about specific plugin implementations, see:
- [API Plugins](#7)
- [Debugger Integration](#5)
- [Views](#6)
- [Web Interface](#8)

## Plugin Manager

The Plugin Manager is responsible for collecting, validating, and providing access to all plugins in the system. It's implemented as the `PluginManager` class in `voltron/plugin.py`.

### Key Components

The Plugin Manager maintains separate collections for each type of plugin:

```mermaid
classDiagram
    class PluginManager {
        -"_api_plugins": "defaultdict"
        -"_debugger_plugins": "defaultdict"
        -"_view_plugins": "defaultdict"
        -"_web_plugins": "defaultdict"
        -"_command_plugins": "defaultdict"
        +"register_plugins()"
        +"register_plugin(plugin)"
        +"valid_api_plugin(plugin)": "bool"
        +"valid_debugger_plugin(plugin)": "bool"
        +"valid_view_plugin(plugin)": "bool"
        +"valid_web_plugin(plugin)": "bool"
        +"valid_command_plugin(plugin)": "bool"
        +"api_plugin_for_request(request)"
        +"debugger_plugin_for_host(host)"
        +"view_plugin_with_name(name)"
        +"web_plugin_with_name(name)"
        +"command_plugin_with_name(name)"
    }
```

The Plugin Manager is initialized with empty collections for each plugin type, using Python's `defaultdict` to handle missing keys gracefully. A single instance of the Plugin Manager is created as `voltron.plugin.pm` and shared throughout the application.

Sources: [voltron/plugin.py:13-187]()

### Plugin Registration Process

Plugins are registered when Voltron starts up, in the `setup_env()` function in `voltron/__init__.py`, which calls `voltron.plugin.pm.register_plugins()`. The registration process follows this sequence:

```mermaid
sequenceDiagram
    participant Voltron as "Voltron (setup_env)"
    participant PM as "PluginManager"
    participant Plugin as "Plugin Class"
    
    Voltron->>PM: "register_plugins()"
    loop "For each plugin in env.plugins"
        PM->>Plugin: "initialise()"
        PM->>PM: "Validate plugin type"
        alt "Valid API plugin"
            PM->>PM: "_api_plugins[plugin.request] = plugin()"
        else "Valid debugger plugin"
            PM->>PM: "_debugger_plugins[plugin.host] = plugin()"
        else "Valid view plugin"
            PM->>PM: "_view_plugins[plugin.name] = plugin()"
        else "Valid web plugin"
            PM->>PM: "_web_plugins[plugin.name] = plugin()"
        else "Valid command plugin"
            PM->>PM: "_command_plugins[plugin.name] = plugin()"
            alt "debugger is loaded"
                PM->>Voltron: "debugger.register_command_plugin(plugin.name, plugin.command_class)"
            end
        end
    end
```

During registration, each plugin is validated to ensure it has all the required attributes for its type. If a plugin is valid, an instance is created and stored in the appropriate collection.

Sources: [voltron/__init__.py:35](), [voltron/plugin.py:31-89]()

## Plugin Types

Voltron supports five types of plugins, each with a specific role in the system. All plugin types inherit from the base `VoltronPlugin` class, which itself inherits from scruffy's `Plugin` class.

### Plugin Type Hierarchy

```mermaid
classDiagram
    class Plugin {
        +"scruffy.Plugin"
    }
    class VoltronPlugin {
        +"initialise()"
    }
    class APIPlugin {
        +"plugin_type": "api"
        +"request": "str"
        +"request_class": "class"
        +"response_class": "class"
        +"supported_hosts": "list"
    }
    class DebuggerAdaptorPlugin {
        +"plugin_type": "debugger"
        +"host": "str"
        +"adaptor_class": "class"
        +"supported_hosts": "list"
    }
    class ViewPlugin {
        +"plugin_type": "view"
        +"name": "str"
        +"view_class": "class"
    }
    class WebPlugin {
        +"plugin_type": "web"
        +"name": "str"
        +"app": "object"
        -"_dir": "str"
    }
    class CommandPlugin {
        +"plugin_type": "command"
        +"name": "str"
        +"command_class": "class"
    }
    
    Plugin <|-- VoltronPlugin
    VoltronPlugin <|-- APIPlugin
    VoltronPlugin <|-- DebuggerAdaptorPlugin
    VoltronPlugin <|-- ViewPlugin
    VoltronPlugin <|-- WebPlugin
    VoltronPlugin <|-- CommandPlugin
```

Sources: [voltron/plugin.py:190-297]()

### API Plugins

API plugins handle specific types of API requests. They define request and response classes for communicating with the server. Each API plugin is associated with a specific request type (e.g., 'registers', 'memory', 'disassemble').

**Required Attributes:**
- `plugin_type`: Must be 'api'
- `request`: The type of request handled by the plugin
- `request_class`: The class used to create requests
- `response_class`: The class used to create responses
- `supported_hosts`: List of debugger adaptor plugins that this plugin supports

Sources: [voltron/plugin.py:196-227]()

### Debugger Adaptor Plugins

Debugger adaptor plugins provide interfaces to different debuggers, such as LLDB, GDB, VDB, and WinDbg. They translate between Voltron's API and the specific debugger's API.

**Required Attributes:**
- `plugin_type`: Must be 'debugger'
- `host`: The name of the debugger host (e.g., 'lldb', 'gdb')
- `adaptor_class`: The class that implements the debugger adaptor

Sources: [voltron/plugin.py:229-247]()

### View Plugins

View plugins provide different ways to display debugging information, such as registers, memory, disassembly, etc. Each view plugin is associated with a specific view type.

**Required Attributes:**
- `plugin_type`: Must be 'view'
- `name`: The name of the view (e.g., 'register', 'disassembly')
- `view_class`: The main view class

Sources: [voltron/plugin.py:249-268]()

### Web Plugins

Web plugins provide web interfaces for Voltron, allowing users to interact with the debugger through a web browser.

**Required Attributes:**
- `plugin_type`: Must be 'web'
- `name`: The name of the web plugin
- `app`: A Flask app or similar

Sources: [voltron/plugin.py:270-286]()

### Command Plugins

Command plugins add custom commands to Voltron, extending its functionality through the debugger's command interface.

**Required Attributes:**
- `plugin_type`: Must be 'command'
- `name`: The name of the command plugin

Sources: [voltron/plugin.py:288-297]()

## Plugin Validation

During registration, each plugin is validated to ensure it has all the required attributes for its type. This is done through the various validation methods in the Plugin Manager:

| Validation Method | Description |
|-------------------|-------------|
| `valid_api_plugin(plugin)` | Validates API plugins have required attributes (request, request_class, response_class) |
| `valid_debugger_plugin(plugin)` | Validates debugger adaptor plugins have the host attribute |
| `valid_view_plugin(plugin)` | Validates view plugins have name and view_class attributes |
| `valid_web_plugin(plugin)` | Validates web plugins have the name attribute |
| `valid_command_plugin(plugin)` | Validates command plugins have the name attribute |

Each method checks that the plugin inherits from the appropriate base class and has all the required attributes.

Sources: [voltron/plugin.py:91-157]()

## Plugin Discovery and Loading

Plugins are discovered and loaded by the scruffy library, which is configured in the environment specification in `voltron/__init__.py`. The plugin directories are specified in the `Environment` configuration:

```
env = Environment(setup_logging=False,
    voltron_dir=Directory('~/.voltron', create=True,
        config=ConfigFile('config', defaults=File('config/default.cfg', parent=PackageDirectory()), apply_env=True),
        sock=File('{config:server.listen.domain}'),
        history=File('history'),
        user_plugins=PluginDirectory('plugins')
    ),
    pkg_plugins=PluginDirectory('plugins', parent=PackageDirectory())
)
```

This configuration tells scruffy to look for plugins in two directories:
1. `~/.voltron/plugins` (user-specific plugins)
2. `voltron/plugins` (packaged plugins)

Sources: [voltron/__init__.py:22-32]()

## Plugin System in Voltron Architecture

The following diagram shows how the Plugin System fits into the overall architecture of Voltron:

```mermaid
graph TD
    subgraph "Core Components"
        Server["Server"]
        Client["Client"]
    end
    
    subgraph "Plugin System"
        PluginManager["PluginManager"]
        APIPlugins["API Plugins"]
        DebuggerPlugins["Debugger Adaptor Plugins"]
        ViewPlugins["View Plugins"]
        WebPlugins["Web Plugins"]
        CommandPlugins["Command Plugins"]
    end
    
    subgraph "External"
        Debuggers["Debuggers (LLDB, GDB, etc.)"]
        UI["User Interface"]
    end
    
    Server --> APIPlugins
    APIPlugins --> DebuggerPlugins
    DebuggerPlugins --> Debuggers
    Client --> ViewPlugins
    Client --> WebPlugins
    Debuggers --> CommandPlugins
    
    PluginManager -- "manages" --> APIPlugins
    PluginManager -- "manages" --> DebuggerPlugins
    PluginManager -- "manages" --> ViewPlugins
    PluginManager -- "manages" --> WebPlugins
    PluginManager -- "manages" --> CommandPlugins
    
    ViewPlugins --> UI
    WebPlugins --> UI
```

Sources: [voltron/plugin.py:13-187](), [voltron/plugin.py:307-364]()

## Helper Functions

The plugin module provides several helper functions to make it easier to work with plugins throughout the codebase:

| Function | Description |
|----------|-------------|
| `api_request(request, *args, **kwargs)` | Creates an API request instance of the specified type |
| `api_response(request, *args, **kwargs)` | Creates an API response instance of the specified type |
| `debugger_adaptor(host, *args, **kwargs)` | Creates a debugger adaptor instance for the specified host |
| `view(name, *args, **kwargs)` | Creates a view instance of the specified type |
| `command(name, *args, **kwargs)` | Creates a command instance of the specified type |
| `web_plugins()` | Returns all web plugins |

These functions make it easy for other parts of Voltron to interact with plugins without having to directly access the Plugin Manager.

Sources: [voltron/plugin.py:310-363]()

## Creating Custom Plugins

To create a custom plugin for Voltron, you need to:

1. Create a new class that inherits from one of the plugin base classes (APIPlugin, DebuggerAdaptorPlugin, ViewPlugin, WebPlugin, or CommandPlugin)
2. Set the required attributes for your plugin type
3. Implement the necessary methods and functionality
4. Place your plugin file in one of the plugin directories (`~/.voltron/plugins` or `voltron/plugins`)

Example structure for a custom API plugin:
```python
from voltron.plugin import APIPlugin

class MyCustomAPIPlugin(APIPlugin):
    plugin_type = 'api'
    request = 'my_custom_request'
    request_class = MyCustomRequest
    response_class = MyCustomResponse
    supported_hosts = ['core']
    
    @classmethod
    def initialise(cls):
        super(MyCustomAPIPlugin, cls).initialise()
        # Additional initialization code here
```

When Voltron starts up, it will discover and register your plugin, making it available to the rest of the system.

Sources: [voltron/plugin.py:196-227]()

## Summary

The Plugin System is a crucial part of Voltron's architecture, providing modularity and extensibility. It allows different parts of the system to be customized or extended without modifying the core codebase. The system supports five types of plugins (API, debugger adaptor, view, web, and command), each with a specific role. 

Plugins are discovered, loaded, and validated by the Plugin Manager, which provides access to them through various methods. The plugin registration process initializes plugins and validates their required attributes before making them available to the rest of the system. Helper functions provide a convenient interface for working with plugins throughout the codebase.

This modular approach makes Voltron highly flexible and adaptable to different debugging scenarios, allowing users to extend its functionality with custom plugins for specific needs.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/Vagrantfile](tests/Vagrantfile)
- [voltron/config/default.cfg](voltron/config/default.cfg)

</details>



This page guides you through the installation and initial setup of Voltron, a debugger UI toolkit that enhances your debugging experience by enabling the attachment of specialized views to display data from your debugger. For detailed configuration options, see [Configuration](#3.1), and for more comprehensive usage examples, see [Basic Usage](#3.2).

## System Requirements

Voltron supports multiple debuggers across different platforms:

| Debugger | Platform Support |
|----------|-----------------|
| LLDB     | macOS, Linux    |
| GDB      | macOS, Linux    |
| VDB      | Linux           |
| WinDbg/CDB | Windows (via PyKD) |

The following architectures are supported depending on the debugger:

| Architecture | LLDB | GDB | VDB | WinDbg |
|--------------|------|-----|-----|--------|
| x86          | ✓    | ✓   | ✓   | ✓      |
| x86_64       | ✓    | ✓   | ✓   | ✓      |
| ARM          | ✓    | ✓   | ✓   | ✗      |
| ARM64        | ✓    | ✗   | ✗   | ✗      |
| PowerPC      | ✗    | ✓   | ✗   | ✗      |

Sources: [README.md:32-44]()

## Installation

### Using the Install Script

The simplest way to install Voltron is using the provided install script:

```bash
git clone https://github.com/snare/voltron
cd voltron
./install.sh
```

By default, the script installs Voltron into the user's `site-packages` directory. For system-wide installation, use the `-s` flag:

```bash
./install.sh -s
```

For virtual environment installation (LLDB only):

```bash
./install.sh -v /path/to/venv -b lldb
```

Sources: [README.md:46-65]()

### Dependencies

Voltron requires the following Python dependencies, which the install script will attempt to install:

- scruffington (≥0.3.9)
- flask and flask_restful
- blessed
- pygments
- requests and requests_unixsocket
- six
- pysigset
- cursor (Windows only)

Sources: [setup.py:59-72]()

### Platform-Specific Considerations

#### macOS
On macOS, Voltron should be installed using the system Python (/usr/bin/python) if you intend to use it with the LLDB included with Xcode or GDB installed via Homebrew.

#### Linux
On Linux, ensure that the Python version used to install Voltron matches the Python version linked with your debugger. You can check GDB's Python version with:

```bash
gdb -batch -q --nx -ex "pi print(sys.version_info.major)"
```

#### Windows
On Windows, Voltron is supported when run via Bash with a Linux userland. Testing is done with Git Bash and ConEmu.

Sources: [setup.py:10-53](), [README.md:144-147]()

## Initial Setup

### Configuring Debugger Init Scripts

Once Voltron is installed, you need to configure your debugger to load it at startup.

#### LLDB
Add the following line to your `.lldbinit` file:

```
command script import /path/to/voltron/entry.py
```

#### GDB
Add the following line to your `.gdbinit` file:

```
source /path/to/voltron/entry.py
```

#### VDB
Load Voltron after starting VDB:

```
script /path/to/voltron/entry.py
```

#### WinDbg/CDB
Load PyKD and Voltron when launching:

```
cdb -c '.load C:\path\to\pykd.pyd ; !py --global C:\path\to\voltron\entry.py' target_binary
```

Sources: [README.md:70-103]()

## Debugger Integration Flow

```mermaid
flowchart TD
    subgraph "Setup Steps"
        A["Install Voltron"]
        B["Configure Debugger Init Scripts"]
        C["Start Debugger"]
        D["Initialize Voltron (if needed)"]
        E["Start Voltron Views"]
        F["Debug Your Program"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [README.md:67-116]()

## Starting Voltron

The process for starting Voltron varies slightly depending on the debugger:

### LLDB

For recent versions of LLDB, Voltron initializes automatically:

```bash
lldb target_binary
```

For older versions, you need to manually initialize after loading the target:

```bash
lldb target_binary
(lldb) voltron init
```

### GDB

GDB loads Voltron automatically if properly configured in `.gdbinit`:

```bash
gdb target_binary
```

### VDB

For VDB, you need to manually load Voltron after starting:

```bash
./vdbbin target_binary
> script /path/to/voltron/entry.py
```

### WinDbg/CDB

WinDbg requires loading PyKD and Voltron when launching:

```bash
cdb -c '.load C:\path\to\pykd.pyd ; !py --global C:\path\to\voltron\entry.py' target_binary
```

Sources: [README.md:81-103]()

## Voltron Architecture Overview

```mermaid
graph TD
    subgraph "Debugger Host"
        LLDB["LLDB"]
        GDB["GDB"]
        VDB["VDB"]
        WinDbg["WinDbg/CDB"]
    end

    subgraph "Voltron Core"
        Server["Server"]
        Client["Client"]
        entry["entry.py"]
    end

    subgraph "Views"
        RegView["Register View"]
        DisView["Disassembly View"]
        StackView["Stack View"]
        MemView["Memory View"]
        BPView["Breakpoint View"]
        BTView["Backtrace View"]
    end

    LLDB --> entry
    GDB --> entry
    VDB --> entry
    WinDbg --> entry
    
    entry --> Server
    
    RegView --> Client
    DisView --> Client
    StackView --> Client
    MemView --> Client
    BPView --> Client
    BTView --> Client
    
    Client --> Server
    Server --> LLDB
    Server --> GDB
    Server --> VDB
    Server --> WinDbg
```

This diagram illustrates how Voltron integrates with debuggers and how the views communicate with the debugger through Voltron's client-server architecture.

## Starting Views

In a separate terminal, start one or more views:

```bash
voltron view register   # View CPU registers
voltron view stack      # View stack memory
voltron view disasm     # View disassembly
voltron view memory     # View memory
voltron view backtrace  # View call stack
voltron view breakpoints # View breakpoints
```

Views will automatically update when the debugger stops (at breakpoints, after stepping, etc.).

Sources: [README.md:104-116]()

## Basic Debugging Workflow

```mermaid
sequenceDiagram
    participant User
    participant Debugger as "Debugger (LLDB/GDB/etc.)"
    participant Voltron as "Voltron Server"
    participant View as "Voltron Views"
    
    User->>Debugger: Start debugger with target
    Debugger->>Voltron: Load Voltron
    Voltron->>Debugger: Register hooks
    User->>View: Start views in other terminals
    View->>Voltron: Connect to server
    User->>Debugger: Set breakpoint
    User->>Debugger: Run program
    Debugger->>Voltron: Notify stop at breakpoint
    Voltron->>View: Update view data
    View->>User: Display updated information
    User->>Debugger: Step/continue
    Debugger->>Voltron: Notify new state
    Voltron->>View: Update view data
    View->>User: Display updated information
```

This sequence diagram shows the basic workflow when using Voltron with a debugger.

Sources: [README.md:67-116]()

## Configuration Basics

Voltron uses a configuration file located at `~/.voltron/config`. The default configuration includes settings for:

- Server connection (domain socket or TCP)
- View appearance and behavior
- Key mappings for interactive views

A basic configuration file might look like:

```yaml
general:
  debug_logging: false
server:
  listen:
    domain: "~/.voltron/sock"
    tcp:
    - 127.0.0.1
    - 5555
view:
  api_url: http://localhost:5555/api/request
  reconnect: true
```

For a complete configuration reference, see [Configuration](#3.1).

Sources: [voltron/config/default.cfg:1-173]()

## Next Steps

Now that you have Voltron installed and set up:

1. Learn more about configuring Voltron to suit your needs in the [Configuration](#3.1) page
2. Explore detailed usage examples in the [Basic Usage](#3.2) page
3. Try different view combinations to create your ideal debugging environment

Remember that Voltron is designed to complement your existing debugger workflow, not replace it. You can use as many or as few views as you like.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/config/default.cfg](voltron/config/default.cfg)

</details>



This document explains how to configure Voltron, the multi-view debugger UI toolkit, through its configuration files. It covers the configuration file format, location, and the various configuration options available for customizing Voltron's behavior. For information about installing Voltron, see [Getting Started](#3), and for basic usage instructions, see [Basic Usage](#3.2).

## Configuration File Location and Format

Voltron uses YAML format for its configuration files. By default, Voltron looks for configuration in the following locations (in order of precedence):

1. `~/.voltron/config` - User-specific configuration
2. Default configuration bundled with Voltron

When Voltron starts, it loads the default configuration first, then applies any user configuration on top of it, overriding default values with user-specified ones.

```mermaid
flowchart TD
    A["Default Configuration
    (voltron/config/default.cfg)"] --> C["Merged Configuration"]
    B["User Configuration
    (~/.voltron/config)"] --> C
    C --> D["Voltron Runtime"]
```

Sources: [voltron/config/default.cfg:1-173]()

## Configuration Structure

The configuration file is organized into several main sections, each controlling different aspects of Voltron:

```mermaid
flowchart TD
    A["Configuration"] --> B["general"]
    A --> C["server"]
    A --> D["view"]
    A --> E["console"]
    
    D --> D1["all_views (global settings)"]
    D --> D2["register_view"]
    D --> D3["disassembly_view"]
    D --> D4["stack_view"]
    D --> D5["memory_view"]
    D --> D6["backtrace_view"]
    D --> D7["breakpoints_view"]
    D --> D8["custom named views"]
```

Sources: [voltron/config/default.cfg:1-173]()

### General Configuration

The `general` section contains high-level settings for Voltron:

| Setting | Description | Default |
|---------|-------------|---------|
| debug_logging | Enables or disables debug logging | false |

Sources: [voltron/config/default.cfg:1-2]()

### Server Configuration

The `server` section configures how the Voltron server listens for connections from views:

| Setting | Description | Default |
|---------|-------------|---------|
| listen.domain | Unix domain socket path | "~/.voltron/sock" |
| listen.tcp | Array of [host, port] for TCP listening | ["127.0.0.1", 5555] |

Sources: [voltron/config/default.cfg:3-8]()

### View Configuration

The `view` section is the most extensive part of the configuration, controlling how views connect to the server and how they display information.

#### Global View Connection Settings

| Setting | Description | Default |
|---------|-------------|---------|
| api_url | URL for views to connect to the server | "http://localhost:5555/api/request" |
| reconnect | Whether views should attempt to reconnect if the connection fails | true |

Sources: [voltron/config/default.cfg:10-12]()

#### All Views Settings

The `all_views` subsection contains settings that apply to all views by default, unless overridden in a specific view's configuration.

| Setting | Description | Default |
|---------|-------------|---------|
| clear | Whether to clear the view before each update | true |
| update_on | When to update the view (e.g., "stop") | "stop" |
| format.pygments_style | Syntax highlighting style | "volarized" |
| format.pygments_formatter | Terminal formatter for syntax highlighting | "terminal256" |

The `header` and `footer` subsections control the appearance of headers and footers in views:

| Setting | Description | Default |
|---------|-------------|---------|
| show | Whether to show the header/footer | true (header), false (footer) |
| pad | Padding character | " " |
| colour | Text color | "blue" |
| bg_colour | Background color | "grey" |
| attrs | Text attributes (e.g., "bold") | [] |

Each header/footer can have `label_left` and `label_right` settings, controlling the content and appearance of labels on each side.

The `pad` subsection controls view padding, and `keymap` defines keyboard shortcuts for view navigation.

Sources: [voltron/config/default.cfg:13-64]()

#### View-Specific Configuration

The configuration includes specific settings for each type of view:

1. **register_view** - Controls how CPU registers are displayed
2. **disassembly_view** - Controls the display of disassembled code
3. **stack_view** - Settings for the stack memory view
4. **memory_view** - Generic memory view configuration
5. **backtrace_view** - Controls how call stack traces are displayed
6. **breakpoints_view** - Configuration for displaying breakpoints

Each view can override the global settings and define additional view-specific settings. For example, the `register_view` has specialized format settings for labels and values:

```yaml
register_view:
  format:
    label_format: "{0}"
    label_func: str_upper
    label_colour: green
    value_format: "{0:0=16X}"
    value_colour_mod: red
```

Custom named views can also be defined, like `some_named_stack_view` in the default configuration.

Sources: [voltron/config/default.cfg:65-169]()

### Console Configuration

The `console` section controls the appearance of the Voltron console:

| Setting | Description | Default |
|---------|-------------|---------|
| prompt.format | Format string for the console prompt | "{red}voltron>{reset} " |

Sources: [voltron/config/default.cfg:170-172]()

## Configuration and Runtime System Interaction

The following diagram illustrates how the configuration system interacts with Voltron's components:

```mermaid
flowchart TD
    A["Configuration File"] --> B["Configuration Parser"]
    B --> C["Loaded Configuration"]
    
    C --> D["Server Component"]
    C --> E["View System"]
    C --> F["Console Component"]
    
    D --> G["Socket/TCP Listeners"]
    E --> H["View Formatting"]
    E --> I["View Behavior"]
    E --> J["Keymap"]
    F --> K["Console Appearance"]
    
    subgraph "View Instances"
        L["register_view"]
        M["memory_view"]
        N["disassembly_view"]
        O["other views..."]
    end
    
    H --> View Instances
    I --> View Instances
    J --> View Instances
```

Sources: [voltron/config/default.cfg:1-173]()

## Example: Customizing View Appearance

To customize the appearance of views, create a `~/.voltron/config` file with the sections you want to override. For example, to change the color scheme and header format for all views:

```yaml
view:
  all_views:
    format:
      pygments_style: monokai
    header:
      colour: white
      bg_colour: black
      label_left:
        colour: cyan
```

This will override just these specific settings while keeping all other default settings intact.

## Example: Changing Server Connection Settings

If you want to change how views connect to the server, modify the `server` and `view` sections accordingly:

```yaml
server:
  listen:
    tcp:
    - 0.0.0.0  # Listen on all interfaces
    - 5555
view:
  api_url: http://your-server-address:5555/api/request
  reconnect: true
```

## Tips for Configuration

1. **Incremental Changes**: Only specify the settings you want to change in your custom configuration file, not the entire configuration.
2. **View-Specific Overrides**: Use view-specific sections to override global settings for just one type of view.
3. **Custom Named Views**: Create custom named views with specific settings for different debugging scenarios.
4. **Configuration Testing**: After modifying your configuration, test it by running Voltron to ensure the changes work as expected.

Remember that some configuration changes may require restarting Voltron to take effect.

Sources: [voltron/config/default.cfg:1-173]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/Vagrantfile](tests/Vagrantfile)
- [voltron/entry.py](voltron/entry.py)
- [voltron/main.py](voltron/main.py)
- [voltron/plugins/debugger/dbg_vdb.py](voltron/plugins/debugger/dbg_vdb.py)
- [voltron/plugins/debugger/dbg_windbg.py](voltron/plugins/debugger/dbg_windbg.py)

</details>



This page covers the basic usage of Voltron, a debugger UI toolkit that works with LLDB, GDB, VDB, and WinDbg. It explains how to start Voltron with different debuggers and how to use its various views. For information about configuring Voltron, see [Configuration](#3.1).

## Starting Voltron

Voltron uses a client-server architecture where the server component runs within the debugger and the client views connect to it. The first step is to load Voltron into your debugger.

```mermaid
flowchart TD
    subgraph "Debugger Host Environment"
        dbg[("Debugger<br/>(LLDB/GDB/VDB/WinDbg)")]
        entry["entry.py"]
        voltron_server["Voltron Server"]
        dbg -- "1. Load" --> entry
        entry -- "2. Initialize" --> voltron_server
    end
    
    subgraph "Terminal Windows"
        term1["Terminal 1<br/>Register View"]
        term2["Terminal 2<br/>Stack View"]
        term3["Terminal 3<br/>Disasm View"]
    end
    
    voltron_server <--> term1
    voltron_server <--> term2
    voltron_server <--> term3
```

Sources: [voltron/entry.py:1-22](), [README.md:66-115]()

### LLDB

To start Voltron with LLDB, first source the entry.py script:

```
$ lldb target_binary
(lldb) command script import /path/to/voltron/entry.py
```

On recent versions of LLDB, Voltron will initialize automatically. On older versions, you need to initialize it manually after loading your target:

```
(lldb) voltron init
```

Sources: [README.md:70-89](), [voltron/entry.py:6-8]()

### GDB

To start Voltron with GDB, source the entry.py script:

```
$ gdb target_binary
(gdb) source /path/to/voltron/entry.py
```

GDB will initialize Voltron automatically.

Sources: [README.md:91-94](), [voltron/entry.py:10-12]()

### VDB

To start Voltron with VDB, load your target and then source the entry.py script:

```
$ ./vdbbin target_binary
> script /path/to/voltron/entry.py
```

Sources: [README.md:96-99](), [voltron/entry.py:14-16](), [voltron/plugins/debugger/dbg_vdb.py]()

### WinDbg/CDB

WinDbg/CDB support requires PyKD and is best run via Bash with a Linux userland. PyKD and Voltron can be loaded in one command:

```
$ cdb -c '.load C:\path\to\pykd.pyd ; !py --global C:\path\to\voltron\entry.py' target_binary
```

Sources: [README.md:100-102](), [voltron/entry.py:18-22](), [voltron/plugins/debugger/dbg_windbg.py]()

## Using Voltron Views

Once Voltron is loaded into your debugger, you can start views in separate terminal windows. Each view provides a different perspective on the program being debugged.

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        cmd["voltron view (command)"]
        register["register"]
        stack["stack"]
        disasm["disassembly"]
        memory["memory"]
        breakpoints["breakpoints"]
        backtrace["backtrace"]
        
        cmd --> register
        cmd --> stack
        cmd --> disasm
        cmd --> memory
        cmd --> breakpoints
        cmd --> backtrace
    end
    
    subgraph "Voltron Components"
        cli["main.py"]
        view["View System"]
        client["Client"]
        
        cmd --> cli
        cli --> view
        view --> client
    end
    
    client --> server["Server"]
    server --> debugger["Debugger Adaptor"]
```

Sources: [voltron/main.py:15-53](), [README.md:104-116]()

### Starting Views

To start a view, open a new terminal window and run one of the following commands:

```
$ voltron view register
$ voltron view stack
$ voltron view disasm
$ voltron view memory
$ voltron view breakpoints
$ voltron view backtrace
```

You can also use the shorthand syntax:

```
$ voltron v r   # register view
$ voltron v s   # stack view
$ voltron v d   # disassembly view
$ voltron v m   # memory view
$ voltron v b   # breakpoints view
$ voltron v t   # backtrace view
```

Sources: [voltron/main.py:23-34](), [README.md:106-109]()

### View Options

Each view has its own set of options for customization. You can see the available options by running:

```
$ voltron view <view_name> --help
```

Some common options include:

| View | Common Options | Description |
|------|----------------|-------------|
| Register | `--arch` | Target architecture |
|  | `--reg` | Specific registers to display |
| Memory | `--address` | Start address for memory display |
|  | `--length` | Number of bytes to display |
| Disassembly | `--address` | Address to disassemble |
|  | `--count` | Number of instructions to display |
| Stack | `--length` | Number of bytes to display |

Sources: [voltron/main.py:25-34]()

## Debugging Workflow

The typical workflow when using Voltron involves:

1. Starting the debugger and loading Voltron
2. Setting up the desired views in separate terminal windows
3. Setting breakpoints
4. Running the program
5. Examining state at breakpoints using the views

```mermaid
sequenceDiagram
    participant User
    participant Debugger
    participant Voltron
    participant Views
    
    User->>Debugger: Start debugger
    User->>Debugger: Load Voltron
    Debugger->>Voltron: Initialize
    User->>Views: Start views
    Views->>Voltron: Connect
    User->>Debugger: Set breakpoints
    User->>Debugger: Run program
    Debugger->>Voltron: Stop at breakpoint
    Voltron->>Views: Update displays
    User->>Views: Examine state
    User->>Debugger: Continue execution
    loop While debugging
        Debugger->>Voltron: Stop at next point
        Voltron->>Views: Update displays
        User->>Views: Examine state
        User->>Debugger: Next command
    end
```

Sources: [README.md:110-116]()

### Setting Breakpoints

Set breakpoints using your debugger's native commands:

```
(lldb) b main
(gdb) b main
```

### Running and Stopping

Run your program using your debugger's native commands:

```
(lldb) run
(gdb) run
```

When the program stops at a breakpoint, all Voltron views will automatically update to show the current state. You can then use your debugger's native commands to step through the code, and the views will update after each step.

Sources: [README.md:112-116]()

## Multi-View Layout Example

Here's an example of how you might arrange multiple Voltron views to create a comprehensive debugging interface:

```mermaid
flowchart TD
    subgraph "Terminal Layout"
        subgraph "Debugger Terminal"
            dbg_term["Debugger CLI<br/>(LLDB/GDB/VDB/WinDbg)"]
        end
        
        subgraph "View Terminals"
            direction LR
            reg_view["Register View<br/>voltron view register"]
            stack_view["Stack View<br/>voltron view stack"]
            disasm_view["Disassembly View<br/>voltron view disasm"]
            mem_view["Memory View<br/>voltron view memory"]
        end
    end
    
    dbg_term --> reg_view
    dbg_term --> stack_view
    dbg_term --> disasm_view
    dbg_term --> mem_view
```

Sources: [README.md:19-21]()

## Troubleshooting

If you encounter issues with Voltron:

1. Ensure that Voltron is properly installed for the Python version used by your debugger
2. Check that you've initialized Voltron correctly for your specific debugger
3. Verify that your views are connecting to the correct Voltron server
4. Try running with debugging enabled: `voltron view <view_name> --debug`

Sources: [README.md:126-139]()

For more detailed information:
- On debugger adaptor specifics, see [LLDB Adaptor](#5.1), [GDB Adaptor](#5.2), or [Other Debugger Adaptors](#5.3)
- For details on specific views, see [Views](#6)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api_message_tests.py](tests/api_message_tests.py)
- [voltron/api.py](voltron/api.py)
- [voltron/core.py](voltron/core.py)

</details>



## Overview

This page documents the primary core components that make up the Voltron debugger UI toolkit. These components form the foundation of Voltron's architecture, enabling communication between debuggers and views. The core components include the Server, Client, and API messaging system.

For information about the plugin system that extends these core components, see [Plugin System](#2.1).

```mermaid
graph TD
    subgraph "Core Components"
        Server["Server
        Handles client requests
        Communicates with debugger"]
        Client["Client
        Sends requests to server
        Used by views"]
        API["API Message System
        Defines request/response format
        Handles message serialization"]
    end

    Server --- API
    Client --- API
    
    Views["Views"] --> Client
    Server --> DebuggerAdaptors["Debugger Adaptors"]
    DebuggerAdaptors --> Debuggers["Debuggers (LLDB, GDB, etc.)"]
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:391-587](), [voltron/api.py:170-282]()

## Server

The Server is the central component of Voltron, responsible for handling requests from clients and communicating with the debugger. It runs in the same process as the debugger and acts as a bridge between the UI views and the debugging session.

```mermaid
classDiagram
    class Server {
        -threads: list
        -listeners: list
        -is_running: bool
        -queue: list
        -queue_lock: Lock
        +start()
        +stop()
        +handle_request(data)
        +cancel_queue()
        +dispatch_queue()
        +dispatch_request(req)
    }
    
    class VoltronWSGIServer {
        -clients: list
        +finish_request()
        +shutdown()
    }
    
    class ThreadedVoltronWSGIServer {
    }
    
    class ThreadedUnixWSGIServer {
    }
    
    class APIFlaskApp {
        -server: Server
        +api_post()
        +api_get()
    }
    
    Server --> VoltronWSGIServer: uses
    VoltronWSGIServer <|-- ThreadedVoltronWSGIServer
    VoltronWSGIServer <|-- ThreadedUnixWSGIServer
    Server --> APIFlaskApp: creates
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:307-370]()

### Server Functionality

The Server provides the following key functionality:

1. **Request Handling**: Receives API requests from clients, validates them, and dispatches them to the appropriate handlers
2. **Queuing System**: Manages a queue of requests when the debugger is running
3. **Web Server Interface**: Exposes an HTTP API for clients to connect to
4. **Multi-transport Support**: Supports both TCP sockets and Unix domain sockets for communication

### Server Lifecycle

When the Server is started:

1. It initializes a Flask application that serves the API endpoints
2. It starts listeners for the configured transports (TCP and/or Unix domain sockets)
3. Each listener runs in its own thread
4. It sets `is_running` to `True`

When the Server is stopped:

1. It stops all listeners
2. It cancels any pending requests in the queue
3. It joins all threads
4. It sets `is_running` to `False`

### Request Processing

The server processes requests in the following manner:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant D as Debugger

    C->>S: send_request(APIRequest)
    S->>S: handle_request(data)
    S->>S: validate request
    alt Blocking request
        S->>S: queue request
        S->>D: wait for debugger stop
        D-->>S: debugger stopped
        S->>S: dispatch_queue()
        S->>S: dispatch_request(req)
        S-->>C: response
    else Non-blocking request
        S->>S: dispatch_request(req)
        S-->>C: response
    end
```

Sources: [voltron/core.py:194-250](), [voltron/core.py:264-303]()

### Key Server Methods

- `start()`: Starts the server and listeners
- `stop()`: Stops the server and cancels any pending requests
- `handle_request(data)`: Processes an incoming request from a client
- `dispatch_queue()`: Dispatches all queued requests when the debugger stops
- `dispatch_request(req)`: Handles a single request

## Client

The Client is used by views to communicate with the server. It provides an interface for sending API requests and handling responses.

```mermaid
classDiagram
    class Client {
        -session: Session
        -url: string
        -callback: function
        -build_requests: function
        -done: bool
        -server_version: APIResponse
        -block: bool
        -supports_blocking: bool
        +send_request(request)
        +send_requests(*args)
        +create_request(request_type, *args, **kwargs)
        +perform_request(request_type, *args, **kwargs)
        +update()
        +run(build_requests, callback)
        +start(build_requests, callback)
        +stop()
    }
    
    class ClientThread {
        -request: APIRequest
        -response: APIResponse
        -exception: Exception
        -client: Client
        +run()
    }
    
    Client --> ClientThread: creates
```

Sources: [voltron/core.py:373-389](), [voltron/core.py:391-587]()

### Client Functionality

The Client provides the following key functionality:

1. **Request Sending**: Creates and sends API requests to the server
2. **Response Handling**: Processes API responses from the server
3. **View Updates**: Calls a callback function with the response data to update views
4. **Operation Modes**: Supports both synchronous (blocking) and asynchronous (non-blocking) operation

### Client Operation Modes

The Client can operate in two modes:

1. **Blocking Mode**: The client sends requests that block until the debugger stops. This is the default mode for most views.
2. **Non-blocking Mode**: The client sends a "null" request that blocks until the debugger stops, then sends the actual requests. This is used when a view doesn't support blocking.

### Client Lifecycle

A typical Client usage pattern is:

1. A view creates a Client instance
2. The view provides a `build_requests` function that creates the necessary requests
3. The view provides a `callback` function that processes the responses
4. The view calls `client.start()` to begin a loop of sending requests and updating
5. When the view is closed, it calls `client.stop()` to terminate the loop

```mermaid
sequenceDiagram
    participant V as View
    participant C as Client
    participant S as Server
    
    V->>C: create(build_requests, callback)
    V->>C: start()
    loop Until stopped
        alt First request
            C->>S: perform_request('version')
            S-->>C: server_version
        end
        alt Blocking mode
            C->>C: build_requests()
            C->>S: send_requests(requests)
            S-->>C: responses
            C->>V: callback(responses)
        else Non-blocking mode
            C->>S: perform_request('null', block=True)
            S-->>C: response
            C->>C: build_requests()
            C->>S: send_requests(requests)
            S-->>C: responses
            C->>V: callback(responses)
        end
    end
    V->>C: stop()
```

Sources: [voltron/core.py:507-587]()

### Key Client Methods

- `send_request(request)`: Sends a single request to the server
- `send_requests(*args)`: Sends multiple requests in parallel
- `create_request(request_type, *args, **kwargs)`: Creates a request of the specified type
- `perform_request(request_type, *args, **kwargs)`: Creates and sends a request
- `update()`: Builds requests, sends them, and calls the callback with the results
- `run(build_requests=None, callback=None)`: Runs the client in a loop
- `start(build_requests=None, callback=None)`: Starts the client in a background thread
- `stop()`: Stops the client's background thread

## API Message System

The API message system defines the format of messages exchanged between clients and the server. It provides classes for serializing and deserializing messages, and defining the structure of requests and responses.

```mermaid
classDiagram
    class APIMessage {
        +_top_fields: list
        +_fields: dict
        +_encode_fields: list
        +type: string
        +to_dict()
        +from_dict(d)
        +to_json()
        +from_json(data)
        +validate()
    }
    
    class APIRequest {
        +request: string
        +block: bool
        +timeout: int
        +response: APIResponse
        +wait_event: Event
        +timed_out: bool
        +dispatch()
        +wait()
        +signal()
    }
    
    class APIResponse {
        +status: string
        +is_success: bool
        +is_error: bool
    }
    
    class APISuccessResponse {
        +status = "success"
    }
    
    class APIErrorResponse {
        +status = "error"
        +code: int
        +message: string
        +timed_out: bool
    }
    
    APIMessage <|-- APIRequest
    APIMessage <|-- APIResponse
    APIResponse <|-- APISuccessResponse
    APIResponse <|-- APIErrorResponse
    APIErrorResponse <|-- APIGenericErrorResponse
    APIErrorResponse <|-- APIInvalidRequestErrorResponse
    APIErrorResponse <|-- APIPluginNotFoundErrorResponse
    APIErrorResponse <|-- APIDebuggerHostNotSupportedErrorResponse
    APIErrorResponse <|-- APITimedOutErrorResponse
    APIErrorResponse <|-- APIDebuggerNotPresentErrorResponse
```

Sources: [voltron/api.py:170-445]()

### Message Structure

All API messages (both requests and responses) inherit from the `APIMessage` class, which provides:

1. **Field Definitions**: Messages define their fields in `_top_fields` and `_fields`
2. **Serialization**: Methods for converting between Python objects and JSON
3. **Validation**: Ensuring that required fields are present

#### Request Format

A typical request JSON format looks like:

```json
{
  "type": "request",
  "request": "registers",
  "block": true,
  "timeout": 10,
  "data": {
    "target_id": 0,
    "registers": ["rax", "rbx"]
  }
}
```

#### Response Format

A typical success response JSON format looks like:

```json
{
  "type": "response",
  "status": "success",
  "data": {
    "registers": {
      "rax": "0x0000000000000000",
      "rbx": "0x0000000000000000"
    }
  }
}
```

A typical error response JSON format looks like:

```json
{
  "type": "response",
  "status": "error",
  "data": {
    "code": 4096,
    "message": "An error occurred"
  }
}
```

### Request Processing Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant P as Plugin
    
    C->>C: create_request(request_type)
    C->>C: to_json()
    C->>S: HTTP POST /api/request
    S->>S: handle_request(data)
    S->>S: APIRequest(data)
    S->>S: api_request(req.request, data)
    S->>P: req.dispatch()
    P-->>S: response
    S-->>C: HTTP Response (JSON)
    C->>C: APIResponse(data)
```

Sources: [voltron/core.py:194-250](), [voltron/api.py:268-313]()

### Key API Classes

- `APIMessage`: Base class for all API messages
- `APIRequest`: Base class for requests sent from clients to the server
- `APIResponse`: Base class for responses sent from the server to clients
- `APISuccessResponse`: Response indicating success
- `APIErrorResponse`: Response indicating an error
- Various specialized error response classes for different error conditions

## Interaction Between Components

The core components interact to provide the complete Voltron functionality. Here's a high-level view of how they work together:

```mermaid
sequenceDiagram
    participant View
    participant Client
    participant Server
    participant Adaptor
    participant Debugger
    
    View->>Client: create(build_requests, callback)
    View->>Client: start()
    
    loop Until View Closed
        Client->>Server: send_request(APIRequest)
        Server->>Server: handle_request(data)
        
        alt Non-blocking request
            Server->>Adaptor: req.dispatch()
            Adaptor->>Debugger: API calls
            Debugger-->>Adaptor: results
            Adaptor-->>Server: response
            Server-->>Client: response
            Client->>View: callback(results)
        else Blocking request
            Server->>Server: queue request
            
            Debugger->>Adaptor: stop event
            Adaptor->>Server: update_state()
            Server->>Server: dispatch_queue()
            
            Server->>Adaptor: req.dispatch()
            Adaptor->>Debugger: API calls
            Debugger-->>Adaptor: results
            Adaptor-->>Server: response
            Server-->>Client: response
            Client->>View: callback(results)
        end
    end
    
    View->>Client: stop()
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:391-587](), [voltron/api.py:268-313]()

## Summary

The core components of Voltron form a robust architecture for connecting debuggers to user interfaces:

1. The **Server** handles requests from clients and communicates with the debugger
2. The **Client** is used by views to send requests to the server and process responses
3. The **API Message System** defines the format of messages exchanged between clients and the server

These components work together to provide a foundation for Voltron's extensible plugin system and various view types.

For more information about other Voltron components, see:
- [Server](#4.1) for details about the server component
- [Client](#4.2) for details about the client component
- [API System](#4.3) for details about the API message system
- [Plugin System](#2.1) for information about Voltron's extensibility mechanism
- [Architecture](#2) for a high-level overview of the system

---

# Page: Server

# Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/http_api_tests.py](tests/http_api_tests.py)
- [voltron/core.py](voltron/core.py)

</details>



## Purpose and Scope

This page documents the Server component in the Voltron debugger UI toolkit. The Server is a core component that acts as an intermediary between the debugger host (like LLDB, GDB) and the view clients. It provides an HTTP-based API for clients to query debugging information and handles request queuing, dispatching, and response formatting. This document covers the Server's architecture, components, request handling flow, lifecycle, and interaction with other parts of the system.

For details about how clients communicate with the server, see [Client](#4.2).

## Server Architecture

The Server component uses a Flask-based web server that handles REST API requests from clients. It can listen on both TCP sockets and Unix domain sockets (on non-Windows platforms). The Server employs a request queue mechanism for handling blocking requests and dispatches requests to the appropriate API plugins.

```mermaid
classDiagram
    class Server {
        -threads
        -listeners
        -is_running
        -queue
        -queue_lock
        +start()
        +stop()
        +handle_request()
        +cancel_queue()
        +dispatch_queue()
        +dispatch_request()
    }
    
    class APIFlaskApp {
        -server
        +api_post()
        +api_get()
    }
    
    class RootFlaskApp {
        +index()
    }
    
    class VoltronWSGIServer {
        +clients
        +finish_request()
        +shutdown()
    }
    
    class ThreadedVoltronWSGIServer {
    }
    
    class UnixWSGIServer {
    }
    
    class ThreadedUnixWSGIServer {
    }
    
    Server --> APIFlaskApp : creates
    Server --> RootFlaskApp : creates
    Server --> ThreadedVoltronWSGIServer : creates for TCP
    Server --> ThreadedUnixWSGIServer : creates for Unix socket
    VoltronWSGIServer <|-- ThreadedVoltronWSGIServer
    UnixWSGIServer <|-- ThreadedUnixWSGIServer
```

**Diagram: Server Component Class Structure**

Sources: [voltron/core.py:122-304]()

## Server Components

### Main Server Class

The `Server` class is defined in `voltron/core.py` and serves as the central component for handling client requests. It's instantiated by the debugger host and manages the following:

- A list of listener threads and server instances
- A request queue for blocking requests
- Methods for starting and stopping the server
- Methods for handling and dispatching requests

```mermaid
graph TD
    subgraph "Server Class Components"
        server["Server Instance"]
        queue["Request Queue"]
        listeners["Socket Listeners"]
        dispatcher["Request Dispatcher"]
        
        server --> queue
        server --> listeners
        server --> dispatcher
    end
    
    subgraph "External Components"
        client["Client"]
        debugger["Debugger Adaptor"]
        plugins["API Plugins"]
    end
    
    client --> listeners: "Sends requests"
    listeners --> dispatcher: "Forwards requests"
    dispatcher --> queue: "Queues blocking requests"
    dispatcher --> plugins: "Dispatches to API plugins"
    plugins --> debugger: "Makes API calls"
    debugger --> dispatcher: "Returns results"
    dispatcher --> client: "Returns responses"
```

**Diagram: Server Internal Components and Interactions**

Sources: [voltron/core.py:122-144](), [voltron/core.py:194-304]()

### Flask Applications

The Server uses two Flask applications to handle HTTP requests:

1. **RootFlaskApp**: Handles requests to the root URL and redirects to the UI if available.
2. **APIFlaskApp**: Processes API requests at the `/api` endpoint, with two main routes:
   - POST to `/api/request` for JSON-encoded API requests
   - GET to `/api/<request_name>` for simplified URL-based requests

Sources: [voltron/core.py:79-120]()

### Custom WSGI Server Implementations

The Server uses custom WSGI server implementations for handling connections:

1. **VoltronWSGIServer**: A base class that extends Werkzeug's `BaseWSGIServer` to handle client disconnections gracefully.
2. **ThreadedVoltronWSGIServer**: A threaded version for handling multiple concurrent connections.
3. **UnixWSGIServer** and **ThreadedUnixWSGIServer**: (Non-Windows only) Custom implementations for Unix domain sockets.

Sources: [voltron/core.py:307-371]()

## Request Handling Flow

The Server follows a specific sequence to handle API requests:

```mermaid
sequenceDiagram
    participant Client
    participant APIFlaskApp
    participant Server
    participant APIPlugin
    participant Debugger
    
    Client->>APIFlaskApp: HTTP Request
    Note over APIFlaskApp: POST /api/request or<br>GET /api/request_name
    APIFlaskApp->>Server: handle_request()
    Server->>Server: Parse request
    
    alt Invalid Request
        Server-->>APIFlaskApp: APIInvalidRequestErrorResponse
        APIFlaskApp-->>Client: Error Response
    else No Debugger
        Server-->>APIFlaskApp: APIDebuggerNotPresentErrorResponse
        APIFlaskApp-->>Client: Error Response
    else Blocking Request
        Server->>Server: Add to queue
        Note over Server: Request waits in queue<br>until debugger stops
        Debugger->>Server: dispatch_queue()
        Server->>APIPlugin: dispatch_request()
        APIPlugin->>Debugger: Make API call
        Debugger-->>APIPlugin: Return result
        APIPlugin-->>Server: Format response
        Server-->>APIFlaskApp: Return response
        APIFlaskApp-->>Client: HTTP Response
    else Non-blocking Request
        Server->>APIPlugin: dispatch_request()
        APIPlugin->>Debugger: Make API call
        Debugger-->>APIPlugin: Return result
        APIPlugin-->>Server: Format response
        Server-->>APIFlaskApp: Return response
        APIFlaskApp-->>Client: HTTP Response
    end
```

**Diagram: Request Handling Sequence**

Sources: [voltron/core.py:194-304]()

### Request Queue Mechanism

The Server uses a queue mechanism for handling blocking requests. When a request is marked as `block=True`, it's added to the queue and waits until the debugger stops execution (e.g., at a breakpoint). When the debugger stops, it calls the Server's `dispatch_queue` method, which processes all queued requests.

Sources: [voltron/core.py:224-243](), [voltron/core.py:264-278]()

## Server Lifecycle

### Starting the Server

When `server.start()` is called, the Server:

1. Creates a Flask app with appropriate middleware 
2. Sets up listeners based on configuration
3. Starts listener threads for TCP and Unix domain sockets

The configuration specifies which interfaces and ports to listen on:

```python
voltron.config.server.listen.tcp = ["127.0.0.1", 5555]
voltron.config.server.listen.domain = "~/.voltron.sock"
```

Sources: [voltron/core.py:135-173]()

### Stopping the Server

When `server.stop()` is called, the Server:

1. Stops all listeners
2. Cancels any queued requests
3. Closes all sockets
4. Joins all threads

Sources: [voltron/core.py:175-192]()

### Handling Debugger Events

When the debugger stops (e.g., at a breakpoint), it calls the Server's `dispatch_queue` method, which processes any queued requests and sends responses back to waiting clients.

Sources: [voltron/core.py:264-278]()

## API Endpoint Structure

The Server exposes several API endpoints:

```mermaid
graph TD
    subgraph "Server API Structure"
        root["/"]
        api["/api"]
        apiRequest["/api/request"]
        apiType["/api/{request_type}"]
        
        root --> api
        api --> apiRequest
        api --> apiType
        
        apiType --> registers["/api/registers"]
        apiType --> memory["/api/memory"]
        apiType --> disassemble["/api/disassemble"]
        apiType --> command["/api/command"]
        apiType --> stack["/api/stack"]
        apiType --> state["/api/state"]
        apiType --> version["/api/version"]
        apiType --> breakpoints["/api/breakpoints"]
        apiType --> backtrace["/api/backtrace"]
    end
```

**Diagram: Server API Endpoint Structure**

Sources: [voltron/core.py:89-103](), [tests/http_api_tests.py:78-163]()

### API Request Processing

1. The Server receives an API request via the Flask app.
2. It parses and validates the request using the `APIRequest` class.
3. It creates the appropriate API request object based on the request type.
4. It dispatches the request to the appropriate API plugin.
5. The API plugin processes the request and returns a response.
6. The Server formats the response and returns it to the client.

Sources: [voltron/core.py:194-304]()

## Error Handling

The Server handles various error conditions, including:

| Error Type | Error Response | Description |
|------------|----------------|-------------|
| Invalid JSON | `APIInvalidRequestErrorResponse` | Request data is not valid JSON |
| Invalid Request | `APIPluginNotFoundErrorResponse` | Request type is unknown or invalid |
| Missing Fields | `APIMissingFieldErrorResponse` | Required fields are missing |
| No Debugger | `APIDebuggerNotPresentErrorResponse` | Debugger is not available |
| Request Timeout | `APITimedOutErrorResponse` | Request timed out |
| Server Not Running | `APIServerNotRunningErrorResponse` | Server is not running |

Sources: [voltron/core.py:196-248](), [tests/http_api_tests.py:145-156]()

## Server Integration with Other Components

The Server integrates with several other components in the Voltron system:

1. **Debugger Adaptor**: The Server communicates with the debugger through the Debugger Adaptor to execute commands and retrieve information.
2. **Plugin Manager**: The Server uses the Plugin Manager to find the appropriate API plugin for each request.
3. **API Plugins**: The Server dispatches requests to API plugins, which implement the specific functionality for each request type.
4. **Web Plugins**: The Server serves static files for web plugins.
5. **Client**: The Server responds to requests from clients.

Sources: [voltron/core.py:135-155](), [voltron/core.py:280-303]()

## HTTP API Examples

The Server's HTTP API can be accessed through simple HTTP requests. Here are some examples:

1. Get register values:
   ```
   GET http://localhost:5555/api/registers
   ```

2. Get memory at an address with a specified length:
   ```
   GET http://localhost:5555/api/memory?address=0x10000&length=64
   ```

3. Get disassembly with a specified count:
   ```
   GET http://localhost:5555/api/disassemble?count=16
   ```

4. Execute a debugger command:
   ```
   GET http://localhost:5555/api/command?command=reg%20read
   ```

Sources: [tests/http_api_tests.py:78-134]()

## Summary

The Server component is the central hub of Voltron's architecture, handling communication between clients and the debugger through an HTTP API. It provides a robust mechanism for queuing and dispatching requests, handling errors, and returning formatted responses to clients. The Server's pluggable design allows it to be extended with additional API endpoints and functionality.

---

# Page: Client

# Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/gdb_cli_tests.py](tests/gdb_cli_tests.py)
- [tests/lldb_cli_tests.py](tests/lldb_cli_tests.py)
- [voltron/core.py](voltron/core.py)
- [voltron/plugins/api/write_memory.py](voltron/plugins/api/write_memory.py)
- [voltron/repl.py](voltron/repl.py)

</details>



The Voltron Client component is a key part of the Voltron debugger UI toolkit that facilitates communication between views and the server. It provides an abstraction layer that allows views to send requests to the server and receive responses without having to deal with the details of the underlying communication protocol.

For information about the Server component, see [Server](#4.1). For information about the API message system used for communication, see [API System](#4.3).

## Architecture Overview

The Client fits into Voltron's architecture as the intermediary between views and the server:

```mermaid
flowchart LR
    subgraph "Views"
        RV["RegisterView"]
        MV["MemoryView"]
        DV["DisasmView"]
        SV["StackView"]
        OV["Other Views"]
    end

    subgraph "Core Components"
        C["Client"]
        S["Server"]
    end

    subgraph "Debugger"
        DA["DebuggerAdaptor"]
        DH["Debugger Host (LLDB, GDB, etc.)"]
    end

    RV --> C
    MV --> C
    DV --> C
    SV --> C
    OV --> C
    C --> S
    S --> DA
    DA --> DH
```

Views build requests using the Client, which sends them to the Server. The Server processes requests through the appropriate debugger adaptor, which interacts with the debugger host.

Sources: [voltron/core.py:391-587]()

## Client Class

The `Client` class is defined in `voltron/core.py` and provides the primary interface for views to communicate with the server:

```mermaid
classDiagram
    class Client {
        +__init__(host, port, sockfile, url, build_requests, callback, supports_blocking)
        +send_request(request)
        +send_requests(*args)
        +create_request(request_type, *args, **kwargs)
        +perform_request(request_type, *args, **kwargs)
        +update()
        +run(build_requests, callback)
        +start(build_requests, callback)
        +stop()
    }
    
    class ClientThread {
        +__init__(client, request, *args, **kwargs)
        +run()
    }
    
    Client ..> ClientThread : uses
```

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `url` | string | URL for the API endpoint |
| `callback` | function | Function called with results after update |
| `build_requests` | function | Function that builds request objects |
| `block` | boolean | Whether requests should block until debugger stops |
| `supports_blocking` | boolean | Whether client supports blocking mode |
| `server_version` | object | Server version information |

Sources: [voltron/core.py:391-416]()

### Key Methods

#### send_request

The `send_request` method sends a single request to the server and returns the response:

```python
def send_request(self, request):
    """
    Send a request to the server.

    `request` is an APIRequest subclass.

    Returns an APIResponse or subclass instance.
    """
```

This method performs the HTTP request to the server, parses the response, and creates the appropriate response object.

Sources: [voltron/core.py:417-462]()

#### send_requests

The `send_requests` method sends multiple requests concurrently and waits for all responses:

```python
def send_requests(self, *args):
    """
    Send a set of requests.

    Each request is sent over its own connection and the function will
    return when all the requests have been fulfilled.
    """
```

It uses `ClientThread` instances to send requests in parallel.

Sources: [voltron/core.py:464-479]()

#### perform_request

The `perform_request` method is a convenience method that creates and sends a request in one operation:

```python
def perform_request(self, request_type, *args, **kwargs):
    """
    Create and send a request.
    """
```

Sources: [voltron/core.py:491-505]()

#### run

The `run` method starts a loop that continuously updates the display when the debugger stops:

```python
def run(self, build_requests=None, callback=None):
    """
    Run the client in a loop, calling the callback each time the debugger
    stops.
    """
```

Sources: [voltron/core.py:520-569]()

## Communication Flow

The Client follows a specific pattern for communicating with the Server:

```mermaid
sequenceDiagram
    participant V as "View"
    participant C as "Client"
    participant S as "Server"
    participant DA as "DebuggerAdaptor"
    participant DH as "Debugger Host"
    
    V->>C: build_requests()
    C->>C: create_request()
    C->>S: send_request()
    S->>DA: dispatch_request()
    DA->>DH: API Calls
    DH-->>DA: Results
    DA-->>S: Response Data
    S-->>C: Response
    C-->>V: callback(results)
```

1. The view calls `build_requests()` to create request objects
2. The Client sends the requests to the Server
3. The Server dispatches the requests to the appropriate debugger adaptor
4. The adaptor interacts with the debugger host
5. Results flow back through the same path
6. The Client calls the view's callback with the results

Sources: [voltron/core.py:417-505](), [tests/gdb_cli_tests.py:97-106](), [tests/lldb_cli_tests.py:116-129]()

## Synchronous vs. Asynchronous Modes

The Client supports two modes of operation:

1. **Blocking/Synchronous Mode**: The client sends requests that block until the debugger stops again. This is simpler but less responsive.

2. **Non-blocking/Asynchronous Mode**: The client sends non-blocking requests and uses a separate "null" request to wait for the debugger to stop. This is more responsive but requires the server to support async operation.

When the client starts, it determines which mode to use based on the server's capabilities:

```mermaid
flowchart TD
    A["Client.run()"] --> B{"Server supports\nasync mode?"}
    B -->|Yes| C["Use non-blocking mode\nself.block = False"]
    B -->|No| D{"Client supports\nblocking mode?"}
    D -->|Yes| E["Use blocking mode\nself.block = True"]
    D -->|No| F["Raise BlockingNotSupportedError"]
```

Sources: [voltron/core.py:542-554]()

## REPLClient

The `REPLClient` class is an extension of the base `Client` class that provides a more convenient interface for use in Python REPL environments like Calculon. It overrides several operator methods to make working with registers and memory more intuitive:

```mermaid
classDiagram
    Client <|-- REPLClient
    
    class REPLClient {
        +__getattr__(key)
        +__getitem__(key)
        +__setitem__(key, value)
        +__call__(command)
    }
```

### Key Features

| Method | Description | Example |
|--------|-------------|---------|
| `__getattr__` | Access registers by name | `V.rax` |
| `__getitem__` | Read memory | `V[0x12345678]` or `V[0x1000:0x1010]` |
| `__setitem__` | Write memory | `V[0x12345678] = b"\xcc"` |
| `__call__` | Execute debugger commands | `V("reg read")` |

Sources: [voltron/repl.py:1-67]()

## Client Usage Examples

### Basic Request/Response

```python
# Create a client
client = Client()

# Create and send a request
req = client.create_request('version')
res = client.send_request(req)

# Check the response
if res.is_success:
    print(f"API Version: {res.api_version}")
    print(f"Host Version: {res.host_version}")
```

### Using perform_request

```python
# Create a client
client = Client()

# Send a request in one step
res = client.perform_request('registers')

# Check the response
if res.is_success:
    print(f"Registers: {res.registers}")
```

### Running in a Loop

```python
# Create a client
client = Client()

# Define request builder and callback
def build_requests():
    return [client.create_request('registers')]

def callback(results):
    if results and len(results) > 0:
        print(f"Registers: {results[0].registers}")

# Run the client
client.run(build_requests, callback)
```

Sources: [tests/gdb_cli_tests.py:97-169](), [tests/lldb_cli_tests.py:116-264]()

## Writing to Memory

The client can also be used to write to memory using the `write_memory` API plugin:

```python
# Create a client
client = Client()

# Write a breakpoint instruction to memory
res = client.perform_request('write_memory', address=0x12345678, value=b"\xcc")

# Check if successful
if res.is_success:
    print("Memory write successful")
```

Sources: [voltron/plugins/api/write_memory.py:1-64]()

---

# Page: API System

# API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api_message_tests.py](tests/api_message_tests.py)
- [voltron/api.py](voltron/api.py)
- [voltron/plugins/api/breakpoints.py](voltron/plugins/api/breakpoints.py)
- [voltron/plugins/api/command.py](voltron/plugins/api/command.py)
- [voltron/plugins/api/dereference.py](voltron/plugins/api/dereference.py)
- [voltron/plugins/api/memory.py](voltron/plugins/api/memory.py)
- [voltron/plugins/api/registers.py](voltron/plugins/api/registers.py)
- [voltron/plugins/api/targets.py](voltron/plugins/api/targets.py)

</details>



## Purpose and Scope

The API System in Voltron provides a standardized communication layer between the various components of the debugger UI toolkit. It defines the message format and protocol used for requests and responses between clients (views) and the server, which interfaces with the debugger. This page documents the structure of API messages, the request-response flow, and the available API endpoints.

For information about the client that uses this API, see [Client](#4.2). For information about the server that implements this API, see [Server](#4.1).

## API Message Architecture

The API System is built around a hierarchical structure of message classes that provide serialization, validation, and type safety.

```mermaid
classDiagram
    class "APIMessage" {
        +_top_fields
        +_fields
        +_encode_fields
        +type
        +to_dict()
        +from_dict()
        +to_json()
        +from_json()
        +validate()
    }
    
    class "APIRequest" {
        +type = "request"
        +request
        +block
        +timeout
        +dispatch()
        +wait()
        +signal()
    }
    
    class "APIResponse" {
        +type = "response"
        +status
        +is_success
        +is_error
    }
    
    class "APIBlockingRequest" {
        +block = True
    }
    
    class "APISuccessResponse" {
        +status = "success"
    }
    
    class "APIErrorResponse" {
        +status = "error"
        +code
        +message
    }
    
    class "ConcreteAPIRequests" {
        +APIMemoryRequest
        +APIRegistersRequest
        +APIDerefRequest
        +APIBreakpointsRequest
        +APITargetsRequest
        +APICommandRequest
    }
    
    class "ConcreteAPIResponses" {
        +APIMemoryResponse
        +APIRegistersResponse
        +APIDerefResponse
        +APIBreakpointsResponse
        +APITargetsResponse
        +APICommandResponse
    }
    
    "APIMessage" <|-- "APIRequest"
    "APIMessage" <|-- "APIResponse"
    "APIRequest" <|-- "APIBlockingRequest"
    "APIResponse" <|-- "APISuccessResponse"
    "APIResponse" <|-- "APIErrorResponse"
    "APIRequest" <|-- "ConcreteAPIRequests"
    "APISuccessResponse" <|-- "ConcreteAPIResponses"
```

Sources: [voltron/api.py:170-266](), [voltron/api.py:268-359](), [voltron/plugins/api/memory.py:11-126](), [voltron/plugins/api/registers.py:9-65]()

### Base API Message Class

The `APIMessage` class serves as the foundation for all API communication in Voltron. It handles serialization to/from JSON, field validation, and encoding of binary data.

Key features of `APIMessage`:

- **Field Definition**: Each message type defines required and optional fields through `_fields` dictionary
- **Field Validation**: The `validate()` method ensures all required fields are present
- **JSON Serialization**: Methods for converting between Python objects and JSON strings
- **Binary Data Handling**: Special handling for binary data through the `_encode_fields` list

Sources: [voltron/api.py:170-266]()

### Request and Response Classes

The API system uses a request-response pattern:

- `APIRequest`: Base class for all requests, with fields for request type, blocking behavior, and timeout
- `APIResponse`: Base class for responses, with fields for status and metadata
- `APISuccessResponse` and `APIErrorResponse`: Specialized response types for successful and error cases

Sources: [voltron/api.py:268-359]()

## Client-Server Communication Flow

The API system facilitates communication between views (clients) and the debugger (server).

```mermaid
sequenceDiagram
    participant "View" as V
    participant "Client" as C
    participant "Server" as S
    participant "Debugger" as D
    
    V->>C: Create APIRequest
    C->>S: Send request
    S->>S: Find API plugin for request
    S->>D: Call debugger method
    D-->>S: Return data
    S->>S: Create APIResponse
    S-->>C: Return response
    C-->>V: Return results for rendering
```

Sources: [voltron/api.py:268-313](), [voltron/plugins/api/memory.py:54-123]()

### Server-Side vs Client-Side Processing

The API system uses decorators to prevent inappropriate method calls:

- `@server_side`: Methods that should only run on the server (e.g., `dispatch()`)
- `@client_side`: Methods that should only run on the client

This ensures clear separation between client and server responsibilities.

Sources: [voltron/api.py:124-151]()

## API Plugins

Each API endpoint is implemented as a plugin, with a request class, response class, and a registration mechanism.

```mermaid
classDiagram
    class "APIPlugin" {
        +request
        +request_class
        +response_class
    }
    
    class "APIMemoryPlugin" {
        +request = "memory"
        +request_class = APIMemoryRequest
        +response_class = APIMemoryResponse
    }
    
    class "APIRegistersPlugin" {
        +request = "registers" 
        +request_class = APIRegistersRequest
        +response_class = APIRegistersResponse
    }
    
    class "APIDerefPlugin" {
        +request = "dereference"
        +request_class = APIDerefRequest
        +response_class = APIDerefResponse
    }
    
    class "APIBreakpointsPlugin" {
        +request = "breakpoints"
        +request_class = APIBreakpointsRequest
        +response_class = APIBreakpointsResponse
    }
    
    class "APITargetsPlugin" {
        +request = "targets"
        +request_class = APITargetsRequest
        +response_class = APITargetsResponse
    }
    
    class "APICommandPlugin" {
        +request = "command"
        +request_class = APICommandRequest
        +response_class = APICommandResponse
    }
    
    "APIPlugin" <|-- "APIMemoryPlugin"
    "APIPlugin" <|-- "APIRegistersPlugin"
    "APIPlugin" <|-- "APIDerefPlugin"
    "APIPlugin" <|-- "APIBreakpointsPlugin"
    "APIPlugin" <|-- "APITargetsPlugin"
    "APIPlugin" <|-- "APICommandPlugin"
```

Sources: [voltron/plugins/api/memory.py:152-156](), [voltron/plugins/api/registers.py:81-84](), [voltron/plugins/api/dereference.py:58-62](), [voltron/plugins/api/breakpoints.py:69-72](), [voltron/plugins/api/targets.py:58-62](), [voltron/plugins/api/command.py:57-60]()

## Available API Endpoints

Voltron provides several API endpoints to access debugger functionality:

| API Endpoint   | Purpose                                     | Request Fields                                              | Response Fields                            |
|----------------|---------------------------------------------|------------------------------------------------------------|--------------------------------------------|
| `memory`       | Read memory from a specific address         | `address`, `length`, `target_id`, `deref`, `offset`         | `address`, `memory` (base64), `bytes`      |
| `registers`    | Get register values                         | `target_id`, `thread_id`, `registers`                       | `registers`, `deref`                       |
| `dereference`  | Dereference a pointer                       | `pointer`                                                   | `output`                                   |
| `breakpoints`  | List breakpoints                            | none                                                        | `breakpoints`                              |
| `targets`      | List available targets                      | none                                                        | `targets`                                  |
| `command`      | Execute a debugger command                  | `command`                                                   | `output`                                   |

Sources: [voltron/plugins/api/memory.py:11-42](), [voltron/plugins/api/registers.py:9-29](), [voltron/plugins/api/dereference.py:10-21](), [voltron/plugins/api/breakpoints.py:15-23](), [voltron/plugins/api/targets.py:10-18](), [voltron/plugins/api/command.py:10-21]()

### Memory API

The Memory API allows reading memory from the debugger:

```json
// Request
{
    "type": "request",
    "request": "memory",
    "data": {
        "target_id": 0,
        "address": 0x12341234,
        "length": 0x40
    }
}

// Response
{
    "type": "response",
    "status": "success",
    "data": {
        "address": 0x12341234,
        "memory": "ABCDEF...", // base64 encoded memory
        "bytes": 64
    }
}
```

Additional features:
- Can specify an offset to add to the address
- Can dereference pointers in the memory region
- Can read memory referenced by a register value
- Can calculate an address using a debugger command

Sources: [voltron/plugins/api/memory.py:11-126]()

### Registers API

The Registers API retrieves register values from the debugger:

```json
// Request
{
    "type": "request",
    "request": "registers",
    "data": {
        "target_id": 0,
        "thread_id": 123456,
        "registers": ["rsp", "rip", "rax"]
    }
}

// Response
{
    "type": "response",
    "status": "success",
    "data": {
        "registers": {
            "rsp": 0x7fffffffe4c0,
            "rip": 0x400510,
            "rax": 0x0
        },
        "deref": {
            "rsp": [0x7fffffffe4c0, "main+0x10"],
            "rip": [0x400510, "main"],
            "rax": []
        }
    }
}
```

Sources: [voltron/plugins/api/registers.py:9-65]()

## Error Handling

The API system provides standardized error responses for various failure conditions:

```mermaid
classDiagram
    class "APIErrorResponse" {
        +status = "error"
        +code
        +message
    }
    
    class "APIGenericErrorResponse" {
        +code = 0x1000
        +message = "An error occurred"
    }
    
    class "APIInvalidRequestErrorResponse" {
        +code = 0x1001
        +message = "Invalid API request"
    }
    
    class "APIPluginNotFoundErrorResponse" {
        +code = 0x1002
        +message = "Plugin was not found for request"
    }
    
    class "APIDebuggerHostNotSupportedErrorResponse" {
        +code = 0x1003
        +message = "The targeted debugger host is not supported by this plugin"
    }
    
    class "APITimedOutErrorResponse" {
        +code = 0x1004
        +message = "The request timed out"
    }
    
    class "APIDebuggerNotPresentErrorResponse" {
        +code = 0x1004
        +message = "No debugger host was found"
    }
    
    "APIErrorResponse" <|-- "APIGenericErrorResponse"
    "APIErrorResponse" <|-- "APIInvalidRequestErrorResponse"
    "APIErrorResponse" <|-- "APIPluginNotFoundErrorResponse"
    "APIErrorResponse" <|-- "APIDebuggerHostNotSupportedErrorResponse"
    "APIErrorResponse" <|-- "APITimedOutErrorResponse"
    "APIErrorResponse" <|-- "APIDebuggerNotPresentErrorResponse"
```

Sources: [voltron/api.py:362-432]()

Common error responses include:
- Generic errors
- Invalid request errors
- Plugin not found errors
- Debugger not present errors
- Request timeout errors
- Target busy or not found errors

Each error has a specific code and message that helps identify the issue.

Sources: [voltron/api.py:362-432]()

## Request Processing Flow

When an API request is processed, it goes through the following steps:

```mermaid
flowchart TD
    A["Create API Request"] --> B["Validate Request"]
    B --> C["Send Request to Server"]
    C --> D["Server finds API Plugin"]
    D --> E["Server calls dispatch()"]
    E --> F["dispatch() calls debugger interface"]
    F --> G["Create API Response"]
    G --> H["Serialize Response to JSON"]
    H --> I["Return to Client"]
```

The actual debugger interaction happens in the `dispatch()` method of each API request type, which is decorated with `@server_side` to ensure it only runs on the server.

Sources: [voltron/api.py:290-297](), [voltron/plugins/api/memory.py:55-123]()

---

# Page: Debugger Integration

# Debugger Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/dbg.py](voltron/dbg.py)
- [voltron/entry.py](voltron/entry.py)
- [voltron/plugins/debugger/dbg_gdb.py](voltron/plugins/debugger/dbg_gdb.py)
- [voltron/plugins/debugger/dbg_lldb.py](voltron/plugins/debugger/dbg_lldb.py)
- [voltron/plugins/debugger/dbg_vdb.py](voltron/plugins/debugger/dbg_vdb.py)
- [voltron/plugins/debugger/dbg_windbg.py](voltron/plugins/debugger/dbg_windbg.py)

</details>



This document explains how Voltron integrates with different debuggers to provide a unified interface for retrieving debugging information. Voltron supports multiple debuggers through a plugin-based adaptor system that abstracts away the differences between debugger APIs. For information about specific debugger adaptors, see [LLDB Adaptor](#5.1), [GDB Adaptor](#5.2), and [Other Debugger Adaptors](#5.3).

## Architecture Overview

Voltron's debugger integration is built around the concept of adaptors - special classes that translate between Voltron's API and the native API of each supported debugger. These adaptors are implemented as plugins and are loaded dynamically based on the detected debugger host.

```mermaid
classDiagram
    class DebuggerAdaptor {
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +add_listener()
        +remove_listener()
        +update_state()
        +capabilities()
        +registers()
        +memory()
        +disassemble()
        +dereference()
        +command()
    }
    
    class DebuggerCommand {
        +handle_command()
        +register_hooks()
        +unregister_hooks()
    }
    
    class DebuggerAdaptorPlugin {
        +host: string
        +adaptor_class
        +command_class
    }
    
    class LLDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class GDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class VDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class WinDbgAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    DebuggerAdaptor <|-- LLDBAdaptor
    DebuggerAdaptor <|-- GDBAdaptor
    DebuggerAdaptor <|-- VDBAdaptor
    DebuggerAdaptor <|-- WinDbgAdaptor
    
    DebuggerAdaptorPlugin "1" --> "1" DebuggerAdaptor: uses
    DebuggerAdaptorPlugin "1" --> "1" DebuggerCommand: uses
```

Sources: [voltron/dbg.py:87-202](), [voltron/plugins/debugger/dbg_lldb.py:35-522](), [voltron/plugins/debugger/dbg_gdb.py:61-663](), [voltron/plugins/debugger/dbg_vdb.py:30-478](), [voltron/plugins/debugger/dbg_windbg.py:25-458]()

## Entry Point and Initialization

When Voltron is loaded into a debugger, the `entry.py` script detects which debugger it's running in and loads the appropriate adaptor. This is the core mechanism that enables Voltron to work across different debuggers.

```mermaid
sequenceDiagram
    participant Debugger as "Debugger Host"
    participant Entry as "entry.py"
    participant PluginManager as "Plugin Manager"
    participant Server as "Voltron Server"
    participant Adaptor as "Debugger Adaptor"
    
    Debugger->>Entry: Load Voltron
    Entry->>PluginManager: register_plugins()
    Entry->>Entry: Detect debugger host
    
    alt LLDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("lldb")
        PluginManager-->>Entry: LLDBAdaptorPlugin
    else GDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("gdb")
        PluginManager-->>Entry: GDBAdaptorPlugin
    else VDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("vdb")
        PluginManager-->>Entry: VDBAdaptorPlugin
    else WinDbg Detected
        Entry->>PluginManager: debugger_plugin_for_host("windbg")
        PluginManager-->>Entry: WinDbgAdaptorPlugin
    end
    
    Entry->>Adaptor: Create adaptor instance
    Entry->>Server: Create and start server
    Server-->>Adaptor: Connect to adaptor
```

Sources: [voltron/entry.py:22-120]()

The initialization process:

1. Voltron's `entry.py` is loaded by the debugger
2. It detects the host debugger environment
3. It registers all available plugins via the plugin manager
4. It gets the appropriate debugger adaptor plugin for the host
5. It creates the adaptor and command instances
6. It starts the Voltron server

## Core Adaptor Functionality

Each debugger adaptor implements a common set of methods defined by the `DebuggerAdaptor` base class. These methods provide the core functionality needed to extract information from the debugger.

### Target Management

Adaptors provide methods to query target information including:

- Information about the current target (executable, architecture, state)
- Target state (running, stopped, invalid)
- Target validity and busy status

### Memory and Register Access

The adaptor provides methods to access the target's memory and registers:

```mermaid
flowchart TD
    Client["Client"] --> Request["API Request"]
    Request --> Adaptor["Debugger Adaptor"]
    
    subgraph "Memory Access Methods"
        Adaptor --> Memory["memory()"]
        Adaptor --> Stack["stack()"]
        Adaptor --> Dereference["dereference()"]
    end
    
    subgraph "Register Access Methods"
        Adaptor --> Registers["registers()"]
        Adaptor --> PC["program_counter()"]
        Adaptor --> SP["stack_pointer()"]
    end
    
    Memory --> DebuggerAPI["Debugger-Specific API"]
    Stack --> DebuggerAPI
    Dereference --> DebuggerAPI
    Registers --> DebuggerAPI
    PC --> DebuggerAPI
    SP --> DebuggerAPI
    
    DebuggerAPI --> TargetProcess["Target Process"]
```

Sources: [voltron/plugins/debugger/dbg_gdb.py:185-275](), [voltron/plugins/debugger/dbg_lldb.py:173-322](), [voltron/plugins/debugger/dbg_vdb.py:126-230](), [voltron/plugins/debugger/dbg_windbg.py:113-240]()

### Disassembly and Debugging Information

Methods for disassembly, breakpoint information, and backtrace:

- `disassemble()`: Get disassembled instructions at a given address
- `breakpoints()`: Get information about set breakpoints
- `backtrace()`: Get stack frame information

### Command Execution

All adaptors provide a `command()` method to execute debugger-specific commands and return their output.

## Decorator Usage

Voltron uses Python decorators extensively to add common functionality to adaptor methods:

| Decorator | Purpose |
|-----------|---------|
| `@validate_target` | Ensures the target exists and is valid |
| `@validate_busy` | Raises an exception if the target is busy |
| `@lock_host` | Acquires a lock before accessing the debugger to avoid API conflicts |
| `@post_event` (GDB only) | Ensures the method runs on the main thread |

Sources: [voltron/dbg.py:17-84](), [voltron/plugins/debugger/dbg_gdb.py:23-59]()

## Debugger Commands and Event Handling

Each adaptor comes with a corresponding command class that:

1. Registers a command in the debugger (`voltron`)
2. Sets up hooks for debugger events (stop, continue, exit)
3. Updates Voltron's state when these events occur
4. Dispatches the Voltron server's queue when appropriate

```mermaid
sequenceDiagram
    participant Debugger as "Debugger"
    participant Command as "DebuggerCommand"
    participant Adaptor as "DebuggerAdaptor"
    participant Server as "Voltron Server"
    participant Views as "Voltron Views"
    
    Debugger->>Command: Stop Event
    Command->>Adaptor: update_state()
    Adaptor->>Adaptor: Notify listeners
    Command->>Server: dispatch_queue()
    Server->>Views: Update with new information
    
    Debugger->>Command: Continue Event
    Command->>Adaptor: Mark as busy
    
    Debugger->>Command: Exit Event  
    Command->>Server: cancel_queue()
    Command->>Server: stop()
```

Sources: [voltron/plugins/debugger/dbg_lldb.py:545-595](), [voltron/plugins/debugger/dbg_gdb.py:663-715](), [voltron/plugins/debugger/dbg_vdb.py:480-532]()

## Architecture-Specific Handling

Debugger adaptors include architecture-specific code to handle:

1. Register mapping for different architectures
2. Memory addressing and size differences
3. Disassembly formats
4. Architecture-specific register sets (e.g., SSE, FPU)

```
Supported architectures include:
- x86
- x86_64
- ARM (various versions)
- PowerPC
```

Sources: [voltron/dbg.py:93-115](), [voltron/plugins/debugger/dbg_gdb.py:62-77](), [voltron/plugins/debugger/dbg_lldb.py:66-76]()

## Adaptor Capabilities

Each adaptor can report its capabilities via the `capabilities()` method. Currently, the main capability is `async`, which indicates that the debugger can be queried from a background thread. This allows Voltron to make non-blocking API requests without having to queue them for the next time the debugger stops.

| Debugger | Async Support |
|----------|--------------|
| LLDB     | Yes          |
| GDB      | Yes          |
| VDB      | Yes          |
| WinDbg   | Yes          |

Sources: [voltron/plugins/debugger/dbg_lldb.py:513-522](), [voltron/plugins/debugger/dbg_gdb.py:459-468](), [voltron/plugins/debugger/dbg_vdb.py:407-416](), [voltron/plugins/debugger/dbg_windbg.py:392-401]()

## Plugin Registration

Debugger adaptors are registered as plugins through the `DebuggerAdaptorPlugin` class, which specifies:

1. The host debugger name
2. The adaptor class to use
3. The command class to use

```python
class LLDBAdaptorPlugin(DebuggerAdaptorPlugin):
    host = 'lldb'
    adaptor_class = LLDBAdaptor
    command_class = LLDBCommand
```

Sources: [voltron/plugins/debugger/dbg_lldb.py:592-595](), [voltron/plugins/debugger/dbg_gdb.py:711-714](), [voltron/plugins/debugger/dbg_vdb.py:529-532](), [voltron/plugins/debugger/dbg_windbg.py:493-496]()

## Conclusion

Voltron's debugger integration provides a unified interface for accessing debugging information across multiple debuggers. The adaptor system abstracts away the differences between debugger APIs, allowing other components of Voltron (like views) to work consistently regardless of the underlying debugger.

For more information about specific debugger adaptors, see:
- [LLDB Adaptor](#5.1) 
- [GDB Adaptor](#5.2)
- [Other Debugger Adaptors](#5.3)

For details on how these adaptors are used by other components, see [Core Components](#4) and [Views](#6).

---

# Page: LLDB Adaptor

# LLDB Adaptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/common.py](tests/common.py)
- [tests/frontend_tests.py](tests/frontend_tests.py)
- [tests/lldb_api_tests.py](tests/lldb_api_tests.py)
- [voltron/dbg.py](voltron/dbg.py)
- [voltron/plugins/debugger/dbg_lldb.py](voltron/plugins/debugger/dbg_lldb.py)

</details>



## Purpose and Scope

This document details the LLDB Adaptor component in Voltron, which provides integration between the Voltron debugger UI toolkit and the LLDB debugger. The LLDB Adaptor implements the debugger-specific functionality needed to interact with LLDB, providing a standardized interface that the rest of Voltron can use regardless of the underlying debugger being used.

For information about other debugger adaptors such as GDB, see Debugger Integration [5](#5) or GDB Adaptor [5.2](#5.2).

## Overview

The LLDB Adaptor translates between Voltron's internal API and LLDB's Python API. It inherits from the `DebuggerAdaptor` base class and implements the necessary methods to communicate with an LLDB instance. This adaptor is responsible for retrieving target information, reading registers, examining memory, disassembling code, and other debugging operations used by Voltron's views.

```mermaid
classDiagram
    class "DebuggerAdaptor" {
        +reg_names
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +add_listener()
        +remove_listener()
        +update_state()
        +capabilities()
    }
    
    class "LLDBAdaptor" {
        -host_lock: RLock
        -host: SBDebugger
        -listeners: List
        +__init__(host=None)
        +normalize_triple()
        +version()
        +targets()
        +state()
        +registers()
        +memory()
        +stack()
        +disassemble()
        +dereference()
        +command()
        +breakpoints()
        +backtrace()
        +capabilities()
    }
    
    class "LLDBCommand" {
        +invoke()
        +register_hooks()
        +unregister_hooks()
    }
    
    class "LLDBAdaptorPlugin" {
        +host: String = "lldb"
        +adaptor_class: Class = LLDBAdaptor
        +command_class: Class = LLDBCommand
    }

    "DebuggerAdaptor" <|-- "LLDBAdaptor"
    "DebuggerAdaptorPlugin" --> "LLDBAdaptor"
    "DebuggerAdaptorPlugin" --> "LLDBCommand"
```

**Diagram: LLDB Adaptor Class Structure**

Sources: [voltron/plugins/debugger/dbg_lldb.py:34-596](), [voltron/dbg.py:87-221]()

## Architecture and Integration

The LLDB Adaptor integrates with Voltron's plugin system, allowing the debugger UI to be extended with LLDB-specific functionality. The adaptor is loaded by the plugin manager when Voltron detects it's running within LLDB.

```mermaid
sequenceDiagram
    participant "Client" as CL
    participant "Server" as SV
    participant "PluginManager" as PM
    participant "LLDBAdaptorPlugin" as LAP
    participant "LLDBAdaptor" as LA
    participant "LLDB" as LLDB

    CL->>SV: send_request()
    SV->>PM: debugger_plugin_for_host("lldb")
    PM->>LAP: create
    LAP->>LA: create
    LA->>LLDB: API Calls (e.g., registers, memory)
    LLDB-->>LA: Results
    LA-->>SV: Processed Results
    SV-->>CL: Response
    
    LLDB->>LA: Stop Event
    LA->>SV: update_state()
    SV->>CL: Notify Views
```

**Diagram: LLDB Adaptor Communication Flow**

Sources: [voltron/plugins/debugger/dbg_lldb.py:35-596]()

## Initialization and Setup

The `LLDBAdaptor` class is initialized with an optional LLDB debugger host. The adaptor tries to find an existing LLDB instance or creates a new one if necessary.

```python
# Initialization process:
# 1. If a host is provided, use it
# 2. If lldb.debugger exists (running inside LLDB), use it
# 3. Otherwise, create a new SBDebugger instance
```

Sources: [voltron/plugins/debugger/dbg_lldb.py:39-51]()

### Key Setup Steps

1. Initialize a threading lock (`host_lock`) to ensure thread safety
2. Set up the LLDB debugger instance (host)
3. Initialize an empty list of listeners for state changes

This adaptor is registered with Voltron through the `LLDBAdaptorPlugin` class, which specifies the host name, adaptor class, and command class.

Sources: [voltron/plugins/debugger/dbg_lldb.py:592-595]()

## Core Functionality

The LLDB Adaptor provides the following core functionality:

### Target Management

The adaptor can retrieve information about debugging targets, including their state, file path, architecture, and memory properties:

| Method | Description |
|--------|-------------|
| `target(target_id=0)` | Get information about a specific target |
| `targets(target_ids=None)` | Get information about multiple targets |
| `state(target_id=0)` | Get the state of a target (e.g., "stopped", "running") |

Sources: [voltron/plugins/debugger/dbg_lldb.py:87-168]()

### Register Access

```python
# The adaptor maps generic register names to architecture-specific names
# For example, on x86_64, "pc" maps to "rip" and "sp" maps to "rsp"
```

The `registers()` method retrieves register values for a specified target and thread, handling architecture-specific register naming.

Sources: [voltron/plugins/debugger/dbg_lldb.py:173-231](), [voltron/dbg.py:93-101]()

### Memory and Stack Access

| Method | Description |
|--------|-------------|
| `memory(address, length, target_id=0)` | Read memory from a specified address |
| `stack(length, target_id=0, thread_id=None)` | Read memory from the stack pointer |
| `stack_pointer(target_id=0, thread_id=None)` | Get the stack pointer register value |
| `program_counter(target_id=0, thread_id=None)` | Get the program counter register value |

Sources: [voltron/plugins/debugger/dbg_lldb.py:282-321](), [voltron/plugins/debugger/dbg_lldb.py:236-277]()

### Disassembly

The `disassemble()` method provides disassembly of instructions at a specified address or at the current program counter.

Sources: [voltron/plugins/debugger/dbg_lldb.py:326-342]()

### Pointer Dereferencing

The `dereference()` method recursively dereferences a pointer up to a maximum depth (`MAX_DEREF`), returning a chain of pointers and attempting to resolve symbols or strings.

Sources: [voltron/plugins/debugger/dbg_lldb.py:347-394]()

### Command Execution

The `command()` method allows executing arbitrary commands in the LLDB debugger and retrieving the output.

Sources: [voltron/plugins/debugger/dbg_lldb.py:396-414]()

### Breakpoints and Backtrace

| Method | Description |
|--------|-------------|
| `breakpoints(target_id=0)` | Get information about breakpoints in the target |
| `backtrace(target_id=0, thread_id=None)` | Get stack frame information for a thread |

Sources: [voltron/plugins/debugger/dbg_lldb.py:439-511]()

## Thread Safety and Decorators

The LLDB Adaptor uses several decorators to ensure methods are called safely:

```mermaid
graph TD
    A["Method Call"] --> B["@lock_host"]
    B --> C["@validate_target"]
    C --> D["@validate_busy"]
    D --> E["Actual Method Implementation"]
    
    B["@lock_host"] --> |"Ensures thread safety"| B1["Acquires lock"]
    B1 --> B2["Calls function"]
    B2 --> B3["Releases lock"]
    
    C["@validate_target"] --> |"Ensures target exists"| C1["Check target_id"]
    C1 --> C2["Verify target is valid"]
    
    D["@validate_busy"] --> |"Ensures target not busy"| D1["Check if target is running"]
    D1 --> D2["Raise exception if busy"]
```

**Diagram: Method Call Decorator Flow**

Sources: [voltron/dbg.py:17-84]()

The decorators provide:

1. Thread safety with `@lock_host` - Acquires a lock before accessing the debugger
2. Target validation with `@validate_target` - Ensures the specified target exists
3. Busy state checking with `@validate_busy` - Ensures the target is not running

## LLDB Command Integration

The `LLDBCommand` class handles the integration of Voltron commands into LLDB:

1. It registers a custom command handler in LLDB named "voltron"
2. It sets up a stop-hook to notify Voltron when LLDB stops execution
3. It provides methods to register and unregister hooks

Sources: [voltron/plugins/debugger/dbg_lldb.py:545-591]()

## API Capabilities

The LLDB Adaptor reports the "async" capability, indicating that it can be queried from a background thread:

```python
def capabilities(self):
    """
    Return a list of the debugger's capabilities.
    
    Thus far only the 'async' capability is supported. This indicates
    that the debugger host can be queried from a background thread,
    and that views can use non-blocking API requests without queueing
    requests to be dispatched next time the debugger stops.
    """
    return ["async"]
```

This allows Voltron's views to make non-blocking API requests without having to queue them for later processing.

Sources: [voltron/plugins/debugger/dbg_lldb.py:513-522]()

## Testing

The LLDB Adaptor has two sets of tests:

1. **Direct tests** - Test the adaptor by directly calling its methods
2. **Frontend tests** - Test the adaptor through the Voltron client-server architecture

These tests verify the adaptor's functionality by loading a test program, setting breakpoints, and checking the adaptor's ability to retrieve program information.

Sources: [tests/lldb_api_tests.py:1-165](), [tests/frontend_tests.py:1-179]()

## Summary

The LLDB Adaptor is a crucial component in Voltron's architecture, providing a bridge between the debugger UI toolkit and the LLDB debugger. It implements methods to access program state, memory, registers, and other debug information, all while ensuring thread safety and proper error handling. The adaptor's "async" capability enables responsive UI experiences without blocking the debugger.

---

# Page: GDB Adaptor

# GDB Adaptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/gdb_cli_tests.py](tests/gdb_cli_tests.py)
- [voltron/plugins/api/write_memory.py](voltron/plugins/api/write_memory.py)
- [voltron/plugins/debugger/dbg_gdb.py](voltron/plugins/debugger/dbg_gdb.py)
- [voltron/repl.py](voltron/repl.py)

</details>



This page documents the GDB Adaptor component of Voltron, which provides integration between Voltron and the GNU Debugger (GDB). The GDB Adaptor translates between Voltron's unified API and GDB's specific interfaces, allowing Voltron's views to display debugging information from GDB sessions.

For information about LLDB integration, see [LLDB Adaptor](#5.1). For other supported debuggers, see [Other Debugger Adaptors](#5.3).

## Architecture and Components

The GDB Adaptor is implemented as a plugin within Voltron's plugin architecture. It consists of three primary classes that work together to provide GDB integration:

```mermaid
classDiagram
    class DebuggerAdaptor {
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +registers()
        +memory()
        +disassemble()
        +command()
        +breakpoints()
        +backtrace()
    }
    
    class GDBAdaptor {
        -listeners
        -host_lock
        -host
        -busy
        +registers()
        +memory()
        +disassemble()
        +command()
        +capabilities()
    }
    
    class GDBCommand {
        +invoke()
        +register_hooks()
        +unregister_hooks()
        +stop_handler()
        +cont_handler()
        +exit_handler()
    }
    
    class GDBAdaptorPlugin {
        +host: "gdb"
        +adaptor_class: GDBAdaptor
        +command_class: GDBCommand
    }
    
    DebuggerAdaptor <|-- GDBAdaptor
    GDBAdaptorPlugin --> GDBAdaptor
    GDBAdaptorPlugin --> GDBCommand
```

Sources: [voltron/plugins/debugger/dbg_gdb.py:61-662](), [voltron/plugins/debugger/dbg_gdb.py:663-709](), [voltron/plugins/debugger/dbg_gdb.py:711-714]()

### Key Components

1. **GDBAdaptor**: Main adaptor class that implements the interface defined by `DebuggerAdaptor`. Handles interactions with GDB through the Python GDB API.

2. **GDBCommand**: A GDB command class that registers event hooks and provides the `voltron` command within GDB. It handles stop, continue, and exit events from GDB.

3. **GDBAdaptorPlugin**: A plugin class that registers the GDB adaptor with Voltron's plugin system, specifying the host debugger, adaptor class, and command class.

## Asynchronous Operation

GDB is not thread-safe, which requires special handling in Voltron's architecture. The GDB Adaptor uses a `post_event` decorator to ensure that methods are executed on GDB's main thread.

```mermaid
sequenceDiagram
    participant Client as "Voltron Client"
    participant Server as "Voltron Server"
    participant GDBAdaptor as "GDBAdaptor"
    participant Queue as "Queue"
    participant GDB as "GDB Main Thread"
    
    Client->>Server: send_request()
    Server->>GDBAdaptor: dispatch_request()
    
    GDBAdaptor->>Queue: Create ephemeral queue
    GDBAdaptor->>GDB: post_event(Invocation)
    GDB->>Invocation: __call__()
    Invocation->>GDBAdaptor: Execute decorated method
    Invocation->>Queue: Put result
    GDBAdaptor->>Queue: Get result
    
    GDBAdaptor-->>Server: Return response
    Server-->>Client: Return response
```

Sources: [voltron/plugins/debugger/dbg_gdb.py:23-59]()

The `post_event` decorator:
1. Creates a queue for the result
2. Creates an invocation object that calls the decorated method
3. Posts the invocation to GDB's event queue
4. Waits for the result from the queue
5. Returns the result or raises any exception that occurred

This mechanism ensures that all GDB API calls happen on the main thread, avoiding thread safety issues.

## Architecture Support

The GDB Adaptor supports multiple architectures:

| Architecture | Register Size | Supported Variants |
|--------------|--------------|-------------------|
| x86          | 4 bytes      | i386, i386:intel, i386:x64-32, i386:x64-32:intel, i8086 |
| x86_64       | 8 bytes      | i386:x86-64, i386:x86-64:intel |
| arm          | 4 bytes      | arm, armv2, armv2a, armv3, armv3m, armv4, armv4t, armv5, armv5t, armv5te, armv7, armv7s |
| powerpc      | 4 bytes      | powerpc:common |

Sources: [voltron/plugins/debugger/dbg_gdb.py:62-76]()

## Key Features

### Target Information

The GDB Adaptor provides methods to retrieve information about debug targets:

- `target()`: Returns information about the current target
- `targets()`: Returns a list containing only the current target (GDB only supports one target at a time)
- `state()`: Returns the current state of the target (running, stopped, etc.)

Sources: [voltron/plugins/debugger/dbg_gdb.py:112-180]()

### Register Access

The adaptor provides methods to retrieve register values for different architectures:

- `registers()`: Returns register values for the specified or all registers
- `stack_pointer()`: Returns the stack pointer register name and value
- `program_counter()`: Returns the program counter register name and value

Architecture-specific register retrieval methods:
- `get_registers_x86_64()`
- `get_registers_x86()`
- `get_registers_arm()`
- `get_registers_powerpc()`

Sources: [voltron/plugins/debugger/dbg_gdb.py:185-259](), [voltron/plugins/debugger/dbg_gdb.py:511-642]()

### Memory Operations

- `memory()`: Reads memory from a specified address
- `write_memory()`: Writes data to a specified address
- `dereference()`: Recursively dereferences a pointer for display

Sources: [voltron/plugins/debugger/dbg_gdb.py:264-365]()

### Disassembly and Debugging

- `disassemble()`: Disassembles instructions at a given address
- `command()`: Executes a GDB command and returns the output
- `breakpoints()`: Returns information about current breakpoints
- `backtrace()`: Returns stack trace information

Sources: [voltron/plugins/debugger/dbg_gdb.py:292-457]()

## Event Handling

The GDB Adaptor registers hooks for GDB events to manage the debugger state and update Voltron views:

1. **Stop Event**:
   - Called when the inferior process stops (e.g., at a breakpoint)
   - Updates the adaptor's state
   - Sets the `busy` flag to `False`
   - Dispatches any queued requests

2. **Continue Event**:
   - Called when the inferior process continues execution
   - Sets the `busy` flag to `True`

3. **Exit Event**:
   - Called when the inferior process exits
   - Updates the adaptor's state
   - Sets the `busy` flag to `False`

Sources: [voltron/plugins/debugger/dbg_gdb.py:676-708]()

## Capabilities

The GDB Adaptor supports the 'async' capability, which indicates that the debugger can be queried from a background thread. This allows views to use non-blocking API requests without queueing them to be dispatched when the debugger stops.

Sources: [voltron/plugins/debugger/dbg_gdb.py:459-468]()

## Usage Examples

### Using the GDB Adaptor in Tests

The GDB Adaptor is used extensively in Voltron's test suite. Here's how the tests interact with it:

```python
# Create a client to interact with the GDB Adaptor
client = Client()

# Get register values
res = client.perform_request('registers')
registers = res.registers

# Read memory at the program counter
res = client.perform_request('memory', address=registers['rip'], length=0x40)

# Get disassembly
res = client.perform_request('disassemble', count=0x20)

# Execute a GDB command
res = client.perform_request('command', command="info reg")
```

Sources: [tests/gdb_cli_tests.py:97-169]()

### Using the GDB Adaptor in the REPL

The GDB Adaptor can also be used through Voltron's REPL client, which provides a more convenient interface:

```python
from voltron.repl import V

# Get a register value
rip = V.rip

# Read memory
memory = V[rip:rip+0x10]

# Write memory
V[0x12345678] = b'\xcc'

# Execute a command
output = V('info registers')
```

Sources: [voltron/repl.py:4-67]()

## Write Memory API Implementation

The GDB Adaptor implements the `write_memory` API which allows writing to the target's memory:

```python
# Example API request
{
    "type": "request",
    "request": "write_memory",
    "data": {
        "target_id": 0,
        "address": 0x12341234,
        "value": "\xcc"
    }
}
```

The implementation in the GDB Adaptor calls GDB's `write_memory` method on the selected inferior.

Sources: [voltron/plugins/debugger/dbg_gdb.py:276-288](), [voltron/plugins/api/write_memory.py:11-57]()

---

# Page: Other Debugger Adaptors

# Other Debugger Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/entry.py](voltron/entry.py)
- [voltron/plugins/debugger/dbg_vdb.py](voltron/plugins/debugger/dbg_vdb.py)
- [voltron/plugins/debugger/dbg_windbg.py](voltron/plugins/debugger/dbg_windbg.py)

</details>



This page documents the debugger adaptors for VDB and WinDbg/CDB in Voltron. These adaptors provide integration between the Voltron UI toolkit and these less commonly used debuggers. For information about the LLDB adaptor, see [LLDB Adaptor](#5.1), and for the GDB adaptor, see [GDB Adaptor](#5.2).

## Overview

Voltron supports multiple debuggers through a plugin-based architecture. Each debugger adaptor implements a common interface, allowing Voltron views to interact with different debuggers in a consistent way. This page focuses on:

1. **VDB Adaptor** - Provides integration with VDB (part of the Vivisect framework)
2. **WinDbg/CDB Adaptor** - Provides integration with Windows Debugger via PyKD

Both adaptors follow Voltron's debugger adaptor architecture, implementing standard methods for accessing registers, memory, and other debugging information.

```mermaid
classDiagram
    class DebuggerAdaptor {
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +add_listener()
        +remove_listener()
        +update_state()
        +capabilities()
        +registers()
        +memory()
        +disassemble()
        +dereference()
        +command()
    }
    
    class VDBAdaptor {
        -_vdb
        -_vtrace
        -listeners
        -host_lock
        +get_arch()
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class WinDbgAdaptor {
        -host
        -listeners
        -host_lock
        +get_arch()
        +registers()
        +memory()
        +disassemble()
        +command()
        +breakpoints()
    }
    
    DebuggerAdaptor <|-- VDBAdaptor
    DebuggerAdaptor <|-- WinDbgAdaptor
```

Sources: [voltron/plugins/debugger/dbg_vdb.py:30-478](), [voltron/plugins/debugger/dbg_windbg.py:25-457]()

## Debugger Adaptor Loading

All debugger adaptors are loaded through Voltron's plugin system. The entry point detects which debugger environment is running and loads the appropriate adaptor.

```mermaid
sequenceDiagram
    participant "Debugger Host" as Host
    participant "entry.py" as Entry
    participant "PluginManager" as PM
    participant "Adaptor Plugin" as Plugin
    participant "Adaptor Instance" as Adaptor
    participant "Command Instance" as Command
    participant "Server" as Server
    
    Host->>Entry: Load entry.py
    Entry->>Entry: Detect debugger host type
    Note over Entry: Checks for lldb, gdb, vtrace, pykd
    Entry->>PM: register_plugins()
    Entry->>PM: debugger_plugin_for_host(host)
    PM->>Plugin: Get plugin for host
    Entry->>Adaptor: Create adaptor instance
    Entry->>Command: Create command instance
    Entry->>PM: register_command_plugins()
    Entry->>Server: Create and start server
    Note over Host,Server: Voltron now integrated with debugger
```

Sources: [voltron/entry.py:26-110]()

## VDB Adaptor

The VDB adaptor integrates Voltron with the VDB debugger from the Vivisect framework. This adaptor provides access to VDB's debugging capabilities through the standard Voltron interface.

### Architecture

The VDB adaptor consists of three main classes:

1. `VDBAdaptor` - Main class that implements the `DebuggerAdaptor` interface
2. `VDBCommand` - Command class that handles VDB commands and events
3. `VDBAdaptorPlugin` - Plugin class that registers the adaptor with Voltron

```mermaid
classDiagram
    class VDBAdaptorPlugin {
        +host: "vdb"
        +adaptor_class: VDBAdaptor
        +command_class: VDBCommand
    }
    
    class VDBAdaptor {
        -_vdb
        -_vtrace
        -listeners
        -host_lock
        +archs
        +sizes
        +reg_names
        +version()
        +target()
        +targets()
        +state()
        +registers()
        +stack_pointer()
        +program_counter()
        +memory()
        +stack()
        +disassemble()
        +dereference()
        +command()
        +capabilities()
    }
    
    class VDBCommand {
        -_vdb
        -_vtrace
        +register_hooks()
        +unregister_hooks()
        +notify()
        +stop_handler()
        +exit_handler()
        +cont_handler()
    }
    
    VDBAdaptorPlugin --> VDBAdaptor: defines
    VDBAdaptorPlugin --> VDBCommand: defines
    VDBCommand --> VDBAdaptor: uses
    VDBCommand --|> vtrace.Notifier: inherits
```

Sources: [voltron/plugins/debugger/dbg_vdb.py:30-533]()

### Key Implementation Details

#### Architecture and Register Support

The VDB adaptor maps VDB's architecture names to Voltron's standardized names and defines register mappings for different architectures:

```
archs = {
    "i386": "x86",
    "amd64": "x86_64",
    "arm": "arm",
}

reg_names = {
    "x86_64": {
        "pc": "rip",
        "sp": "rsp",
    },
    "x86": {
        "pc": "eip",
        "sp": "esp",
    }
}
```

Sources: [voltron/plugins/debugger/dbg_vdb.py:35-56]()

#### Core Functionality

The adaptor implements these key methods:

1. **target()**: Returns information about the current debugging target, including ID, state, file, architecture, byte order, and address size.
2. **registers()**: Retrieves register values for a given target/thread, handling architecture-specific register sets.
3. **memory()**: Reads memory from the target process at a specified address.
4. **disassemble()**: Disassembles instructions at a given address using VDB's disassembly engine.
5. **dereference()**: Recursively dereferences a pointer for display, attempting to interpret memory as strings when appropriate.
6. **command()**: Executes a command in VDB and captures its output.

Sources: [voltron/plugins/debugger/dbg_vdb.py:72-397]()

#### Event Handling

The VDB adaptor uses VDB's notification system to handle debugger events:

```mermaid
sequenceDiagram
    participant VDB
    participant VDBCommand as "VDBCommand (Notifier)"
    participant Adaptor as "VDBAdaptor"
    participant Server
    
    VDBCommand->>VDB: registerNotifier(NOTIFY_ALL)
    VDB->>VDBCommand: notify(NOTIFY_BREAK/STEP)
    VDBCommand->>Adaptor: update_state()
    VDBCommand->>Server: dispatch_queue()
    
    VDB->>VDBCommand: notify(NOTIFY_CONTINUE)
    VDBCommand->>Server: log "Inferior continued"
    
    VDB->>VDBCommand: notify(NOTIFY_DETACH/EXIT)
    VDBCommand->>Server: cancel_queue()
    VDBCommand->>Server: stop()
```

Sources: [voltron/plugins/debugger/dbg_vdb.py:480-527]()

## WinDbg Adaptor

The WinDbg adaptor integrates Voltron with WinDbg and CDB through PyKD, allowing Voltron to provide its UI capabilities to Windows debuggers.

### Architecture

The WinDbg adaptor consists of three main classes:

1. `WinDbgAdaptor` - Main class that implements the `DebuggerAdaptor` interface
2. `EventHandler` - Handles WinDbg/PyKD events
3. `WinDbgCommand` - Command class that handles WinDbg commands
4. `WinDbgAdaptorPlugin` - Plugin class that registers the adaptor with Voltron

```mermaid
classDiagram
    class WinDbgAdaptorPlugin {
        +host: "windbg"
        +adaptor_class: WinDbgAdaptor
        +command_class: WinDbgCommand
    }
    
    class WinDbgAdaptor {
        -host
        -listeners
        -host_lock
        +sizes
        +max_deref
        +max_string
        +version()
        +target()
        +targets()
        +state()
        +registers()
        +stack_pointer()
        +program_counter()
        +memory()
        +stack()
        +disassemble()
        +dereference()
        +command()
        +breakpoints()
        +capabilities()
    }
    
    class EventHandler {
        -adaptor
        +onExecutionStatusChange()
    }
    
    class WinDbgCommand {
        -handler
        +register_hooks()
        +unregister_hooks()
    }
    
    WinDbgAdaptorPlugin --> WinDbgAdaptor: defines
    WinDbgAdaptorPlugin --> WinDbgCommand: defines
    WinDbgCommand --> EventHandler: creates
    EventHandler --> WinDbgAdaptor: references
    EventHandler --|> pykd.eventHandler: inherits
```

Sources: [voltron/plugins/debugger/dbg_windbg.py:25-496]()

### Key Implementation Details

#### Architecture Support

The WinDbg adaptor currently supports x86 and x86_64 architectures:

```
sizes = {
    'x86': 4,
    'x86_64': 8,
}
```

Sources: [voltron/plugins/debugger/dbg_windbg.py:26-29]()

#### Core Functionality

The adaptor implements these key methods:

1. **version()**: Returns the version of WinDbg and PyKD being used.
2. **target()**: Returns information about the current debugging target.
3. **registers()**: Retrieves register values, including general-purpose, SSE, and FPU registers.
4. **memory()**: Reads memory from the target process at a specified address.
5. **disassemble()**: Uses the WinDbg 'u' command to disassemble instructions.
6. **dereference()**: Recursively dereferences a pointer, attempting to interpret memory as strings.
7. **breakpoints()**: Lists current breakpoints in the debugger.

Sources: [voltron/plugins/debugger/dbg_windbg.py:38-390]()

#### Event Handling

The WinDbg adaptor uses PyKD's event system to handle debugger events:

```mermaid
sequenceDiagram
    participant WinDbg
    participant EventHandler
    participant Adaptor as "WinDbgAdaptor"
    participant Server
    
    WinDbgCommand->>EventHandler: create
    EventHandler->>WinDbg: Register for events
    WinDbg->>EventHandler: onExecutionStatusChange(Break)
    EventHandler->>Adaptor: update_state()
    EventHandler->>Server: dispatch_queue()
```

Sources: [voltron/plugins/debugger/dbg_windbg.py:460-472]()

## Adaptor Comparison

This table summarizes the key features and differences between the VDB and WinDbg adaptors:

| Feature | VDB Adaptor | WinDbg Adaptor |
|---------|-------------|----------------|
| **Supported Architectures** | x86, x86_64, ARM | x86, x86_64 |
| **Host Integration** | vtrace notification system | PyKD event system |
| **Memory Access** | Via VDB trace API | Via PyKD loadBytes() |
| **Disassembly** | Uses VDB parseOpcode | Uses WinDbg 'u' command |
| **String Detection** | ASCII, Unicode | ASCII, UTF-16 |
| **Breakpoint Support** | No | Yes |
| **Asynchronous Capability** | Yes | Yes |

Sources: [voltron/plugins/debugger/dbg_vdb.py:30-478](), [voltron/plugins/debugger/dbg_windbg.py:25-457]()

## Integration with Voltron

Both adaptors integrate with Voltron's plugin and server architecture similarly:

1. The entry point script (`entry.py`) detects the debugger type
2. The appropriate adaptor plugin is loaded through the plugin manager
3. An instance of the adaptor is created and attached to the debugger
4. A command handler is registered with the debugger
5. The adaptor provides a bridge between Voltron views and the underlying debugger

This architecture allows Voltron's unified UI to work seamlessly with different debuggers without the views needing to know which debugger is being used.

Sources: [voltron/entry.py:63-110]()

## Capabilities

Both adaptors implement the `capabilities()` method to indicate that they support asynchronous operations. This means that the debugger host can be queried from a background thread, and views can use non-blocking API requests without queueing requests to be dispatched when the debugger stops.

```python
def capabilities(self):
    return ['async']
```

This capability is important for providing a responsive UI experience when using Voltron with these debuggers.

Sources: [voltron/plugins/debugger/dbg_vdb.py:407-416](), [voltron/plugins/debugger/dbg_windbg.py:392-401]()

---

# Page: Views

# Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/main.py](voltron/main.py)
- [voltron/view.py](voltron/view.py)

</details>



This document provides an overview of the view system in Voltron, which is responsible for displaying debugging information to users. Views are client-side components that request data from the Voltron server and render it in various formats. For information about specific view types like the register view or memory view, see the corresponding subpages ([Register View](#6.1), [Memory View](#6.2), etc.).

## View System Architecture

The view system in Voltron is built around a class hierarchy that provides increasing levels of functionality for displaying debugging information. All views inherit from the base `VoltronView` class, with many specialized views extending the `TerminalView` class for terminal-based display.

```mermaid
classDiagram
    class VoltronView {
        +build_config()
        +render()
        +setup()
        +cleanup()
        +build_requests()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +handle_key()
        +run()
    }
    
    class RegisterView {
        +build_requests()
        +render()
    }
    
    class MemoryView {
        +build_requests()
        +render()
    }
    
    class DisasmView {
        +build_requests()
        +render()
    }
    
    class StackView {
        +build_requests()
        +render()
    }
    
    class BreakpointsView {
        +build_requests()
        +render()
    }
    
    class BacktraceView {
        +build_requests()
        +render()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- RegisterView
    TerminalView <|-- MemoryView
    MemoryView <|-- StackView
    TerminalView <|-- DisasmView
    TerminalView <|-- BreakpointsView
    TerminalView <|-- BacktraceView
```

Sources: [voltron/view.py:126-241](), [voltron/view.py:243-464]()

## View and Client Communication

Views interact with the debugger through the Voltron client, which communicates with the server to retrieve information. This separation allows views to focus on rendering data without needing to understand the debugger-specific implementation details.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "View (Terminal)" as view
    participant "Client" as client
    participant "Server" as server
    participant "Debugger Adaptor" as adaptor
    
    user->>view: Start view
    view->>client: initialize client
    view->>view: setup()
    view->>client: start(build_requests, render)
    client->>server: send_request()
    server->>adaptor: dispatch_request()
    adaptor-->>server: data
    server-->>client: response
    client-->>view: render(results)
    view-->>user: Display information
    
    user->>view: Key press
    view->>view: handle_key()
    view->>client: update()
    client->>server: send_request()
    server->>adaptor: dispatch_request()
    adaptor-->>server: data
    server-->>client: response
    client-->>view: render(results)
    view-->>user: Display updated information
```

Sources: [voltron/view.py:383-411](), [voltron/view.py:414-464]()

## Base View Class

The `VoltronView` class serves as the foundation for all views in Voltron. It provides the basic structure and functionality that all views share, including:

- Configuration handling
- Basic rendering capabilities
- Client initialization
- Window event handling

```mermaid
classDiagram
    class VoltronView {
        +view_type: String
        +block: Boolean
        +supports_blocking: Boolean
        +client: Client
        +config: Configuration
        
        +add_generic_arguments(sp)
        +configure_subparser(subparsers)
        +build_config()
        +render(results)
        +setup()
        +cleanup()
        +sigwinch_handler(sig, stack)
    }
```

Key aspects of `VoltronView`:

- **Blocking Mode**: Views may or may not support blocking mode, which affects how requests are handled differently between debuggers like LLDB (non-blocking) and GDB (blocking).
- **Configuration**: Views combine global, view-specific, and named configurations, with command-line options taking precedence.
- **Event Handling**: The base view sets up window resize event handling.

Sources: [voltron/view.py:126-242]()

## Terminal View

Most Voltron views extend the `TerminalView` class, which provides terminal-specific rendering capabilities using the `blessed` library:

```mermaid
classDiagram
    class TerminalView {
        +t: Terminal
        +fmt_body: String
        +scroll_offset: Integer
        
        +init_window()
        +clear()
        +render(results)
        +do_render(error)
        +window_size()
        +colour(text, colour, background, attrs)
        +format_header_footer(c)
        +pad_body()
        +truncate_body()
        +run()
        +handle_key(key)
        +exit()
        +page_up()
        +page_down()
        +line_up()
        +line_down()
        +reset()
    }
```

The `TerminalView` adds:

- **Terminal Management**: Handles terminal initialization, cursor visibility, and cleanup.
- **Rendering**: Provides methods for rendering with headers, footers, and body content.
- **Input Handling**: Manages keyboard input for navigation and control.
- **Scrolling**: Supports scrolling through content that's larger than the viewport.

Sources: [voltron/view.py:243-464]()

## View Registration and Initialization

Views are registered as plugins and initialized through the command-line interface. The `main.py` file handles this process:

1. The Plugin Manager discovers and registers all view plugins
2. Each view plugin configures its own subparser for command-line arguments
3. When a view is selected, the appropriate view class is instantiated with arguments and configuration
4. The view's `run()` method is called to start the view

Sources: [voltron/main.py:15-53]()

## View Lifecycle

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["Register View Plugins"]
    B --> C["Parse Command Line Arguments"]
    C --> D["Instantiate Selected View"]
    D --> E["Initialize Client"]
    E --> F["Build Config"]
    F --> G["Setup View"]
    G --> H["Run View Loop"]
    H --> I["Handle Key Input"]
    I --> J{Key?}
    J --> |"Exit Key"| K["Cleanup View"]
    J --> |"Navigation Key"| L["Update View"]
    L --> H
    J --> |"Other Input"| H
```

The view lifecycle consists of:

1. **Initialization**: View objects are created with configuration and command-line arguments
2. **Setup**: The view performs any necessary setup like initializing the terminal
3. **Running**: The view enters its main event loop, handling input and rendering updates
4. **Cleanup**: When the view exits, it performs cleanup like restoring the terminal state

Sources: [voltron/view.py:164-196](), [voltron/view.py:390-439]()

## View Configuration

Views in Voltron have a flexible configuration system that combines multiple sources:

1. **Base configuration**: Common settings for all views
2. **View-specific configuration**: Settings that apply to a specific view type
3. **Named configuration**: Optional configurations that can be selected by name
4. **Command-line overrides**: Arguments that override configuration settings

Configuration controls aspects like headers, footers, key mappings, colors, and display formatting. Views build their effective configuration by starting with the base configuration and applying each layer of overrides.

Sources: [voltron/view.py:198-226]()

## View Rendering

Terminal views in Voltron follow a consistent rendering pattern:

1. Generate content for the body
2. Format the body with padding and truncation to fit the terminal
3. Add headers and footers if configured
4. Apply colors and formatting
5. Display the result

The rendering process handles terminal size constraints, scrolling, and ANSI color sequences. It tries to provide a consistent user experience across different terminal sizes and content types.

Sources: [voltron/view.py:272-381]()

## Input Handling

Terminal views capture and process keyboard input for navigation and control:

```mermaid
flowchart TD
    A["run() Main Loop"] --> B["Capture Key Input"]
    B --> C["handle_key()"]
    C --> D{"Map Key to Function"}
    D --> |"No Mapping"| A
    D --> |"Mapped to Function"| E["Call Function"]
    E --> F{"Function Type"}
    F --> |"exit()"| G["Exit View"]
    F --> |"page_up()/page_down()"| H["Change scroll_offset"]
    F --> |"line_up()/line_down()"| I["Change scroll_offset"]
    F --> |"reset()"| J["Reset scroll_offset"]
    H --> K["client.update()"]
    I --> K
    J --> K
    K --> A
```

Key mappings are defined in the view configuration and can be customized. The default mappings typically include:
- Exit keys (q, Ctrl+C)
- Navigation keys (arrows, Page Up/Down)
- Control keys (r for reset)

Sources: [voltron/view.py:414-464]()

## Adding Custom Views

To create a custom view, developers need to:

1. Create a class that inherits from `VoltronView` or `TerminalView`
2. Implement the required methods:
   - `build_requests()`: Define what data to request from the server
   - `render(results)`: Process the results and display them
3. Register the view as a plugin using the Voltron plugin system

Custom views can access all the functionality of the base view classes while providing specialized rendering for specific types of debugging information.

Sources: [voltron/view.py:126-242](), [voltron/view.py:383-388]()

## View Types

Voltron includes several built-in view types:

| View Type | Description | Details |
|-----------|-------------|---------|
| Register View | Displays CPU registers | [Register View](#6.1) |
| Memory View | Shows memory contents | [Memory View](#6.2) |
| Stack View | Displays stack memory | [Stack View](#6.3) |
| Disassembly View | Shows disassembled code | [Disassembly View](#6.4) |
| Breakpoints View | Lists active breakpoints | [Other Views](#6.5) |
| Backtrace View | Shows call stack | [Other Views](#6.5) |

Each view type specializes in rendering a specific kind of debugging information, with custom formatting and interaction appropriate for that data type.

---

# Page: Register View

# Register View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/view/backtrace.py](voltron/plugins/view/backtrace.py)
- [voltron/plugins/view/breakpoints.py](voltron/plugins/view/breakpoints.py)
- [voltron/plugins/view/command.py](voltron/plugins/view/command.py)
- [voltron/plugins/view/register.py](voltron/plugins/view/register.py)

</details>



## Purpose and Scope

The Register View is a core component of Voltron that displays CPU register values during debugging sessions. This view provides real-time visibility into register states, highlights changes between program steps, and includes specialized formatting for different processor architectures. The Register View also provides contextual information such as flag meanings, dereferenced pointer values, and jump prediction for conditional branch instructions.

For information about other views like Memory View or Disassembly View, see [Views](#6) and the specific view pages.

Sources: [voltron/plugins/view/register.py:16-17]()

## Architecture Integration

The Register View integrates into the larger Voltron architecture as a view plugin:

```mermaid
graph TD
    subgraph "Voltron Core Components"
        Client["Client"]
        Server["Server"]
    end

    subgraph "RegisterView Components"
        RegisterViewPlugin["RegisterViewPlugin"]
        RegisterView["RegisterView"]
        Templates["TEMPLATES"]
        FormatInfo["FORMAT_INFO"]
    end

    subgraph "Inheritance Hierarchy"
        VoltronView["VoltronView"]
        TerminalView["TerminalView"]
    end

    Client --> |"sends requests"| Server
    VoltronView --> |"extends"| TerminalView
    TerminalView --> |"extends"| RegisterView
    RegisterViewPlugin --> |"registers"| RegisterView
    RegisterView --> |"uses"| Templates
    RegisterView --> |"uses"| FormatInfo

    RegisterView --> |"build_requests()"| Client
```

Sources: [voltron/plugins/view/register.py:16-17](), [voltron/plugins/view/register.py:765-768]()

## Request Flow

The Register View operates by making requests to the Voltron server, which communicates with the debugger to retrieve register information:

```mermaid
sequenceDiagram
    participant User
    participant RegView as "RegisterView"
    participant Client
    participant Server
    participant Debugger

    User->>RegView: Invoke view
    RegView->>RegView: configure_subparser()
    RegView->>Client: build_requests()
    Note right of RegView: Creates target, disasm, and register requests
    Client->>Server: send_request()
    Server->>Debugger: API calls
    Debugger-->>Server: Response data
    Server-->>Client: Response
    Client-->>RegView: render(results)
    RegView->>RegView: Format registers
    RegView->>RegView: Format flags, jumps
    RegView->>RegView: Apply template
    RegView-->>User: Display registers
```

Sources: [voltron/plugins/view/register.py:437-442](), [voltron/plugins/view/register.py:444-586]()

## Supported Architectures

The Register View supports multiple CPU architectures with specialized formatting for each:

| Architecture | Supported Register Groups | Special Features |
|--------------|---------------------------|-----------------|
| x86_64       | General, SSE, FPU         | Flag display, jump prediction |
| x86          | General, SSE, FPU         | Flag display, jump prediction |
| ARM          | General                   | - |
| ARM64        | General                   | - |
| PowerPC      | General                   | - |

Sources: [voltron/plugins/view/register.py:17-130]()

## Command-Line Usage

The Register View can be invoked and configured via the command line:

```
voltron registers [options]
voltron r [options]        # Short alias
voltron reg [options]      # Short alias
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `--horizontal`, `-o` | Horizontal orientation |
| `--vertical`, `-v` | Vertical orientation (default) |
| `--general`, `-g` | Show general registers |
| `--no-general`, `-G` | Hide general registers |
| `--sse`, `-s` | Show SSE registers (x86/x86_64) |
| `--no-sse`, `-S` | Hide SSE registers |
| `--fpu`, `-p` | Show FPU registers (x86/x86_64) |
| `--no-fpu`, `-P` | Hide FPU registers |
| `--hide-info`, `-I` | Hide extra info (pointer derefs, ASCII) |

Sources: [voltron/plugins/view/register.py:399-419]()

## View Layouts

The Register View supports two primary layouts:

### Horizontal Layout

The horizontal layout arranges registers in rows, optimizing for wider terminals:

```
rax 0x0000000000000000  rbx 0x0000000000000000  rbp 0x00007fffffffec50  rsp 0x00007fffffffec38  [ o d i t s z a p c ]
rdi 0x0000000000000001  rsi 0x00007fffffffec28  rdx 0x0000000000000000  rcx 0x0000000000000000  rip 0x0000000000400526
r8  0x00007ffff7dd5e80  r9  0x00007ffff7dea560  r10 0x0000000000000000  r11 0x0000000000000246  r12 0x0000000000400430
r13 0x00007fffffffec30  r14 0x0000000000000000  r15 0x0000000000000000
cs  0x0033  ds  0x0000  es  0x0000  fs  0x0000  gs  0x0000  ss  0x002b [                   ]
```

### Vertical Layout

The vertical layout stacks registers in a column, better for narrow terminals:

```
[ o d i t s z a p c ]
[                   ]
rip 0x0000000000400526
rax 0x0000000000000000
rbx 0x0000000000000000
rbp 0x00007fffffffec50 | .... | => 0x00000000004004d0 => `main`
rsp 0x00007fffffffec38 | .... | => 0x00007fffffffec50 => 0x00000000004004d0
rdi 0x0000000000000001
rsi 0x00007fffffffec28
...
```

Sources: [voltron/plugins/view/register.py:131-390]()

## Implementation Details

### Register Group Configuration

The Register View uses a detailed configuration structure to define how different register groups are displayed:

```mermaid
classDiagram
    class FORMAT_INFO {
        +x86_64: list[dict]
        +x86: list[dict]
        +arm: list[dict]
        +arm64: list[dict]
        +powerpc: list[dict]
    }
    
    class FormatConfig {
        +regs: list[string]
        +label_format: string
        +value_format: string
        +value_func: string
        +category: string
    }
    
    FORMAT_INFO --> FormatConfig: contains
```

Each architecture has a list of format configurations that specify:
- Which registers to show
- How to format labels and values
- Which category they belong to (general, SSE, FPU)
- Special formatting functions to apply

Sources: [voltron/plugins/view/register.py:17-130]()

### Register Rendering

The rendering process involves several steps:

1. Build API requests to get target information, disassembly, and register values
2. Process the API responses
3. Format the register values according to architecture-specific templates
4. Apply special formatting for flags, jumps, etc.
5. Highlight changed values since the last update

The Register View uses string templates to generate the final display, with placeholders for each register, label, and any additional information.

Sources: [voltron/plugins/view/register.py:444-586]()

### Special Formatting Features

#### Flag Register Display

For x86 and x86_64 architectures, the Register View decodes and displays individual flag bits (carry, zero, overflow, etc.) in a human-readable format, highlighting changes:

```
[ O D I T S Z A P C ]
```

Sources: [voltron/plugins/view/register.py:595-624]()

#### Jump Prediction

For conditional jump instructions, the Register View analyzes the current flags and displays whether the jump will be taken:

```
[Jump (z)]         # Jump will be taken because the zero flag is set
[!Jump (!z)]       # Jump will not be taken because the zero flag is clear
```

Sources: [voltron/plugins/view/register.py:626-746]()

#### Value Information

When pointer values are displayed, the Register View can show additional information:
- ASCII representation of the bytes
- Dereferenced pointer values
- String contents (if pointing to a string)
- Symbol names (if pointing to a function)

Sources: [voltron/plugins/view/register.py:530-567]()

## Plugin Registration

The Register View is registered with Voltron's plugin system through the `RegisterViewPlugin` class:

```mermaid
classDiagram
    class ViewPlugin {
        +plugin_type: string
        +name: string
        +view_class: class
    }
    
    class RegisterViewPlugin {
        +plugin_type: "view"
        +name: "register"
        +view_class: RegisterView
    }
    
    ViewPlugin <|-- RegisterViewPlugin
```

This allows Voltron to discover and load the Register View at runtime.

Sources: [voltron/plugins/view/register.py:765-768]()

---

# Page: Memory View

# Memory View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/view/memory.py](voltron/plugins/view/memory.py)

</details>



## Purpose and Scope
The Memory View displays raw memory contents from the target being debugged. It shows memory in both hexadecimal and ASCII formats with configurable layouts, and includes features like pointer dereferencing and change tracking. This document covers the implementation, configuration options, and usage of the Memory View component in Voltron.

For information about the Stack View, which is a specialized version of the Memory View, see [Stack View](#6.3).

## Class Hierarchy

The Memory View is implemented in the `MemoryView` class which inherits from the `TerminalView` base class, providing terminal-specific rendering capabilities.

```mermaid
classDiagram
    class VoltronView {
        +add_generic_arguments()
        +configure_subparser()
        +build_config()
        +render()
        +setup()
        +cleanup()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +window_size()
        +colour()
        +format_header_footer()
        +pad_body()
        +truncate_body()
        +run()
        +handle_key()
    }
    
    class MemoryView {
        +printable_filter
        +asynchronous
        +last_memory
        +last_address
        +configure_subparser()
        +build_requests()
        +generate_tokens()
        +render()
        +format_address()
    }
    
    class StackView {
        +configure_subparser()
        +build_requests()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- MemoryView
    MemoryView <|-- StackView
    
    class MemoryViewPlugin {
        +plugin_type
        +name
        +view_class
    }
    
    class StackViewPlugin {
        +plugin_type
        +name
        +view_class
    }
```

Sources: [voltron/plugins/view/memory.py:13-189](), [voltron/plugins/view/memory.py:191-195](), [voltron/plugins/view/memory.py:197-226]()

## Plugin Registration

The Memory View is registered as a plugin through the `MemoryViewPlugin` class, which connects the plugin name ('memory') to the `MemoryView` class implementation. This registration allows Voltron to instantiate the view when requested by the user.

Sources: [voltron/plugins/view/memory.py:191-195]()

## Configuration Options

The Memory View provides a rich set of command-line options for customizing the display:

| Option | Description |
|--------|-------------|
| `--deref`, `-d` | Display data one CPU word per line and dereference valid pointers |
| `--bytes`, `-b` | Specify bytes per line (default 16) |
| `--words`, `-w` | Specify machine words per line |
| `--reverse`, `-v` | Reverse the output display order |
| `--track`, `-t` | Track and highlight memory changes (default) |
| `--no-track`, `-T` | Disable change tracking |
| `--address`, `-a` | Specify starting address for memory display |
| `--command`, `-c` | Execute command to determine starting address |
| `--register`, `-r` | Use register value as starting address |

The view supports three mutually exclusive ways to specify the starting address: direct address, debugger command, or register value. If none are provided, it defaults to using the stack pointer (`sp`).

Sources: [voltron/plugins/view/memory.py:20-43]()

## Operation Flow

The Memory View processes and displays memory data through a sequence of operations:

```mermaid
sequenceDiagram
    participant User
    participant MemoryView
    participant Client
    participant Server
    participant DebuggerAdaptor
    
    User->>MemoryView: "Run with arguments"
    MemoryView->>Client: "build_requests()"
    Client->>Server: "api_request('targets')"
    Client->>Server: "api_request('memory')"
    Server->>DebuggerAdaptor: "Get memory data"
    DebuggerAdaptor-->>Server: "Memory data"
    Server-->>Client: "Response"
    Client-->>MemoryView: "Results"
    MemoryView->>MemoryView: "generate_tokens()"
    MemoryView->>MemoryView: "render()"
    MemoryView-->>User: "Display formatted memory"
```

Sources: [voltron/plugins/view/memory.py:45-76](), [voltron/plugins/view/memory.py:147-181]()

### Request Building

The `build_requests()` method constructs API requests for:
1. Target information - to determine address size and byte order
2. Memory data - specifying the address, length, and dereference options

The memory length calculation depends on the window height and display format. The offset is adjusted based on the scroll position and whether the display is reversed.

Sources: [voltron/plugins/view/memory.py:45-76]()

### Token Generation

The `generate_tokens()` method transforms memory data into syntax-highlighted tokens:

```mermaid
graph TD
    Address["Address label"] --> HexBytes["Hexadecimal bytes"]
    Address --> ASCIIChars["ASCII representation"]
    Address --> DerefChain["Dereferenced chain"]
    
    HexBytes --> Byte1["Byte 1"]
    HexBytes --> Byte2["Byte 2"]
    HexBytes --> ByteN["Byte N"]
    
    ASCIIChars --> Char1["Char 1"]
    ASCIIChars --> Char2["Char 2"]
    ASCIIChars --> CharN["Char N"]
    
    DerefChain --> Pointer["Pointer"]
    Pointer --> Target["String/Symbol/Pointer"]
    Target --> NextPtr["Next pointer"]
```

For each line of memory, the method:
1. Generates an address label
2. Creates tokens for hexadecimal byte values
3. Formats the ASCII representation of bytes
4. If dereferencing is enabled, adds the pointer chain data

Sources: [voltron/plugins/view/memory.py:78-145]()

### Rendering

The `render()` method:
1. Formats the tokens using Pygments
2. Handles reverse display if requested
3. Sets up the info line with memory size and address
4. Updates the change tracking data if enabled

Sources: [voltron/plugins/view/memory.py:147-181]()

## Key Features

### Dereferencing

When `--deref` is enabled, the Memory View follows pointer chains in memory:

```mermaid
graph LR
    MemAddr["Memory address"] --> PointerData["Pointer value"]
    PointerData --> StringData["String data"]
    
    MemAddr2["Memory address"] --> PointerData2["Pointer value"]
    PointerData2 --> SymbolData["Symbol reference"]
    
    MemAddr3["Memory address"] --> PointerData3["Pointer value"]
    PointerData3 --> NextPointer["Next pointer"]
    NextPointer --> CircularRef["Circular reference"]
```

The view can detect and display:
- Regular memory pointers
- String data (ASCII)
- Unicode strings
- Symbol references (function names)
- Circular references

Sources: [voltron/plugins/view/memory.py:125-143]()

### Change Tracking

With the default `--track` option enabled, the Memory View stores the previous memory state and highlights any changes in the current view. This makes it easy to identify which memory values have changed between debugger steps.

The implementation uses:
- `last_memory` to store the previous memory buffer
- `last_address` to store the previous starting address
- Token type `Error` to highlight changed bytes

Sources: [voltron/plugins/view/memory.py:17-18](), [voltron/plugins/view/memory.py:96-98](), [voltron/plugins/view/memory.py:118-120](), [voltron/plugins/view/memory.py:172-174]()

### Formatting Options

The Memory View supports several display formats:
1. Standard byte display (`--bytes`) - shows a specified number of bytes per line
2. Word display (`--words`) - aligns data in machine words, adapting to the target's architecture
3. Dereferenced view (`--deref`) - shows one word per line with pointer dereferencing

For little-endian architectures, the byte order is reversed when displaying in word format to show the correct word value.

Sources: [voltron/plugins/view/memory.py:85-112]()

### Character Filtering

The `printable_filter` attribute determines which characters to display as-is in the ASCII representation. Non-printable characters are replaced with a dot (`.`).

Sources: [voltron/plugins/view/memory.py:14]()

## Usage Examples

Basic usage (displays memory from stack pointer):
```
voltron view memory
```

Viewing memory at a specific address:
```
voltron view memory --address 0x7fffffffe000
```

Dereferencing pointers from a register value:
```
voltron view memory --deref --register rdi
```

Customizing display format with 8 bytes per line in reverse order:
```
voltron view memory --bytes 8 --reverse
```

Executing a command to determine the starting address:
```
voltron view memory --command "print $rip + 0x1234"
```

Sources: [voltron/plugins/view/memory.py:22]()

## Related Components

The `StackView` class inherits from `MemoryView` to provide a specialized view for stack memory. It simplifies usage by:
1. Always using the stack pointer register as the data source
2. Enabling dereferencing by default
3. Reversing the output by default to show the stack growing downward

Sources: [voltron/plugins/view/memory.py:197-226]()

---

# Page: Stack View

# Stack View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/api/null.py](voltron/plugins/api/null.py)
- [voltron/plugins/api/stack.py](voltron/plugins/api/stack.py)
- [voltron/plugins/view/memory.py](voltron/plugins/view/memory.py)

</details>



## Purpose and Scope

The Stack View is a specialized component of Voltron's view system that displays memory from the program stack. It provides a focused view of the stack memory region, including dereferenced pointers, making it useful for examining local variables, function parameters, and call history. This page covers the implementation, functionality, and usage of the Stack View component.

For information about memory display in general, see the [Memory View](#6.2) page, which covers the underlying memory display functionality that Stack View extends.

## Overview

The Stack View is a specialized extension of the Memory View that focuses specifically on displaying stack memory. It automatically uses the stack pointer register to find the current stack position and shows memory with pointer dereferencing enabled by default. The view is oriented to display the stack growth direction intuitively (typically showing higher addresses at the top).

```mermaid
graph TD
    subgraph "Voltron View Hierarchy"
        VV["VoltronView"]
        TV["TerminalView"]
        MV["MemoryView"]
        SV["StackView"]
        
        VV --> TV
        TV --> MV
        MV --> SV
    end
    
    subgraph "Stack View Integration"
        SV --> SVP["StackViewPlugin"]
        SV --> BR["build_requests()"]
        BR --> AP["API Requests"]
        AP --> ASP["APIStackPlugin"]
        
        ASP --> ASR["APIStackRequest"]
        ASR --> ASRESP["APIStackResponse"]
    end
```

Sources: [voltron/plugins/view/memory.py:197-226](), [voltron/plugins/api/stack.py:9-78]()

## Implementation

The Stack View is implemented as a class that inherits from the Memory View, with specialized configuration to focus on stack display. The inheritance hierarchy ensures that the Stack View has all the formatting and display capabilities of the Memory View while customizing behavior for stack-specific presentation.

```mermaid
classDiagram
    class VoltronView {
        +add_generic_arguments()
        +configure_subparser()
        +build_config()
        +render()
        +setup()
        +cleanup()
    }
    
    class TerminalView {
        +init_window()
        +render()
        +do_render()
        +window_size()
        +colour()
        +format_header_footer()
        +pad_body()
        +truncate_body()
    }
    
    class MemoryView {
        +configure_subparser()
        +build_requests()
        +generate_tokens()
        +render()
        +format_address()
    }
    
    class StackView {
        +configure_subparser()
        +build_requests()
        +render()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- MemoryView
    MemoryView <|-- StackView
```

Sources: [voltron/plugins/view/memory.py:13-226]()

### Key Components

#### StackView Class

The `StackView` class extends `MemoryView` with specializations for stack display:

1. **Command-line Interface**: Configures a custom subparser with stack-specific defaults
2. **Request Building**: Overrides the request building process to focus on the stack pointer
3. **Rendering**: Sets a stack-specific title and inherits rendering from `MemoryView`

The `StackView` is designed to present stack memory using pointer dereferencing by default, making it easier to follow function call chains and examine local variables.

Sources: [voltron/plugins/view/memory.py:197-221]()

#### StackViewPlugin

The `StackViewPlugin` registers the `StackView` with Voltron's plugin system, making it available as a view type:

```
plugin_type = 'view'
name = 'stack'
view_class = StackView
```

This registration allows the Stack View to be instantiated when the user requests it through the Voltron command interface.

Sources: [voltron/plugins/view/memory.py:223-226]()

## API Integration

The Stack View interacts with Voltron's API layer to retrieve stack memory data. While it uses the general memory viewing capabilities, there is also a dedicated stack API component.

### Stack API Request and Response

The `APIStackRequest` class defines the format for requesting stack data:

```
{
    "type":         "request",
    "request":      "stack"
    "data": {
        "target_id":    0,
        "thread_id":    123456,
        "length":       0x40
    }
}
```

The `APIStackResponse` returns the memory content and stack pointer:

```
{
    "type":         "response",
    "status":       "success",
    "data": {
        "memory":           "\xff...",
        "stack_pointer":    0x12341234
    }
}
```

Sources: [voltron/plugins/api/stack.py:9-72]()

## Functionality

The Stack View provides several key features that differentiate it from the generic Memory View:

### Default Configuration

When a Stack View is created, it automatically configures itself with stack-specific defaults:

1. Automatically uses the stack pointer (`sp`) register to determine the address to display
2. Enables pointer dereferencing to show what values point to
3. Reverses the output by default (typically showing higher addresses at the top)
4. Enables change tracking to highlight changes between updates

Sources: [voltron/plugins/view/memory.py:198-214]()

### Pointer Dereferencing

With dereferencing enabled, the Stack View shows not just memory values but also what pointers in the stack refer to. This can include:

1. Memory addresses
2. String values
3. Symbol names (such as function names)
4. Detection of circular references

This feature makes it easier to follow function call chains and examine variable references on the stack.

Sources: [voltron/plugins/view/memory.py:125-143]()

### Change Tracking

The Stack View can track changes to the stack between updates and highlight them, making it easier to spot what variables or return addresses have changed during program execution.

Sources: [voltron/plugins/view/memory.py:96-98](), [voltron/plugins/view/memory.py:118-120]()

## Usage

### Command-line Interface

The Stack View can be invoked using the following command-line syntax:

```
voltron stack [options]
```

Aliases are also available for brevity:

```
voltron s
voltron st
```

### Options

The Stack View supports the following command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| `--reverse`, `-v` | Reverse the output direction | True |
| `--track`, `-t` | Track and highlight changes | True |
| `--no-track`, `-T` | Disable change tracking | |

Plus all generic view arguments inherited from `VoltronView`.

Sources: [voltron/plugins/view/memory.py:199-205]()

## Display Format

The Stack View displays memory in a formatted output that includes:

1. **Address**: Each line begins with a memory address
2. **Hex Values**: The raw byte values in hexadecimal
3. **ASCII Representation**: Printable ASCII characters or `.` for non-printable values
4. **Dereferenced Values**: What pointers in the stack refer to, which may include:
   - Memory addresses
   - Strings (both regular and Unicode)
   - Symbol names (function names)
   - Circular reference indicators

The display uses highlighting to indicate changes since the last update, making it easy to track modifications to the stack.

```
0x7FFFFFFFE060: 88 77 66 55 44 33 22 11 | .wfUD3". | 0x1122334455667788 => main+0x4A
0x7FFFFFFFE068: 60 E0 FF FF FF 7F 00 00 | `....... | 0x7FFFFFFFE060 => 0x1122334455667788
0x7FFFFFFFE070: 38 E0 FF FF FF 7F 00 00 | 8....... | 0x7FFFFFFFE038 => "Hello, world!"
```

Sources: [voltron/plugins/view/memory.py:78-145]()

## Integration with Debugger Flow

The Stack View integrates with the overall debugger flow as follows:

```mermaid
sequenceDiagram
    participant User
    participant SV as "StackView"
    participant Client
    participant Server
    participant API as "APIStackPlugin"
    participant Debugger
    
    User->>SV: voltron stack
    SV->>SV: configure
    SV->>Client: build_requests()
    Client->>Server: send request
    Server->>API: handle request
    API->>Debugger: read SP register
    API->>Debugger: read memory at SP
    Debugger-->>API: stack memory data
    API-->>Server: APIStackResponse
    Server-->>Client: response
    Client-->>SV: render(results)
    SV-->>User: display stack
    
    Note over User,Debugger: When program execution continues
    
    Debugger->>Server: update state
    Server->>Client: notify
    Client->>SV: update
    SV->>SV: track changes
    SV-->>User: display updated stack
```

Sources: [voltron/plugins/view/memory.py:207-215](), [voltron/plugins/api/stack.py:34-50]()

## Summary

The Stack View is a specialized memory view that focuses on displaying the program stack. By inheriting from the Memory View and customizing its behavior, the Stack View provides convenient defaults for stack inspection, including automatic use of the stack pointer register, pointer dereferencing, and change tracking. This makes it an essential tool for analyzing function calls, local variables, and other stack-based data during debugging sessions.

---

# Page: Disassembly View

# Disassembly View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/lexers.py](voltron/lexers.py)
- [voltron/plugins/api/disassemble.py](voltron/plugins/api/disassemble.py)
- [voltron/plugins/view/disasm.py](voltron/plugins/view/disasm.py)
- [voltron/styles.py](voltron/styles.py)

</details>



## Overview

The Disassembly View is a core component of Voltron that provides a terminal-based interface for viewing disassembled code. It allows users to visualize the machine code instructions of the program being debugged, with proper syntax highlighting based on the debugger and assembly syntax flavor being used.

This document covers the architecture, usage, and internal workings of the Disassembly View. For information about other views, see [Views](#6).

Sources: [voltron/plugins/view/disasm.py:8-69]()

## Architecture

The Disassembly View is implemented as a plugin within Voltron's view system. It follows the same pattern as other views, with a request-response mechanism to obtain data from the debugger.

```mermaid
graph TD
    subgraph "Disassembly View System"
        DisasmView["DisasmView"]
        DisasmViewPlugin["DisasmViewPlugin"]
        APIDisasmRequest["APIDisassembleRequest"]
        APIDisasmResponse["APIDisassembleResponse"]
        APIDisasmPlugin["APIDisassemblePlugin"]
        Lexers["Disassembly Lexers"]
    end

    subgraph "Core Voltron"
        TerminalView["TerminalView"]
        VoltronView["VoltronView"]
        APIPlugin["APIPlugin"]
        DebuggerAdaptor["DebuggerAdaptor"]
    end

    User["User"] --> DisasmView
    DisasmView --> APIDisasmRequest
    APIDisasmRequest --> APIDisasmPlugin
    APIDisasmPlugin --> DebuggerAdaptor
    DebuggerAdaptor --> APIDisasmResponse
    APIDisasmResponse --> DisasmView
    DisasmView --> Lexers
    
    DisasmView -.-> TerminalView
    TerminalView -.-> VoltronView
    DisasmViewPlugin -.-> APIPlugin
    APIDisasmPlugin -.-> APIPlugin
```

Sources: [voltron/plugins/view/disasm.py:8-69](), [voltron/plugins/api/disassemble.py:9-89]()

### Class Hierarchy

The Disassembly View follows Voltron's standard view class hierarchy:

```mermaid
classDiagram
    class VoltronView {
        +add_generic_arguments()
        +configure_subparser()
        +build_config()
        +render()
        +setup()
        +cleanup()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +window_size()
        +colour()
    }
    
    class DisasmView {
        +configure_subparser()
        +build_requests()
        +render()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- DisasmView
```

Sources: [voltron/plugins/view/disasm.py:8-69]()

## Usage

### Command Line Options

The Disassembly View can be launched with the following command-line options:

| Option | Alias | Description |
|--------|-------|-------------|
| `disasm` | `d`, `dis` | Disassembly view command |
| `--use-capstone`, `-c` | | Use Capstone disassembly engine instead of the debugger's native disassembler |
| `--address`, `-a` | | Address (in hex or decimal) from which to start disassembly |

Additionally, the view inherits all generic arguments from the `VoltronView` class.

Example usage:
```
voltron view disasm
voltron view disasm -a 0x1234
voltron view disasm --use-capstone
```

Sources: [voltron/plugins/view/disasm.py:9-16]()

## Internal Workflow

The Disassembly View follows a request-response flow to retrieve and display disassembled code:

```mermaid
sequenceDiagram
    participant User
    participant DisasmView
    participant APIDisassembleRequest
    participant Server
    participant Debugger
    participant Lexer
    
    User->>DisasmView: Launch view
    DisasmView->>DisasmView: build_requests()
    DisasmView->>APIDisassembleRequest: Create request
    APIDisassembleRequest->>Server: Send request
    Server->>Debugger: disassemble() or disassemble_capstone()
    Debugger-->>Server: Return disassembly
    Server-->>DisasmView: Return APIDisassembleResponse
    DisasmView->>Lexer: Apply syntax highlighting
    Lexer-->>DisasmView: Return highlighted text
    DisasmView->>User: Display disassembly
```

Sources: [voltron/plugins/view/disasm.py:18-68](), [voltron/plugins/api/disassemble.py:37-63]()

### Request Building

The `build_requests` method in the `DisasmView` class prepares the API request:

1. It parses the address argument if provided (handling both hex and decimal formats)
2. Creates a `disassemble` API request with the specified parameters
3. Sets the count parameter to match the height of the terminal window
4. Returns the request object for dispatching

Sources: [voltron/plugins/view/disasm.py:18-32]()

### Rendering

The `render` method processes the API response and displays the disassembly:

1. Sets the title to "[disassembly]"
2. Skips rendering if the request timed out
3. Extracts the disassembly text from the response
4. Applies syntax highlighting using the appropriate lexer based on:
   - The debugger host (LLDB, GDB, VDB, WinDbg)
   - The assembly flavor (Intel, AT&T)
   - Whether Capstone was used
5. Truncates the disassembly to fit within the view window
6. Sets the body content and calls the parent's render method

Sources: [voltron/plugins/view/disasm.py:34-68]()

## Syntax Highlighting

The Disassembly View uses Pygments for syntax highlighting, with custom lexers defined for different debuggers and assembly syntaxes. The lexers parse the disassembly output and tokenize it for proper syntax highlighting.

### Supported Lexers

| Lexer | Description | Syntax/Debugger |
|-------|-------------|----------------|
| `LLDBIntelLexer` | LLDB Intel syntax | LLDB with Intel syntax |
| `LLDBATTLexer` | LLDB AT&T syntax | LLDB with AT&T syntax |
| `GDBIntelLexer` | GDB Intel syntax | GDB with Intel syntax |
| `GDBATTLexer` | GDB AT&T syntax | GDB with AT&T syntax |
| `VDBIntelLexer` | VDB Intel syntax | VDB with Intel syntax |
| `VDBATTLexer` | VDB AT&T syntax | VDB with AT&T syntax |
| `CapstoneIntelLexer` | Capstone Intel syntax | Capstone with Intel syntax |
| `WinDbgIntelLexer` | WinDbg Intel syntax | WinDbg with Intel syntax |
| `WinDbgATTLexer` | WinDbg AT&T syntax | WinDbg with AT&T syntax |

The lexers handle different assembly formatting styles and tokenize instruction addresses, opcodes, operands, registers, memory addresses, and comments appropriately.

Sources: [voltron/lexers.py:8-286]()

## API Integration

The Disassembly View interacts with the debugger through Voltron's API system, specifically using the Disassemble API.

### API Request Structure

```
{
    "type":         "request",
    "request":      "disassemble"
    "data": {
        "target_id":    0,
        "address":      0x12341234,
        "count":        16,
        "use_capstone": false
    }
}
```

Where:
- `target_id` (optional): The target to disassemble
- `address` (optional): The address at which to start disassembling (defaults to instruction pointer)
- `count`: The number of instructions to disassemble
- `use_capstone`: Flag to indicate whether to use Capstone instead of the debugger's disassembler

### API Response Structure

```
{
    "type":         "response",
    "status":       "success",
    "data": {
        "disassembly":  "instruction text...",
        "flavor":       "intel",
        "host":         "lldb"
    }
}
```

The response includes:
- `disassembly`: The disassembled code as text
- `flavor`: The assembly syntax flavor (e.g., "intel", "att")
- `host`: The debugger host (e.g., "lldb", "gdb")

Sources: [voltron/plugins/api/disassemble.py:9-89]()

## Integration with Debuggers

The Disassembly View works with any debugger supported by Voltron, including:

1. LLDB
2. GDB
3. VDB
4. WinDbg/CDB

Each debugger has its own adaptor that implements the disassembly functionality. The view automatically uses the appropriate lexer based on the debugger and syntax flavor.

Sources: [voltron/plugins/api/disassemble.py:37-63]()

## Plugin Registration

The Disassembly View is registered in Voltron's plugin system through the `DisasmViewPlugin` class, which specifies:

- Plugin type: `view`
- Plugin name: `disassembly`
- Aliases: `d`, `dis`, `disasm`
- View class: `DisasmView`

This registration makes the view available through the Voltron command-line interface.

Sources: [voltron/plugins/view/disasm.py:71-75]()

---

# Page: Other Views

# Other Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/api/state.py](voltron/plugins/api/state.py)
- [voltron/plugins/view/backtrace.py](voltron/plugins/view/backtrace.py)
- [voltron/plugins/view/breakpoints.py](voltron/plugins/view/breakpoints.py)
- [voltron/plugins/view/command.py](voltron/plugins/view/command.py)
- [voltron/plugins/view/register.py](voltron/plugins/view/register.py)

</details>



This page covers the supplementary views in Voltron beyond the core views covered elsewhere. While the Register View ([Register View](#6.1)), Memory View ([Memory View](#6.2)), Stack View ([Stack View](#6.3)), and Disassembly View ([Disassembly View](#6.4)) handle most debugging visualization tasks, Voltron provides several additional specialized views that enhance the debugging experience.

## Overview of Other Views

Voltron includes three additional views for specific debugging tasks:

1. **Breakpoints View** - Displays information about all breakpoints in the debugger
2. **Backtrace View** - Shows the call stack of the current execution context
3. **Command View** - Runs arbitrary debugger commands and displays their output

These views follow the same architecture as the core views, inheriting from the `TerminalView` class and integrating with Voltron's client-server architecture through the plugin system.

```mermaid
graph TD
    subgraph "View Inheritance"
        VoltronView["VoltronView (Base Class)"]
        TerminalView["TerminalView"]
        BreakpointsView["BreakpointsView"]
        BacktraceView["BacktraceView"]
        CommandView["CommandView"]

        VoltronView --> TerminalView
        TerminalView --> BreakpointsView
        TerminalView --> BacktraceView
        TerminalView --> CommandView
    end

    subgraph "Plugin System"
        BreakpointsViewPlugin["BreakpointsViewPlugin"]
        BacktraceViewPlugin["BacktraceViewPlugin"]
        CommandViewPlugin["CommandViewPlugin"]
        PluginManager["Plugin Manager"]

        BreakpointsViewPlugin --> BreakpointsView
        BacktraceViewPlugin --> BacktraceView
        CommandViewPlugin --> CommandView
        PluginManager --> BreakpointsViewPlugin
        PluginManager --> BacktraceViewPlugin
        PluginManager --> CommandViewPlugin
    end

    User["User"] --> PluginManager
```

Sources: [voltron/plugins/view/breakpoints.py:12-72](), [voltron/plugins/view/backtrace.py:10-39](), [voltron/plugins/view/command.py:13-55]()

## Breakpoints View

The Breakpoints View displays a formatted list of all breakpoints set in the debugger session. It highlights the breakpoint at the current execution point and shows status information like whether breakpoints are enabled or one-shot.

### Usage

```
voltron view breakpoints
```

Aliases: `b`, `bp`, `break`

### Implementation Details

The Breakpoints View makes two API requests:
1. A register request to get the program counter (PC) value
2. A breakpoints request to retrieve all breakpoint information

It then formats this data for display, adding visual indicators for:
- The currently active breakpoint (where PC is located)
- Disabled breakpoints
- One-shot breakpoints

```mermaid
sequenceDiagram
    participant User
    participant BreakpointsView
    participant Client
    participant Server
    participant DebuggerAdaptor
    
    User->>BreakpointsView: "voltron view breakpoints"
    BreakpointsView->>Client: build_requests()
    Note right of BreakpointsView: Creates PC registers and breakpoints requests
    Client->>Server: API Request: registers
    Client->>Server: API Request: breakpoints
    Server->>DebuggerAdaptor: get registers
    Server->>DebuggerAdaptor: get breakpoints
    DebuggerAdaptor-->>Server: PC value
    DebuggerAdaptor-->>Server: Breakpoints list
    Server-->>Client: Registers response
    Server-->>Client: Breakpoints response
    Client-->>BreakpointsView: Results
    BreakpointsView->>BreakpointsView: render()
    Note right of BreakpointsView: Format breakpoints, highlight current PC
    BreakpointsView-->>User: Display formatted breakpoints
```

Sources: [voltron/plugins/view/breakpoints.py:12-65]()

### Example Output

A typical Breakpoints View output displays information in a formatted table with the following details:
- Breakpoint ID
- Address
- Hit indicator (if PC is at this breakpoint)
- Status indicators (enabled/disabled, one-shot)
- Location information (file, line, function)

## Backtrace View

The Backtrace View provides a simple way to view the current call stack. It runs the "bt" (backtrace) command in the underlying debugger and displays the output.

### Usage

```
voltron view backtrace
```

Aliases: `t`, `bt`, `back`

### Implementation Details

Unlike other views that use specific API requests for structured data, the Backtrace View leverages the generic command API. It sends a single command API request with "bt" as the parameter, then displays the raw output from the debugger.

```mermaid
sequenceDiagram
    participant User
    participant BacktraceView
    participant Client
    participant Server
    participant DebuggerAdaptor
    participant Debugger
    
    User->>BacktraceView: "voltron view backtrace"
    BacktraceView->>Client: build_requests()
    Note right of BacktraceView: Creates command request with "bt"
    Client->>Server: API Request: command(bt)
    Server->>DebuggerAdaptor: run command(bt)
    DebuggerAdaptor->>Debugger: execute "bt" command
    Debugger-->>DebuggerAdaptor: Command output
    DebuggerAdaptor-->>Server: Command result
    Server-->>Client: Command response
    Client-->>BacktraceView: Results
    BacktraceView->>BacktraceView: render()
    BacktraceView-->>User: Display backtrace output
```

Sources: [voltron/plugins/view/backtrace.py:10-32]()

## Command View

The Command View provides a generic interface for running any debugger command and displaying its output. This is particularly useful for accessing debugger-specific features not covered by Voltron's specialized views.

### Usage

```
voltron view command [command]
voltron view command --lexer [lexer_name] [command]
```

Aliases: `c`, `cmd`

Where:
- `[command]` is the debugger command to execute
- `--lexer [lexer_name]` is an optional parameter to apply syntax highlighting using Pygments

### Implementation Details

The Command View takes a user-specified debugger command and sends it to the server using the command API. It can optionally apply syntax highlighting to the output using Pygments.

```mermaid
sequenceDiagram
    participant User
    participant CommandView
    participant Client
    participant Server
    participant DebuggerAdaptor
    participant Debugger
    
    User->>CommandView: "voltron view command [cmd]"
    CommandView->>Client: build_requests()
    Note right of CommandView: Creates command request with user command
    Client->>Server: API Request: command([cmd])
    Server->>DebuggerAdaptor: run command([cmd])
    DebuggerAdaptor->>Debugger: execute command
    Debugger-->>DebuggerAdaptor: Command output
    DebuggerAdaptor-->>Server: Command result
    Server-->>Client: Command response
    Client-->>CommandView: Results
    CommandView->>CommandView: render()
    Note right of CommandView: Apply syntax highlighting if requested
    CommandView-->>User: Display command output
```

Sources: [voltron/plugins/view/command.py:13-49]()

### Syntax Highlighting

Unlike the Backtrace View, which simply displays the raw output, the Command View supports syntax highlighting through Pygments. This makes it particularly useful for viewing structured data like:

- Source code listings
- Assembly output
- Memory dumps with specific formatting

To enable syntax highlighting, specify a lexer name with the `--lexer` or `-l` option:

```
voltron view command --lexer c "show source"
```

## Integration with Voltron Architecture

These views integrate into Voltron's architecture through the plugin system, following the same pattern as other views:

1. Each view inherits from `TerminalView` (which inherits from `VoltronView`)
2. Each view implements methods like `build_requests()` and `render()`
3. Each view is registered through a corresponding `ViewPlugin` class

```mermaid
classDiagram
    class VoltronView {
        +add_generic_arguments()
        +configure_subparser()
        +build_config()
        +render()
        +setup()
        +cleanup()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +window_size()
        +colour()
        +format_header_footer()
        +pad_body()
        +truncate_body()
        +run()
        +handle_key()
    }
    
    class BreakpointsView {
        +build_requests()
        +render()
    }
    
    class BacktraceView {
        +build_requests()
        +render()
    }
    
    class CommandView {
        +configure_subparser()
        +build_requests()
        +render()
    }
    
    class ViewPlugin {
        +name
        +view_class
    }
    
    class BreakpointsViewPlugin {
        +plugin_type = "view"
        +name = "breakpoints"
        +aliases = ("b", "bp", "break")
        +view_class = BreakpointsView
    }
    
    class BacktraceViewPlugin {
        +plugin_type = "view"
        +name = "backtrace"
        +aliases = ("t", "bt", "back")
        +view_class = BacktraceView
    }
    
    class CommandViewPlugin {
        +plugin_type = "view"
        +name = "command"
        +view_class = CommandView
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- BreakpointsView
    TerminalView <|-- BacktraceView
    TerminalView <|-- CommandView
    
    ViewPlugin <|-- BreakpointsViewPlugin
    ViewPlugin <|-- BacktraceViewPlugin
    ViewPlugin <|-- CommandViewPlugin
    
    BreakpointsViewPlugin --> BreakpointsView
    BacktraceViewPlugin --> BacktraceView
    CommandViewPlugin --> CommandView
```

Sources: [voltron/plugins/view/breakpoints.py:68-72](), [voltron/plugins/view/backtrace.py:35-39](), [voltron/plugins/view/command.py:52-55]()

## Common Patterns in Other Views

All of these additional views follow common patterns in their implementation:

1. They all inherit from the `TerminalView` class
2. They all implement the `build_requests()` method to specify what data to fetch
3. They all implement the `render()` method to format and display the data
4. They are all registered as plugins using a corresponding `ViewPlugin` class

The main differences are in:
- What API requests they make
- How they process and format the results
- What options they provide to the user

## Table of Command-Line Usage

| View | Command | Aliases | Description |
|------|---------|---------|-------------|
| Breakpoints | `voltron view breakpoints` | `b`, `bp`, `break` | Display all breakpoints |
| Backtrace | `voltron view backtrace` | `t`, `bt`, `back` | Show call stack |
| Command | `voltron view command [cmd]` | `c`, `cmd` | Run arbitrary command |
| Command (with highlighting) | `voltron view command --lexer [name] [cmd]` | | Run command with syntax highlighting |

## Summary

The additional views in Voltron complement the core views by providing specialized visualizations for specific debugging tasks. The Breakpoints View helps manage and monitor breakpoints, the Backtrace View shows the call stack, and the Command View enables running arbitrary debugger commands with optional syntax highlighting.

These views follow the same architectural patterns as other Voltron views, making them consistent and easy to use within the overall debugging workflow. They extend Voltron's utility by providing access to debugger features that aren't covered by the more specialized views.

---

# Page: API Plugins

# API Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/api/breakpoints.py](voltron/plugins/api/breakpoints.py)
- [voltron/plugins/api/command.py](voltron/plugins/api/command.py)
- [voltron/plugins/api/dereference.py](voltron/plugins/api/dereference.py)
- [voltron/plugins/api/disassemble.py](voltron/plugins/api/disassemble.py)
- [voltron/plugins/api/memory.py](voltron/plugins/api/memory.py)
- [voltron/plugins/api/registers.py](voltron/plugins/api/registers.py)
- [voltron/plugins/api/targets.py](voltron/plugins/api/targets.py)

</details>



## Purpose and Scope

This document explains the API Plugins system in Voltron, which provides the core functionality for communication between the Voltron Server and debugger adaptors. API Plugins define the request-response protocol used to retrieve debugger information such as memory contents, register values, disassembly, and more. For information about the overall plugin architecture, see [Plugin System](#2.1).

## Overview of API Plugin Architecture

API Plugins are a fundamental component of Voltron's architecture, functioning as the interface between the Voltron Server and the underlying debugger functionality. Each API Plugin handles a specific type of request and produces a corresponding response, forming a standardized communication protocol.

### API Plugin Structure

```mermaid
classDiagram
    class APIPlugin {
        +request: str
        +request_class: Class
        +response_class: Class
    }
    
    class APIRequest {
        +_fields: dict
        +dispatch()
    }
    
    class APIResponse {
        +_fields: dict
        +_encode_fields: list
    }
    
    APIPlugin --> APIRequest: "defines"
    APIPlugin --> APIResponse: "defines"
    
    APIRequest <|-- APIMemoryRequest
    APIRequest <|-- APIRegistersRequest
    APIRequest <|-- APIDisassembleRequest
    APIRequest <|-- APICommandRequest
    APIRequest <|-- APIBreakpointsRequest
    APIRequest <|-- APIDerefRequest
    APIRequest <|-- APITargetsRequest
    
    APIResponse <|-- APIMemoryResponse
    APIResponse <|-- APIRegistersResponse
    APIResponse <|-- APIDisassembleResponse
    APIResponse <|-- APICommandResponse
    APIResponse <|-- APIBreakpointsResponse
    APIResponse <|-- APIDerefResponse
    APIResponse <|-- APITargetsResponse
```

Each API Plugin follows a consistent pattern with three key components:

1. **APIPlugin subclass**: Defines the request type and associates it with request and response classes
2. **APIRequest subclass**: Defines the request parameters and contains the dispatch logic
3. **APIResponse subclass**: Defines the response structure and data fields

Sources:
- [voltron/plugins/api/memory.py:152-155]()
- [voltron/plugins/api/registers.py:81-84]()
- [voltron/plugins/api/disassemble.py:86-89]()

## Communication Flow

The API Plugin system processes requests through a well-defined flow:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant APIPlugin
    participant "Request Class" as Request
    participant Debugger
    participant "Response Class" as Response
    
    Client->>Server: Send API request
    Server->>APIPlugin: Find plugin for request type
    APIPlugin->>Request: Create request instance
    Request->>Debugger: dispatch() method calls debugger functions
    Debugger-->>Request: Return data
    Request->>Response: Create response with data
    Response-->>APIPlugin: Return populated response
    APIPlugin-->>Server: Return response
    Server-->>Client: Send response
```

The flow begins when a client sends a request to the server. The server identifies the appropriate API Plugin, which creates a request object. The request's `dispatch()` method executes debugger commands to retrieve the requested data. The response is then populated with this data and returned through the chain back to the client.

Sources:
- [voltron/plugins/api/memory.py:55-123]()
- [voltron/plugins/api/registers.py:35-62]()

## Available API Plugins

Voltron includes several API Plugins, each specializing in retrieving specific types of debugging information:

| Plugin | Request Type | Description | Source File |
|--------|-------------|-------------|------------|
| APIReadMemoryPlugin | memory | Reads memory at specified address | memory.py |
| APIRegistersPlugin | registers | Retrieves register values | registers.py |
| APIDisassemblePlugin | disassemble | Disassembles code at specified address | disassemble.py |
| APICommandPlugin | command | Executes arbitrary debugger commands | command.py |
| APIBreakpointsPlugin | breakpoints | Lists current breakpoints | breakpoints.py |
| APIDerefPlugin | dereference | Dereferences a pointer value | dereference.py |
| APITargetsPlugin | targets | Lists available debug targets | targets.py |

Sources:
- [voltron/plugins/api/memory.py:152-155]()
- [voltron/plugins/api/registers.py:81-84]()
- [voltron/plugins/api/disassemble.py:86-89]()
- [voltron/plugins/api/command.py:57-60]()
- [voltron/plugins/api/breakpoints.py:69-72]()
- [voltron/plugins/api/dereference.py:58-61]()
- [voltron/plugins/api/targets.py:58-62]()

## Detailed API Plugin Implementations

### Memory API Plugin

The Memory API Plugin allows clients to read memory from a debugger target at a specified address.

```mermaid
classDiagram
    class APIReadMemoryPlugin {
        +request = "memory"
        +request_class = APIMemoryRequest
        +response_class = APIMemoryResponse
    }
    
    class APIMemoryRequest {
        +target_id: int
        +address: int
        +length: int
        +words: int
        +register: str
        +command: str
        +deref: bool
        +offset: int
        +dispatch()
    }
    
    class APIMemoryResponse {
        +address: int
        +memory: str
        +bytes: int
        +deref: list
    }
    
    APIReadMemoryPlugin --> APIMemoryRequest
    APIReadMemoryPlugin --> APIMemoryResponse
```

Key features:
- Supports multiple ways to specify the address: direct address, register name, or command output
- Optional pointer dereferencing for memory containing pointers
- Support for word-based or byte-based memory access
- Address offsets for relative memory access

Sources:
- [voltron/plugins/api/memory.py:11-155]()

### Registers API Plugin

The Registers API Plugin retrieves register values from the target.

```mermaid
classDiagram
    class APIRegistersPlugin {
        +request = "registers"
        +request_class = APIRegistersRequest
        +response_class = APIRegistersResponse
    }
    
    class APIRegistersRequest {
        +target_id: int
        +thread_id: int
        +registers: list
        +dispatch()
    }
    
    class APIRegistersResponse {
        +registers: dict
        +deref: dict
    }
    
    APIRegistersPlugin --> APIRegistersRequest
    APIRegistersPlugin --> APIRegistersResponse
```

Key features:
- Can request specific registers or all registers
- Supports multiple targets and threads
- Automatically dereferences register values that contain pointers

Sources:
- [voltron/plugins/api/registers.py:9-84]()

### Disassemble API Plugin

The Disassemble API Plugin provides disassembled code at a specified address.

```mermaid
classDiagram
    class APIDisassemblePlugin {
        +request = "disassemble"
        +request_class = APIDisassembleRequest
        +response_class = APIDisassembleResponse
    }
    
    class APIDisassembleRequest {
        +target_id: int
        +address: int
        +count: int
        +use_capstone: bool
        +dispatch()
    }
    
    class APIDisassembleResponse {
        +disassembly: list
        +formatted: str
        +flavor: str
        +host: str
    }
    
    APIDisassemblePlugin --> APIDisassembleRequest
    APIDisassemblePlugin --> APIDisassembleResponse
```

Key features:
- Disassembles a specified number of instructions
- Defaults to program counter if no address is specified
- Optional Capstone disassembly engine integration
- Includes disassembly flavor information

Sources:
- [voltron/plugins/api/disassemble.py:9-89]()

## Request-Response Format

All API requests and responses follow a standardized JSON format:

### Request Format

```json
{
    "type": "request",
    "request": "<request_type>",
    "data": {
        "<parameter>": <value>,
        ...
    }
}
```

### Response Format

```json
{
    "type": "response",
    "status": "success",
    "data": {
        "<field>": <value>,
        ...
    }
}
```

Each API Plugin defines specific parameters for its request and specific fields for its response. The `_fields` dictionary in each request and response class specifies which fields are required (True) and which are optional (False).

Sources:
- [voltron/plugins/api/memory.py:42-50]()
- [voltron/plugins/api/memory.py:138-144]()
- [voltron/plugins/api/registers.py:29]()
- [voltron/plugins/api/registers.py:78]()

## Integration with Voltron Architecture

```mermaid
flowchart TD
    subgraph "Client Side"
        View["View"]
        Client["Client"]
    end
    
    subgraph "Server Side"
        Server["Server"]
        subgraph "API Plugins"
            MemoryAPI["APIReadMemoryPlugin"]
            RegistersAPI["APIRegistersPlugin"]
            DisassembleAPI["APIDisassemblePlugin"]
            CommandAPI["APICommandPlugin"]
            BreakpointsAPI["APIBreakpointsPlugin"]
            DerefAPI["APIDerefPlugin"]
            TargetsAPI["APITargetsPlugin"]
        end
        DebuggerAdaptor["Debugger Adaptor"]
    end
    
    View --> Client
    Client --> Server
    Server --> MemoryAPI & RegistersAPI & DisassembleAPI & CommandAPI & BreakpointsAPI & DerefAPI & TargetsAPI
    MemoryAPI & RegistersAPI & DisassembleAPI & CommandAPI & BreakpointsAPI & DerefAPI & TargetsAPI --> DebuggerAdaptor
    DebuggerAdaptor --> Debugger["Debugger (LLDB/GDB/etc)"]
```

API Plugins form a critical middleware layer between the Voltron Server and Debugger Adaptors:

1. The Server receives requests from Clients
2. The Server routes requests to the appropriate API Plugin
3. The API Plugin's request class dispatches the request to the debugger through the appropriate adaptor
4. Results are packaged into a response and returned to the Client
5. The Client provides the information to Views for display

Sources:
- API integration is demonstrated in all the provided files

## Server-Side Execution

A key aspect of API Plugins is that their request dispatch methods are executed on the server side. This is enforced by the `@server_side` decorator, which ensures that the `dispatch()` method is only called when the request is being processed by the server.

Sources:
- [voltron/plugins/api/memory.py:55]()
- [voltron/plugins/api/registers.py:35]()
- [voltron/plugins/api/disassemble.py:37]()
- [voltron/plugins/api/command.py:24]()
- [voltron/plugins/api/breakpoints.py:24]()
- [voltron/plugins/api/dereference.py:24]()
- [voltron/plugins/api/targets.py:21]()

## Error Handling

API Plugins implement standardized error handling to provide informative error responses:

- `APINoSuchTargetErrorResponse`: When the requested target doesn't exist
- `APITargetBusyErrorResponse`: When the target is busy and can't process the request
- `APIGenericErrorResponse`: For other unhandled exceptions

The error handling pattern is consistent across all API Plugins, with specific error types reported back to the client.

Sources:
- [voltron/plugins/api/memory.py:114-121]()
- [voltron/plugins/api/registers.py:53-60]()
- [voltron/plugins/api/disassemble.py:54-61]()

## Conclusion

The API Plugins system in Voltron provides a standardized interface for retrieving debugging information from various debuggers. By implementing a consistent request-response protocol, API Plugins enable the Voltron Server to communicate efficiently with both the Client-side views and the underlying debugger adaptors. This design makes it easy to extend Voltron with new API capabilities while maintaining compatibility with existing components.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/angularview/angularview.py](examples/angularview/angularview.py)
- [examples/angularview/static/js/services.js](examples/angularview/static/js/services.js)

</details>



## Purpose and Overview

The Web Interface component of Voltron provides a browser-based alternative to terminal views for interacting with debuggers. This module allows developers to visualize debugging information through web technologies like HTML, CSS, and JavaScript, offering richer visualization possibilities compared to terminal-based views. 

For information about terminal-based views, see [Views](#6).

Sources: [examples/angularview/angularview.py:12-13]()

## Architecture

The Web Interface functionality is implemented through Voltron's plugin system as a specialized plugin type called WebPlugin. These plugins expose web applications that can be accessed through a browser, providing an HTTP-based interface to the debugging data provided by Voltron.

```mermaid
graph TD
    subgraph "Voltron Core"
        Server["Server"]
        PluginMgr["PluginManager"]
    end
    
    subgraph "Plugin System"
        WebPlugins["WebPlugins"]
        APIPlugins["APIPlugins"]
    end
    
    subgraph "Web Interface Layer"
        Flask["Flask Server"]
        AngularView["AngularView Plugin"]
        OtherWebApps["Other Web Applications"]
    end
    
    subgraph "Client Side"
        Browser["Web Browser"]
        AngularJS["AngularJS Frontend"]
    end
    
    PluginMgr --> WebPlugins
    PluginMgr --> APIPlugins
    WebPlugins --> Flask
    Flask --> AngularView
    Flask --> OtherWebApps
    AngularView --> AngularJS
    AngularJS --> Browser
    Browser --> |"HTTP Requests"| Flask
    Flask --> |"API Requests"| Server
    Server --> |"API Responses"| Flask
    APIPlugins --> Server
```

Diagram: Web Interface Architecture

Sources: [examples/angularview/angularview.py:12-13](), [examples/angularview/static/js/services.js:1-4]()

## WebPlugin System

WebPlugins in Voltron are specialized plugins that extend the base WebPlugin class. Each web plugin typically provides a complete web application that can be accessed through a specific URL endpoint.

### WebPlugin Base Class

The WebPlugin class serves as the base for all web interface plugins. It has the following key attributes:

- `name`: A unique identifier for the web plugin
- `app`: A Flask application instance or Blueprint that defines the web interface routes

When Voltron initializes, it registers all WebPlugins with the plugin manager, making them available through the web server.

```mermaid
classDiagram
    class VoltronPlugin {
        +initialise()
    }
    
    class WebPlugin {
        +name: string
        +app: Flask_Application
    }
    
    class AngularViewPlugin {
        +name: "angularview"
    }
    
    VoltronPlugin <|-- WebPlugin
    WebPlugin <|-- AngularViewPlugin
```

Diagram: WebPlugin Class Hierarchy

Sources: [examples/angularview/angularview.py:12-13]()

## API Integration

The web interface communicates with Voltron's API through HTTP requests. Typically, this involves:

1. The frontend JavaScript code sending HTTP POST requests to the `/api/request` endpoint
2. The request payload containing the request type and associated data
3. The server processing the request and returning the response data
4. The frontend rendering the received data

### API Communication Flow

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant AngularJS as "AngularJS Frontend"
    participant Flask as "Flask Server"
    participant VoltronAPI as "Voltron API"
    participant Debugger as "Debugger (via adaptor)"
    
    Browser->>AngularJS: User Action
    AngularJS->>Flask: HTTP POST /api/request
    Note over AngularJS,Flask: JSON payload with request type
    Flask->>VoltronAPI: API Request
    VoltronAPI->>Debugger: Debugger-specific API calls
    Debugger->>VoltronAPI: Results
    VoltronAPI->>Flask: API Response
    Flask->>AngularJS: HTTP Response
    AngularJS->>Browser: Update UI
```

Diagram: Web Interface API Communication Flow

Sources: [examples/angularview/static/js/services.js:10-15]()

## Available API Services

The web interface can access various Voltron API endpoints through the client-side services. The following API services are typically available:

| API Service | Description | Parameters |
|-------------|-------------|------------|
| disassemble | Get disassembled code | address, count |
| command | Execute a debugger command | command |
| targets | Get available targets | - |
| memory | Get memory dump | address, length |
| registers | Get register values | - |
| stack | Get stack memory | length |
| state | Get debugger state | - |
| version | Get Voltron version | - |

Sources: [examples/angularview/static/js/services.js:27-57]()

## AngularView Example

Voltron includes an example web interface called AngularView, which is built using AngularJS. This example demonstrates how to create a web interface for Voltron.

### AngularView Architecture

The AngularView plugin consists of:

1. A Python-side plugin definition that registers the web application
2. Angular services that communicate with Voltron's API
3. Angular controllers and views that render the debugging information

#### API Service Implementation

The AngularView example implements a JavaScript service (`voltronAPIservice`) that handles communication with Voltron's API endpoints. This service provides methods for accessing all available API functionality.

```mermaid
graph TD
    subgraph "AngularJS Frontend"
        AngularApp["VoltronApp"]
        APIService["voltronAPIservice"]
        Controllers["Controllers"]
        Views["Views"]
    end
    
    subgraph "Backend"
        Flask["Flask Server"]
        WebPlugin["AngularViewPlugin"]
        FormatPlugin["FormatDisassemblyPlugin"]
        VoltronAPI["Voltron API"]
    end
    
    AngularApp --> APIService
    APIService --> |"HTTP Requests"| Flask
    Controllers --> APIService
    Controllers --> Views
    Flask --> WebPlugin
    Flask --> FormatPlugin
    WebPlugin --> VoltronAPI
    FormatPlugin --> VoltronAPI
```

Diagram: AngularView Component Architecture

Sources: [examples/angularview/static/js/services.js:1-60](), [examples/angularview/angularview.py:12-38]()

### Custom API Extensions

The AngularView example also demonstrates how to extend the Voltron API with custom functionality. For instance, it adds a `format_disasm` API that provides syntax-highlighted HTML for disassembly listings:

- `FormatDisassemblyRequest`: Processes requests to format disassembly output
- `FormatDisassemblyResponse`: Contains formatted disassembly HTML
- `FormatDisassemblyPlugin`: Registers the formatter with Voltron's API system

Sources: [examples/angularview/angularview.py:16-38]()

## Creating Custom Web Interfaces

To create a custom web interface for Voltron, you need to:

1. Create a class that inherits from `WebPlugin`
2. Set a unique `name` attribute for your plugin
3. Create a Flask application or Blueprint for your web interface
4. Implement the client-side code (HTML, CSS, JavaScript) to communicate with Voltron's API

### Basic Web Plugin Structure

```
my_web_plugin/
├── __init__.py          # Plugin initialization
├── my_web_plugin.py     # WebPlugin definition
├── static/              # Static assets
│   ├── css/             # Stylesheets
│   ├── js/              # JavaScript files
│   └── images/          # Image assets
└── templates/           # HTML templates
```

## Integration with Voltron's API

The web interface primarily interacts with Voltron through its API system. The JavaScript code sends API requests to the Voltron server, which processes them and returns the results. This is facilitated through a standard HTTP request/response pattern, typically using JSON for data exchange.

### API Request Format

API requests from the web interface follow this structure:

```javascript
{
    type: "request",
    request: "requestType",
    data: {
        // Request-specific parameters
    }
}
```

For example, a request to get memory contents would include the address and length parameters in the data object.

Sources: [examples/angularview/static/js/services.js:6-8](), [examples/angularview/static/js/services.js:27-53]()

## Conclusion

The Web Interface component of Voltron provides a flexible and extensible way to create rich, browser-based debugging interfaces. By leveraging modern web technologies, it enables more sophisticated visualization and interaction capabilities compared to terminal-based interfaces. The plugin architecture makes it easy to extend with custom functionality while maintaining integration with Voltron's core systems.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [tests/__init__.py](tests/__init__.py)
- [tests/common.py](tests/common.py)
- [tests/frontend_tests.py](tests/frontend_tests.py)
- [tests/inferior.c](tests/inferior.c)
- [tests/lldb_api_tests.py](tests/lldb_api_tests.py)
- [tests/lldb_cli_tests.py](tests/lldb_cli_tests.py)
- [tests/test.c](tests/test.c)

</details>



This page documents the testing framework used in Voltron, explaining how tests are structured, how to run them, and how to create new tests for the system. 

## Overview of Testing Architecture

Voltron employs a comprehensive testing approach that validates different layers of the system, from low-level debugger adaptors to end-to-end CLI interactions. The testing architecture mirrors the plugin-based design of the main system.

```mermaid
flowchart TD
    subgraph "Test Types"
        API["API Tests"]
        Frontend["Frontend Tests"]
        CLI["CLI Tests"]
    end
    
    subgraph "Test Infrastructure"
        Nose["Nose Test Runner"]
        Common["Common Test Utilities"]
        TestInferior["Test Inferior Program"]
    end
    
    subgraph "System Under Test"
        Client["Client"]
        Server["Server"]
        Adaptor["Debugger Adaptor"]
        Debugger["Debugger Host"]
    end
    
    API -->|"Tests"| Adaptor
    Frontend -->|"Tests"| Client --> Server --> Adaptor
    CLI -->|"Tests"| Server --> Adaptor --> Debugger
    
    Nose -->|"Runs"| API
    Nose -->|"Runs"| Frontend
    Nose -->|"Runs"| CLI
    
    Common -->|"Supports"| API
    Common -->|"Supports"| Frontend
    Common -->|"Supports"| CLI
    
    TestInferior -->|"Used by"| API
    TestInferior -->|"Used by"| Frontend
    TestInferior -->|"Used by"| CLI
```

Sources: [tests/lldb_api_tests.py](), [tests/frontend_tests.py](), [tests/lldb_cli_tests.py](), [tests/common.py]()

## Test Hierarchy

Voltron's tests are organized in a hierarchy that tests the system at different levels of abstraction:

1. **API Tests** - Test debugger adaptors directly without the server/client components
2. **Frontend Tests** - Test the client-server-adaptor communication chain
3. **CLI Tests** - End-to-end tests that test the entire system through the debugger CLI

```mermaid
classDiagram
    class BaseTest {
        +setup()
        +teardown()
    }
    
    class APITest {
        +test_version()
        +test_registers()
        +test_memory()
        +test_disassemble()
        +test_breakpoints()
    }
    
    class FrontendTest {
        +test_state_no_target()
        +test_state_stopped()
        +test_registers()
        +test_memory()
        +test_multi_request()
    }
    
    class CLITest {
        +test_bad_request()
        +test_version()
        +test_registers()
        +test_memory()
        +test_state_stopped()
    }
    
    BaseTest <|-- APITest
    BaseTest <|-- FrontendTest
    BaseTest <|-- CLITest
```

Sources: [tests/lldb_api_tests.py](), [tests/frontend_tests.py](), [tests/lldb_cli_tests.py]()

## Test Components

### Test Inferior

The test inferior is a simple C program used in various tests to provide a predictable debugging target. It supports different behaviors based on command-line arguments:

| Argument | Behavior |
|----------|----------|
| sleep    | Sleeps for 5 seconds |
| loop     | Enters an infinite loop |
| function | Calls a test function |
| crash    | Deliberately causes a segmentation fault |

Sources: [tests/inferior.c:10-47]()

### Common Test Utilities

Common testing utilities include:

1. **Logging Configuration** - Sets up consistent logging across tests
2. **Mock Responses** - Predefined responses for various API calls
3. **Mock Injection** - Utility to inject mocks into adaptors for testing

Sources: [tests/common.py:1-91]()

## Test Types in Detail

### API Tests

API tests directly test the debugger adaptor classes without going through the server-client communication layer.

```mermaid
sequenceDiagram
    participant Test
    participant Adaptor as "DebuggerAdaptor"
    participant Debugger as "Debugger Host (LLDB)"
    
    Test->>Adaptor: test_registers()
    Adaptor->>Debugger: registers()
    Debugger-->>Adaptor: register values
    Adaptor-->>Test: registers response
    
    Test->>Adaptor: test_memory()
    Adaptor->>Debugger: memory(address, length)
    Debugger-->>Adaptor: memory data
    Adaptor-->>Test: memory response
    
    Test->>Adaptor: test_disassemble()
    Adaptor->>Debugger: disassemble(count)
    Debugger-->>Adaptor: disassembly
    Adaptor-->>Test: disassembly response
```

Key test functions include:
- `test_version()` - Tests the version reporting
- `test_registers()` - Tests register access
- `test_memory()` - Tests memory reading
- `test_disassemble()` - Tests disassembly functionality
- `test_breakpoints()` - Tests breakpoint information

Sources: [tests/lldb_api_tests.py:56-162]()

### Frontend Tests

Frontend tests validate the client-server-adaptor communication chain by creating client requests and verifying the responses.

```mermaid
sequenceDiagram
    participant Test
    participant Client
    participant Server
    participant Adaptor as "DebuggerAdaptor"
    participant Debugger as "Debugger Host (LLDB)"
    
    Test->>Client: create_request('registers')
    Client->>Server: send_request(req)
    Server->>Adaptor: registers()
    Adaptor->>Debugger: API call
    Debugger-->>Adaptor: register values
    Adaptor-->>Server: registers response
    Server-->>Client: response
    Client-->>Test: response data
```

Key test functions include:
- `test_state_no_target()` - Tests error handling with no active target
- `test_state_stopped()` - Tests state reporting when debuggee is stopped
- `test_targets()` - Tests target information
- `test_registers()` - Tests register access through client
- `test_multi_request()` - Tests sending multiple requests simultaneously

Sources: [tests/frontend_tests.py:69-175]()

### CLI Tests

CLI tests are end-to-end tests that use the debugger's command-line interface to interact with Voltron, testing the full stack including the CLI integration.

```mermaid
sequenceDiagram
    participant Test
    participant CLI as "Debugger CLI"
    participant Voltron as "Voltron Plugin"
    participant Client
    participant Server
    participant Adaptor as "DebuggerAdaptor"
    
    Test->>CLI: "voltron init"
    CLI->>Voltron: Initialize
    
    Test->>CLI: "b main"
    CLI->>Voltron: Set breakpoint
    
    Test->>CLI: "run loop"
    CLI->>Voltron: Run program
    
    Test->>Client: create_request('registers')
    Client->>Server: send_request(req)
    Server->>Adaptor: registers()
    Adaptor->>CLI: Get registers
    CLI-->>Adaptor: register values
    Adaptor-->>Server: registers response
    Server-->>Client: response
    Client-->>Test: response data
```

Key test functions include:
- `test_bad_request()` - Tests error handling for invalid requests
- `test_version()` - Tests version reporting
- `test_registers()` - Tests register access
- `test_memory()` - Tests memory reading
- `test_state_stopped()` - Tests state reporting when debuggee is stopped

Sources: [tests/lldb_cli_tests.py:116-264]()

## Running Tests

Voltron uses the nose testing framework. To run the tests:

1. Install nose: `pip install nose`
2. Install test dependencies: `pip install mock pexpect`
3. Run all tests: `python -m nose -sv tests/`
4. Run a specific test file: `python -m nose -sv tests/lldb_cli_tests.py`

The Travis CI configuration shows the standard test execution in a CI environment:

```
python -m nose -sv tests/gdb_cli_tests.py
python -m nose -sv tests/lldb_cli_tests.py
```

Sources: [.travis.yml:37-42]()

## Writing New Tests

When writing new tests for Voltron, follow these guidelines:

1. **Choose the appropriate test level**: 
   - For testing adaptor functionality, use the API test pattern
   - For testing client-server communication, use the Frontend test pattern
   - For end-to-end testing, use the CLI test pattern

2. **Use the common infrastructure**:
   - Import common utilities from `tests/common.py`
   - Use the test inferior program for consistent testing

3. **Follow the existing patterns**:
   - Test setup should initialize the appropriate components
   - Test teardown should clean up resources
   - Test functions should have clear assertions

4. **Test both success and error cases**:
   - Verify correct behavior with valid inputs
   - Verify appropriate error handling with invalid inputs

### Example Test Function

A typical test function follows this pattern:

1. Set up the test environment
2. Perform the API request or action
3. Assert the expected outcomes
4. Clean up resources

For example, to test a new API feature:

1. Add a test to the appropriate test file
2. Follow the pattern of existing tests
3. Make sure to test both success and error conditions

## Test Coverage and CI Integration

Voltron uses Travis CI for continuous integration. The CI configuration in `.travis.yml` shows how tests are automatically run in the CI environment. Currently, Voltron tests primarily focus on:

1. LLDB integration on Linux and macOS
2. GDB integration on Linux

Sources: [.travis.yml:1-42]()

## Debugging Tests

When tests fail, the following techniques can be helpful:

1. **Increase verbosity**: Run tests with `-v` or `-vv` options
2. **Check logs**: Examine the test logs in `tests/test.log`
3. **Debug one test**: Run a single test with nose's `-s` option to see all output:
   ```
   python -m nose -sv tests/lldb_cli_tests.py:test_registers
   ```

4. **Add debug prints**: Add `print` statements or use the logging infrastructure to see intermediate values

Sources: [tests/common.py:1-40]()