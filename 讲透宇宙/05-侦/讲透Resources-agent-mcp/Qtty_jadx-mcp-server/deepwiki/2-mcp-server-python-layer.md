<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 2 MCP Server (Python Layer) · fetched 2026-11-16 -->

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

