<!-- source: DeepWiki mcp.deepwiki.com · repo svnscha/mcp-windbg · page 1 Overview · fetched 2026-11-16 -->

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

