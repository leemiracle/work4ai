<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/loader.py](reversecore_mcp/core/loader.py)
- [reversecore_mcp/resources.py](reversecore_mcp/resources.py)
- [reversecore_mcp/server.py](reversecore_mcp/server.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_server_lifespan.py](tests/unit/core/test_server_lifespan.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)

</details>



## Purpose and Scope

The core infrastructure layer located in `reversecore_mcp/core/` and its surrounding initialization modules provide the foundational backbone for the Reversecore MCP server. This layer handles cross-cutting concerns including configuration management, subprocess sandboxing, plugin discovery, service dependency injection, telemetry instrumentation, and asynchronous resource lifetimes. 

This page serves as a high-level overview of the core subsystem architecture. For deep technical details, consult the respective child pages linked below.

```mermaid
graph TD
    subgraph "Server Initialization & Entry"
        A["server_lifespan()\nreversecore_mcp/server.py:32-144"] --> B["PluginLoader\nreversecore_mcp/core/loader.py:89-182"]
        A --> C["Settings\nreversecore_mcp/core/config.py:52-204"]
    end

    subgraph "Execution & Security Layer"
        D["SandboxExecutor\nreversecore_mcp/core/execution.py:81-183"] --> E["execute_subprocess_async()\nreversecore_mcp/core/execution.py"]
    end

    subgraph "Instrumentation & Services"
        F["log_execution()\nreversecore_mcp/resources.py:123-154"] --> G["MetricsCollector\nreversecore_mcp/core/metrics.py"]
        H["ServiceContainer\nreversecore_mcp/core/container.py"] --> I["R2ConnectionPool"]
    end

    A --> D
    A --> H
    B --> F

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Core Subsystems Interaction Architecture*

Sources:
- `reversecore_mcp/server.py:32-144` []()
- `reversecore_mcp/core/loader.py:89-182` []()
- `reversecore_mcp/core/config.py:52-204` []()
- `reversecore_mcp/core/execution.py:81-183` []()
- `reversecore_mcp/resources.py:123-154` []()

---

## 2.1. Server Lifecycle, Plugin Loader, and Resource Registry

The server lifecycle is managed through an asynchronous context manager (`server_lifespan`) defined in `reversecore_mcp/server.py:32-144`. It coordinates workspace provisioning, environment dependency validation (such as `radare2` and `graphviz`), database initializations, and embedded task queue startup with guaranteed teardown guarantees in its `finally` block `[tests/unit/core/test_server_lifespan.py:17-101]()`.

Plugin discovery is handled by `PluginLoader` (`[reversecore_mcp/core/loader.py:89-182]()`), which filters tool modules based on active tool profiles (`full`, `static`, `malware`, `forensics`, `vuln-research`) before module import occurs `[tests/unit/core/test_tool_profiles.py:22-136]()`. Resources and virtual file systems are registered using the `reversecore://` URI scheme.

For details, see [Server Lifecycle, Plugin Loader, and Resource Registry](#2.1).

Sources:
- `reversecore_mcp/server.py:32-144` []()
- `reversecore_mcp/core/loader.py:89-182` []()
- `tests/unit/core/test_server_lifespan.py:17-101` []()
- `tests/unit/core/test_tool_profiles.py:22-136` []()

---

## 2.2. Configuration and Settings

Configuration management is implemented via Pydantic v2 `BaseSettings` (`Settings` class in `[reversecore_mcp/core/config.py:52-204]()`). It reads environment variables prefixed with `REVERSECORE_` and `MCP_`, offering strict type conversion, default value fallbacks to temporary directories, and runtime validation for file size limits, timeouts, workspace paths, and transport modes (`[reversecore_mcp/core/config.py:73-204]()`). Thread-safe singleton access patterns are enforced across workers.

For details, see [Configuration and Settings](#2.2).

Sources:
- `reversecore_mcp/core/config.py:52-204` []()

---

## 2.3. Security Framework — Path Validation, Sandbox, and Command Spec

Security enforcement relies on workspace-scoped path validators to prevent path traversal vulnerabilities, alongside command-injection filters. The `SandboxExecutor` helper (`[reversecore_mcp/core/execution.py:81-183]()`) translates execution requests into isolated configurations either via Docker host mode or container-level privilege dropping (`setpriv`), validated against rules in `[tests/unit/core/test_sandbox.py:70-174]()`.

For details, see [Security Framework — Path Validation, Sandbox, and Command Spec](#2.3).

Sources:
- `reversecore_mcp/core/execution.py:81-183` []()
- `tests/unit/core/test_sandbox.py:70-174` []()

---

## 2.4. Subprocess Execution and Sandbox Isolation

Asynchronous subprocess execution is centralized through `execute_subprocess_async`, which streams standard output and error streams in chunks, applies strict output size caps to prevent memory exhaustion, tracks processes via `resource_manager`, and enforces timeout handling.

```mermaid
sequenceDiagram
    participant Caller as "Tool Plugin"
    participant Exec as "execute_subprocess_async()"
    participant Sandbox as "SandboxExecutor.wrap_cmd()"
    participant Subproc as "Async Subprocess"

    Caller->>Exec: "Run tool command"
    Exec->>Sandbox: "wrap_cmd(cmd)"
    Sandbox-->>Exec: "Sandboxed command (Docker/setpriv)"
    Exec->>Subproc: "Create subprocess exec"
    Subproc-->>Exec: "Stream stdout/stderr (8KB chunks)"
    Exec-->>Caller: "Return ToolResult / output string"
```
*Diagram 2: Subprocess Execution and Sandbox Isolation Pipeline*

Sources:
- `reversecore_mcp/core/execution.py` []()

---

## 2.5. Instrumentation — Logging, Metrics, Decorators, and Error Handling

Cross-cutting operational logging, correlation tracking, and metrics collection are integrated via decorators such as `@log_execution` and `@track_metrics` (combined in `resource_decorator` at `[reversecore_mcp/resources.py:123-154]()`). Exceptions are caught and mapped centrally to structured `ToolResult` error formats with retry/backoff policies.

For details, see [Instrumentation — Logging, Metrics, Decorators, and Error Handling](#2.5).

Sources:
- `reversecore_mcp/resources.py:123-154` []()

---

## 2.6. Service Container, R2 Connection Pool, and Caching

Dependency injection and connection management are provided by `ServiceContainer` and `R2ConnectionPool`. Radare2 connections are pooled with LRU eviction and adaptive analysis tiers. Multi-layered caching subsystems (`analysis_cache`, `result_cache`, `binary_cache`, `evidence_cache`) accelerate iterative investigations.

For details, see [Service Container, R2 Connection Pool, and Caching](#2.6).

Sources:
- `reversecore_mcp/core/container.py` []()

---

## 2.7. Result Contracts, Validators, and JSON Utilities

All tool executions conform to unified result contracts (`ToolResult`, `ToolSuccess`, `ToolError`). Input arguments are sanitized using dedicated validators (`[reversecore_mcp/core/validators.py]()`), while high-performance JSON serialization is handled by `orjson` (`[reversecore_mcp/core/json_utils.py]()`) to guarantee optimal throughput under heavy tool loads.

For details, see [Result Contracts, Validators, and JSON Utilities](#2.7).

Sources:
- `reversecore_mcp/core/validators.py` []()
- `reversecore_mcp/core/json_utils.py` []()

---

