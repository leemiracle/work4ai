# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the MCP Server for WinDBG Crash Analysis, a system that bridges the gap between Large Language Models (LLMs) and Windows crash dump analysis tools. For detailed architecture information, see [Architecture and Design](#1.1), and for terminology explanations, see [Key Concepts and Terminology](#1.2).

## Purpose and Scope

The MCP-WinDBG server enables AI-assisted analysis of Windows crash dumps by allowing Large Language Models to interact directly with WinDBG/CDB through a standardized protocol. This integration makes crash dump analysis more accessible through natural language interactions while leveraging the powerful capabilities of modern LLMs and the debugging capabilities of WinDBG.

Sources: [README.md:1-7]()

## What MCP-WinDBG Is

MCP-WinDBG is primarily a bridge that allows AI models to execute WinDBG/CDB commands against crash dump files. Key aspects include:

- A Model Context Protocol (MCP) server that provides structured tools for crash dump analysis
- A wrapper around the Windows debugger (CDB) that enables programmatic interaction
- A system that allows LLMs to assist in crash dump investigation using natural language
- A productivity tool for triaging and analyzing Windows crash dumps

The power of this approach lies in combining the pattern recognition and language capabilities of LLMs with the technical analysis capabilities of WinDBG.

Sources: [README.md:11-30]()

## What MCP-WinDBG Is Not

It's important to understand the limitations of the system:

- Not a magical solution that automatically fixes all issues
- Not a full-featured product with custom AI
- Not a replacement for domain expertise or debugging knowledge

The system relies on the LLM's understanding of WinDBG and is most effective when combined with the user's domain knowledge.

Sources: [README.md:32-35]()

## System Architecture

**High-level Architecture of MCP-WinDBG**

```mermaid
graph TD
    User["User"] --> IDE["VS Code with GitHub Copilot"]
    IDE <--> MCP["MCP_Server_WinDBG"]
    MCP <--> CDB["WinDBG/CDB"]
    CDB <--> DMP["Crash Dump (.dmp file)"]
    CDB <--> SYM["Symbol Server"]
    
    subgraph "Natural Language Space"
        User
        IDE
    end
    
    subgraph "Code Entity Space"
        MCP
        CDB
        DMP
        SYM
    end
```

The diagram above illustrates how MCP-WinDBG serves as the crucial bridge between the "Natural Language Space" (where users communicate through VS Code and GitHub Copilot) and the "Code Entity Space" (where the Windows debugger and crash dumps exist). 

Sources: [README.md:84-113]()

## Core Components

**MCP-WinDBG Core Components**

```mermaid
graph TB
    MCP["mcp_server_windbg"]
    
    MCP --> Tools
    
    subgraph "MCP Tools"
        Open["open_windbg_dump"]
        Run["run_windbg_cmd"]
        List["list_windbg_dumps"]
        Close["close_windbg_dump"]
    end
    
    Open --> CDBSession["CDBSession"]
    Run --> CDBSession
    Close --> CDBSession
    
    CDBSession --> CDB["CDB.exe Process"]
    
    subgraph "Data Sources"
        DMP["Crash Dump Files"]
        SYM["Symbol Servers"]
    end
    
    CDB --> DMP
    CDB --> SYM
```

The MCP server exposes four main tools that interact with the underlying `CDBSession` class, which manages communication with the CDB debugger process. Each tool serves a specific purpose in the crash analysis workflow.

Sources: [README.md:154-161]()

## Available Tools

| Tool | Purpose | Description |
|------|---------|-------------|
| `open_windbg_dump` | Initialize analysis | Opens and prepares a crash dump file for analysis using common WinDBG commands |
| `run_windbg_cmd` | Execute commands | Runs specific WinDBG/CDB commands on an opened dump file and returns results |
| `list_windbg_dumps` | Discover dumps | Lists Windows crash dump (.dmp) files in a specified directory |
| `close_windbg_dump` | Clean up | Unloads a crash dump and releases associated resources |

Sources: [README.md:154-161]()

## Typical Workflow

**MCP-WinDBG Analysis Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Copilot as "GitHub Copilot"
    participant MCP as "MCP Server"
    participant WinDBG as "WinDBG/CDB"
    
    User->>Copilot: Ask question about crash dump
    Note over Copilot: Determines necessary tools
    
    Copilot->>MCP: Call list_windbg_dumps
    MCP-->>Copilot: Return available dumps
    
    Copilot->>MCP: Call open_windbg_dump
    MCP->>WinDBG: Initialize CDB with dump
    MCP-->>Copilot: Return initial analysis
    
    loop Analysis
        User->>Copilot: Ask follow-up questions
        Copilot->>MCP: Call run_windbg_cmd
        MCP->>WinDBG: Execute specific commands
        WinDBG-->>MCP: Return command output
        MCP-->>Copilot: Return formatted results
        Copilot-->>User: Provide natural language explanation
    end
    
    User->>Copilot: Finish analysis
    Copilot->>MCP: Call close_windbg_dump
    MCP->>WinDBG: Terminate CDB process
    MCP-->>Copilot: Confirm session closed
```

The diagram above illustrates a typical analysis workflow using MCP-WinDBG. The user interacts with GitHub Copilot through natural language, which then calls the appropriate MCP tools to perform crash dump analysis using WinDBG/CDB.

Sources: [README.md:146-152]()

## Example Natural Language Queries

Using MCP-WinDBG, you can ask questions like:

- "Show me the call stack with `k` and explain what might be causing this access violation"
- "Execute `!peb` and tell me if there are any environment variables that might affect this crash"
- "Examine frame 3 and analyze the parameters passed to this function"
- "Use `dx -r2` on this object and explain its state"
- "Analyze this heap address with `!heap -p -a 0xABCD1234` and check for buffer overflow"
- "Run `.ecxr` followed by `k` and explain the exception's root cause"

These natural language queries are translated into WinDBG commands by the LLM and executed through the MCP server.

Sources: [README.md:21-30]()

## System Requirements

MCP-WinDBG requires:

- Python 3.10 or higher
- Windows operating system with Debugging Tools for Windows installed
  - This is part of the Windows SDK
- A LLM supporting Model Context Protocol
  - Tested with Claude 3.7 Sonnet through GitHub Copilot
- For GitHub Copilot, requires Model Context Protocol in Chat feature enabled

For installation and configuration details, see [Installation](#2.1) and [Configuration](#2.2).

Sources: [README.md:45-51]()

## Integration with VS Code

MCP-WinDBG can be integrated with Visual Studio Code through a configuration file, enabling GitHub Copilot to access the tools provided by the server. This allows for a smooth, natural language-based workflow for crash dump analysis directly within the IDE.

For detailed setup instructions, see [VS Code Integration](#2.3).

Sources: [README.md:84-113]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



This document provides a detailed explanation of the overall system architecture, component interaction, and data flow for the MCP-WinDBG system. It focuses on the structural design of the system that enables LLMs to interact with WinDBG/CDB for automated crash dump analysis. For related concepts and terminology, see [Key Concepts and Terminology](#1.2).

## System Overview

The MCP-WinDBG system serves as a bridge between Large Language Models (LLMs) and the Windows Debugger (WinDBG/CDB) to enable AI-assisted analysis of Windows crash dumps. This integration allows users to interact with crash dumps using natural language queries processed by LLMs.

```mermaid
flowchart TD
    subgraph "User Interface"
        User["User"]
        VSCode["VS Code"]
        Copilot["GitHub Copilot"]
    end

    subgraph "MCP Server"
        MCPServer["mcp_server_windbg"]
        ToolsRegistry["Tool Registry"]
        SessionManager["Session Manager"]
    end

    subgraph "Debugging Layer"
        CDBSession["CDBSession"]
        CDB["CDB.exe Process"]
        SymbolServer["Symbol Server"]
    end

    subgraph "Storage"
        DumpFiles["Crash Dump Files (.dmp)"]
        Registry["Windows Registry"]
    end

    User --> VSCode
    VSCode <--> Copilot
    Copilot <--> MCPServer
    MCPServer <--> ToolsRegistry
    MCPServer <--> SessionManager
    SessionManager <--> CDBSession
    CDBSession <--> CDB
    CDB <--> DumpFiles
    CDB <--> SymbolServer
    MCPServer <--> Registry
```

Sources: [README.md:3-7](), [src/mcp_server_windbg/server.py:22]()

## Core Components

The system is composed of several key components that work together to provide the functionality:

### MCP Server Component

The Model Context Protocol (MCP) server component is the central piece that connects the LLM with the debugging functionality. It implements the MCP protocol and exposes a set of tools for crash dump analysis.

```mermaid
classDiagram
    class Server {
        -active_sessions: Dict[str, CDBSession]
        +list_tools()
        +call_tool(name, arguments)
        +serve(cdb_path, symbols_path, timeout, verbose)
    }

    class Tool {
        +name: str
        +description: str
        +inputSchema: dict
    }

    class OpenWindbgDump {
        +dump_path: str
        +include_stack_trace: bool
        +include_modules: bool
        +include_threads: bool
    }

    class RunWindbgCmdParams {
        +dump_path: str
        +command: str
    }

    class CloseWindbgDumpParams {
        +dump_path: str
    }

    class ListWindbgDumpsParams {
        +directory_path: Optional[str]
        +recursive: bool
    }

    Server --> Tool : exposes
    Tool <|-- OpenWindbgDump : implements
    Tool <|-- RunWindbgCmdParams : implements
    Tool <|-- CloseWindbgDumpParams : implements
    Tool <|-- ListWindbgDumpsParams : implements
```

Sources: [src/mcp_server_windbg/server.py:44-73](), [src/mcp_server_windbg/server.py:156-191]()

### CDBSession Component

The CDBSession component manages the interaction with CDB.exe, handling the creation of CDB processes, command execution, and output parsing.

```mermaid
classDiagram
    class CDBSession {
        -process: subprocess.Popen
        -output_lines: List[str]
        -lock: threading.Lock
        -ready_event: threading.Event
        -reader_thread: Thread
        +__init__(dump_path, cdb_path, symbols_path, initial_commands, timeout, verbose)
        +send_command(command, timeout) List[str]
        +shutdown()
        -_find_cdb_executable(custom_path) str
        -_read_output()
        -_wait_for_prompt(timeout)
    }

    class SessionManager {
        +get_or_create_session(dump_path, cdb_path, symbols_path, timeout, verbose)
        +unload_session(dump_path)
    }

    SessionManager --> CDBSession : manages
```

Sources: [src/mcp_server_windbg/server.py:76-118]()

## Session Management

The system maintains a dictionary of active CDB sessions to efficiently handle multiple concurrent requests for the same crash dump without creating new CDB processes.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MCP Server"
    participant Sessions as "active_sessions Dict"
    participant CDBSession as "CDBSession"
    participant CDB as "CDB.exe"

    Client->>Server: Request to analyze dump
    Server->>Sessions: Check if session exists
    
    alt Session exists
        Sessions-->>Server: Return existing session
    else No session exists
        Server->>CDBSession: Create new session
        CDBSession->>CDB: Start CDB process
        CDBSession-->>Server: Return new session
        Server->>Sessions: Store new session
    end
    
    Server->>CDBSession: Execute commands
    CDBSession->>CDB: Send command
    CDB-->>CDBSession: Return output
    CDBSession-->>Server: Return results
    Server-->>Client: Return analysis
```

Sources: [src/mcp_server_windbg/server.py:22](), [src/mcp_server_windbg/server.py:76-103]()

## Tool Definitions

The MCP server exposes four primary tools to interact with WinDBG/CDB:

| Tool Name | Description | Key Parameters |
|-----------|-------------|----------------|
| open_windbg_dump | Analyze a crash dump using common WinDBG commands | dump_path, include_stack_trace, include_modules, include_threads |
| run_windbg_cmd | Execute a specific WinDBG command on a loaded dump | dump_path, command |
| close_windbg_dump | Unload a crash dump and release resources | dump_path |
| list_windbg_dumps | List Windows crash dump files in a directory | directory_path, recursive |

Sources: [src/mcp_server_windbg/server.py:156-191](), [README.md:156-161]()

## Data Flow

The following diagram illustrates the data flow during a typical crash analysis operation:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NLQuery["Natural Language Query"]
        NLResponse["Natural Language Response"]
    end

    subgraph "Code Entity Space"
        subgraph "MCP_Server_Flow"
            list_tools["list_tools()"]
            call_tool["call_tool(name, arguments)"]
            get_or_create_session["get_or_create_session()"]
        end

        subgraph "Session_Management"
            active_sessions["active_sessions Dict"]
            send_command["CDBSession.send_command()"]
            shutdown["CDBSession.shutdown()"]
        end

        subgraph "CDB_Interaction"
            process["subprocess.Popen"]
            read_output["_read_output() Thread"]
            wait_for_prompt["_wait_for_prompt()"]
        end
    end

    NLQuery --> list_tools
    list_tools --> call_tool
    call_tool --> get_or_create_session
    get_or_create_session --> active_sessions
    active_sessions --> send_command
    send_command --> process
    process --> read_output
    read_output --> wait_for_prompt
    wait_for_prompt --> send_command
    send_command --> call_tool
    call_tool --> NLResponse
```

Sources: [src/mcp_server_windbg/server.py:194-346]()

## Integration with VS Code and GitHub Copilot

The MCP server integrates with VS Code and GitHub Copilot to enable natural language interaction with crash dumps:

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Copilot as "GitHub Copilot"
    participant MCP as "MCP Server"
    participant CDB as "CDB.exe"
    
    User->>VSCode: Ask question about crash
    VSCode->>Copilot: Process query
    Copilot->>MCP: Invoke appropriate tool
    
    alt Tool: open_windbg_dump
        MCP->>CDB: Load and analyze dump
        CDB-->>MCP: Return analysis results
    else Tool: run_windbg_cmd
        MCP->>CDB: Execute specific command
        CDB-->>MCP: Return command output
    else Tool: list_windbg_dumps
        MCP->>MCP: Search for dump files
    else Tool: close_windbg_dump
        MCP->>CDB: Unload dump
    end
    
    MCP-->>Copilot: Return formatted results
    Copilot-->>VSCode: Generate natural language response
    VSCode-->>User: Display response
```

Sources: [README.md:84-106](), [README.md:146-152]()

## Error Handling and Resource Management

The system implements error handling at multiple levels and ensures proper resource management:

```mermaid
flowchart TD
    subgraph "Error_Handling"
        McpError["McpError"]
        CDBError["CDBError"]
        ErrorData["ErrorData"]
    end

    subgraph "Resource_Management"
        cleanup_sessions["cleanup_sessions()"]
        atexit["atexit.register()"]
        unload_session["unload_session()"]
    end

    call_tool["call_tool()"] --> McpError
    CDBSession["CDBSession"] --> CDBError
    McpError --> ErrorData
    
    Server["Server shutdown"] --> atexit
    atexit --> cleanup_sessions
    cleanup_sessions --> unload_session
    unload_session --> CDBSession.shutdown["CDBSession.shutdown()"]
```

The system ensures all CDB sessions are properly cleaned up when the server exits using Python's `atexit` module, which registers a cleanup function to be called on program termination.

Sources: [src/mcp_server_windbg/server.py:339-346](), [src/mcp_server_windbg/server.py:353-365]()

## Technical Implementation Details

### Session Creation and Management

The system uses a dictionary (`active_sessions`) to keep track of CDB sessions by their dump file path. When a tool is called, the server either retrieves an existing session or creates a new one if needed.

The `get_or_create_session` function is responsible for this logic:

```mermaid
flowchart TD
    Start["get_or_create_session(dump_path, ...)"] --> CheckExists["Is dump_path in active_sessions?"]
    CheckExists -- "Yes" --> Return["Return existing session"]
    CheckExists -- "No" --> Create["Create new CDBSession"]
    Create --> AddToDict["Add to active_sessions dictionary"]
    AddToDict --> ReturnNew["Return new session"]
```

Sources: [src/mcp_server_windbg/server.py:76-103]()

### Command Execution Flow

When executing commands in WinDBG/CDB, the system follows this process:

```mermaid
sequenceDiagram
    participant Tool as "Tool Handler"
    participant Session as "CDBSession"
    participant CDB as "CDB.exe Process"
    participant Thread as "Reader Thread"
    
    Tool->>Session: send_command(command)
    activate Session
    Session->>Session: Acquire lock
    Session->>CDB: Write command to stdin
    activate CDB
    
    par Asynchronous reading
        Thread->>CDB: Read from stdout
        CDB-->>Thread: Output lines
        Thread->>Session: Update output_lines
    end
    
    Session->>Session: _wait_for_prompt(timeout)
    CDB-->>Session: Command output
    deactivate CDB
    Session->>Session: Process output
    Session->>Session: Release lock
    Session-->>Tool: Return processed output
    deactivate Session
```

Sources: [src/mcp_server_windbg/server.py:228-254](), [src/mcp_server_windbg/server.py:261-270]()

## Configuration and Initialization

The MCP server can be configured with several parameters to customize its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| cdb_path | Custom path to cdb.exe | Auto-detected from registry or PATH |
| symbols_path | Custom symbols path | Uses _NT_SYMBOL_PATH environment variable |
| timeout | Command timeout in seconds | 30 |
| verbose | Enable verbose output | False |

Sources: [src/mcp_server_windbg/server.py:140-153](), [README.md:132-137]()

## Conclusion

The MCP-WinDBG architecture is designed to bridge the gap between AI systems (LLMs) and traditional debugging tools (WinDBG/CDB), enabling natural language interaction with crash dumps. The system's modular design, efficient session management, and integration with VS Code and GitHub Copilot create a powerful platform for AI-assisted crash analysis.

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



## Purpose and Scope

