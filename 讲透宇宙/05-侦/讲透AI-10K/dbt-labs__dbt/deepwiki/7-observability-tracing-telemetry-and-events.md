<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 7 Observability: Tracing, Telemetry and Events · fetched 2026-11-19 -->

# Observability: Tracing, Telemetry and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/README.md](crates/dbt-common/src/tracing/README.md)
- [crates/dbt-common/src/tracing/layers/mod.rs](crates/dbt-common/src/tracing/layers/mod.rs)
- [crates/dbt-common/src/tracing/layers/query_log.rs](crates/dbt-common/src/tracing/layers/query_log.rs)
- [crates/dbt-common/src/tracing/tests/mod.rs](crates/dbt-common/src/tracing/tests/mod.rs)
- [crates/dbt-telemetry/README.md](crates/dbt-telemetry/README.md)
- [crates/dbt-telemetry/src/serialize/json.rs](crates/dbt-telemetry/src/serialize/json.rs)
- [crates/dbt-tracing/AGENTS.md](crates/dbt-tracing/AGENTS.md)
- [crates/dbt-tracing/Cargo.toml](crates/dbt-tracing/Cargo.toml)
- [crates/dbt-tracing/README.md](crates/dbt-tracing/README.md)
- [crates/dbt-tracing/src/layers/jsonl_writer.rs](crates/dbt-tracing/src/layers/jsonl_writer.rs)
- [crates/dbt-tracing/src/layers/mod.rs](crates/dbt-tracing/src/layers/mod.rs)
- [crates/dbt-tracing/src/layers/otlp.rs](crates/dbt-tracing/src/layers/otlp.rs)
- [crates/dbt-tracing/src/serialize/arrow.rs](crates/dbt-tracing/src/serialize/arrow.rs)
- [crates/dbt-tracing/src/serialize/deserialize.rs](crates/dbt-tracing/src/serialize/deserialize.rs)
- [crates/dbt-tracing/src/serialize/json.rs](crates/dbt-tracing/src/serialize/json.rs)
- [crates/dbt-tracing/src/serialize/mod.rs](crates/dbt-tracing/src/serialize/mod.rs)
- [crates/dbt-tracing/src/serialize/traits.rs](crates/dbt-tracing/src/serialize/traits.rs)
- [crates/dbt-tracing/src/tests/serialize_json_tests.rs](crates/dbt-tracing/src/tests/serialize_json_tests.rs)

</details>



This section provides a high-level overview of the observability infrastructure in the dbt Fusion system (dbt-core v2, Rust rewrite). Observability here refers to the structured tracing, event logging, telemetry schema design, and event pipelines that enable rich introspection and monitoring of dbt's execution. We describe the core components and how they relate, with pointers to detailed child pages that handle the technical specifics.

---

## Scope and Purpose

Observability in dbt Fusion is built on structured telemetry: spans, logs, and events with strong typing and schema guarantees, enabling consistent processing and export to multiple backends. This section covers:

- How runtime spans and logs are created and emitted from dbt code.
- The layered architecture that processes and filters telemetry data.
- Formatters, UI layers, and file outputs for viewing and recording logs.
- Telemetry schemas defining structured event attributes.
- Event serialization formats and pipelines for export.

Detailed mechanisms such as tracing layers, terminal UI, telemetry schemas, event serialization, and vortex client integration are covered in the child pages:

