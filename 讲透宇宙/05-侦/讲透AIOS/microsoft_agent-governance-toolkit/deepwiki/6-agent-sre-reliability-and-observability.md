<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 6 Agent SRE: Reliability and Observability · fetched 2026-11-16 -->

# Agent SRE: Reliability and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py)
- [agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py](agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py](agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py](agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py)
- [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py](agent-governance-python/agent-mesh/src/agentmesh/telemetry.py)
- [agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py](agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py)
- [agent-governance-python/agent-mesh/tests/test_otel_tracing.py](agent-governance-python/agent-mesh/tests/test_otel_tracing.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py](agent-governance-python/agent-runtime/src/agent_runtime/__init__.py)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [agent-governance-python/agent-sre/src/agent_sre/__init__.py](agent-governance-python/agent-sre/src/agent_sre/__init__.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py](agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py](agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py)
- [agent-governance-python/agent-sre/tests/test_tracing.py](agent-governance-python/agent-sre/tests/test_tracing.py)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)

</details>



Agent SRE is the reliability engineering layer of the Agent Governance Toolkit, designed to bring the discipline of Site Reliability Engineering (SRE) to the unique challenges of AI agent workloads. It applies proven SRE principles such as Service Level Objectives (SLOs), error budgets, chaos testing, progressive delivery, cost guardrails, and observability integrations to ensure AI agents operate reliably and transparently in production environments [agent-governance-python/agent-sre/README.md:3-7]().

This package addresses critical operational risks in AI systems, including cascading failures (ASI08), uncontrolled costs (ASI07), and lack of observability (ASI09), by providing primitives to define, measure, and enforce reliability targets [agent-governance-python/agent-sre/README.md:68-77](). It integrates deeply with core components such as Agent OS for governance enforcement, AgentMesh for identity and trust insights, and the Agent Hypervisor for runtime session management [agent-governance-python/agent-sre/docs/integration-guide.md:3-56]().

---

## Agent SRE Architecture and Code Entities

The architecture of Agent SRE encompasses multiple engines and integrations that work together to deliver reliability and observability across AI agents. The package is designed with an independence rule: core logic depends only on standard-library and widely-adopted infrastructure dependencies like `pydantic` and `pyyaml`, while vendor-specific observability platforms are handled via optional dependencies [agent-governance-python/agent-sre/README.md:48-56]().

### Agent SRE Component Map

```mermaid
graph TD
    subgraph "Agent SRE Engine [agent_sre]"
        SLO_C["SLO (class) [agent_sre/src/agent_sre/__init__.py]"] -->|"manages"| EB_T["ErrorBudget (class) [agent_sre/src/agent_sre/__init__.py]"]
        SLO_C -->|"aggregates"| SLI_I["SLI Indicators (TaskSuccessRate, PolicyCompliance, CostPerTask)"]
        SLO_T["load_slo_template (function)"] -->|"loads YAML"| SLO_C
        CG["CostGuard (class)"] -->|"enforces"| BUDGET["per_agent_daily_limit"]
    end

    subgraph "Persistence [agent_sre.slo.persistence]"
        MS["MeasurementStore (ABC)"]
        IMS["InMemoryMeasurementStore (class)"]
        SQS["SQLiteMeasurementStore (class)"]
        MS --- IMS
        MS --- SQS
    end

    subgraph "Delivery & Chaos [agent_sre]"
        CR["CanaryRollout (class)"] -->|"monitors"| RC["RollbackCondition (class)"]
        CE["ChaosExperiment (class)"] -->|"injects"| FT["Fault (class)"]
    end

    subgraph "Observability Sinks [agent_sre.integrations]"
        OTEL["OTelExporter [agent_sre/src/agent_sre/tracing/exporters.py]"]
        SENTRY["SentryExporter [agent_sre/src/agent_sre/integrations/sentry.py]"]
        LF["LangfuseExporter"]
    end

    SLO_C -.-> OTEL
    SLO_C -.-> SENTRY
    CR -.-> SLO_C
    CE -.-> SLO_C
    SLI_I --> MS
```

Sources:
[agent-governance-python/agent-sre/README.md:85-130](),
[agent-governance-python/agent-sre/docs/integration-guide.md:63-98](),
[agent-governance-python/agent-sre/src/agent_sre/__init__.py:1-20]()

---

## SLO Engine and Error Budgets

Agent SRE’s SLO engine enables precise definitions of reliability objectives by combining multiple Service Level Indicators (SLIs). Common indicators include `TaskSuccessRate`, `PolicyCompliance`, `HallucinationRate`, and `CostPerTask` [agent-governance-python/agent-sre/README.md:141-150](). These indicators feed into an `ErrorBudget` object that tracks allowable error tolerance over sliding windows [agent-governance-python/agent-sre/docs/integration-guide.md:141-149]().

