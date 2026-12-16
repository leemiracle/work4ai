<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 5 HTTP API Reference · fetched 2026-11-16 -->

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.md](docs/api-reference.md)
- [src/main/java/com/zin/jadxaimcp/server/PluginServer.java](src/main/java/com/zin/jadxaimcp/server/PluginServer.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the HTTP API exposed by the JADX-AI-MCP plugin. The API is implemented using the **Javalin** framework and serves as the bridge between the JADX GUI environment and the Python-based MCP Server. It enables AI-powered analysis by exposing decompilation data, resource information, refactoring capabilities, and debugger state.

For information about the overall system architecture, see [System Architecture](#2).

## API Overview

The `PluginServer` class initializes and manages the lifecycle of the HTTP server [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:12-30](). It registers multiple route controllers that handle specific domains of functionality [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-167]().

```mermaid
graph TD
    subgraph "JadxAIMCP Plugin (Java)"
        Server["PluginServer (Javalin)"]
        Server --> ClassR["ClassRoutes"]
        Server --> MethodR["MethodRoutes"]
        Server --> ResR["ResourceRoutes"]
        Server --> RefacR["RefactoringRoutes"]
        Server --> DebugR["DebugRoutes"]
        Server --> XrefR["XrefsRoutes"]
        Server --> GenR["GeneralRoutes"]
    end

    subgraph "Data Flow"
        ClassR --> JadxWrapper["JadxWrapper (API)"]
        RefacR --> MainWindow["MainWindow (Events)"]
        DebugR --> JDebuggerPanel["JDebuggerPanel (Reflection)"]
    end
```
**HTTP API Route Controller Architecture**

Sources: [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-170](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:77-80]()

### Base Information
- **Default Port**: 8650 (configurable) [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:26-30]()
- **Format**: All responses are JSON.
- **Pagination**: Large lists (classes, strings, xrefs) use `PaginationUtils` to handle `offset` and `count` parameters [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:1-10]().

## General & Health Endpoints

### GET /health
Used by the Python server to verify the plugin's status.
- **Handler**: `GeneralRoutes.handleHealth` [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java:39-53]()
- **Response**: Returns `status` ("Running") and the current `url`.

## Class & Code Navigation

These routes are managed by `ClassRoutes` [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:43-47]().

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/current-class` | Returns code of the active tab in JADX GUI [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:98-113](). | None |
| `/all-classes` | Lists all classes with pagination [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:127-144](). | `offset`, `count` |
| `/class-source` | Fetches Java source for a specific class [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:181-210](). | `class` (FQCN) |
| `/search-classes` | Keyword search in code, names, or comments [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:312-360](). | `search_term`, `search_in` |

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:43-360]()

## Method & Cross-Reference (Xrefs) Endpoints

Managed by `MethodRoutes` and `XrefsRoutes`.

### Method Search
- **GET /method-by-name**: Returns source code for a method [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java:49-92]().
- **GET /search-method**: Finds classes containing a specific method name [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java:107-124]().

### Cross-References
`XrefsRoutes` uses the JADX internal `ClassNode` and `MethodNode` to find usage sites.

| Endpoint | Description | Source |
|----------|-------------|--------|
| `/xrefs-to-class` | Find callers of any method/constructor in a class. | [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:60-131]() |
| `/xrefs-to-method` | Find specific call sites for a method, including overrides. | [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:153-195]() |

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:29-195]()

## Resource Endpoints

Managed by `ResourceRoutes` [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:39-47]().

- **GET /manifest**: Returns the decompiled `AndroidManifest.xml` [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:59-72]().
- **GET /strings**: Extracts all entries from `res/values/strings.xml`, supporting both standalone files and `resources.arsc` archives [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:87-123]().
- **GET /get-resource-file**: Fetches the content of a specific resource by filename [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:141-175]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:39-175]()

## Refactoring Endpoints

Managed by `RefactoringRoutes`. These endpoints trigger JADX internal events to update the UI and code cache.

```mermaid
sequenceDiagram
    participant API as "RefactoringRoutes"
    participant JADX as "JadxWrapper"
    participant Events as "MainWindow.events()"
    
    API->>JADX: Find JavaClass/JavaMethod
    API->>API: Create NodeRenamedByUser Event
    API->>Events: send(event)
    Note right of Events: Triggers global rename & UI refresh
```
**Refactoring Data Flow**

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-67](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:107-121]()

- **POST /rename-class**: Renames a class [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-74]().
- **POST /rename-method**: Renames a method [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:89-128]().
- **POST /rename-variable**: Renames a local variable within a specific method scope using `SSAVar` and `VarNode` [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:181-220]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:27-220]()

## Debugger Endpoints

Managed by `DebugRoutes`. These routes use reflection to access the `JDebuggerPanel` internal state when the debugger is suspended [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:150-168]().

- **GET /debug/stack-frames**: Retrieves the current thread's call stack from `stackFrameList` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:44-63]().
- **GET /debug/threads**: Lists all active threads and identifies the selected one from `threadBox` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:76-100]().
- **GET /debug/variables**: Extracts local registers and the `this` object using `regTreeNode` and `thisTreeNode` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:112-134]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:24-168]()

---

