<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 8 Internal Utilities and Infrastructure · fetched 2026-11-13 -->

# Internal Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The `src/internal/` directory contains the foundational modules that support the OpenRouter Benchmark Harness. These utilities provide a standardized way to handle logging, functional error management, type safety, and external infrastructure integrations like Google Cloud Storage (GCS). By centralizing these concerns, the harness maintains a consistent execution environment across diverse benchmark implementations.

## Infrastructure Overview

The internal infrastructure is built primarily on top of the **Effect-TS** ecosystem, which provides the functional foundation for dependency injection, error tracking, and asynchronous flow control.

### System Architecture: Infrastructure Layer

The following diagram illustrates how internal utilities bridge the gap between the core benchmark logic and external environments.

```mermaid
graph TD
    subgraph "Core Harness Space"
        [Harness_Run_Loop] --> [Effect_Runtime]
        [Benchmark_Logic] --> [Internal_Helpers]
    end

    subgraph "Internal Infrastructure (src/internal/)"
        [Effect_Runtime] --> [ManagedRuntime_Singleton]
        [ManagedRuntime_Singleton] --> [Harness_Logger]
        [Internal_Helpers] --> [Either_Wrappers]
        [Internal_Helpers] --> [Zod_Parsers]
        [Internal_Helpers] --> [GCS_Client]
    end

    subgraph "External Environment"
        [Harness_Logger] --> [GCP_Cloud_Logging]
        [GCS_Client] --> [Google_Cloud_Storage]
        [ManagedRuntime_Singleton] --> [Environment_Variables]
    end

    style [ManagedRuntime_Singleton] stroke-dasharray: 5 5
```
**Sources:** [src/internal/log.ts:1-50](), [src/internal/effect-logger.ts:1-40](), [src/internal/gcs.ts:1-20]()

## Logging and Effect Runtime

The harness uses a custom logging implementation that integrates `Effect.Logger` with Google Cloud Platform (GCP) severity levels. This ensures that logs produced during benchmark execution are structured correctly for cloud observability while remaining readable in local terminal environments.

Key components include:
*   **`harnessEffectLogger`**: Maps Effect log levels to GCP-compatible severity strings (e.g., `DEFAULT`, `INFO`, `ERROR`).
*   **`ManagedRuntime`**: A singleton pattern used to provide a consistent Effect runtime across different entry points (CLI, tests, and workers).
*   **Environment Control**: Logging behavior is governed by the `LOG_LEVEL` environment variable.

For details, see [Logging and Effect Runtime](#8.1).

**Sources:** [src/internal/effect-logger.ts:11-35](), [src/internal/log.ts:32-48]()

## Internal Helpers and Functional Primitives

To ensure type safety and robust error handling, the harness utilizes several internal utility modules that wrap common TypeScript and Zod patterns.

| Utility Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Error Handling** | `Either` | Functional wrapper for operations that can fail without throwing exceptions. |
| **Type Guards** | `isRecord`, `isMember` | Safe runtime checks for object structures and enum memberships. |
| **Schema Validation** | `parseSchema` | A wrapper around Zod that integrates with the harness's internal error types. |
| **Shared Errors** | `HarnessError` | Base classes for domain-specific errors like `GcsError` or `SchemaError`. |

The following diagram shows the relationship between data validation and the internal helper types:

```mermaid
graph LR
    [External_Data] -- "Raw Input" --> [parseSchema]
    [parseSchema] -- "Success" --> [Validated_Type]
    [parseSchema] -- "Failure" --> [SchemaError]
    
    [Validated_Type] -- "Logic" --> [Either_Right]
    [SchemaError] -- "Logic" --> [Either_Left]
    
    subgraph "src/internal/zod.ts"
        [parseSchema]
    end
    subgraph "src/internal/either.ts"
        [Either_Right]
        [Either_Left]
    end
```

For details, see [Internal Helpers (Either, Guards, Zod, Enums)](#8.2).

**Sources:** [src/internal/either.ts:1-15](), [src/internal/guards.ts:1-25](), [src/internal/zod.ts:1-20](), [src/internal/errors.ts:1-30]()

## Google Cloud Storage (GCS) Integration

For large-scale benchmark runs, the harness supports remote result persistence and artifact storage via Google Cloud Storage. The `src/internal/gcs.ts` module provides a thin Effect-based wrapper around the `@google-cloud/storage` SDK.

*   **`GcsClient`**: An Effect Tag used to interact with GCS buckets.
*   **`GcsRetryObserver`**: Specifically handles retries for GCS operations, ensuring that network blips do not cause benchmark data loss.

**Sources:** [src/internal/gcs.ts:1-40](), [src/internal/gcs-retry-observer.ts:1-25]()

---

## Child Pages
*   [Logging and Effect Runtime](#8.1)
*   [Internal Helpers (Either, Guards, Zod, Enums)](#8.2)

---

