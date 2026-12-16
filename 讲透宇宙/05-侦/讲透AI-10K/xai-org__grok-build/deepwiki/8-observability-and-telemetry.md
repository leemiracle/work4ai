<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 8 Observability and Telemetry · fetched 2026-11-19 -->

# 8. Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)

</details>



The Grok Build system implements a multi-tiered observability stack designed to support both internal product telemetry and enterprise external monitoring requirements. This stack provides comprehensive visibility into system behavior, aids debugging and performance optimization, and enforces privacy and resilience policies in telemetry collection and export.

This page provides a high-level overview of Grok’s telemetry architecture, which is composed of three main parts:

- **Internal Telemetry**: A unified event logging and tracing system for product analytics, debugging, and diagnostics.
- **External OTLP Telemetry**: An enterprise-focused pipeline that exports filtered telemetry data to OpenTelemetry-compatible collectors, respecting content privacy and redaction policies.
- **Circuit Breaker Pattern**: A resilience mechanism that guards remote RPC calls against cascading failures by managing call state and error thresholds.

For detailed technical coverage of each component, see the corresponding child pages linked below.

---

### System Overview

This diagram maps major telemetry sources and processing components, bridging natural language system names with their key code entities:

```mermaid
graph TD
    %% Event Sources in Code Entity Space
    subgraph "EventSources (Code Space)"
      TE["TelemetryEvent (events.rs)"]
      SL["SamplingLog (xai-grok-sampler)"]
      WJ["WorkflowJournal (xai-workflow)"]
      SR["StartupRecord (startup.rs)"]
    end

    %% Telemetry Processing Layer (Code Space)
    subgraph "TelemetryProcessing (Code Space)"
      TE --> |"log_event()"| UL["LogWriter (unified_log.rs)"]
      TE --> |"external_record()"| ET["ExternalTelemetry Singleton"]
      SL --> DL["Debug Routing Layer (debug_log.rs)"]
      SR --> UL
    end

    %% Sinks (Physical Space)
    subgraph "Sinks (Physical Space)"
      UL --> ULOG["unified.jsonl (~/.grok/logs)"]
      ET --> OTLP["Enterprise OTLP Endpoint"]
      DL --> DLOG["Debug Logs (~/.grok/debug/session_id.txt)"]
    end

    %% Privacy Controls
    ET -.-> |"ContentGates check"| ET
```

This visualization illustrates how telemetry events flow from origin through internal processing and to persistent storage or external export, while respecting privacy controls.

**Sources:**
[crates/codegen/xai-grok-telemetry/src/events.rs:17-27]()
[crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]()
[crates/codegen/xai-grok-telemetry/src/debug_log.rs:1-10]()

---

### 8.1 Internal Telemetry and Logging

Internal telemetry is orchestrated by the `xai-grok-telemetry` crate, which defines a rich set of strongly-typed events conforming to the `TelemetryEvent` trait. This trait mandates event naming and optionally supports conversion to external wire formats [crates/codegen/xai-grok-telemetry/src/events.rs:17-27]().

Key features:

- **Unified Log**: Captures comprehensive events from system areas including shell interaction, TUI pager, and desktop components, storing them as structured JSONL files (`~/.grok/logs/unified.jsonl`). Process and thread identifiers enable distributed trace reconstruction [crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]().
- **Debug Firehose**: Controlled by the environment variable `GROK_DEBUG_LOG`, this subsystem records verbose runtime event streams in a non-blocking fashion to per-session log files under `~/.grok/debug`, aiding fine-grained troubleshooting [crates/codegen/xai-grok-telemetry/src/debug_log.rs:4-7]().
- **Tracing Stack**: Implements high-performance distributed tracing using the `fastrace` crate integrated with OpenTelemetry Rust SDK. It spans asynchronous workflows across agents, samplers, and workspace layers for detailed performance insights.

