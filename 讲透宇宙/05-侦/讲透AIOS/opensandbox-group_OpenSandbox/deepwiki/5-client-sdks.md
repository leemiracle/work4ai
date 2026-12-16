<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 5 Client SDKs · fetched 2026-11-16 -->

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/uv.lock](cli/uv.lock)
- [docs/package.json](docs/package.json)
- [docs/pnpm-lock.yaml](docs/pnpm-lock.yaml)
- [docs/sdks/csharp.md](docs/sdks/csharp.md)
- [docs/sdks/go.md](docs/sdks/go.md)
- [docs/sdks/javascript.md](docs/sdks/javascript.md)
- [docs/sdks/kotlin.md](docs/sdks/kotlin.md)
- [docs/sdks/python.md](docs/sdks/python.md)
- [sdks/Directory.Build.props](sdks/Directory.Build.props)
- [sdks/code-interpreter/javascript/package.json](sdks/code-interpreter/javascript/package.json)
- [sdks/code-interpreter/python/pyproject.toml](sdks/code-interpreter/python/pyproject.toml)
- [sdks/code-interpreter/python/uv.lock](sdks/code-interpreter/python/uv.lock)
- [sdks/mcp/sandbox/python/pyproject.toml](sdks/mcp/sandbox/python/pyproject.toml)
- [sdks/mcp/sandbox/python/uv.lock](sdks/mcp/sandbox/python/uv.lock)
- [sdks/package.json](sdks/package.json)
- [sdks/pnpm-lock.yaml](sdks/pnpm-lock.yaml)
- [sdks/sandbox/csharp/README.md](sdks/sandbox/csharp/README.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Core/Constants.cs](sdks/sandbox/csharp/src/OpenSandbox/Core/Constants.cs)
- [sdks/sandbox/csharp/tests/OpenSandbox.Tests/ConstantsTests.cs](sdks/sandbox/csharp/tests/OpenSandbox.Tests/ConstantsTests.cs)
- [sdks/sandbox/go/README.md](sdks/sandbox/go/README.md)
- [sdks/sandbox/go/constants.go](sdks/sandbox/go/constants.go)
- [sdks/sandbox/go/constants_test.go](sdks/sandbox/go/constants_test.go)
- [sdks/sandbox/javascript/README.md](sdks/sandbox/javascript/README.md)
- [sdks/sandbox/javascript/package.json](sdks/sandbox/javascript/package.json)
- [sdks/sandbox/javascript/src/core/constants.ts](sdks/sandbox/javascript/src/core/constants.ts)
- [sdks/sandbox/javascript/tests/connection.test.mjs](sdks/sandbox/javascript/tests/connection.test.mjs)
- [sdks/sandbox/kotlin/README.md](sdks/sandbox/kotlin/README.md)
- [sdks/sandbox/kotlin/gradle.properties](sdks/sandbox/kotlin/gradle.properties)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfigUserAgentTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfigUserAgentTest.kt)
- [sdks/sandbox/python/README.md](sdks/sandbox/python/README.md)
- [sdks/sandbox/python/pyproject.toml](sdks/sandbox/python/pyproject.toml)
- [sdks/sandbox/python/src/opensandbox/config/connection.py](sdks/sandbox/python/src/opensandbox/config/connection.py)
- [sdks/sandbox/python/src/opensandbox/config/connection_sync.py](sdks/sandbox/python/src/opensandbox/config/connection_sync.py)
- [sdks/sandbox/python/tests/test_connection_config.py](sdks/sandbox/python/tests/test_connection_config.py)
- [sdks/sandbox/python/uv.lock](sdks/sandbox/python/uv.lock)
- [server/pyproject.toml](server/pyproject.toml)
- [server/uv.lock](server/uv.lock)
- [tests/javascript/package.json](tests/javascript/package.json)
- [tests/javascript/pnpm-lock.yaml](tests/javascript/pnpm-lock.yaml)
- [tests/python/pyproject.toml](tests/python/pyproject.toml)
- [tests/python/uv.lock](tests/python/uv.lock)

