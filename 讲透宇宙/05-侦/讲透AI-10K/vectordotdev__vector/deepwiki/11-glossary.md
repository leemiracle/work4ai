<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/buffer.md](docs/specs/buffer.md)
- [lib/vector-buffers/src/buffer_usage_data.rs](lib/vector-buffers/src/buffer_usage_data.rs)
- [lib/vector-buffers/src/internal_events.rs](lib/vector-buffers/src/internal_events.rs)
- [lib/vector-buffers/src/topology/channel/limited_queue.rs](lib/vector-buffers/src/topology/channel/limited_queue.rs)
- [lib/vector-common/src/internal_event/metric_name.rs](lib/vector-common/src/internal_event/metric_name.rs)
- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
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
- [lib/vector-core/src/source_sender/tests.rs](lib/vector-core/src/source_sender/tests.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/diff.rs](src/config/diff.rs)
- [src/config/enrichment_table.rs](src/config/enrichment_table.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/lib.rs](src/lib.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/sinks/console/config.rs](src/sinks/console/config.rs)
- [src/sinks/console/mod.rs](src/sinks/console/mod.rs)
- [src/sinks/console/sink.rs](src/sinks/console/sink.rs)
- [src/sinks/util/adaptive_concurrency/tests.rs](src/sinks/util/adaptive_concurrency/tests.rs)
- [src/sources/host_metrics/process.rs](src/sources/host_metrics/process.rs)
- [src/test_util/components.rs](src/test_util/components.rs)
- [src/test_util/mod.rs](src/test_util/mod.rs)
- [src/topology/builder.rs](src/topology/builder.rs)
- [src/topology/controller.rs](src/topology/controller.rs)
- [src/topology/mod.rs](src/topology/mod.rs)
- [src/topology/running.rs](src/topology/running.rs)
- [src/topology/test/doesnt_reload.rs](src/topology/test/doesnt_reload.rs)
- [src/topology/test/mod.rs](src/topology/test/mod.rs)
- [src/topology/test/reload.rs](src/topology/test/reload.rs)
- [src/topology/test/source_finished.rs](src/topology/test/source_finished.rs)
- [src/topology/test/transient_state.rs](src/topology/test/transient_state.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)
- [website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md](website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md)
- [website/cue/reference/components.cue](website/cue/reference/components.cue)
- [website/cue/reference/components/sinks.cue](website/cue/reference/components/sinks.cue)
- [website/cue/reference/components/sinks/console.cue](website/cue/reference/components/sinks/console.cue)
- [website/cue/reference/components/sources.cue](website/cue/reference/components/sources.cue)
- [website/cue/reference/components/sources/internal_metrics.cue](website/cue/reference/components/sources/internal_metrics.cue)
- [website/cue/reference/components/transforms.cue](website/cue/reference/components/transforms.cue)

</details>



This glossary defines Vector-specific terms and code entities to help onboarding engineers connect project terminology to its implementation. It focuses on the event model, configuration and topology, VRL, and selected operational concepts represented in the provided code excerpts. [src/lib.rs:18-19]()

Sources: [src/lib.rs:18-19]()

## Core Concepts

### Event

An event is a unit of observability data processed by Vector. The available event variants are `Log`, `Metric`, and `Trace`; their shared `Event` definition is in the event module. [lib/vector-core/src/event/mod.rs:1-100]()

`LogEvent` stores its fields in an `Arc<Inner>` and keeps `EventMetadata` separately. Its mutable accessor uses `Arc::make_mut` and invalidates cached size estimates before returning mutable fields. [lib/vector-core/src/event/log_event.rs:53-74]()[lib/vector-core/src/event/log_event.rs:157-164]()[lib/vector-core/src/event/log_event.rs:186-204]()

Sources: [lib/vector-core/src/event/mod.rs:1-100](), [lib/vector-core/src/event/log_event.rs:53-74](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/log_event.rs:186-204]()

### Topology

A topology is the runtime arrangement of configured components and the tasks and channels that connect them. `RunningTopology` stores component inputs, outputs, source and component task handles, configuration, and shutdown-related state. [src/topology/running.rs:63-87]()

