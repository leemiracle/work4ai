# Page: Overview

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

# Page: Getting Started: Build and Run

# Getting Started: Build and Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.sh](build.sh)
- [logback.xml](logback.xml)
- [mcp_server/requirements-dev.txt](mcp_server/requirements-dev.txt)
- [mcp_server/requirements.txt](mcp_server/requirements.txt)
- [pom.xml](pom.xml)
- [run-api.sh](run-api.sh)
- [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java](src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java)
- [src/main/resources/application-api.properties](src/main/resources/application-api.properties)
- [src/main/resources/application.properties](src/main/resources/application.properties)
- [test.sh](test.sh)

</details>



### Purpose and Scope
This page details the build, test, configuration, and execution pipeline for the JADX MCP Server. The system relies on a two-process architecture where a Python MCP client layer communicates over HTTP with a long-lived Java Spring Boot JVM daemon [`README.md:5-15`]. Here, we cover build orchestration scripts (`build.sh`, `test.sh`), foreground execution (`run-api.sh`), Maven dependency management and test memory tuning (`pom.xml`), Spring Boot runtime properties (`application.properties`, `application-api.properties`), logging configuration (`logback.xml`, `JadxMcpServerApplication.java`), Python dependencies (`requirements.txt`), and MCP client integration wiring.

---

## 1. Build and Test Orchestration

The project provides bash shell scripts to automate compilation, test execution, and client configuration generation.

*   `build.sh`: Cleans and packages the Java daemon jar via Maven, checks for the Python virtual environment (`.venv`), runs pytest suites if dependencies are present, and prints the JSON wiring configuration for MCP clients `[build.sh:1-93]`. It supports a `--skip-tests` flag for rapid iteration `[build.sh:27-38]`.
*   `test.sh`: Executes test suites selectively or in tandem. It supports modes `all`, `java` (Maven/JUnit 5), and `python` (pytest) `[test.sh:36-40]`. It accounts for heavy heap constraints and optional large APK test assumptions `[test.sh:9-20]`.

```mermaid
graph TD
    Title["Build and Test Execution Flow"]
    sub5["build.sh"] -->|"mvn clean package"| sub6["pom.xml"]
    sub6 -->|"produces"| sub7["target/jadx-mcp-server-1.0.0.jar"]
    sub5 -->|"checks"| sub8[".venv/bin/python"]
    sub8 -->|"runs pytest"| sub9["mcp_server/tests/"]
    sub10["test.sh"] -->|"mvn test"| sub11["JUnit 5 Suite"]
    sub10 -->|"pytest"| sub9
```
*Sources: [build.sh:1-92](), [test.sh:1-82]()*

---

## 2. Maven Dependencies and Build Configuration

The Java side is managed by Maven (`pom.xml`), targeting Spring Boot `3.4.5` and JADX engine version `1.5.6` `[pom.xml:8-25]`.

### Key Dependencies
*   `spring-boot-starter-web`: Provides the embedded servlet container for local HTTP API exposure `[pom.xml:48-51]`.
*   `jadx-core` and `jadx-dex-input`: The core static analysis and DEX parsing engine provided by `io.github.skylot` `[pom.xml:53-65]`.
*   `aapt2-proto`: Android asset packaging tool protocol support required by JADX for resource parsing `[pom.xml:67-72]`.
*   `spring-boot-starter-test`: JUnit 5, AssertJ, and Spring test runner utilities under test scope `[pom.xml:74-80]`.

### Surefire Heap Allocation
Because test classes sequentially load large reference APKs (up to 141,461 classes), standard ergonomic JVM heap defaults result in `OutOfMemoryError` failures. The `maven-surefire-plugin` explicitly forces a `-Xmx24g` test heap argument (`testHeap` property) to stabilize test runs across intensive class-loading cycles `[pom.xml:20-25, 109-115]`.

```mermaid
graph TD
    Title["Maven Dependency and Plugin Topology"]
    pom["pom.xml"] -->|Parent| sb["spring-boot-starter-parent:3.4.5"]
    pom -->|Web Engine| web["spring-boot-starter-web"]
    pom -->|Decompiler Engine| jcore["io.github.skylot:jadx-core:1.5.6"]
    pom -->|Dex Parser| jdex["io.github.skylot:jadx-dex-input:1.5.6"]
    pom -->|Android Resources| aapt["com.android.tools.build:aapt2-proto:7.3.1"]
    pom -->|Test Runner| surefire["maven-surefire-plugin (-Xmx24g)"]
```
*Sources: [pom.xml:1-118]()*

---

## 3. Daemon Bootstrap, Properties, and Logging

The JVM daemon boots as a Spring Boot servlet application configured via properties files, logging definitions, and application bootstrap logic.

### Application Properties
*   `application.properties`: Configures the analysis daemon for local servlet usage `[src/main/resources/application.properties:5-6]`. It binds strictly to `127.0.0.1` on port `8765` (configurable via `${JADX_PORT:8765}`) to protect arbitrary class-reading endpoints from network exposure `[src/main/resources/application.properties:8-11]`. Console output is silenced, routing application logs to `${jadx.log.file:/tmp/jadx-mcp-server.log}` `[src/main/resources/application.properties:17-21]`.
*   `application-api.properties`: Alternate configuration profile for REST API server mode running on port `8080` with verbose console logging `[src/main/resources/application-api.properties:1-20]`.

### Bootstrap and Logging Installation
`JadxMcpServerApplication` serves as the jar's `Main-Class` `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:13-37]`. It explicitly excludes database, R2dbc, and batch auto-configurations `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:32-36]`. Before Spring initializes logging, `DaemonLogFile.install(args)` parses port arguments to isolate log files per daemon instance `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:41-46]`. The core analysis API bean `JadxApkAnalyzerAPI` is registered in the Spring context `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:52-55]`.

`logback.xml` establishes a basic console appender pattern (`%d{HH:mm:ss.SSS} [%thread] %-5level %logger{36} - %msg%n`) at `INFO` level `[logback.xml:1-10]`.

---

## 4. Runtime Execution and Client Wiring

### Foreground Execution (`run-api.sh`)
For debugging or direct HTTP interaction without an MCP client, `run-api.sh` starts the daemon jar in the foreground `[run-api.sh:1-62]`. It resolves heap limits (`JADX_HEAP`, defaulting to `24g`) and log file paths based on `JADX_PORT`, executing `java -Xmx$HEAP -jar $JAR` `[run-api.sh:18-62]`.

### Python Requirements
The MCP protocol layer depends on Python `3.10+` and requires runtime libraries specified in `mcp_server/requirements.txt`:
*   `mcp==1.27.2` `[mcp_server/requirements.txt:10]`
*   `httpx==0.27.2` `[mcp_server/requirements.txt:11]`
Development and testing additionally include `pytest==8.3.5` via `mcp_server/requirements-dev.txt` `[mcp_server/requirements-dev.txt:9]`.

### MCP Client Wiring
AI assistants and MCP clients wire into the server by configuring standard process transport pointing to the Python script `mcp_server/jadx_mcp.py` `[README.md:116-125]`:

```json
{
  "mcpServers": {
    "jadx-analyzer": {
      "command": "/path/to/jadx-mcp-server/.venv/bin/python",
      "args": ["/path/to/jadx-mcp-server/mcp_server/jadx_mcp.py"]
    }
  }
}
```

```mermaid
graph TD
    Title["Runtime Supervision and Request Routing Architecture"]
    client["MCP Client (Claude)"] -->|"stdio / JSON-RPC"| pyMcp["mcp_server/jadx_mcp.py"]
    pyMcp -->|"HTTP REST API"| restCtrl["com.example.jadxmcpserver.JadxRestController"]
    restCtrl -->|"delegates"| apiFacade["com.example.jadxmcpserver.JadxApkAnalyzerAPI"]
    apiFacade -->|"manages"| reg["com.example.jadxmcpserver.AnalyzerRegistry"]
    reg -->|"analyzes via"| core["com.example.jadxmcpserver.JadxAnalyzerCore"]
    sub12["com.example.jadxmcpserver.JadxMcpServerApplication"] -->|"bootstraps"| restCtrl
```
*Sources: [README.md:116-125](), [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:37-56](), [mcp_server/requirements.txt:1-11]()^*

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/research/2026-jadx-1.5.6-assessment.md](docs/research/2026-jadx-1.5.6-assessment.md)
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



## Purpose and Scope

This page details the structural design of `jadx-mcp-server`, focusing on the rationale behind the two-process Python Model Context Protocol (MCP) and Java JVM daemon split, the end-to-end request flow from an MCP tool invocation down to DEX metadata and decompiler resolution, and the state caching mechanisms that preserve loaded APK residency across sessions.

---

## 1. The Two-Process Split: Python MCP Layer and Java JVM Daemon

The project deliberately avoids a monolithic Java MCP implementation [README.md:16-17](). Originally structured as a Java-based MCP server, concurrent tool invocations exposed a fatal limitation in the official Model Context Protocol Java SDK (`io.modelcontextprotocol.sdk`) [README.md:16-17]().

### The Upstream Reactor Sink Bug (`java-sdk#686`)

The official MCP Java SDK implements its stdio transport by emitting responses onto a Reactor sink constructed via `Sinks.many().unicast().onBackpressureBuffer()` [README.md:17-20](). This unicast sink is fundamentally unsafe for concurrent emission [README.md:17-18](). When multiple tool calls complete simultaneously, `tryEmitNext` evaluates to `FAIL_NON_SERIALIZED`, prompting the SDK to raise `Failed to enqueue message` [README.md:18-21](). Because this exception is unhandled within the transport layer, the message pump terminates [README.md:20-21](). 

However, the JVM process remains alive with its standard input reader thread orphaned; the client never receives an EOF marker, causing all in-flight and future requests to hang indefinitely [README.md:21-24](). This corresponds to upstream issue `java-sdk#686`, which remains unresolved in the SDK's 2.0.0 source tree [README.md:22-24]().

### Architectural Isolation via HTTP

To bypass this failure mode, the system isolates protocol handling from analysis execution:
1. **Python MCP Layer (`mcp_server/jadx_mcp.py`)**: Manages the standard I/O MCP protocol transport with AI clients (e.g., Claude) [README.md:5-10]().
2. **JVM Daemon (`JadxMcpServerApplication`)**: Runs as a long-lived local Spring Boot servlet container bound exclusively to `127.0.0.1` on a configurable port (`8765` by default) [README.md:12-14](), [src/main/resources/application.properties:10-11]().

Because communication occurs over standard parallel HTTP requests (`httpx.Client`) rather than a shared outbound Reactor sink, concurrent completions cannot trigger race conditions or serialization failures [README.md:8-10](), [README.md:24-25](), [mcp_server/jadx_mcp.py:38-48]().

```mermaid
graph TD
    Client["AI Client Claude"] -->|"stdio / MCP Protocol"| PythonLayer["mcp_server/jadx_mcp.py"]
    subgraph Python Process
        PythonLayer -->|"JadxClient httpx.Client"| Supervisor["mcp_server/daemon.py"]
    end
    Supervisor -->|"Spawns & Health Checks"| JavaDaemon["com.example.jadxmcpserver.JadxMcpServerApplication"]
    subgraph JVM Daemon Process
        JavaDaemon -->|Spring DispatcherServlet| RestController["com.example.jadxmcpserver.JadxRestController"]
        RestController -->|Delegates| ApiFacade["com.example.jadxmcpserver.JadxApkAnalyzerAPI"]
        ApiFacade -->|Manages| Registry["com.example.jadxmcpserver.core.AnalyzerRegistry"]
        Registry -->|Holds Warm| Core["com.example.jadxmcpserver.core.JadxAnalyzerCore"]
    end
```
*Figure 1.1: Process topology separating the MCP stdio protocol layer from the JVM analysis daemon via local HTTP.*

Sources: `README.md`, `mcp_server/jadx_mcp.py`, `src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java`, `src/main/resources/application.properties`

---

## 2. End-to-End Request Flow: MCP Tool Call to DEX Metadata Read

When an AI assistant invokes an analysis tool, the request traverses multiple translation layers before interacting directly with JADX's internal compiler data structures (`RootNode`, `ClassNode`, `DexNode`).

### Request Pipeline Stages

1. **MCP Tool Invocation**: The user prompt invokes a FastMCP tool defined in `mcp_server/jadx_mcp.py`.
2. **HTTP Transmission**: `JadxClient` serializes parameters into query parameters (for GET requests) or JSON bodies (for POST requests) and issues an HTTP request over a local `httpx` transport [mcp_server/jadx_mcp.py:38-68]().
3. **REST Endpoint Dispatch**: Spring Boot routes the HTTP request to `JadxRestController` [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-36](). Parameter omission rules ensure that unset values are not transmitted as empty strings, allowing the server to apply proper defaults [mcp_server/jadx_mcp.py:78-87]().
4. **API Facade & Registry Lookups**: `JadxRestController` invokes methods on `JadxApkAnalyzerAPI`, which coordinates target APK residency through `AnalyzerRegistry` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-35]().
5. **Core Analysis & DEX Extraction**: `JadxAnalyzerCore` interacts with JADX APIs (`JadxDecompiler`, `ClassNode`, `ClspGraph`) to query DEX bytecode, cross-references, or decompiled source trees [docs/research/2026-jadx-1.5.6-assessment.md:35-40]().

```mermaid
graph TD
    Tool["FastMCP Tool get_class_source"] -->|"Calls method"| Client["mcp_server/jadx_mcp.py:JadxClient"]
    Client -->|"HTTP GET /api/jadx/class-source"| Controller["com.example.jadxmcpserver.JadxRestController:getClassSource"]
    Controller -->|"Delegates"| API["com.example.jadxmcpserver.JadxApkAnalyzerAPI:getClassSource"]
    API -->|"Queries"| Core["com.example.jadxmcpserver.core.JadxAnalyzerCore:getClassSource"]
    Core -->|"Reads DEX / Decompiler"| JADX["jadx.api.JadxDecompiler / RootNode"]
```
*Figure 2.1: Sequence flow from MCP tool execution to JADX decompiler query.*

Sources: `mcp_server/jadx_mcp.py`, `src/main/java/com/example/jadxmcpserver/JadxRestController.java`, `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java`, `docs/research/2026-jadx-1.5.6-assessment.md`

---

## 3. State Caching, APK Residency, and Lifecycle Management

A key performance advantage of the JVM daemon architecture is persistence of loaded APK state across distinct client query sessions [README.md:27-31]().

### Idempotent APK Loading and Residency

Parsing large APK files (e.g., production APKs exceeding 140,000 classes) and building internal dex structures or cross-reference maps requires substantial CPU and memory overhead (costing 11 to 15 seconds per parse) [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:44-50]().

- **`AnalyzerRegistry`**: Maintains resident `JadxAnalyzerCore` instances indexed by APK file path [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-35]().
- **Idempotency**: Invoking `loadApk(apkPath)` checks residency. If the target APK is already loaded, it returns immediately without re-parsing the file [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:21-35]().
- **Capacity & Eviction**: Configured via `jadx.maxLoadedApks` (defaulting to `1`), the registry evicts older instances when capacity is exceeded, tracking thrash counters exposed via the `/health` endpoint [README.md:141-143](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:43-49](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:44-50]().

Sources: `README.md`, `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java`, `src/main/java/com/example/jadxmcpserver/JadxRestController.java`

---

# Page: MCP Server (Python Layer)

# MCP Server (Python Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/daemon.py](mcp_server/daemon.py)
- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [mcp_server/tests/test_daemon.py](mcp_server/tests/test_daemon.py)
- [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java](src/main/java/com/example/jadxmcpserver/DaemonLogFile.java)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java](src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)

</details>



## Purpose and Scope

The `mcp_server/` package implements the Model Context Protocol (MCP) server layer in Python [mcp_server/jadx_mcp.py:1], acting as the translation bridge between external MCP clients and the long-lived Java/Spring Boot JVM daemon [src/main/java/com/example/jadxmcpserver/JadxRestController.java:15]. 