</details>



OpenSandbox provides a multi-language SDK ecosystem designed to offer a consistent developer experience across Python, JavaScript/TypeScript, Kotlin/Java, C#, and Go. These SDKs abstract the complexities of the underlying architecture and provide high-level domain models for sandbox lifecycle management, command execution, filesystem operations, and network policy control.

---

## Multi-Language SDK Landscape

The OpenSandbox client SDKs are organized in a layered architecture:

- **Generated Layer:** All SDKs are founded on API clients generated from the OpenAPI specification files, primarily `specs/sandbox-lifecycle.yml` for lifecycle operations. This layer ensures type safety and API schema adherence.
- **Handwritten Layer:** On top of generated clients, each SDK implements hand-crafted idiomatic abstractions including the `Sandbox` domain model, connection configuration, typed error handling, command/filesystem/egress adapters, and transport layers with retries and timeouts.

| Language | Primary Domain Class | Key Features |
|----------|---------------------|--------------|
| **Python** | `Sandbox`, `SandboxSync` | Async and synchronous APIs, Pydantic validation, rich error modeling, client-side sandbox pooling, retry-enabled transports. For details, see [Python SDK](#5.1). |
| **JavaScript/TypeScript** | `Sandbox` | TypeScript with openapi-fetch integration, SSE streaming for command output, asynchronous and Promise-based APIs, built-in client pool with Redis store support. For details, see [JavaScript/TypeScript SDK](#5.2). |
| **Kotlin/Java** | `Sandbox` | Strong typing, connection pooling, coroutine-compatible, detailed lifecycle management, retry interceptors, Redis-backed coordination for client pools. For details, see [Kotlin/Java SDK](#5.3). |
| **Go** | `SandboxManager` | Streaming-first design, low-level HTTP and execd clients, retry logic per OSEP-0017, pooling, egress controls, idiomatic Go concurrency patterns. For details, see [Go SDK](#5.4). |
| **C# (.NET)** | `Sandbox` | Async/await compatibility, strongly-typed models, commands adapter, client-side low-level execd and egress control models, code-interpreter SDK. For details, see [C# SDK](#5.5). |

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:37-117](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-87]()

---

## Shared Sandbox Protocol

OpenSandbox SDKs communicate with two main protocol surfaces:

1. **Lifecycle API (Server-side):** This REST API is managed by the OpenSandbox server and handles sandbox CRUD operations, pause/resume, snapshotting, and expiration renewals.
2. **Execd API (Sandbox Data Plane):** This protocol connects directly to the `execd` daemon running inside sandbox containers over port `44772`, providing command execution, PTY sessions, file transfers, and Server-Sent Events (SSE) log streams.

Sources: [docs/sdks/go.md:10-14](), [docs/sdks/python.md:6-14]()

---

## System Architecture: SDK to Code Entity Mapping

This diagram bridges natural language architectural concepts to concrete code entities across the client SDK layers:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_Sandbox["SandboxClient"]
        N_Config["ConnectionSettings"]
    end

    subgraph "CodeEntitySpace"
        U["Sandbox opensandbox/sandbox"]
        UC["ConnectionConfig opensandbox/config/connection.py"]
        HP["HttpClientProvider HttpClientProvider.kt"]
        AD["CommandsAdapter commands.py"]
    end

    N_Sandbox --> U
    N_Config --> UC
    U --> UC
    UC --> HP
    U --> AD
```

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/HttpClientProvider.kt:38-85](), [sdks/sandbox/python/src/opensandbox/config/connection.py:36-107]()

---

## Configuration and Error Handling Mapping

This diagram maps the natural language concepts of request retries and exception mapping to their underlying code implementations:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Retry["RetryPolicyAndTransport"]
        NL_Error["ErrorConversionMapping"]
    end

    subgraph "CodeEntitySpace"
        RP["RetryPolicy opensandbox/transport/retry.py"]
        RAT["RetryAsyncTransport opensandbox/transport/transport.py"]
        EC["ExceptionConverter opensandbox/exceptions.py"]
        SE["SandboxException opensandbox/exceptions.py"]
    end

    NL_Retry --> RP
    NL_Retry --> RAT
    NL_Error --> EC
    EC --> SE
```

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:103-110](), [sdks/sandbox/python/pyproject.toml:44-52]()

---

## Core SDK Concepts

### Connection Configuration

All SDKs provide a `ConnectionConfig` or `ConnectionConfigSync` abstraction that centralizes HTTP transport options, authentication API keys, request timeouts, user-agent strings, custom headers, endpoint caching, and retry policies. For configuration details, see [Python SDK](#5.1) or [Kotlin/Java SDK](#5.3).

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-87](), [sdks/sandbox/python/src/opensandbox/config/connection.py:37-117]()

### Model Conversion & Error Handling

SDKs maintain strict separation between generated API wire models and handwritten domain models. An internal exception mapping layer normalizes HTTP error codes and response payloads into structured exceptions (`SandboxApiException`, `SandboxRateLimitException`, etc.).

Sources: [docs/sdks/kotlin.md:40-75](), [docs/sdks/python.md:32-72]()

### Client-Side Sandbox Pool

The client-side sandbox pool abstraction (OSEP-0005) maintains pre-warmed sandbox references to minimize cold-start latency. It supports in-memory and Redis-backed stores, configurable acquisition policies, and staged warmup controls. For details, see [Client-Side Sandbox Pool](#5.6).

Sources: [docs/sdks/python.md:100-108](), [docs/sdks/javascript.md:144-150]()

### Telemetry & Tracing

SDKs optionally report sandbox creation latency and lifecycle metrics via fire-and-forget telemetry headers or payloads. OpenTelemetry tracing hooks are available for distributed context propagation across pool warmup and request paths. For details, see [SDK Telemetry & Tracing](#5.8).

Sources: [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:55-74](), [sdks/sandbox/python/src/opensandbox/config/connection.py:130-141]()

### Code Interpreter SDK

Specialized sub-SDKs build on top of core sandbox clients to provide stateful multi-language code execution and Jupyter kernel protocol integrations across Python, JavaScript, and Kotlin/Java.

Sources: [sdks/code-interpreter/python/pyproject.toml:1-25]()

---

## Related Child Pages

- [Python SDK](#5.1) — Detailed async/sync APIs, `Sandbox`/`SandboxSync`, command and filesystem adapters, pool store, retry transport.
- [JavaScript/TypeScript SDK](#5.2) — Lifecycle client, `sandbox.ts`, commands adapter, execd client, health adapter, typed models, and code interpreter layer.
- [Kotlin/Java SDK](#5.3) — JVM idiomatic `Sandbox` domain model, `ConnectionConfig`, adapter factory, retry logic, Coroutine support, Redis-backed pool.
- [Go SDK](#5.4) — High-performance Go sandbox manager, execd client, streaming APIs, retry policies, pool management.
- [C# SDK](#5.5) — .NET async/await support with `Sandbox` class, command adapters, egress lifecycle tests, and code-interpreter integration.
- [Client-Side Sandbox Pool](#5.6) — Client-side sandbox pool state machine, pool config, Redis and in-memory stores, warmup strategies, and lifecycle metrics.
- [MCP Server](#5.7) — Model Context Protocol server exposing sandbox lifecycle, command, and file tools to MCP clients.
- [SDK Telemetry & Tracing](#5.8) — SDK user-agent formats, lifecycle metrics, tracing hooks, and cross-language pool warmup tracing.
- [Command, Filesystem & Isolated Session APIs](#5.9) — Cross-language API reference for execd-facing adapters: command/stream, filesystem operations, and isolated sessions.

Sources: [sdks/sandbox/python/src/opensandbox/config/connection.py:37-180](), [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/config/ConnectionConfig.kt:26-153]()

---

