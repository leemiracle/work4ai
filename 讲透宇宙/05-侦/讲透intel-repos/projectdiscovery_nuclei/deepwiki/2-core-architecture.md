<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [examples/with_speed_control/main.go](examples/with_speed_control/main.go)
- [internal/httpapi/apiendpoint.go](internal/httpapi/apiendpoint.go)
- [internal/runner/inputs.go](internal/runner/inputs.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/core/engine.go](pkg/core/engine.go)
- [pkg/core/execute_options.go](pkg/core/execute_options.go)
- [pkg/core/executors.go](pkg/core/executors.go)
- [pkg/core/workpool.go](pkg/core/workpool.go)
- [pkg/installer/doc.go](pkg/installer/doc.go)
- [pkg/installer/util.go](pkg/installer/util.go)
- [pkg/installer/versioncheck.go](pkg/installer/versioncheck.go)
- [pkg/installer/versioncheck_test.go](pkg/installer/versioncheck_test.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/types/resume.go](pkg/types/resume.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This document describes the overall architecture of Nuclei, focusing on major components and their interactions. It provides a technical overview of how the system is organized and how data flows through it. For detailed information about specific subsystems, see the child pages in this section.

## System Overview

Nuclei's architecture is organized into three primary layers:

1.  **User Interfaces**: CLI (`cmd/nuclei/main.go`), Go SDK (`lib/nuclei.go`), and DAST Server (`internal/server/server.go`).
2.  **Core Orchestration**: The `Runner` struct (`internal/runner/runner.go`) coordinates all subsystems.
3.  **Execution Subsystems**: Template management, protocol handlers, network layer, and output systems.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Application<br/>cmd/nuclei/main.go:57"]
        SDK["Go SDK<br/>lib/nuclei.go"]
        DASTServer["DAST Server<br/>internal/runner/runner.go:110"]
    end
    
    subgraph "Core Orchestration Layer"
        Runner["Runner struct<br/>internal/runner/runner.go:83"]
        Options["types.Options<br/>pkg/types/types.go:36"]
    end
    
    subgraph "Template Management"
        Catalog["catalog.Catalog<br/>pkg/catalog/catalog.go"]
        Parser["templates.Parser<br/>pkg/loader/parser/parser.go"]
    end
    
    subgraph "Execution Engine"
        CoreEngine["core.Engine<br/>pkg/core/engine.go"]
        ExecutorOptions["protocols.ExecutorOptions<br/>pkg/protocols/protocols.go:67"]
        TemplateExecutor["Executer Interface<br/>pkg/protocols/protocols.go:49"]
    end
    
    subgraph "Protocol Layer"
        HTTPProtocol["http.Request<br/>pkg/protocols/http"]
        DNSProtocol["dns.Request<br/>pkg/protocols/dns"]
        NetworkProtocol["network.Request<br/>pkg/protocols/network"]
        OtherProtocols["10+ other protocols"]
    end
    
    subgraph "Network & State Management"
        Dialers["protocolstate.Dialers<br/>pkg/protocols/common/protocolstate"]
        HTTPClientPool["httpclientpool<br/>pkg/protocols/http/httpclientpool"]
        RateLimiter["ratelimit.Limiter<br/>internal/runner/runner.go:93"]
        Interactsh["interactsh.Client<br/>pkg/protocols/common/interactsh"]
    end
    
    subgraph "Output & Reporting"
        OutputWriter["output.Writer<br/>pkg/output/output.go:48"]
        ReportingClient["reporting.Client<br/>pkg/reporting"]
        PDCPUpload["pdcp.UploadWriter<br/>internal/pdcp"]
    end
    
    CLI --> Runner
    SDK --> Runner
    DASTServer --> Runner
    
    Runner --> Options
    Runner --> Catalog
    Runner --> OutputWriter
    Runner --> CoreEngine
    
    CoreEngine --> ExecutorOptions
    CoreEngine --> TemplateExecutor
    
    ExecutorOptions --> HTTPProtocol
    ExecutorOptions --> DNSProtocol
    ExecutorOptions --> NetworkProtocol
    ExecutorOptions --> OtherProtocols
    ExecutorOptions --> OutputWriter
    ExecutorOptions --> Interactsh
    
    HTTPProtocol --> HTTPClientPool
    
    OutputWriter --> ReportingClient
    OutputWriter --> PDCPUpload
```

Sources: [cmd/nuclei/main.go:57-177](), [internal/runner/runner.go:83-111](), [pkg/types/types.go:36-164](), [pkg/protocols/protocols.go:67-152]()

## Core Components

### Runner - Central Orchestrator

The `Runner` struct [internal/runner/runner.go:83-111]() serves as the central orchestrator that owns and coordinates all major subsystems. It is instantiated once per scan via `runner.New(options)` [internal/runner/runner.go:114]() and cleaned up via `runner.Close()` [cmd/nuclei/main.go:194]().

#### Runner Struct Fields

| Field | Type | Location | Purpose |
| :--- | :--- | :--- | :--- |
| `output` | `output.Writer` | [internal/runner/runner.go:84]() | Result writing and formatting |
| `interactsh` | `*interactsh.Client` | [internal/runner/runner.go:85]() | Out-of-band interaction detection |
| `options` | `*types.Options` | [internal/runner/runner.go:86]() | User configuration container |
| `catalog` | `catalog.Catalog` | [internal/runner/runner.go:88]() | Template filesystem abstraction |
| `progress` | `progress.Progress` | [internal/runner/runner.go:89]() | Scan progress and statistics tracking |
| `browser` | `*engine.Browser` | [internal/runner/runner.go:92]() | Headless Chrome engine instance |
| `rateLimiter` | `*ratelimit.Limiter` | [internal/runner/runner.go:93]() | Global request rate limiter |
| `hostErrors` | `hosterrorscache.CacheInterface` | [internal/runner/runner.go:94]() | Tracking and skipping unresponsive hosts |
| `inputProvider` | `provider.InputProvider` | [internal/runner/runner.go:98]() | Target enumeration and normalization |
| `parser` | `parser.Parser` | [internal/runner/runner.go:107]() | Template YAML parsing logic |
| `dastServer` | `*server.DASTServer` | [internal/runner/runner.go:110]() | Dynamic Application Security Testing server |

#### Initialization Sequence

The `runner.New()` function [internal/runner/runner.go:114-170]() performs initialization in this order:

1.  **Health Check** [internal/runner/runner.go:120-123]() - Validate system configuration if requested via `-hc`.
2.  **Version & Template Updates** [internal/runner/runner.go:130-168]() - Check for updates and install templates via `installer.TemplateManager`.
3.  **Parser Setup** [internal/runner/runner.go:175-181]() - Initialize `templates.Parser` with validation settings.
4.  **Protocol Initialization** [internal/runner/options.go:121-124]() - Initialize global protocol states (HTTP, DNS, etc.) via `protocolinit.Init`.
5.  **Option Validation** [internal/runner/options.go:144-195]() - Verify flag combinations and certificate paths.

Sources: [internal/runner/runner.go:83-111](), [internal/runner/runner.go:114-181](), [cmd/nuclei/main.go:57-219](), [internal/runner/options.go:144-195]()

### Template Management Pipeline

The template management system handles the lifecycle from discovery to executable objects. The `catalog.Catalog` [internal/runner/runner.go:88]() interface abstracts template storage.

- **Parser**: The `templates.Parser` handles YAML unmarshaling and verification [internal/runner/runner.go:175-181]().
- **Executer Interface**: Templates are compiled into an `Executer` [pkg/protocols/protocols.go:49](), which defines how to run the protocol-specific logic.
- **Resume System**: The `ResumeCfg` [pkg/types/resume.go:23]() tracks scan progress to allow resuming interrupted scans.

Sources: [pkg/protocols/protocols.go:49-58](), [internal/runner/runner.go:171-181](), [pkg/types/resume.go:23-27]()

### Execution Engine

The `Engine` [pkg/core/engine.go]() orchestrates template execution across targets using a multi-level concurrency model.

**Concurrency Model:**

```mermaid
graph TB
    Engine["core.Engine<br/>pkg/core/engine.go"] --> TargetIter["InputProvider.Iterate<br/>pkg/input/provider"]
    TargetIter --> WorkPool["WorkPool<br/>pkg/core/workpool.go"]
    WorkPool --> TemplateWorkers["TemplateThreads<br/>pkg/types/types.go:139"]
    TemplateWorkers --> InputWorkers["BulkSize<br/>pkg/types/types.go:138"]
    InputWorkers --> ProtocolExecutors["Executer.Execute<br/>pkg/protocols/protocols.go:55"]
```

Key execution methods:
- `executeTemplateWithTargets` [pkg/core/executors.go:50-183](): Executes a single template across multiple targets using the worker pool and handling resume logic [pkg/core/executors.go:65-84]().
- `executeAllSelfContained` [pkg/core/executors.go:22-47](): Executes templates that do not require an external target.
- `executeTemplatesOnTarget` [pkg/core/executors.go:186-215](): Executes a suite of templates against a single target.

Sources: [pkg/core/executors.go:22-215](), [pkg/types/types.go:137-144]()

### ExecutorOptions and Dependencies

The `ExecutorOptions` struct [pkg/protocols/protocols.go:67-152]() is the primary mechanism for dependency injection in Nuclei. It provides protocol handlers with access to shared resources like:
- **RateLimiter**: Global request throttling [internal/runner/runner.go:93]().
- **Interactsh**: OOB interaction client [internal/runner/runner.go:85]().
- **HostErrorsCache**: Host-level error tracking [internal/runner/runner.go:94]().
- **Browser**: Headless engine instance [internal/runner/runner.go:92]().

Sources: [pkg/protocols/protocols.go:67-152](), [internal/runner/runner.go:83-111]()

### Output and Reporting System

Nuclei supports structured output and integration with external platforms.

- **Standard Writer**: Implements the `Writer` interface [pkg/output/output.go:48]() to handle terminal and file output in JSON/SARIF/Markdown formats.
- **Result Events**: Findings are encapsulated in `ResultEvent` [pkg/output/output.go:160]() structs before being processed by the writer.
- **Reporting**: Integrates with issue trackers (Jira, GitHub, etc.) via the `reporting.Client` [internal/runner/runner.go:91]().

Sources: [pkg/output/output.go:48-65](), [pkg/output/output.go:160-200](), [internal/runner/runner.go:83-111]()

## Configuration and Options

The `types.Options` struct [pkg/types/types.go:36]() is the primary container for all CLI flags and configuration settings.

| Category | Key Fields |
| :--- | :--- |
| **Templates** | `Templates`, `Workflows`, `TemplateURLs`, `AITemplatePrompt` [pkg/types/types.go:43-52]() |
| **Filtering** | `Tags`, `ExcludeTags`, `Severities`, `Authors`, `Protocols` [pkg/types/types.go:40-72]() |
| **Targets** | `Targets`, `TargetsFilePath`, `ExcludeTargets` [pkg/types/types.go:90-94]() |
| **Concurrency** | `BulkSize`, `TemplateThreads`, `RateLimit` [pkg/types/types.go:138-150]() |
| **Network** | `Timeout`, `Retries`, `Proxy`, `InternalResolversList` [pkg/types/types.go:81-148]() |

Sources: [pkg/types/types.go:36-164]()

## Subsystem Details

For deep dives into specific components, refer to the following child pages:

- [Runner and Execution Flow](#2.1) — Initialization, target enumeration, and shutdown procedures.
- [Configuration System](#2.2) — Options struct, config files, and AI generation.
- [Protocol State and Shared Resources](#2.3) — Dialers, fastdialer, and network policies.
- [ExecutorOptions and Dependency Injection](#2.4) — How dependencies are provided to protocol executors.

---

