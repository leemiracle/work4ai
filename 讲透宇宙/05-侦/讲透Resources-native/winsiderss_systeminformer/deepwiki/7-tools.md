<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 7 Tools · fetched 2026-11-16 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/peview/include/peview.h](tools/peview/include/peview.h)
- [tools/peview/peprp.c](tools/peview/peprp.c)
- [tools/peview/peprpwnd.c](tools/peview/peprpwnd.c)
- [tools/peview/peview.rc](tools/peview/peview.rc)
- [tools/peview/peview.vcxproj](tools/peview/peview.vcxproj)
- [tools/peview/peview.vcxproj.filters](tools/peview/peview.vcxproj.filters)
- [tools/peview/resource.h](tools/peview/resource.h)
- [tools/peview/settings.c](tools/peview/settings.c)
- [tools/simcp/CMakeLists.txt](tools/simcp/CMakeLists.txt)
- [tools/simcp/envelope.c](tools/simcp/envelope.c)
- [tools/simcp/envelope.h](tools/simcp/envelope.h)
- [tools/simcp/include/simcp.h](tools/simcp/include/simcp.h)
- [tools/simcp/main.c](tools/simcp/main.c)
- [tools/simcp/pending.c](tools/simcp/pending.c)
- [tools/simcp/pending.h](tools/simcp/pending.h)
- [tools/simcp/simcp.vcxproj](tools/simcp/simcp.vcxproj)

</details>



System Informer includes a suite of standalone tools designed to support specialized tasks such as binary analysis and build orchestration. These tools operate independently from the main System Informer application and provide functionalities ranging from detailed PE/ELF file inspection to automated build and packaging workflows, as well as an MCP broker facilitating interprocess communication for AI agents.

---

## Overview

System Informer ships with the following primary standalone tools under the `tools/` directory:

| Tool                 | Location                 | Purpose                                   | Primary Use Case                              |
|----------------------|--------------------------|-------------------------------------------|-----------------------------------------------|
| **PE Viewer**         | `tools/peview/`          | PE/ELF file inspection and analysis       | Exploring executable binaries, debugging symbols, and image properties |
| **Custom Build Tool** | `tools/CustomBuildTool/` | Build orchestration, packaging, and deployment | Automating multi-architecture builds, SDK generation, signing, and CI/CD integration |
| **simcp MCP Broker**  | `tools/simcp/`           | Stdio-to-named-pipe MCP broker            | Broker for Model Context Protocol (MCP) clients to connect to the AgentTools server |

