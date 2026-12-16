<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 6 Client Libraries · fetched 2026-11-19 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools-spawn/src/client.rs](crates/durable-tools-spawn/src/client.rs)
- [crates/durable-tools-spawn/src/error.rs](crates/durable-tools-spawn/src/error.rs)
- [crates/durable-tools-spawn/src/lib.rs](crates/durable-tools-spawn/src/lib.rs)
- [crates/durable-tools-spawn/src/types.rs](crates/durable-tools-spawn/src/types.rs)
- [crates/gateway/src/routes/action.rs](crates/gateway/src/routes/action.rs)
- [crates/gateway/src/routes/external.rs](crates/gateway/src/routes/external.rs)
- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/gateway/src/routes/mod.rs](crates/gateway/src/routes/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/db/valkey/tests.rs](crates/tensorzero-core/src/db/valkey/tests.rs)
- [crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs](crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/src/optimization/gepa.rs](crates/tensorzero-core/src/optimization/gepa.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [crates/tensorzero-optimizers/src/endpoints.rs](crates/tensorzero-optimizers/src/endpoints.rs)
- [crates/tensorzero-optimizers/src/gepa/durable/types.rs](crates/tensorzero-optimizers/src/gepa/durable/types.rs)
- [crates/tensorzero-python/src/lib.rs](crates/tensorzero-python/src/lib.rs)
- [crates/tensorzero-python/tensorzero/__init__.py](crates/tensorzero-python/tensorzero/__init__.py)
- [crates/tensorzero-python/tensorzero/tensorzero.pyi](crates/tensorzero-python/tensorzero/tensorzero.pyi)
- [crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py](crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py)
- [crates/tensorzero-python/tests/test_evaluation.py](crates/tensorzero-python/tests/test_evaluation.py)

</details>



Client libraries provide ergonomic, type-safe interfaces for interacting with TensorZero from multiple programming languages. The libraries support both remote HTTP gateway connections and embedded in-process execution, enabling flexible deployment patterns from web applications to high-throughput batch processing.

For details on specific language implementations, see [Rust Client](#6.1), [Python Client](#6.2), [Node.js Client](#6.3), or [OpenAI Compatibility Layer](#6.4).

---

## Supported Languages and Capabilities

TensorZero provides native client libraries in multiple languages, all built on a common Rust foundation:

| Language | Package Location | Bindings Technology | HTTP Mode | Embedded Mode | Async Support |
|----------|-----------------|---------------------|-----------|---------------|---------------|
| Rust     | `crates/tensorzero-client/` | Native              | ✓         | ✓             | ✓             |
| Python   | `crates/tensorzero-python/` | PyO3               | ✓         | ✓             | ✓             |
| Node.js  | `crates/tensorzero-node/` | NAPI-RS   | ✓         | ❌            | ✓             |
| TypeScript (UI) | `ui/app/utils/tensorzero/` | HTTP-only | ✓ | ❌            | ✓             |
| OpenAI Compatible | Gateway `/openai/v1/*` | HTTP-only | ✓ | ❌         | N/A           |

**Sources:** [crates/tensorzero-python/src/lib.rs:1-15](), [crates/tensorzero-node/lib/bindings/index.ts:1-100]()

---

## Multi-Language Client Architecture

```mermaid
graph TB
    subgraph "Rust Core (tensorzero-client)"
        Client["Client struct<br/>(crates/tensorzero-rust/src/lib.rs)"]
        ClientBuilder["ClientBuilder"]
        ClientMode["ClientBuilderMode enum"]
        HTTPGateway["HTTPGateway mode"]
        EmbeddedGateway["EmbeddedGateway mode"]
        ClientExt["ClientExt trait"]
    end
    
    subgraph "Python Bindings (PyO3)"
        BaseTensorZeroGateway["BaseTensorZeroGateway<br/>(crates/tensorzero-python/src/lib.rs)"]
        TensorZeroGateway["TensorZeroGateway (sync)"]
        AsyncTensorZeroGateway["AsyncTensorZeroGateway (async)"]
    end
    
    subgraph "Node.js Bindings (NAPI-RS)"
        NativeConfigApplier["ConfigApplier<br/>(crates/tensorzero-node)"]
        NativePostgresClient["PostgresClient"]
        TypeDefinitions["TypeScript Definitions<br/>(crates/tensorzero-node/lib/bindings/index.ts)"]
    end
    
    subgraph "UI Client (TypeScript)"
        UI_Client["TensorZeroClient<br/>(ui/app/utils/tensorzero)"]
    end
    
    Client --> ClientBuilder
    ClientBuilder --> ClientMode
    ClientMode --> HTTPGateway
    ClientMode --> EmbeddedGateway
    Client --> ClientExt
    
    BaseTensorZeroGateway -->|wraps| Client
    TensorZeroGateway --> BaseTensorZeroGateway
    AsyncTensorZeroGateway --> BaseTensorZeroGateway
    
    NativeConfigApplier -->|binds| Client
    NativePostgresClient -->|binds| Client
    TypeDefinitions -->|exports| NativeConfigApplier
    
    style Client fill:#ffffff
    style BaseTensorZeroGateway fill:#ffffff
    style UI_Client fill:#ffffff
```

**Multi-Language Client Stack**

The Rust `Client` struct serves as the foundation for all language bindings. Python uses PyO3 to create native extensions that call Rust code directly, while Node.js uses NAPI-RS for similar native bindings. The UI client is pure TypeScript and communicates via HTTP only.

**Sources:** [crates/tensorzero-python/src/lib.rs:10-30](), [crates/tensorzero-python/src/lib.rs:101-107](), [crates/tensorzero-node/lib/bindings/index.ts:1-150]()

---

## Operational Modes

TensorZero clients support two distinct operational modes, selected at client construction time:

### HTTP Gateway Mode

Connects to a remote TensorZero gateway service via HTTP. All inference and data operations are sent as HTTP requests.

**Use Cases:**
- Web applications and user-facing services.
- Distributed systems with separate gateway deployment.
- Scenarios requiring centralized observability and rate limiting.

**Key Implementation:**
- Uses `reqwest` for HTTP communication in Rust.
- Base URL configuration and optional API key authentication.

### Embedded Gateway Mode

Runs the gateway in-process within the same application. No network calls are made for inference operations.

**Use Cases:**
- High-throughput batch processing jobs.
- Optimizer training workflows (e.g., GEPA, SFT).
- CLI tools and evaluation scripts.

**Key Implementation:**
- Direct function calls to `tensorzero_core` components.
- Requires ClickHouse connection configuration via `TENSORZERO_CLICKHOUSE_URL`.
- Optionally supports Postgres for transactional data.

**Sources:** [crates/tensorzero-python/src/lib.rs:148-154](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:450-491](), [crates/tensorzero-core/src/db/delegating_connection.rs:77-85]()

---

## Client Mode Architecture

```mermaid
graph LR
    subgraph "Initialization"
        BuildHTTP["ClientBuilder::new_http(url)"]
        BuildEmbedded["ClientBuilder::new_embedded(config, clickhouse)"]
    end
    
    subgraph "Client Core"
        Client["Client struct"]
        HTTPMode["HTTPGateway Strategy"]
        EmbeddedMode["EmbeddedGateway Strategy"]
    end
    
    subgraph "Execution"
        HTTPRequest["HTTP POST to Gateway"]
        DirectCall["In-process Core Call"]
    end
    
    subgraph "Backend"
        RemoteGateway["Remote Gateway Process"]
        AppStateData["AppStateData (Core State)"]
    end
    
    BuildHTTP --> HTTPMode
    BuildEmbedded --> EmbeddedMode
    
    HTTPMode --> Client
    EmbeddedMode --> Client
    
    Client -->|Mode=HTTP| HTTPRequest
    Client -->|Mode=Embedded| DirectCall
    
    HTTPRequest --> RemoteGateway
    DirectCall --> AppStateData
    RemoteGateway --> AppStateData
```

**Client Mode Selection and Execution**

The `ClientBuilder` constructs either an `HTTPGateway` or `EmbeddedGateway` based on initialization parameters. HTTP mode makes network requests to a remote gateway, while embedded mode calls gateway functions directly within the same process via `AppStateData`.

**Sources:** [crates/tensorzero-python/src/lib.rs:383-388](), [crates/gateway/src/routes/internal.rs:1-20]()

---

## Core Client Capabilities

All TensorZero clients provide access to the following operations regardless of language or mode:

### Inference Operations

- **`inference()`** - Execute a function/model inference (chat or JSON).
- **`inference()` with `stream=True`** - Stream inference responses chunk-by-chunk.
- **Batch inference** - Process multiple inputs concurrently.

**Key Types:** `InferenceParams`, `InferenceResponse`, `InferenceStream`.

### Feedback Operations  

- **`feedback()`** - Submit metric feedback (boolean, float, comment, demonstration) for an inference or episode.

**Key Types:** `FeedbackParams`, `FeedbackResponse`.

### Dataset Operations

- **`create_datapoints()`** - Create dataset datapoints manually or from inferences.
- **`list_datapoints()`** - Query datapoints with filtering and pagination.
- **`update_datapoints()`** - Update datapoint outputs or metadata.
- **`delete_datapoints()`** - Mark datapoints as stale.

**Key Types:** `CreateDatapointRequest`, `StoredInference` [crates/tensorzero-python/tensorzero/tensorzero.pyi:54]().

### Optimization Operations

- **`experimental_launch_optimization()`** - Start optimization jobs such as SFT, RFT, DICL, or GEPA.
- **`experimental_poll_optimization()`** - Check optimization job status.

**Key Types:** `OptimizationJobHandle` [crates/tensorzero-python/tensorzero/tensorzero.pyi:181](), `GEPAConfig` [crates/tensorzero-core/src/optimization/gepa.rs:41-110](), `DICLOptimizationConfig` [crates/tensorzero-python/tensorzero/tensorzero.pyi:215]().

**Sources:** [crates/tensorzero-python/tensorzero/tensorzero.pyi:449-748](), [crates/tensorzero-node/lib/bindings/index.ts:1-150](), [crates/tensorzero-core/src/optimization/gepa.rs:41-110]()

---

## Building Clients

### Rust Client

```rust
// HTTP Mode
let client = ClientBuilder::new_http("http://localhost:3000")
    .build()?;

// Embedded Mode
let client = ClientBuilder::new_embedded("tensorzero.toml", clickhouse_url)
    .build().await?;
```

### Python Client (Async)

```python
# HTTP Mode
async with await AsyncTensorZeroGateway.build_http(
    gateway_url="http://localhost:3000"
) as client:
    result = await client.inference(function_name="my_func", input={"text": "hello"})

# Embedded Mode  
async with await AsyncTensorZeroGateway.build_embedded(
    config_file="tensorzero.toml",
    clickhouse_url="http://localhost:8123/default"
) as client:
    result = await client.inference(...)
```

**Sources:** [crates/tensorzero-python/src/lib.rs:101-107](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:450-491]()

---

## HTTP vs Embedded Mode Comparison

| Aspect | HTTP Mode | Embedded Mode |
|--------|-----------|---------------|
| Network Overhead | Yes (HTTP + JSON) | No (direct function calls) |
| Gateway Deployment | Separate service (Axum) | In-process (Core library) |
| Use Case | Web apps, distributed systems | Batch jobs, CLI tools, Training |
| Authentication | API keys supported | No auth (trusted environment) |
| Observability | Centralized gateway | Per-process ClickHouse/Postgres |

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-110](), [crates/gateway/src/routes/internal.rs:81-91]()

---

## Type System and Bindings

### Rust Foundation
The `tensorzero-client` crate defines the canonical type system, including `InferenceParams` and `FeedbackParams`.

### Python PyO3 Bindings
Python bindings use PyO3 to expose Rust types. It handles GIL management by releasing the GIL during blocking Rust operations to ensure high concurrency in async Python environments.
**Key Files:** [crates/tensorzero-python/src/lib.rs]()

### Node.js NAPI-RS Bindings
Node.js bindings provide TypeScript definitions and native logic for the TensorZero UI and internal tools.
**Key Files:** [crates/tensorzero-node/lib/bindings/index.ts]()

**Sources:** [crates/tensorzero-python/src/lib.rs:19-57](), [crates/tensorzero-node/lib/bindings/index.ts:1-100]()

---

