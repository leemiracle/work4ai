<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 9 Performance and Optimization · fetched 2026-11-19 -->

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [pkg/catalog/config/constants.go](pkg/catalog/config/constants.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/protocols/common/protocolinit/init.go](pkg/protocols/common/protocolinit/init.go)
- [pkg/protocols/common/protocolstate/dialers.go](pkg/protocols/common/protocolstate/dialers.go)
- [pkg/protocols/common/protocolstate/state.go](pkg/protocols/common/protocolstate/state.go)
- [pkg/protocols/http/build_request.go](pkg/protocols/http/build_request.go)
- [pkg/protocols/http/http.go](pkg/protocols/http/http.go)
- [pkg/protocols/http/httpclientpool/clientpool.go](pkg/protocols/http/httpclientpool/clientpool.go)
- [pkg/protocols/http/httpclientpool/clientpool_get_test.go](pkg/protocols/http/httpclientpool/clientpool_get_test.go)
- [pkg/protocols/http/request.go](pkg/protocols/http/request.go)
- [pkg/types/resume.go](pkg/types/resume.go)

</details>



This document describes Nuclei's performance optimization architecture and systems. It covers rate limiting, concurrency control, connection pooling, caching strategies, host error management, and dynamic memory management.

For information about template processing and compilation, see [Template System](#3). For details on protocol execution, see [Protocol Handlers](#4).

---

## Performance Architecture Overview

Nuclei employs multiple optimization strategies to maximize scanning throughput while respecting resource constraints. The system dynamically adjusts resource usage based on memory availability and implements intelligent caching, pooling, and error handling to minimize wasted work.

### Performance Component Interaction
```mermaid
graph TB
    subgraph "Request Flow [pkg/protocols/http/request.go]"
        Input["Context Input"]
        RateLimit["Rate Limiter<br/>rateLimitTake()"]
        Execution["executeRequest()"]
    end
    
    subgraph "Optimization Layers"
        ConcControl["Concurrency Control<br/>Threads/BulkSize"]
        SPMHandler["SPM Handler<br/>NewNonBlockingSPMHandler"]
        MemGuard["Memory Guardian<br/>ActiveMemGuardian"]
        HostErrors["Host Error Cache<br/>HostErrorsCache"]
    end
    
    subgraph "Resource Pools [pkg/protocols/http/httpclientpool]"
        HTTPPool["HTTP Client Pool<br/>NewHTTPPool"]
        ConnStats["Connection Stats<br/>ConnectionStats"]
    end
    
    Input --> RateLimit
    RateLimit --> HostErrors
    HostErrors --> ConcControl
    ConcControl --> MemGuard
    ConcControl --> SPMHandler
    SPMHandler --> Execution
    Execution --> HTTPPool
    HTTPPool --> ConnStats
    
    MemGuard -.->|"Adjusts"| ConcControl
```

**Sources**: [pkg/protocols/http/request.go:74-89](), [pkg/protocols/http/httpclientpool/clientpool.go:42-59](), [pkg/core/executors.go:150-169](), [pkg/protocols/common/protocolstate/state.go:212-221]()

---

## Rate Limiting and Concurrency Control

### Global and Per-Host Rate Limiting

Nuclei implements a sophisticated rate limiting system that can operate globally or on a per-host basis. The `rateLimitTake` function determines which limiter to use based on the `PerHostRateLimit` option [pkg/protocols/http/request.go:75-88]().

- **Per-Host Rate Limiter**: If enabled, Nuclei retrieves or creates a limiter specific to the target hostname via `httpclientpool.GetPerHostRateLimiter` [pkg/protocols/http/request.go:78-83]().
- **Global Rate Limiter**: Fallback used for general throttling across the entire scan process [pkg/protocols/http/request.go:87]().

For details, see [Rate Limiting and Concurrency Control](#9.1).

**Sources**: [pkg/protocols/http/request.go:74-89](), [pkg/protocols/http/httpclientpool/clientpool.go:1-31]()

---

### SPM Handler (Stop-at-First-Match)

The `NonBlockingSPMHandler` (used within `executeRaceRequest`) implements efficient "stop at first match" logic, which is critical for performance in race condition testing and parallel HTTP execution. It uses an `atomic.Bool` to track matches across goroutines and triggers a context cancellation to stop pending requests [pkg/protocols/http/request.go:145-166]().

**Key Functions**:
- `FoundFirstMatch()`: Checks if the threshold has been reached [pkg/protocols/http/request.go:170]().
- `MatchCallback()`: Executes logic when a match is found and triggers the shutdown if `StopAtFirstMatch` is true [pkg/protocols/http/request.go:158-165]().

**Sources**: [pkg/protocols/http/request.go:140-181]()

---

## Client Pools and Connection Reuse

### Connection Tracking and Pooling

Nuclei maximizes performance by reusing underlying TCP connections. The `connTrackingTransport` wraps the standard `http.RoundTripper` to monitor connection lifecycle events via `httptrace.GotConn` [pkg/protocols/http/httpclientpool/clientpool.go:119-140]().

- **Connection Statistics**: The system tracks `New` vs `Reused` connections globally and per-host using `atomic.Int64` counters [pkg/protocols/http/httpclientpool/clientpool.go:43-52]().
- **Client Hashing**: HTTP clients are pooled based on their configuration hash (e.g., `Threads`, `MaxRedirects`, `RedirectFlow`) to ensure that templates with identical requirements share the same client instance [pkg/protocols/http/httpclientpool/clientpool.go:216-230]().

For details, see [Client Pools and Connection Reuse](#9.2).

**Sources**: [pkg/protocols/http/httpclientpool/clientpool.go:33-146](), [pkg/protocols/common/protocolstate/state.go:212-221]()

---

## Template and Response Caching

Nuclei caches various components to reduce I/O and CPU overhead:
- **Request Generation**: The `requestGenerator` manages the iteration of paths and payloads, ensuring efficient memory usage during large-scale execution [pkg/protocols/http/request.go:97-104]().
- **Resume Mechanism**: The `ResumeCfg` and `ResumeInfo` structs track scan progression per template and target index, allowing scans to pick up where they left off without redundant work [pkg/types/resume.go:23-36]().

For details, see [Template and Response Caching](#9.3).

**Sources**: [pkg/protocols/http/request.go:90-138](), [pkg/types/resume.go:1-149]()

---

## Host Error Caching and Resilience

The `HostErrorsCache` (part of `ExecutorOptions`) identifies and skips unresponsive targets to prevent the scanner from hanging on dead hosts [pkg/core/executors.go:150-169]().

**Resilience Features**:
- **Proactive Skipping**: Before executing a template on a target, the engine checks `HostErrorsCache.Check`. If a host is unresponsive, it generates a skip event rather than attempting a connection [pkg/core/executors.go:151-169]().
- **Execution-Wide State**: The `Dialers` instance maintained in `protocolstate` holds the `NetworkPolicy` and `Fastdialer`, ensuring that host exclusions and dialer-level optimizations are consistent across the scan [pkg/protocols/common/protocolstate/state.go:214-221]().

For details, see [Host Error Caching and Resilience](#9.4).

**Sources**: [pkg/core/executors.go:150-169](), [pkg/protocols/common/protocolstate/state.go:214-221]()

---

## Memory Management

### Memory Usage and Limits

Nuclei provides several levers to control memory consumption, particularly during high-concurrency scans.

**Optimization Strategies**:
- **Dynamic Worker Pools**: The `Engine` uses a `WorkPool` to manage concurrency across different protocol types (e.g., `Headless`, `Default`). It supports refreshing configuration at runtime to adjust worker counts [pkg/core/executors.go:51-60]().
- **Response Body Limits**: The `MaxBodyRead` constant limits the amount of data read from HTTP responses into memory (defaulting to 10MB) [pkg/protocols/http/request.go:62-63]().
- **Adaptive Concurrency**: Programmatic engine users can dynamically update `TemplateThreads` and `BulkSize` to react to system load, which is reflected in the engine's workpool via `wp.RefreshWithConfig` [examples/with_speed_control/main.go:82-93](), [pkg/core/execute_options.go:125]().

For details, see [Memory Management](#9.5).

**Sources**: [pkg/core/executors.go:51-60](), [pkg/protocols/http/request.go:61-67](), [examples/with_speed_control/main.go:82-93](), [pkg/core/execute_options.go:125]()

---

