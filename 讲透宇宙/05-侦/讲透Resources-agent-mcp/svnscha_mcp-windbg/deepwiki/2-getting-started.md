<!-- source: DeepWiki mcp.deepwiki.com · repo svnscha/mcp-windbg · page 2 Getting Started · fetched 2026-11-16 -->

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