This architecture avoids concurrency bugs present in official Java MCP SDK implementations (such as upstream `java-sdk` issue #686 where unicast Reactor sinks fail under concurrent tool emissions) by using stateless parallel HTTP requests against a local servlet container [mcp_server/jadx_mcp.py:7-17].

Sources:
- `mcp_server/jadx_mcp.py:1-21`
- `src/main/java/com/example/jadxmcpserver/JadxRestController.java:12-36`

---

## Architecture and Process Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCPClientToolCall"] --> B["FastMCPToolWrapper"]
    end
    subgraph "Code Entity Space"
        B --> C["mcp_server/jadx_mcp.py:JadxClient"]
        C -->|HTTP GET/POST| D["src/main/java/com/example/jadxmcpserver/JadxRestController.java"]
        D --> E["src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java"]
        E --> F["src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java"]
    end
```
*Figure 1: Bridging Natural Language MCP tool invocations to Java analysis core code entities.*

Sources:
- `mcp_server/jadx_mcp.py:38-68`
- `src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-60`
- `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-35`

---

## 2.1 FastMCP Tools and JadxClient

The `JadxClient` class provides a typed HTTP wrapper over the daemon's REST API, handling envelope unwrapping (`source`, `classes`, `results`, etc.) and translating error JSON bodies into Python `RuntimeError` exceptions [mcp_server/jadx_mcp.py:38-68]. Parameter serialization distinguishes between omitted parameters (allowing the daemon to apply default budgets or filters) and explicit zero/false values using `is not None` checks [mcp_server/jadx_mcp.py:75-101].

For details, see [FastMCP Tools and JadxClient](#2.1).

Sources:
- `mcp_server/jadx_mcp.py:38-162`

---

## 2.2 Daemon Supervision and Lifecycle

```mermaid
graph TD
    subgraph "Daemon Supervision Flow"
        H["daemon.py:ensure_daemon"] --> I["daemon.py:_health"]
        I -->|Healthy & Up-to-Date| J["ReuseRunningJVM"]
        I -->|Unhealthy or Stale| K["daemon.py:_stop"]
        K --> L["daemon.py:_spawn"]
        L --> M["daemon.py:build_command"]
    end
```
*Figure 2: Daemon supervision, health checking, and stale build restart flow.*

The `daemon.py` module manages the lifecycle of the JVM daemon, ensuring warm APK residency while detecting stale code artifacts via `BuildIdentity` version comparison [mcp_server/daemon.py:1-170]. It enforces per-port isolation for logs and locks to prevent file contention during concurrent analysis runs [mcp_server/daemon.py:46-100].

For details, see [Daemon Supervision and Lifecycle](#2.2).

Sources:
- `mcp_server/daemon.py:1-184`
- `src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:33-126`

---

## 2.3 Python Test Suite

The test suite under `mcp_server/tests/` verifies daemon initialization, failure recovery, log tail capturing on startup errors (such as `OutOfMemoryError` or port collisions), and staleness detection against rebuilt JAR files [mcp_server/tests/test_daemon.py:1-174].

For details, see [Python Test Suite](#2.3).

Sources:
- `mcp_server/tests/test_daemon.py:1-174`

---

# Page: FastMCP Tools and JadxClient

# FastMCP Tools and JadxClient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [mcp_server/tests/test_tools.py](mcp_server/tests/test_tools.py)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java](src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/DocClaims.java](src/test/java/com/example/jadxmcpserver/core/DocClaims.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)
- [src/test/resources/tool-docstring-claims.md](src/test/resources/tool-docstring-claims.md)

</details>



This page covers the implementation details of the Python MCP layer in `mcp_server/jadx_mcp.py`, focusing on the `JadxClient` wrapper, parameter omission rules, envelope unwrapping protocols, and the docstring claim validation contracts [mcp_server/jadx_mcp.py:1-162](). 

The Python MCP layer is purposefully decoupled from a Java-based MCP implementation. The official MCP Java SDK emits tool responses onto a Reactor sink (`Sinks.many().unicast().onBackpressureBuffer()`), which is unsafe for concurrent multi-threaded tool emissions. Under high concurrency, `tryEmitNext` returns `FAIL_NON_SERIALIZED`, crashing the transport and leaving the JVM daemon stranded without a reader thread (upstream java-sdk issue #686) [mcp_server/jadx_mcp.py:6-17](). The `jadx-mcp-server` architecture bypasses this by using Python's `FastMCP` interacting with a standard Spring Boot servlet container over concurrent local HTTP requests [mcp_server/jadx_mcp.py:16-17]().

Sources: [mcp_server/jadx_mcp.py:1-44]()

---

## JadxClient and Envelope Unwrapping

`JadxClient` is a thin typed wrapper around `httpx.Client` that communicates with the Java daemon REST API [mcp_server/jadx_mcp.py:38-44](). All requests are routed through base URL routing with configurable timeouts (`JADX_URL` and `JADX_TIMEOUT`) [mcp_server/jadx_mcp.py:32-35]().

The Java daemon wraps successful responses inside single-key JSON envelopes (such as `"source"`, `"classes"`, `"results"`, `"fields"`, `"methods"`, or `"xrefs"`) [mcp_server/jadx_mcp.py:41-43](). `JadxClient._unwrap()` strips this envelope, extracting the bare expected payload before returning it to the FastMCP tool handlers [mcp_server/jadx_mcp.py:56-68](). If the daemon encounters an analysis failure, it responds with HTTP 400 and a JSON body containing `{"error": "..."}`, which `_unwrap()` catches and re-raises as a Python `RuntimeError` containing the exact error message [mcp_server/jadx_mcp.py:62-65]().

### Diagram: Envelope Unwrapping Data Flow

Title: "Natural Language Space to Code Entity Space: Envelope Unwrapping"

```mermaid
graph TD
    Model["Model Tool Call"] --> FastMCP["FastMCP Tool Function jadx_mcp.py"]
    FastMCP --> Client["JadxClient._get / _post"]
    Client --> HTTP["httpx.Client GET/POST /api/jadx/*"]
    HTTP --> Controller["JadxRestController.java"]
    Controller --> Core["JadxAnalyzerCore.java"]
    Core --> JSON["JSON EnvelopeResponse {\"source\" | \"classes\" | \"results\"}"]
    JSON --> Unwrap["JadxClient._unwrap()"]
    Unwrap --> Bare["Bare Python Value / List / String"]
    Bare --> Model
    
    classDef default font-family:monospace;
```

Sources: [mcp_server/jadx_mcp.py:38-68](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:12-33]()

---

## Parameter Omission Rules

A critical requirement of the `JadxClient` API is correctly deciding when to omit optional parameters versus transmitting empty or default primitive values [mcp_server/jadx_mcp.py:78-145](). The Java daemon assigns distinct semantic meanings to absent query parameters versus explicit empty or zero values (e.g., an absent `packagePrefix` means "every class", whereas `packagePrefix=""` represents a targeted or filtered prefix search) [mcp_server/jadx_mcp.py:78-81]().

`JadxClient` employs helper methods like `_bounded`, `_limited`, and `_named` to conditionally attach parameters only if they are not `None`:

* **`_bounded` (`maxBytes`)**: Used in `get_class_source`. If `maxBytes` is `None`, it is omitted so the daemon applies `DEFAULT_SOFT_BYTES` (8,192 bytes). Passing `maxBytes=0` is explicitly honored as "uncapped" [mcp_server/jadx_mcp.py:89-101]().
* **`_limited` (`limit`)**: Used in `get_all_classes`, `get_methods_of_class`, etc. If `limit` is `None`, the parameter is omitted, allowing the daemon to fall back to `DEFAULT_RESULT_LIMIT` (1,000 entries). A value of `0` or negative integers are retained and sent to explicitly request uncapped output [mcp_server/jadx_mcp.py:75-87, 115-122]().
* **`_named` (`signature`)**: Used in `get_method_by_name`. If `signature` is omitted (`None`), the daemon returns all overloads matching the method name. Sending an empty string would cause zero matches [mcp_server/jadx_mcp.py:124-140]().

Sources: [mcp_server/jadx_mcp.py:75-141]()

---

## FastMCP Tool Definitions and Docstring Claim Contracts

`mcp_server/jadx_mcp.py` defines 23 `@mcp.tool` decorated functions that expose static analysis operations to MCP clients [mcp_server/tests/test_tools.py:10-38](). 

Because LLM agents rely entirely on tool docstrings to determine when and how to invoke tools, docstrings act as executable API specifications. To prevent drift between documentation, code constants, and actual runtime behavior, the codebase enforces a strict testing contract managed by `ToolDocstringTest` and `DocClaims` [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:22-60](), [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:10-42]().

The resource file `src/test/resources/tool-docstring-claims.md` declares fenced claims blocks specifying tool metrics, expected values, and docstring citation fragments [src/test/resources/tool-docstring-claims.md:1-27](). `ToolDocstringTest` verifies that:
1. Every `@mcp.tool` docstring is successfully parsed [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:82-130]().
2. Every numeric claim stated in a docstring is backed by an active measurement registered in `DocClaims` [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:133-143]().
3. Exact string citations match the prose read by model agents [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:147-152]().

### Diagram: Docstring Verification Contract

Title: "Natural Language Space to Code Entity Space: Docstring Claim Verification"

```mermaid
graph TD
    Markdown["tool-docstring-claims.md Fenced Blocks"] --> Test["ToolDocstringTest.java JUnit Suite"]
    JavaClaims["DocClaims.java Measurement Registry"] --> Test
    JadxCore["JadxAnalyzerCore.java Constants"] --> JavaClaims
    PythonServer["jadx_mcp.py @mcp.tool Docstrings"] --> Test
    Test --> Assert["Assertion: Measured vs Documented Figures Match"]

    classDef default font-family:monospace;
```

Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:22-163](), [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:10-138](), [src/test/resources/tool-docstring-claims.md:1-27]()

---

# Page: Daemon Supervision and Lifecycle

# Daemon Supervision and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/daemon.py](mcp_server/daemon.py)
- [mcp_server/tests/test_daemon.py](mcp_server/tests/test_daemon.py)
- [src/main/java/com/example/jadxmcpserver/BuildIdentity.java](src/main/java/com/example/jadxmcpserver/BuildIdentity.java)
- [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java](src/main/java/com/example/jadxmcpserver/DaemonLogFile.java)
- [src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java](src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java)

</details>



## Purpose and Scope

The Daemon Supervision and Lifecycle subsystem manages the long-lived Java Virtual Machine (JVM) process that powers the `jadx-mcp-server` analysis engine. Because parsing and indexing large Android APKs is resource-intensive, JADX runs as a persistent Spring Boot REST daemon rather than a per-session subprocess. 

The Python Model Context Protocol (MCP) server supervises this JVM via `mcp_server/daemon.py`, ensuring that a warm daemon is reused when healthy, automatically cleaned up or restarted when stale or unresponsive, and strictly isolated across concurrent analysis ports using advisory file locking and per-port log files.

Sources: `mcp_server/daemon.py:1-17()`, `mcp_server/tests/test_daemon.py:1-22()`

---

## Daemon Startup and Health Verification Flow

When the Python layer initializes, it calls `ensure_daemon()` to verify if the JVM daemon is operational at the target URL. The supervision sequence checks health endpoints, handles missing processes, detects port collisions, and spawns the JVM jar with specific memory limits (defaulting to 24 GB heap via `-Xmx`, avoiding upfront memory pre-allocation via `-Xms`).

### Diagram: Daemon Supervision Workflow

```mermaid
graph TD
    Start["Client Startup"] --> Check["ensure_daemon(url, jar)"]
    Check --> HealthReq["_health(url) GET /api/jadx/health"]
    HealthReq --> IsHealthy{"Is Daemon Healthy?"}
    
    IsHealthy -->|Yes| CheckStale{"stale_reason(health, jar) != null?"}
    IsHealthy -->|No| AcquireLock["Acquire per-port lock file"]
    
    CheckStale -->|Stale Build| StopStale["_stop(pid): SIGTERM then SIGKILL"]
    CheckStale -->|Up-to-Date| Reuse["Reuse Running JVM"]
    
    StopStale --> AcquireLock
    AcquireLock --> Spawn["_spawn(jar) via build_command()"]
    Spawn --> PollLoop["Poll _healthy() until deadline"]
    
    PollLoop --> PollSuccess{"Responded 200 OK?"}
    PollSuccess -->|Yes| ReleaseLock["Release lock & return"]
    PollSuccess -->|Timeout / Fail| ReadLogs["Read spring_log_path & daemon_log_path"]
    ReadLogs --> RaiseError["Raise RuntimeError with log tail"]
```
*Figure 1: Supervision and lifecycle state machine bridging `mcp_server/daemon.py` functions.*

Sources: `mcp_server/daemon.py:102-184()`, `mcp_server/tests/test_daemon.py:14-47()`

---

## Per-Port Isolation and File Layout

To support concurrent analyses without file contention, all supervision artifacts—including log files, process stdout captures, and locking mechanisms—are isolated per port. The default port (`8765`) preserves historical file paths for backward compatibility, while any other port appends `-<port>` to file stems.

| Resource Type | Default Port (`8765`) Path | Custom Port (e.g., `8791`) Path | Controlling Functions / Classes |
| --- | --- | --- | --- |
| Spring Application Log | `/tmp/jadx-mcp-server.log` | `/tmp/jadx-mcp-server-8791.log` | `DaemonLogFile.forPort()`, `spring_log_path()` |
| JVM Stdout/Stderr Capture | `/tmp/jadx-daemon.log` | `/tmp/jadx-daemon-8791.log` | `daemon_log_path()`, `_suffixed()` |
| Supervisor Lock File | `/tmp/jadx-daemon.lock` | `/tmp/jadx-daemon-8791.lock` | `lock_path()`, `_suffixed()` |

### Diagram: Port-Based Path Resolution

```mermaid
graph LR
    InputPort["Port Parameter (e.g., 8791)"] --> IsDefault{"Port == 8765?"}
    IsDefault -->|Yes| DefaultPath["Return /tmp/jadx-mcp-server.log"]
    IsDefault -->|No| SuffixLogic["_suffixed() / DaemonLogFile.forPort()"]
    SuffixLogic --> CustomPath["Return /tmp/jadx-mcp-server-8791.log"]
```
*Figure 2: Resolution mechanics linking `DaemonLogFile.java` and `daemon.py` path generators.*

Sources: `mcp_server/daemon.py:58-100()`, `src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:33-81()`, `src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java:45-70()`

---

## Stale Build Detection and `BuildIdentity` Parity

A persistent risk with long-lived JVM daemons is code drift: a developer rebuilds the server jar (`target/jadx-mcp-server-1.0.0.jar`) after code changes, but the supervisor reuses an already running daemon instance compiled against older source code. 

To eliminate silent stale execution, the Java daemon publishes its build metadata via `BuildIdentity`, and the Python supervisor cross-references it using `stale_reason()`.

### Implementation Details

1. **BuildIdentity Initialization**: At JVM startup, `BuildIdentity` inspects `java.class.path` to locate the absolute path of the executing `.jar` artifact, recording its file modification time (`mtime`) and file `size` [src/main/java/com/example/jadxmcpserver/BuildIdentity.java:27-84()].
2. **Health Payload**: The `/api/jadx/health` endpoint exposes this build block alongside the process ID [mcp_server/tests/test_daemon.py:89-102()].
3. **Staleness Evaluation**: The Python function `stale_reason()` compares the running daemon's artifact path, size, and `mtime` against the target jar on disk. If the jar has been rebuilt or originates from a different directory (e.g., a git worktree), the supervisor gracefully terminates the stale daemon before spawning a fresh instance [mcp_server/daemon.py:123-169(), mcp_server/tests/test_daemon.py:109-124()].

Sources: `src/main/java/com/example/jadxmcpserver/BuildIdentity.java:27-84()`, `mcp_server/daemon.py:123-169()`, `mcp_server/tests/test_daemon.py:89-174()`

---

## Process Termination (`SIGTERM` and `SIGKILL`)

When a stale daemon must be replaced, or when supervision encounters fatal startup conditions, `_stop()` handles process termination. 

The supervisor follows a robust shutdown protocol:
1. Sends `signal.SIGTERM` to the target process ID (`pid`).
2. Polls process liveness up to a specified timeout (defaulting to 30 seconds).
3. If the process fails to exit within the timeout window, escalates to `signal.SIGKILL` to reclaim system resources and sockets.

Sources: `mcp_server/daemon.py:171-184()`

---

# Page: Python Test Suite

# Python Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/tests/conftest.py](mcp_server/tests/conftest.py)
- [mcp_server/tests/test_concurrency.py](mcp_server/tests/test_concurrency.py)
- [mcp_server/tests/test_tools.py](mcp_server/tests/test_tools.py)

</details>



The purpose and scope of `mcp_server/tests/` is to validate the correctness, protocol compliance, tool contract stability, and thread-safety of the Python MCP layer (`mcp_server/`). It ensures that `JadxClient` properly serializes requests, unwraps JSON envelopes returned by the Java backend, handles errors cleanly, and withstands high-concurrency multi-threaded agent workloads without transport degradation.

---

## 1. Path Bootstrap and Test Environment (`conftest.py`)

Because the MCP server is organized as a script-based module structure rather than an explicitly installed package, test modules require explicit path resolution to import sibling modules like `jadx_mcp` and `daemon`.

The `conftest.py` file configures the Python search path at session startup:
- Inserts the parent directory (`mcp_server/`) into `sys.path` so tests can cleanly import `jadx_mcp` and other components.

```python
# mcp_server/tests/conftest.py:1-7
```

Sources: `[mcp_server/tests/conftest.py:1-6]()`

---

## 2. Tool Contract and Envelope Verification (`test_tools.py`)

The `mcp_server/tests/test_tools.py` module enforces the strict API contract between the Python MCP layer and the Java REST API. It defines `EXPECTED_TOOLS` to guarantee that no critical tool definitions are dropped or renamed, as downstream AI agent frameworks depend on these exact signatures.

### Key Testing Mechanisms
- **Mock Transport**: Uses `httpx.MockTransport` inside `client_for()` to intercept outbound HTTP requests and return precise JSON envelopes without spinning up a live JVM daemon.
- **Envelope Unwrapping**: Validates that responses wrapped in structural JSON keys (such as `{"source": "..."}`, `{"results": {...}}`, or `{"xrefs": [...]}`) are automatically unwrapped into bare Python types before reaching agents.
- **Error Handling**: Verifies that HTTP error status codes raise descriptive `RuntimeError` exceptions carrying the daemon's error payload.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentToolCall["Agent Tool Call"]
        EnvelopeUnwrapping["Envelope Unwrapping & Schema Validation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TestFunc["test_tools.py"] -->|invokes| ClientFor["client_for(handler)"]
        ClientFor -->|wraps| MockTransport["httpx.MockTransport"]
        MockTransport -->|intercepts| JadxClientMethod["JadxClient.get_class_source / get_xrefs_to_method"]
        JadxClientMethod -->|unwraps| PayloadDict["dict / list payload"]
    end

    AgentToolCall --> TestFunc
    EnvelopeUnwrapping --> PayloadDict

    classDef default stroke:#000,fill:none;
```
*Figure 1: Tool Mocking and Envelope Unwrapping Architecture.*

Sources: `[mcp_server/tests/test_tools.py:1-188]()`

---

## 3. Concurrency and Regression Suite (`test_concurrency.py`)

The `mcp_server/tests/test_concurrency.py` suite serves as the regression guard for multi-threaded thread-safety. It replicates high-stress concurrency conditions to verify that concurrent requests do not corrupt internal state or cause transport stalls.

### Concurrency Expectations and Fixtures
- **Isolated Test Port**: Uses `DEFAULT_TEST_URL = "http://127.0.0.1:9276"` rather than the production default port (`8765`) to protect any active, warm human analysis sessions.
- **Fixture Lifecycle (`jadx_url`)**: Ensures a daemon is active, checks its health via `daemon._health()`, loads the test APK (`misc/DivaApplication.apk`), and terminates the daemon process upon session completion if it was spawned by the test fixture.
- **Parallel Load Testing**: Employs `concurrent.futures.ThreadPoolExecutor` with `PARALLELISM = 16` to fire simultaneous whole-APK searches, source code decompilations, and mixed interleaved workloads.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ConcurrencyRegression["Concurrency Regression Guard"]
        StressStorm["Parallel Load Storm"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        JadxUrlFixture["jadx_url() fixture"] -->|checks health| DaemonHealth["daemon._health(url)"]
        DaemonHealth -->|if missing| EnsureDaemon["daemon.ensure_daemon()"]
        EnsureDaemon -->|loads APK| LoadApk["JadxClient.load_apk()"]
        TestParallel["test_parallel_searches_all_succeed"] -->|ThreadPoolExecutor| ThreadPool["concurrent.futures.ThreadPoolExecutor"]
        ThreadPool -->|executes| SearchMethod["Client.search_method_by_name"]
    end

    ConcurrencyRegression --> JadxUrlFixture
    StressStorm --> TestParallel

    classDef default stroke:#000,fill:none;
```
*Figure 2: Concurrency Test Flow and Fixture Bootstrap.*

### Concurrency Test Assertions
- `test_parallel_searches_all_succeed`: Fires 32 parallel name searches across 16 worker threads.
- `test_mixed_parallel_load_all_succeeds`: Interleaves method searches and class source code extractions.
- `test_simultaneous_completion_is_the_case_that_killed_the_transport`: Uses a `threading.Barrier` to synchronize 16 threads to hit the daemon in the exact same clock cycle.
- `test_daemon_still_healthy_after_the_storm`: Queries `/api/jadx/health` after the load test to verify the daemon remains fully responsive.

Sources: `[mcp_server/tests/test_concurrency.py:1-163]`, `[mcp_server/tests/test_tools.py:1-188]`, `[mcp_server/tests/conftest.py:1-6]()`

---

# Page: Java Daemon and REST API

# Java Daemon and REST API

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



## Purpose and Scope

The Java Daemon and REST API layer provides a long-lived, high-performance JVM service built on Spring Boot (`JadxMcpServerApplication`) [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:37-37](). It owns APK decompilation, state caching via `AnalyzerRegistry` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-14](), and exposes local HTTP REST endpoints through `JadxRestController` [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-36]() to interface with the Python MCP client layer (`mcp_server/jadx_mcp.py`) [mcp_server/jadx_mcp.py:1-21]().

This is a PARENT page. The following child pages cover specific details:
- [REST Endpoint Reference](#3.1) — All `/api/jadx/*` endpoints in `JadxRestController`, query parameters, JSON envelope contracts, error handling, and the health payload.
- [JadxApkAnalyzerAPI Facade and Analyzer Registry](#3.2) — API wrapper delegation (`JadxApkAnalyzerAPI`), `AnalyzerRegistry` LRU residency/eviction rules, memory footprints of loaded APKs, and close lifecycles.
- [Bootstrap, Logging and Legacy Entrypoints](#3.3) — `JadxMcpServerApplication` bootstrap, `DaemonLogFile.install`, per-port logging configuration, `JadxApkAnalyzerCLI`, and deprecated legacy wrappers.

---

## Component Architecture Overview

```mermaid
graph TD
    Client["Python MCP Client (jadx_mcp.py)"] -->|HTTP REST /api/jadx/*| Controller["JadxRestController"]
    Controller -->|Delegates Calls| Facade["JadxApkAnalyzerAPI"]
    Facade -->|Residency Check| Registry["AnalyzerRegistry"]
    Registry -->|Loads/Caches| Core["JadxAnalyzerCore"]
    
    subgraph Spring_Boot_Daemon["Spring Boot JVM Daemon"]
        Controller
        Facade
        Registry
        Core
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Figure 1: Java Daemon Request Delegation Flow*

Sources: [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-40](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-17](), [mcp_server/jadx_mcp.py:38-48]()

---

## REST Endpoint Reference

The REST API exposes low-level and high-level APK static analysis operations via Spring MVC controllers. `JadxRestController` [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-36]() maps all endpoints under `/api/jadx` [src/main/java/com/example/jadxmcpserver/JadxRestController.java:35](). Because resource paths and class names contain special characters like slashes and dots, all arguments are transmitted via query parameters or JSON request bodies rather than path variables [src/main/java/com/example/jadxmcpserver/JadxRestController.java:15-18]().

For detailed parameter rules, envelope keys (`ok()`), and health monitoring payloads, see [REST Endpoint Reference](#3.1).

Sources: [src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-60]()

---

## JadxApkAnalyzerAPI Facade and Analyzer Registry

`JadxApkAnalyzerAPI` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-12]() provides a clean interface that translates incoming API requests into calls on `JadxAnalyzerCore` [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](). It maintains state via `AnalyzerRegistry` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-14](), preventing expensive repeated parsing of APK files by caching warm instances in memory [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26]().

For details on LRU eviction policies, cache residency limits, and resource cleanup, see [JadxApkAnalyzerAPI Facade and Analyzer Registry](#3.2).

Sources: [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-50]()

---

## Bootstrap, Logging and Legacy Entrypoints

The JVM application initializes via `JadxMcpServerApplication` [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:37-37](). Before launching the Spring application context, it invokes `DaemonLogFile.install(args)` [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:46]() to establish port-specific log isolation (`/tmp/jadx-mcp-server-<PORT>.log`) [src/main/resources/application.properties:17](), preventing multi-daemon log interleaving.

For details on daemon bootstrap parameters, interactive CLI modes, and deprecated legacy wrappers, see [Bootstrap, Logging and Legacy Entrypoints](#3.3).

Sources: [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:37-50](), [src/main/resources/application.properties:10-18]()

---

## Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph Natural_Language["Natural Language Space"]
        NL_Daemon["Java Daemon Service"]
        NL_Controller["REST API Controller"]
        NL_Facade["API Facade Wrapper"]
        NL_Registry["Analyzer Cache Registry"]
        NL_Bootstrap["Application Bootstrap"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        CE_App["JadxMcpServerApplication.java"]
        CE_Rest["JadxRestController.java"]
        CE_Api["JadxApkAnalyzerAPI.java"]
        CE_Reg["AnalyzerRegistry.java"]
        CE_Core["JadxAnalyzerCore.java"]
    end

    NL_Daemon --> CE_App
    NL_Controller --> CE_Rest
    NL_Facade --> CE_Api
    NL_Registry --> CE_Reg
    NL_Bootstrap --> CE_App

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Figure 2: Mapping System Concepts to Codebase Symbols*

Sources: [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:37](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12]()

---

# Page: REST Endpoint Reference

# REST Endpoint Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java](src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java)
- [src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java](src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)

</details>



## Purpose and Scope
This wiki page documents the REST API surface provided by `JadxRestController` (`[src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-36]()`). The REST API acts as the bridge between the Python-based MCP server (`[mcp_server/jadx_mcp.py:1-21]()`) and the Java JVM decompilation daemon. 

Addressability is load-bearing: parameters are passed exclusively as query parameters rather than path variables [src/main/java/com/example/jadxmcpserver/JadxRestController.java:12-19](). Path variables fail for real-world Android resource identifiers containing forward slashes (e.g., `res/xml/network_security_config.xml`), which would otherwise result in HTTP 404 errors [src/main/java/com/example/jadxmcpserver/JadxRestController.java:16-19]().

Sources: `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-36]()`, `[mcp_server/jadx_mcp.py:1-21]()`

---

## Response Envelopes, Formatting, and Error Handling

Every successful request wraps its payload in a single-key JSON envelope (e.g., `"source"`, `"classes"`, `"results"`, `"methods"`, or `"fields"`) [src/main/java/com/example/jadxmcpserver/JadxRestController.java:20-21](), which is automatically unwrapped by the Python `JadxClient` layer [mcp_server/jadx_mcp.py:38-44]().

### Status Codes and Markers
- **HTTP 200 OK**: Returned for all programmatic queries, even when data is truncated, oversized, or involves an outline fallback [src/main/java/com/example/jadxmcpserver/JadxRestController.java:23-33](). Instead of failing requests that exceed soft budgets, the response includes a leading line or list entry prefixed with marker strings [src/main/java/com/example/jadxmcpserver/JadxRestController.java:25-29]():
  - `@rejected: `: Indicates an invalid analysis or operation block.
  - `@truncated: `: Indicates list or result capping due to `limit` bounds.
  - `@ambiguous: `: Indicates multiple resolution candidates matched.
  - `@oversized: `: Indicates string or buffer size limits exceeded.
- **HTTP 400 Bad Request**: Used strictly for transport/analysis execution failures (e.g., missing mandatory parameters like `apkPath`, or unresolvable internal exceptions) [src/main/java/com/example/jadxmcpserver/JadxRestController.java:30-33](). The error payload is structured as `{"error": "..."}` [src/main/java/com/example/jadxmcpserver/JadxRestController.java:30-33]().

Sources: `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:20-33]`, `[mcp_server/jadx_mcp.py:38-68]()`

---

## Endpoint Inventory

The REST API exposes the following endpoints under the `/api/jadx` namespace [src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-36]():

| Endpoint | HTTP Method | Parameters | Envelope Key | Description |
| :--- | :--- | :--- | :--- | :--- |
| `/health` | `GET` | *None* | *None (Raw Map)* | Daemon liveness, build info, registry stats, and reverse index metrics. |
| `/load-apk` | `POST` | JSON body: `apkPath` | *None (Map)* | Loads and analyzes an APK file idempotently [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:20-35](). |
| `/classes` | `GET` | `packagePrefix` (opt), `limit` (opt) | `"classes"` | Lists class names, capped by default (`DEFAULT_RESULT_LIMIT`) [src/main/java/com/example/jadxmcpserver/JadxRestController.java:75-98](). |
| `/class-source` | `GET` | `className`, `maxBytes` (opt) | `"source"` | Returns decompiled class source or an outline if over budget [src/main/java/com/example/jadxmcpserver/JadxRestController.java:100-121](). |
| `/class-methods` | `GET` | `className`, `limit` (opt) | `"methods"` | Lists methods declared by a class [src/main/java/com/example/jadxmcpserver/JadxRestController.java:123-140](). |
| `/class-fields` | `GET` | `className`, `limit` (opt) | `"fields"` | Lists fields declared by a class [src/main/java/com/example/jadxmcpserver/JadxRestController.java:141-150](). |
| `/method-source` | `GET` | `className`, `methodName`, `signature` (opt) | `"source"` | Retrieves decompiled source for a specific method or overload set [src/main/java/com/example/jadxmcpserver/JadxRestController.java:151-165](). |
| `/search-method` | `GET` | `methodName`, `limit` (opt) | `"results"` | Searches methods by name across the codebase [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java:90-104](). |
| `/search-classes` | `GET` | `keyword`, `limit` (opt) | `"classes"` | Searches classes matching a keyword [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java:98-104](). |
| `/sink-call-sites` | `GET` | `sinks` (opt), `limit` (opt) | `"results"` | Sweep call sites against known security sinks [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java:49-57](). |
| `/resources` | `GET` | `pathPrefix` (opt), `limit` (opt) | `"resources"` | Enumerates APK resource files [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java:141-146](). |

Sources: `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:51-165]`, `[src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java:18-146]()`

---

## Health Payload Reference

The `/api/jadx/health` endpoint serves as a liveness probe for the Python supervisor and provides insight into memory residency and daemon warmth [src/main/java/com/example/jadxmcpserver/JadxRestController.java:41-60]().

```json
{
  "status": "ok",
  "loadedApk": "/path/to/apk",
  "build": {
    "version": "...",
    "timestamp": "..."
  },
  "registry": {
    "capacity": 2,
    "size": 1,
    "loads": 5L,
    "evictions": 0L,
    "thrashEvictions": 0L
  },
  "reverseIndex": {
    "classesIndexed": 141461,
    "buildTimeMs": 3120
  }
}
```

- `status`: Always `"ok"` when the JVM servlet container is responsive [src/main/java/com/example/jadxmcpserver/JadxRestController.java:54]().
- `loadedApk`: Absolute file path of the currently selected APK core, or `null` if none is loaded [src/main/java/com/example/jadxmcpserver/JadxRestController.java:38-40]().
- `build`: Metadata identifying the current codebase build to prevent stale daemon executions [src/main/java/com/example/jadxmcpserver/JadxRestController.java:56]().
- `registry`: Tracks `AnalyzerRegistry` LRU residency, capacity limits, and thrash/eviction counters [src/main/java/com/example/jadxmcpserver/JadxRestController.java:47-49]().
- `reverseIndex`: Statistics on `DexReverseIndex` construction cost and index size [src/main/java/com/example/jadxmcpserver/JadxRestController.java:58]().

Sources: `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:41-60]`, `[src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:37-68]()`

---

## Architecture Data Flow

The following diagram illustrates the path of a REST request from the Python client through the Spring Boot controller layer down to the underlying analysis core classes.

Title: "REST Request and Envelope Processing Flow"
```mermaid
graph TD
    Client["JadxClient (mcp_server/jadx_mcp.py)"] -->|HTTP GET/POST /api/jadx/*| Controller["JadxRestController"]
    Controller -->|Delegates Calls| API["JadxApkAnalyzerAPI"]
    API -->|Caches / Resides| Reg["AnalyzerRegistry"]
    API -->|Inspects / Queries| Core["JadxAnalyzerCore"]
    Core -->|Returns Raw Data| API
    API -->|Wraps in Map| Controller
    Controller -->|JSON Envelope ok()| Client
    Client -->|Unwraps Envelope| Result["Parsed Result"]

    subCodeSpace["Code Entity Space"]
    subCodeSpace --- Controller
    subCodeSpace --- API
    subCodeSpace --- Reg
    subCodeSpace --- Core
```

Sources: `[mcp_server/jadx_mcp.py:38-68]`, `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:34-165]`, `[src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:12-111]()`

---

## Health and Registry Telemetry Flow

The `/health` endpoint aggregates live operational metrics from multiple internal subsystems without triggering heavy APK re-parsing.

Title: "Health and Telemetry Data Flow"
```mermaid
graph TD
    Probe["Python Supervisor health()"] -->|GET /api/jadx/health| Rest["JadxRestController.health()"]
    Rest -->|loadedApkPath()| Api["JadxApkAnalyzerAPI"]
    Rest -->|BuildIdentity.current()| Build["BuildIdentity"]
    Rest -->|registryStats()| Reg["AnalyzerRegistry"]
    Rest -->|reverseIndexStats()| Core["JadxAnalyzerCore"]
    
    Api --> Reg
    Reg -->|Returns LRU Metrics| Rest
    Core -->|Returns Index Stats| Rest
    Rest -->|ResponseEntity.ok(body)| Probe

    subCodeSpace["Code Entity Space"]
    subCodeSpace --- Rest
    subCodeSpace --- Api
    subCodeSpace --- Build
    subCodeSpace --- Reg
    subCodeSpace --- Core
```

Sources: `[src/main/java/com/example/jadxmcpserver/JadxRestController.java:41-60]`, `[src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:37-68]()`

---

# Page: JadxApkAnalyzerAPI Facade and Analyzer Registry

# JadxApkAnalyzerAPI Facade and Analyzer Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java](src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java)
- [src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java](src/test/java/com/example/jadxmcpserver/JadxRestControllerTest.java)
- [src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java](src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java)
- [src/test/java/com/example/jadxmcpserver/core/LoadedApkMemoryProbe.java](src/test/java/com/example/jadxmcpserver/core/LoadedApkMemoryProbe.java)

</details>



## Purpose and Scope
This page details the implementation of the Spring Boot JVM daemon's session and memory management layer, focusing on `AnalyzerRegistry` and its integration with the underlying analysis engine. It covers API wrapper delegation, lock-free read paths, LRU residency and eviction mechanics, heap-based capacity budgeting, memory profiling of loaded APKs, and the close/thrash lifecycle.

Sources: `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-160]()`, `[src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java:1-163]()`

---

## 1. AnalyzerRegistry Architecture and LRU Residency

The `AnalyzerRegistry` class maintains warm APK analysis instances across HTTP requests [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:13-22](). Historically, APK analysis operated as a per-session subprocess, requiring full re-parsing of large binaries on every execution. `AnalyzerRegistry` transitions the JVM into a long-lived daemon where each APK is loaded once [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:13-17]().

### Concurrency and Lock-Free Reads
To prevent throughput degradation, read operations are lock-free. Because parsing an APK can take several seconds or minutes, holding a global monitor during read operations would introduce severe thread starvation. Cache hits query a `ConcurrentHashMap` directly without acquiring a lock:

*   **Cache Hit:** Skips the monitor entirely, updating touch timestamps via atomic primitives.
*   **Cache Miss:** Serializes on a monitor block (`synchronized(this)`) to load the APK via `JadxAnalyzerCore` [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:144-160]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingAPIRequest"] --> B["RegistryCacheLookup"]
    end
    subgraph "CodeEntitySpace"
        B --> C["AnalyzerRegistry.get(StringapkPath)"]
        C --> D{"loaded.get(apkPath)"}
        D -- "Hit (Lock-Free)" --> E["touch(apkPath, hit)"]
        D -- "Miss (Serialized)" --> F["synchronized(this)"]
        F --> G["new JadxAnalyzerCore(apkPath)"]
        G --> H["core.loadApk()"]
    end
```
Sources: `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:19-21]`, `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:144-160]()`

---

## 2. Memory Footprint and Capacity Budgeting

Capacity in `AnalyzerRegistry` is derived from heap availability rather than arbitrary limits [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:23-46](). Empirical measurement via `LoadedApkMemoryProbe` on large production APKs (e.g., 282 MB, 141,461 classes) under `-Xmx24g` yields specific resource profiles:

*   **Base Load:** Retains ~2.9 GB of live heap with a process RSS of ~7.8 GB [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:31-32]().
*   **Active Decompilation:** Decompiling classes adds roughly ~2 MB per class (e.g., 300 classes consume an additional ~614 MB of retained heap) [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:33]().
*   **Maximum Footprint:** Two large APKs consume ~6 GB of live heap and ~12.5 GB RSS [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:34]().

### Budget Constants and Calculation
*   `PER_APK_BUDGET_MB` = `6144` MB (6 GB per slot, covering initial parse and ~1,500 decompiled classes) [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:65-66]().
*   `RESERVE_MB` = `4096` MB (4 GB left unspent for request handling, JSON encoding, and GC headroom) [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:68-69]().
*   `MAX_DEFAULT_CAPACITY` = `2` [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:77]().

The default capacity is computed dynamically via `defaultCapacity(long maxMemoryBytes)` [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:134-138]():

```java
public static int defaultCapacity(long maxMemoryBytes) {
    long usableMb = (maxMemoryBytes / (1024L * 1024L)) - RESERVE_MB;
    long slots = usableMb / PER_APK_BUDGET_MB;
    return (int) Math.max(1, Math.min(MAX_DEFAULT_CAPACITY, slots));
}
```
*Can be overridden using the system property `-Djadx.maxLoadedApks=N` [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:45-46].*

Sources: `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:23-46]`, `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:61-138]`, `[src/test/java/com/example/jadxmcpserver/core/LoadedApkMemoryProbe.java:24-106]()`

---

## 3. Thrash Detection and Eviction Lifecycle

When capacity is exceeded, the registry evicts the least recently used analyzer. If two analyses alternate against a daemon at capacity 1, frequent evictions trigger full reloads (costing 11–12 seconds per access). 

### Thrash Metrics
To make this overhead visible rather than silent:
*   **Thrash Window:** `THRASH_WINDOW_MS` = `60_000` ms (60 seconds) [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:80]().
*   **Eviction Tracking:** If an evicted analyzer was used within the thrash window, it is logged at `WARNING` level and recorded in internal telemetry [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:50-55]().
*   **Health Telemetry:** `stats()` exposes counters for `loads`, `evictions`, `thrashEvictions`, `reloads`, and `lastThrash` metadata, which are polled by `/health` [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:53-54](), `[src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java:118-163]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EvictionEventTriggered"] --> B["EvaluateIdleTime"]
    end
    subgraph "CodeEntitySpace"
        B --> C["AnalyzerRegistry.evictLRU()"]
        C --> D{"idleMillis < THRASH_WINDOW_MS"}
        D -- "Yes (Thrash)" --> E["thrashEvictions.incrementAndGet()"]
        E --> F["logger.warning(...)"]
        F --> G["lastThrash = record"]
        D -- "No (Normal LRU)" --> H["evictions.incrementAndGet()"]
    end
```
Sources: `[src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:48-60]`, `[src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java:118-163]()`

---

## 4. Close Lifecycle and Resource Cleanup

The daemon manages teardown through `closeAll()`, which iterates over resident `JadxAnalyzerCore` instances and invokes underlying JADX decompiler shutdown hooks to release file handles and temporary native resources [src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java:45](), `[src/test/java/com/example/jadxmcpserver/core/LoadedApkMemoryProbe.java:74]()`.

Sources: `[src/test/java/com/example/jadxmcpserver/core/AnalyzerRegistryTest.java:35-47]`, `[src/test/java/com/example/jadxmcpserver/core/LoadedApkMemoryProbe.java:74]()`

---

# Page: Bootstrap, Logging and Legacy Entrypoints

# Bootstrap, Logging and Legacy Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run-api.sh](run-api.sh)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java)
- [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java](src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java)
- [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java](src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java)
- [src/main/resources/application-api.properties](src/main/resources/application-api.properties)
- [src/main/resources/application.properties](src/main/resources/application.properties)
- [src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java](src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java)
- [src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java)

</details>



## Purpose and Scope
This page documents the initialization lifecycle, logging configuration, per-port daemon file isolation, the interactive command-line interface (`JadxApkAnalyzerCLI`), and legacy compatibility wrappers (`JadxApkAnalyzer`) within the Java daemon component of the `jadx-mcp-server` architecture.

---

### 3.3.1 Application Bootstrap: `JadxMcpServerApplication`

The JVM process bootstrap is anchored by `JadxMcpServerApplication`, which initializes the Spring Boot servlet container acting as the local HTTP analysis daemon [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:13-36](). 

To ensure fast startup and avoid unnecessary overhead, Spring auto-configurations for database drivers and batch processing are explicitly excluded via `@SpringBootApplication(exclude = { DataSourceAutoConfiguration.class, R2dbcAutoConfiguration.class, BatchAutoConfiguration.class })` [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:32-36](). The application exposes a servlet container bound strictly to `127.0.0.1` on a configurable port (`${JADX_PORT:8765}`) to prevent external network exposure of sensitive decompiled classes [src/main/resources/application.properties:8-11]().

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]

    sub5 -. "Application Entrypoint" .-> sub6
    
    A["CLI / Run Script"] -->|exec java| B["JadxMcpServerApplication.main"]
    B -->|extract args| C["DaemonLogFile.install"]
    C -->|publish system prop| D["SpringApplication.run"]
    D -->|instantiate| E["JadxApkAnalyzerAPI"]
    D -->|start servlet| F["JadxRestController"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Bootstrap execution flow from JVM startup to Spring container initialization.*

Sources: `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:1-56]()`, `[src/main/resources/application.properties:1-21]()`, `[run-api.sh:1-62]()`

---

### 3.3.2 Logging Architecture and Per-Port Isolation

Because multiple analysis sessions often run concurrently on separate ports, log file collision is a primary concern. If multiple daemons write to `/tmp/jadx-mcp-server.log`, diagnostics become impossible to parse.

To solve this, `DaemonLogFile.install(args)` is invoked in `main()` *before* Spring Boot initializes its logging environment [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:41-47](). It intercepts the port configuration and sets the `jadx.log.file` system property dynamically. This property is consumed by `logging.file.name` in `application.properties` [src/main/resources/application.properties:13-17]().

| Port | Application Log Path | Daemon Supervisor Log | Start Lock File |
|---|---|---|---|
| `8765` (default) | `/tmp/jadx-mcp-server.log` | `/tmp/jadx-daemon.log` | `/tmp/jadx-daemon.lock` |
| `$PORT` (e.g., `8791`) | `/tmp/jadx-mcp-server-$PORT.log` | `/tmp/jadx-daemon-$PORT.log` | `/tmp/jadx-daemon-$PORT.lock` |

Console logging is explicitly disabled (`logging.pattern.console=`) because the daemon runs detached under the Python supervisor (`mcp_server/daemon.py`), relying entirely on file-based logging [src/main/resources/application.properties:19-21]().

```mermaid
graph TD
    sub3["Natural Language Space"]
    sub4["Code Entity Space"]

    sub3 -. "Port-based Log Routing" .-> sub4

    P["MainArgs/Env JADX_PORT"] -->|passed to| D["DaemonLogFile.install"]
    D -->|sets system property| S["System.setProperty jadx.log.file"]
    S -->|read by Spring| L["logging.file.name in application.properties"]
    L -->|writes output| F["Per-Port Log File /tmp/jadx-mcp-server-PORT.log"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Log routing mechanism ensuring isolated diagnostics per daemon port.*

Sources: `[src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:41-50]`, `[src/main/resources/application.properties:13-17]`, `[README.md:144-159]()`

---

### 3.3.3 Interactive CLI: `JadxApkAnalyzerCLI`

For local debugging and standalone terminal usage without the REST daemon or MCP layer, `JadxApkAnalyzerCLI` provides a menu-driven text interface built on top of `JadxAnalyzerCore` [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:10-21]().

The CLI handles interactive loops via `java.util.Scanner` [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:16-20](), presenting 13 distinct analysis actions:
1. Exported component listing [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:55]()
2. Class search and source dumping [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:56]()
3. Exported component source extraction [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:57]()
4. Full class inventory [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:58]()
5. Class source code retrieval [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:59]()
6. Method enumeration per class [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:60]()
7. Field enumeration per class [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:61]()
8. Method source code extraction [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:62]()
9. Cross-class method search [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:63]()
10. AndroidManifest.xml inspection [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:64]()
11. Main activity identification [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:65]()
12. General APK metadata inspection [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:66]()
13. Exit [src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:67]()

Sources: `[src/main/java/com/example/jadxmcpserver/cli/JadxApkAnalyzerCLI.java:1-148]()`

---

### 3.3.4 Legacy Entrypoints and Backward Compatibility

To maintain compatibility with older scripts and test suites expecting the monolithic analyzer pattern, the codebase retains a deprecated wrapper class: `JadxApkAnalyzer` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java:9-12]().

The wrapper delegates all execution directly to `JadxApkAnalyzerCLI` while emitting a deprecation warning to standard output [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java:14-45](). Corresponding validation test harnesses (`BackwardCompatibilityTest` and `CliFunctionalityTest`) exercise these legacy entrypoints [src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java:1-21](), `[src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java:1-24]()`.

Sources: `[src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java:1-46]()`, `[src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java:1-21]`, `[src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java:1-24]()`

---

# Page: Analysis Core (JadxAnalyzerCore)

# Analysis Core (JadxAnalyzerCore)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)

</details>



The UI-less JADX analysis engine is encapsulated within `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-63]()`. It serves as the primary bridge between the REST API and the underlying JADX decompiler library (`jadx.api.*`), bypassing any graphical user interface requirements. It provides programmatic access to APK decompilation, binary XML parsing, metadata queries, and code graph traversals.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & REST Requests"]
        ReqSearch["searchMethodByName"]
        ReqCallees["getCallees"]
        ReqSinks["findSinkCallSites"]
    end

    subgraph CodeEntitySpace["Code Entity Space (JadxAnalyzerCore)"]
        Core["JadxAnalyzerCore"]
        Decompiler["JadxDecompiler"]
        DexIndex["DexReverseIndex"]
        Graph["ClspGraph"]
    end

    ReqSearch -->|"Query string"| Core
    ReqCallees -->|"Class & Method Name"| Core
    ReqSinks -->|"Security catalogue"| Core
    Core -->|"Load APK & args"| Decompiler
    Core -->|"Build/Query xrefs"| DexIndex
    Core -->|"Type hierarchy"| Graph

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-63]()`

---

## 4.1 APK Loading, Manifest and Components

The lifecycle begins with loading an APK via `loadApk()`, which configures decompilation arguments, deobfuscation settings, and resource parsing. It decodes the `AndroidManifest.xml` to extract exported components, intent filters, deep links, and main activities. 

For detailed mechanics on manifest decoding and component parsing, see [APK Loading, Manifest and Components](#4.1).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-62]()`

---

## 4.2 Class, Method and Field Queries

Querying classes, methods, and fields is optimized to read directly from the dex metadata structures rather than triggering full decompilation passes. Methods like `getAllClasses()` and `searchMethodByName()` execute searches over class nodes and method reference pools, avoiding heavy performance hits [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:14-22]().

For detailed specifications on outline generation, source extraction, and smali output, see [Class, Method and Field Queries](#4.2).

Sources: `[src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:14-22]()`

---

## 4.3 Cross-References and the Dex Reverse Index

Because JADX's internal `getUseIn()` references are mutable and transient, the server constructs a robust `DexReverseIndex`. This index maps usages across classes, methods, and fields to compute accurate cross-references (xrefs) while tracking performance costs and ground-truth validation probes.

For detailed algorithms on index compaction and xref tracking, see [Cross-References and the Dex Reverse Index](#4.3).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]()`

---

## 4.4 Call Graph: Callees and Overrides

Call graph resolution via `getCallees()` inspects bytecode instruction streams using raw code readers (`ICodeReader`) to identify internal versus external edges, handle `callsSelf` checks, resolve method overrides, and build type hierarchies using `ClspGraph` `[src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java:15-32]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Request"]
        NLQuery["getCallees(subclass, methodName)"]
    end

    subgraph CodeEntitySpace["Call Graph Analysis"]
        CoreCallees["JadxAnalyzerCore.getCallees"]
        CodeReader["ICodeReader / InsnData"]
        OverrideAttr["MethodOverrideAttr"]
        Hierarchy["ClspGraph"]
    end

    NLQuery -->|"Inspect receiver"| CoreCallees
    CoreCallees -->|"Read bytecode opcodes"| CodeReader
    CoreCallees -->|"Resolve overrides"| OverrideAttr
    CoreCallees -->|"Traverse type tree"| Hierarchy

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For complete details on override resolution and callee extraction, see [Call Graph: Callees and Overrides](#4.4).

Sources: `[src/test/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-21]()`, `[src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java:15-32]()`

---

## 4.5 Security Sink Sweep

The security analysis engine scans APK bytecode for dangerous API usage patterns via `findSinkCallSites()`. It utilizes a built-in catalog of security sinks, subtype matching rules, `@resolved_in_apk` annotations, and a zero-decompilation guarantee to audit applications efficiently.

For complete coverage of sink catalogues and performance probes, see [Security Sink Sweep](#4.5).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:131-140]()`

---

## 4.6 Name Resolution: Aliases, Pinning and Collisions

To prevent alias drift and handle ambiguous symbols, `JadxAnalyzerCore` implements name pinning (`PinnedMethodNames`, `PinnedFieldNames`), inner-class collision resolution (`makeAliasRawFullName()`), and precise inner-class and enum field spelling lookups.

For details on alias management and collision groups, see [Name Resolution: Aliases, Pinning and Collisions](#4.6).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-9]()`

---

## 4.7 Response Budgeting and Markers

To prevent oversized responses and protect client context windows, responses are regulated using soft byte budgets, outline fallbacks, and standardized prefix markers (`@truncated`, `@oversized`, `@ambiguous`, `@rejected`) embedded directly into JSON payloads `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]`.

For specific budgeting limits and marker behavior, see [Response Budgeting and Markers](#4.7).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]()`

---

# Page: APK Loading, Manifest and Components

# APK Loading, Manifest and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java](src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java)
- [src/test/java/com/example/jadxmcpserver/core/ComponentDivergenceProbe.java](src/test/java/com/example/jadxmcpserver/core/ComponentDivergenceProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/DeeplinkComponentsTest.java](src/test/java/com/example/jadxmcpserver/core/DeeplinkComponentsTest.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ResTableProbe.java](src/test/java/com/example/jadxmcpserver/core/ResTableProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)

</details>



## Purpose and Scope
This page details the initialization phase of the JADX analysis engine within `JadxAnalyzerCore`. It covers loading APK files using `JadxDecompiler` and `JadxArgs`, configuring deobfuscation parameters, extracting APK metadata (`getApkInfo`), decoding the `AndroidManifest.xml` via JADX resource pipelines, resolving resource references, and extracting exported components and deeplinks with unified record shapes (`getDeeplinkComponents` and `getExportedComponentsAsMap`).

---

## 1. APK Loading and Deobfuscation Configuration (`loadApk`)

The APK loading process initializes the underlying JADX decompiler context. When `loadApk()` is invoked, the core sets up `JadxArgs`, assigning the input APK file and configuring deobfuscation settings such as `setDeobfuscationOn(true)` and setting a minimum deobfuscation length (`DeobfuscationMinLength(2)`). This ensures that short identifiers (like two-character method names) are preserved while longer obfuscated names are mapped.

```mermaid
graph TD
    A["JadxAnalyzerCore"] -->|"instantiates"| B["JadxArgs"]
    B -->|"setInputFile & setDeobfuscationOn"| C["JadxDecompiler"]
    C -->|"calls load()"| D["RootNode & Dex Tree Construction"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Natural Language Space to Code Entity Space for APK Loading Pipeline*

**Sources:** `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-145]()`, `[src/test/java/com/example/jadxmcpserver/core/ResTableProbe.java:10-54]()`

---

## 2. APK Metadata Extraction (`getApkInfo`)

Once the decompiler is loaded, basic package properties—such as the application package name, version codes, and signature details—are retrieved from the parsed manifest structure stored inside the JADX `RootNode`.

**Sources:** `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-145]()`

---

## 3. Manifest Decoding and Resource Resolution

APK resources, including `AndroidManifest.xml` and `resources.arsc`, are parsed using JADX's XML generation and resource container utilities (`ResourceFile`, `ResContainer`). 

Resource references (e.g., `@string/fb_login_protocol_scheme`) encountered inside intent filters or manifest attributes are resolved against string tables extracted from `resources.arsc`.

```mermaid
graph TD
    A["ResourceFile resources.arsc"] -->|"loadContent()"| B["ResContainer values.xml"]
    B -->|"parse text / DOM"| C["Literal String Values"]
    D["AndroidManifest.xml"] -->|"decode XML"| E["Component Intent Filters"]
    E -->|"resolve references"| C

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Resource Table and Manifest Decoding Flow*

**Sources:** `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:37-47]()`, `[src/test/java/com/example/jadxmcpserver/core/ResTableProbe.java:10-54]()`

---

## 4. Exported Components and Deeplink Extraction

The engine identifies components (Activities, Services, Broadcast Receivers, Content Providers) declared in the decoded manifest. The tools `get_deeplink_components` and `get_exported_components` share a unified record schema to ensure downstream analysis clients consume consistent data structures.

### Record Shape Specification

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `name` | `String` | Fully qualified class name of the component (e.g., `jakhar.aseem.diva.MainActivity`) |
| `type` | `String` | Component type vocabulary (`activity`, `service`, `receiver`, `provider`) |
| `is_main` | `boolean` | True if the component acts as the main launcher activity |
| `is_browsable` | `boolean` | True if intent filters contain the `BROWSABLE` category |
| `exported` | `boolean` | True if the component is accessible to external apps |
| `exported_reason` | `String` | Explanation of why the component is considered exported |
| `intent_filters` | `List<Map>` | Associated actions, categories, and data schemes |

```mermaid
graph TD
    A["AndroidManifest.xml Parser"] -->|"extract components"| B["JadxAnalyzerCore"]
    B -->|"getDeeplinkComponents()"| C["Unified Map Record Shape"]
    B -->|"getExportedComponentsAsMap()"| C
    C -->|"validated by"| D["DeeplinkComponentsTest.java"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Component Parsing to Unified Record Mapping*

**Sources:** `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-145]()`, `[src/test/java/com/example/jadxmcpserver/core/DeeplinkComponentsTest.java:1-167]()`, `[src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java:1-42]()`, `[src/test/java/com/example/jadxmcpserver/core/ComponentDivergenceProbe.java:1-113]()`

---

# Page: Class, Method and Field Queries

# Class, Method and Field Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java](src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/GetAllClassesTest.java](src/test/java/com/example/jadxmcpserver/core/GetAllClassesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java](src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java)
- [src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java](src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java](src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)

</details>



## 1. Purpose and Scope
This page details the core query mechanisms implemented in `JadxAnalyzerCore` for discovering and inspecting Android application structure, including classes, methods, fields, decompiled source code, Smali output, and keyword-based searches [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-63](). It addresses architectural solutions for inner-class lookup [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:12-22](), method/field identity preservation [src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java:17-52](), [src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java:17-60](), and robust metadata queries without full-APK decompilation.

---

## 2. Class Enumeration and Search Architecture
Querying classes forms the foundation of static analysis. The system provides complete class listings via `getAllClasses` and filtering mechanisms via `searchClassesByKeyword` [src/test/java/com/example/jadxmcpserver/core/GetAllClassesTest.java:1-175](), [src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java:1-157]().

### Inner-Class Resolution and Completeness
Early iterations of JADX integrations iterated over `jadx.getClasses()`, which returned solely top-level classes (missing roughly 64% of classes in typical production APKs, such as anonymous callbacks and inner builders) [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:12-22](). `JadxAnalyzerCore` rectifies this by traversing inner-class hierarchies and registering them via `searchJavaClassByAliasFullName` [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:19-22]().

### Query Guards and Refusals
To prevent accidental file dumps (e.g., streaming thousands of classes or matching every method via empty/single-character queries), the search and enumeration APIs enforce strict flooring checks:
- **Empty queries** and **1-character queries** are refused immediately with `@rejected` markers detailing the exact reason and cost [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:80-103](), [src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java:78-98]().
- **Truncation limits** append a structured marker (`@truncated`) naming the real total count when output size is capped [src/test/java/com/example/jadxmcpserver/core/GetAllClassesTest.java:124-134]().

```mermaid
graph TD
    A["ClientRequest"] --> B{"Query Length Check"}
    B -- "Empty or Length < 2" --> C["Refuse with @rejected Marker"]
    B -- "Valid Keyword / Prefix" --> D["Scan Dex Metadata Tree"]
    D --> E{"Exceeds Limit?"}
    E -- "Yes" --> F["Truncate and Append @truncated Marker"]
    E -- "No" --> G["Return Sorted List"]

    subgraph Sources
        S1["src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java:78-138"]
    end
```
*Diagram 1: Request flow and validation guards for class/method keyword searches.*

Sources: `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-145]`, `src/test/java/com/example/jadxmcpserver/core/GetAllClassesTest.java:1-176]`, `src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:1-94]`, `src/test/java/com/example/jadxmcpserver/core/SearchClassesByKeywordTest.java:1-158]`.

---

## 3. Class Source vs. Outline Extraction
When retrieving class definitions, callers can request either the fully decompiled Java source code (`getClassSource`) or structured outlines. 

- **Decompiled Source (`getClassSource`)**: Triggers JADX's decompilation engine for the specified class node. Inner classes are resolved directly through parent contexts without returning blank payloads [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:44-50]().
- **Outline Fallbacks**: When size or response budgeting constraints are triggered (e.g., `maxBytes` or default limits), the engine falls back to an outline representation, annotated with response markers (`@oversized`, `@truncated`) [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]().

Sources: `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]`, `src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:1-94]`.

---

## 4. Method and Field Listings & Identity Pinning
Method and field inspection relies heavily on raw dex metadata rather than decompiled object models (`JavaMethod` / `JavaField`), avoiding race conditions and missing elements [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-12]().

### Fixing Decompiler Filtering (`DONT_GENERATE`)
`JavaClass.getMethods()` and `JavaClass.getFields()` rely on JADX's decompiled views, which filter out nodes marked with `AFlag.DONT_GENERATE` (hiding constructors like `<init>`, static initializers like `<clinit>`, and synthetic fields like `this$0` or `val$listener`) [src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java:17-48](), [src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java:17-41](). `JadxAnalyzerCore` bypasses this by reading directly from `ClassNode.getMethods()` and `ClassNode.getFields()` on the pristine dex tree.

### Alias Drift and Pinned Names
During decompilation passes (such as `EnumVisitor` or synthetic bridge removal), JADX can rename methods and fields (alias drift), causing recorded findings to break or collide [src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java:50-60](), [src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java:22-42](). The server uses `PinnedMethodNames` and `PinnedFieldNames` to lock identifiers into their pristine dex states upon initial load.

```mermaid
graph TD
    A["RawDexFile"] --> B["JadxAnalyzerCore.loadApk"]
    B --> C["Extract Pristine ClassNode"]
    C --> D["Pin Method & Field Signatures"]
    D --> E["PinnedMethodNames & PinnedFieldNames Map"]
    E --> F["Stable Identifiers Across Decompilation Passes"]

    subgraph Sources
        S1["src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java:17-150"]
        S2["src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java:17-105"]
    end
```
*Diagram 2: Flow of method and field pinning to prevent alias drift during decompilation.*

Sources: `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-36]`, `src/test/java/com/example/jadxmcpserver/core/FieldIdentityTest.java:1-161]`, `src/test/java/com/example/jadxmcpserver/core/MethodIdentityTest.java:1-169]`, `src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java:1-141]`.

---

## 5. Method Search and Smali Output
Searching for methods across the codebase is handled via `searchMethodByName` [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:1-212](). 

- **Metadata-Driven Search**: Queries inspect dex metadata directly without triggering full-class decompilation, avoiding the performance degradation that previously caused MCP transport failures [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:14-22]().
- **Smali Output (`getSmaliOfClass`)**: For low-level bytecode verification, `getSmaliOfClass` produces Smali assembly representations for any targeted class or inner class [src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:69-71]().

Sources: `src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:1-213]`, `src/test/java/com/example/jadxmcpserver/core/InnerClassLookupTest.java:1-94]`.

---

# Page: Cross-References and the Dex Reverse Index

# Cross-References and the Dex Reverse Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java](src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java)
- [src/test/java/com/example/jadxmcpserver/core/IndexBuildTimeProbe.java](src/test/java/com/example/jadxmcpserver/core/IndexBuildTimeProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ReverseIndexCostProbe.java](src/test/java/com/example/jadxmcpserver/core/ReverseIndexCostProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefEntryShapeProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefEntryShapeProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefSmaliGroundTruthProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefSmaliGroundTruthProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java](src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefsTest.java](src/test/java/com/example/jadxmcpserver/core/XrefsTest.java)

</details>



## Purpose and Scope

This page covers the architecture, implementation, and verification of cross-reference resolution (`xrefs`) in `jadx-mcp-server`. It details why JADX's native reverse usage graph (`getUseIn`) is fundamentally mutable and unreliable during decompilation, how `DexReverseIndex` solves this by rebuilding edges immutably from raw dex bytecode and declaration metadata, and how query APIs, memory budgeting, and ground-truth validation probes ensure accuracy.

Sources: [`src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:37-120`](), [`src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java:20-57`]()

---

## 1. The Mutability Problem in JADX Native Reverse Edges

JADX maintains reverse reference edges on nodes via `MethodNode.getUseIn()`, `FieldNode.getUseIn()`, `ClassNode.getUseIn()`, and `ClassNode.getUseInMth()`. However, these structures are optimized for code generation rather than static analysis. As classes are decompiled, several optimization and modification passes actively rewrite or destroy these reverse edges:

* `UsageInfoVisitor.replaceMethodUsage`: Merges a synthetic method's caller list into its replacement and empties it (`ClassModifier.modifySyntheticMethod`) [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:47-49]().
* `InlineMethods.updateUsageInfo`: Drops inlining callers from the inlined method's `useIn` [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:50-52]().
* `InlineMethods.replaceClsUsage`: Replaces the inlined method for its caller in target class nodes [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:53-55]().
* `ProcessAnonymous`: Adds outer classes back to anonymous class usage lists [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:56-57]().

Because the daemon is long-lived and shared across client requests, the state of native reverse edges becomes path-dependent. An analysis that decompiles an unrelated class first can wipe out the caller list of a security-critical method, turning a true positive call into an invisible false negative.

```mermaid
graph TD
    sub:NatSpace["Natural Language Space: Analysis Instability"]
    code:EntitySpace["Code Entity Space: JADX Visitor Mutations"]

    sub:NatSpace -->|"Order-Dependent Bug"| code:EntitySpace
    
    sub:Synthetic["Synthetic Accessors Disappearing"] --> code:UsageInfoVisitor["UsageInfoVisitor.replaceMethodUsage()"]
    sub:InlinedMethods["Inlined Method Erasure"] --> code:InlineMethods["InlineMethods.updateUsageInfo()"]
    sub:ClassUsageSwap["Class Reference Swapping"] --> code:InlineMethodsCls["InlineMethods.replaceClsUsage()"]
    sub:AnonymousRebind["Anonymous Class Binding"] --> code:ProcessAnonymous["ProcessAnonymous.markAnonymousClass()"]

    code:UsageInfoVisitor --> code:NativeGetUseIn["MethodNode.getUseIn() [MUTABLE]"]
    code:InlineMethods --> code:NativeGetUseIn
    code:InlineMethodsCls --> code:NativeGetUseIn

    classDef default stroke:#000,fill:#fff;
```
*Title: Bridging Analysis Instability to JADX Visitor Mutations*
Sources: [`src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:37-75`](), [`src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java:20-55`]()

---

## 2. Architecture and Lifecycle of `DexReverseIndex`

To eliminate path-dependent mutation, `DexReverseIndex` bypasses JADX's mutable runtime graph and builds a pristine reverse index directly from immutable sources: `MethodNode.getCodeReader()` (raw dex bytecode) combined with declaration metadata (supertypes, field types, signatures, and annotations).

### Build, Compaction, and Storage Data Flow

```mermaid
graph TD
    sub:NatSpace["Natural Language Space: Immutable Dex Rebuild"]
    code:EntitySpace["Code Entity Space: DexReverseIndex Pipeline"]

    sub:NatSpace -->|"Scan Immutable Bytecode"| code:EntitySpace

    code:RootNode["RootNode.getClasses()"] --> code:Builder["DexReverseIndex.Builder"]
    code:Builder -->|"Read getCodeReader()"| code:CodeReader["ICodeReader (Raw Dex Bytes)"]
    code:Builder -->|"Scan References"| code:RawMaps["HashMap Lists (Intermediate)"]
    
    code:RawMaps -->|"Compact Adjacency"| code:Compact["compact() method"]
    code:Compact --> code:Arrays["Packed MethodNode[] / ClassNode[] Arrays"]

    code:Arrays --> code:Memory["Retained Heap (~88 MB on large APK)"]

    classDef default stroke:#000,fill:#fff;
```
*Title: DexReverseIndex Build and Compaction Pipeline*
Sources: [`src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:77-120`](), [`src/test/java/com/example/jadxmcpserver/core/ReverseIndexCostProbe.java:65-107`]()

### Concurrency and Lazy Initialization
* **Lazy Loading**: Built on the first xref or sink-sweep query per APK instance, avoiding unnecessary startup latency for workloads that do not use cross-references [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:94-100]().
* **Thread Safety**: Uses double-check locking over volatile fields, ensuring that concurrent client requests hitting an uninitialized APK serialize on a single build pass while subsequent reads bypass synchronization overhead [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:102-109]().
* **Memory Compaction**: Intermediate `ArrayList` structures are compacted into primitive arrays (`MethodNode[]`, `ClassNode[]`) upon build completion. This reduces overhead to edge counts plus per-key headers, consuming roughly 88 MB on large production APKs (~1.4% of `PER_APK_BUDGET_MB`) [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:111-119]().

Sources: [`src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:94-136`]()

---

## 3. Cross-Reference Query APIs and Return Shapes

`JadxAnalyzerCore` exposes three primary query methods backed by `DexReverseIndex`:

| Method | Target Entity | Returned Structure | Key Semantics |
| :--- | :--- | :--- | :--- |
| `getXrefsToClass(String)` | `ClassNode` | List of Maps | Identifies all methods and class-level references targeting the class. |
| `getXrefsToMethod(String, String)` | `MethodNode` | List of Maps | Identifies all calling methods across the APK. |
| `getXrefsToField(String, String)` | `FieldNode` | List of Maps | Identifies readers and writers of the target field. |

### Shape Standardization and Class-Level References
Every entry returned by the xref query APIs adheres strictly to a uniform 3-key schema: `{"className": ..., "methodName": ..., "signature": ...}` [src/test/java/com/example/jadxmcpserver/core/XrefsTest.java:56-64]().

For class-level bounds (e.g., supertype declarations or interface implementations that have no enclosing method body), `methodName` and `signature` are returned as empty strings (`""`) rather than omitting keys [src/test/java/com/example/jadxmcpserver/core/XrefsTest.java:86-102](). This guarantees consumer stability and prevents `KeyError` exceptions in downstream agent logic.

Sources: [`src/test/java/com/example/jadxmcpserver/core/XrefsTest.java:14-102`]()

---

## 4. Probes, Cost Analysis, and Ground-Truth Verification

The verification suite includes specialized probes and invariant tests to measure performance costs and prevent regression against ground-truth bytecode.

### Cost and Performance Probes
* `ReverseIndexCostProbe`: Measures heap retention, garbage collection impact, and query latency (warm vs. cold execution) [src/test/java/com/example/jadxmcpserver/core/ReverseIndexCostProbe.java:11-141]().
* `IndexBuildTimeProbe`: Compares xref outcomes when the index is built against pristine vs. fully decompiled codebases [src/test/java/com/example/jadxmcpserver/core/IndexBuildTimeProbe.java:9-118]().

### Ground-Truth Validation
* `XrefSmaliGroundTruthProbe`: Disassembles classes to raw smali text, parses all `invoke-*` instructions directly from bytecode, and cross-checks `DexReverseIndex` entries against ground-truth instructions [src/test/java/com/example/jadxmcpserver/core/XrefSmaliGroundTruthProbe.java:17-125]().
* `XrefDexEquivalenceProbe`: Asserts complete parity between pristine un-decompiled JADX native edges and `DexReverseIndex` [src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java:15-106]().
* `XrefStabilityTest`: Executes end-to-end assertions ensuring synthetic accessors, inner classes, and field references maintain their callers after intensive class decompilation [src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java:20-165]().

Sources: [`src/test/java/com/example/jadxmcpserver/core/ReverseIndexCostProbe.java:1-141](), [`src/test/java/com/example/jadxmcpserver/core/XrefSmaliGroundTruthProbe.java:1-169](), [`src/test/java/com/example/jadxmcpserver/core/XrefStabilityTest.java:20-165`]()

---

# Page: Call Graph: Callees and Overrides

# Call Graph: Callees and Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/core/CalleeCostProbe.java](src/test/java/com/example/jadxmcpserver/core/CalleeCostProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java](src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/CalleeEdgeDiffProbe.java](src/test/java/com/example/jadxmcpserver/core/CalleeEdgeDiffProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityTest.java](src/test/java/com/example/jadxmcpserver/core/CalleeStabilityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java](src/test/java/com/example/jadxmcpserver/core/CalleesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/DexTreeStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/DexTreeStabilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/MethodIdentityProbe.java](src/test/java/com/example/jadxmcpserver/core/MethodIdentityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/OverrideAttrProbe.java](src/test/java/com/example/jadxmcpserver/core/OverrideAttrProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyRoundTripProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyRoundTripProbe.java)

</details>



## Purpose and Scope
This page details the implementation of forward call-graph queries in `jadx-mcp-server`, specifically focusing on `getCallees` via direct dex bytecode reading, the handling of internal versus external edge resolution, recursion detection (`callsSelf`), and method override resolution via JADX type hierarchies and `ClspGraph`. 

Unlike cross-reference queries (`getXrefsToMethod`), which traverse backward from a method to its callers, forward callee traversal determines what methods a given routine invokes [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:15-29]().

---

## 1. The Forward Call Graph and the Decompilation Mutation Problem

In standard JADX internals, method usage graphs are maintained via `MethodNode.getUsed()` and `MethodInfo.getUnresolvedUsed()`. However, these structures are mutable and tightly coupled to the decompiler's printing state. When JADX decompiles a class, optimization passes rewrite usage information in-place:
* `InlineMethods.updateUsageInfo` folds synthetic accessors into their callers and re-points usage edges.
* `ClassModifier.modifySyntheticMethod` and `UsageInfoVisitor.replaceMethodUsage` mutate references during class transformation.
* `MethodNode.getUsed()` drops callee entries *on read* if `getUseIn()` no longer points back to the caller (`removeInvalidMethodsUsed`).

This creates a critical stability defect: a cold daemon (where no classes have been decompiled) returns a different callee graph than a warm daemon (where unrelated classes have been decompiled). 

```mermaid
graph TD
    A["JadxAnalyzerCore.getCallees"] --> B{"Class Decompiled?"}
    B -- "Cold (Pristine)" --> C["Default JADX usage graph"]
    B -- "Warm (Decompiled)" --> D["Mutated usage graph (Edges dropped)"]
    C --> E["Deterministic Result"]
    D --> F["False Negatives (Broken Chains)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityTest.java:18-51]()

---

## 2. Implementation: Direct Dex Scanning (`scanCallees` and `ICodeReader`)

To eliminate decompiler-induced order dependency, `jadx-mcp-server` bypasses the mutable usage graph for forward callee resolution. Instead, it extracts call edges directly from immutable dex bytecode instructions via `ICodeReader` [src/test/java/com/example/jadxmcpserver/core/DexTreeStabilityProbe.java:112-151]().

```mermaid
graph TD
    subCode["MethodNode"] --> Reader["MethodNode.getCodeReader()"]
    Reader --> Visitor["visitInstructions(insn)"]
    Visitor --> CheckOp["Check InsnIndexType == METHOD_REF"]
    CheckOp --> Decode["insn.decode()"]
    Decode --> Resolve["RootNode.resolveMethod(callee)"]
    Resolve --> Edge["Emit Internal / External Edge"]

    style subCode fill:none,stroke:#000,stroke-width:2px
    style Edge fill:none,stroke:#000,stroke-width:2px
```

The underlying bytecode scanner (`scanCallees`) inspects every instruction without triggering decompiler passes, guaranteeing identical answers regardless of server warmth [src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java:45-92]().

Sources: [src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java:45-92](), [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityTest.java:45-51]()

---

## 3. Internal vs. External Edges and Recursion (`callsSelf`)

The `getCallees` response bifurcates invoked methods into two distinct lists:

| Category | Description | Target Types |
| :--- | :--- | :--- |
| `callees` (Internal) | Methods that resolve to a valid `MethodNode` inside the loaded APK's `RootNode`. | Application code, custom classes [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:50-57]() |
| `external` | Methods whose targets cannot be resolved to an in-APK `MethodNode`. This includes framework APIs, SDK calls, and inherited methods dispatched via subclasses. | Android SDK (`android.util.Log`, `android.webkit.WebSettings`) [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:64-91]() |

### Resolution vs. Package Matching
`external` does not mean "non-application package". If an application class inherits a framework method (e.g., `findViewById` declared in `android.app.Activity` but invoked on `LogActivity`), resolution ties the invoke to the in-APK receiver subclass while remaining unresolvable in the dex body. Thus, it appears in `external` under the subclass name [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:83-91]().

### Direct Recursion (`callsSelf`)
Recursion is evaluated independently via `callsSelf()`. For methods invoking themselves (such as tree-traversal helpers), `callsSelf` returns `true`, providing a crucial termination guard for automated sink tracers [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:144-157]().

Sources: [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:30-157]()

---

## 4. Override Resolution and Type Hierarchy (`ClspGraph`)

Method override resolution relies on JADX's type hierarchy structures and class path graphs (`ClspGraph`). 

```mermaid
graph TD
    Root["RootNode.runPreDecompileStage()"] --> Clsp["ClspGraph / Type Hierarchy"]
    Clsp --> Attr["AType.METHOD_OVERRIDE Attached"]
    Attr --> Base["MethodOverrideAttr.getBaseMethods()"]
    Attr --> Over["MethodOverrideAttr.getOverrideList()"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Attr fill:none,stroke:#000,stroke-width:2px
```

As measured by override probes, executing `runPreDecompileStage()` populates `AType.METHOD_OVERRIDE` attributes across method nodes, exposing base definitions, overriding relations, and related method nodes across inheritance trees [src/test/java/com/example/jadxmcpserver/core/OverrideAttrProbe.java:71-95]().

Sources: [src/test/java/com/example/jadxmcpserver/core/OverrideAttrProbe.java:12-118]()

---

## 5. Cost and Stability Probes

Because forward callee extraction decodes bytecode instructions on demand rather than reading a pre-computed cache, execution cost is a key operational metric.

* **Per-Call Overhead**: Measured at approximately `0.0004 ms` to `0.0006 ms` per lookup, making it suitable for iterative graph walking and sink-tracing loops [src/test/java/com/example/jadxmcpserver/core/CalleeCostProbe.java:46-55]() [src/test/java/com/example/jadxmcpserver/core/CalleesTest.java:27-29]().
* **Equivalence Probes**: `CalleeDexEquivalenceProbe` verifies that dex-derived edges match pristine usage graphs across entire APKs before decompilation alters state [src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java:14-115]().

Sources: [src/test/java/com/example/jadxmcpserver/core/CalleeCostProbe.java:7-65](), [src/test/java/com/example/jadxmcpserver/core/CalleeDexEquivalenceProbe.java:14-155]()

---

# Page: Security Sink Sweep

# Security Sink Sweep

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java](src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepStabilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ToolStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/ToolStabilityProbe.java)

</details>



This leaf page details the implementation, matching semantics, data sources, and performance characteristics of whole-APK security sink discovery within `JadxAnalyzerCore`. The security sink sweep transforms identification of dangerous framework calls (such as WebView injections, dynamic code loading, file access, and process execution) from a decompile-and-read bottleneck into a rapid metadata scan.

---

## 1. Core Mechanics: `findSinkCallSites` and Unresolved Edges

The primary entry point for sink sweeps is `findSinkCallSites(List<String> customSinks, int limit)` in `JadxAnalyzerCore`. Rather than parsing or decompiling method bodies, the sweep iterates over every loaded class (`ClassNode`), method (`MethodNode`), and its unresolved call references (`getUnresolvedUsed()`) [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java:82-85](). 

An unresolved edge represents a call leaving the application dex into the Android framework or external SDKs. Because these calls point outside the compiled dex, they appear as metadata nodes (`MethodInfo`) containing the static receiver type and method name at the call site [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:18-22]().

```mermaid
graph TD
    UserRequest[""findSinkCallSites(null, 0)""] --> Core[""JadxAnalyzerCore""]
    Core --> LoadClasses[""RootNode.getClasses()""]
    LoadClasses --> MethodLoop[""MethodNode.getUnresolvedUsed()""]
    MethodLoop --> MatcherCheck[""ClspGraph.isImplements()""]
    MatcherCheck --> HitMap[""Map<String, Object> hits""]

    classDef default font-family:monospace;
```

**Sources:**
- `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:15-48`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java:61-85`

---

## 2. Default Sink Catalogue and Tagging

When called with a null or empty custom sink list, the sweep evaluates the built-in default sink catalogue [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:31-34]. The catalogue maps semantic vulnerability tags (such as `webview_loadurl`, `intent_launch`, `exec`, and `native_load`) to lists of fully qualified framework API signatures.

Every requested tag receives an explicit entry in the returned map, even if zero call sites match [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:75-83]. This distinguishes between "swept and found no matches" (empty list present under the tag key) and "never evaluated," enabling automated agents to perform negative assertions safely.

```mermaid
graph TD
    Catalogue[""DEFAULT_SINKS Catalogue""] --> TagWebView[""webview_loadurl: android.webkit.WebView.loadUrl""]
    Catalogue --> TagExec[""exec: java.lang.Runtime.exec""]
    Catalogue --> TagIntent[""intent_parse: android.content.Intent.parseUri""]
    
    TagWebView --> SweepEngine[""findSinkCallSites()""]
    TagExec --> SweepEngine
    TagIntent --> SweepEngine

    classDef default font-family:monospace;
```

**Sources:**
- `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:55-83`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:57-67`

---

## 3. Subtype Matching vs. Exact Matching

A major architectural challenge in sink discovery is resolving the receiver type. At bytecode call sites, the receiver is referenced by its *static type at the call*, which is frequently an application-specific subclass rather than the framework class itself (e.g., `jakhar.aseem.diva.InputValidation2URISchemeActivity` or an obfuscated wrapper like `com.facebook.ads.redexgen.X.SX` calling `loadUrl`) [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:27-30]().

- **Exact Matching (Rejected):** Comparing declaring classes strictly (`receiver.equals(sinkClass)`) misses all obfuscated or custom subclasses of framework components [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java:95-97].
- **Name-Only Matching (Rejected):** Matching solely on method names introduces massive false positives (e.g., matching any method named `write` across arbitrary classes instead of `FileOutputStream.write`) [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:106-118].
- **Subtype Matching (Adopted):** The sweep checks whether the receiver equals the target class *or* implements/extends it using JADX's class hierarchy graph (`ClspGraph.isImplements(recv, targetClass)`) [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:87-88]. Because `ClspGraph` is pre-built during APK loading, this check incurs no measurable performance overhead [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java:35-37].

```mermaid
graph TD
    CallSite[""MethodInfo callee (static type: com.foo.MyWebView)""] --> CheckName[""Method name == 'loadUrl'?""]
    CheckName -- Yes --> CheckSubtype[""ClspGraph.isImplements('com.foo.MyWebView', 'android.webkit.WebView')""]
    CheckSubtype -- True --> MatchFound[""Record Hit in Sink Catalogue""]
    CheckSubtype -- False --> Drop[""Ignore Call Site""]
    CheckName -- No --> Drop

    classDef default font-family:monospace;
```

**Sources:**
- `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:95-124`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java:86-102`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:83-92`

---

## 4. In-APK Resolution and `@resolved_in_apk`

When an application bundles a support library or explicitly overrides a framework sink method (e.g., `android.support.v4.content.LocalBroadcastManager.sendBroadcast`), the method declaration exists within the dex itself. Consequently, the call resolves internally and drops out of `getUnresolvedUsed()` [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:141-149].

To prevent these occurrences from turning into invisible false negatives, the analysis core inspects in-APK types that absorb the dispatch and reports them via the `@resolved_in_apk` metadata key in the sweep results.

**Sources:**
- `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:141-153`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:136-140`

---

## 5. Zero-Decompilation Guarantee, Blind Spots, and Cost Probes

### Zero-Decompilation Guarantee
The sink sweep operates entirely on pre-computed graph structures (`RootNode`, `ClspGraph`, `MethodInfo`), avoiding AST generation, source formatting, or string translation. Probes (`ToolStabilityProbe`, `SinkSweepStabilityProbe`) confirm that running thousands of class decompilations before or after a sink sweep does not alter or invalidate the sweep results [src/test/java/com/example/jadxmcpserver/core/ToolStabilityProbe.java:47-68].

### Performance Cost Probes
Measurements across large APKs (e.g., over 140,000 classes and 700,000 unresolved edges) demonstrate that a complete sink sweep executes in approximately **0.1 seconds** (roughly 100–150 ms) [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:101-116]. 

### Blind Spots
While metadata sweeping catches framework boundary crossings efficiently, overriding methods defined inside the APK require explicit traversal of `getUseIn()` references for those overriders [src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java:19-28].

**Sources:**
- `src/test/java/com/example/jadxmcpserver/core/ToolStabilityProbe.java:47-68`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:101-116`
- `src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java:14-33`
- `src/test/java/com/example/jadxmcpserver/core/SinkSweepStabilityProbe.java:33-48`

---

# Page: Name Resolution: Aliases, Pinning and Collisions

# Name Resolution: Aliases, Pinning and Collisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java](src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java)
- [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java](src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java)
- [src/test/java/com/example/jadxmcpserver/core/AliasDriftScopeProbe.java](src/test/java/com/example/jadxmcpserver/core/AliasDriftScopeProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/AliasStabilityTest.java](src/test/java/com/example/jadxmcpserver/core/AliasStabilityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassCollisionProbe.java](src/test/java/com/example/jadxmcpserver/core/ClassCollisionProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassCollisionServerProbe.java](src/test/java/com/example/jadxmcpserver/core/ClassCollisionServerProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java](src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClspProbe.java](src/test/java/com/example/jadxmcpserver/core/ClspProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/EnumFieldPopulationProbe.java](src/test/java/com/example/jadxmcpserver/core/EnumFieldPopulationProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java](src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/FieldAliasAndOverrideProbe.java](src/test/java/com/example/jadxmcpserver/core/FieldAliasAndOverrideProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/InnerClassResolutionProbe.java](src/test/java/com/example/jadxmcpserver/core/InnerClassResolutionProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/PinCostProbe.java](src/test/java/com/example/jadxmcpserver/core/PinCostProbe.java)

</details>



This leaf page details the name resolution mechanics within `jadx-mcp-server`, focusing on how JADX alias drift is mitigated through load-time pinning (`PinnedMethodNames` and `PinnedFieldNames`), how inner-class name collisions are resolved via `makeAliasRawFullName()`, and how enum field spelling variations are handled across decompiler phases.

---

## 1. The Alias Drift Phenomenon and Decompiler Dynamics

JADX assigns human-readable aliases to obfuscated dex entities (classes, methods, fields) during analysis and decompilation passes. However, these aliases are not immutable. As the decompiler runs various optimization and cleanup passes—such as `ClassModifier` removing synthetic bridge methods or `EnumVisitor` recovering enum constant names from `<clinit>`—the assigned alias of a method or field can shift [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:16-22](), [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java:24-28]().

For example, a synthetic bridge removal can cause `onCanceled2` to collapse into `onCanceled`, or `invoke2` into `invoke` [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:18-20](). In an MCP tool context, where an AI agent or analysis client records a method or field name in an early phase and queries it in a later phase against a long-lived, warmed JVM daemon, shifted aliases result in missing references ("method not found" or "field not found") rather than wrong answers [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:31-37]().

```mermaid
graph TD
    A["PristineDexTree"] -->|loadApk| B["PinningSnapshot"]
    B -->|PinnedMethodNames.pin| C["PinnedMethodMap"]
    B -->|PinnedFieldNames.pin| D["PinnedFieldMap"]
    A -->|DecompilationPasses| E["DecompiledTree"]
    E -->|ClassModifier| F["AliasDriftMethod"]
    E -->|EnumVisitor| G["AliasDriftField"]
    C -->|Fallback/Lookup| H["StableClientQuery"]
    D -->|Fallback/Lookup| H
```
*Diagram 1: Natural Language Space to Code Entity Space — Alias Drift and Load-Time Pinning Architecture*

Sources: `src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java`, `src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java`

---

## 2. Load-Time Pinning: `PinnedMethodNames` and `PinnedFieldNames`

To prevent name rot across sessions and analysis phases, `jadx-mcp-server` captures an immutable snapshot of all method and field aliases immediately upon loading the APK (`loadApk()`), before any decompiler passes mutate the tree [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:130-137](), [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java:73-81]().

### Method Pinning Implementation
`PinnedMethodNames` maps `MethodNode` instances to their pristine load-time alias strings [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:120-142](). Because `MethodInfo` hashes on immutable state (raw name, descriptor, and declaring class) rather than its modifiable alias, `MethodNode` serves as a stable key [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:74-81]().
* **Memory Footprint**: Measured at ~42.4 MB for a large production APK containing 872,119 methods, constructed in ~0.106 s [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:67-70]().
* **Scope**: Class aliases are deliberately *not* pinned because empirical measurements show zero class alias drift across entire APK decompilations [src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java:83-88]().

### Field Pinning Implementation
Initially, field pinning was omitted under the assumption that fields did not drift [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java:16-22](). However, `EnumVisitor` renames enum constant fields during decompilation (e.g., obfuscated field `f2385a` becomes `NONE`) [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java:24-37](). `PinnedFieldNames` mirrors method pinning to capture field aliases at load time [src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java:61-91]().

| Component | Target Node | Key Mechanism | Drift Rate (Large APK) | Memory Cost |
| :--- | :--- | :--- | :--- | :--- |
| `PinnedMethodNames` | `MethodNode` | `MethodInfo` shortId / hashCode | ~0.03% (230 / 872k) | ~42.4 MB |
| `PinnedFieldNames` | `FieldNode` | `FieldInfo` raw name & descriptor | ~0.23% (1,958 / 861k) | ~38.0 MB |
| Class Aliases | `ClassNode` | N/A (Unpinned) | 0.00% (0 / 141k) | 0 B |

Sources: `src/main/java/com/example/jadxmcpserver/core/PinnedMethodNames.java`, `src/main/java/com/example/jadxmcpserver/core/PinnedFieldNames.java`, `src/test/java/com/example/jadxmcpserver/core/PinCostProbe.java`

---

## 3. Inner-Class Name Collisions and `makeAliasRawFullName()`

A structural collision occurs in JADX because `ClassInfo.getAliasFullName()` concatenates inner classes with a dot (`.`), matching the exact character used to separate packages from classes [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java:22-28](). 

### The Ambiguity Problem
* **Collision Pattern**: A top-level class named `dd.qtm` and an inner class `dd$qtm` (rendered as `dd.qtm`) produce identical alias full names [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java:22-28]().
* **JADX Lookup Failure**: Default lookups via `searchJavaClassByAliasFullName()` utilize a `findFirst()` scan over this ambiguous string, frequently returning an empty synthetic stub (`0` methods, `0` fields) while hiding the real class [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java:29-33]().

```mermaid
graph TD
    A["ClientQuery: dd.qtm"] --> B{"Collision Resolver"}
    B -->|Standard Dot Spacing| C["JadxDecompiler.searchJavaClassByAliasFullName"]
    C --> D["SynthesizedStubClass (0 methods) [HIDDEN REAL CLASS]"]
    B -->|makeAliasRawFullName| E["DollarSpelling: dd$qtm"]
    E --> F["RealTargetClass (21 methods) [REACHABLE]"]
```
*Diagram 2: Natural Language Space to Code Entity Space — Inner-Class Collision Resolution and Routing*

Sources: `src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java`, `src/test/java/com/example/jadxmcpserver/core/ClassCollisionProbe.java`

### Mitigation via `makeAliasRawFullName()`
To ensure every colliding class remains uniquely addressable without breaking existing dotted paths (`android.support.design.widget.HeaderBehavior.FlingRunnable`), the core engine implements `makeAliasRawFullName()` to expose dollar-separated (`$`) spellings for inner classes [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java:120-136](), [src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java:165-168](). `getAllClasses` and class lookup routines filter out ambiguous shared strings from primary listings while ensuring the explicit dollar notation resolves correctly [src/test/java/com/example/jadxmcpserver/core/ClassCollisionServerProbe.java:40-94]().

Sources: `src/test/java/com/example/jadxmcpserver/core/ClassNameAmbiguityTest.java`, `src/test/java/com/example/jadxmcpserver/core/ClassCollisionServerProbe.java`, `src/test/java/com/example/jadxmcpserver/core/ClassCollisionProbe.java`

---

## 4. Inner-Class and Enum Field Spelling Resolution

Decompiler execution order alters how references to enum constants and inner classes are rendered in source text versus metadata queries [src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java:22-38]().

### Enum Field Spelling Discrepancy
When a referencing class is decompiled *before* its target enum class has been processed, JADX outputs the raw dex field name (`zzhqb.zzd`) rather than the deobfuscated constant name (`zzhqb.ASYMMETRIC_PUBLIC`) [src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java:22-38](). 
* **Metadata vs Source**: `getFieldsOfClass()` queries the underlying dex structure directly and consistently returns the raw spelling (`zzd`), whereas decompiled source code text (`getClassSource()`) depends heavily on whether the enum class was visited earlier in the request history [src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java:31-38]().
* **`@ambiguous` Markers**: If enum field population synthesizes duplicate field nodes during `EnumVisitor` execution, cross-reference resolvers emit `@ambiguous` notices to guide tool users toward precise field descriptors [src/test/java/com/example/jadxmcpserver/core/EnumFieldPopulationProbe.java:16-24]().

Sources: `src/test/java/com/example/jadxmcpserver/core/EnumRefSpellingProbe.java`, `src/test/java/com/example/jadxmcpserver/core/EnumFieldPopulationProbe.java`, `src/test/java/com/example/jadxmcpserver/core/InnerClassResolutionProbe.java`

---

# Page: Response Budgeting and Markers

# Response Budgeting and Markers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java](src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java)
- [src/test/java/com/example/jadxmcpserver/core/GuardAsymmetryProbe.java](src/test/java/com/example/jadxmcpserver/core/GuardAsymmetryProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java](src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java)
- [src/test/java/com/example/jadxmcpserver/core/JsonCostNonAsciiProbe.java](src/test/java/com/example/jadxmcpserver/core/JsonCostNonAsciiProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/NoLimitToolSizeTest.java](src/test/java/com/example/jadxmcpserver/core/NoLimitToolSizeTest.java)
- [src/test/java/com/example/jadxmcpserver/core/OverridesTest.java](src/test/java/com/example/jadxmcpserver/core/OverridesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java](src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java](src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/WidestCappedQueryProbe.java](src/test/java/com/example/jadxmcpserver/core/WidestCappedQueryProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/WidestListProbe.java](src/test/java/com/example/jadxmcpserver/core/WidestListProbe.java)

</details>



## Purpose and Scope
This page details the response budgeting, size constraints, and diagnostic marker system implemented within the JADX analysis core (`JadxAnalyzerCore`). Because Android APK static analysis frequently yields massive result sets (such as tens of thousands of classes, deep reference trees, or megabyte-scale method sources), the server enforces strict result limits (`DEFAULT_RESULT_LIMIT`), byte-cost bounds, and pre-serialisation JSON cost estimation (`jsonCostOf`) to prevent memory exhaustion and accidental file dumps. When payloads exceed configured thresholds, uniform semantic markers (`@truncated`, `@oversized`, `@rejected`, `@ambiguous`) are injected into the payload structure.

---

## 1. Result Limits and Soft Byte Budgets (`DEFAULT_RESULT_LIMIT`)
To protect against runaway queries (such as querying short method names like `"in"` or `"et"` across a massive DEX tree), tools operating on lists enforce a default item count ceiling via `DEFAULT_RESULT_LIMIT` (typically set to 1,000 entries) [src/test/java/com/example/jadxmcpserver/core/WidestCappedQueryProbe.java:49-49] [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:56-64].

Unlike a rigid string-length floor, the result limit behaves as a deterministic cutoff. If an unconstrained query is submitted (e.g., `getAllClasses()`), the core truncates the collection at `DEFAULT_RESULT_LIMIT` and appends a truncation marker to alert the caller [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:57-64]. Passing a limit of `0` explicitly requests an unbounded response, bypassing the default limit [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:95-104].

```
+-------------------------------------------------------+
| Natural Language Space: Unconstrained Tool Request    |
|   - "List all classes" / searchMethodByName("in")     |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| Code Entity Space: JadxAnalyzerCore API Execution     |
|   - JadxAnalyzerCore.getAllClasses(String, int limit) |
|   - JadxAnalyzerCore.DEFAULT_RESULT_LIMIT (1000)      |
+-------------------------------------------------------+
                           |
           +---------------+---------------+
           | Limit == 0?   | Limit > 0?
           v               v
    [Return Full Set]   [Slice to Limit & Append Marker]
```
*Diagram 1: Result Limit Decision Path from Natural Language Request to `JadxAnalyzerCore` Implementation.*

Sources: `src/test/java/com/example/jadxmcpserver/core/WidestCappedQueryProbe.java`, `src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java`

---

## 2. JSON Cost Estimation (`jsonCostOf`)
Size guards cannot afford to fully serialise a 10 MB payload just to verify whether it exceeds a byte threshold. Instead, `JadxAnalyzerCore.jsonCostOf(Object)` estimates the exact wire-format byte size of nested data structures (maps, lists, strings, and scalars) prior to conversion [src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java:18-36].

The estimator mimics Jackson’s UTF-8 serialisation costs, adjusting for container punctuation and string lengths, plus a constant error term (+1 byte) to account for the outermost value's phantom trailing comma [src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java:32-58]. This ensures that guards for list and map structures (such as `findSinkCallSites` and component inventories) match real Jackson output without under-reporting [src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java:79-94].

Sources: `src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java`, `src/test/java/com/example/jadxmcpserver/core/JsonCostNonAsciiProbe.java`

---

## 3. Marker Taxonomy (`@truncated`, `@oversized`, `@rejected`, `@ambiguous`)
When results breach item count caps or byte allocation boundaries, responses include structured markers prefixed with `@` [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:132-148]:

| Marker Prefix | Constant Field Name | Trigger Condition |
| :--- | :--- | :--- |
| `@truncated` | `TRUNCATION_MARKER_PREFIX` | Item count exceeded `DEFAULT_RESULT_LIMIT` or list boundaries [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:60-63]. |
| `@oversized` | `OVERSIZED_MARKER_PREFIX` | Total estimated JSON cost exceeds byte boundaries (e.g., `OVERSIZED_RESPONSE_BYTES`) [src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java:124-124]. |
| `@rejected` | `REJECTED_MARKER_PREFIX` | Query string too broad or malformed (e.g., single-character search sweeps that risk excessive generation) [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:135-136]. |
| `@ambiguous` | *N/A* | Multiple matching overloads or resolution collisions [src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java:127-128]. |

```
+-------------------------------------------------------+
| Code Entity Space: Payload Validation Engine          |
|   - JadxAnalyzerCore.jsonCostOf()                     |
|   - OVERSIZED_MARKER_PREFIX / TRUNCATION_MARKER       |
+-------------------------------------------------------+
                           |
         +-----------------+-----------------+
         | Size > Threshold| Count > Limit   |
         v                 v
   [Inject @oversized]   [Inject @truncated]
         |                 |
         +--------+--------+
                  |
                  v
+-------------------------------------------------------+
| Natural Language Space: Client Diagnostic Feedback    |
|   - Marker received by MCP Client with size metadata  |
+-------------------------------------------------------+
```
*Diagram 2: Marker Injection Pipeline from Core Validation Logic to Client Payload.*

Sources: `src/test/java/com/example/jadxmcpserver/core/JsonCostEstimateTest.java`, `src/test/java/com/example/jadxmcpserver/DefaultResultLimitTest.java`

---

## 4. Outline Fallback and Uncapped Tool Protections
Certain high-detail extraction tools (such as class source extraction or smali generation) do not accept byte limits in their standard parameter lists, relying instead on internal instruction volume analysis and outline fallbacks [src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java:18-28]. 

To evaluate worst-case scenarios, probes rank method declarations by their underlying DEX instruction units (`ICodeReader.getUnitsCount()`) [src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java:44-55]. When method bodies or class definitions cross size parameters, the core falls back to an outline representation or injects length boundaries to keep wire payloads bounded [src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java:64-77].

Sources: `src/test/java/com/example/jadxmcpserver/core/UncappedStringToolProbe.java`, `src/test/java/com/example/jadxmcpserver/core/NoLimitToolSizeTest.java`

---

## 5. Guard Asymmetry and Whole-Response Validation
Different analyzer tools implement varying guard strategies, creating structural asymmetries [src/test/java/com/example/jadxmcpserver/core/GuardAsymmetryProbe.java:14-18]:

- **Per-List Guards vs. Whole-Response Guards:** Tools like `get_callees` and `get_overrides` evaluate child collections independently (e.g., `callees` vs `external` lists, or `baseMethods` vs `overriddenBy`), whereas multi-list containers like `getTypeHierarchy` and `findSinkCallSites` evaluate the aggregate payload cost [src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java:16-24].
- **Count Caps vs. Byte Budgets:** Uncapped list tools (such as component inventories for exported and deeplink components) enforce item count caps (e.g., 1,000 entries) but require supplementary byte guards because individual intent-filter records can vary significantly in size [src/test/java/com/example/jadxmcpserver/core/NoLimitToolSizeTest.java:18-28].

Empirical sweeps across large production APK fixtures demonstrate that while extreme edge cases remain rare, comprehensive whole-response budgeting ensures uniform safety across all endpoints [src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java:36-52].

Sources: `src/test/java/com/example/jadxmcpserver/core/WholeResponseGuardProbe.java`, `src/test/java/com/example/jadxmcpserver/core/GuardAsymmetryProbe.java`, `src/test/java/com/example/jadxmcpserver/core/NoLimitToolSizeTest.java`

---

# Page: Testing and Verification Strategy

# Testing and Verification Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/README.md](src/test/java/com/example/jadxmcpserver/README.md)
- [src/test/java/com/example/jadxmcpserver/TestSuite.java](src/test/java/com/example/jadxmcpserver/TestSuite.java)

</details>



The testing and verification architecture of `jadx-mcp-server` ensures both functional correctness and analytical fidelity when processing Android APK static analysis payloads. The framework bridges deterministic unit and suite assertions with executable measurement probes that monitor analyzer warmth, state caching, and documentation claims.

For details on running the test harness via Maven or shell scripts, consult `[src/test/java/com/example/jadxmcpserver/README.md:1-103]()`.

```mermaid
graph TD
    A["TestSuite"] --> B["CoreFunctionalityTest"]
    A --> C["ApiFunctionalityTest"]
    A --> D["CliFunctionalityTest"]
    A --> E["BackwardCompatibilityTest"]
    B --> F["JadxAnalyzerCore"]
    C --> G["JadxApkAnalyzerAPI"]
    D --> H["JadxApkAnalyzerCLI"]
    E --> I["JadxApkAnalyzer"]

    sub5.1["For details, see 5.1 Functional and Suite Tests"]
```
Sources: `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]`, `[src/test/java/com/example/jadxmcpserver/README.md:1-12]`

---

## 5.1 Functional and Suite Tests

The core validation suite is organized around distinct architectural layers of the Java daemon, verifying everything from low-level JADX graph manipulation up to REST controllers and interactive command-line interfaces. Test execution is centrally managed by `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]()`, which coordinates `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-110]()`, `[src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:1-127]`, and legacy wrappers.

For detailed breakdown of test modes (`core`, `api`, `cli`, `compat`, `all`), assertions, and suite configurations, see [Functional and Suite Tests](#5.1).

Sources: `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]`, `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-110]`, `[src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:1-127]`

---

## 5.2 Stability and Reproducibility Probes

Beyond functional assertions, the verification strategy incorporates measurement probes to evaluate analyzer stability across warm versus cold cache states. These probes measure deep reload behavior, index compaction consistency, name resolution stability (`makeAliasRawFullName`), and dex tree structural stability under repeated queries.

For details on warmth-sensitive assertions and metric tracking, see [Stability and Reproducibility Probes](#5.2).

```mermaid
graph TD
    W["ColdStartProbe"] --> X["JadxAnalyzerCoreLoad"]
    X --> Y["WarmStateCache"]
    Y --> Z["DeepReloadVerification"]
    
    sub5.2["For details, see 5.2 Stability and Reproducibility Probes"]
```
Sources: `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:18-28]`, `[src/test/java/com/example/jadxmcpserver/README.md:54-67]`

---

## 5.3 Documentation Claim and Figure Verification

To prevent drift between code capabilities and user-facing documentation, the repository employs automated verification mechanisms (`ToolDocstringTest`, `DocClaims`, and `CheckedFigures`). These components parse tool docstrings against implementation boundaries defined in `tool-docstring-claims.md`, keeping performance numbers, result limits, and supported parameters honest.

For details on docstring claim contracts and validation scripts, see [Documentation Claim and Figure Verification](#5.3).

Sources: `[src/test/java/com/example/jadxmcpserver/README.md:1-103]`

---

# Page: Functional and Suite Tests

# Functional and Suite Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java)
- [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java](src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java)
- [src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/README.md](src/test/java/com/example/jadxmcpserver/README.md)
- [src/test/java/com/example/jadxmcpserver/TestSuite.java](src/test/java/com/example/jadxmcpserver/TestSuite.java)

</details>



## Purpose and Scope

The test infrastructure located in `src/test/java/com/example/jadxmcpserver/` provides comprehensive validation for the refactored JADX Analyzer architecture [src/test/java/com/example/jadxmcpserver/README.md:1-15]. The suite ensures correctness across raw core functionality, API wrapper serialization, interactive CLI flows, and backward compatibility for legacy entry points [src/test/java/com/example/jadxmcpserver/README.md:5-15]. 

---

## Test Suite Orchestration (`TestSuite`)

The `TestSuite` class serves as the central test runner [src/test/java/com/example/jadxmcpserver/TestSuite.java:5-8]. It accepts an APK file path and an optional test mode argument (`core`, `api`, `cli`, `compat`, `all`, `interactive`), validates the existence of the APK file, and dispatches execution to individual functional test classes [src/test/java/com/example/jadxmcpserver/TestSuite.java:10-73].

Title: "TestSuite Orchestration Flow"
```mermaid
graph TD
    Start["main(args)"] --> CheckArgs{args.length == 0?}
    CheckArgs -- Yes --> ShowUsage["Print Usage & Exit"]
    CheckArgs -- No --> CheckFile{File exists?}
    CheckFile -- No --> ErrFile["Print Error & Exit"]
    CheckFile -- Yes --> SwitchType[Switch testType]
    
    SwitchType -->|"core"| Core[RunCoreTest]
    SwitchType -->|"api"| Api[RunApiTest]
    SwitchType -->|"cli"| Cli[RunCliTest]
    SwitchType -->|"compat"| Compat[RunCompatibilityTest]
    SwitchType -->|"all"| All[RunAllTests: non-interactive]
    SwitchType -->|"interactive"| Inter[RunAllTests: include CLI]
    
    Core --> ResultCheck{Success?}
    Api --> ResultCheck
    Cli --> ResultCheck
    Compat --> ResultCheck
    All --> ResultCheck
    Inter --> ResultCheck
    
    ResultCheck -- Yes --> SuccessExit["Exit 0: Success"]
    ResultCheck -- No --> FailExit["Exit 1: Failure"]
```
Sources: `src/test/java/com/example/jadxmcpserver/TestSuite.java:10-148`

---

## Core Functionality Verification (`CoreFunctionalityTest`)

`CoreFunctionalityTest` exercises `JadxAnalyzerCore` directly without intermediate wrappers [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-10]:

1. **APK Loading**: Invokes `JadxAnalyzerCore.loadApk()` [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:23-27].
2. **Metadata & Manifest**: Validates `getApkInfo()`, `getAndroidManifest()`, and `getMainActivityClass()` [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:29-60].
3. **Class, Method, and Field Enumeration**: Tests `getAllClasses()`, `getMethodsOfClass()`, and `getFieldsOfClass()` [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:34-72].
4. **Source Extraction & Search**: Verifies `getMethodByName()` and keyword searches via `searchMethodByName("onCreate")` [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:73-87].
5. **Resource Cleanup**: Ensures `core.close()` is called in a `finally` block [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:93-95].

Sources: `src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:10-96`

---

## API Layer and Serialization Testing (`ApiFunctionalityTest`)

`ApiFunctionalityTest` validates the `JadxApkAnalyzerAPI` facade class [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:5-8], ensuring that method calls properly delegate to core components and return correctly structured Java `Map` and `List` objects suitable for serialization:

- **Load & Inspect**: Verifies `api.loadApk(args[0])` returning result maps [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:20-23].
- **CRUD Operations**: Exercises class source extraction (`api.getClassSource()`), method inspection, field listing, and method source fetching (`api.getMethodSource()`) [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:25-68].
- **Component & Manifest Queries**: Tests `api.searchMethod()`, `api.getExportedComponents()`, `api.getAndroidManifest()`, and `api.getMainActivity()` [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:71-96].
- **Error Handling**: Verifies that requesting resources for non-existent classes (e.g., `api.getClassSource("non.existent.Class")`) correctly throws and catches exceptions [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:98-105].

Sources: `src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:8-113`

---

## Interactive CLI and Backward Compatibility Testing

### CLI Functionality Test (`CliFunctionalityTest`)
`CliFunctionalityTest` instantiates `JadxApkAnalyzerCLI` with the target APK and starts the interactive menu loop, allowing manual or scripted verification of terminal-based commands [src/test/java/com/example/jadxmcpserver/CliFunctionalityTest.java:8-23].

### Backward Compatibility Test (`BackwardCompatibilityTest` & `JadxApkAnalyzer`)
`BackwardCompatibilityTest` and the deprecated `JadxApkAnalyzer` class ensure that legacy client code depending on the old root analyzer class continues to compile and execute while correctly logging deprecation warnings [src/test/java/com/example/jadxmcpserver/BackwardCompatibilityTest.java:1-21, src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java:1-46].

Title: "Test Infrastructure Code Entity Mapping"
```mermaid
classDiagram
    class TestSuite {
        +main(String[] args)
        -runCoreTest(String)
        -runApiTest(String)
        -runCliTest(String)
        -runCompatibilityTest(String)
        -runAllTests(String, boolean)
    }

    class CoreFunctionalityTest {
        +main(String[] args)
        -extractMethodName(String)
    }

    class ApiFunctionalityTest {
        +main(String[] args)
        -extractMethodName(String)
    }

    class CliFunctionalityTest {
        +main(String[] args)
    }

    class BackwardCompatibilityTest {
        +main(String[] args)
    }

    class JadxAnalyzerCore {
        +loadApk()
        +getApkInfo()
        +getAllClasses()
        +getExportedComponents()
        +getMethodByName(String, String)
        +close()
    }

    class JadxApkAnalyzerAPI {
        +loadApk(String)
        +getAllClasses()
        +getClassSource(String)
        +getMethodSource(String, String)
        +close()
    }

    class JadxApkAnalyzerCLI {
        +start()
        +showInteractiveMenu()
    }

    class JadxApkAnalyzer {
        +start()
        +showInteractiveMenu()
    }

    TestSuite --> CoreFunctionalityTest : dispatches core
    TestSuite --> ApiFunctionalityTest : dispatches api
    TestSuite --> CliFunctionalityTest : dispatches cli
    TestSuite --> BackwardCompatibilityTest : dispatches compat

    CoreFunctionalityTest --> JadxAnalyzerCore : tests directly
    ApiFunctionalityTest --> JadxApkAnalyzerAPI : tests API wrapper
    CliFunctionalityTest --> JadxApkAnalyzerCLI : tests interactive CLI
    BackwardCompatibilityTest --> JadxApkAnalyzer : wraps deprecated class
    JadxApkAnalyzer --> JadxApkAnalyzerCLI : delegates to CLI
```
Sources: `src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149`, `src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-96`, `src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:1-114`, `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzer.java:1-46`

---

# Page: Stability and Reproducibility Probes

# Stability and Reproducibility Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceReproducibilityProbe.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceReproducibilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java)
- [src/test/java/com/example/jadxmcpserver/core/NameKindReproProbe.java](src/test/java/com/example/jadxmcpserver/core/NameKindReproProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java](src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java)

</details>



## Purpose and Scope

This section details the stability and reproducibility testing strategy used in `jadx-mcp-server` to measure how the UI-less JADX analysis engine (`JadxAnalyzerCore`) behaves under varying operational histories. Because JADX relies on mutable internal states (such as deferred pass execution, deobfuscation passes, and cached code resolution lists), queries against an APK can produce different results depending on whether the system is in a **cold state** (pristine JVM load) or a **warm state** (after processing hundreds or thousands of unrelated classes or members).

The measurement suite provides dedicated probes and invariants to quantify alias drift, source divergence, callee instability, and warmth-sensitive assertions across different execution histories.

```mermaid
graph TD
    sub52[""Natural Language: Warm vs Cold State / Deep Reload""] -->|Maps to| cc[""ClassSourceStabilityProbe.java: main()""]
    sub52 -->|Validated by| cst[""ClassSourceStabilityTest.java: theSourceIsTheSameAfterTheRestOfTheApkIsDecompiled""]
    sub52 -->|Analyzed by| core[""JadxAnalyzerCore: getClassSource()""]

    Sources: src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153, src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java:110-122
```

Sources: `src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153`, `src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java:110-122`

---

## Warm vs. Cold State and Deep Reload Mechanics

In `jadx-mcp-server`, operations are heavily influenced by the JVM process lifecycle. 
* **Cold State**: Occurs immediately after `loadApk()` [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java:36]() where no classes have been decompiled or passed through auxiliary transformations.
* **Warm State**: Arises after decompiling classes or performing member listings and index sweeps. Certain passes (such as enum field renaming or inner-class resolution) mutate global decompiler state.
* **Deep Reload**: The process of re-instantiating `JadxAnalyzerCore` or resetting underlying root nodes to guarantee a fixed point.

The harness `ClassSourceStabilityProbe` [src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153]() executes multi-process runs to capture genuine cold baselines versus warm residue without cross-contamination from prior requests within a single long-lived JVM.

```mermaid
graph TD
    Cold[""Cold State: Fresh loadApk()""] -->|Decompile N Classes| Warm[""Warm State: Post-Decompilation Residue""]
    Warm -->|Deep Reload / Fixed Point| Reload[""Reloaded State: Canonical Baseline""]
    Reload -->|Measure Divergence| Diff[""Diff Analysis: ClassSourceStabilityProbe""]

    Sources: src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153
```

Sources: `src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153`

---

## Class-Source Stability and Reproducibility

Class source retrieval via `JadxAnalyzerCore.getClassSource(String)` is subject to history-dependent mutation. The stability probes evaluate whether decompiled text remains constant under different warm-up shapes (e.g., prefix, spread, random, or reversed order reads).

As documented in `ClassSourceStabilityTest` [src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java:18-42](), small fixtures like `DivaApplication.apk` show zero divergence across 359 probed classes. However, large production APKs exhibit noticeable variance:
* **Forward Warm-up**: Decompiling 3,000 top-level classes and all enums yields minor divergence in a small subset of classes.
* **Reverse-Order Re-read**: Asking probes in the opposite order [src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java:134-144]() increases the observed drift significantly, proving that request history directly shapes the AST output.

| Warm-up / History Mode | Description | Small Fixture Drift (`DivaApplication.apk`) | Large Production APK Drift |
| :--- | :--- | :--- | :--- |
| `none` (Control) | No warm-up, forward probe order | 0 / 359 | 0 / 2,810 |
| `source` | Decompile first N top-level classes | 0 / 359 | 4 / 2,810 |
| `rev` | Reverse order probe read (no warm-up) | 0 / 359 | 41 / 2,810 |
| `index` | Build `DexReverseIndex` (bytecode only) | 0 / 359 | 0 / 2,810 |

Sources: `src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityProbe.java:70-153`, `src/test/java/com/example/jadxmcpserver/core/ClassSourceStabilityTest.java:18-173`

---

## Name-Kind Reproducibility and Alias Pinning

Methods, fields, and classes undergo aliasing and deobfuscation during analysis. While method alias behavior is well-controlled, fields and inner classes present unique reproducibility challenges investigated by `NameKindReproProbe` [src/test/java/com/example/jadxmcpserver/core/NameKindReproProbe.java:23-45]():

1. **The Field List Latch**: `JavaClass.listsLoaded` is set upon the first field query (`JavaClass.getFields()`), latching the list permanently. Asking twice in the same JVM cannot reveal drift; drift depends on whether the *first* request preceded or followed the decompiler pass.
2. **Order Dependency**: `getFieldsOfClass` invokes `JavaClass.load()`, which implicitly triggers decompilation. Cold measurements must occur before any field passes execute.
3. **Alias Drift & Pinning**: Field aliases can shift when owners are decompiled out-of-order. Identity-keyed vs. hash-keyed comparisons reveal alias movement across passes.

```mermaid
graph TD
    sub52_nk[""Natural Language: Name-Kind Repro & Alias Drift""] -->|Maps to| nkr[""NameKindReproProbe.java: main()""]
    nkr -->|Inspects Fields| fn[""FieldNode.getFieldInfo().getAlias()""]
    nkr -->|Inspects Classes| jc[""JavaClass.load()""]

    Sources: src/test/java/com/example/jadxmcpserver/core/NameKindReproProbe.java:23-164
```

Sources: `src/test/java/com/example/jadxmcpserver/core/NameKindReproProbe.java:23-164`

---

## Dex Tree Stability and Callee Probes

The `CalleeStabilityProbe` [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java:23-32]() measures whether decompiling a class alters the answers provided by `get_callees` (`MethodNode.getUsed()`, `MethodNode.getUnresolvedUsed()`, and `MethodNode.getUseIn()`).

The probe sweeps every method's edge counts on a pristine tree, decompiles top-level classes up to a given limit, sweeps again, and reports:
* **Lost / Gained Edges**: Methods whose resolved internal/external call counts shrink or grow after downstream decompilation passes execute.
* **Alias Name Stability**: Ensuring that the string identifiers (`cls.getClassInfo().getAliasFullName() + "." + mth.getMethodInfo().getAlias()`) [src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java:112-121]() passed back to MCP agents remain stable.

Sources: `src/test/java/com/example/jadxmcpserver/core/CalleeStabilityProbe.java:23-140`

---

## Warmth-Sensitive Assertions

`WarmthSensitiveAssertionProbe` [src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java:19-20]() quantifies specific hardcoded assertions about daemon warmth. It validates three core measurements:
1. **`getAllClasses` Stability**: Whether class lists remain identical and sorted [src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java:25-60]() after warm-up decompilation.
2. **`R` Table Source Length**: Measuring character lengths for generated resource classes (`com.example.app.R.id`) under cold vs. warm vs. reverse-order histories [src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java:63-128]().
3. **Smali Output Invariance**: Checking whether `getSmaliOfClass` outputs for kotlin standard collections (`kotlin.collections.ArraysKt___ArraysKt`) [src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java:67-104]() shift after unrelated decompilation sweeps.

Sources: `src/test/java/com/example/jadxmcpserver/core/WarmthSensitiveAssertionProbe.java:19-147`

---

# Page: Documentation Claim and Figure Verification

# Documentation Claim and Figure Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/CheckedFigures.java](src/test/java/com/example/jadxmcpserver/CheckedFigures.java)
- [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java](src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java)
- [src/test/java/com/example/jadxmcpserver/core/DocClaims.java](src/test/java/com/example/jadxmcpserver/core/DocClaims.java)
- [src/test/resources/tool-docstring-claims.md](src/test/resources/tool-docstring-claims.md)

</details>



## Purpose and Scope

This page documents the verification architecture designed to prevent documentation drift between code constants, model instructions (`@mcp.tool` docstrings), and measured metrics in `jadx-mcp-server`. Because Large Language Models rely directly on tool docstrings in `mcp_server/jadx_mcp.py` to make execution decisions, stale numbers or mismatched units (such as bytes versus characters) can cause silent failures or inefficient tool usage. 

To guarantee that documentation remains honest, the test suite implements an automated pipeline composed of `ToolDocstringTest.java`, `CheckedFigures.java`, `DocClaims.java`, and `tool-docstring-claims.md`. This pipeline parses tool docstrings, extracts all measurement-shaped figures, validates them against programmatic measurements or explicit unverified declarations, and fails the build if any discrepancy is detected.

Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:22-60](), [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:10-42]()

---

## The Prompt-as-Contract Principle

In `jadx-mcp-server`, a `@mcp.tool` docstring is treated as an executable contract rather than a passive comment. When a model evaluates whether to invoke a tool, parse a result, or respect a payload limit (such as `DEFAULT_RESULT_LIMIT` or `DEFAULT_MAX_BYTES`), it reads the exact string defined in `mcp_server/jadx_mcp.py`. 

The test framework extracts these docstrings via regular expressions, concatenates them into a unified prose block, and verifies every numeric claim against a known source of truth.

```mermaid
graph TD
    A["PythonToolDocstrings"] --> B["ToolDocstringTestExtract"]
    B --> C["UnifiedProseString"]
    C --> D["CheckedFiguresScanner"]
    D --> E["ClaimsBlockValidation"]
    D --> F["UnverifiedBlockValidation"]

    sub: "Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:82-107]()"
```
Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:82-107]()

---

## Claim Registry and Measurement: `DocClaims`

The `DocClaims` class acts as the programmatic registry linking claimed figures to executable measurements (`Measure` lambdas). It categorizes claims into source-tree properties (requiring no APK) and optional application-specific measurements.

Key components of `DocClaims`:
* `DocClaims.Measure`: A functional interface producing a formatted string representing a measured value [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:57-59]().
* Code-level claims (`code(...)`): Registers properties like `DEFAULT_RESULT_LIMIT`, `DEFAULT_MAX_BYTES`, `DEFAULT_SOFT_BYTES`, and `DEFAULT_CALL_SITE_LIMIT` directly from `JadxAnalyzerCore` constants [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:105-138]().
* Memoization (`memo(...)`): Caches measurement results to avoid redundant evaluations [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:109-117]().

```mermaid
graph TD
    DocClaimsRegistry["DocClaims"] --> CodeClaims["code() Definitions"]
    CodeClaims --> LimitResult["DEFAULT_RESULT_LIMIT: 1000"]
    CodeClaims --> LimitBytes["DEFAULT_MAX_BYTES: 1,048,576"]
    CodeClaims --> LimitSoft["DEFAULT_SOFT_BYTES: 8,192"]
    CodeClaims --> LimitCallSite["DEFAULT_CALL_SITE_LIMIT: entries per sink"]

    sub: "Sources: [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:121-138]()"
```
Sources: [src/test/java/com/example/jadxmcpserver/core/DocClaims.java:10-138]()

---

## Figure Extraction and Validation Engine: `CheckedFigures`

The `CheckedFigures` parser scans arbitrary prose and identifies "figure shapes" — numeric patterns that typically represent measurements, such as thousands-separated integers, percentages, storage units (`KiB`, `MB`, `bytes`), or bare numbers of four or more digits.

### Figure Shape Detection Rules
1. **Thousands-Separated Numbers**: Matches patterns like `1,048,576`.
2. **Percentages**: Matches numbers followed by `%`.
3. **Byte / Time Units**: Matches numbers followed by `MiB`, `GiB`, `KiB`, `MB`, `GB`, `KB`, `kB`, or `s`.
4. **Large Integers**: Matches bare numbers $\ge 1000$ (`\\d{4,}`) [src/test/java/com/example/jadxmcpserver/CheckedFigures.java:96-101]().
5. **Date Masking**: ISO dates (`YYYY-MM-DD`) are explicitly masked out prior to scanning to prevent them from being misclassified as measurements [src/test/java/com/example/jadxmcpserver/CheckedFigures.java:90]().

```mermaid
graph TD
    ProseInput["DocstringOrMarkdownProse"] --> MaskDates["Mask ISO Dates"]
    MaskDates --> MatchShapes["Apply SHAPES Priority Patterns"]
    MatchShapes --> BuildFigureList["Extract Canonical Figure Objects"]
    BuildFigureList --> ValidateAgainstBlocks["Compare against claims and unverified blocks"]

    sub: "Sources: [src/test/java/com/example/jadxmcpserver/CheckedFigures.java:121-149]()"
```
Sources: [src/test/java/com/example/jadxmcpserver/CheckedFigures.java:90-149]()

---

## Test Suite Enforcement: `ToolDocstringTest`

`ToolDocstringTest` integrates the docstring reader, the claim registry, and the figure scanner into JUnit 5 tests. It enforces four primary invariants:

1. **`everyToolDocstringIsFound`**: Verifies that exactly 23 tool docstrings are successfully parsed from `mcp_server/jadx_mcp.py` and that none are blank [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:115-130]().
2. **`everyClaimIsMeasurableAndDescribedTheWayItWasMeasured`**: Confirms that every entry in the `claims` block of `src/test/resources/tool-docstring-claims.md` maps to a valid `DocClaims` measurement without duplicates [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:133-143]().
3. **`everyClaimIsCitedInADocstringAndTheDocstringCarriesTheValue`**: Asserts that every citation string exists verbatim within the tool docstrings and contains the expected numeric value [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:147-152]().
4. **`everyFigureInADocstringIsEitherMeasuredOrDeclaredUnverified`**: Closes the verification loop by proving that *every* measurement-shaped figure appearing in any tool docstring is explicitly accounted for by either the `claims` table or the `unverified` declaration block [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:160-163](), [src/test/resources/tool-docstring-claims.md:23-32]().

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace: jadx_mcp.py @mcp.tool Docstrings"] --> ToolDocstringTest["ToolDocstringTest JUnit Suite"]
    CodeEntitySpace["CodeEntitySpace: JadxAnalyzerCore Constants & DocClaims"] --> ToolDocstringTest
    ToolDocstringTest --> Check1["everyToolDocstringIsFound"]
    ToolDocstringTest --> Check2["everyClaimIsMeasurableAndDescribedTheWayItWasMeasured"]
    ToolDocstringTest --> Check3["everyClaimIsCitedInADocstring"]
    ToolDocstringTest --> Check4["everyFigureIsMeasuredOrUnverified"]

    sub: "Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:115-163]()"
```
Sources: [src/test/java/com/example/jadxmcpserver/ToolDocstringTest.java:1-163](), [src/test/resources/tool-docstring-claims.md:1-32]()

---

# Page: Research and Design Docs

# Research and Design Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/2026-jadx-1.5.6-assessment.md](docs/research/2026-jadx-1.5.6-assessment.md)

</details>



The `docs/` directory contains research notes, engine upgrade assessments, and feature roadmaps that dictate the architectural evolution and tool design of `jadx-mcp-server`. This parent page provides a high-level summary of these research artifacts and links to detailed child pages covering engine capabilities and commercial feature parity.

```mermaid
graph TD
    A["ResearchDocs" --- docs/research/2026-jadx-1.5.6-assessment.md] --> B["CapabilityAssessment" --- docs/research/2026-jadx-1.5.6-assessment.md:1-146]
    A --> C["JebParityRoadmap" --- docs/superpowers]
    B --> D["JadxClient" --- com/github/Qtty/jadx/JadxClient.java]
    C --> E["JadxRestController" --- com/github/Qtty/jadx/web/JadxRestController.java]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Research to Code Entity Mapping pipeline.*

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:1-146`

---

## 6.1 JADX 1.5.6 Capability Assessment

The upgrade of the underlying static analysis engine to JADX version 1.5.6 introduced significant enhancements to decompilation quality, loop restructuring, and Java method inspection APIs. Research documents examine the additive nature of the JADX public API, memory footprints, and latency profiles across both small test APKs (`misc/DivaApplication.apk`) and large production binaries [docs/research/2026-jadx-1.5.6-assessment.md:25-56]().

Key highlights from the assessment include:
- **API Additions**: Adoption of new methods on `JavaMethod`, `MethodNode`, and `JavaClass` such as `getUsed()`, `getUnresolvedUsed()`, and `callsSelf()` [docs/research/2026-jadx-1.5.6-assessment.md:44-51]().
- **Decompilation Improvements**: Reduction of `Method not decompiled` markers and improved loop flattening (converting `while(true)` constructs into proper `for` loops) [docs/research/2026-jadx-1.5.6-assessment.md:64-73]().
- **Graph Mutation Safety**: Analysis of why direct graph reads during concurrent decompilation required moving xrefs and call graphs onto isolated dex structures to avoid race conditions.

For details, see [JADX 1.5.6 Capability Assessment](#6.1).

```mermaid
graph TD
    F["JadxDecompiler" --- jadx-core] --> G["JavaMethod" --- jadx-core]
    G --> H["getUsed" --- jadx-core]
    G --> I["getUnresolvedUsed" --- jadx-core]
    G --> J["callsSelf" --- jadx-core]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: JADX 1.5.6 API Entity mappings used by analysis components.*

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:44-51`

---

## 6.2 JEB-Parity Roadmap

The `docs/superpowers` roadmap defines the path toward matching the capabilities of commercial reverse engineering suites (such as JEB). This document structures the requirements for cross-references, type hierarchy resolution (`ClspGraph`), security sink sweeps, and multi-process architecture to support automated agent workflows.

For details, see [JEB-Parity Roadmap](#6.2).

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:1-146`

---

# Page: JADX 1.5.6 Capability Assessment

# JADX 1.5.6 Capability Assessment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/2026-jadx-1.5.6-assessment.md](docs/research/2026-jadx-1.5.6-assessment.md)
- [docs/research/2026-jadx-capabilities.md](docs/research/2026-jadx-capabilities.md)
- [src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java](src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java)

</details>



This page documents the research findings, API evaluations, performance measurements, and migration strategy associated with adopting JADX 1.5.6 in `jadx-mcp-server`. It covers API surface diffs against version 1.5.5, decompilation output shifts on both small test APKs and large production binaries, cross-reference (xref) caching dynamics, and cost probes used to optimize analysis workflows.

---

## 1. API Surface Additions and Drop-In Compatibility

The public API of every JADX type utilized by the server (`JadxDecompiler`, `JadxArgs`, `JavaClass`, `JavaMethod`, `JavaField`, `RootNode`, `ClassNode`, `MethodNode`, `ClassInfo`, `MethodInfo`, `AType`, `MethodOverrideAttr`, `ArgType`, `ClspGraph`, `ResContainer`, `ResourceFile`, `ICodeInfo`) was diffed method-by-method between `jadx-core-1.5.5.jar` and `jadx-core-1.5.6.jar` [docs/research/2026-jadx-1.5.6-assessment.md:25-39](). 

The API diff is strictly additive. No methods or classes were removed, and no existing signatures were altered or deprecated [docs/research/2026-jadx-1.5.6-assessment.md:41-42](). Key additions introduced in 1.5.6 include:

| Type | Added Members / Capabilities |
|---|---|
| `JavaMethod` | `getUsed()`, `getUnresolvedUsed()`, `callsSelf()` [docs/research/2026-jadx-1.5.6-assessment.md:46]() |
| `MethodNode` | `getUsed()`, `getUnresolvedUsed()`, `callsSelf()`, `addUsed()`, and associated setters [docs/research/2026-jadx-1.5.6-assessment.md:47]() |
| `JavaClass` | `loadingWouldRequireDecompilation()` [docs/research/2026-jadx-1.5.6-assessment.md:48]() |
| `ClassNode` | `getInnerClassesRecursive(Set)` [docs/research/2026-jadx-1.5.6-assessment.md:49]() |
| `AType` | `EXC_SPLIT_CROSS` [docs/research/2026-jadx-1.5.6-assessment.md:50]() |

Building the project with `<jadx.version>1.5.6</jadx.version>` in `pom.xml` passes the test suite with 60/60 Java tests and 30/30 Python tests green without any source modifications [docs/research/2026-jadx-1.5.6-assessment.md:7-55]().

Sources: `docs/research/2026-jadx-1.5.6-assessment.md`

---

## 2. Decompiled Output Behavior: DIVA vs. Production APKs

Upgrading the decompiler engine alters output text, which affects agent interactions reading source files. Assessment was performed across two benchmarks: `misc/DivaApplication.apk` (1,791 classes) and a large production binary `app.apk` (141,461 classes, 872,119 methods) [docs/research/2026-jadx-1.5.6-assessment.md:25-28](), [docs/research/2026-jadx-capabilities.md:10-13]().

### DIVA Assessment
Decompiling 60 classes under 1.5.5 and 1.5.6 showed that 7 of 60 classes differ (67 changed lines), producing shorter output overall [docs/research/2026-jadx-1.5.6-assessment.md:62-63](). The changes consist primarily of loop restructuring (converting `while (true)` constructs into standard `for` loops) and inverted condition checks that reduce nesting levels [docs/research/2026-jadx-1.5.6-assessment.md:64-82]().

### Large Production APK Assessment
Sampling 650 classes from a large production APK yielded more significant changes [docs/research/2026-jadx-1.5.6-assessment.md:89-95]():
* **Byte-identical classes**: 510 / 650 [docs/research/2026-jadx-1.5.6-assessment.md:99]()
* **Coverage changes**: 23 classes [docs/research/2026-jadx-1.5.6-assessment.md:100]()
* **Rendering-only differences**: 117 classes [docs/research/2026-jadx-1.5.6-assessment.md:101]()
* **Newly decompiled methods**: 28 methods previously dumped as raw smali under 1.5.5 are successfully decompiled into Java under 1.5.6 [docs/research/2026-jadx-1.5.6-assessment.md:102-108]().
* **Regressions**: 2 isolated methods failed to decompile (`ConfirmFragmentEx.g0` due to a type-fix NPE, and `C28800e.mo63687g()`) [docs/research/2026-jadx-1.5.6-assessment.md:122-126]().

For instance, the deeplink dispatcher `com.example.app.SchemeDispatcher.m5984v(android.net.Uri)` was rendered as raw smali under 1.5.5 but decodes cleanly into readable Java under 1.5.6 [docs/research/2026-jadx-1.5.6-assessment.md:108-120]().

Sources: `docs/research/2026-jadx-1.5.6-assessment.md`, `docs/research/2026-jadx-capabilities.md`

---

## 3. Xref Caching and Indexing Cost Probes

The analysis engine evaluates whether cross-reference (xref) indices and override attributes require eager construction or explicit caching strategies. Measurement probes implemented in `src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java` establish the operational baseline [docs/research/2026-jadx-capabilities.md:15-18]().

### Usage Info and `getUseIn()` Costs
Although JADX defaults to `EmptyUsageInfoCache` (meaning indices are not persisted across separate `JadxDecompiler` instances), `UsageInfoVisitor` executes during the initial `load()` phase [docs/research/2026-jadx-capabilities.md:27-44](). Consequently, queries against `getUseIn()` incur zero latency on the active decompiler instance [docs/research/2026-jadx-capabilities.md:32-41]():

| Measurement | DIVA (1.8k classes) | Large Production APK (141k classes) |
|---|---|---|
| `jadx.load()` | 528 ms [docs/research/2026-jadx-capabilities.md:34]() | 11,104 ms [docs/research/2026-jadx-capabilities.md:34]() |
| First `getUseIn()` (cold decompiler) | 0 ms [docs/research/2026-jadx-capabilities.md:35]() | 0 ms [docs/research/2026-jadx-capabilities.md:35]() |
| Second `getUseIn()` (same class) | 0 ms [docs/research/2026-jadx-capabilities.md:36]() | 0 ms [docs/research/2026-jadx-capabilities.md:36]() |
| `getUseIn()` (different class) | 0 ms [docs/research/2026-jadx-capabilities.md:37]() | 0 ms [docs/research/2026-jadx-capabilities.md:37]() |
| Walking `getUseIn()` for all classes | 0 ms (5,509 refs) [docs/research/2026-jadx-capabilities.md:38]() | 22 ms (901,332 refs) [docs/research/2026-jadx-capabilities.md:38]() |

### Override Attributes and Pre-Decompile Stage
Method override resolution attributes (`AType.METHOD_OVERRIDE`) are already populated on nodes following `load()` [docs/research/2026-jadx-capabilities.md:46-59](). Calling `runPreDecompileStage()` introduces a performance penalty of ~3.3 seconds on large APKs without improving attribute counts [docs/research/2026-jadx-capabilities.md:46-62](). Therefore, the architecture bypasses manual pre-decompile staging [docs/research/2026-jadx-capabilities.md:55-62]().

Sources: `docs/research/2026-jadx-capabilities.md`, `src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java`

---

## 4. Architectural Data Flow and Entity Mapping

The following diagrams bridge natural language concepts to concrete code entities within the JADX runtime and measurement probes.

### Diagram 1: Decompiler Loading and Usage Indexing Flow

```mermaid
graph TD
    A["JadxArgs"] -->|setInputFile| B[JadxDecompiler]
    B -->|load()| C["RootNode"]
    C -->|UsageInfoVisitor| D["ClassNode / MethodNode"]
    D -->|getUseIn()| E["0 ms Warm Query Execution"]
    F["UsageIndexCostProbe.java"] -->|Executes main()| B
    
    sub:NaturalLanguageSpace["Natural Language Space: Cold Decompiler & Xref Indexing"]
    sub:CodeEntitySpace["Code Entity Space: jadx.api & jadx.core"]
```
*Sources: `docs/research/2026-jadx-capabilities.md:27-44`, `src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java:23-50`*

### Diagram 2: API Version Verification and Metric Probing Workflow

```mermaid
graph TD
    G["javap Diff Tool"] -->|Compares jars| H["jadx-core-1.5.5.jar vs 1.5.6.jar"]
    H -->|Additive Diff Verification| I["JadxArgs & MethodNode API"]
    J["UsageIndexCostProbe.main()"] -->|Probes large APK| K["app.apk (141k Classes)"]
    K -->|Measures load & xref cost| L["Zero-Cost getUseIn() Validation"]

    sub:NaturalLanguageSpace["Natural Language Space: Capability Assessment & Regression Testing"]
    sub:CodeEntitySpace["Code Entity Space: jadx.api.JadxDecompiler & ClassNode"]
```
*Sources: `docs/research/2026-jadx-1.5.6-assessment.md:25-55`, `src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java:23-108`*

Sources: `docs/research/2026-jadx-1.5.6-assessment.md`, `docs/research/2026-jadx-capabilities.md`, `src/test/java/com/example/jadxmcpserver/core/UsageIndexCostProbe.java`

---

# Page: JEB-Parity Roadmap

# JEB-Parity Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-08-07-jeb-plus-parity.md](docs/superpowers/plans/2026-08-07-jeb-plus-parity.md)

</details>



## Purpose and Scope

This page documents the engineering plan and architectural integration for achieving feature parity between the `jadx-analyzer` backend and commercial reverse engineering toolsets (such as `jeb-plus`). It outlines how missing cross-reference, type hierarchy, override, and keyword search capabilities were bridged across the four-layer Java/Python stack, eliminating lossy degradation clauses in agent workflows.

Sources: `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:1-48]()`

---

## 1. Capability Gap & Architecture Strategy

Historically, reverse engineering agents probed for `jeb-plus` first and fell back to `jadx-analyzer`. The fallback incurred a capability penalty because JADX lacked native cross-reference and type hierarchy queries required to resolve interface dispatch (e.g., deeplink routers). To elevate JADX from a lossy fallback to a first-class unattended daemon backend, seven tools were added, raising `jadx-analyzer` tool count from 14 to 21.

Every tool traversal requires implementation across a strict four-layer pipeline without shortcut layers:
1. `JadxAnalyzerCore` (JADX API invocation)
2. `JadxApkAnalyzerAPI` (Checked exception wrapper and facade)
3. `JadxRestController` (Spring Boot query parameter mapping and JSON envelope)
4. `mcp_server/jadx_mcp.py` (`JadxClient` method and FastMCP `@mcp.tool` registration)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery[""UserQuery: SearchKeywordOrXref""]
    end
    subgraph "CodeEntitySpace"
        MCPTool[""mcp_server/jadx_mcp.py: jadx_mcp_tool""]
        HTTPClient[""mcp_server/jadx_mcp.py: JadxClient""]
        Controller[""JadxRestController.java: /api/jadx/*""]
        API[""JadxApkAnalyzerAPI.java: apiDelegation""]
        Core[""JadxAnalyzerCore.java: jadxApiCall""]
    end
    UserQuery --> MCPTool
    MCPTool --> HTTPClient
    HTTPClient --> Controller
    Controller --> API
    API --> Core
```

| Capability | jeb-plus | jadx-analyzer (Legacy) | jadx-analyzer (Target) |
|---|---|---|---|
| `search_classes_by_keyword` | yes | no | Task 1 |
| `get_xrefs_to_class` / `_method` / `_field` | yes | no | Task 2 |
| `get_type_hierarchy` | yes | no | Task 3 |
| `get_overrides` | yes | no | Task 4 |
| `get_deeplink_components` | yes | no | Task 5 |
| `get_all_classes` | no | yes | Retained |
| `load_apk` | no | yes | Retained |

Sources: `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:45-94]()`

---

## 2. The Seven Parity Tools Implementation

To close the gap, seven discrete tools were implemented across the architecture layers:

1. **`search_classes_by_keyword`**: Scans loaded dex classes matching textual keywords in class names or contents, bypassing full decompiler overhead.
2. **`get_xrefs_to_class`**: Locates all reference sites targeting a specified class name.
3. **`get_xrefs_to_method`**: Resolves call sites targeting a specified method.
4. **`get_xrefs_to_field`**: Finds read/write references to a specified field.
5. **`get_type_hierarchy`**: Computes supertypes and subtypes utilizing JADX's internal type graphing facilities (`ClspGraph`).
6. **`get_overrides`**: Identifies method overrides across interfaces and superclasses to solve interface dispatch routing.
7. **`get_deeplink_components`**: Parses application manifests and URI schemas to map intent filters and deeplink entry points.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CoreCore[""JadxAnalyzerCore.java: searchMethodByName/ClspGraph""]
        APIFacade[""JadxApkAnalyzerAPI.java: getXrefsToMethod""]
        RestCtrl[""JadxRestController.java: xrefMethodEndpoint""]
        PyClient[""jadx_mcp.py: get_xrefs_to_method""]
    end
    CoreCore --> APIFacade
    APIFacade --> RestCtrl
    RestCtrl --> PyClient
```

Sources: `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:80-95]()`

---

## 3. Global Constraints & Anti-Patterns

Implementing parity required adhering to strict technical constraints to avoid performance regression and protocol mismatch:

- **Naming Contracts**: Tool names match commercial RE counterparts exactly, and parameters follow camelCase conventions (`className`, `methodName`, `fieldName`, `keyword`) `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:98-100]()`.
- **JSON Envelope Rules**: Every `@mcp.tool` returns `_json(...)` and is declared with `structured_output=False` to prevent FastMCP from splitting lists into individual content blocks `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:101-104]()`.
- **HTTP Routing**: Query parameters are used exclusively instead of path variables, preventing 404 errors caused by dots in class names and slashes in resource paths `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:105-107]()`.
- **Alias Awareness**: `loadApk()` enforces `setDeobfuscationOn(true)`. Results must return `ClassInfo.getAliasFullName()` or `MethodInfo.getAliasFullName()`. Incoming names are resolved via `JadxDecompiler.searchJavaClassByAliasFullName(String)` `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:108-110]()`.
- **Decompiler Loop Prohibition**: Whole-APK loops invoking `JavaClass.getMethods()`, `getFields()`, or `getCode()` trigger full class file decompilation, causing severe latency penalties. Scans must utilize dex-metadata indexing structures `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:111-115]()`.

Sources: `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:96-118]()`

---

## 4. Research, Findings & Assumptions Corrected

Initial planning assumptions were tested and refined during implementation. Three major corrections emerged from empirical probing:

1. **Usage Info Cache**: Initial assumptions assumed custom indexing or `setUsageInfoCache()` pre-stages were necessary. Measurement proved usage info and override attributes are fully built during standard `load()` execution `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:10-14]()` `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:119-126]()`.
2. **Test Fixture Realities**: Initial test suites referenced target activities lacking URI schemas in minimal test APKs (e.g., DIVA's `InputValidation2URISchemeActivity`). Validation was redirected to production-scale APK corpora containing fully formed `@string/`-referenced schemes `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:15-21]()`.
3. **Inner Class Resolution**: Top-level class name lookups left inner and anonymous classes unreachable (affecting thousands of classes in production APKs). Task 1 introduced recursive inner-class resolution, making components like `shouldOverrideUrlLoading` implementations fully discoverable `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:22-28]()`.

Sources: `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:10-28]()` `[docs/superpowers/plans/2026-08-07-jeb-plus-parity.md:119-126]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/daemon.py](mcp_server/daemon.py)
- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [mcp_server/tests/test_daemon.py](mcp_server/tests/test_daemon.py)
- [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java](src/main/java/com/example/jadxmcpserver/DaemonLogFile.java)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java](src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java)
- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java](src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java](src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java)

</details>



## Purpose and Scope
This page defines the core technical vocabulary used throughout the `jadx-mcp-server` codebase. Each entry details the architectural role, implementation semantics, data flow, and file/symbol pointers for system entities, analysis primitives, safeguards, and diagnostic probes.

---

## 1. Daemon and Supervision Architecture

* **Daemon**
  A long-lived Spring Boot JVM process that maintains loaded APK state and performs JADX decompilation operations [mcp_server/daemon.py:1-17](), [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:1-50](). It communicates with the Python MCP layer via local HTTP REST endpoints [mcp_server/jadx_mcp.py:1-14]().
  - *Sources:* `mcp_server/daemon.py:1-17` [], `src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:1-50` []

* **Per-Port Isolation**
  The architectural rule and mechanism ensuring that concurrent analyses run on distinct ports (`JADX_PORT`), maintaining separate lock files, daemon log files, and Spring Boot stdout captures [mcp_server/daemon.py:46-101](), [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:7-32]().
  - *Sources:* `mcp_server/daemon.py:46-101` [], `src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:7-32` []

* **Build Identity** (`BuildIdentity`)
  Metadata published by the JVM daemon on `/api/jadx/health` containing the running PID, artifact absolute path, file size, and last modification timestamp (`mtime`) [mcp_server/daemon.py:89-102](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50]().
  - *Sources:* `mcp_server/daemon.py:89-102` [], `src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50` []

* **Stale Daemon** (`stale_reason`)
  A running JVM daemon whose compiled artifact on disk has been rebuilt or changed since process startup [mcp_server/daemon.py:136-169](). Supervised by `ensure_daemon()` to prevent answering from outdated code [mcp_server/daemon.py:145-174]().
  - *Sources:* `mcp_server/daemon.py:136-174` []

```mermaid
graph TD
    subcode["Python Layer"]
    python["mcp_server/daemon.py:ensure_daemon"] -->|GET /api/jadx/health| rest["JadxRestController"]
    rest -->|Returns BuildIdentity| health["BuildIdentity / Daemon Status"]
    health -->|stale_reason check| check["mcp_server/daemon.py:stale_reason"]
    check -->|Mismatch detected| terminate["os.kill(pid, SIGTERM)"]
    terminate --> spawn["mcp_server/daemon.py:_spawn"]
```
*Sources: `mcp_server/daemon.py:136-174` [], `src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50` []*

---

## 2. Residency and Caching

* **AnalyzerRegistry**
  An LRU cache in `JadxApkAnalyzerAPI` that manages resident `JadxAnalyzerCore` instances [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-60](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-35](). It prevents repeated parsing of large APK files across sessions [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-60` [], `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-35` []

* **Cold / Warm**
  The operational state of an APK analysis [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-46](). A *cold* state requires initial parsing and indexing (e.g., loading a 282 MB APK), whereas a *warm* state retrieves instances instantly from `AnalyzerRegistry` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-46` []

* **Deep Reload**
  An explicit cache eviction and re-parsing sequence performed when an APK file's contents change on disk or when cache thrash occurs [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-80]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-80` []

---

## 3. Analysis Core, Indexing, and Graphs

* **DexReverseIndex**
  An index built over class, method, and field nodes that computes reverse usage edges (`getUseIn()`), enabling fast xref queries without full decompilation passes [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:1-100](), [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-25]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:1-100` [], `src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-25` []

* **ClspGraph**
  JADX's class path graph (`jadx.core.clsp.ClspGraph`) utilized for type hierarchy resolution, subtype checking, and interface implementation matching [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:25-26](), [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:5-41]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:25-26` [], `src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:5-41` []

* **Unresolved Used** (`getUnresolvedUsed`)
  Raw bytecode method references (`MethodInfo`) leaving the dex file and entering the Android framework, inspected during sink sweeps without triggering decompiler passes [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-18](), [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-18` [], `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37` []

* **Sink Catalogue**
  A declarative registry of security-sensitive API touchpoints (e.g., `webview_loadurl`, `exec`, `file_read`) loaded from reference markdown files and used by `findSinkCallSites()` [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:31-37](), [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:32-67]().
  - *Sources:* `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:31-37` [], `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:32-67` []

```mermaid
graph TD
    subcore["JadxAnalyzerCore"]
    core["JadxAnalyzerCore"] -->|extracts bytecode| dex["DexReverseIndex"]
    core -->|type lookup| clsp["ClspGraph"]
    core -->|unresolved framework calls| unresolved["getUnresolvedUsed"]
    unresolved -->|subtype matching| catalogue["Sink Catalogue"]
```
*Sources: `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-36` [], `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37` []*

---

## 4. Name Resolution, Pinning, and Aliases

* **Alias Drift**
  The phenomenon where JADX decompilation and deobfuscation passes alter symbol display names mid-analysis, causing downstream method lookups to fail if name caching is not strictly controlled [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-95]() (see `InheritedMethodNameTest`).
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-95` []

* **Pinning** (`PinnedMethodNames`, `PinnedFieldNames`)
  A mechanism ensuring method and field identity across analysis phases by anchoring references directly to the dex tree (`ClassNode.getMethods()`) rather than mutable decompiled wrappers [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-12]() (see `InheritedMethodNameTest`).
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-12` []

* **Collision Group** (`makeAliasRawFullName`)
  The resolution strategy for inner-class name conflicts and duplicate alias generation, guaranteeing unique fully qualified identifiers across obfuscated packages [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:100-135](), [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:128-132]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:100-135` [], `src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:128-132` []

---

## 5. Safeguards, Budgeting, and Markers

* **Markers** (`@truncated`, `@rejected`, `@ambiguous`, `@oversized`, `@resolved_in_apk`)
  In-band JSON bookkeeping prefixes starting with `@` embedded in responses to communicate analysis limits, refusal reasons, overload sets, and resolution metadata without relying on side-channel logs [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145` []

* **Outline**
  A condensed signature-only fallback representation of a class returned when full source decompilation exceeds byte limits or soft budgets [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-50](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:159-165]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-50` [], `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:159-165` []

* **Soft Budget** (`DEFAULT_SOFT_BYTES`)
  The default byte threshold (`8192` bytes) applied to `getClassSource()` to protect agent context windows against oversized class dumps while preserving readability [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:133-154]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:133-154` []

* **Shapes**
  The structural contract of JSON request parameters and response envelopes enforced between the Python MCP layer (`mcp_server/jadx_mcp.py`) and the Java REST API (`JadxRestController`) [mcp_server/jadx_mcp.py:19-44]().
  - *Sources:* `mcp_server/jadx_mcp.py:19-44` []

---

## 6. Android Components, Testing, and Probes

* **Exported Component** (`ExportedComponent`)
  An Android manifest component (Activity, Service, Receiver, Provider) marked with `android:exported="true"` or containing intent filters, making it accessible to external applications [src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java:1-10](), [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-60]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java:1-10` [], `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-60` []

* **Deeplink Component**
  An exported component handling custom URI schemes or host patterns defined via `<intent-filter>` declarations in `AndroidManifest.xml` [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-62]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-62` []

* **Probe**
  An executable measurement script or test (e.g., `XrefStabilityProbe`, `SinkSweepCostProbe`) designed to quantify performance, stability, and invariant preservation against real APK fixtures [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-30](), [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:15-30]().
  - *Sources:* `src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-30` [], `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:15-30` []