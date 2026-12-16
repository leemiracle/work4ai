<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 3 Event Processing · fetched 2026-11-22 -->

# Event Processing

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



## Purpose and scope

Vector’s event-processing layer provides the shared data model and interfaces used to represent logs, metrics, and traces. This parent page outlines how event representation, metadata, VRL, schemas, buffering, acknowledgements, internal telemetry, fanout, and codecs fit into the pipeline. For detailed implementation notes, see the linked child pages. [lib/vector-core/src/event/mod.rs:54-61]()

Sources: [lib/vector-core/src/event/mod.rs:54-61]()

---

## Core Event Types and Data Model

The `Event` enum has three variants: `Log(LogEvent)`, `Metric(Metric)`, and `Trace(TraceEvent)`. A `LogEvent` stores its fields in an `Arc`-wrapped value and provides separate access to `EventMetadata`; a `TraceEvent` wraps a `LogEvent`. The event module also exports shared types such as `Metric`, `MetricKind`, `MetricValue`, `EventFinalizers`, and `BatchNotifier`. [lib/vector-core/src/event/mod.rs:5-25,54-61](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/trace.rs:17-20]()

`EventMetadata` carries processing context alongside event data. Its fields include source and upstream identifiers, an optional schema definition, secrets, finalizers, and other metadata. For details on event variants, metadata, and lifecycle, see [Event Data Model](#3.1). [lib/vector-core/src/event/metadata.rs:62-74,76-113]()

### Code Entities Overview

```mermaid
graph TB
    Event["Event"]
    LogEvent["LogEvent"]
    Metric["Metric"]
    TraceEvent["TraceEvent"]
    EventMetadata["EventMetadata"]
    Inner["Inner"]
    Value["Value"]

    Event --> LogEvent
    Event --> Metric
    Event --> TraceEvent
    LogEvent --> Inner
    Inner --> Value
    LogEvent --> EventMetadata
    TraceEvent --> LogEvent
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/log_event.rs:53-74,157-164](), [lib/vector-core/src/event/trace.rs:17-20](), [lib/vector-core/src/event/metadata.rs:62-74]()

For details on the event variants, metadata, and lifecycle, see [Event Data Model](#3.1).

---

## Buffering and Flow Control

Buffers and flow-control mechanisms regulate how events move between components. Their implementation details—including queue capacity, full-buffer policies, memory and disk buffers, and backpressure—are covered in [Buffering and Flow Control](#3.2).

Sources: [lib/vector-core/src/lib.rs:21-41]()

---

## VRL Integration with Events

`VrlTarget` adapts `Event` values for VRL execution, representing logs, metrics, and traces as VRL targets. It can convert the resulting target back into events; in some cases, a VRL result can expand into multiple events. Metric targets also carry a tag mode, and `VrlTarget::new` precomputes metric values for fields accessed by a program. [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

The `remap` transform configures VRL programs and their error and abort handling, including whether dropped events are rerouted. VRL conditions compile programs and execute them against events through `VrlTarget`. For runtime, error-handling, and tooling details, see [VRL Integration](#3.3). [src/transforms/remap.rs:52-70,113-152](), [src/conditions/vrl.rs:35-82,91-108]()

### VRL to Event Adaptation

```mermaid
graph LR
    Event["Event"]
    VrlTarget["VrlTarget"]
    ProgramInfo["ProgramInfo"]
    TargetEvents["TargetEvents"]

    Event -->|"VrlTarget::new"| VrlTarget
    ProgramInfo -->|"metric field precomputation"| VrlTarget
    VrlTarget -->|"into_events"| TargetEvents
```

Sources: [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

For details on VRL integration, runtime execution, error handling, and related tooling, see [VRL Integration](#3.3).

---

## Schema System and Type Tracking

Schema-related processing connects event shape information with component behavior. `EventMetadata` includes an optional `schema::Definition`, documented as describing event shape and semantic meaning for logs. `VrlTarget` also exposes a schema-adjustment function associated with converting VRL targets back into events. [lib/vector-core/src/event/metadata.rs:104-113](), [lib/vector-core/src/event/vrl_target.rs:153-164]()

For details on `Definition`, `TypeState`, `LogNamespace`, type inference, and schema propagation, see [Schema System](#3.4).

### Schema Associations

```mermaid
graph LR
    LogEvent["LogEvent"]
    EventMetadata["EventMetadata"]
    Definition["schema::Definition"]
    VrlTarget["VrlTarget"]
    IntoEvents["VrlTarget::into_events"]

    LogEvent --> EventMetadata
    EventMetadata --> Definition
    VrlTarget --> IntoEvents
```

Sources: [lib/vector-core/src/event/metadata.rs:98-113](), [lib/vector-core/src/event/vrl_target.rs:153-170]()

---

## Acknowledgements and Event Finalization

The event module exports finalization types including `EventFinalizer`, `EventFinalizers`, `BatchNotifier`, and `BatchStatus`. `Event` implements finalizer extraction and merging by dispatching to the contained log, metric, or trace. For acknowledgement flow and delivery guarantees, see [Acknowledgements and Finalization](#3.5). [lib/vector-core/src/event/mod.rs:5-8,89-106]()

Sources: [lib/vector-core/src/event/mod.rs:5-8,89-106]()

---

## Internal Events and Metrics

Vector Core exposes modules for metrics and related functionality, and the event model includes event-count and tagging interfaces. The internal-events and metrics child page covers how component-boundary telemetry is emitted and exposed. [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:109-117]()

Sources: [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:109-117]()

See [Internal Events and Metrics](#3.6) for details.

---

## Fanout and Event Distribution

Vector Core exposes a `fanout` module as part of its shared library surface. The fanout child page documents event distribution, control messages, and topology changes. [lib/vector-core/src/lib.rs:21-25]()

Sources: [lib/vector-core/src/lib.rs:21-25]()

For details, see [Fanout and Event Distribution](#3.7).

---

## Codecs: Encoding and Decoding

The shared `vector-lib` library re-exports `codecs`, making codec functionality available through that library’s public API. Codec framing, supported formats, and decompression are covered in [Codecs: Encoding and Decoding](#3.8). [lib/vector-lib/src/lib.rs:1-2]()

Sources: [lib/vector-lib/src/lib.rs:1-2]()

---

## Event Processing Path

At a high level, events use the common `Event` representation as they pass through the system. Components can use VRL through `VrlTarget`, while event metadata carries context such as source identifiers and optional schema information. Buffering, acknowledgement, and distribution are separate pipeline concerns documented in their respective child pages. [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/metadata.rs:92-113](), [lib/vector-core/src/event/vrl_target.rs:127-170]()

```mermaid
graph LR
    Source["Source"]
    Event["Event"]
    Buffer["Buffering"]
    Transform["Transform"]
    VrlTarget["VrlTarget"]
    Fanout["Fanout"]
    Sink["Sink"]

    Source --> Event
    Event --> Buffer
    Buffer --> Transform
    Transform --> VrlTarget
    VrlTarget --> Transform
    Transform --> Fanout
    Fanout --> Sink
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:127-170](), [lib/vector-core/src/lib.rs:21-41]()

---

## Summary

Vector’s shared event model represents logs, metrics, and traces through `Event`, with `EventMetadata` carrying associated processing context. VRL adapts events through `VrlTarget`; schemas and finalizers are represented in the event system, while buffering, telemetry, fanout, and codecs have dedicated subsystem coverage. [lib/vector-core/src/event/mod.rs:5-25,54-61,89-106](), [lib/vector-core/src/event/metadata.rs:62-74,92-113](), [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

Sources: [lib/vector-core/src/event/mod.rs:5-25,54-61,89-106](), [lib/vector-core/src/event/metadata.rs:62-74,92-113](), [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

Child pages:

- [Event Data Model](#3.1)
- [Buffering and Flow Control](#3.2)
- [VRL Integration](#3.3)
- [Schema System](#3.4)
- [Acknowledgements and Finalization](#3.5)
- [Internal Events and Metrics](#3.6)
- [Fanout and Event Distribution](#3.7)
- [Codecs: Encoding and Decoding](#3.8)

---