To ensure measurements survive agent restarts, the toolkit provides a `MeasurementStore` abstraction. While `InMemoryMeasurementStore` is the default, production environments can use the `SQLiteMeasurementStore` for durable SLI tracking.

For detailed specification and usage, see [SLO Engine and Error Budgets](#6.1).

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:7-34](),
[agent-governance-python/agent-sre/README.md:144-150]()

---

## Chaos Engineering and Fault Injection

To validate system resilience, Agent SRE incorporates a chaos framework designed to inject controlled faults into AI agent workflows. This allows teams to verify that their `Saga` compensation logic and circuit breakers function correctly under stress [agent-governance-python/agent-sre/README.md:77, 95]().

The chaos framework supports various fault modes:
- **Tool Timeouts**: Induces delays in specific tool calls to test agent patience and retry logic.
- **LLM Latency**: Simulates degradation in LLM provider response times to validate timeout handling.
- **Fault Injection**: Simulates tool failures to ensure the `SagaOrchestrator` correctly triggers `undo_api` calls.

For comprehensive coverage, see [Chaos Engineering and Fault Injection](#6.2).

Sources:
[agent-governance-python/agent-sre/README.md:95, 120-121]()

---

## Observability and Integrations

Agent SRE consolidates observability by collecting telemetry signals from across the toolkit ecosystem. It supports over 13 observability platforms as optional dependencies, including native OTLP export [agent-governance-python/agent-sre/README.md:49-50]().

The toolkit provides a centralized `bootstrap_otel()` function in `agentmesh.telemetry` to configure `TracerProvider` and `MeterProvider` for all components [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-41](). This bootstrap process reads configuration from standard environment variables like `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_SERVICE_NAME` [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:47-48]().

Key exporters include:
- `OTelExporter`: Native OpenTelemetry support for exporting agent-level traces with specific attributes like `agent.did`, `agent.trust_score`, and `policy.result` [agent-governance-python/agent-sre/docs/integration-guide.md:63-69]().
- `SentryExporter`: Captures incidents, exceptions, and SLO breaches. It supports both "Live mode" via a DSN and "Offline mode" for testing where events are stored in the `events` property [agent-governance-python/agent-sre/docs/integration-guide.md:73-133]().
- **Prometheus**: Exposed via a `/metrics` endpoint in the base server app, providing metrics like `agt_uptime_seconds` [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:47-66]().

### Telemetry Data Flow

```mermaid
graph LR
    subgraph "Agents & Kernel [agent_os]"
        KRN["StatelessKernel (Policy Events)"]
        MSH["AgentMesh (IATP Handshakes)"]
    end

    subgraph "Agent SRE [agent_sre]"
        TC["TraceCapture [agent_sre/docs/integration-guide.md:10]"]
        SLO["SLO Engine [agent_sre/src/agent_sre/__init__.py]"]
        BOOT["bootstrap_otel [agent_mesh/src/agentmesh/telemetry.py]"]
    end

    subgraph "Sinks [agent_sre.integrations]"
        OTEL["OTelExporter [agent_sre/src/agent_sre/tracing/exporters.py]"]
        SENTRY["SentryExporter [agent_sre/src/agent_sre/integrations/sentry.py]"]
        PROM["Prometheus /metrics [agent_mesh/src/agentmesh/server/__init__.py]"]
    end

    KRN --> TC
    MSH --> TC
    TC --> SLO
    SLO --> OTEL
    SLO --> SENTRY
    BOOT --> OTEL
    OTEL --> PROM
```

For implementation details and available integrations, see [Observability: OpenTelemetry, Prometheus, and Integrations](#6.3).

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:58-160](),
[agent-governance-python/agent-sre/README.md:102-108](),
[agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-132](),
[agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:47-85]()

---

## Summary and Next Steps

Agent SRE provides a comprehensive package for improving AI agent reliability through:
- **SLOs and Error Budgets**: Defining what "reliable" means and tracking budget consumption [agent-governance-python/agent-sre/README.md:144-150]().
- **Cost Guardrails**: Limiting per-task and organizational spending to prevent runaway costs [agent-governance-python/agent-sre/README.md:75, 98]().
- **Chaos Testing**: Proactively identifying weaknesses in agent workflows [agent-governance-python/agent-sre/README.md:77]().
- **Unified Observability**: Integrating agent-specific signals into standard APM tools via OpenTelemetry and native exporters [agent-governance-python/agent-sre/docs/integration-guide.md:63-69](), [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-41]().

| Topic | Link |
|-------|------|
| SLO Engine and Error Budgets | [SLO Engine and Error Budgets](#6.1) |
| Chaos Engineering and Fault Injection | [Chaos Engineering and Fault Injection](#6.2) |
| Observability: OpenTelemetry, Prometheus, and Integrations | [Observability: OpenTelemetry, Prometheus, and Integrations](#6.3) |

Sources:
[agent-governance-python/agent-sre/README.md:60-77](),
[agent-governance-python/agent-sre/docs/integration-guide.md:1-5]()

---

