<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 7 Observability · fetched 2026-11-13 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [app/utils/observability/config.py](app/utils/observability/config.py)
- [app/utils/observability/injector.py](app/utils/observability/injector.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)

</details>



Nasiko provides an end-to-end observability stack designed to monitor LLM interactions, trace agent execution paths, and debug local model performance. The system leverages **Arize Phoenix** for OpenTelemetry-compatible tracing and provides automated instrumentation injection for agents during the deployment pipeline.

### High-Level Architecture

The observability flow starts at the agent level, where OpenTelemetry spans are generated and enriched with session metadata. These spans are exported via OTLP to a central Phoenix collector.

#### Observability Data Flow
```mermaid
graph TD
    subgraph "Agent Container"
        A["Agent Application"] -- "instruments" --> B["OpenTelemetry SDK"]
        B -- "ContextVar" --> C["ContextSessionIdProcessor"]
        D["_JsonRpcSessionMiddleware"] -- "extracts ID" --> C
    end

    subgraph "Observability Infrastructure"
        E["Arize Phoenix Collector"]
        F["Phoenix UI (Port 6006)"]
    end

    subgraph "Local Inference"
        G["Ollama Service"]
    end

    B -- "OTLP/HTTP Traces" --> E
    E --> F
    A -- "Inference Request" --> G
```
Sources: [app/utils/observability/tracing_utils.py:15-17](), [app/utils/observability/tracing_utils.py:53-59](), [app/utils/observability/tracing_utils.py:170-174]()

---

### Tracing Utilities and Instrumentation Injection

Nasiko automates the inclusion of observability tools so that agent developers do not need to manually configure OpenTelemetry. The `TracingInjector` class is responsible for modifying agent source code and Dockerfiles at build time to include the `bootstrap_tracing` utility.

Key features include:
- **Automatic Instrumentation**: Supports multiple frameworks including LangChain, CrewAI, AutoGen, and PydanticAI by dynamically loading appropriate instrumentors [app/utils/observability/tracing_utils.py:99-134]().
- **Session Propagation**: Uses `ContextVar` and a custom `SpanProcessor` to ensure that JSON-RPC session IDs are attached to every LLM span, allowing developers to trace a specific user request through complex agent logic [app/utils/observability/tracing_utils.py:170-174]().
- **AST Injection**: The `TracingInjector` uses Python's Abstract Syntax Tree (AST) to safely insert initialization code into the agent's entry point file (e.g., `main.py` or `__main__.py`) [app/utils/observability/injector.py:126-172]().

For details, see [Tracing Utilities and Instrumentation Injection](#7.1).

Sources: [app/utils/observability/tracing_utils.py:19-73](), [app/utils/observability/injector.py:13-60](), [app/utils/observability/config.py:27-37]()

---

### Ollama Local Model Integration

For environments requiring local inference or cost-saving during development, Nasiko integrates with **Ollama**. This integration is treated as a first-class citizen within the observability and routing stack.

- **Service Connectivity**: Ollama runs as a dedicated service within the Docker Compose stack, attached to the `agents-net` network to allow direct communication from agents [app/utils/observability/config.py:9-14]().
- **Router Integration**: The Router Service can be configured via `OLLAMA_SERVER` to direct specific requests to local models, which are then traced via the same Phoenix pipeline used for cloud providers like OpenAI or MiniMax.
- **Model Support**: Agents can fall back to local models if API keys for cloud providers are missing, using the `base_url` and `model` environment variables [agents/a2a-compliance-checker/src/__main__.py:35-46]().

For details, see [Ollama Local Model Integration](#7.2).

Sources: [agents/a2a-compliance-checker/src/__main__.py:35-46](), [app/utils/observability/config.py:9-14]()

---

### Observability Components in Code

The following diagram bridges the logical observability concepts to the specific classes and files implementing them.

#### Code Entity Mapping
```mermaid
classDiagram
    class TracingInjector {
        +inject_into_agent()
        -_inject_tracing_code()
        -_update_requirements()
    }
    class bootstrap_tracing {
        +project_name
        +instrumentors
        +framework
    }
    class ContextSessionIdProcessor {
        +on_start(span)
    }
    class ObservabilityConfig {
        +get_phoenix_endpoint()
        +is_tracing_enabled()
    }

    TracingInjector ..> bootstrap_tracing : "Injects call into main.py"
    bootstrap_tracing --> ContextSessionIdProcessor : "Adds to Provider"
    TracingInjector --> ObservabilityConfig : "Reads settings"
    bootstrap_tracing ..> OTLPSpanExporter : "Exports to Phoenix"
```
Sources: [app/utils/observability/injector.py:13-20](), [app/utils/observability/tracing_utils.py:19-24](), [app/utils/observability/tracing_utils.py:170-174](), [app/utils/observability/config.py:5-8]()

### Summary Table of Observability Settings

| Environment Variable | Description | Default |
| :--- | :--- | :--- |
| `TRACING_ENABLED` | Global toggle for OpenTelemetry tracing | `true` |
| `PHOENIX_COLLECTOR_ENDPOINT` | OTLP/HTTP endpoint for Arize Phoenix | `http://localhost:6006/v1/traces` |
| `OBSERVABILITY_INJECTION_ENABLED` | Whether to inject code during agent builds | `true` |
| `TRACING_PROJECT_PREFIX` | Prefix for project names in Phoenix UI | `""` |

Sources: [app/utils/observability/config.py:9-47]()

---

