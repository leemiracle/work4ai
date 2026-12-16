<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 10 SDK and Integrations · fetched 2026-11-19 -->

# SDK and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/generate-cli-docs/generate.go](build/generate-cli-docs/generate.go)
- [internal/distributedtracing/distributedtracing.go](internal/distributedtracing/distributedtracing.go)
- [internal/distributedtracing/distributedtracing_test.go](internal/distributedtracing/distributedtracing_test.go)
- [internal/gojsonschema/schema.go](internal/gojsonschema/schema.go)
- [internal/gojsonschema/subSchema.go](internal/gojsonschema/subSchema.go)
- [internal/gojsonschema/testdata/draft4/pattern.json](internal/gojsonschema/testdata/draft4/pattern.json)
- [internal/gojsonschema/testdata/draft6/pattern.json](internal/gojsonschema/testdata/draft6/pattern.json)
- [internal/gojsonschema/testdata/draft7/pattern.json](internal/gojsonschema/testdata/draft7/pattern.json)
- [internal/gojsonschema/validation.go](internal/gojsonschema/validation.go)
- [internal/metricsexport/metricsexport.go](internal/metricsexport/metricsexport.go)
- [internal/metricsexport/metricsexport_test.go](internal/metricsexport/metricsexport_test.go)
- [internal/prometheus/prometheus.go](internal/prometheus/prometheus.go)
- [internal/tlsutil/tlsutil.go](internal/tlsutil/tlsutil.go)
- [internal/tlsutil/tlsutil_test.go](internal/tlsutil/tlsutil_test.go)
- [sdk/opa.go](sdk/opa.go)
- [sdk/opa_test.go](sdk/opa_test.go)
- [sdk/test/test.go](sdk/test/test.go)
- [v1/hooks/hooks.go](v1/hooks/hooks.go)
- [v1/runtime/info/info.go](v1/runtime/info/info.go)
- [v1/sdk/opa.go](v1/sdk/opa.go)
- [v1/sdk/opa_internal_test.go](v1/sdk/opa_internal_test.go)
- [v1/sdk/opa_test.go](v1/sdk/opa_test.go)
- [v1/sdk/options.go](v1/sdk/options.go)

</details>



This page provides an overview of how OPA exposes its functionality to external consumers via the Go SDK, how it emits metrics for monitoring systems, and how it connects to the broader ecosystem of integrations.

