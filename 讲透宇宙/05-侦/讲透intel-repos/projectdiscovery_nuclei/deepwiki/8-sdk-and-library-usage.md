<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 8 SDK and Library Usage · fetched 2026-11-19 -->

# SDK and Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [DEBUG.md](DEBUG.md)
- [lib/README.md](lib/README.md)
- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [pkg/js/DESIGN.md](pkg/js/DESIGN.md)
- [pkg/js/devtools/README.md](pkg/js/devtools/README.md)
- [pkg/js/devtools/bindgen/README.md](pkg/js/devtools/bindgen/README.md)

</details>



This document provides a high-level introduction to using Nuclei programmatically via its Go SDK. The SDK allows developers to integrate Nuclei's powerful template-based scanning engine directly into their own Go applications, bypassing the CLI for automated workflows, security platforms, and custom tooling.

## 1. SDK Overview

The Nuclei SDK provides a structured way to initialize the scanning engine, load templates from various sources, define targets, and handle results via callbacks. It abstracts the complexity of the internal `Runner` and `Core Engine` into a developer-friendly API.

### SDK Architecture to Code Mapping

The following diagram bridges the natural language concepts of the SDK to the specific code entities found in the `lib` and `pkg/core` packages.

```mermaid
graph TD
    subgraph "Consumer Space"
        App["Go Application"]
    end

    subgraph "SDK Entry Space [package nuclei]"
        NE["NucleiEngine (struct)"]
        TSNE["ThreadSafeNucleiEngine (struct)"]
        SDKOpts["NucleiSDKOptions (func)"]
    end

    subgraph "Core Execution Space [package core]"
        CoreEng["Engine (struct)"]
        ExecOpts["ExecutorOptions (struct)"]
    end

    App -->|NewNucleiEngineCtx| NE
    App -->|NewThreadSafeNucleiEngineCtx| TSNE
    NE -->|Configures via| SDKOpts
    TSNE -->|Spawns Ephemeral| CoreEng
    CoreEng -->|Consumes| ExecOpts
    CoreEng -->|Emits| ResultEvent["ResultEvent (struct)"]
    ResultEvent -->|Callback| App
```

Sources: [lib/sdk.go:60-106](), [lib/multi.go:109-111](), [lib/multi.go:24-26](), [pkg/core/engine.go:41-62]()

## 2. NucleiEngine Initialization

The `NucleiEngine` is the primary entry point for programmatic usage. It is typically initialized using `NewNucleiEngineCtx`, which accepts a context and a variadic list of functional options (`NucleiSDKOptions`).

### Key Initialization Steps:
1. **Options Configuration**: Functional options like `WithTemplateFilters` [lib/config.go:68-99]() or `WithConcurrency` [lib/config.go:129-162]() are applied to the internal `types.Options` struct.
2. **Protocol Initialization**: The engine automatically initializes required protocol states (HTTP, DNS, etc.) via `protocolinit.Init` [lib/sdk_private.go:184-186]().
3. **Component Setup**: It sets up internal dependencies including the `catalog.Catalog` for template management [lib/sdk_private.go:238-241](), `interactsh.Client` for OOB testing [lib/sdk_private.go:115-120](), and `ratelimit.Limiter` [lib/sdk_private.go:122-132]().

