<!-- source: DeepWiki mcp.deepwiki.com · repo svnscha/mcp-windbg · page 3 Usage Guide · fetched 2026-11-16 -->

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

