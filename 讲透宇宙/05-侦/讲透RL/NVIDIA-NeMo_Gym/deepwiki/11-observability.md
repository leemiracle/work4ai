<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 11 Observability · fetched 2026-12-07 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/versions/latest/pages/observability/configuration.mdx](fern/versions/latest/pages/observability/configuration.mdx)
- [fern/versions/latest/pages/observability/distributed-tracing.mdx](fern/versions/latest/pages/observability/distributed-tracing.mdx)
- [fern/versions/latest/pages/observability/extending.mdx](fern/versions/latest/pages/observability/extending.mdx)
- [fern/versions/latest/pages/observability/index.mdx](fern/versions/latest/pages/observability/index.mdx)
- [fern/versions/latest/pages/observability/metrics.mdx](fern/versions/latest/pages/observability/metrics.mdx)
- [fern/versions/latest/pages/observability/span-groups.mdx](fern/versions/latest/pages/observability/span-groups.mdx)
- [nemo_gym/telemetry/README.md](nemo_gym/telemetry/README.md)
- [nemo_gym/telemetry/_fallbacks.py](nemo_gym/telemetry/_fallbacks.py)
- [nemo_gym/telemetry/config.py](nemo_gym/telemetry/config.py)
- [nemo_gym/telemetry/connection_pool.py](nemo_gym/telemetry/connection_pool.py)
- [nemo_gym/telemetry/endpoints.py](nemo_gym/telemetry/endpoints.py)
- [nemo_gym/telemetry/gym_metrics.py](nemo_gym/telemetry/gym_metrics.py)
- [nemo_gym/telemetry/memory.py](nemo_gym/telemetry/memory.py)
- [nemo_gym/telemetry/setup.py](nemo_gym/telemetry/setup.py)
- [nemo_gym/telemetry/span_groups.py](nemo_gym/telemetry/span_groups.py)
- [nemo_gym/telemetry/spans.py](nemo_gym/telemetry/spans.py)
- [tests/unit_tests/telemetry/test_call_sites.py](tests/unit_tests/telemetry/test_call_sites.py)
- [tests/unit_tests/telemetry/test_config.py](tests/unit_tests/telemetry/test_config.py)
- [tests/unit_tests/telemetry/test_connection_pool.py](tests/unit_tests/telemetry/test_connection_pool.py)
- [tests/unit_tests/telemetry/test_endpoints.py](tests/unit_tests/telemetry/test_endpoints.py)
- [tests/unit_tests/telemetry/test_fallbacks.py](tests/unit_tests/telemetry/test_fallbacks.py)
- [tests/unit_tests/telemetry/test_memory.py](tests/unit_tests/telemetry/test_memory.py)
- [tests/unit_tests/telemetry/test_propagation.py](tests/unit_tests/telemetry/test_propagation.py)
- [tests/unit_tests/telemetry/test_rollout_outcomes.py](tests/unit_tests/telemetry/test_rollout_outcomes.py)
- [tests/unit_tests/telemetry/test_rollout_reward.py](tests/unit_tests/telemetry/test_rollout_reward.py)
- [tests/unit_tests/telemetry/test_setup.py](tests/unit_tests/telemetry/test_setup.py)
- [tests/unit_tests/telemetry/test_span_groups.py](tests/unit_tests/telemetry/test_span_groups.py)
- [tests/unit_tests/telemetry/test_spans.py](tests/unit_tests/telemetry/test_spans.py)

</details>



NeMo Gym provides an integrated observability and artifact export architecture spanning process-global telemetry, distributed tracing, performance metrics, and standardized rollout artifact packaging. The subsystem is housed primarily under `nemo_gym/telemetry` and `nemo_gym/artifacts`, designed to operate with zero overhead when disabled via lazy imports and conditional fallbacks.

For full technical depth, see the child pages:
- [Telemetry, Metrics and Tracing](#11.1)
- [Artifacts, Evidence and Exporters](#11.2)

---

## Telemetry, Metrics and Tracing Architecture

Because NeMo Gym executes runs as a constellation of independent FastAPI subprocesses (resources server, model server, agent server) spawned by a CLI supervisor via `Popen`, telemetry must cross process boundaries without shared memory [fern/versions/latest/pages/observability/distributed-tracing.mdx:11-18](), [nemo_gym/telemetry/setup.py:15-23](). 

The configuration system handles this by translating the `telemetry:` block from YAML configuration via `configure_telemetry_env()` into process-inherited `NEMO_GYM_OTEL_*` environment variables before any server subprocess spawns [nemo_gym/telemetry/config.py:32-132](), [nemo_gym/telemetry/setup.py:24-33](). Each subprocess invokes `init_telemetry()` on startup to bootstrap OpenTelemetry providers using the `nemo-lens` library [nemo_gym/telemetry/setup.py:32-37]().

```mermaid
graph TD
    Title["Telemetry Initialization and Process Propagation Pipeline"]
    subclass1[ConfigParser] -->|"extracts TelemetryConfig"| Sub2[configure_telemetry_env]
    Sub2 -->|"populates os.environ"| Sub3[ProcessSpawn]
    Sub3 -->|"inherits environment"| Sub4[SimpleServerRunWebserver]
    Sub4 -->|"invokes init_telemetry"| Sub5[TelemetryHandle]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [nemo_gym/telemetry/config.py:32-132](), [nemo_gym/telemetry/setup.py:15-42]()*

Distributed tracing relies on W3C Trace Context propagation. Outbound requests through `nemo_gym.client.http_client.request()` inject a `traceparent` header, which is automatically captured by FastAPI auto-instrumentation on the receiving server, establishing a continuous parent-child span hierarchy across process boundaries [fern/versions/latest/pages/observability/distributed-tracing.mdx:24-52]().

For detailed coverage of span groups, process memory observers, and event-loop lag diagnostics, see [Telemetry, Metrics and Tracing](#11.1).

*Sources: [fern/versions/latest/pages/observability/distributed-tracing.mdx:6-65](), [nemo_gym/telemetry/setup.py:15-42]()*

---

## Artifacts, Evidence and Exporters

Beyond real-time telemetry and traces, NeMo Gym compiles rollout runs into persistent evidence files, live export receipts, and structured training records. The export layer (`nemo_gym/artifacts`) maps raw interaction trajectories into standardized external schemas.

```mermaid
graph TD
    Title["Rollout Artifact Export Pipeline"]
    Node1[TaskRunnerRollout] -->|"generates trajectory"| Node2[RolloutCollectionHelper]
    Node2 -->|"packages evidence"| Node3[BaseExporter]
    Node3 -->|"transforms format"| Node4[ATIFExporter]
    Node3 -->|"logs metrics"| Node5[MLflowExporter]
    Node4 -->|"writes files"| Node6[RolloutEvidenceFiles]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [fern/versions/latest/pages/observability/index.mdx:1-10]()*

Exporters translate raw step observations, model call captures, and reward verifications into interoperable structures. For authoring custom exporters and integrating with experiment trackers like MLflow or ATIF, see [Artifacts, Evidence and Exporters](#11.2).

*Sources: [fern/versions/latest/pages/observability/index.mdx:1-10]()*

---

