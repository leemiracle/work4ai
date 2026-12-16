<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [run-api.sh](run-api.sh)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java](src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/main/resources/application-api.properties](src/main/resources/application-api.properties)
- [src/main/resources/application.properties](src/main/resources/application.properties)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)

</details>



`jadx-mcp-server` provides Model Context Protocol (MCP) tooling for Android APK static analysis, wrapping the JADX (Java Android Decompiler) engine [README.md:1-4](). The system enables AI assistants like Claude to programmatically inspect APK files, decompile DEX bytecode into Java source, browse classes and methods, extract manifest components, resolve cross-references, and execute security sink sweeps [README.md:3-55](). 

To ensure stability under concurrent tool execution and maintain warm APK caches across sessions, the project employs a decoupled two-process architecture separating the MCP protocol handler from the analysis JVM [README.md:5-34]().

For detailed instructions on building, running, and configuring the environment, see [Getting Started: Build and Run](#1.1). For deep technical breakdowns of the process split and request execution flow, see [System Architecture](#1.2).

Sources: [README.md:1-55]()

---

## 1.1. Getting Started: Build and Run

The build and execution workflow involves compiling the Java JVM daemon via Maven, installing the Python virtual environment dependencies, and registering the MCP server configuration with an MCP client [README.md:71-125](). 

Projects are built using `build.sh`, which compiles the fat JAR (`target/jadx-mcp-server-1.0.0.jar`) and executes the test suites [README.md:91-103](). Configuration properties are managed through `src/main/resources/application.properties`, defining localhost binding, dynamic port assignment via `JADX_PORT`, and per-port logging paths [src/main/resources/application.properties:1-21](). The Python layer communicates with the daemon using FastMCP definitions housed in `mcp_server/jadx_mcp.py` driven by dependencies listed in `mcp_server/requirements.txt` [README.md:73]().

For comprehensive details on build scripts, dependency management, configuration parameters, log management, and MCP client wiring, see [Getting Started: Build and Run](#1.1).

Sources: [README.md:71-125](), [src/main/resources/application.properties:1-21]()

---

## 1.2. System Architecture

The system bridges natural language MCP tool interactions with heavy Java static analysis code through a decoupled two-process design [README.md:5-15](). 

### System Architecture Overview

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AI_Assistant_Claude"]
        B["MCP_Protocol_Session"]
    end

    subgraph "PythonLayer"
        C["MCP_FastMCP_Server<br/>mcp_server/jadx_mcp.py"]
        D["Daemon_Supervisor<br/>mcp_server/daemon.py"]
    end

    subgraph "JVMDaemonLayer"
        E["HTTP_Servlet<br/>JadxRestController"]
        F["API_Facade<br/>JadxApkAnalyzerAPI"]
        G["Warm_Cache_Registry<br/>AnalyzerRegistry"]
        H["Analysis_Engine<br/>JadxAnalyzerCore"]
    end

    A -->|"stdio"| B
    B -->|"ToolCall"| C
    C -->|"HTTP_REST"| E
    D -->|"Lifecycle_Supervision"| E
    E -->|"Delegates"| F
    F -->|"Manages"| G
    G -->|"Wraps"| H
```
Sources: [README.md:5-68](), [mcp_server/jadx_mcp.py:38-74](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-60]()

### Request Flow and Caching

When a tool is invoked, requests travel from the Python `JadxClient` over local HTTP to the Spring Boot REST controller `JadxRestController`, which delegates to `JadxApkAnalyzerAPI` and the `AnalyzerRegistry` [README.md:8-10](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-35](). 

### Request Execution Sequence

```mermaid
graph LR
    subgraph "Invocation"
        T["ToolCall<br/>jadx_mcp.py"]
    end

    subgraph "HTTPTransport"
        R["REST_Endpoint<br/>JadxRestController.java"]
    end

    subgraph "ExecutionFacade"
        API["API_Wrapper<br/>JadxApkAnalyzerAPI.java"]
        Reg["CacheRegistry<br/>AnalyzerRegistry.java"]
    end

    subgraph "AnalysisEngine"
        Core["CoreEngine<br/>JadxAnalyzerCore.java"]
    end

    T -->|"GET_POST"| R
    R -->|"call"| API
    API -->|"get_or_load"| Reg
    Reg -->|"cache_hit"| Core
```
Sources: [mcp_server/jadx_mcp.py:48-54](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:50-73](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:27-35]()

For in-depth explanations regarding the rationale behind avoiding the `java-sdk` unicast Reactor sink bug (`java-sdk#686`), detailed request sequencing, state caching mechanics, and memory footprints, see [System Architecture](#1.2).

Sources: [README.md:16-34](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-68]()

---