The topology builder’s internal `Builder` maintains maps for outputs, tasks, buffers, inputs, and healthchecks while assembling topology pieces. [src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:131-145](), [src/topology/running.rs:63-87]()

### Component

A component is a configured part of a Vector pipeline. `Config` stores source, transform, and sink definitions in separate collections, alongside enrichment-table definitions. [src/config/mod.rs:154-168]()

The configuration module re-exports the `SourceConfig`, `TransformConfig`, and `SinkConfig` interfaces, as well as their corresponding outer configuration types. [src/config/mod.rs:67-72]()

Sources: [src/config/mod.rs:154-168](), [src/config/mod.rs:67-72]()

### VRL (Vector Remap Language)

VRL is Vector’s transformation language. `RemapConfig` accepts a program as a string or one or more file paths, and its documentation describes executing that program for each event. [src/transforms/remap.rs:52-86]()

`VrlTarget` adapts `Event` variants to VRL-compatible targets. `VrlTarget::new` converts logs and traces into values with metadata, and prepares a metric value using program information and the configured metric tag mode. [lib/vector-core/src/event/vrl_target.rs:60-73]()[lib/vector-core/src/event/vrl_target.rs:127-151]()

Sources: [src/transforms/remap.rs:52-86](), [lib/vector-core/src/event/vrl_target.rs:60-73](), [lib/vector-core/src/event/vrl_target.rs:127-151]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Ack** | Short for acknowledgement. Sink configuration describes acknowledgements as a way for connected sources that support end-to-end acknowledgement to wait for sink delivery before acknowledging receipt upstream. | [website/cue/reference/components/sinks.cue:38-53]() |
| **CoW** | Copy-on-Write. `LogEvent` stores its inner fields in `Arc<Inner>` and obtains a mutable copy through `Arc::make_mut` when mutable access is requested. | [lib/vector-core/src/event/log_event.rs:157-164]()[lib/vector-core/src/event/log_event.rs:190-195]() |
| **Backpressure** | Flow control that limits buffering. The topology builder documents `READY_ARRAY_CAPACITY` as the capacity used by concurrent transform runners before applying backpressure. | [src/topology/builder.rs:86-88]()[src/topology/builder.rs:106-113]() |
| **Finalizer** | Event-completion and acknowledgement-related types are imported into `LogEvent` from the event module, including `EventFinalizers`, `Finalizable`, and `EventFinalizer`. | [lib/vector-core/src/event/log_event.rs:28-33]() |
| **SMP** | The supplied excerpts do not define this abbreviation. Avoid inferring its expansion from the glossary’s earlier wording; consult the relevant benchmark or CI documentation before using it. | — |

Sources: [website/cue/reference/components/sinks.cue:38-53](), [lib/vector-core/src/event/log_event.rs:28-33](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/log_event.rs:190-195](), [src/topology/builder.rs:86-88](), [src/topology/builder.rs:106-113]()

---

## System Architecture Mapping

The following diagrams connect pipeline concepts to code entities visible in the provided excerpts.

### Data Flow: From Source to Sink

This diagram maps the pipeline’s natural-language stages to configuration and topology entities. The excerpts show the builder’s component input, output, buffer, and task collections; they do not show the complete runtime send/receive sequence. [src/topology/builder.rs:131-145]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["Source data"]
        B["Transform processing"]
        C["Buffering"]
        D["Sink delivery"]
    end

    subgraph "CodeEntitySpace"
        S["SourceSender"]
        I["Builder.inputs"]
        T["Task"]
        BUF["Builder.buffers"]
        O["Builder.outputs"]
        SK["SinkOuter"]
    end

    A --> S
    S --> I
    I --> T
    T --> BUF
    BUF --> O
    O --> SK
    SK --> D
