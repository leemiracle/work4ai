<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 2 Architecture · fetched 2026-11-16 -->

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

