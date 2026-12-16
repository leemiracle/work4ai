<!-- source: DeepWiki mcp.deepwiki.com · repo ant4g0nist/lisa.py · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)

</details>



## Purpose and Scope

`lisa.py` is a comprehensive LLDB extension tailored for exploit development, binary auditing, and AI-assisted debugging [README.md:1-12, lisa.py:1-48]. It transforms LLDB into a specialized platform for security researchers and reverse engineers by providing rich context displays, automated crash classification, architecture-aware disassembly, and a Model Context Protocol (MCP) server bridge that allows LLMs like Claude to interact directly with debugging sessions [README.md:1-12, lisa.py:116-128]. 

This parent page provides a high-level architectural map of the system and links to detailed child pages for installation, setup, and repository structure.

Sources: `README.md:1-12`, `lisa.py:1-48`

---

## Architectural Overview

The architecture bridges natural language AI clients with low-level LLDB debugging primitives. An external MCP bridge process (`lldb_mcp.py`) translates Model Context Protocol requests into JSON-RPC calls, communicating with an embedded HTTP server running inside the LLDB process (`lisa.py`) [README.md:7-13].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Claude["ClaudeDesktop"] -->|MCPRequests| FastMCP["FastMCPServer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FastMCP -->|PythonAPI| Bridge["lldb_mcp.py"]
        Bridge -->|JSON-RPC| Handler["JSONRPCHandler"]
        Handler -->|HTTPPort13338| Lisa["lisa.py"]
        Lisa -->|LLDBPythonAPI| Target["SBTarget"]
    end
```

Sources: `README.md:43-90`, `lisa.py:1-50`

---

## Subsystem Architecture

The codebase is organized into modular components handling command parsing, binary inspection, architecture abstraction, and AI integration:

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Core["lisa.py"] --> Cmd["LLDBCommand"]
        Core --> Arch["AARCH64 / X8664"]
        Core --> Mach["Mach-O Parser"]
        Core --> MCP["MCP Server"]
        MCP --> Gen["server_generated.py"]
        Gen --> BridgeCode["lldb_mcp.py"]
    end
```

- **Command Framework**: Registers custom interactive LLDB commands using an `LLDBCommand` base class and option parsing [lisa.py:1-50].
- **Architecture Abstraction**: Provides unified register access and Capstone-based decoding for `AARCH64` and `X8664` architectures [lisa.py:119-124].
- **Binary Inspection**: Parses Mach-O headers, load commands, and performs security audits (`checksec`) [lisa.py:1-243].
- **AI Integration**: Exposes debugger methods over HTTP and JSON-RPC, wrapped by `lldb_mcp.py` and `server_generated.py` [README.md:7-13].

Sources: `README.md:7-13`, `lisa.py:1-128`

---

## Child Pages

For detailed information on specific subsystems and setup procedures, refer to the following child pages:

- [Installation and Setup](#1.1) — Detailed instructions for installing `lisa.py` into LLDB via `.lldbinit`, installing dependencies (`capstone`, `fastmcp`), and configuring Claude Desktop [README.md:14-90].
- [Repository Layout and Licensing](#1.2) — A complete tour of the repository layout (`lisa.py`, `lldb_mcp.py`, `server_generated.py`, `tests/`, `resources/`), ignore rules, and the Apache-2.0 license [README.md:135-142].

Sources: `README.md:14-90`, `README.md:135-142`

---