For details on the engine struct and methods, see [NucleiEngine SDK](#8.1).

Sources: [lib/sdk.go:60-106](), [lib/sdk_private.go:146-240](), [lib/config.go:39-49]()

## 3. Configuration and Filtering

The SDK uses a functional options pattern to configure the scanner. This allows for granular control over template selection, network behavior, and performance tuning without manually constructing complex configuration objects.

| Option Category | Examples | Source Reference |
| :--- | :--- | :--- |
| **Template Selection** | `WithTemplatesOrWorkflows`, `WithTemplateFilters` | [lib/config.go:39-99]() |
| **Performance** | `WithConcurrency`, `WithGlobalRateLimit` | [lib/config.go:129-182]() |
| **Network** | `WithProxy`, `WithNetworkConfig` | [lib/config.go:228-261]() |
| **Output** | `UseOutputWriter`, `EnableStatsWithOpts` | [lib/config.go:339-410]() |

For a complete list of available SDK options, see [SDK Configuration Options](#8.2).

Sources: [lib/config.go:1-521]()

## 4. Execution Patterns

Nuclei supports two primary execution modes in the SDK:

### Single Instance Mode (`NucleiEngine`)
Best for simple, sequential tasks where a single set of templates is run against a set of targets. It maintains a stateful `InputProvider` and `loader.Store`.
- **Target Loading**: Targets can be loaded from slices [lib/sdk.go:166-174](), readers [lib/sdk.go:177-186](), or complex HTTP data formats (Burp, OpenAPI) via `LoadTargetsWithHttpData` [lib/sdk.go:191-202]().
- **Execution**: Triggered via `ExecuteWithCallback` or `ExecuteCallbackWithCtx` [lib/sdk.go:235-261]().

### Concurrent Mode (`ThreadSafeNucleiEngine`)
Designed for high-throughput environments where multiple different scans need to run simultaneously. It manages shared global resources while creating ephemeral `unsafeOptions` for each execution.

```mermaid
sequenceDiagram
    participant App as Go Application
    participant TSNE as ThreadSafeNucleiEngine
    participant Ephem as Ephemeral Objects (unsafeOptions)
    participant Core as core.Engine

    App->>TSNE: ExecuteNucleiWithOptsCtx(targets, opts)
    TSNE->>Ephem: createEphemeralObjects(ctx, base, opts)
    Note over Ephem: Creates local ExecutorOptions & RateLimiter
    TSNE->>Core: ExecuteScanWithOpts(...)
    Core-->>App: ResultEvent (via Isolated Callback)
    TSNE->>Ephem: closeEphemeralObjects(u)
    Note over Ephem: Cleanup local RateLimiter
```

- **Shared Resources**: Reuses the template `Catalog`, `Parser`, and `Interactsh` client [lib/multi.go:30-52]().
- **Ephemeral Objects**: Creates isolated `ExecutorOptions` for every `ExecuteNucleiWithOptsCtx` call to prevent race conditions on output writers [lib/multi.go:30-65]().

For details on concurrent execution, see [ThreadSafe Engine](#8.3).

Sources: [lib/sdk.go:166-202](), [lib/multi.go:24-65](), [lib/multi.go:156-187]()

## 5. Result Handling and Extensions

Programmatic usage relies on callbacks to process findings in real-time. The `ResultEvent` struct provides rich metadata, including the template ID, matched values, and full request/response pairs.

### Custom Extensions
Developers can extend the SDK by providing custom implementations of:
- **`output.Writer`**: Redirect results to databases or custom logging systems via `UseOutputWriter` [lib/config.go:339-345]().
- **`authprovider.AuthProvider`**: Integrate with enterprise secret managers via `WithAuthProvider` [lib/config.go:466-471]().
- **Cloud Integration**: Enable PDCP upload for centralized dashboard reporting via `WithPDCPUpload` [lib/config.go:512-521]().

For a guide on extending Nuclei, see [Custom Extensions](#8.4).

Sources: [pkg/output/output.go:156-200](), [lib/config.go:339-345](), [lib/config.go:466-471](), [lib/config.go:512-521]()

## Child Pages
- [NucleiEngine SDK](#8.1) — Document NucleiEngine struct, initialization, template/target loading, and execution methods.
- [SDK Configuration Options](#8.2) — Document all NucleiSDKOptions (Templates, Filters, Concurrency, Headless, etc.).
- [ThreadSafe Engine](#8.3) — Document ThreadSafeNucleiEngine, ephemeral objects, and concurrent execution patterns.
- [Custom Extensions](#8.4) — Guide for extending Nuclei with custom protocols, writers, and the DAST server API.

---