- The **PE Viewer** provides a comprehensive user interface to view and analyze Portable Executable (PE) and ELF files. For details, see [PE Viewer](#7.1).
- The **Custom Build Tool** is a modern C# .NET command-line application that automates the entire System Informer build lifecycle. For details, see [Custom Build Tool](#7.2).
- The **simcp MCP Broker** (`simcp.exe`) acts as a bridge converting standard input/output streams into named pipe communication for MCP clients. For details, see [simcp MCP Broker](#7.3).

Sources: `tools/peview/include/peview.h:1-315](), [tools/simcp/main.c:1-50]()

---

## Tool Locations and Entry Points

Each tool maintains a dedicated entry point mapping natural language startup concepts to concrete code entities across the source tree.

Title: Tool Execution Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        PEViewer["PE Viewer Startup"]
        BuildTool["Custom Build Tool Orchestrator"]
        MCPBroker["simcp MCP Broker"]
    end

    subgraph "Code Entity Space"
        WinMainFunc["tools/peview/main.c: wWinMain()"]
        ProgMain["tools/CustomBuildTool/Program.cs: Main()"]
        SimcpMainFunc["tools/simcp/main.c: main()"]
    end

    PEViewer --> WinMainFunc
    BuildTool --> ProgMain
    MCPBroker --> SimcpMainFunc

    style PEViewer fill:#f5f5f5
    style BuildTool fill:#f5f5f5
    style MCPBroker fill:#f5f5f5
    style WinMainFunc fill:#f5f5f5
    style ProgMain fill:#f5f5f5
    style SimcpMainFunc fill:#f5f5f5
```

- **PE Viewer**: The application entry point is defined in `tools/peview/main.c`, which coordinates window initialization and property context setup via `wWinMain()`.
- **Custom Build Tool**: Initialized via the asynchronous `Main` entry point in `tools/CustomBuildTool/Program.cs`.
- **simcp MCP Broker**: Initialized via standard entry points in `tools/simcp/main.c`, managing process stdio routing.

Sources: `tools/peview/main.c:1-50](), [tools/simcp/main.c:1-40]()

---

## PE Viewer

The **PE Viewer** (`tools/peview/`) is a graphical application dedicated to deep inspection of Portable Executable (PE), ELF, PDB, and static library files. It leverages `phlib` image mapping facilities (`PH_MAPPED_IMAGE`) and modular property pages to render structural headers, sections, exports, imports, and debug data.

Title: PE Property Mapping and Dispatch
```mermaid
graph TB
    subgraph "Code Modules"
        PeProp["tools/peview/peprp.c: PvPeProperties()"]
        WindowProc["tools/peview/peprpwnd.c: PvLayoutTabWindow()"]
        Settings["tools/peview/settings.c: PvAddDefaultSettings()"]
    end

    subgraph "Analysis Subsystems"
        MappedImage["PH_MAPPED_IMAGE structure"]
        SymbolProvider["PPH_SYMBOL_PROVIDER"]
    end

    PeProp --> MappedImage
    PeProp --> SymbolProvider
    WindowProc --> PeProp
    Settings --> PeProp

    style PeProp fill:#f5f5f5
    style WindowProc fill:#f5f5f5
    style Settings fill:#f5f5f5
    style MappedImage fill:#f5f5f5
    style SymbolProvider fill:#f5f5f5
```

For complete coverage of headers, sections, imports, exports, resources, CLR metadata, debug info, and symbol viewing features, see [PE Viewer](#7.1).

Sources: `tools/peview/peprp.c:1-120](), [tools/peview/peprpwnd.c:15-100](), [tools/peview/settings.c:16-50]()

---

## Custom Build Tool

The **Custom Build Tool** (`tools/CustomBuildTool/`) is a C# .NET build automation utility responsible for compiling System Informer solutions, generating SDK headers, signing binaries, creating setup packages, and orchestrating CI/CD pipelines.

For details on solution building, dynamic configuration generation (`kphdyn.xml`), packaging, and signing, see [Custom Build Tool](#7.2).

Sources: `tools/peview/peview.vcxproj:1-60]()

---

## simcp MCP Broker

The **simcp MCP Broker** (`tools/simcp/`) provides transport translation between standard I/O streams and named pipes for Model Context Protocol (MCP) integration with AgentTools.

Title: simcp Message and Envelope Routing
```mermaid
graph TB
    subgraph "Broker Parsing Code"
        ParseEnv["tools/simcp/envelope.c: SimcpParseEnvelope()"]
        RewriteId["tools/simcp/envelope.c: SimcpRewriteEnvelopeId()"]
        PendingTbl["tools/simcp/pending.c: SimcpAddPending()"]
    end

    subgraph "Execution Logic"
        MainLoop["tools/simcp/main.c: SimcpWriteAll()"]
    end

    MainLoop --> ParseEnv
    ParseEnv --> RewriteId
    ParseEnv --> PendingTbl

    style ParseEnv fill:#f5f5f5
    style RewriteId fill:#f5f5f5
    style PendingTbl fill:#f5f5f5
    style MainLoop fill:#f5f5f5
```

- **Envelope Framing**: `SimcpParseEnvelope()` in `tools/simcp/envelope.c` parses incoming JSON-RPC messages to identify request methods, IDs, and protocol versions.
- **Pending Requests**: `SimcpAddPending()` in `tools/simcp/pending.c` tracks active requests using internal hash tables.

For full details on envelope framing protocols, pending request management, and agent connectivity, see [simcp MCP Broker](#7.3).

Sources: `tools/simcp/main.c:1-50](), [tools/simcp/envelope.c:1-40](), [tools/simcp/pending.c:44-60]()

---

## Other Utilities and Related Code

For information on other standalone utilities (`CustomSignTool`, `CustomCmdTool`, `CustomStartTool`, `GenerateZw`, and tests) as well as third-party code integration, see [Other Utilities and Third-Party Code](#7.4).

Sources: `tools/peview/peview.vcxproj.filters:1-40]()

---

**For detailed information, consult the dedicated child pages:**

- [PE Viewer](#7.1)  
- [Custom Build Tool](#7.2)  
- [simcp MCP Broker](#7.3)  
- [Other Utilities and Third-Party Code](#7.4)

---