- [Tracing Layers and Terminal UI](#7.1)
- [Telemetry Schemas and Vortex Events](#7.2)

---

## Architecture Overview

Observability features build on three main Rust crates:

```mermaid
graph TD
  A["dbt Code (dbt_common)"]
  B["dbt-common::tracing"]
  C["dbt-tracing"]
  D["dbt-telemetry / dbt-telemetry-private"]

  A -->|span emit helpers| B
  B -->|trace config, user-facing layers/middlewares| C
  C -->|core generic telemetry pipeline| D

  subgraph Core Libraries
    C
    D
  end

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#ccf,stroke:#333,stroke-width:1px
  style C fill:#cfc,stroke:#333,stroke-width:1px
  style D fill:#fcf,stroke:#333,stroke-width:1px
```

- **dbt Code (`dbt_common`)** — Uses span and event helpers (`create_info_span`, `create_root_info_span`) to emit structured telemetry events during compilation, execution, and CLI phases.
- **dbt-common::tracing** — Integrates the generic telemetry library with dbt-specific needs. Owns the `FsTraceConfig`, tracing initialization, user-facing formatters, CLI log layering, dbt-specific middlewares, and convenience emit helpers.
- **dbt-tracing** — The core structured telemetry system. Defines `TelemetryDataLayer`, middleware, consumer traits, filtering, metrics, and layered output (JSONL, OTLP, Parquet, pretty print).
- **dbt-telemetry** — Contains concrete dbt/Fusion event and span schemas, code-generated protobufs, JSON and Arrow serialization, and event registries.

This layered arrangement cleanly separates generic telemetry plumbing from dbt-specific logic and event schemas, promoting reusability and clear boundaries.

Sources:  
- `crates/dbt-common/src/tracing/README.md:1-110`  
- `crates/dbt-tracing/README.md:1-90`  

---

## Emitting Spans and Logs from dbt Code

In dbt code, spans and log events are emitted using the structured telemetry helpers exposed by `dbt_common`:

```rust
use dbt_common::{create_info_span, create_root_info_span};
use dbt_telemetry::Invocation;

let root = create_root_info_span(Invocation {
    invocation_id: invocation_id.to_string(),
    parent_span_id: None,
    ..Default::default()
});

let _root_guard = root.enter();

let phase = create_info_span(PhaseExecuted::start_general(phase)).entered();
```

Additionally, common log message helpers are provided for user-facing logs with consistent locations, severity, and error code handling:

```rust
use dbt_common::tracing::dbt_emit::{
    emit_error_log_from_fs_error, emit_info_log_message, emit_warn_log_message,
};

emit_info_log_message("Parsing project");
emit_warn_log_message(code, "Deprecated config");
emit_error_log_from_fs_error(error);
```

These helpers ensure all spans and logs carry strongly-typed event attributes and integrate cleanly into the telemetry pipeline.

Sources:  
- `crates/dbt-common/src/tracing/README.md:110-150`  

---

## Telemetry Data Layer and Middleware

At the heart of the telemetry pipeline is the `TelemetryDataLayer`, the native `tracing_subscriber::Layer` that converts raw tracing spans and events into rich structured telemetry records:

- Generates globally unique span/event IDs.
- Extracts root trace context (e.g., from Invocation spans).
- Auto-injects code locations and attributes.
- Runs middleware pipeline before dispatch to consumers.
- Tracks span state for consistent filtering.

Middleware is used to:

- Downgrade or filter specific categories of logs (e.g., markdown errors).
- Apply warning/error transformations.
- Aggregate invocation-level metrics.
- Mark warning states on node spans.

This chain happens before records reach output consumers.

Middleware order example (from `FsTraceConfig::build_layers`):

1. `TelemetryMarkdownLogFilter` — downgrades markdown errors.
2. `TelemetryParsingErrorFilter` — deduplicates parsing errors.
3. `TelemetryWarnErrorOptionsMiddleware` — apply warn/error rules.
4. `TelemetryNodeWarnOutcome` — mark node spans with outcomes.
5. `TelemetryMetricAggregator` — aggregates final invocation metrics.

Sources:  
- `crates/dbt-common/src/tracing/README.md:20-110`  
- `crates/dbt-tracing/README.md:110-130`  

---

## Output Layers and Formatters

Telemetry consumers produce output from processed records. dbt contains multiple composable consumer layers:

- **Terminal UI Layer (`tui_layer`)**  
  Renders human-readable interactive or non-interactive console output with progress bars and color.

- **File Log Layer (`file_log_layer`)**  
  Writes unstructured `dbt.log` files for plain text logs.

- **JSON Compatibility Layer (`json_compat_layer`)**  
  Produces legacy-compatible JSON logs for backward compatibility.

- **Query Log Layer (`query_log`)**  
  Formats `query_log.sql`-style output from query execution spans.

- **Generic layers from `dbt-tracing`:**  
  JSONL file and stdout output, Parquet output, OTLP export.

The CLI controls these outputs via flags like `--log-format default|text|json|otel` and others for file export paths.

Sources:  
- `crates/dbt-common/src/tracing/README.md:70-90`  
- `crates/dbt-common/src/tracing/layers/mod.rs:1-8`  
- `crates/dbt-common/src/tracing/layers/query_log.rs:1-47`  

---

## Telemetry Schemas and Serialization

dbt telemetry uses rich, strongly typed event schemas defined in the `dbt-telemetry` crates. These schemas provide:

- Concrete typed attributes for spans and logs.
- Schema versioning and backward-compatible changes.
- Generated protobuf types for Rust.
- Arrow schema definitions for columnar serialization.
- JSON serialization/deserialization with full schema validation.

`dbt-tracing` provides generic serialization libraries, registry lookup traits for JSON and Arrow format, and test utilities for validating correct roundtrips.

Example core concepts:

- `AnyTelemetryEvent` — the trait representing a typed typed telemetry event with an event type string.
- `TelemetryRecord` — an envelope for span start, span end, or log records.
- `JsonRegistryLookup` and `ArrowRegistryLookup` traits provide polymorphic deserialization for events.

Sources contain extensive tests for JSON roundtrip, schema enforcement, and error handling of unknown or malformed events.

Sources:  
- `crates/dbt-tracing/src/serialize/traits.rs`  
- `crates/dbt-tracing/src/serialize/json.rs`  
- `crates/dbt-tracing/src/tests/serialize_json_tests.rs`  
- `crates/dbt-telemetry/src/serialize/json.rs`  

---

## How These Components Relate

```mermaid
flowchart TD
  subgraph "dbt Common Layer"
    direction TB
    emit_helpers["Emit helpers\n`create_info_span`,\n`dbt_emit::*`"]
    fs_trace_config["FsTraceConfig\nbuild_layers(),\ninit()"]
    dbt_formatters["User-facing Formatters\n(tui, query_log, json_compat, file_log)"]
    emit_helpers --> fs_trace_config
    fs_trace_config --> dbt_formatters
  end

  subgraph "Generic Tracing Core (dbt-tracing)"
    direction TB
    telemetry_data_layer["TelemetryDataLayer\nimplements tracing::Layer"]
    middleware_pipeline["Middleware Pipeline\nprocesses spans and logs"]
    consumer_layers["Consumer Layers\n(JSONL, Parquet, OTLP, Pretty)"]
    telemetry_data_layer --> middleware_pipeline --> consumer_layers
  end

  subgraph "Telemetry Schemas and Registries (dbt-telemetry)"
    schemas["Typed Event Schemas,\nArrow / JSON / Proto\nRegistries and Lookups"]
  end

  "dbt Common Layer" --> telemetry_data_layer
  telemetry_data_layer --> schemas
```

This diagram illustrates the layering:

- The **dbt Common Layer** adapts and assembles tracing for dbt-specific use cases.
- The **Generic Tracing Core** handles the structured telemetry pipeline with middleware and multiple output layers.
- The **Telemetry Schemas** module defines the data contract of events flowing through the system.

---

## Summary

- dbt Fusion's observability system is a multi-layered telemetry architecture.
- dbt code emits structured spans and logs using typed helpers.
- `dbt-common::tracing` configures tracing with dbt-specific middleware, formatters, and CLI layers.
- `dbt-tracing` provides the generic telemetry data pipeline, middleware traits, and consumers for exporting data.
- Typed telemetry schemas and serialization methods are centralized in `dbt-telemetry`.
- Outputs support rich terminal UI, file logs, JSON compatibility, query logs, and export formats like OTLP and Parquet.

For details on the tracing layers, UI, log formats, and metrics, see [Tracing Layers and Terminal UI](#7.1). For deep dives on schema definitions, Arrow serialization, JSON/proto formats, and vortex event pipelines, see [Telemetry Schemas and Vortex Events](#7.2).

---

# Links to Children

- **7.1. Tracing Layers and Terminal UI**  
  Technical details of CLI layer assembly in `FsTraceConfig::build_layers`, terminal UI (`tui_layer`), file and JSON logs, query_log layer, and dbt metrics.

- **7.2. Telemetry Schemas and Vortex Events**  
  Comprehensive guide on the dbt telemetry event schemas, protobuf code generation, arrow and JSON serialization, and integration with vortex telemetry pipeline.

---

# References

- `crates/dbt-common/src/tracing/README.md:1-177`  
- `crates/dbt-common/src/tracing/layers/mod.rs:1-8`  
- `crates/dbt-common/src/tracing/layers/query_log.rs:1-47`  
- `crates/dbt-tracing/README.md:1-141`  
- `crates/dbt-tracing/src/serialize/json.rs:1-219`  
- `crates/dbt-tracing/src/serialize/traits.rs:1-83`  
- `crates/dbt-tracing/src/tests/serialize_json_tests.rs:1-216`  
- `crates/dbt-telemetry/src/serialize/json.rs:1-200`

---