- For details on the Go SDK API, see [Go SDK](#10.1).
- For Prometheus metrics and monitoring configuration, see [Metrics and Monitoring](#10.2).
- For community integrations and the integrations registry, see [Ecosystem and Integrations](#10.3).

---

## Overview

OPA's integration surface has three main layers:

| Layer | Primary Package | Purpose |
|---|---|---|
| Go SDK | `sdk/`, `v1/sdk/` | Embed OPA policy evaluation in a Go application |
| Metrics | `internal/prometheus/` | Expose runtime metrics via Prometheus |
| Ecosystem | `integrations/` | Community-maintained plugins and adopters |

The SDK is intended for applications that want to embed OPA directly (rather than run it as a separate server). The REST API (covered in [REST API](#4.4)) is the alternative integration path for non-Go languages.

---

## Component Map

**SDK and Integrations – Component Overview**

```mermaid
graph TD
    subgraph "SDK Space"
        A["Application Code"] --> B["sdk.New()"]
        B --> C["v1/sdk.OPA (struct)"]
        C --> D["plugins.Manager"]
        C --> E["bundle.Plugin"]
        C --> F["topdown.Evaluator"]
        C --> G["storage.Store"]
    end
    
    subgraph "Testing Space"
        H["sdk/test.MustNewServer()"] --> I["v1/sdk/test.Server (mock HTTP)"]
        I -.->|"serves bundles to"| E
    end

    subgraph "Monitoring Space"
        J["Prometheus Scraper"] --> K["prometheus.Provider"]
        K --> L["metrics.Metrics (inner)"]
        K --> M["server.Server (HTTP /metrics)"]
    end
```

Sources: [sdk/opa.go:1-42](), [sdk/test/test.go:1-65](), [internal/prometheus/prometheus.go:28-34]()

---

## SDK Package Structure

The root-level `sdk` package is a **compatibility shim** that delegates entirely to `v1/sdk`. Its primary responsibility is setting a default `RegoVersion` when none is specified before calling into the versioned implementation.

**Type aliases in `sdk/opa.go`**

```mermaid
classDiagram
    class "sdk.OPA" {
        <<type alias>>
        = v1.OPA
    }
    class "sdk.Options" {
        <<type alias>>
        = v1.Options
        RegoVersion ast.RegoVersion
        Config io.Reader
        V1Compatible bool
    }
    class "sdk.DecisionOptions" {
        <<type alias>>
        = v1.DecisionOptions
        Path string
        Input interface{}
    }
    class "sdk.DecisionResult" {
        <<type alias>>
        = v1.DecisionResult
        Result interface{}
    }
    class "sdk.PartialOptions" {
        <<type alias>>
        = v1.PartialOptions
    }
    class "sdk.PartialResult" {
        <<type alias>>
        = v1.PartialResult
    }

    "sdk.OPA" --> "sdk.Options" : "created via sdk.New()"
    "sdk.OPA" --> "sdk.DecisionOptions" : "Decision(ctx, opts)"
    "sdk.OPA" --> "sdk.DecisionResult" : "returns"
```

Sources: [sdk/opa.go:14-31]()

### `sdk.New()` Entry Point

`sdk.New()` in [sdk/opa.go:32-37]() performs one operation before calling `v1.New()`: if `opts.RegoVersion` is `ast.RegoUndefined`, it sets it to `ast.DefaultRegoVersion`. This ensures callers using the compatibility shim always get a defined Rego version.

### `IsUndefinedErr()`

[sdk/opa.go:39-41]() exports `IsUndefinedErr()` as a thin delegation to `v1.IsUndefinedErr()`. Use this to distinguish "policy evaluated but was undefined" from a genuine evaluation error.

Sources: [sdk/opa.go:1-42]()

---

## SDK Test Helper

The `sdk/test` package provides a mock HTTP server that simulates a bundle service, enabling integration tests without a real OPA server or bundle endpoint.

**Test Server option functions**

| Function | Description |
|---|---|
| `MustNewServer(opts...)` | Returns a `*Server` or panics [sdk/test/test.go:31-34]() |
| `MockBundle(file, policies)` | Registers a `.tar.gz` bundle at the given path [sdk/test/test.go:10-12]() |
| `MockOCIBundle(ref, policies)` | Registers an OCI-format bundle [sdk/test/test.go:16-18]() |
| `RawBundles(bool)` | Controls bundle serving mode [sdk/test/test.go:41-43]() |
| `Ready(ch)` | Gates server readiness via a channel [sdk/test/test.go:24-26]() |

`sdk/test.MustNewServer()` appends a finalizer option (via `setRegoVersion`) that sets the parser's Rego version to `ast.DefaultRegoVersion` if none has been explicitly specified [sdk/test/test.go:50-65]().

**SDK Test Flow**

```mermaid
sequenceDiagram
    participant T as "Test Code"
    participant S as "sdk/test.Server"
    participant O as "sdk.OPA"
    participant B as "bundle.Plugin"

    T->>S: "MustNewServer(MockBundle(...))"
    S-->>T: "server.URL()"
    T->>O: "sdk.New(ctx, Options{Config: ...})"
    O->>B: "activate bundle from server.URL()"
    B-->>O: "bundle loaded"
    T->>O: "opa.Decision(ctx, DecisionOptions{Path: ...})"
    O-->>T: "DecisionResult{Result: ...}"
    T->>O: "opa.Stop(ctx)"
```

Sources: [sdk/test/test.go:1-65](), [sdk/opa_test.go:17-86]()

---

## Metrics and Monitoring Integration

OPA provides built-in support for Prometheus metrics through the `prometheus.Provider` struct [internal/prometheus/prometheus.go:28-34]().

### Prometheus Provider
The provider wraps a standard `metrics.Metrics` interface and instruments HTTP handlers.
- **`InstrumentHandler`**: Wraps HTTP handlers to record duration and cancellation counts [internal/prometheus/prometheus.go:82-98]().
- **`RegisterEndpoints`**: Adds `/metrics` and `/metrics/alloc_bytes` to the server [internal/prometheus/prometheus.go:76-79]().
- **Default Metrics**: Tracks `http_request_duration_seconds` and `http_request_cancellations` [internal/prometheus/prometheus.go:42-60]().

### Distributed Tracing
OPA supports OpenTelemetry for distributed tracing. The initialization logic resides in `internal/distributedtracing`, supporting both `grpc` and `http` exporters [internal/distributedtracing/distributedtracing.go:129-139]().

Sources: [internal/prometheus/prometheus.go:1-228](), [internal/distributedtracing/distributedtracing.go:98-166]()

---

## Ecosystem

The ecosystem encompasses community-maintained plugins and integrations. These often leverage the `plugins.Manager` to extend OPA's functionality. For example, the SDK itself initializes a `plugins.Manager` to handle background tasks like bundle downloading and status reporting [v1/sdk/opa.go:191-199]().

- For details on how to register an integration, see [Ecosystem and Integrations](#10.3).
- For plugin lifecycle details, see [Plugin Architecture](#7.1).

---

