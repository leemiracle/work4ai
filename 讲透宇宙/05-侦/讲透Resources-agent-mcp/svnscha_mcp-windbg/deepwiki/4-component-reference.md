<!-- source: DeepWiki mcp.deepwiki.com · repo svnscha/mcp-windbg · page 4 Component Reference · fetched 2026-11-16 -->

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp_server_windbg/cdb_session.py](src/mcp_server_windbg/cdb_session.py)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



This page provides a detailed technical reference for the primary components in the mcp-windbg system. It covers the internal architecture, key classes, and interactions between system elements. For information on using these components, see [Usage Guide](#3), and for installation instructions, see [Getting Started](#2).

## Component Overview

The mcp-windbg system consists of two main components that work together to provide AI-assisted Windows crash dump analysis:

1. **MCP Server**: Manages tool definitions, session management, and client interactions
2. **CDB Session**: Handles direct communication with the Windows Debugger (WinDBG/CDB)

```mermaid
classDiagram
    class "MCP Server" {
        +dict active_sessions
        +serve()
        +list_tools()
        +call_tool()
        +get_or_create_session()
        +unload_session()
        +execute_common_analysis_commands()
    }
    
    class "CDBSession" {
        -process: subprocess.Popen
        -output_lines: List[str]
        -lock: threading.Lock
        -ready_event: threading.Event
        -reader_thread: Thread
        +send_command()
        +shutdown()
    }
    
    class "Tool Models" {
        OpenWindbgDump
        RunWindbgCmdParams
        CloseWindbgDumpParams
        ListWindbgDumpsParams
    }
    
    class "Registry Utils" {
        +get_local_dumps_path()
    }
    
    "MCP Server" --> "CDBSession" : manages
    "MCP Server" --> "Tool Models" : uses
    "MCP Server" --> "Registry Utils" : uses
```

Sources: [src/mcp_server_windbg/server.py:1-365](), [src/mcp_server_windbg/cdb_session.py:1-223]()

## MCP Server Component

The MCP Server is the primary integration point that exposes debugging capabilities as MCP tools. It implements the MCP protocol specification and manages the lifecycle of debugging sessions.

### Active Sessions Management

The server maintains a dictionary of active CDB sessions, indexed by crash dump file path. This architecture enables efficient session reuse and allows multiple tools to work with the same dump file.

```mermaid
flowchart TD
    subgraph "Session Management"
        direction LR
        AS["active_sessions: Dict[str, CDBSession]"]
        GCS["get_or_create_session()"]
        US["unload_session()"]
        CS["cleanup_sessions()"]
    end
    
    T["MCP Tools"] --> GCS
    GCS --> AS
    US --> AS
    CS --> AS
    
    subgraph "CDB Processes"
        CDB1["CDB Process 1"]
        CDB2["CDB Process 2"]
        CDBn["CDB Process n"]
    end
    
    AS --> CDB1
    AS --> CDB2
    AS --> CDBn
```

Sources: [src/mcp_server_windbg/server.py:21-22](), [src/mcp_server_windbg/server.py:76-118](), [src/mcp_server_windbg/server.py:352-365]()

### Tool Definitions

The MCP Server exposes four primary tools:

| Tool Name | Description | Input Model | Functionality |
|-----------|-------------|-------------|--------------|
| `open_windbg_dump` | Analyze a Windows crash dump file | `OpenWindbgDump` | Opens and analyzes a crash dump with standard commands |
| `run_windbg_cmd` | Execute a specific WinDBG command | `RunWindbgCmdParams` | Runs a custom WinDBG/CDB command on an open dump |
| `close_windbg_dump` | Unload a crash dump | `CloseWindbgDumpParams` | Closes a session and releases resources |
| `list_windbg_dumps` | List available crash dumps | `ListWindbgDumpsParams` | Discovers crash dumps in a directory |

These tools are registered in the [src/mcp_server_windbg/server.py:156-191]() section and implemented in the `call_tool` handler at [src/mcp_server_windbg/server.py:193-346]().

Sources: [src/mcp_server_windbg/server.py:156-191](), [src/mcp_server_windbg/server.py:193-346]()

### Data Models

The server uses Pydantic models to define the input schemas for each tool:

```mermaid
classDiagram
    class "BaseModel" {
        <<Pydantic>>
    }
    
    class "OpenWindbgDump" {
        +str dump_path
        +bool include_stack_trace
        +bool include_modules
        +bool include_threads
    }
    
    class "RunWindbgCmdParams" {
        +str dump_path
        +str command
    }
    
    class "CloseWindbgDumpParams" {
        +str dump_path
    }
    
    class "ListWindbgDumpsParams" {
        +Optional[str] directory_path
        +bool recursive
    }
    
    "BaseModel" <|-- "OpenWindbgDump"
    "BaseModel" <|-- "RunWindbgCmdParams"
    "BaseModel" <|-- "CloseWindbgDumpParams" 
    "BaseModel" <|-- "ListWindbgDumpsParams"
```

Sources: [src/mcp_server_windbg/server.py:45-73]()

### Windows Registry Integration

The server integrates with the Windows Registry to locate crash dump files using the `get_local_dumps_path()` function. This function checks:

1. The `LocalDumps` registry key for the configured system dump location
2. The default Windows crash dump location (`%LOCALAPPDATA%\CrashDumps`)

This functionality is used by `list_windbg_dumps` when no directory is specified.

Sources: [src/mcp_server_windbg/server.py:24-43](), [src/mcp_server_windbg/server.py:289-296]()

## CDB Session Component

The `CDBSession` class is responsible for launching, communicating with, and managing the Windows Debugger process (cdb.exe).

### CDBSession Architecture

```mermaid
classDiagram
    class "CDBSession" {
        -process: subprocess.Popen
        -output_lines: List[str]
        -lock: threading.Lock
        -ready_event: threading.Event
        -reader_thread: Thread
        -cdb_path: str
        -dump_path: str
        -timeout: int
        -verbose: bool
        +__init__(dump_path, cdb_path, symbols_path, initial_commands, timeout, verbose)
        +send_command(command, timeout) List[str]
        +shutdown()
        -_find_cdb_executable(custom_path) str
        -_read_output()
        -_wait_for_prompt(timeout)
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
    }

    class "CDBError" {
        <<Exception>>
    }

    "CDBSession" ..> "CDBError" : raises
```

Sources: [src/mcp_server_windbg/cdb_session.py:23-223]()

### Process Management

The `CDBSession` class uses Python's `subprocess` module to launch and interact with the CDB debugger process. Key aspects include:

1. **Process Creation**: The session launches cdb.exe with the specified dump file and configurable parameters at [src/mcp_server_windbg/cdb_session.py:78-88]()
2. **Process Cleanup**: The `shutdown()` method at [src/mcp_server_windbg/cdb_session.py:197-215]() ensures proper termination of the process

### Threading Model

The CDBSession implements a dedicated reader thread to asynchronously process output from the CDB process:

```mermaid
sequenceDiagram
    participant "Main Thread" as Main
    participant "CDBSession" as Session
    participant "Reader Thread" as Reader
    participant "CDB Process" as CDB

    Main->>Session: __init__(dump_path, ...)
    activate Session
    Session->>CDB: subprocess.Popen()
    Session->>Reader: start()
    activate Reader
    Reader->>CDB: read stdout
    Session->>Main: return
    deactivate Session
    
    Main->>Session: send_command("command")
    activate Session
    Session->>CDB: write command
    Session->>Session: ready_event.clear()
    Session->>Session: wait for ready_event
    
    loop Until marker found
        Reader->>CDB: read line
        Reader->>Reader: check for marker
        Reader->>Session: set ready_event
    end
    
    Session->>Main: return output
    deactivate Session
    
    Main->>Session: shutdown()
    activate Session
    Session->>CDB: terminate
    Session->>Reader: join (implicit)
    deactivate Reader
    Session->>Main: return
    deactivate Session
```

The reader thread continuously processes output from the CDB process and uses an event mechanism (`threading.Event`) to signal when a command has completed, as shown in [src/mcp_server_windbg/cdb_session.py:122-146]().

Sources: [src/mcp_server_windbg/cdb_session.py:89-95](), [src/mcp_server_windbg/cdb_session.py:122-146]()

### Command Execution

CDBSession uses a marker-based approach to reliably detect command completion:

1. Each command is sent with a special marker command (`COMMAND_MARKER`)
2. The reader thread watches for this marker in the output stream
3. When detected, it signals that the command has completed, allowing results to be processed

This mechanism is implemented in the `send_command()` method at [src/mcp_server_windbg/cdb_session.py:160-195]() and relies on the constants defined at [src/mcp_server_windbg/cdb_session.py:8-13]().

Sources: [src/mcp_server_windbg/cdb_session.py:8-13](), [src/mcp_server_windbg/cdb_session.py:160-195]()

### Error Handling

The system defines a custom `CDBError` exception class for CDB-specific errors. This exception is used to handle and communicate various error conditions:

- CDB process startup failures
- Command timeouts
- Communication errors
- Process termination issues

Sources: [src/mcp_server_windbg/cdb_session.py:23-25]()

## Component Interaction Flow

The following diagram illustrates how the components interact during a typical debugging session:

```mermaid
sequenceDiagram
    participant "MCP Client" as Client
    participant "MCP Server" as Server
    participant "CDBSession" as Session
    participant "CDB Process" as CDB
    
    Client->>Server: open_windbg_dump
    activate Server
    
    Server->>Server: get_or_create_session()
    
    alt Session doesn't exist
        Server->>Session: __init__(dump_path, ...)
        activate Session
        Session->>CDB: Popen()
        Session->>Session: start reader_thread
        Session->>Server: return session
        deactivate Session
    else Session exists
        Server->>Server: reuse existing session
    end
    
    Server->>Session: send_command(".lastevent")
    activate Session
    Session->>CDB: write command + marker
    CDB-->>Session: output (via reader_thread)
    Session->>Server: return output
    deactivate Session
    
    Server->>Session: send_command("!analyze -v")
    activate Session
    Session->>CDB: write command + marker
    CDB-->>Session: output (via reader_thread)
    Session->>Server: return output
    deactivate Session
    
    Server->>Client: formatted analysis results
    deactivate Server
    
    Client->>Server: close_windbg_dump
    activate Server
    Server->>Session: shutdown()
    activate Session
    Session->>CDB: terminate
    Session->>Server: done
    deactivate Session
    Server->>Client: success message
    deactivate Server
```

Sources: [src/mcp_server_windbg/server.py:193-346](), [src/mcp_server_windbg/cdb_session.py:160-195]()

## Data Flow in Component Execution

This diagram shows how data flows through the various components when executing a debugging command:

```mermaid
flowchart TD
    Client["MCP Client\n(Copilot/VS Code)"] --> Server["MCP Server"]
    Server --> ActionSelector{"Tool Selection"}
    
    ActionSelector -->|"open_windbg_dump"| OpenTool["OpenWindbgDump\nData Model"]
    ActionSelector -->|"run_windbg_cmd"| RunTool["RunWindbgCmdParams\nData Model"]
    ActionSelector -->|"list_windbg_dumps"| ListTool["ListWindbgDumpsParams\nData Model"]
    ActionSelector -->|"close_windbg_dump"| CloseTool["CloseWindbgDumpParams\nData Model"]
    
    OpenTool --> SessionManager["get_or_create_session()"]
    RunTool --> SessionManager
    CloseTool --> Unloader["unload_session()"]
    ListTool --> Registry["get_local_dumps_path()"]
    
    SessionManager --> Session["CDBSession"]
    Unloader --> Session
    
    Session --> CommandExec["send_command()"]
    CommandExec --> CDBProc["CDB.exe Process"]
    CDBProc --> Results["Command Results"]
    Results --> Formatter["Format Results"]
    Formatter --> Response["Response to Client"]
    Response --> Client
```

Sources: [src/mcp_server_windbg/server.py:193-346]()

## Session Lifecycle Management

The system implements a comprehensive lifecycle management strategy for debugging sessions:

1. **Creation**: Sessions are created on-demand when tools need to interact with a crash dump
2. **Reuse**: The active_sessions dictionary enables efficient reuse of existing sessions
3. **Cleanup**: Several cleanup mechanisms ensure resources are properly released:
   - The `close_windbg_dump` tool for explicit cleanup
   - The `cleanup_sessions()` function registered with `atexit`
   - Context manager support in `CDBSession` for use with `with` statements

This approach balances efficiency (by reusing sessions) with resource management (ensuring proper cleanup).

Sources: [src/mcp_server_windbg/server.py:76-118](), [src/mcp_server_windbg/server.py:352-365]()

---