This document defines the core concepts, terminology, and components essential to understanding the mcp-windbg system. It serves as a reference for users and developers working with AI-assisted Windows crash dump analysis. For information about the overall system architecture, see [Architecture and Design](#1.1).

## Model Context Protocol (MCP)

The Model Context Protocol is a standardized communication framework that enables Large Language Models (LLMs) to interact with external tools. In mcp-windbg, it serves as the bridge between LLMs like GitHub Copilot and the Windows Debugger tools.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User["User"]
        LLM["LLM (GitHub Copilot)"]
    end
    
    subgraph "MCP Layer"
        MCP["MCP Server\n(mcp_server_windbg)"]
        Tools["MCP Tools"]
    end
    
    subgraph "Debugging Space"
        CDBSession["CDBSession"]
        CDB["CDB.exe"]
        DumpFile["Crash Dump (.dmp)"]
    end
    
    User --> LLM
    LLM <--> MCP
    MCP -- "defines" --> Tools
    Tools -- "execute via" --> CDBSession
    CDBSession -- "controls" --> CDB
    CDB -- "analyzes" --> DumpFile
```

### MCP Server

The MCP server implements the protocol and exposes tools that can be invoked by LLMs. The implementation is in the `mcp_server_windbg` module.

### MCP Tools

The mcp-windbg system exposes four main tools through the MCP server:

| Tool Name | Description | Input Parameters |
|-----------|-------------|------------------|
| `open_windbg_dump` | Analyzes a crash dump using common WinDBG commands | `dump_path`, `include_stack_trace`, `include_modules`, `include_threads` |
| `run_windbg_cmd` | Executes a specific WinDBG command on a loaded dump | `dump_path`, `command` |
| `list_windbg_dumps` | Lists crash dump files in a specified directory | `directory_path` (optional), `recursive` |
| `close_windbg_dump` | Unloads a crash dump and releases resources | `dump_path` |

Sources: [README.md:155-161](), [src/mcp_server_windbg/server.py:158-191]()

## Windows Debugger Components

### WinDBG

Windows Debugger (WinDBG) is Microsoft's advanced debugging tool for Windows operating systems. It provides powerful analysis capabilities for applications, drivers, and system crashes.

### CDB (Command-Line Debugger)

CDB is the command-line version of WinDBG that the mcp-windbg system interacts with directly. It provides the same functionality as the graphical WinDBG but is better suited for automation and programmatic control.

Sources: [README.md:7](), [README.md:13-14]()

## Crash Dumps

### Windows Crash Dump (.dmp)

A crash dump file is a snapshot of system memory created when a program or the operating system crashes. These files contain diagnostic information including:

- The exception or error that triggered the crash
- Stack traces for all threads
- Loaded modules (DLLs, executables)
- Memory regions
- System information

### Crash Dump Locations

Windows typically stores crash dumps in specific locations:

- **System crash dumps**: Usually in `%SystemRoot%\MEMORY.DMP`
- **Application crash dumps**: Often in `%LOCALAPPDATA%\CrashDumps`
- **Custom locations**: Configured through Windows Registry settings

The system can detect crash dump locations from the Windows Registry:

```mermaid
flowchart TD
    Start["get_local_dumps_path()"]
    Registry["Windows Registry\nLocalDumps key"]
    Default["Default path:\n%LOCALAPPDATA%\\CrashDumps"]
    Result["Return dump folder path"]
    
    Start --> Registry
    Registry -- "Key exists" --> CheckFolder["Check if folder exists"]
    Registry -- "Key missing" --> Default
    CheckFolder -- "Folder exists" --> Result
    CheckFolder -- "Folder missing" --> Default
    Default --> Result
```

Sources: [src/mcp_server_windbg/server.py:24-43]()

## Session Management

### CDBSession

The `CDBSession` class is a core component that manages the interaction with the CDB executable, handling process management, command execution, and output parsing.

```mermaid
classDiagram
    class CDBSession {
        -process: subprocess.Popen
        -output_lines: List[str]
        -lock: threading.Lock
        -ready_event: threading.Event
        -reader_thread: Thread
        +__init__(dump_path, cdb_path, symbols_path, timeout, verbose)
        +send_command(command, timeout) List[str]
        +shutdown()
        -_read_output()
        -_wait_for_prompt(timeout)
    }
```

Key responsibilities:
- Spawning and controlling the CDB process
- Sending commands and capturing output
- Handling timeout conditions
- Managing asynchronous output reading

### Active Sessions

The system maintains a dictionary of active CDB sessions keyed by crash dump file paths, allowing efficient reuse of sessions across multiple commands:

```python
active_sessions: Dict[str, CDBSession] = {}
```

The `get_or_create_session()` function manages this dictionary, either retrieving an existing session or creating a new one as needed.

Sources: [src/mcp_server_windbg/server.py:22](), [src/mcp_server_windbg/server.py:76-103]()

## Debugging Symbols

### Symbol Files

Symbol files contain debugging information that maps memory addresses to human-readable function names, variable names, and source code locations. They are essential for meaningful crash analysis.

### Symbol Path

The symbol path tells the debugger where to find symbol files. The typical format is:
```
SRV*local_cache_path*https://msdl.microsoft.com/download/symbols
```

This path can be specified in three ways:
1. Using the `--symbols-path` command-line parameter
2. Through the `_NT_SYMBOL_PATH` environment variable
3. As part of the VS Code MCP configuration

Sources: [README.md:188-191](), [src/mcp_server_windbg/server.py:101]()

## Communication Flow

The following diagram illustrates the typical communication flow during an AI-assisted debugging session:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Copilot as "GitHub Copilot"
    participant MCP as "MCP Server"
    participant Session as "CDBSession"
    participant CDB as "CDB.exe"
    
    User->>Copilot: "Analyze why this program crashed"
    Copilot->>MCP: call_tool("open_windbg_dump", {...})
    MCP->>MCP: get_or_create_session()
    
    alt New session
        MCP->>Session: new CDBSession()
        Session->>CDB: spawn process
    else Existing session
        MCP->>Session: retrieve existing session
    end
    
    MCP->>Session: send_command(".lastevent")
    Session->>CDB: .lastevent
    CDB-->>Session: output
    Session-->>MCP: parsed output
    
    MCP->>Session: send_command("!analyze -v")
    Session->>CDB: !analyze -v
    CDB-->>Session: output
    Session-->>MCP: parsed output
    
    MCP-->>Copilot: formatted results
    Copilot-->>User: "The crash was caused by..."
```

Sources: [src/mcp_server_windbg/server.py:227-253]()

## Common Debugging Commands

These commands are frequently used in Windows crash dump analysis:

| Command | Description |
|---------|-------------|
| `.lastevent` | Shows information about the last exception or event |
| `!analyze -v` | Performs detailed analysis of the crash |
| `kb` | Displays stack backtrace |
| `lm` | Lists loaded modules |
| `~` | Lists threads |
| `!heap` | Analyzes heap corruption |
| `.ecxr` | Sets context to the exception record |
| `!peb` | Displays process environment block information |
| `dx` | Debugger object model exploration |

The following diagram shows how natural language queries map to specific debugging commands:

```mermaid
flowchart LR
    subgraph "Natural Language Queries"
        NLQ1["Explain crash cause"]
        NLQ2["Show call stack"]
        NLQ3["Check memory corruption"]
        NLQ4["List loaded DLLs"]
    end
    
    subgraph "MCP Tools"
        Tool1["open_windbg_dump"]
        Tool2["run_windbg_cmd"]
    end
    
    subgraph "CDB Commands"
        CMD1[".lastevent"]
        CMD2["!analyze -v"]
        CMD3["kb"]
        CMD4["lm"]
        CMD5["!heap -p -a address"]
    end
    
    NLQ1 --> Tool1
    NLQ2 --> Tool2 --> CMD3
    NLQ3 --> Tool2 --> CMD5
    NLQ4 --> Tool2 --> CMD4
    
    Tool1 --> CMD1
    Tool1 --> CMD2
```

Sources: [src/mcp_server_windbg/server.py:235-253](), [README.md:21-30]()

## VS Code Integration

The system integrates with Visual Studio Code through a configuration file that defines the MCP server:

```json
{
    "servers": {
        "mcp_server_windbg": {
            "type": "stdio",
            "command": "${workspaceFolder}/.venv/Scripts/python",
            "args": ["-m", "mcp_server_windbg"],
            "env": {
                "_NT_SYMBOL_PATH": "SRV*C:\\Symbols*https://msdl.microsoft.com/download/symbols"
            }
        }
    }
}
```

This configuration allows GitHub Copilot to communicate with the MCP server, enabling AI-assisted crash dump analysis directly within VS Code.

Sources: [README.md:84-106]()

## Error Handling

The system includes several error handling mechanisms:

1. **CDBError**: A custom exception raised when there are issues with CDB command execution
2. **McpError**: An error type defined by the MCP framework
3. **Session cleanup**: Ensures all CDB processes are terminated properly when the server exits

Sources: [src/mcp_server_windbg/server.py:352-365]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an introduction to setting up and using the MCP Server for WinDBG crash analysis. This guide helps new users quickly install, configure, and begin using the system to analyze Windows crash dumps with the assistance of Large Language Models (LLMs). For detailed installation instructions, see [Installation](#2.1). For comprehensive configuration options, refer to [Configuration](#2.2). If you need help with VS Code setup, see [VS Code Integration](#2.3).

## System Overview

The MCP Server for WinDBG acts as a bridge between AI assistants (like GitHub Copilot) and the Windows Debugger (WinDBG/CDB), enabling AI-assisted analysis of Windows crash dumps. The system uses the Model Context Protocol (MCP) to expose debugging capabilities to Large Language Models.

```mermaid
flowchart TD
    User["User"]
    Copilot["GitHub Copilot / LLM"]
    MCP["MCP Server\n(mcp_server_windbg)"]
    CDB["CDB.exe\n(Windows Debugger)"]
    Dump["Crash Dump (.dmp)"]
    
    User --> Copilot
    Copilot <--> MCP
    MCP <--> CDB
    CDB <--> Dump
    
    subgraph "Setup Steps"
        direction TB
        Step1["1. Install Prerequisites"]
        Step2["2. Install MCP Server"]
        Step3["3. Configure Symbols"]
        Step4["4. Integrate with VS Code"]
        Step5["5. Begin Analysis"]
        
        Step1 --> Step2 --> Step3 --> Step4 --> Step5
    end
```

Sources: [README.md:5-7](). 

## Prerequisites

Before installing the MCP Server for WinDBG, ensure you have the following:

| Requirement | Description |
|-------------|-------------|
| Python 3.10+ | Python 3.10 or higher is required to run the server |
| Windows OS | The tool is designed for Windows operating systems |
| Debugging Tools for Windows | Part of the Windows SDK package |
| MCP-compatible LLM | An LLM that supports the Model Context Protocol (e.g., Claude 3.7 Sonnet via GitHub Copilot) |

Sources: [README.md:43-51]().

## Installation Process

The MCP Server for WinDBG can be installed directly from the repository. Here are the basic steps:

```mermaid
sequenceDiagram
    participant User
    participant Git as "Git"
    participant Python as "Python"
    participant VSCode as "VS Code"
    
    User->>Git: Clone repository
    Note over Git: git clone https://github.com/svnscha/mcp-windbg.git
    
    User->>Python: Create virtual environment
    Note over Python: python -m venv .venv
    
    User->>Python: Activate environment
    Note over Python: .\.venv\Scripts\activate
    
    User->>Python: Install package
    Note over Python: pip install -e .
    
    User->>VSCode: Configure MCP in VS Code
    Note over VSCode: Create .vscode/mcp.json
```

For a step-by-step installation guide with all options, see the [Installation](#2.1) page.

Sources: [README.md:54-80]().

## Basic Configuration

After installation, you'll need to configure the MCP Server with proper paths to your debugging tools and symbol servers. This can be done via command-line arguments or environment variables.

Key configuration options include:

1. **CDB Path**: Location of the CDB executable (part of Debugging Tools for Windows)
2. **Symbol Path**: Path to debugging symbols (typically using Microsoft's symbol server)
3. **Timeout**: Maximum time to wait for command execution (default: 30 seconds)

Sources: [README.md:132-137]().

## Integration with VS Code and GitHub Copilot

The primary way to use MCP Server for WinDBG is through VS Code with GitHub Copilot. This integration allows for natural language interaction with WinDBG.

```mermaid
graph TD
    subgraph "VS Code"
        Copilot["GitHub Copilot"]
        MCPConfig["MCP Configuration\n(.vscode/mcp.json)"]
    end
    
    subgraph "MCP_Server_WinDBG"
        MCPServer["MCP Server Module"]
        Tools["Available Tools"]
    end
    
    subgraph "Debugging_Components"
        CDB["CDB.exe"]
        DumpFile["Crash Dump Files"]
        Symbols["Symbol Server"]
    end
    
    MCPConfig --> MCPServer
    Copilot <--> MCPServer
    MCPServer --> Tools
    Tools --> CDB
    CDB --> DumpFile
    CDB --> Symbols
    
    class MCPServer,Tools,CDB,DumpFile,Symbols emphasize;
```

To configure VS Code integration:

1. Create a `.vscode/mcp.json` file in your workspace with the appropriate configuration
2. Enable the MCP in Chat feature in Copilot settings
3. The WinDBG tools will become available in Copilot's interface

For detailed configuration options, see [VS Code Integration](#2.3).

Sources: [README.md:84-106](), [README.md:145-152]().

## Available Tools

The MCP Server for WinDBG provides four main tools for crash dump analysis:

| Tool | Description |
|------|-------------|
| `open_windbg_dump` | Analyze a Windows crash dump file using common WinDBG commands |
| `run_windbg_cmd` | Execute a specific WinDBG command on the loaded crash dump |
| `list_windbg_dumps` | List Windows crash dump (.dmp) files in the specified directory |
| `close_windbg_dump` | Unload a crash dump and release resources |

For a comprehensive guide on using these tools, see [Available MCP Tools](#3.1).

Sources: [README.md:154-161]().

## Typical Workflow

A typical workflow for analyzing crash dumps with the MCP Server looks like this:

```mermaid
flowchart LR
    A["List dumps\n(list_windbg_dumps)"] --> B["Open dump\n(open_windbg_dump)"]
    B --> C["Run commands\n(run_windbg_cmd)"]
    C -->|"More analysis"| C
    C --> D["Close dump\n(close_windbg_dump)"]
    
    subgraph "Example Questions for LLM"
        Q1["Show me the call stack and explain the crash"]
        Q2["Execute !peb and analyze environment variables"]
        Q3["Examine frame 3 and analyze parameters"]
        Q4["Analyze heap address for buffer overflow"]
    end
```

After setting up the system, you can:

1. List available crash dumps using `list_windbg_dumps`
2. Open a specific dump with `open_windbg_dump`
3. Run various WinDBG commands through the LLM using `run_windbg_cmd`
4. When finished, close the dump with `close_windbg_dump`

Sources: [README.md:11-30](), [README.md:154-161]().

## Common Troubleshooting

Here are solutions to common issues you might encounter:

| Problem | Solution |
|---------|----------|
| "CDB executable not found" | Ensure WinDBG/CDB is installed and in your PATH, or specify path with `--cdb-path` |
| Symbol loading failures | Configure symbol path using `--symbols-path` or set `_NT_SYMBOL_PATH` environment variable |
| Command timeouts | Increase timeout value using the `--timeout` parameter |

For a standard symbol path, use: `SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols`

Sources: [README.md:171-192]().

## Next Steps

After getting set up with the MCP Server for WinDBG, you can:

1. Learn more about available MCP tools in [Available MCP Tools](#3.1)
2. Explore common debugging commands in [Common Debugging Commands](#3.3)
3. Understand how to work with crash dumps in [Working with Crash Dumps](#3.2)

The MCP Server for WinDBG enables AI assistance for crash dump analysis, providing a powerful tool for developers and support engineers who need to quickly understand and triage Windows application crashes.

Sources: [README.md:11-36]().

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides step-by-step instructions for installing the MCP Server for WinDBG. The installation process involves setting up the necessary dependencies, installing the server itself, and configuring it for use with crash dump analysis. For information about configuring the installed server, see [Configuration](#2.2).

## Prerequisites

Before installing the MCP Server for WinDBG, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Windows |
| Python | Version 3.10 or higher |
| Debugging Tools for Windows | Part of the Windows SDK |
| LLM Integration | An LLM supporting Model Context Protocol (e.g., Claude 3.7 Sonnet through GitHub Copilot) |

```mermaid
flowchart TD
    A["Prerequisites Verification"] --> B{"Python >= 3.10?"}
    B -->|No| C["Install Python 3.10+"]
    B -->|Yes| D{"Windows SDK with\nDebugging Tools?"}
    D -->|No| E["Install Windows SDK"]
    D -->|Yes| F{"LLM with MCP Support?"}
    F -->|No| G["Configure GitHub Copilot\nor other MCP-compatible LLM"]
    F -->|Yes| H["Ready for Installation"]
```

Sources: [README.md:44-51](). [pyproject.toml:7](). 

## Installation Methods

There are two primary methods to install the MCP Server for WinDBG: using pip for a standard installation or installing from source for development purposes.

### Method 1: Using pip (Recommended)

The simplest way to install the MCP Server for WinDBG is using pip:

```bash
pip install mcp-server-windbg
```

This installs the package and all required dependencies.

### Method 2: Installing from Source

For development or to access the latest features, install from source:

1. Clone the repository:
```bash
git clone https://github.com/svnscha/mcp-windbg.git
cd mcp-windbg
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
.\.venv\Scripts\activate
```

3. Install the package in development mode:
```bash
pip install -e .
```

4. (Optional) Install test dependencies:
```bash
pip install -e ".[test]"
```

```mermaid
flowchart TD
    A["Choose Installation Method"] -->|Standard| B["pip install mcp-server-windbg"]
    A -->|Development| C["Clone Repository"]
    C --> D["Create Virtual Environment"]
    D --> E["Install in Development Mode"]
    E --> F["Install Test Dependencies (Optional)"]
    B --> G["MCP Server Installed"]
    F --> G
```

Sources: [README.md:54-80](). [pyproject.toml:1-33]().

## Installing Debugging Tools for Windows

The MCP Server requires the Windows SDK's Debugging Tools component, which includes the Command-Line Debugger (CDB) used for crash dump analysis.

1. Download the Windows SDK from the [Microsoft Developer website](https://developer.microsoft.com/en-us/windows/downloads/windows-sdk/)
2. Run the installer and select at minimum the "Debugging Tools for Windows" component
3. Complete the installation

```mermaid
flowchart TD
    A["Download Windows SDK Installer"] --> B["Run SDK Installer"]
    B --> C["Select 'Debugging Tools for Windows'"]
    C --> D["Complete Installation"]
    D --> E["CDB.exe Available for MCP Server"]
```

Sources: [README.md:45-47]().

## Setting Up Symbol Server

For effective crash dump analysis, you need to configure the symbol path:

1. The recommended public symbol server configuration is:
```
SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols
```

2. You can specify the symbol path in three ways:
   - Using the `--symbols-path` command-line parameter
   - Setting the `_NT_SYMBOL_PATH` environment variable
   - Including it in your VS Code MCP configuration (see VS Code Integration below)

Sources: [README.md:183-191]().

## VS Code Integration

To integrate the MCP Server with Visual Studio Code:

1. Create a `.vscode/mcp.json` file in your workspace with the following configuration:

```json
{
    "servers": {
        "mcp_server_windbg": {
            "type": "stdio",
            "command": "${workspaceFolder}/.venv/Scripts/python",
            "args": [
                "-m",
                "mcp_server_windbg"
            ],
            "env": {
                "_NT_SYMBOL_PATH": "SRV*C:\\Symbols*https://msdl.microsoft.com/download/symbols"
            }
        },
    }
}
```

2. Ensure GitHub Copilot with Model Context Protocol in Chat feature is enabled
3. The MCP server will appear in Copilot's available tools

```mermaid
graph TD
    subgraph "Installation Components"
        PythonInst["Python 3.10+"]
        MCPServer["MCP Server\nfor WinDBG"]
        CDB["Debugging Tools\n(CDB.exe)"]
        Symbols["Symbol Server"]
    end

    subgraph "VS Code Environment"
        VSCode["VS Code"]
        Copilot["GitHub Copilot"]
        MCPJson["mcp.json Config"]
        MCPFeat["MCP in Chat Feature"]
    end

    PythonInst --> MCPServer
    MCPServer --> VSCode
    CDB --> MCPServer
    Symbols --> MCPServer
    MCPJson --> VSCode
    MCPFeat --> Copilot
    Copilot --> VSCode

    CrashDump["Windows Crash Dump (.dmp)"] --> MCPServer
```

Sources: [README.md:84-106](). [README.md:145-152]().

## Verifying Installation

To verify that your installation is working correctly:

1. Start the MCP Server manually:
```bash
python -m mcp_server_windbg --verbose
```

2. The server should start without errors and display its loading progress
3. Test VS Code integration by opening Copilot and checking if the WinDBG tools are available

Sources: [README.md:116-130]().

## Command Line Options

When starting the MCP Server manually, you can use these command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| `--cdb-path CDB_PATH` | Custom path to cdb.exe | Searches in standard locations |
| `--symbols-path SYMBOLS_PATH` | Custom symbols path | Uses `_NT_SYMBOL_PATH` environment variable |
| `--timeout TIMEOUT` | Command timeout in seconds | 30 |
| `--verbose` | Enable verbose output | Disabled |

Example:
```bash
python -m mcp_server_windbg --cdb-path "C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe" --symbols-path "SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols" --timeout 60 --verbose
```

Sources: [README.md:127-137]().

## Troubleshooting

### CDB Not Found

If you encounter a "CDB executable not found" error:

1. Ensure WinDBG/CDB is installed via the Windows SDK
2. Verify that the CDB executable is in your system PATH
3. Alternatively, specify the path explicitly using the `--cdb-path` option

### Symbol Path Issues

If symbols aren't loading properly:

1. Check your internet connection (required to download symbols)
2. Verify the symbol path is correctly configured
3. Ensure you have sufficient disk space for symbol storage

### Python Environment Issues

If you encounter Python-related errors:

1. Confirm you're using Python 3.10 or higher
2. Make sure all dependencies are installed correctly
3. In a virtual environment, ensure it's correctly activated

Sources: [README.md:174-191]().

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/mcp.json](.vscode/mcp.json)
- [README.md](README.md)
- [src/mcp_server_windbg/__init__.py](src/mcp_server_windbg/__init__.py)

</details>



This page provides a comprehensive guide to configuring the MCP Server for WinDBG. It covers all available configuration options, including command-line parameters, environment variables, and VS Code integration settings. For installation instructions, see [Installation](#2.1), and for VS Code-specific integration details, see [VS Code Integration](#2.3).

## Configuration Options Overview

The MCP Server for WinDBG can be configured through several methods:

1. Command-line arguments
2. Environment variables
3. VS Code integration settings (via mcp.json)

These configuration options control how the server locates and interacts with the CDB debugger, manages symbol paths, and handles timeouts.

```mermaid
flowchart TB
    subgraph "Configuration Methods"
        CLI["Command Line Arguments"]
        ENV["Environment Variables"]
        VS["VS Code Integration"]
    end

    subgraph "Configuration Settings"
        CDB["CDB Path"]
        SYM["Symbol Path"]
        TIME["Command Timeout"]
        VERB["Verbose Mode"]
    end

    CLI --> CDB
    CLI --> SYM
    CLI --> TIME
    CLI --> VERB
    
    ENV --> SYM
    
    VS --> CDB
    VS --> SYM
    VS --> TIME
    VS --> VERB
```

Sources: [src/mcp_server_windbg/__init__.py:8-14](). [README.md:126-137]()

## Command Line Configuration

When running the MCP server directly, you can configure it using command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--cdb-path` | Custom path to cdb.exe | Auto-detected from registry |
| `--symbols-path` | Custom symbols path | None (uses `_NT_SYMBOL_PATH` if set) |
| `--timeout` | Command timeout in seconds | 30 |
| `--verbose` | Enable verbose output | False |

Example usage:

```
python -m mcp_server_windbg --cdb-path "C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe" --symbols-path "SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols" --timeout 60 --verbose
```

The command-line arguments are processed in the main function, which then passes them to the serve function:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main() Function"
    participant ArgParser as "ArgumentParser"
    participant Serve as "serve() Function"
    
    User->>Main: Run with arguments
    Main->>ArgParser: Create parser
    ArgParser->>ArgParser: Add arguments
    Main->>ArgParser: Parse arguments
    ArgParser-->>Main: Return parsed args
    Main->>Serve: Call with configuration
    Note over Serve: Start MCP server with configuration
```

Sources: [src/mcp_server_windbg/__init__.py:3-22](). [README.md:126-137]()

## VS Code Integration Configuration

For VS Code integration, configuration is specified in a `.vscode/mcp.json` file:

```json
{
    "servers": {
        "mcp_server_windbg": {
            "type": "stdio",
            "command": "${workspaceFolder}/.venv/Scripts/python",
            "args": [
                "-m",
                "mcp_server_windbg"
            ],
            "env": {
                "_NT_SYMBOL_PATH": "SRV*C:\\Symbols*https://msdl.microsoft.com/download/symbols"
            }
        },
    }
}
```

You can customize this configuration by adding additional command-line arguments to the `args` array:

```mermaid
graph TD
    subgraph "VS Code MCP Configuration"
        MCP[".vscode/mcp.json"]
        CMD["command: Python interpreter path"]
        ARGS["args: Command arguments"]
        ENV["env: Environment variables"]
    end
    
    MCP --> CMD
    MCP --> ARGS
    MCP --> ENV
    
    ARGS --> MOD["Module: mcp_server_windbg"]
    ARGS --> OPT["Optional arguments:
    --cdb-path
    --symbols-path
    --timeout
    --verbose"]
    
    ENV --> SYM_ENV["_NT_SYMBOL_PATH"]
```

Sources: [.vscode/mcp.json:1-15](). [README.md:88-106](), [README.md:140-143]()

## Symbol Path Configuration

Proper symbol configuration is crucial for effective crash dump analysis. The MCP server supports Microsoft's symbol server format.

### Symbol Path Format

The standard format for symbol paths is:
```
SRV*local_cache_path*symbol_server_url
```

Example:
```
SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols
```

### Configuration Methods

You can configure symbol paths through:

1. Environment variable `_NT_SYMBOL_PATH`
2. Command-line argument `--symbols-path`
3. VS Code configuration in mcp.json (env section)

```mermaid
flowchart TD
    subgraph "Symbol Path Configuration"
        ENV_VAR["Environment Variable:
        _NT_SYMBOL_PATH"]
        
        CLI_ARG["Command Line:
        --symbols-path"]
        
        VS_CONFIG["VS Code:
        env._NT_SYMBOL_PATH in mcp.json"]
    end
    
    subgraph "Symbol Path Components"
        CACHE["Local Cache Directory
        (e.g., C:\\Symbols)"]
        
        SERVER["Symbol Server URL
        (e.g., https://msdl.microsoft.com/download/symbols)"]
        
        FORMAT["Format: SRV*local_cache*server_url"]
    end
    
    ENV_VAR --> FORMAT
    CLI_ARG --> FORMAT
    VS_CONFIG --> FORMAT
    
    FORMAT --> CACHE
    FORMAT --> SERVER
```

Sources: [README.md:181-191](). [.vscode/mcp.json:10-12]()

## Timeout Configuration

The timeout setting controls how long the server will wait for a response from CDB before considering the command failed:

| Setting | Default | Description |
|---------|---------|-------------|
| `--timeout` | 30 seconds | Maximum time to wait for a CDB command to complete |

For complex crash dumps or expensive commands, increasing this value may be necessary.

Sources: [src/mcp_server_windbg/__init__.py:13](). [README.md:135]()

## CDB Path Configuration

By default, the MCP server attempts to locate CDB.exe automatically from the Windows registry. If CDB is not found or you want to use a specific version, you can specify the path explicitly:

### Auto-detection

The server looks for CDB in the Windows Debugging Tools installation, typically found at:
```
C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe
```

### Manual Configuration

To specify a custom CDB path:

1. Command line: `--cdb-path "C:\path\to\cdb.exe"`
2. VS Code mcp.json: Add `"--cdb-path", "C:\path\to\cdb.exe"` to the args array

Sources: [README.md:175-179](), [README.md:142]()

## Common Configuration Scenarios

### Basic Default Configuration

For basic usage with automatically detected CDB and system symbol path:

```
python -m mcp_server_windbg
```

### Custom Debugging Environment

For a custom debugging environment with specific CDB version and local symbols:

```
python -m mcp_server_windbg --cdb-path "D:\DebugTools\cdb.exe" --symbols-path "C:\LocalSymbols" --timeout 60
```

### Enterprise Symbol Server

For enterprise environments with private symbol servers:

```
python -m mcp_server_windbg --symbols-path "SRV*C:\Symbols*https://symbols.mycompany.com/symbols;SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols"
```

### VS Code Global Configuration

To configure the MCP server globally in VS Code (rather than per-workspace):

1. Open User Settings (JSON) in VS Code
2. Add an "mcp" section with your configuration
3. This configuration will apply to all workspaces

```mermaid
graph TD
    subgraph "Configuration Flow"
        CMD["MCP Server Initialization"]
        OPTIONS["Configuration Options Processing"]
        CDB_LOCATE["CDB Executable Location"]
        SYMBOLS["Symbol Path Resolution"]
        SESSION["CDB Session Creation"]
    end
    
    CMD --> OPTIONS
    OPTIONS --> CDB_LOCATE
    OPTIONS --> SYMBOLS
    CDB_LOCATE --> SESSION
    SYMBOLS --> SESSION
    
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        ENV["Environment Variables"]
        VS["VS Code settings"]
        REG["Windows Registry (for CDB path)"]
    end
    
    CLI --> OPTIONS
    ENV --> OPTIONS
    VS --> OPTIONS
    REG --> CDB_LOCATE
```

Sources: [README.md:88-106](), [README.md:133-137]()

## Troubleshooting Configuration Issues

### CDB Not Found

If you encounter "CDB executable not found" errors:

1. Ensure Debugging Tools for Windows is installed (part of Windows SDK)
2. Verify CDB is in your system PATH, or
3. Explicitly specify the path with `--cdb-path`

### Symbol Path Issues

If symbol resolution fails:

1. Check your symbol path format (`SRV*cache*url`)
2. Ensure local cache directory exists and is writable
3. Verify connectivity to symbol servers
4. Try using verbose mode (`--verbose`) to see symbol loading details

Sources: [README.md:173-186]()

## Configuration Best Practices

1. **Local Symbol Cache**: Always configure a local symbol cache to improve performance
2. **Appropriate Timeouts**: Set timeouts based on dump size and command complexity
3. **VS Code Integration**: For frequent use, configure VS Code integration with appropriate settings
4. **Verbose Mode**: Enable verbose mode when troubleshooting configuration issues

Sources: [README.md:86-106](), [README.md:133-137]()

---

# Page: VS Code Integration

# VS Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/mcp.json](.vscode/mcp.json)
- [README.md](README.md)
- [images/vscode-integration.png](images/vscode-integration.png)

</details>



This page provides instructions for setting up and using the MCP server for WinDBG within Visual Studio Code, including integration with GitHub Copilot. The setup process enables you to analyze Windows crash dumps using natural language queries through VS Code's interface.

For information about installing the MCP server itself, see [Installation](#2.1). For configuration details of the MCP server, see [Configuration](#2.2).

## Integration Architecture

The following diagram illustrates how VS Code integrates with the MCP server for WinDBG:

```mermaid
flowchart LR
    subgraph "VS Code"
        User["User Interface"]
        Copilot["GitHub Copilot"]
        MCPConfig["MCP Configuration\n(.vscode/mcp.json)"]
    end
    
    subgraph "MCP Server"
        Server["mcp_server_windbg"]
        Tools["MCP Tools\n- open_windbg_dump\n- run_windbg_cmd\n- list_windbg_dumps\n- close_windbg_dump"]
    end
    
    subgraph "Debugging Environment"
        CDB["CDB.exe"]
        Dumps["Crash Dumps"]
        Symbols["Symbol Server"]
    end
    
    User -->|"Natural language query"| Copilot
    Copilot -->|"Tool invocation"| Server
    MCPConfig -->|"Launches"| Server
    Server -->|"Manages"| Tools
    Tools -->|"Commands"| CDB
    CDB -->|"Analyzes"| Dumps
    CDB -->|"Resolves"| Symbols
    CDB -->|"Output"| Server
    Server -->|"Results"| Copilot
    Copilot -->|"Natural language response"| User
```

Sources: [README.md:84-113]()

## Setup Process

### Prerequisites

Before setting up VS Code integration, ensure you have:

1. VS Code installed
2. GitHub Copilot extension installed and configured
3. Model Context Protocol in Chat feature enabled in Copilot
4. Python 3.10 or higher installed
5. MCP server for WinDBG installed (see [Installation](#2.1))

### Integration Steps

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Workspace as "Workspace"
    participant Copilot as "GitHub Copilot"
    
    User->>VSCode: Install VS Code
    User->>VSCode: Install GitHub Copilot extension
    User->>Workspace: Create .vscode folder
    User->>Workspace: Create mcp.json configuration
    User->>Copilot: Enable MCP in Chat feature
    User->>VSCode: Restart VS Code
    VSCode->>Copilot: Loads MCP configuration
    Copilot-->>User: MCP tools available in Copilot interface
```

Sources: [README.md:84-113](), [.vscode/mcp.json:1-15]()

## Configuration Setup

To integrate the MCP server with VS Code, you need to create an MCP configuration file:

1. Create a `.vscode` folder in your workspace if it doesn't already exist
2. Create a file named `mcp.json` in the `.vscode` folder
3. Add the following configuration to the file:

```json
{
    "servers": {
        "mcp_server_windbg": {
            "type": "stdio",
            "command": "${workspaceFolder}/.venv/Scripts/python",
            "args": [
                "-m",
                "mcp_server_windbg"
            ],
            "env": {
                "_NT_SYMBOL_PATH": "SRV*C:\\Symbols*https://msdl.microsoft.com/download/symbols"
            }
        }
    }
}
```

This configuration:
- Specifies a server named `mcp_server_windbg`
- Uses stdio for communication
- Runs the MCP server module using Python
- Sets up the Windows symbol path environment variable

Sources: [README.md:86-106](), [.vscode/mcp.json:1-15]()

### Configuration Options

You can customize the configuration with additional options:

| Option | Description | Example |
|--------|-------------|---------|
| `command` | Path to the Python interpreter | `"${workspaceFolder}/.venv/Scripts/python"` |
| `args` | Additional arguments to pass to the server | `["--cdb-path", "C:\\path\\to\\cdb.exe"]` |
| `env` | Environment variables for the server | `{"_NT_SYMBOL_PATH": "SRV*C:\\Symbols*https://msdl.microsoft.com/download/symbols"}` |

Sources: [README.md:138-143]()

### Global vs. Workspace Configuration

You can set up the MCP server configuration in two ways:

1. **Workspace Configuration**: Add the `mcp.json` file to the `.vscode` folder in your workspace (as shown above)
2. **Global Configuration**: Edit your VS Code user settings to enable the MCP server globally

The workspace configuration is recommended for project-specific settings, while the global configuration is useful if you want to use the MCP server across multiple projects.

Sources: [README.md:108]()

## GitHub Copilot Integration

Once the MCP server is configured in VS Code:

1. Open VS Code
2. Ensure GitHub Copilot is installed and signed in
3. Open VS Code settings and search for "Copilot MCP"
4. Enable the "Model Context Protocol in Chat" feature
5. Open or create a Copilot chat
6. The MCP server tools will be available to Copilot for crash dump analysis

```mermaid
graph TD
    subgraph "Setup Phase"
        A["Enable MCP in\nCopilot Settings"]
        B["Configure MCP Server\nin .vscode/mcp.json"]
        C["Restart VS Code"]
    end
    
    subgraph "Usage Phase"
        D["Open Copilot Chat"]
        E["Ask Natural Language\nQuestion about Crash Dump"]
        F["Copilot Invokes MCP Tool"]
        G["View Analysis Results"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:146-153]()

### Available Tools

Through the VS Code integration, you can access these MCP tools:

| Tool | Purpose |
|------|---------|
| `open_windbg_dump` | Analyze a Windows crash dump file using common WinDBG commands |
| `run_windbg_cmd` | Execute a specific WinDBG command on the loaded crash dump |
| `list_windbg_dumps` | List Windows crash dump (.dmp) files in the specified directory |
| `close_windbg_dump` | Unload a crash dump and release resources |

For more details about each tool, see [Available MCP Tools](#3.1).

Sources: [README.md:154-161]()

## Example Workflow

Here's how a typical workflow looks when using the VS Code integration:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Copilot as "GitHub Copilot"
    participant MCP as "MCP Server"
    participant CDB as "CDB.exe"
    
    User->>Copilot: "Help me analyze this crash dump"
    Copilot->>MCP: Invokes list_windbg_dumps
    MCP-->>Copilot: Returns list of dump files
    Copilot-->>User: Shows available dump files
    
    User->>Copilot: "Open the crash from yesterday"
    Copilot->>MCP: Invokes open_windbg_dump
    MCP->>CDB: Initializes CDB with dump file
    CDB-->>MCP: Returns initial analysis
    MCP-->>Copilot: Returns formatted analysis
    Copilot-->>User: Provides analysis overview
    
    User->>Copilot: "Show me the call stack that led to the crash"
    Copilot->>MCP: Invokes run_windbg_cmd with "k"
    MCP->>CDB: Executes "k" command
    CDB-->>MCP: Returns call stack
    MCP-->>Copilot: Returns formatted call stack
    Copilot-->>User: Explains call stack and potential issues
    
    User->>Copilot: "I'm done analyzing this dump"
    Copilot->>MCP: Invokes close_windbg_dump
    MCP->>CDB: Terminates CDB process
    MCP-->>Copilot: Confirms dump closed
    Copilot-->>User: "Analysis session completed"
```

Sources: [README.md:19-30](), [README.md:154-161]()

## Visual Confirmation

When properly configured, the Copilot interface in VS Code will show the WinDBG tools available in its list of tools, as shown in the repository's documentation.

Sources: [README.md:111-113]()

## Troubleshooting

If you encounter issues with the VS Code integration, check the following:

### MCP Server Not Starting

- Ensure the path to Python in `mcp.json` is correct
- Verify that the MCP server is installed correctly
- Check VS Code's output panel for error messages

### Tools Not Appearing in Copilot

- Confirm that the "Model Context Protocol in Chat" feature is enabled in Copilot settings
- Restart VS Code after changing settings
- Check that the MCP server is properly configured in `mcp.json`

### CDB Issues

- Ensure CDB is installed and in your PATH, or specify its path in the configuration
- Set up the symbol path correctly in the environment variables
- Check for detailed error messages in VS Code's output panel

For more general troubleshooting related to CDB, see [Configuration](#2.2).

Sources: [README.md:171-192]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



This guide provides comprehensive instructions for using the MCP Server for WinDBG Crash Analysis. It covers the available tools, how to analyze crash dumps, and common debugging commands. For installation instructions, see [Installation](#2.1), and for configuration details, see [Configuration](#2.2).

## Overview of MCP Tools

The MCP server exposes four primary tools that enable AI assistants to interact with WinDBG/CDB for crash dump analysis:

```mermaid
flowchart TD
    User["User request"] --> AI["AI Assistant"]
    AI --> Tools

    subgraph "MCP Server Tools"
        Tools --> open["open_windbg_dump"]
        Tools --> run["run_windbg_cmd"]
        Tools --> list["list_windbg_dumps"]
        Tools --> close["close_windbg_dump"]
    end

    open --> CDBSession["CDBSession"]
    run --> CDBSession
    close --> CDBSession

    CDBSession --> CDB["CDB.exe"]
    CDB --> DumpFile["Crash Dump File"]
    
    list --> Registry["Windows Registry"]
    Registry --> DumpPath["Default Dump Path"]
```

Sources: [src/mcp_server_windbg/server.py:156-191]()

### Tool Descriptions

| Tool Name | Description | Primary Use Case |
|-----------|-------------|------------------|
| `open_windbg_dump` | Analyzes a crash dump file using common WinDBG commands | Initial analysis of a crash dump |
| `run_windbg_cmd` | Executes a specific WinDBG command on a loaded dump | Detailed investigation of specific aspects |
| `list_windbg_dumps` | Lists available crash dump files | Finding dumps to analyze |
| `close_windbg_dump` | Unloads a crash dump and releases resources | Cleanup after analysis |

Sources: [src/mcp_server_windbg/server.py:159-191]()

## Working with Crash Dumps

### Typical Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant AI as "AI Assistant"
    participant MCP as "MCP Server"
    participant CDB as "CDB.exe"
    
    User->>AI: Request crash analysis
    AI->>MCP: list_windbg_dumps()
    MCP-->>AI: Available dump files
    AI-->>User: Present dump files
    
    User->>AI: Select dump to analyze
    AI->>MCP: open_windbg_dump(dump_path)
    MCP->>CDB: Initialize with dump file
    CDB-->>MCP: Analysis results
    MCP-->>AI: Formatted analysis
    AI-->>User: Explanation of crash
    
    User->>AI: Request specific information
    AI->>MCP: run_windbg_cmd(dump_path, command)
    MCP->>CDB: Execute specific command
    CDB-->>MCP: Command output
    MCP-->>AI: Formatted output
    AI-->>User: Interpreted results
    
    User->>AI: Finish analysis
    AI->>MCP: close_windbg_dump(dump_path)
    MCP->>CDB: Terminate session
    MCP-->>AI: Confirmation
    AI-->>User: Session closed
```

Sources: [src/mcp_server_windbg/server.py:194-347]()

### Finding Crash Dumps

The `list_windbg_dumps` tool helps you locate crash dump files on your system:

```
AI: I'll help you analyze a crash dump. Let me first find available dump files.
```

This tool will:
1. Check the Windows registry for the configured dump location
2. If no directory is specified, use the default Windows crash dump location
3. List all .dmp files with their sizes

Parameter options:
- `directory_path`: (Optional) Custom path to search for dumps
- `recursive`: (Optional) Whether to search subdirectories (default: false)

Sources: [src/mcp_server_windbg/server.py:286-332]()

### Opening and Analyzing Dumps

The `open_windbg_dump` tool is the primary entry point for crash analysis:

```
AI: I'll analyze the crash dump at C:\path\to\crash.dmp
```

This will:
1. Create or retrieve a CDBSession for the specified dump
2. Execute common analysis commands (`.lastevent`, `!analyze -v`)
3. Optionally include stack traces, loaded modules, and thread information

Parameter options:
- `dump_path`: Path to the crash dump file (required)
- `include_stack_trace`: Whether to include stack traces (default: false)
- `include_modules`: Whether to include loaded module information (default: false)
- `include_threads`: Whether to include thread information (default: false)

Sources: [src/mcp_server_windbg/server.py:196-259](), [README.md:156-161]()

### Running Specific Commands

The `run_windbg_cmd` tool allows execution of any WinDBG command:

```
AI: Let me run the !analyze -v command to get detailed crash information
```

This will:
1. Use an existing session or create a new one
2. Execute the specified command
3. Return the formatted output

Parameter options:
- `dump_path`: Path to the crash dump file (required)
- `command`: WinDBG command to execute (required)

Sources: [src/mcp_server_windbg/server.py:260-270]()

### Closing a Dump Session

When finished with analysis, use the `close_windbg_dump` tool to release resources:

```
AI: I'll close the dump file now that we've completed our analysis
```

This will:
1. Shutdown the CDB process
2. Remove the session from active sessions

Parameter options:
- `dump_path`: Path to the crash dump file to close (required)

Sources: [src/mcp_server_windbg/server.py:272-284]()

## Session Management

The MCP server maintains active sessions for efficiency:

```mermaid
flowchart TD
    subgraph "Session Management"
        Request["Tool Request"] --> CheckSession["Check if session exists"]
        CheckSession --> ExistingSession["Use existing session"]
        CheckSession --> CreateSession["Create new session"]
        
        CreateSession --> AddToActive["Add to active_sessions"]
        ExistingSession --> ReuseCDB["Reuse CDB process"]
        AddToActive --> ReuseCDB
        
        ReuseCDB --> ExecuteCommand["Execute command"]
        
        subgraph "CDBSession Lifecycle"
            Create["__init__()"] --> StartProcess["Start CDB process"]
            StartProcess --> InitializeReaderThread["Initialize reader thread"]
            InitializeReaderThread --> SessionReady["Session ready"]
            
            SessionReady --> SendCommand["send_command()"]
            SendCommand --> WaitForPrompt["_wait_for_prompt()"]
            
            CloseRequest["close_windbg_dump()"] --> Shutdown["shutdown()"]
            Shutdown --> TerminateProcess["Terminate CDB process"]
            TerminateProcess --> RemoveFromActive["Remove from active_sessions"]
        end
    end
```

Sources: [src/mcp_server_windbg/server.py:22-118]()

Benefits of this approach:
- Faster execution of subsequent commands on the same dump
- Maintains state between commands
- Reduces overhead of repeatedly loading the dump

The server automatically cleans up all sessions when exiting using the `cleanup_sessions` function registered with `atexit`.

Sources: [src/mcp_server_windbg/server.py:353-365]()

## Common Debugging Commands

The following are useful WinDBG commands you can execute through the `run_windbg_cmd` tool:

### Basic Analysis Commands

| Command | Description | Example Use Case |
|---------|-------------|-----------------|
| `.lastevent` | Shows information about the last event | Understand what triggered the crash |
| `!analyze -v` | Performs detailed crash analysis | Get comprehensive information about the crash |
| `kb` | Display stack backtrace | View the call stack at time of crash |
| `kbn` | Stack trace with function arguments | See parameters passed to functions |
| `lm` | List loaded modules | Identify which DLLs/modules are loaded |
| `~` | List threads | See all threads in the process |
| `!thread` | Detailed thread information | Analyze thread state |

### Memory Analysis Commands

| Command | Description | Example Use Case |
|---------|-------------|-----------------|
| `!heap -s` | Summarize heap usage | Overview of heap allocations |
| `!heap -p -a <address>` | Analyze heap block | Investigate potential heap corruption |
| `db`, `dw`, `dd`, `dq` | Dump memory bytes/words/dwords/qwords | Examine memory contents |
| `!address <address>` | Show memory region details | Analyze memory region properties |
| `!peb` | Display Process Environment Block | Examine process environment variables |

### Advanced Analysis Commands

| Command | Description | Example Use Case |
|---------|-------------|-----------------|
| `.ecxr` | Display exception context record | Examine CPU state at exception |
| `!uniqstack` | Show unique call stacks | Find patterns across threads |
| `!runaway` | Show thread CPU times | Identify CPU usage by threads |
| `dx` | Debug data model expression evaluator | Examine complex data structures |
| `!stacks` | Scan stacks for specific pattern | Search for values across all threads |

Sources: [README.md:21-30]()

## Usage Examples

### Example 1: Basic Crash Analysis Workflow

1. **List available crash dumps**:
   ```
   AI: Let me find crash dumps on your system
   (Uses list_windbg_dumps)
   ```

2. **Open and analyze a dump**:
   ```
   AI: I'll analyze the crash.dmp file
   (Uses open_windbg_dump with dump_path="C:\path\to\crash.dmp")
   ```

3. **Run additional commands for more details**:
   ```
   AI: Let me check the state of all threads at the time of crash
   (Uses run_windbg_cmd with command="~" to list threads)
   
   AI: Let me examine the specific thread that caused the exception
   (Uses run_windbg_cmd with command="!thread <thread_id>")
   ```

4. **Close the session when done**:
   ```
   AI: I've completed the analysis, I'll close the dump file
   (Uses close_windbg_dump)
   ```

### Example 2: Natural Language Interaction

```
User: "This application is crashing with an access violation. Can you help me understand why?"

AI: "I'll help you analyze the crash. Let me find available crash dumps first."
(Uses list_windbg_dumps)

AI: "I found several crash dumps. Let's analyze the most recent one."
(Uses open_windbg_dump)

AI: "The crash is an access violation in module xyz.dll. Let me get more details about the exception."
(Uses run_windbg_cmd with command=".ecxr" followed by "kb")

AI: "I can see the issue. The application is trying to access memory at address 0x00000000, which is a null pointer dereference in function XyzFunction(). This typically happens when a pointer isn't initialized properly before use."
```

Sources: [README.md:21-30](), [src/mcp_server_windbg/server.py:194-347]()

## Best Practices

### Symbol Path Configuration

For effective debugging, ensure your symbol path is correctly configured:
- Set `_NT_SYMBOL_PATH` environment variable 
- Use Microsoft's symbol server: `SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols`

Sources: [README.md:181-191]()

### Resource Management

- Close dump sessions when no longer needed to free up resources
- Be aware that large crash dumps can consume significant memory
- For performance, minimize the number of simultaneously open dumps

### Command Execution

- Start with basic analysis commands before diving into specifics
- Use `!analyze -v` as your first detailed analysis command
- When investigating thread issues, first use `~` to list threads before examining specific ones
- For memory corruption, examine memory around the faulting address

Sources: [README.md:21-30]()

### Error Handling

If you encounter issues:
- Ensure WinDBG/CDB is properly installed
- Verify the dump file path is correct and accessible
- Check that symbols can be resolved (symbol path configuration)
- If a command times out, try splitting complex commands into simpler ones

Sources: [README.md:171-191]()

## Related Pages

For more detailed information on specific topics, refer to:
- [Available MCP Tools](#3.1) - Detailed documentation on each tool
- [Working with Crash Dumps](#3.2) - Specific guide on crash dump operations
- [Common Debugging Commands](#3.3) - Expanded reference of useful WinDBG commands

---

# Page: Available MCP Tools

# Available MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



This page documents the Model Context Protocol (MCP) tools provided by the MCP Server for WinDBG, detailing their purpose, parameters, and usage patterns. These tools allow large language models (LLMs) to interact with Windows crash dumps through WinDBG/CDB. For more information about the overall architecture of the system, see [Architecture and Design](#1.1).

## Tool Overview

The MCP Server for WinDBG exposes four primary tools that enable AI-assisted analysis of Windows crash dumps:

| Tool Name | Purpose | Primary Function |
|-----------|---------|------------------|
| `open_windbg_dump` | Opens a crash dump file and runs initial analysis | Loads dump and executes common analysis commands |
| `run_windbg_cmd` | Executes arbitrary WinDBG commands | Sends commands to an active CDB session |
| `list_windbg_dumps` | Discovers available crash dump files | Searches specified directory for .dmp files |
| `close_windbg_dump` | Releases resources for a crash dump | Terminates CDB session for specified dump |

Sources: [src/mcp_server_windbg/server.py:156-191](), [README.md:154-161]()

## Tool Workflow

The following diagram illustrates the typical workflow and relationship between the available MCP tools:

```mermaid
flowchart TB
    subgraph "MCP Tools"
        list["list_windbg_dumps
        Find available crash dumps"]
        open["open_windbg_dump
        Load and analyze dump"]
        run["run_windbg_cmd
        Execute specific commands"]
        close["close_windbg_dump
        Clean up resources"]
    end

    User([User/LLM]) -->|"1. Discover dumps"| list
    list -->|"2. Select dump"| open
    open -->|"3. Analyze further"| run
    run -->|"4. Finish analysis"| close

    subgraph "Internal Components"
        session["CDBSession"]
        cdb["CDB.exe Process"]
        dmp["Crash Dump File"]
    end

    open -.->|"Creates/uses"| session
    run -.->|"Uses existing"| session
    close -.->|"Terminates"| session
    session -.->|"Controls"| cdb
    cdb -.->|"Analyzes"| dmp

    classDef tool fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class list,open,run,close tool;
```

Sources: [src/mcp_server_windbg/server.py:76-118](), [src/mcp_server_windbg/server.py:194-337]()

## Detailed Tool Documentation

### 1. open_windbg_dump

This tool opens a Windows crash dump file and performs initial analysis using common WinDBG commands.

#### Parameters:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `dump_path` | string | Path to the Windows crash dump file | Yes |
| `include_stack_trace` | boolean | Whether to include stack traces in the analysis | Yes |
| `include_modules` | boolean | Whether to include loaded module information | Yes |
| `include_threads` | boolean | Whether to include thread information | Yes |

#### Behavior:

1. Creates or reuses a `CDBSession` for the specified dump file
2. Executes `.lastevent` to get crash information
3. Runs `!analyze -v` for detailed crash analysis
4. Optionally runs additional commands based on parameters:
   - `kb` for stack trace (if `include_stack_trace` is true)
   - `lm` for loaded modules (if `include_modules` is true)
   - `~` for threads info (if `include_threads` is true)
5. Returns the formatted results as text

If no `dump_path` is provided, it attempts to find crash dumps in the default Windows crash dump location.

Sources: [src/mcp_server_windbg/server.py:196-259](), [src/mcp_server_windbg/server.py:45-49]()

### 2. run_windbg_cmd

This tool executes a specific WinDBG command on an already loaded crash dump.

#### Parameters:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `dump_path` | string | Path to the Windows crash dump file | Yes |
| `command` | string | WinDBG command to execute | Yes |

#### Behavior:

1. Gets or creates a `CDBSession` for the specified dump file
2. Executes the specified command via the session
3. Returns the command output formatted as text

This tool is essential for deep analysis as it allows executing any WinDBG command on the dump file.

Sources: [src/mcp_server_windbg/server.py:260-270](), [src/mcp_server_windbg/server.py:53-56]()

### 3. list_windbg_dumps

This tool discovers available Windows crash dump files in a specified directory.

#### Parameters:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `directory_path` | string | Directory to search for .dmp files (optional - uses registry default if not specified) | No |
| `recursive` | boolean | Whether to search subdirectories recursively | No (defaults to false) |

#### Behavior:

1. If no directory path is provided, attempts to find the default crash dump location from the Windows registry
2. Searches the specified directory (and optionally subdirectories) for `.dmp` files
3. Returns a formatted list of found crash dumps with their file sizes

This tool helps discover crash dumps that can be analyzed with other tools.

Sources: [src/mcp_server_windbg/server.py:286-332](), [src/mcp_server_windbg/server.py:64-73](), [src/mcp_server_windbg/server.py:24-43]()

### 4. close_windbg_dump

This tool unloads a crash dump and releases the associated resources.

#### Parameters:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `dump_path` | string | Path to the Windows crash dump file to unload | Yes |

#### Behavior:

1. Locates the active `CDBSession` for the specified dump file
2. Calls the session's `shutdown()` method to terminate the CDB process
3. Removes the session from the active sessions dictionary
4. Returns a success or failure message

This tool should be used when analysis is complete to free up system resources.

Sources: [src/mcp_server_windbg/server.py:272-284](), [src/mcp_server_windbg/server.py:59-62](), [src/mcp_server_windbg/server.py:106-118]()

## MCP Tool Implementation Details

The following diagram illustrates how the tools are implemented in the server code and their relationship to the underlying session management:

```mermaid
classDiagram
    class Server {
        +list_tools() Tool[]
        +call_tool(name, arguments) TextContent[]
    }
    
    class ActiveSessions {
        +Dict[str, CDBSession]
        +get_or_create_session()
        +unload_session()
    }
    
    class Tool {
        +name: string
        +description: string
        +inputSchema: dict
    }
    
    class ToolHandler {
        +open_windbg_dump()
        +run_windbg_cmd()
        +list_windbg_dumps()
        +close_windbg_dump()
    }
    
    class CDBSession {
        +send_command()
        +shutdown()
    }
    
    class InputModel {
        <<Pydantic>>
        +OpenWindbgDump
        +RunWindbgCmdParams
        +ListWindbgDumpsParams
        +CloseWindbgDumpParams
    }
    
    Server --> Tool : exposes
    Server --> ToolHandler : implements
    ToolHandler --> ActiveSessions : uses
    ToolHandler --> InputModel : validates
    ActiveSessions --> CDBSession : manages
```

Sources: [src/mcp_server_windbg/server.py:22](), [src/mcp_server_windbg/server.py:156-191](), [src/mcp_server_windbg/server.py:194-346]()

## Parameter Models

The MCP tools use Pydantic models to define and validate their input parameters. Below are the detailed parameter specifications for each tool:

### OpenWindbgDump Model

```python
class OpenWindbgDump(BaseModel):
    dump_path: str = Field(description="Path to the Windows crash dump file")
    include_stack_trace: bool = Field(description="Whether to include stack traces in the analysis")
    include_modules: bool = Field(description="Whether to include loaded module information")
    include_threads: bool = Field(description="Whether to include thread information")
```

### RunWindbgCmdParams Model

```python
class RunWindbgCmdParams(BaseModel):
    dump_path: str = Field(description="Path to the Windows crash dump file")
    command: str = Field(description="WinDBG command to execute")
```

### ListWindbgDumpsParams Model

```python
class ListWindbgDumpsParams(BaseModel):
    directory_path: Optional[str] = Field(
        default=None,
        description="Directory path to search for .dmp files. If not specified, will use the configured dump path from registry."
    )
    recursive: bool = Field(
        default=False,
        description="Whether to search recursively in subdirectories"
    )
```

### CloseWindbgDumpParams Model

```python
class CloseWindbgDumpParams(BaseModel):
    dump_path: str = Field(description="Path to the Windows crash dump file to unload")
```

Sources: [src/mcp_server_windbg/server.py:45-73]()

## Session Management

The MCP tools rely on a session management system to efficiently interact with the Windows Debugger. The following diagram illustrates how sessions are created, reused, and terminated:

```mermaid
stateDiagram-v2
    [*] --> NoSession: User starts analysis
    NoSession --> NewSession: open_windbg_dump with new dump_path
    NoSession --> ExistingSession: open_windbg_dump or run_windbg_cmd with known dump_path
    NewSession --> ExistingSession: Session stored in active_sessions
    ExistingSession --> ExistingSession: run_windbg_cmd
    ExistingSession --> NoSession: close_windbg_dump or error
    NewSession --> NoSession: Error in creation
    ExistingSession --> [*]: User finishes analysis
    NoSession --> [*]: User finishes without analysis

    state NewSession {
        [*] --> CreateProcess: Launch CDB.exe
        CreateProcess --> LoadDump: Load .dmp file
        LoadDump --> InitializeSymbols: Configure symbol path
        InitializeSymbols --> RunInitialCommands: Execute setup commands
        RunInitialCommands --> [*]: Return session
    }
```

Sources: [src/mcp_server_windbg/server.py:76-118](), [src/mcp_server_windbg/server.py:22]()

## Common Usage Patterns

### Typical Analysis Workflow

1. **Discover Available Dumps**: Use `list_windbg_dumps` to find crash dump files
2. **Initial Analysis**: Use `open_windbg_dump` with a specific dump path to load and perform basic analysis
3. **Detailed Investigation**: Use `run_windbg_cmd` multiple times to execute specific WinDBG commands based on findings
4. **Cleanup**: Use `close_windbg_dump` when analysis is complete to free resources

### Sample Interaction

Here's a simplified example of how an LLM might use these tools for crash analysis:

1. Call `list_windbg_dumps` to find available dumps
2. Call `open_windbg_dump` with `include_stack_trace=true` to open and analyze a specific dump
3. Review the initial analysis results
4. Call `run_windbg_cmd` with commands like `.ecxr` and `k` to examine the exception context
5. Call `run_windbg_cmd` with `!analyze -v` to get detailed analysis
6. Call `close_windbg_dump` when finished

For more information on specific WinDBG commands that can be used with these tools, see [Common Debugging Commands](#3.3).

Sources: [README.md:20-30](), [src/mcp_server_windbg/server.py:194-346]()

---

# Page: Working with Crash Dumps

# Working with Crash Dumps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)
- [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp](src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp)

</details>



This document provides a comprehensive guide for locating, opening, analyzing, and closing Windows crash dump (.dmp) files using the MCP server for WinDBG. It focuses on practical workflows for AI-assisted debugging of crash dumps through the tools exposed by the MCP server. For information about the available MCP tools themselves, see [Available MCP Tools](#3.1). For details about specific debugging commands, see [Common Debugging Commands](#3.3).

## 1. Understanding Crash Dumps in Windows

Windows creates crash dump files (with `.dmp` extension) when applications or the system crash. These files contain a snapshot of memory at the time of the crash, allowing post-mortem analysis of what went wrong.

```mermaid
flowchart LR
    App["Application"] -->|"Crash"| Windows["Windows Error Reporting"]
    Windows -->|"Writes"| DumpFile["Crash Dump (.dmp)"]
    DumpFile -->|"Analyzed by"| WinDBG["WinDBG/CDB"]
    WinDBG -->|"Accessed via"| MCP["MCP Server"]
    MCP -->|"Used by"| LLM["AI Assistant"]
```

Sources: [src/mcp_server_windbg/server.py:45-47](), [src/mcp_server_windbg/server.py:159-165]()

## 2. Locating Crash Dumps

Windows stores crash dumps in several standard locations. The MCP server provides tools to help you find these dumps.

### 2.1 Default Crash Dump Locations

Windows stores crash dumps in these common locations:

1. The path specified in the registry key `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\DumpFolder`
2. Default fallback: `%LOCALAPPDATA%\CrashDumps`

### 2.2 Using the list_windbg_dumps Tool

The `list_windbg_dumps` tool helps discover available crash dumps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MCP as "MCP Server"
    participant Registry as "Windows Registry"
    participant FS as "File System"
    
    User->>MCP: "Call list_windbg_dumps"
    
    alt No directory specified
        MCP->>Registry: "Query get_local_dumps_path()"
        Registry-->>MCP: "Return registry dump path"
    else Directory specified
        MCP->>MCP: "Use specified directory"
    end
    
    MCP->>FS: "Search for *.dmp files"
    FS-->>MCP: "Return matching files"
    MCP->>User: "Display list of dumps with sizes"
```

The tool accepts these parameters:
- `directory_path` (optional): Path to search for dumps
- `recursive` (optional): Whether to search subdirectories

If no directory is specified, the tool automatically checks the Windows registry for the configured dump location.

Example output:
```
Found 3 crash dump file(s) in C:\Users\Username\AppData\Local\CrashDumps:

1. C:\Users\Username\AppData\Local\CrashDumps\Program.exe.1234.dmp (84.7 MB)
2. C:\Users\Username\AppData\Local\CrashDumps\Program.exe.5678.dmp (92.3 MB)
3. C:\Users\Username\AppData\Local\CrashDumps\Service.exe.9012.dmp (127.8 MB)
```

Sources: [src/mcp_server_windbg/server.py:24-43](), [src/mcp_server_windbg/server.py:64-73](), [src/mcp_server_windbg/server.py:286-332]()

## 3. Opening and Analyzing Crash Dumps

### 3.1 Opening a Crash Dump

The `open_windbg_dump` tool is used to open and perform initial analysis on a crash dump:

```mermaid
flowchart TD
    Call["open_windbg_dump call"] --> CheckPath["Check dump_path validity"]
    
    CheckPath -->|"Path missing/empty"| FindLocal["get_local_dumps_path()"]
    FindLocal -->|"List available dumps"| UserPrompt["Prompt user to select dump"]
    
    CheckPath -->|"Valid path"| GetSession["get_or_create_session()"]
    GetSession -->|"Session exists"| UseExisting["Use existing CDBSession"]
    GetSession -->|"New session needed"| CreateNew["Create new CDBSession"]
    
    CreateNew --> RunCommands["Execute analysis commands"]
    UseExisting --> RunCommands
    
    RunCommands -->|"1"| LastEvent["Execute .lastevent"]
    RunCommands -->|"2"| Analyze["Execute !analyze -v"]
    RunCommands -->|"3"| OptionalCmds["Execute optional commands\n(based on parameters)"]
    
    LastEvent --> ReturnResults["Return formatted results"]
    Analyze --> ReturnResults
    OptionalCmds --> ReturnResults
```

The `open_windbg_dump` tool accepts these parameters:
- `dump_path`: Path to the Windows crash dump file (required)
- `include_stack_trace`: Whether to include stack traces (optional)
- `include_modules`: Whether to include loaded module information (optional)
- `include_threads`: Whether to include thread information (optional)

Behind the scenes, the tool:
1. Validates the dump path
2. Gets or creates a `CDBSession` for the dump
3. Runs standard analysis commands (`.lastevent`, `!analyze -v`)
4. Runs optional commands based on parameters
5. Returns the formatted results

Sources: [src/mcp_server_windbg/server.py:45-51](), [src/mcp_server_windbg/server.py:76-103](), [src/mcp_server_windbg/server.py:196-258]()

### 3.2 Session Management

The MCP server maintains a dictionary of active sessions to efficiently reuse existing sessions:

```mermaid
classDiagram
    class "active_sessions" {
        Dictionary~string, CDBSession~
    }
    
    class "CDBSession" {
        +send_command(command, timeout)
        +shutdown()
        -process: subprocess.Popen
        -output_lines: List[str]
        -reader_thread: Thread
    }
    
    "active_sessions" --> "CDBSession" : contains
    
    class "get_or_create_session()" {
        <<function>>
        dump_path
        cdb_path
        symbols_path
        timeout
        verbose
    }
    
    class "unload_session()" {
        <<function>>
        dump_path
    }
    
    "get_or_create_session()" --> "active_sessions" : manages
    "unload_session()" --> "active_sessions" : manages
```

When opening a crash dump, the system first checks if there's already an active session for that dump file. If found, it reuses the existing session; otherwise, it creates a new one. This approach:

1. Reduces resource usage
2. Improves performance for multiple commands on the same dump
3. Maintains debugger state between commands

Sources: [src/mcp_server_windbg/server.py:22](), [src/mcp_server_windbg/server.py:76-103](), [src/mcp_server_windbg/server.py:106-118]()

### 3.3 Running Custom Commands

For more detailed analysis, you can use the `run_windbg_cmd` tool to execute specific WinDBG commands against an open dump:

```
Command: !heap -s
Output:
```
```
_HEAP 000001badfe60000
      Segments            00000001
      Reserved  bytes     00100000
      Committed bytes     00004000
      VirtAllocBlocks     00000000
      VirtAlloc bytes     00000000
```

The `run_windbg_cmd` tool accepts these parameters:
- `dump_path`: Path to the Windows crash dump file
- `command`: WinDBG command to execute

Sources: [src/mcp_server_windbg/server.py:53-56](), [src/mcp_server_windbg/server.py:260-270]()

## 4. Closing Crash Dumps

When you're done analyzing a crash dump, it's important to close it to free up resources:

```mermaid
flowchart LR
    Call["close_windbg_dump call"] --> FindSession["Find session by dump_path"]
    
    FindSession -->|"Session found"| Shutdown["session.shutdown()"]
    Shutdown --> Remove["Remove from active_sessions"]
    Remove --> ReturnSuccess["Return success message"]
    
    FindSession -->|"Session not found"| ReturnNotFound["Return 'no active session' message"]
```

The `close_windbg_dump` tool accepts this parameter:
- `dump_path`: Path to the Windows crash dump file to unload

Resources are also automatically cleaned up when the MCP server exits through the `cleanup_sessions()` function registered with `atexit`.

Sources: [src/mcp_server_windbg/server.py:59-61](), [src/mcp_server_windbg/server.py:106-118](), [src/mcp_server_windbg/server.py:272-284](), [src/mcp_server_windbg/server.py:352-365]()

## 5. Complete Workflow Example

Here's an example of a typical workflow for working with crash dumps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant LLM as "AI Assistant"
    participant MCP as "MCP Server"
    participant CDB as "CDBSession"
    participant WinDBG as "WinDBG/CDB.exe"
    
    User->>LLM: "Help me find crash dumps"
    LLM->>MCP: "list_windbg_dumps"
    MCP-->>LLM: "List of available dumps"
    LLM-->>User: "Found these dumps: ..."
    
    User->>LLM: "Analyze crash dump #2"
    LLM->>MCP: "open_windbg_dump(dump_path=path2, include_stack_trace=true)"
    MCP->>CDB: "get_or_create_session()"
    CDB->>WinDBG: "Start CDB.exe process"
    CDB->>WinDBG: ".lastevent"
    CDB->>WinDBG: "!analyze -v"
    CDB->>WinDBG: "kb"
    WinDBG-->>CDB: "Command outputs"
    CDB-->>MCP: "Analysis results"
    MCP-->>LLM: "Formatted crash analysis"
    LLM-->>User: "The crash was caused by..."
    
    User->>LLM: "Check heap information"
    LLM->>MCP: "run_windbg_cmd(dump_path=path2, command='!heap -s')"
    MCP->>CDB: "send_command('!heap -s')"
    CDB->>WinDBG: "!heap -s"
    WinDBG-->>CDB: "Heap information"
    CDB-->>MCP: "Command output"
    MCP-->>LLM: "Heap analysis results"
    LLM-->>User: "Heap analysis shows..."
    
    User->>LLM: "I'm done analyzing"
    LLM->>MCP: "close_windbg_dump(dump_path=path2)"
    MCP->>CDB: "shutdown()"
    CDB->>WinDBG: "Terminate process"
    MCP-->>LLM: "Dump closed successfully"
    LLM-->>User: "Analysis session completed"
```

This workflow demonstrates:
1. Finding available crash dumps
2. Opening and analyzing a dump with standard and custom commands
3. Properly closing the dump when analysis is complete

Sources: [src/mcp_server_windbg/server.py:194-347]()

## 6. Best Practices

When working with crash dumps, consider these best practices:

1. **Always close dumps when finished**: Use `close_windbg_dump` to free resources
2. **Start with standard analysis**: Begin with `open_windbg_dump` before running custom commands
3. **Check available dumps first**: Use `list_windbg_dumps` to discover available dumps
4. **Use specific parameters**: When opening a dump, specify only the information you need to avoid overwhelming output
5. **Build on analysis incrementally**: Start with basic information, then run specific commands based on what you find

Sources: [src/mcp_server_windbg/server.py:159-191](), [src/mcp_server_windbg/server.py:352-365]()

---

# Page: Common Debugging Commands

# Common Debugging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp_server_windbg/tests/test_cdb.py](src/mcp_server_windbg/tests/test_cdb.py)

</details>



This page provides a comprehensive reference of common WinDBG/CDB commands that can be effectively utilized through the MCP server for crash dump analysis. These commands form the foundation of your debugging workflow and can be executed via the `run_windbg_cmd` tool to extract valuable information from crash dumps. For information on how to open and manage crash dumps, see [Working with Crash Dumps](#3.2).

## Command Categories Overview

WinDBG commands can be broadly categorized based on their functionality and the type of information they provide. The following diagram illustrates these categories and their relationship to crash analysis tasks:

```mermaid
flowchart TD
    subgraph "Command Categories"
        BasicCmds["Basic Commands"]
        AnalysisCmds["Analysis Commands"]
        StackCmds["Stack Commands"]
        ThreadCmds["Thread Commands"]
        ModuleCmds["Module Commands"]
        MemoryCmds["Memory Commands"]
        RegisterCmds["Register Commands"]
        ExtensionCmds["Extension Commands"]
    end

    subgraph "Analysis Tasks"
        CrashContext["Crash Context Identification"]
        RootCause["Root Cause Analysis"]
        ThreadState["Thread State Examination"]
        MemoryInspection["Memory Inspection"]
        ModuleAnalysis["Module Analysis"]
        CallStack["Call Stack Traversal"]
    end

    BasicCmds --> CrashContext
    AnalysisCmds --> RootCause
    StackCmds --> CallStack
    ThreadCmds --> ThreadState
    ModuleCmds --> ModuleAnalysis
    MemoryCmds --> MemoryInspection
    RegisterCmds --> CrashContext
    ExtensionCmds --> RootCause
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:33-51](). [README.md:21-30]()

## How to Execute Commands

To execute WinDBG commands through the MCP server, you need to use the `run_windbg_cmd` tool after first opening a crash dump with `open_windbg_dump`. The following diagram illustrates this workflow:

```mermaid
sequenceDiagram
    participant User as "User/LLM"
    participant MCP as "MCP Server"
    participant CDB as "CDBSession"
    participant WinDBG as "WinDBG/CDB Executable"
    
    User->>MCP: open_windbg_dump(dump_path)
    MCP->>CDB: Create session
    CDB->>WinDBG: Launch process with dump
    WinDBG-->>CDB: Initialization complete
    CDB-->>MCP: Return session ID
    MCP-->>User: Dump opened successfully
    
    User->>MCP: run_windbg_cmd(session_id, "command")
    MCP->>CDB: send_command("command")
    CDB->>WinDBG: Execute command
    WinDBG-->>CDB: Command output
    CDB-->>MCP: Parsed output
    MCP-->>User: Command results
    
    Note over User,WinDBG: Repeat command execution as needed
    
    User->>MCP: close_windbg_dump(session_id)
    MCP->>CDB: shutdown()
    CDB->>WinDBG: Terminate process
    CDB-->>MCP: Session closed
    MCP-->>User: Resources released
```

Sources: [README.md:154-161]()

## Basic Commands

These commands provide essential information about the debugging environment and help control the debugging session.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `version` | Displays the version of the debugger | `run_windbg_cmd(session_id, "version")` |
| `q` | Quits the debugging session | `run_windbg_cmd(session_id, "q")` |
| `.help` | Displays help information | `run_windbg_cmd(session_id, ".help [command]")` |
| `.sympath` | Displays or sets the symbol path | `run_windbg_cmd(session_id, ".sympath")` |
| `.reload` | Reloads symbols | `run_windbg_cmd(session_id, ".reload")` |
| `.symopt` | Sets symbol options | `run_windbg_cmd(session_id, ".symopt+0x100000")` |

Sources: [src/mcp_server_windbg/tests/test_cdb.py:33-51]()

## Analysis Commands

These commands help identify the root cause of crashes and provide detailed analysis of crash dumps.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `!analyze -v` | Performs a detailed analysis of the crash | `run_windbg_cmd(session_id, "!analyze -v")` |
| `.ecxr` | Displays the exception context record | `run_windbg_cmd(session_id, ".ecxr")` |
| `!peb` | Displays process environment block info | `run_windbg_cmd(session_id, "!peb")` |
| `!teb` | Displays thread environment block info | `run_windbg_cmd(session_id, "!teb")` |
| `!error [code]` | Explains an error code | `run_windbg_cmd(session_id, "!error c0000005")` |
| `vertarget` | Shows target OS version info | `run_windbg_cmd(session_id, "vertarget")` |

Sources: [README.md:21-30]()

## Stack Commands

These commands allow you to examine the call stack, which is crucial for understanding the sequence of function calls that led to the crash.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `k` | Displays the call stack | `run_windbg_cmd(session_id, "k")` |
| `kp` | Displays the call stack with parameters | `run_windbg_cmd(session_id, "kp")` |
| `kv` | Displays the call stack with frame pointer omission (FPO) info | `run_windbg_cmd(session_id, "kv")` |
| `kb` | Displays the call stack with first three parameters | `run_windbg_cmd(session_id, "kb")` |
| `kc` | Displays the call stack with function names only | `run_windbg_cmd(session_id, "kc")` |
| `kn` | Displays the nearest symbols to stack frames | `run_windbg_cmd(session_id, "kn")` |
| `k [frames]` | Displays specified number of stack frames | `run_windbg_cmd(session_id, "k 5")` |

Sources: [src/mcp_server_windbg/tests/test_cdb.py:85-86]()

## Thread Commands

These commands help you examine and manipulate threads, which is especially important for multi-threaded applications.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `~` | Lists all threads | `run_windbg_cmd(session_id, "~")` |
| `~[thread_id]s` | Switches to the specified thread | `run_windbg_cmd(session_id, "~2s")` |
| `~*k` | Displays call stacks for all threads | `run_windbg_cmd(session_id, "~*k")` |
| `!runaway` | Shows CPU time used by each thread | `run_windbg_cmd(session_id, "!runaway")` |
| `!threads` | Displays detailed thread information | `run_windbg_cmd(session_id, "!threads")` |
| `.thread` | Displays or switches the current thread | `run_windbg_cmd(session_id, ".thread /p /r 0n3")` |

Sources: [src/mcp_server_windbg/tests/test_cdb.py:90-116](), [README.md:28]()

## Module Commands

These commands help you inspect loaded modules (DLLs and executables), which is useful for identifying third-party components that might be involved in the crash.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `lm` | Lists loaded modules | `run_windbg_cmd(session_id, "lm")` |
| `lmf` | Lists loaded modules with full paths | `run_windbg_cmd(session_id, "lmf")` |
| `lmv [module]` | Displays detailed info about a module | `run_windbg_cmd(session_id, "lmv m ntdll")` |
| `x [module]!*` | Lists all symbols in a module | `run_windbg_cmd(session_id, "x kernel32!*")` |
| `!lmi [module]` | Displays module information | `run_windbg_cmd(session_id, "!lmi ntdll")` |
| `lmDvM` | Shows detailed version info for all modules | `run_windbg_cmd(session_id, "lmDvM")` |

Sources: [src/mcp_server_windbg/tests/test_cdb.py:53-82]()

## Memory Commands

These commands allow you to examine memory contents, which is essential for debugging memory corruption issues.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `db [address]` | Displays memory as bytes | `run_windbg_cmd(session_id, "db 0x00400000")` |
| `dw [address]` | Displays memory as words (2 bytes) | `run_windbg_cmd(session_id, "dw 0x00400000")` |
| `dd [address]` | Displays memory as dwords (4 bytes) | `run_windbg_cmd(session_id, "dd 0x00400000")` |
| `dq [address]` | Displays memory as qwords (8 bytes) | `run_windbg_cmd(session_id, "dq 0x00400000")` |
| `dt [type] [address]` | Displays a C++ object or structure | `run_windbg_cmd(session_id, "dt ntdll!_PEB 0x7ffd4000")` |
| `!address [address]` | Shows info about a memory address | `run_windbg_cmd(session_id, "!address 0x00400000")` |
| `s -d [range] [pattern]` | Searches memory for a pattern | `run_windbg_cmd(session_id, "s -d 0 L?80000000 0x12345678")` |

Sources: [README.md:29]()

## Register Commands

These commands allow you to examine CPU registers, which can provide crucial information about the program state at the time of the crash.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `r` | Displays all registers | `run_windbg_cmd(session_id, "r")` |
| `r [register]` | Displays a specific register | `run_windbg_cmd(session_id, "r eax")` |
| `r [register]=[value]` | Sets a register value | `run_windbg_cmd(session_id, "r eax=0")` |
| `r?` | Shows register help | `run_windbg_cmd(session_id, "r?")` |

Sources: [src/mcp_server_windbg/tests/test_cdb.py:108-110]()

## Extension Commands

Extension commands (prefixed with `!`) provide advanced functionality and are often specific to particular debugging scenarios.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `!heap` | Displays heap information | `run_windbg_cmd(session_id, "!heap")` |
| `!heap -p -a [address]` | Displays info about a heap allocation | `run_windbg_cmd(session_id, "!heap -p -a 0x00A73F38")` |
| `!handle` | Displays handle information | `run_windbg_cmd(session_id, "!handle")` |
| `!process` | Displays process information | `run_windbg_cmd(session_id, "!process 0 0")` |
| `!dso` | Displays stack objects | `run_windbg_cmd(session_id, "!dso")` |
| `!locks` | Displays critical sections | `run_windbg_cmd(session_id, "!locks")` |
| `!dlls` | Shows loaded DLL info | `run_windbg_cmd(session_id, "!dlls")` |
| `!uniqstack` | Shows unique call stacks | `run_windbg_cmd(session_id, "!uniqstack")` |

Sources: [README.md:26-27]()

## Modern Debugger Commands

WinDBG (especially newer versions) includes a powerful object-oriented debugging engine accessible through the `dx` command.

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `dx [expression]` | Evaluates a debugger object model expression | `run_windbg_cmd(session_id, "dx @$curstack")` |
| `dx -r1 [object]` | Displays object with one level of recursion | `run_windbg_cmd(session_id, "dx -r1 @$cursession")` |
| `dx -r2 [object]` | Displays object with two levels of recursion | `run_windbg_cmd(session_id, "dx -r2 ((MyClass*)0x12345678)")` |
| `dx @$cursession` | Shows current debugging session info | `run_windbg_cmd(session_id, "dx @$cursession")` |
| `dx @$curprocess` | Shows current process info | `run_windbg_cmd(session_id, "dx @$curprocess")` |
| `dx @$curthread` | Shows current thread info | `run_windbg_cmd(session_id, "dx @$curthread")` |
| `dx @$curstack` | Shows current stack info | `run_windbg_cmd(session_id, "dx @$curstack")` |

Sources: [README.md:25]()

## Command Combinations for Common Analysis Tasks

Certain command combinations are particularly effective for specific analysis scenarios. The following diagram illustrates common analysis workflows:

```mermaid
graph TD
    Start["Start Analysis"] --> Initial["Initial Crash Analysis"]
    Initial --> Analyze["!analyze -v"]
    Initial --> Context["Context Commands"]
    
    Context --> ECXR[".ecxr"]
    Context --> Stack["k"]
    
    Analyze --> ModuleInfo["Module Investigation"]
    Analyze --> ThreadInfo["Thread Investigation"]
    Analyze --> MemoryInfo["Memory Investigation"]
    Analyze --> ExceptionInfo["Exception Analysis"]
    
    ModuleInfo --> LMV["lmv m [suspect_module]"]
    ModuleInfo --> LMI["!lmi [suspect_module]"]
    
    ThreadInfo --> ThreadList["~"]
    ThreadInfo --> ThreadSwitch["~[thread_id]s"]
    ThreadInfo --> ThreadStack["k"]
    
    MemoryInfo --> DumpMemory["d* [address]"]
    MemoryInfo --> HeapCheck["!heap -p -a [address]"]
    
    ExceptionInfo --> ErrorCode["!error [code]"]
    ExceptionInfo --> ExceptionRecord["dt ntdll!_EXCEPTION_RECORD [address]"]
    
    ECXR --> Stack
    Stack --> FrameAnalysis["Frame-by-Frame Analysis"]
    FrameAnalysis --> Registers["r"]
    FrameAnalysis --> LocalVars["dv"]
    FrameAnalysis --> Parameters["dt [param_type] [address]"]
```

Sources: [README.md:21-30]()

## Tips for Effective Command Usage

1. **Start with `.ecxr` followed by `k`** to see the exception context and call stack, providing an immediate overview of the crash scenario.

2. **Use `!analyze -v`** for an automated analysis of the crash, which often identifies the most likely cause.

3. **Leverage thread commands** (`~`, `~[thread_id]s`, `!threads`) to investigate multi-threaded issues, particularly deadlocks, race conditions, or crashes in worker threads.

4. **Combine memory and heap commands** (`d*`, `!heap`) to investigate memory corruption issues by examining memory around suspect addresses.

5. **Use modern debugger commands** (`dx`) for more complex object inspection when dealing with C++ objects and complex data structures.

6. **Chain commands with semicolons** to execute multiple commands in sequence:
   ```
   run_windbg_cmd(session_id, ".ecxr; k; r; !analyze -v")
   ```

7. **Save time with specialized extensions** like `!heap`, `!handle`, and `!process` which provide focused analysis of specific system resources.

8. **Use the most appropriate stack command** for your situation:
   - `k` for a basic stack
   - `kp` when parameter values are important
   - `kv` when dealing with optimized code
   - `kb` for a balanced view with parameters

Sources: [README.md:21-30]()

## Example Debugging Scenarios

Here are common debugging scenarios and the WinDBG commands that are most useful for them:

| Scenario | Useful Commands | Purpose |
|----------|-----------------|---------|
| Access Violation | `.ecxr`, `k`, `r`, `!analyze -v` | See exception context, stack, and registers to understand what memory was being accessed and why |
| Heap Corruption | `!heap -p -a [address]`, `!heap -s`, `db [address]` | Examine heap allocations and memory contents around corrupted addresses |
| Deadlock | `!locks`, `!cs`, `~*k`, `!runaway` | Check critical sections, all thread stacks, and CPU usage to identify deadlocked threads |
| Memory Leak | `!heap -s`, `!address`, `!handle` | Look for unusual heap growth, memory usage patterns, or leaked handles |
| Stack Overflow | `k`, `!teb`, `~*k` | Examine call stack, thread environment block, and all thread stacks |
| DLL Loading Issues | `lm`, `!dlls`, `.reload`, `!lmi [module]` | Check loaded modules, force symbol reload, examine detailed module info |
| Exception Handling | `!analyze -v`, `.ecxr`, `!error [code]` | Analyze exception information, see context record, interpret error codes |
| Driver Issues | `lm k`, `!irp`, `!devstack` | List kernel modules, examine I/O request packets, view device stack |

Sources: [README.md:21-30]()

## Related Pages

For more information on:
- Opening and managing crash dumps, see [Working with Crash Dumps](#3.2)
- Available MCP tools for WinDBG integration, see [Available MCP Tools](#3.1)
- How to install and configure the MCP server, see [Installation](#2.1) and [Configuration](#2.2)

---

# Page: Component Reference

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

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp_server_windbg/__init__.py](src/mcp_server_windbg/__init__.py)
- [src/mcp_server_windbg/__main__.py](src/mcp_server_windbg/__main__.py)
- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



This document provides detailed technical documentation for the MCP Server component of the MCP WinDBG system. The MCP Server acts as the bridge between Large Language Models (LLMs) and the Windows Debugger (WinDBG/CDB) to enable AI-assisted analysis of Windows crash dumps. For information about the CDB Session component, see [CDB Session](#4.2).

## 1. Server Architecture

The MCP Server exposes a set of tools through the MCP protocol that allow AI models to interact with WinDBG/CDB. It manages debugging sessions, processes commands, and returns structured results.

```mermaid
flowchart TD
    subgraph "MCP Server"
        Server["Server class\nserver.py"]
        ToolRegistry["Tool Registry\nlist_tools()"]
        ToolExecutor["Tool Executor\ncall_tool()"]
        SessionManager["Session Manager\nactive_sessions dict"]
        Registry["Windows Registry\nget_local_dumps_path()"]
    end

    Client["MCP Client\n(LLM/Copilot)"] <--> Server
    Server --> ToolRegistry
    Server --> ToolExecutor
    ToolExecutor --> Tools
    ToolExecutor --> SessionManager
    SessionManager <--> Sessions
    ToolExecutor --> Registry

    subgraph "Tools"
        OpenDump["open_windbg_dump"]
        RunCmd["run_windbg_cmd"]
        ListDumps["list_windbg_dumps"]
        CloseDump["close_windbg_dump"]
    end

    subgraph "Sessions"
        Session1["CDBSession 1"]
        Session2["CDBSession 2"]
        SessionN["CDBSession n"]
    end

    Sessions --> CDB["WinDBG/CDB\nDebugger"]
    CDB --> DumpFiles["Crash Dump Files"]
```

Sources: [src/mcp_server_windbg/server.py:154-191](), [src/mcp_server_windbg/server.py:21-22]()

## 2. Key Components

### 2.1 Server Initialization

The MCP Server is initialized with configurable parameters that determine how it interacts with the WinDBG/CDB debugger.

```mermaid
sequenceDiagram
    participant Main as "__main__.py"
    participant Init as "__init__.py/main()"
    participant Server as "server.py/serve()"
    participant MCP as "Server class"
    participant StdIO as "stdio_server()"

    Main->>Init: Call main()
    Init->>Init: Parse CLI arguments
    Init->>Server: asyncio.run(serve())
    Server->>MCP: Create Server("mcp-windbg")
    Server->>MCP: Register tools
    Server->>MCP: server.create_initialization_options()
    Server->>StdIO: Create stdio server
    Server->>MCP: server.run()
    MCP->>MCP: Handle requests
```

Sources: [src/mcp_server_windbg/__init__.py:3-22](), [src/mcp_server_windbg/server.py:140-350]()

### 2.2 Session Management

The server maintains a dictionary of active CDB sessions keyed by dump file path. This allows for efficient reuse of sessions across multiple commands.

```python
# Dictionary to store CDB sessions keyed by dump file path
active_sessions: Dict[str, CDBSession] = {}
```

Sessions are created, retrieved, and managed through utility functions:

| Function | Purpose |
|----------|---------|
| `get_or_create_session()` | Gets existing session or creates a new one |
| `unload_session()` | Terminates and removes a session |
| `cleanup_sessions()` | Closes all active sessions when server exits |

Sources: [src/mcp_server_windbg/server.py:21-22](), [src/mcp_server_windbg/server.py:76-118](), [src/mcp_server_windbg/server.py:352-365]()

## 3. Available Tools

The MCP Server exposes four primary tools to clients:

```mermaid
classDiagram
    class Tool {
        name: string
        description: string
        inputSchema: object
    }

    class OpenWindbgDump {
        dump_path: string
        include_stack_trace: boolean
        include_modules: boolean
        include_threads: boolean
    }

    class RunWindbgCmdParams {
        dump_path: string
        command: string
    }

    class CloseWindbgDumpParams {
        dump_path: string
    }

    class ListWindbgDumpsParams {
        directory_path?: string
        recursive: boolean
    }

    Tool <|-- OpenWindbgDump
    Tool <|-- RunWindbgCmdParams
    Tool <|-- CloseWindbgDumpParams
    Tool <|-- ListWindbgDumpsParams
```

Sources: [src/mcp_server_windbg/server.py:45-73](), [src/mcp_server_windbg/server.py:156-191]()

### 3.1 Tool Implementations

Each tool is implemented as a handler within the `call_tool()` function:

| Tool | Description | Main Functionality |
|------|-------------|-------------------|
| `open_windbg_dump` | Analyze a crash dump | Opens dump file and runs analysis commands |
| `run_windbg_cmd` | Execute a specific WinDBG command | Sends arbitrary commands to the debugger |
| `list_windbg_dumps` | List available dump files | Searches directories for .dmp files |
| `close_windbg_dump` | Unload a crash dump | Releases resources from an active session |

Sources: [src/mcp_server_windbg/server.py:193-346]()

## 4. Tool Processing Flow

When a tool is called, the server processes the request through several stages:

```mermaid
flowchart TB
    Request["Tool Request from Client"] --> Validation["Validate Arguments"]
    Validation --> SessionCheck["Check/Create Session"]
    SessionCheck --> ToolExecution["Execute Tool-Specific Logic"]
    ToolExecution --> Response["Format Response"]
    Response --> Client["Return to Client"]

    subgraph "Error Handling"
        ValidationError["Validation Error"]
        ExecutionError["Execution Error"]
        McpError["MCPError"]
    end

    Validation -- "Invalid" --> ValidationError
    SessionCheck -- "Failure" --> ExecutionError
    ToolExecution -- "Exception" --> ExecutionError
    ValidationError --> McpError
    ExecutionError --> McpError
    McpError --> Client
```

Sources: [src/mcp_server_windbg/server.py:193-346]()

## 5. Tool Details

### 5.1 open_windbg_dump

Opens and analyzes a crash dump file, running common analysis commands.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "MCP Server"
    participant Session as "CDBSession"
    participant CDB as "WinDBG/CDB"

    Client->>Server: call open_windbg_dump
    Server->>Server: Parse arguments
    alt No dump_path provided
        Server->>Server: get_local_dumps_path()
        Server->>Client: Return list of available dumps
    else Valid dump_path
        Server->>Server: get_or_create_session()
        Server->>Session: send_command(".lastevent")
        Session->>CDB: Execute .lastevent
        CDB-->>Session: Return output
        Session-->>Server: Return output
        Server->>Session: send_command("!analyze -v")
        Session->>CDB: Execute !analyze -v
        CDB-->>Session: Return output
        Session-->>Server: Return output
        opt include_stack_trace=true
            Server->>Session: send_command("kb")
            Session->>CDB: Execute kb
            CDB-->>Session: Return output
            Session-->>Server: Return output
        end
        opt include_modules=true
            Server->>Session: send_command("lm")
            Session->>CDB: Execute lm
            CDB-->>Session: Return output
            Session-->>Server: Return output
        end
        opt include_threads=true
            Server->>Session: send_command("~")
            Session->>CDB: Execute ~
            CDB-->>Session: Return output
            Session-->>Server: Return output
        end
        Server->>Client: Return formatted results
    end
```

Parameters:
- `dump_path`: Path to the crash dump file
- `include_stack_trace`: Whether to include stack traces (optional)
- `include_modules`: Whether to include loaded module information (optional)
- `include_threads`: Whether to include thread information (optional)

Sources: [src/mcp_server_windbg/server.py:196-259]()

### 5.2 run_windbg_cmd

Executes a custom WinDBG command on a loaded crash dump.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "MCP Server"
    participant Session as "CDBSession"
    participant CDB as "WinDBG/CDB"

    Client->>Server: call run_windbg_cmd
    Server->>Server: Parse arguments
    Server->>Server: get_or_create_session()
    Server->>Session: send_command(args.command)
    Session->>CDB: Execute command
    CDB-->>Session: Return output
    Session-->>Server: Return output
    Server->>Server: Format result
    Server->>Client: Return formatted results
```

Parameters:
- `dump_path`: Path to the crash dump file
- `command`: WinDBG command to execute

Sources: [src/mcp_server_windbg/server.py:260-270]()

### 5.3 close_windbg_dump

Unloads a crash dump and releases resources.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "MCP Server"
    participant Session as "CDBSession"
    participant CDB as "WinDBG/CDB"

    Client->>Server: call close_windbg_dump
    Server->>Server: Parse arguments
    Server->>Server: unload_session()
    alt Session exists
        Server->>Session: shutdown()
        Session->>CDB: Terminate
        Server->>Server: Remove from active_sessions
        Server->>Client: Return success message
    else No session
        Server->>Client: Return "No active session" message
    end
```

Parameters:
- `dump_path`: Path to the crash dump file to unload

Sources: [src/mcp_server_windbg/server.py:272-284]()

### 5.4 list_windbg_dumps

Lists available crash dump files.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "MCP Server"
    participant Registry as "Windows Registry"
    participant FileSystem as "File System"

    Client->>Server: call list_windbg_dumps
    Server->>Server: Parse arguments
    alt No directory_path provided
        Server->>Registry: get_local_dumps_path()
        Registry-->>Server: Return dump path
    end
    Server->>FileSystem: glob.glob(search_pattern)
    FileSystem-->>Server: Return matching files
    Server->>Server: Format results
    Server->>Client: Return formatted results
```

Parameters:
- `directory_path`: Directory to search for dumps (optional)
- `recursive`: Whether to search recursively (optional)

Sources: [src/mcp_server_windbg/server.py:286-332]()

## 6. Windows Registry Interaction

The server interacts with the Windows Registry to locate crash dump files when no explicit path is provided.

```mermaid
flowchart TD
    Function["get_local_dumps_path()"] --> Registry["Query Registry\nHKLM\\SOFTWARE\\Microsoft\\Windows\\Windows Error Reporting\\LocalDumps"]
    Registry -- "Success" --> CheckPath["Check if path exists"]
    Registry -- "Failure" --> Default["Try default path\n%LOCALAPPDATA%\\CrashDumps"]
    CheckPath -- "Exists" --> ReturnPath["Return dump folder path"]
    CheckPath -- "Does not exist" --> Default
    Default -- "Exists" --> ReturnPath
    Default -- "Does not exist" --> ReturnNull["Return None"]
```

Sources: [src/mcp_server_windbg/server.py:24-43]()

## 7. Error Handling

The server implements a comprehensive error handling strategy:

| Error Type | Handling Approach | Return Value |
|------------|-------------------|--------------|
| `McpError` | Propagated directly | Error message with code |
| `CDBError` | Wrapped as `McpError` | INTERNAL_ERROR code |
| Parameter validation errors | Wrapped as `McpError` | INVALID_PARAMS code |
| Other exceptions | Wrapped with traceback | INTERNAL_ERROR code |

Sources: [src/mcp_server_windbg/server.py:339-346]()

## 8. Server Lifecycle

```mermaid
flowchart LR
    Start["Start via __main__"] --> Init["Initialize Server\nparse args"]
    Init --> Register["Register Tools\nlist_tools()"]
    Register --> HandleRequests["Handle Tool Requests\ncall_tool()"]
    HandleRequests --> Shutdown["Shutdown\natexit handlers"]
    
    subgraph "Session Lifecycle"
        CreateSession["Create Session"] --> MaintainSession["Maintain Session"]
        MaintainSession --> CloseSession["Close Session"]
    end
    
    HandleRequests --> CreateSession
    CloseSession --> Shutdown
```

The server ensures proper cleanup of resources by registering an `atexit` handler that closes all active CDB sessions when the server terminates.

Sources: [src/mcp_server_windbg/__init__.py:3-22](), [src/mcp_server_windbg/server.py:352-365]()

## 9. Integration with the MCP Framework

The MCP Server implements the standard MCP protocol components:

- `Server` class for managing the MCP protocol
- `list_tools()` decorator for tool registration
- `call_tool()` decorator for tool execution
- Pydantic models for input validation
- Standard error types and codes

Sources: [src/mcp_server_windbg/server.py:9-18](), [src/mcp_server_windbg/server.py:154-191]()

---

# Page: CDB Session

# CDB Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp_server_windbg/cdb_session.py](src/mcp_server_windbg/cdb_session.py)
- [src/mcp_server_windbg/tests/test_cdb.py](src/mcp_server_windbg/tests/test_cdb.py)

</details>



The CDB Session component serves as the core interface between the MCP Server and Windows Debugger (WinDBG/CDB). It provides a robust, thread-safe Python wrapper around the CDB command-line debugger, enabling programmatic interaction with Windows crash dump files. This page documents the `CDBSession` class implementation, its threading model, communication patterns with the CDB executable, and error handling mechanisms.

For information about the overall MCP Server architecture, see [MCP Server](#4.1).

## 1. Overview and Purpose

The `CDBSession` class encapsulates a single debugging session with CDB.exe, providing methods to:
- Initialize a debugging session with a specified crash dump file
- Send commands to the debugger and retrieve results
- Manage the lifecycle of the CDB process
- Handle threading and synchronization for asynchronous output processing

```mermaid
flowchart LR
    MCP["MCP Server\nTools (open_windbg_dump, run_windbg_cmd)"] --> |"creates/manages"| CDBSession
    CDBSession --> |"spawns subprocess"| CDB["CDB.exe Process"]
    CDBSession --> |"reads output from"| CDB
    CDBSession --> |"sends commands to"| CDB
    CDB --> |"analyzes"| DumpFile["Crash Dump (.dmp)"]
    CDB --> |"resolves symbols"| SymServer["Symbol Server"]
```

Sources: [src/mcp_server_windbg/cdb_session.py:27-108]()

## 2. Class Architecture and Core Components

The `CDBSession` class manages a bidirectional communication channel with the CDB.exe process through standard input/output streams. It uses a dedicated reader thread to continuously capture output from the debugger.

```mermaid
classDiagram
    class CDBSession {
        -process: subprocess.Popen
        -output_lines: List[str]
        -lock: threading.Lock
        -ready_event: threading.Event
        -reader_thread: Thread
        +__init__(dump_path, cdb_path, symbols_path, etc)
        +send_command(command, timeout) List[str]
        +shutdown()
        -_find_cdb_executable(custom_path) str
        -_read_output()
        -_wait_for_prompt(timeout)
    }
    
    class CDBError {
        <<Exception>>
    }
    
    class ContextManager {
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
    }
    
    CDBSession --|> ContextManager : implements
    CDBSession ..> CDBError : raises
```

Sources: [src/mcp_server_windbg/cdb_session.py:27-223]()

### 2.1 Key Attributes

- `process`: The subprocess.Popen instance representing the CDB.exe process
- `output_lines`: Buffer for storing command output lines
- `lock`: Thread synchronization lock for accessing shared data
- `ready_event`: Threading event used for signaling command completion
- `reader_thread`: Background thread that continuously reads from CDB's output

Sources: [src/mcp_server_windbg/cdb_session.py:90-95]()

### 2.2 Command Markers and Prompt Detection

The class uses command markers to reliably detect when a command has completed execution:

```
PROMPT_REGEX = re.compile(r"^\d+:\d+>\s*$")
COMMAND_MARKER = ".echo COMMAND_COMPLETED_MARKER"
COMMAND_MARKER_PATTERN = re.compile(r"COMMAND_COMPLETED_MARKER")
```

Sources: [src/mcp_server_windbg/cdb_session.py:8-13]()

## 3. Session Initialization and Configuration

The initialization process involves several key steps:

1. Validating the crash dump file path
2. Locating the CDB executable
3. Launching the CDB process with appropriate arguments
4. Starting the output reader thread
5. Waiting for CDB to be ready
6. Running any initial commands

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant CDBSession
    participant CDB as "CDB.exe Process"
    participant OS as "File System"
    
    Client->>CDBSession: "__init__(dump_path, ...)"
    CDBSession->>OS: "Validate dump file exists"
    CDBSession->>CDBSession: "_find_cdb_executable(custom_path)"
    CDBSession->>OS: "Check for CDB in default locations"
    OS-->>CDBSession: "Return executable path"
    CDBSession->>CDB: "Launch process with args"
    CDBSession->>CDBSession: "Create and start reader thread"
    CDBSession->>CDB: "Send marker (.echo)"
    CDBSession->>CDBSession: "_wait_for_prompt()"
    CDB-->>CDBSession: "Output with marker"
    CDBSession->>CDBSession: "Process initial commands"
    CDBSession-->>Client: "Return initialized session"
```

Sources: [src/mcp_server_windbg/cdb_session.py:27-108]()

### 3.1 Constructor Parameters

The `CDBSession` constructor accepts several parameters to customize the debugging session:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dump_path` | str | Path to the crash dump file (required) |
| `cdb_path` | Optional[str] | Custom path to cdb.exe (if None, detected automatically) |
| `symbols_path` | Optional[str] | Symbol path for resolving debug symbols |
| `initial_commands` | Optional[List[str]] | Commands to run when the session initializes |
| `timeout` | int | Default timeout in seconds for commands (default: 10) |
| `verbose` | bool | Whether to print debug information (default: False) |
| `additional_args` | Optional[List[str]] | Additional arguments to pass to cdb.exe |

Sources: [src/mcp_server_windbg/cdb_session.py:28-37]()

### 3.2 CDB Executable Detection

The class automatically locates the CDB executable if a custom path is not provided, by checking common installation locations:

```
DEFAULT_CDB_PATHS = [
    r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe",
    r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x86\cdb.exe",
    r"C:\Program Files\Debugging Tools for Windows (x64)\cdb.exe",
    r"C:\Program Files\Debugging Tools for Windows (x86)\cdb.exe",
]
```

Sources: [src/mcp_server_windbg/cdb_session.py:16-21](), [src/mcp_server_windbg/cdb_session.py:109-120]()

## 4. Command Execution Flow

The command execution process follows a precise pattern to ensure reliable command completion detection:

```mermaid
flowchart TD
    Start["Client calls send_command()"]
    --> ClearEvent["Clear ready_event"]
    --> ClearOutput["Clear output_lines buffer"]
    --> SendCommand["Send command to CDB stdin"]
    --> SendMarker["Send COMMAND_MARKER to CDB"]
    --> WaitEvent["Wait for ready_event (timeout)"]
    
    WaitEvent -- "Event set" --> ReturnOutput["Return captured output"]
    WaitEvent -- "Timeout" --> ThrowError["Throw CDBError"]
    
    subgraph ReaderThread["Reader Thread (running continuously)"]
        ReadLine["Read line from CDB stdout"]
        --> StoreLine["Store line in buffer"]
        --> CheckMarker{"Is COMMAND_MARKER\nin line?"}
        
        CheckMarker -- "Yes" --> CopyBuffer["Copy buffer to output_lines"]
        --> ClearBuffer["Clear buffer"]
        --> SetEvent["Set ready_event"]
        
        CheckMarker -- "No" --> ReadLine
    end
```

Sources: [src/mcp_server_windbg/cdb_session.py:160-195](), [src/mcp_server_windbg/cdb_session.py:122-147]()

### 4.1 The `send_command` Method

The `send_command` method is the primary interface for executing CDB commands:

1. It clears the ready event and output buffer
2. Sends the command followed by the command marker
3. Waits for the reader thread to signal completion
4. Returns the captured output as a list of strings

Sources: [src/mcp_server_windbg/cdb_session.py:160-195]()

### 4.2 Output Reader Thread

A dedicated thread continuously reads output from the CDB process:

1. Reads lines from the process stdout
2. Stores lines in a temporary buffer
3. When the command marker is detected, it copies the buffer to `output_lines` and signals completion
4. Handles I/O errors gracefully

Sources: [src/mcp_server_windbg/cdb_session.py:122-147]()

## 5. Error Handling

The `CDBSession` class implements robust error handling to manage various failure scenarios:

### 5.1 CDBError Exception

A custom `CDBError` exception class is used to represent CDB-specific errors:

```
class CDBError(Exception):
    """Custom exception for CDB-related errors"""
    pass
```

Sources: [src/mcp_server_windbg/cdb_session.py:23-25]()

### 5.2 Error Scenarios

The class handles several error conditions:

| Error Scenario | Handling Mechanism |
|----------------|-------------------|
| Dump file not found | Raises `FileNotFoundError` during initialization |
| CDB executable not found | Raises `CDBError` during initialization |
| CDB process start failure | Raises `CDBError` with details about the failure |
| Command timeout | Raises `CDBError` with timeout information |
| I/O errors during communication | Raises `CDBError` with communication failure details |
| Process termination errors | Logged if verbose mode is enabled |

Sources: [src/mcp_server_windbg/cdb_session.py:55-56](), [src/mcp_server_windbg/cdb_session.py:64-65](), [src/mcp_server_windbg/cdb_session.py:87-88](), [src/mcp_server_windbg/cdb_session.py:189-190]()

## 6. Session Lifecycle Management

The `CDBSession` class provides mechanisms for managing the lifecycle of a debugging session:

```mermaid
stateDiagram-v2
    [*] --> Initializing: __init__()
    Initializing --> Ready: Initialization complete
    Ready --> Processing: send_command()
    Processing --> Ready: Command completed
    Processing --> Error: Command timed out/failed
    Error --> Ready: Error handled
    Ready --> Shutdown: shutdown() called
    Shutdown --> [*]: Process terminated
    
    note right of Initializing: Finds CDB.exe\nStarts process\nCreates reader thread
    note right of Processing: Waits for command completion\nor timeout
    note right of Shutdown: Attempts graceful exit\nFalls back to terminate
```

Sources: [src/mcp_server_windbg/cdb_session.py:197-216](), [src/mcp_server_windbg/cdb_session.py:217-223]()

### 6.1 Shutdown Process

The `shutdown` method manages clean termination of the CDB process:

1. Attempts graceful shutdown by sending the quit ('q') command
2. If graceful shutdown fails, forcibly terminates the process
3. Handles any errors during the shutdown process
4. Clears the process reference when complete

Sources: [src/mcp_server_windbg/cdb_session.py:197-216]()

### 6.2 Context Manager Support

The class implements the context manager protocol for use with Python's `with` statement:

```python
with CDBSession(dump_path="path/to/dump.dmp") as session:
    output = session.send_command("!analyze -v")
    # Process output...
# Session automatically shutdown when exiting the with block
```

Sources: [src/mcp_server_windbg/cdb_session.py:217-223]()

## 7. Usage Examples

The tests in `test_cdb.py` demonstrate typical usage patterns for the `CDBSession` class:

### 7.1 Basic Command Execution

```python
session = CDBSession(dump_path="path/to/dump.dmp")
try:
    output = session.send_command("version")
    # Process output...
finally:
    session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:23-31]()

### 7.2 Multiple Command Sequence

```python
session = CDBSession(dump_path="path/to/dump.dmp")
try:
    commands = ["version", ".sympath", "!analyze -v", "lm", "~"]
    for cmd in commands:
        output = session.send_command(cmd)
        # Process output...
finally:
    session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:33-51]()

## Summary

The `CDBSession` class provides a robust and reliable interface for programmatic interaction with the Windows CDB debugger. Its threading model ensures efficient capture of command output, while its error handling mechanisms make it resilient to various failure scenarios. The class abstracts away the complexities of process management and asynchronous I/O, providing a clean API for executing debugging commands and processing their results.

This component serves as a critical bridge between the MCP Server's high-level tools and the low-level CDB executable, enabling AI-assisted analysis of Windows crash dumps.

---

# Page: Data Models and Schemas

# Data Models and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp_server_windbg/server.py](src/mcp_server_windbg/server.py)

</details>



## Purpose and Scope

This document describes the data models and schemas used in the MCP-WinDBG system, focusing on the structured data formats for tool inputs and outputs. Understanding these models is essential for developing extensions to the system or integrating other tools with the MCP server. For information about the MCP server implementation itself, see [MCP Server](#4.1), and for details on the CDB session handling, see [CDB Session](#4.2).

## Overview of Data Modeling Approach

The MCP-WinDBG system uses Pydantic models to define, validate, and document the data structures used for communication between components. These models serve as the interface contract between LLMs (like GitHub Copilot) and the underlying WinDBG/CDB functionality.

```mermaid
flowchart LR
    LLM["LLM (GitHub Copilot)"]
    MCP["MCP Server"]
    CDB["CDB/WinDBG"]
    
    subgraph "Data Models"
        ToolParams["Tool Parameter Models"]
        ResultSchema["Result Schemas"]
    end
    
    LLM -->|"JSON Request"| ToolParams
    ToolParams -->|"Validated Parameters"| MCP
    MCP -->|"Commands"| CDB
    CDB -->|"Raw Output"| MCP
    MCP -->|"Structured Data"| ResultSchema
    ResultSchema -->|"JSON Response"| LLM
```

Sources: [src/mcp_server_windbg/server.py:12-19]()

## Tool Parameter Models

The system defines several Pydantic models that specify the structure and validation rules for tool parameters. These models are used both to validate incoming requests and to generate JSON schemas for tool documentation.

### Model Hierarchy

```mermaid
classDiagram
    class BaseModel {
        <<Pydantic>>
    }
    
    class OpenWindbgDump {
        +str dump_path
        +bool include_stack_trace
        +bool include_modules
        +bool include_threads
    }
    
    class RunWindbgCmdParams {
        +str dump_path
        +str command
    }
    
    class CloseWindbgDumpParams {
        +str dump_path
    }
    
    class ListWindbgDumpsParams {
        +Optional[str] directory_path
        +bool recursive
    }
    
    BaseModel <|-- OpenWindbgDump
    BaseModel <|-- RunWindbgCmdParams
    BaseModel <|-- CloseWindbgDumpParams
    BaseModel <|-- ListWindbgDumpsParams
```

Sources: [src/mcp_server_windbg/server.py:45-73]()

### OpenWindbgDump

This model defines parameters for analyzing a crash dump file.

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| dump_path | str | Path to the Windows crash dump file | Required |
| include_stack_trace | bool | Whether to include stack traces in the analysis | Required |
| include_modules | bool | Whether to include loaded module information | Required |
| include_threads | bool | Whether to include thread information | Required |

Example usage in the server:

```python
args = OpenWindbgDump(**arguments)
session = get_or_create_session(
    args.dump_path, cdb_path, symbols_path, timeout, verbose
)
```

Sources: [src/mcp_server_windbg/server.py:45-51](), [src/mcp_server_windbg/server.py:228-231]()

### RunWindbgCmdParams

This model defines parameters for executing a specific WinDBG command on a loaded crash dump.

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| dump_path | str | Path to the Windows crash dump file | Required |
| command | str | WinDBG command to execute | Required |

Example usage in the server:

```python
args = RunWindbgCmdParams(**arguments)
session = get_or_create_session(
    args.dump_path, cdb_path, symbols_path, timeout, verbose
)
output = session.send_command(args.command)
```

Sources: [src/mcp_server_windbg/server.py:53-57](), [src/mcp_server_windbg/server.py:261-265]()

### CloseWindbgDumpParams

This model defines parameters for unloading a crash dump and releasing resources.

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| dump_path | str | Path to the Windows crash dump file to unload | Required |

Example usage in the server:

```python
args = CloseWindbgDumpParams(**arguments)
success = unload_session(args.dump_path)
```

Sources: [src/mcp_server_windbg/server.py:59-61](), [src/mcp_server_windbg/server.py:273-274]()

### ListWindbgDumpsParams

This model defines parameters for listing crash dump files available in a directory.

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| directory_path | Optional[str] | Directory path to search for .dmp files | None (uses registry) |
| recursive | bool | Whether to search recursively in subdirectories | False |

Example usage in the server:

```python
args = ListWindbgDumpsParams(**arguments)
if args.directory_path is None:
    args.directory_path = get_local_dumps_path()
```

Sources: [src/mcp_server_windbg/server.py:64-73](), [src/mcp_server_windbg/server.py:287-295]()

## JSON Schema Generation

The Pydantic models automatically generate JSON schemas that are used in the MCP protocol to describe available tools. This enables client applications like GitHub Copilot to understand the expected input parameters for each tool.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (LLM)"
    participant Server as "MCP Server"
    participant Models as "Pydantic Models"
    
    Client->>Server: List available tools
    Server->>Models: Get JSON schemas
    Models-->>Server: Return schemas
    Server-->>Client: Tool definitions with schemas
    
    Client->>Server: Call tool with parameters
    Server->>Models: Validate parameters
    Models-->>Server: Validated model instance
    Server->>Server: Execute tool logic
    Server-->>Client: Tool results
```

Example of schema generation and use:

```python
Tool(
    name="open_windbg_dump",
    description="Analyze a Windows crash dump file using WinDBG/CDB.",
    inputSchema=OpenWindbgDump.model_json_schema(),
)
```

Sources: [src/mcp_server_windbg/server.py:158-191]()

## Result Data Structure

While input parameters use formal schema definitions, tool results are primarily returned as structured text content using the `TextContent` model from the MCP framework.

### TextContent

| Field | Type | Description |
|-------|------|-------------|
| type | str | The content type (typically "text") |
| text | str | The textual content of the result |

Example of result generation:

```python
return [TextContent(
    type="text",
    text=f"Command: {args.command}\n\nOutput:\n```\n" + "\n".join(output) + "\n```"
)]
```

Sources: [src/mcp_server_windbg/server.py:12-18](), [src/mcp_server_windbg/server.py:267-270]()

## Error Handling Models

The system uses the MCP framework's `ErrorData` model to represent errors in a structured way.

### ErrorData

| Field | Type | Description |
|-------|------|-------------|
| code | str | Error code (e.g., `INVALID_PARAMS`, `INTERNAL_ERROR`) |
| message | str | Human-readable error message |

Example of error handling:

```python
raise McpError(ErrorData(
    code=INVALID_PARAMS,
    message=f"Directory not found: {args.directory_path}"
))
```

Sources: [src/mcp_server_windbg/server.py:12-18](), [src/mcp_server_windbg/server.py:292-295](), [src/mcp_server_windbg/server.py:298-301]()

## Internal Data Structures

In addition to the formally defined schemas, the system uses several internal data structures for managing state and results.

### Active Sessions Dictionary

```python
active_sessions: Dict[str, CDBSession] = {}
```

This dictionary maps crash dump file paths to their corresponding `CDBSession` objects, enabling session reuse and management.

Sources: [src/mcp_server_windbg/server.py:22]()

### Command Results Dictionary

```python
def execute_common_analysis_commands(session: CDBSession) -> dict:
    results = {}
    # ...populate results dictionary
    return results
```

This structure collects the outputs of various debugging commands in a single dictionary for aggregated analysis results.

Sources: [src/mcp_server_windbg/server.py:121-137]()

## Data Flow in the System

The following diagram illustrates how data flows through the system, showing how the models and schemas are used at each stage.

```mermaid
flowchart TD
    User["User in VS Code"]
    LLM["GitHub Copilot (LLM)"]
    MCP["MCP Server (mcp_server_windbg)"]
    CDBSession["CDBSession"]
    CDB["CDB.exe"]
    
    User -->|"Natural language query"| LLM
    LLM -->|"1. Tool selection\n2. Parameter JSON"| MCP
    
    subgraph "Parameter Validation"
        OpenModel["OpenWindbgDump"]
        RunModel["RunWindbgCmdParams"]
        CloseModel["CloseWindbgDumpParams"]
        ListModel["ListWindbgDumpsParams"]
    end
    
    MCP -->|"Convert JSON to model"| ParameterValidation
    
    OpenModel -->|"Validated params"| MCP
    RunModel -->|"Validated params"| MCP
    CloseModel -->|"Validated params"| MCP
    ListModel -->|"Validated params"| MCP
    
    MCP -->|"Validated parameters"| CDBSession
    CDBSession -->|"Debug commands"| CDB
    CDB -->|"Raw text output"| CDBSession
    CDBSession -->|"Parsed output"| MCP
    
    MCP -->|"TextContent JSON"| LLM
    LLM -->|"Natural language response"| User
```

Sources: [src/mcp_server_windbg/server.py:194-346]()

## Integration with MCP Framework

The data models integrate with the MCP framework through the tool registration and invocation process. The following diagram shows how the schemas are used during server initialization and tool invocation.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MCP Server"
    participant Tools as "Tool Registry"
    participant Schemas as "JSON Schemas"
    participant Models as "Pydantic Models"
    
    Note over Server: Server Initialization
    Server->>Tools: Register tools with schemas
    Tools->>Schemas: Store schemas for validation
    
    Note over Client, Models: Tool Invocation
    Client->>Server: Call tool with parameters
    Server->>Schemas: Validate parameters against schema
    Schemas->>Models: Create model instance
    Models-->>Server: Return validated model
    
    Server->>Server: Execute tool logic with validated model
    Server-->>Client: Return results
```

Sources: [src/mcp_server_windbg/server.py:153-191](), [src/mcp_server_windbg/server.py:194-346]()

## Best Practices for Extension

When extending the MCP-WinDBG system with new tools or capabilities, follow these best practices for data modeling:

1. Create a Pydantic model for each new tool's parameters
2. Use descriptive field names and include documentation in `Field()` definitions
3. Implement appropriate validation rules in the model
4. Use the model's `model_json_schema()` method when registering the tool
5. Structure tool responses using the `TextContent` model for consistent client handling

These practices ensure that new tools integrate smoothly with the MCP protocol and maintain compatibility with client applications like GitHub Copilot.

Sources: [src/mcp_server_windbg/server.py:45-73](), [src/mcp_server_windbg/server.py:158-191]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or extend the MCP server for WinDBG. It covers development environment setup, testing procedures, and working with large crash dump files. For an overview of the system, see [Overview](#1), and for usage information, see [Usage Guide](#3).

## Development Environment Setup

Setting up a development environment for `mcp-windbg` requires a Windows system with Python 3.10 or later and access to WinDBG/CDB tools.

### Prerequisites

- Windows operating system
- Python 3.10+
- Git with LFS support
- WinDBG/CDB installation (Windows SDK or standalone)

### Setup Process

1. Clone the repository:
   ```bash
   git clone https://github.com/svnscha/mcp-windbg.git
   cd mcp-windbg
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the package in development mode with test dependencies:
   ```bash
   pip install -e ".[test]"
   ```

### Project Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["mcp-windbg/"] --> SRC["src/"]
        Root --> Tests["src/mcp_server_windbg/tests/"]
        Root --> Docs["docs/"]
        Root --> Config["pyproject.toml"]
        
        SRC --> Main["mcp_server_windbg/"]
        Main --> Core["__init__.py\nserver.py"]
        Main --> CDBMod["cdb_session.py"]
        Main --> Tools["tools.py"]
        Main --> Models["models.py"]
        Main --> Utils["utils.py"]
        
        Tests --> UnitTests["unit/"]
        Tests --> IntegTests["integration/"]
        Tests --> TestData["data/"]
    end
```

Sources: [pyproject.toml:1-33]()

### Key Development Components

The development workflow centers around these main components:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| MCP Server | Core server implementation | server.py |
| CDB Session | WinDBG/CDB interaction | cdb_session.py |
| Tools | Tool definitions for MCP | tools.py |
| Data Models | Pydantic models for requests/responses | models.py |
| Utilities | Helper functions | utils.py |
| Tests | Test suite | tests/ directory |

### Development Workflow

```mermaid
flowchart TD
    Dev["Developer"] -->|"1. Make code changes"| Code["Code Editor"]
    Code -->|"2. Run local tests"| Tests["pytest"]
    Tests -->|"3. Fix issues"| Code
    Tests -->|"4. All tests pass"| PR["Create Pull Request"]
    PR -->|"5. Code review"| Review["Review Process"]
    Review -->|"6. Changes requested"| Code
    Review -->|"7. Approved"| Merge["Merge to main"]
```

Sources: [pyproject.toml:29-31]()

## Testing

The project uses pytest as its testing framework. Tests are organized in the `src/mcp_server_windbg/tests` directory as specified in the `pyproject.toml` file.

### Running Tests

To run the test suite:

```bash
pytest
```

For more verbose output:

```bash
pytest -v
```

To run specific test files or directories:

```bash
pytest src/mcp_server_windbg/tests/unit/test_cdb_session.py
```

### Test Architecture

```mermaid
graph TD
    subgraph "Test Architecture"
        TestRunner["pytest Runner"] --> UnitTests["Unit Tests"]
        TestRunner --> IntegrationTests["Integration Tests"]
        
        UnitTests --> CDBSessionTests["CDBSession Tests"]
        UnitTests --> ToolTests["MCP Tool Tests"]
        UnitTests --> ModelTests["Data Model Tests"]
        
        IntegrationTests --> E2ETests["End-to-End Tests"]
        
        CDBSessionTests -->|"Mocks"| CDBProcess["CDB.exe Process"]
        ToolTests -->|"Mocks"| MCPServer["MCP Server Interface"]
        E2ETests -->|"Uses"| RealCDB["Actual CDB.exe"]
    end
```

Sources: [pyproject.toml:29-31]()

### Writing Tests

Tests follow the standard pytest convention:

1. Test files should be named `test_*.py`
2. Test functions should be prefixed with `test_`
3. Use pytest fixtures for common setup and teardown
4. Mock external dependencies where appropriate

### Mocking CDB Process

For unit testing the `CDBSession` class without requiring an actual CDB process:

```mermaid
classDiagram
    class MockCDBProcess {
        +communicate() tuple
        +poll() int
        +wait() int
        +stdout pipe
        +stdin pipe
    }
    
    class CDBSessionTest {
        +test_send_command()
        +test_shutdown()
        +test_timeout_handling()
    }
    
    CDBSessionTest --> MockCDBProcess : uses
```

## Working with Large Files

Crash dump files are typically large binary files. The repository uses Git Large File Storage (LFS) to manage these files efficiently.

### Setting Up Git LFS

1. Install Git LFS:
   ```bash
   git lfs install
   ```

2. The repository should already have LFS configured for `.dmp` files as indicated by patterns in `.gitattributes`

### File Management Workflow

```mermaid
flowchart TD
    Dev["Developer"] -->|"1. Add dump file"| GitAdd["git add file.dmp"]
    GitAdd -->|"2. Git LFS processes file"| LFS["Git LFS"]
    LFS -->|"3. Stores pointer in repo"| Repo["Repository"]
    LFS -->|"4. Stores actual file in LFS"| Storage["LFS Storage"]
    
    Dev -->|"5. Clone/Pull"| GitClone["git clone/pull"]
    GitClone -->|"6. Downloads LFS pointers"| Pointers["LFS Pointers"]
    Pointers -->|"7. Downloads actual files when needed"| Files["Actual Dump Files"]
```

Sources: [.gitignore:1-175]()

### Best Practices for Large Files

1. **Add test data selectively**: Only add the minimal dump files needed for testing
2. **Use small synthetic dumps**: When possible, create small test dumps rather than using large real-world ones
3. **Git LFS awareness**: Be aware that `.dmp` files are stored in LFS when working with the repository
4. **Clean up**: Remove unused large files promptly to keep the repository size manageable

## Contributing Guidelines

When contributing to the repository:

1. **Follow coding standards**: Use a consistent style with the existing codebase
2. **Document your code**: Add docstrings and comments where appropriate
3. **Write tests**: Ensure your code is covered by tests
4. **Keep the scope narrow**: Pull requests should address a single concern
5. **Update documentation**: Ensure documentation reflects your changes

### Licensing

All contributions should comply with the MIT License as specified in the [LICENSE]() file.

```mermaid
graph TD
    subgraph "Development to Contribution Flow"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Branch["Create Feature Branch"]
        Branch --> Develop["Implement Changes"]
        Develop --> Test["Run Tests"]
        Test -->|"Tests Pass"| PR["Create Pull Request"]
        Test -->|"Tests Fail"| Develop
        PR --> Review["Code Review"]
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["Merge to main"]
    end
```

Sources: [LICENSE:1-22](), [pyproject.toml:1-33]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides detailed instructions for setting up a development environment for contributing to the MCP server for WinDBG. It covers the necessary prerequisites, repository setup, Python environment configuration, and development tools required to effectively work on the codebase.

For information about running tests in this environment, see [Testing](#5.2). For guidance on working with crash dump files in development, see [Working with Large Files](#5.3).

## Prerequisites

Before setting up the development environment, ensure you have the following prerequisites installed:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python      | ≥ 3.10  | Runtime environment |
| Git         | Latest  | Version control |
| WinDBG/CDB  | Latest  | Windows Debugger (for testing) |
| VS Code     | Latest  | Recommended IDE |

Additionally, you'll need:
- Basic knowledge of Python development
- Familiarity with Windows debugging concepts (for functional testing)
- A Windows system (for running WinDBG/CDB)

Sources: [pyproject.toml:6]()

## Repository Setup

To set up the repository for development:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Configure Git LFS"]
    B --> C["Install Development Dependencies"]
    C --> D["Configure IDE"]
    D --> E["Verify Setup"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/svnscha/mcp-windbg.git
   cd mcp-windbg
   ```

2. **Configure Git LFS** (Large File Storage) for managing crash dump files:
   ```bash
   git lfs install
   git lfs pull
   ```

3. **Verify the repository structure** to ensure everything was properly cloned.

Sources: [.gitignore]()

## Python Environment Setup

The project uses standard Python development tools. Below is a diagram showing the relationship between development components:

```mermaid
graph TD
    subgraph "Development Environment"
        PY["Python ≥3.10"] --> VENV["Virtual Environment"]
        VENV --> DEPS["Project Dependencies"]
        DEPS --> MCP["MCP ≥1.1.3"]
        DEPS --> PYDANTIC["Pydantic ≥2.0.0"]
        VENV --> DEV_DEPS["Development Dependencies"]
        DEV_DEPS --> PYTEST["pytest ≥7.0.0"]
    end

    subgraph "External Components"
        WINDBG["WinDBG/CDB"]
        SYMBOLS["Symbol Server"]
    end

    VENV --> CODEBASE["mcp-server-windbg Codebase"]
    CODEBASE --> WINDBG
    WINDBG --> SYMBOLS
```

Follow these steps to set up your Python environment:

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Unix/macOS:
   source venv/bin/activate
   ```

2. **Install project dependencies**:
   ```bash
   pip install -e .
   ```

3. **Install development dependencies**:
   ```bash
   pip install -e ".[test]"
   ```

Sources: [pyproject.toml:17-20](), [pyproject.toml:32-33]()

## VS Code Configuration

VS Code is the recommended IDE for development. The repository includes preconfigured settings for VS Code that enable pytest integration.

1. **Open the project in VS Code**:
   ```bash
   code .
   ```

2. **Install recommended extensions**:
   - Python extension
   - Pylance (for enhanced static type checking)
   - Git Graph (for repository visualization)
   - MagicPython (for improved Python syntax highlighting)

3. **VS Code is already configured** with settings for pytest:

```json
{
    "python.testing.pytestArgs": [
        "tests"
    ],
    "python.testing.unittestEnabled": false,
    "python.testing.pytestEnabled": true
}
```

Sources: [.vscode/settings.json:1-7]()

## Project Structure

The following diagram illustrates the key components of the development environment and how they interact with the codebase:

```mermaid
graph TD
    subgraph "Development Environment Components"
        VS["VS Code IDE"] --> PY_EXT["Python Extension"]
        VS --> PYTEST_EXT["Pytest Extension"]
        VS --> GIT_EXT["Git Extensions"]
    end

    subgraph "Project Structure"
        SRC["src/"]
        TESTS["tests/"]
        CONFIG["pyproject.toml"]
        GIT_CONFIG[".gitignore/.gitattributes"]
    end

    subgraph "Runtime Components"
        MCP_SERVER["mcp_server_windbg.py"]
        CDB_SESSION["CDBSession Class"]
        MCP_TOOLS["MCP Tools"]
    end

    VS --> SRC
    VS --> TESTS
    VS --> CONFIG
    SRC --> MCP_SERVER
    SRC --> CDB_SESSION
    SRC --> MCP_TOOLS
    TESTS --> MCP_SERVER
    TESTS --> CDB_SESSION
    TESTS --> MCP_TOOLS
```

Sources: [pyproject.toml:1-33](), [.vscode/settings.json:1-7]()

## Development Workflow

The typical development workflow follows these steps:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "VS Code"
    participant Git as "Git Repository"
    participant Test as "Pytest Framework"
    participant MCP as "MCP Server"
    participant CDB as "WinDBG/CDB"

    Dev->>IDE: Make code changes
    Dev->>Test: Run unit tests
    Test->>MCP: Test MCP server components
    Test->>CDB: Test CDB integration
    CDB-->>Test: Return test results
    Test-->>Dev: Report test status
    Dev->>Git: Commit changes
    Git-->>Dev: Confirm commit
    Dev->>Git: Push to remote
    Git-->>Dev: Confirm push
```

Follow these steps for development:

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** to the codebase.

3. **Run tests** to ensure everything works correctly:
   ```bash
   pytest
   ```

4. **Commit and push** your changes:
   ```bash
   git add .
   git commit -m "Description of your changes"
   git push origin feature/your-feature-name
   ```

5. **Create a pull request** for code review.

Sources: [pyproject.toml:29-30](), [.vscode/settings.json:1-7]()

## Configuring WinDBG/CDB for Development

To test the MCP server with WinDBG/CDB during development:

1. **Install WinDBG/CDB** from the Windows SDK or Windows Store.

2. **Set up symbol path** for debugging:
   ```bash
   set _NT_SYMBOL_PATH=srv*c:\symbols*https://msdl.microsoft.com/download/symbols
   ```

3. **Configure the path to CDB** in your development environment if needed.

4. **Obtain test crash dumps** for development testing.

Sources: [pyproject.toml:1-33]()

## Troubleshooting Development Issues

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| Package dependencies not found | Run `pip install -e .` to install development dependencies |
| Tests failing with path errors | Ensure WinDBG/CDB is in your PATH or correctly configured |
| Import errors | Verify virtual environment is activated |
| Git LFS issues | Run `git lfs pull` to download large files |

Sources: [.gitignore:1-175](), [pyproject.toml:17-20]()

## Conclusion

With the development environment set up correctly, you can now contribute to the MCP server for WinDBG. The environment includes all necessary tools to develop, test, and verify your changes before submitting them for integration.

For specific guidance on running tests, refer to the [Testing](#5.2) wiki page. For information about working with large crash dump files, see the [Working with Large Files](#5.3) wiki page.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [src/mcp_server_windbg/tests/test_cdb.py](src/mcp_server_windbg/tests/test_cdb.py)

</details>



This document covers the testing framework and methodology used in the mcp-windbg project. It explains how to set up a testing environment, run existing tests, and write new tests for the MCP server components, with a primary focus on testing CDB session interactions.

For information about development environment setup, see [Development Environment Setup](#5.1). For details on working with large test dump files, see [Working with Large Files](#5.3).

## Testing Framework

The mcp-windbg project uses pytest as its testing framework. Tests are organized in the `tests` directory and primarily focus on verifying the functionality of the `CDBSession` class, which is the core component responsible for interacting with the Windows Debugger (CDB.exe).

```mermaid
graph TD
    subgraph "Testing Framework"
        Pytest["pytest"]
        TestFiles["test_cdb.py"]
        VSCode["VS Code Test Runner"]
    end
    
    subgraph "System Under Test"
        CDBSession["CDBSession Class"]
        CDBProcess["CDB.exe Process"]
        DumpFile["Crash Dump Files (.dmp)"]
    end
    
    Pytest --> TestFiles
    VSCode --> Pytest
    TestFiles --> CDBSession
    CDBSession --> CDBProcess
    CDBProcess --> DumpFile
```

Sources: [.vscode/settings.json:1-7](), [src/mcp_server_windbg/tests/test_cdb.py:1-5]()

## Test Environment Setup

### VS Code Configuration

The repository includes VS Code settings that configure the built-in test runner to use pytest:

```json
{
    "python.testing.pytestArgs": [
        "tests"
    ],
    "python.testing.unittestEnabled": false,
    "python.testing.pytestEnabled": true
}
```

This allows you to run and debug tests directly from the VS Code interface.

Sources: [.vscode/settings.json:1-7]()

### Test Data

Tests require a Windows crash dump file for execution. The test suite looks for a specific test dump:

```
tests/dumps/DemoCrash1.exe.7088.dmp
```

If this file isn't found, tests will be skipped with an appropriate message.

Sources: [src/mcp_server_windbg/tests/test_cdb.py:6-7]()

### Prerequisites

To run the tests, you need:

1. **CDB Executable**: The tests look for CDB.exe in default installation paths
2. **Test Dump Files**: Sample crash dumps must be available in the specified location

The test setup includes checks for these prerequisites and will skip tests if they're not met:

```python
if not os.path.exists(TEST_DUMP_PATH):
    pytest.skip("Test dump file not found")

if not any(os.path.exists(path) for path in DEFAULT_CDB_PATHS):
    pytest.skip("CDB executable not found")
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:9-15]()

## Test Structure and Organization

The test suite is organized into focused test functions that verify specific aspects of the `CDBSession` functionality:

| Test Function | Purpose |
|---------------|---------|
| `test_basic_cdb_command()` | Tests basic command execution with CDB |
| `test_command_sequence()` | Tests execution of multiple commands in sequence |
| `test_module_inspection()` | Tests module listing and detailed inspection |
| `test_thread_context()` | Tests thread selection and register inspection |

All tests follow a similar pattern:

```mermaid
sequenceDiagram
    participant "Test Function" as Test
    participant "setup_cdb_session()" as Setup
    participant "CDBSession" as Session
    participant "CDB.exe" as CDB
    
    Test->>+Setup: Create test session
    Setup->>+Session: Initialize CDBSession
    Session->>+CDB: Start CDB process with dump
    CDB-->>-Session: Ready for commands
    Setup-->>-Test: Return session
    
    rect rgb(240, 240, 240)
        Note over Test,CDB: Test-specific command execution
        Test->>+Session: send_command("command")
        Session->>+CDB: Execute command
        CDB-->>-Session: Return output
        Session-->>-Test: Return parsed output
        Test->>Test: Assert expected results
    end
    
    Test->>+Session: shutdown()
    Session->>+CDB: Terminate process
    CDB-->>-Session: Process terminated
    Session-->>-Test: Session closed
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:23-116]()

## Test Helper Functions

The tests use a helper function `setup_cdb_session()` that handles the common setup tasks:

1. Checking for the test dump file
2. Verifying CDB executable availability
3. Creating and initializing a `CDBSession`

This simplifies test implementation and ensures consistent setup across all tests.

```python
def setup_cdb_session():
    """Helper function to create a CDB session"""
    if not os.path.exists(TEST_DUMP_PATH):
        pytest.skip("Test dump file not found")
    
    if not any(os.path.exists(path) for path in DEFAULT_CDB_PATHS):
        pytest.skip("CDB executable not found")
        
    return CDBSession(
        dump_path=TEST_DUMP_PATH,
        timeout=20,
        verbose=True
    )
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:9-21]()

## Test Cases

### Basic Command Execution

The `test_basic_cdb_command()` function tests that the CDBSession can correctly execute a simple command and parse the response:

```python
def test_basic_cdb_command():
    """Test basic CDB command execution"""
    session = setup_cdb_session()
    try:
        output = session.send_command("version")
        assert len(output) > 0
        assert any("Microsoft (R) Windows Debugger" in line for line in output)
    finally:
        session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:23-31]()

### Command Sequence Execution

The `test_command_sequence()` function verifies that multiple commands can be executed in sequence:

```python
def test_command_sequence():
    """Test multiple commands in sequence"""
    session = setup_cdb_session()
    try:
        # Basic command sequence
        commands = ["version", ".sympath", "!analyze -v", "lm", "~"]
        results = []
        
        for cmd in commands:
            output = session.send_command(cmd)
            results.append((cmd, output))
            assert len(output) > 0
        
        # Check expected output patterns
        assert any("Microsoft (R) Windows Debugger" in line for line in results[0][1])
        assert any("Symbol search path is:" in line for line in results[1][1])
        assert any("start" in line.lower() for line in results[3][1])
    finally:
        session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:33-51]()

### Module Inspection

The `test_module_inspection()` function tests the ability to list and inspect loaded modules:

```python
def test_module_inspection():
    """Test module inspection capabilities"""
    session = setup_cdb_session()
    try:
        # Get module list
        modules_output = session.send_command("lm")
        
        # Find a common Windows module
        target_modules = ['ntdll', 'kernel32']
        module_name = None
        
        for target in target_modules:
            for line in modules_output:
                if target in line.lower():
                    parts = line.split()
                    for part in parts:
                        if target in part.lower():
                            module_name = part
                            break
                    if module_name:
                        break
            if module_name:
                break
        
        assert module_name is not None
        
        # Get module details
        module_info = session.send_command(f"lmv m {module_name}")
        assert len(module_info) > 0
        assert any(module_name.lower() in line.lower() for line in module_info)
        
        # Get stack info
        stack_info = session.send_command("k 5")
        assert len(stack_info) > 0
    finally:
        session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:53-88]()

### Thread Context Operations

The `test_thread_context()` function verifies thread enumeration, selection, and register inspection:

```python
def test_thread_context():
    """Test thread context operations"""
    session = setup_cdb_session()
    try:
        # Get thread list
        thread_list = session.send_command("~")
        
        # Select first thread
        thread_id = "0"
        for line in thread_list:
            if line.strip().startswith("#"):
                parts = line.split()
                if len(parts) > 1:
                    thread_id = parts[1].strip(":")
                    break
        
        # Switch to thread and check registers
        session.send_command(f"~{thread_id}s")
        registers = session.send_command("r")
        assert len(registers) > 0
        assert any("eax" in line.lower() or "rax" in line.lower() for line in registers)
        
        # Check stack trace
        stack = session.send_command("k")
        assert len(stack) > 0
    finally:
        session.shutdown()
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:90-116]()

## Running Tests

Tests can be run in several ways:

### Using VS Code

The repository is configured to work with VS Code's built-in test explorer:

1. Open the command palette (Ctrl+Shift+P)
2. Select "Python: Discover Tests"
3. Open the Testing panel (flask icon in the sidebar)
4. Click the play button to run all tests, or run individual tests

### Using Command Line

Run all tests:
```
pytest tests/
```

Run a specific test file:
```
pytest src/mcp_server_windbg/tests/test_cdb.py
```

Run a specific test function:
```
pytest src/mcp_server_windbg/tests/test_cdb.py::test_basic_cdb_command
```

Sources: [src/mcp_server_windbg/tests/test_cdb.py:118-119]()

## Writing New Tests

When creating new tests for the MCP server, follow these guidelines:

### Test Structure Pattern

```mermaid
flowchart TD
    A["1. Setup\nUse setup_cdb_session()"] --> B["2. Execute\nCall session.send_command()"]
    B --> C["3. Verify\nUse assertions to check results"]
    C --> D["4. Cleanup\nCall session.shutdown()"]
    
    subgraph "Try-Finally Pattern"
        E["try:
    # Test logic
finally:
    session.shutdown()"]
    end
```

1. **Setup**: Use the `setup_cdb_session()` helper to create a session
2. **Execute**: Send commands to the CDB session
3. **Verify**: Assert expected patterns in the output
4. **Cleanup**: Always use a `try-finally` block to ensure the session is shut down

### Test Naming Conventions

- Name test files with the prefix `test_`
- Name test functions with the prefix `test_`
- Include descriptive docstrings that explain what each test verifies

### Handling External Dependencies

Tests with external dependencies should use pytest's skip mechanism to handle missing prerequisites:

```python
if not os.path.exists(required_file):
    pytest.skip("Required file not found")
```

This ensures tests fail gracefully when required files or tools are not available.

Sources: [src/mcp_server_windbg/tests/test_cdb.py:9-15]()

## Test Coverage

Current test coverage focuses on the core functionality of the `CDBSession` class, including:

- Basic command execution
- Multiple command sequences
- Module inspection
- Thread context operations

When adding new features to the MCP server, ensure appropriate tests are added to verify the functionality.

---

# Page: Working with Large Files

# Working with Large Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp](src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp)

</details>



This page explains how crash dump files are managed in the mcp-windbg repository using Git Large File Storage (Git LFS). Crash dump files are typically several megabytes or larger in size, which can make traditional Git operations slow and inefficient. This document covers the setup, usage, and best practices for working with these large files in the project.

For information about analyzing crash dumps, see [Working with Crash Dumps](#3.2).

## What is Git LFS and Why We Need It

Git repositories face challenges when storing large binary files such as crash dumps. These files can:
- Bloat repository size, making clones and fetches time-consuming
- Degrade Git performance as they change frequently
- Consume excessive storage when versioned

Git LFS solves these problems by storing pointers to large files in the repository while the actual content is stored on a separate server.

## How Git LFS is Configured in the Repository

The mcp-windbg repository is configured to use Git LFS for managing crash dump files through the `.gitattributes` file.

```
*.dmp filter=lfs diff=lfs merge=lfs -text
```

This configuration tells Git to:
- Track all files with the `.dmp` extension using LFS
- Apply LFS filtering for these files during Git operations
- Use LFS-specific diff and merge strategies

Sources: [.gitattributes:1-2]()

## Example of an LFS-tracked Dump File

Below is an example of how a crash dump file appears in the repository:

```
version https://git-lfs.github.com/spec/v1
oid sha256:671393cd490a447e6cfcc1f171aba0b9429f75296b5099cef2112fb06315c536
size 8190443
```

This is the LFS pointer file that Git stores in the repository. It contains:
- The LFS version specification
- A SHA-256 hash of the actual file content
- The size of the actual file in bytes

Sources: [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp:1-4]()

## Git LFS Workflow

```mermaid
flowchart TD
    A["Developer clones repository"] --> B["Git LFS automatically<br/>installed/configured"]
    B --> C["Developer works with<br/>.dmp files normally"]
    
    subgraph "Git Operations"
        D["git add file.dmp"] --> E["Git LFS intercepts add<br/>operation"]
        E --> F["Actual .dmp file<br/>uploaded to LFS storage"]
        F --> G["Pointer file committed<br/>to Git repository"]
    end
    
    C --> D
    G --> H["Other developers pull<br/>repository"]
    H --> I["Git LFS automatically<br/>downloads actual .dmp<br/>files when needed"]
```

Sources: [.gitattributes:1-2](), [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp:1-4]()

## Setting Up Git LFS for Development

To work with the mcp-windbg repository, you need to install and configure Git LFS:

1. **Install Git LFS**
   - On Windows: `winget install --id GitHub.GitLFS` or download from https://git-lfs.github.com/
   - On macOS: `brew install git-lfs`
   - On Linux: `apt-get install git-lfs` or equivalent for your distribution

2. **Enable Git LFS**
   ```
   git lfs install
   ```

3. **Clone the repository**
   ```
   git clone https://github.com/svnscha/mcp-windbg.git
   ```

4. **Verify LFS is working correctly**
   ```
   git lfs status
   ```

## Repository Structure for Dump Files

```mermaid
graph TD
    R["mcp-windbg repository"] --> S["src"]
    S --> T["mcp_server_windbg"]
    T --> U["tests"]
    U --> V["dumps/"]
    V --> W["DemoCrash1.exe.7088.dmp<br/>(LFS pointer)"]
    
    W -.-> LFS["Git LFS Storage"]
    LFS -.-> X["Actual dump file<br/>(8,190,443 bytes)"]
    
    style W fill:white,stroke:black
    style X fill:white,stroke:black
    style LFS fill:white,stroke:black
```

Sources: [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp:1-4]()

## Working with Dump Files in the Project

When using the mcp-windbg tools, dump files are processed through the CDBSession class, which handles the interaction with the CDB debugger. The MCP server exposes tools to open, analyze, and close these dump files.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git with LFS"
    participant MCP as "MCP Server"
    participant CDB as "CDBSession"
    
    Dev->>Git: git clone repository
    Git->>Dev: Repository with LFS pointers
    Dev->>Git: LFS automatically fetches .dmp files
    Git->>Dev: Actual .dmp files downloaded
    
    Dev->>MCP: Use open_windbg_dump tool
    MCP->>CDB: Create CDBSession with dump path
    CDB->>MCP: Session created, ready for analysis
    
    Note over Dev,CDB: Analysis workflow continues...
```

Sources: [src/mcp_server_windbg/tests/dumps/DemoCrash1.exe.7088.dmp:1-4](), [.gitattributes:1-2]()

## Best Practices for Working with Dump Files

| Practice | Description |
|----------|-------------|
| **Avoid unnecessary commits** | Only commit crash dumps that are needed for testing or documentation |
| **Use descriptive filenames** | Name dump files clearly with relevant information (e.g., application name, process ID) |
| **Document dump files** | Add comments or documentation explaining the purpose and content of each dump file |
| **Clean up unused files** | Remove outdated or unnecessary dump files to keep the repository lean |
| **Test with varied dumps** | Include a diversity of dump types for comprehensive testing |
| **Consider memory usage** | Be aware that working with multiple large dumps simultaneously may require significant RAM |

## Common Git LFS Commands

| Command | Description |
|---------|-------------|
| `git lfs install` | Set up Git LFS for your user account |
| `git lfs track "*.dmp"` | Configure Git to track .dmp files with LFS (already done in repository) |
| `git lfs ls-files` | List all files tracked by Git LFS in the repository |
| `git lfs status` | Show the status of Git LFS files |
| `git lfs fetch` | Download LFS content from remote |
| `git lfs pull` | Update local LFS files with the latest remote content |
| `git lfs prune` | Delete local LFS files no longer referenced by Git |

## Troubleshooting

When working with Git LFS and dump files, you might encounter these common issues:

| Issue | Solution |
|-------|----------|
| **Slow downloads** | Check your internet connection or use `git lfs fetch --recent` to download only recent files |
| **"Smudge" errors** | Run `git lfs install` followed by `git lfs pull` |
| **Out of disk space** | Use `git lfs prune` to clean up unreferenced LFS objects |
| **LFS objects not downloading** | Verify authentication credentials for the LFS server |
| **File corruption** | Reset the file with `git checkout -- file.dmp` to fetch a clean copy |

## Conclusion

Git LFS enables efficient management of large crash dump files in the mcp-windbg repository. By storing only pointers in the main repository and the actual content in separate storage, Git operations remain fast while still providing access to these essential test files when needed.

When working with the project, the Git LFS management is largely transparent once properly set up, allowing developers to focus on using the dump files for debugging and analysis rather than worrying about repository size and performance.