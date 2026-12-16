<!-- source: DeepWiki mcp.deepwiki.com · repo fdrechsler/mcp-server-idapro · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_remote_server.py](ida_remote_server.py)
- [idaremoteclient.ts](idaremoteclient.ts)
- [image.png](image.png)
- [index.ts](index.ts)

</details>



## Purpose and Scope

This document provides an overview of the IDA Pro MCP Server system, which enables AI assistants to interact with IDA Pro for reverse engineering and binary analysis tasks through the Model Context Protocol (MCP). The system acts as a bridge between AI assistants and IDA Pro's powerful disassembly and analysis capabilities.

For detailed installation instructions, see [Installation and Setup](#2). For component-specific documentation, see [Components](#4). For development information, see [Development](#5).

## System Architecture

The IDA Pro MCP Server implements a three-tier architecture that provides secure, type-safe communication between AI assistants and IDA Pro:

```mermaid
graph TB
    subgraph "AI_Layer" ["AI Assistant Layer"]
        LLM["AI Assistant/LLM"]
    end
    
    subgraph "Node_Environment" ["Node.js Environment"]
        MCP_Server["MCP Server<br/>(IdaServer class)<br/>index.ts"]
        IDA_Client["IDARemoteClient<br/>idaremoteclient.ts"]
        MongoDB["MongoDB<br/>strings database"]
    end
    
    subgraph "IDA_Environment" ["IDA Pro Environment"]
        HTTP_Plugin["RemoteControlHandler<br/>ida_remote_server.py"]
        IDA_Pro["IDA Pro Application"]
    end
    
    LLM -->|"MCP Protocol<br/>CallToolRequestSchema"| MCP_Server
    MCP_Server -->|"Type-safe calls"| IDA_Client
    MCP_Server -->|"Direct MongoDB queries<br/>text search only"| MongoDB
    IDA_Client -->|"HTTP requests<br/>127.0.0.1:9045"| HTTP_Plugin
    HTTP_Plugin -->|"idaapi.execute_sync<br/>Thread-safe execution"| IDA_Pro
```

**System Architecture Diagram**

The architecture ensures security through localhost-only communication ([ida_remote_server.py:28]()) and thread-safe execution of IDA Pro operations ([ida_remote_server.py:155]()).

Sources: [index.ts:174-199](), [idaremoteclient.ts:255-268](), [ida_remote_server.py:27-42]()

## Component Overview

The system consists of three primary components that work together to provide AI assistants with access to IDA Pro's functionality:

| Component | File | Purpose | Key Classes/Functions |
|-----------|------|---------|----------------------|
| **MCP Server** | `index.ts` | Main interface for AI assistants | `IdaServer`, `CallToolRequestSchema` handlers |
| **IDA Remote Client** | `idaremoteclient.ts` | Type-safe HTTP client for IDA Pro | `IDARemoteClient`, interface definitions |
| **IDA Plugin** | `ida_remote_server.py` | HTTP server within IDA Pro | `RemoteControlHandler`, endpoint implementations |

### MCP Server (`IdaServer`)

The `IdaServer` class ([index.ts:174]()) implements the Model Context Protocol server and exposes reverse engineering tools to AI assistants. It handles tool registration ([index.ts:202]()) and request routing ([index.ts:422]()).

### IDA Remote Client (`IDARemoteClient`)

The TypeScript client ([idaremoteclient.ts:255]()) provides type-safe methods for communicating with the IDA Pro plugin, including timeout handling ([idaremoteclient.ts:256-257]()) and error management ([idaremoteclient.ts:575-580]()).

### IDA Remote Control Plugin (`RemoteControlHandler`)

The Python plugin ([ida_remote_server.py:43]()) creates an HTTP server within IDA Pro that safely executes operations using `idaapi.execute_sync` for thread safety ([ida_remote_server.py:155]()).

Sources: [index.ts:174-199](), [idaremoteclient.ts:255-268](), [ida_remote_server.py:43-78]()

## Communication Protocol

The system uses a layered communication protocol that ensures type safety and security:

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant MCP as "IdaServer<br/>(index.ts)"
    participant Client as "IDARemoteClient<br/>(idaremoteclient.ts)"
    participant Plugin as "RemoteControlHandler<br/>(ida_remote_server.py)"
    participant IDA as "IDA Pro"
    participant DB as "MongoDB<br/>strings collection"
    
    AI->>+MCP: "CallToolRequestSchema<br/>(run_ida_command)"
    
    alt Text Search Tool
        MCP->>+DB: "MongoDB query<br/>newRegex pattern"
        DB-->>-MCP: "String results array"
    else Other Tools
        MCP->>+Client: "executeScript()<br/>searchForImmediateValue()"
        Client->>+Plugin: "HTTP POST/GET<br/>localhost:9045/api/*"
        Plugin->>+IDA: "_execute_in_main_thread()<br/>idaapi.execute_sync()"
        IDA-->>-Plugin: "Analysis results"
        Plugin-->>-Client: "JSON response"
        Client-->>-MCP: "Typed response"
    end
    
    MCP-->>-AI: "MCP tool response"
```

**Communication Flow Diagram**

The protocol ensures all IDA Pro API calls execute on the main thread ([ida_remote_server.py:155]()) and provides specialized handling for text searches via MongoDB ([index.ts:528-551]()).

Sources: [index.ts:422-858](), [idaremoteclient.ts:557-617](), [ida_remote_server.py:155-183]()

## Tool Interface

The MCP server exposes specialized reverse engineering tools to AI assistants through the `CallToolRequestSchema` handler:

```mermaid
graph LR
    subgraph "MCP_Tools" ["MCP Tools (AI Interface)"]
        T1["run_ida_command"]
        T2["search_immediate_value"]
        T3["search_text"]
        T4["search_byte_sequence"]
        T5["get_disassembly"]
        T6["get_functions"]
        T7["get_exports"]
        T8["get_strings"]
        T9["search_in_names"]
        T10["get_xrefs_to"]
        T11["get_xrefs_from"]
    end
    
    subgraph "Implementation_Layer" ["Implementation Layer"]
        I1["executeScript()"]
        I2["searchForImmediateValue()"]
        I3["MongoDB collection.find()"]
        I4["searchForByteSequence()"]
        I5["getDisassembly()"]
        I6["getFunctions()"]
        I7["getExports()"]
        I8["getStrings()"]
        I9["searchInNames()"]
        I10["getXrefsTo()"]
        I11["getXrefsFrom()"]
    end
    
    subgraph "IDA_APIs" ["IDA Pro APIs"]
        A1["exec() with idaapi globals"]
        A2["idautils.Functions()"]
        A3["Direct regex search"]
        A4["idc.find_binary()"]
        A5["idaapi.decode_insn()"]
        A6["idautils.Functions()"]
        A7["idautils.Entries()"]
        A8["idautils.Strings()"]
        A9["idautils.Names()"]
        A10["idautils.XrefsTo()"]
        A11["idautils.XrefsFrom()"]
    end
    
    T1 --> I1 --> A1
    T2 --> I2 --> A2
    T3 --> I3 --> A3
    T4 --> I4 --> A4
    T5 --> I5 --> A5
    T6 --> I6 --> A6
    T7 --> I7 --> A7
    T8 --> I8 --> A8
    T9 --> I9 --> A9
    T10 --> I10 --> A10
    T11 --> I11 --> A11
```

**Tool Implementation Mapping**

Each MCP tool corresponds to specific implementation methods and underlying IDA Pro APIs. The `search_text` tool uses a specialized MongoDB backend for performance ([index.ts:528-551]()).

Sources: [index.ts:202-418](), [idaremoteclient.ts:274-550](), [ida_remote_server.py:185-894]()

## Security Model

The system implements multiple security layers to protect against unauthorized access and ensure safe script execution:

### Network Security
- HTTP server binds only to `DEFAULT_HOST = "127.0.0.1"` ([ida_remote_server.py:28]())
- No remote network access allowed by default
- Request timeout protection ([idaremoteclient.ts:249](), [ida_remote_server.py:47]())

### Script Execution Safety
- All IDA Pro operations use `_execute_in_main_thread()` ([ida_remote_server.py:155]()) 
- Automatic UI prompt suppression ([ida_remote_server.py:290-376]())
- Script size limits (1MB maximum) ([ida_remote_server.py:436]())
- Execution timeout (10 seconds) ([ida_remote_server.py:423-429]())
- Sandboxed execution environment with controlled globals ([ida_remote_server.py:270-278]())

### Thread Safety
The plugin ensures thread-safe execution by routing all IDA API calls through the main thread using `idaapi.execute_sync()` ([ida_remote_server.py:155]()).

Sources: [ida_remote_server.py:27-42](), [ida_remote_server.py:267-521](), [idaremoteclient.ts:244-250]()

---