For a full description of event types, log formats, and trace usage, see the dedicated page [Internal Telemetry and Logging](#8.1).

**Sources:**
[crates/codegen/xai-grok-telemetry/src/events.rs:17-27]()
[crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]()
[crates/codegen/xai-grok-telemetry/src/debug_log.rs:1-10]()

---

### 8.2 External OTLP Telemetry

Grok offers an enterprise-grade telemetry export pipeline compliant with OpenTelemetry Protocol (OTLP). This pipeline carefully enforces data privacy and content redaction based on configurable gates and allowlists [crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]().

Highlights include:

- **Pinned Allowlists**: Only a strict set of attribute keys are permitted for export to prevent leakage of sensitive or user-generated content. Authorized keys include `session.id`, `turn_number`, and `model`; disallowed keys notably include any filesystem paths [crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-182]().
- **ContentGates Privacy Controls**: The `ContentGates` struct configures which categories of content may flow out, e.g., whether user prompts, tool outputs, or assistant responses are exported [crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]().
- **Metric Export Constraints**: Allowed metric labels exclude high-cardinality attributes like prompt IDs to avoid backend overload. These controls are applied through `METRIC_ALLOWED_ATTR_KEYS` [crates/codegen/xai-grok-telemetry/src/external/tests.rs:186-216]().

The class diagram links event traits to their external record representations involved in export:

```mermaid
classDiagram
    class TelemetryEvent {
      <<trait>>
      +const NAME: &'static str
      +external_record() Option~ExternalRecord~
    }
    class ExternalRecord {
      +event_name: String
      +attributes: Vec~AttrValue~
    }
    class ContentGates {
      +log_user_prompts: bool
      +log_tool_details: bool
      +log_assistant_responses: bool
      +log_tool_content: bool
    }
    class ExternalTelemetry {
      <<singleton>>
      +record(event: TelemetryEvent)
      -gates: ContentGates
    }

    TelemetryEvent ..> ExternalRecord : "maps to"
    ExternalTelemetry --> ContentGates : "consults"
```

Please refer to [External OTLP Telemetry](#8.2) for in-depth explanations of the schema, privacy rules, and export configuration.

**Sources:**
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]()
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-182]()
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:186-216]()

---

### 8.3 Circuit Breaker

To enhance robustness of external RPC interactions, the `xai-circuit-breaker` crate implements the classic circuit breaker pattern to prevent cascading failures and improve recovery behavior.

Important aspects:

- **State Machine**: The `CircuitBreaker` maintains states `Closed`, `Open`, and `HalfOpen` with logic for transitioning between them based on error rates and timeouts [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:12-23]().
- **Threshold Tripping**: If error rates exceed an `error_rate_threshold` within a configured `window_duration`, the breaker trips to `Open` to block calls temporarily [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:27-35]().
- **Recovery Probing**: After the `open_duration` elapses, the breaker enters `HalfOpen` state permitting limited trial calls. A successful trial transitions the breaker back to `Closed` [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:64-77]().

| Feature            | Description                                 | Code Reference                           |
|--------------------|---------------------------------------------|----------------------------------------|
| **State Transitions** | Closed <-> Open <-> HalfOpen state model   | [state_machine.rs:12-23]()              |
| **Error Thresholds**    | Configurable sliding window error rate     | [state_machine.rs:27-35]()              |
| **Recovery Logic**      | Trial calls in HalfOpen state for reset     | [state_machine.rs:64-77]()              |

For comprehensive usage guidance, test coverage, and integration details, see [Circuit Breaker](#8.3).

**Sources:**
[crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:12-35]()
[crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:64-77]()

---

### Related Pages

- **[Internal Telemetry and Logging](#8.1)** — In-depth coverage of telemetry event types, unified and debug logs, and tracing instrumentation.
- **[External OTLP Telemetry](#8.2)** — Enterprise external telemetry export pipeline, content gate enforcement, and event schema.
- **[Circuit Breaker](#8.3)** — Circuit breaker state machine, configuration presets, and protection of remote RPC calls.

Also see:

- **[Core Architecture](#2)** — Session and agent layer spans related to telemetry context propagation.
- **[LLM Sampling Layer](#2.4)** — Instrumentation of inference requests, retry behavior, and sampling metrics.
- **[TUI Pager (`xai-grok-pager`)](#3)** — Front-end event telemetry and slash command instrumentation.

---

**Sources Summary:**

- Internal telemetry events and logging system: `xai-grok-telemetry` crate [`src/events.rs`, `src/unified_log.rs`, `src/debug_log.rs`]
- External telemetry export, content gate rules, and OTLP export: `xai-grok-telemetry/src/external/tests.rs`
- Circuit breaker pattern implementation and tests: `xai-circuit-breaker/src/breaker_tests/state_machine.rs`

---

