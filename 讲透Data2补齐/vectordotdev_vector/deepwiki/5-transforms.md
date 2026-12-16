<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 5 Transforms · fetched 2026-11-22 -->

# Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)

</details>



Transforms modify, select, route, or convert events within a Vector topology. This page introduces the transform system and its relationship to event data and VRL; implementation details are covered in the child pages. Vector events can be logs, metrics, or traces. [lib/vector-core/src/event/mod.rs:54-61]()

For details about data ingestion and output, see [Sources](#4) and [Sinks](#6). Sources: [lib/vector-core/src/event/mod.rs:54-61]()

## Transform System Architecture

Transforms are part of Vector’s core component system. The core library exposes a transform module, and its event model includes log, metric, and trace variants. The `remap` transform uses VRL to modify data; other transforms provide specialized processing patterns. [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:54-61](), [src/transforms/remap.rs:52-60]()

### Transform Types and Traits

Transform configuration and execution are connected to the event-processing pipeline. `RemapConfig` is the configuration type for the `remap` transform; the transform module is exported by `vector-core`. For details on individual transform implementations, see [Remap Transform](#5.1) and [Other Transforms](#5.4). [src/transforms/remap.rs:52-60](), [lib/vector-core/src/lib.rs:38-41]()

**Transform configuration and code entities**

```mermaid
graph LR
    Pipeline["Data processing pipeline"] --> TransformModule["vector_core::transform"]
    TransformModule --> RemapConfig["RemapConfig"]
    RemapConfig --> ProgramConfig["source / file / files"]
    ProgramConfig --> VRL["Vector Remap Language"]
    TransformModule --> OtherTypes["Other transform types"]
```

Sources: [lib/vector-core/src/lib.rs:38-41](), [src/transforms/remap.rs:52-86]()

### Event Processing Pipeline

The `Event` enum represents logs, metrics, and traces. For VRL integration, `VrlTarget` adapts these event types to VRL’s target interface, and `into_events` converts the result back into event data. VRL can produce multiple log or trace events when the program assigns an array to the root value. [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-79](), [lib/vector-core/src/event/vrl_target.rs:166-179]()

**Event types and VRL adapter entities**

```mermaid
graph LR
    Event["Event"] --> Log["Event::Log"]
    Event --> Metric["Event::Metric"]
    Event --> Trace["Event::Trace"]
    Log --> VrlTarget["VrlTarget::new"]
    Metric --> VrlTarget
    Trace --> VrlTarget
    VrlTarget --> Runtime["VRL runtime"]
    Runtime --> TargetEvents["VrlTarget::into_events"]
    TargetEvents --> Output["Event output"]
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-79](), [lib/vector-core/src/event/vrl_target.rs:127-151](), [lib/vector-core/src/event/vrl_target.rs:166-179]()

## Built-in Transform Types

### Remap Transform

The `remap` transform applies a configured VRL program to events. Its configuration accepts a program as `source`, `file`, or `files`, and includes options for handling processing errors and aborts, including the optional `dropped` output via `reroute_dropped`. For details, see [Remap Transform](#5.1). [src/transforms/remap.rs:52-86](), [src/transforms/remap.rs:113-152]()

Sources: [src/transforms/remap.rs:52-86](), [src/transforms/remap.rs:113-152]()

### VRL Language

Vector Remap Language (VRL) is used by `remap` to manipulate event data. VRL also appears in event conditions: `VrlConfig` compiles an expression and requires its result type to be boolean. For details, see [VRL Language](#5.2). [src/transforms/remap.rs:52-60](), [src/conditions/vrl.rs:21-31](), [src/conditions/vrl.rs:51-69]()

Sources: [src/transforms/remap.rs:52-60](), [src/conditions/vrl.rs:21-31](), [src/conditions/vrl.rs:51-69]()

### VRL Standard Library

VRL functions are available to transform programs through the VRL integration. The remap implementation imports `MeaningList` from `vector_vrl_functions::set_semantic_meaning`; the library’s function-level behavior is documented on the child page. For details, see [VRL Standard Library](#5.3). [src/transforms/remap.rs:21-21]()

Sources: [src/transforms/remap.rs:21-21]()

### Other Transforms

Vector also provides transforms for filtering, routing, aggregation, deduplication, sampling, rate limiting, metadata enrichment, and conversion between event types. This page keeps those implementations at a high level; for the supported transform list and details, see [Other Transforms](#5.4).

Sources: [lib/vector-core/src/lib.rs:38-41]()

## Conditions System

Conditions evaluate events and are used to make decisions in component processing. The available condition variants include event-type checks, VRL expressions, and Datadog Search queries. VRL conditions compile with enrichment-table and metrics-storage context, and are restricted to boolean results. For details on how conditions are used by individual transforms, see [Other Transforms](#5.4). [src/conditions/mod.rs:24-50](), [src/conditions/mod.rs:99-120](), [src/conditions/vrl.rs:35-69]()

**Condition configuration and implementation entities**

```mermaid
graph LR
    ConditionConfig["ConditionConfig"] --> VrlConfig["VrlConfig"]
    ConditionConfig --> DatadogSearchConfig["DatadogSearchConfig"]
    VrlConfig --> CompileVRL["compile_vrl"]
    CompileVRL --> Program["Program"]
    Program --> Vrl["Vrl::run"]
    Vrl --> Condition["Condition::check"]
```

Sources: [src/conditions/mod.rs:24-50](), [src/conditions/mod.rs:99-139](), [src/conditions/vrl.rs:35-65](), [src/conditions/vrl.rs:85-127]()

## Internal Event Monitoring

The remap implementation imports and emits internal events for mapping errors and aborts. These events provide a way to observe transform processing failures. For details on remap error handling, see [Remap Transform](#5.1). [src/transforms/remap.rs:17-17](), [src/transforms/remap.rs:43-43]()

Sources: [src/transforms/remap.rs:17-17](), [src/transforms/remap.rs:43-43]()

---