```

Sources: [src/topology/builder.rs:131-145](), [src/topology/builder.rs:53-70]()

### Application Lifecycle Mapping

`ApplicationConfig::from_config` starts an initial validated `RunningTopology`. `RunningTopology` stores the configuration and task-related state; the builder maintains the collections used while assembling topology pieces. [src/app.rs:102-125]()[src/topology/running.rs:63-87]()[src/topology/builder.rs:131-145]()

```mermaid
graph LR
    subgraph "ConfigurationInputs"
        CFG["Config"]
        DIFF["ConfigDiff"]
    end

    subgraph "InternalOrchestrator"
        APP["ApplicationConfig::from_config"]
        BUILD["TopologyPiecesBuilder"]
        TASK["Task"]
        RT["RunningTopology"]
    end

    CFG --> APP
    APP --> RT
    CFG --> BUILD
    DIFF --> BUILD
    BUILD --> TASK
    BUILD --> RT
    RT --> TASK
```

Sources: [src/app.rs:102-125](), [src/topology/builder.rs:131-145](), [src/topology/running.rs:63-87]()

---

## Internal Libraries (Workspace Members)

The main crate re-exports `vector_lib::codecs` and exposes modules including `config`, `components`, `topology`, `transforms`, `sources`, and `sinks`. These are module paths in the main crate; this table does not assert workspace membership for crates whose manifests were not included in the supplied excerpts. [src/lib.rs:33-35]()[src/lib.rs:44-110]()

| Crate or module | Role shown by the provided excerpts | Code Pointer |
| :--- | :--- | :--- |
| `vector-core` | Supplies event types and configuration types re-exported by the main crate. | [src/lib.rs:117-119]() |
| `vector-lib` | Re-exported as `vector_lib` throughout the supplied code; the main crate re-exports its `codecs` module. | [src/lib.rs:33-35]() |
| `vector_lib::codecs` | Codec API re-exported for convenience by the main crate. | [src/lib.rs:33-35]() |
| `config` | Main-crate module containing configuration APIs and component configuration types. | [src/lib.rs:46-49]()[src/config/mod.rs:53-73]() |
| `topology` | Main-crate module for topology orchestration. | [src/lib.rs:106-110]() |
| `transforms` | Main-crate module for transforms. | [src/lib.rs:106-110]() |

Sources: [src/lib.rs:33-35](), [src/lib.rs:44-110](), [src/lib.rs:117-119](), [src/config/mod.rs:53-73]()

## Domain Concepts

### Fingerprinting

A fingerprinting definition or implementation is not present in the supplied excerpts. The earlier description relating fingerprinting to file checkpoints is therefore not asserted here.

Sources: —

### Adaptive Concurrency

The internal-metrics component specification lists metrics for adaptive concurrency, including averaged round-trip time, in-flight requests, and the selected concurrency limit. These metric definitions describe observable quantities; the supplied excerpts do not show the adaptive-concurrency implementation. [website/cue/reference/components/sources/internal_metrics.cue:168-184]()

Sources: [website/cue/reference/components/sources/internal_metrics.cue:168-184]()

### Fanout

The topology builder imports `Fanout` and `ControlMessage` from the topology fanout module and stores output control channels in its `outputs` map. The provided excerpt identifies these entities but does not show their distribution algorithm. [src/topology/builder.rs:53-57]()[src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:53-57](), [src/topology/builder.rs:131-145]()

### Enrichment Tables

The configuration model stores enrichment-table definitions in `Config.enrichment_tables`. The topology builder references a process-global `TableRegistry` and an asynchronous lock intended to prevent topology builds and enrichment-table reloads from interleaving registry loading operations. [src/config/mod.rs:154-168]()[src/topology/builder.rs:73-77]()

Sources: [src/config/mod.rs:154-168](), [src/topology/builder.rs:73-77]()

### Internal Events & Metrics

`internal_metrics` exposes Vector’s own internal metrics so they can be collected, processed, and routed like other metrics. Its component specification includes lifecycle counters such as `started_total`, `stopped_total`, `quit_total`, and `reloaded_total`. [website/cue/reference/components/sources/internal_metrics.cue:3-9]()[website/cue/reference/components/sources/internal_metrics.cue:141-163]()

The topology builder names `internal_logs` and `internal_metrics` as internal sources. [src/topology/builder.rs:123-130]()

Sources: [website/cue/reference/components/sources/internal_metrics.cue:3-9](), [website/cue/reference/components/sources/internal_metrics.cue:141-163](), [src/topology/builder.rs:123-130]()