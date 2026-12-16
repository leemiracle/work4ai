<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 3 Java Daemon and REST API · fetched 2026-11-16 -->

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

