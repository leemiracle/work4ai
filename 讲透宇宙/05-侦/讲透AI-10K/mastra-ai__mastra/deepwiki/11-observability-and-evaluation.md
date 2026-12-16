<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 11 Observability and Evaluation · fetched 2026-11-19 -->

# Observability and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/clean-trees-help.md](.changeset/clean-trees-help.md)
- [.changeset/little-dolls-rhyme.md](.changeset/little-dolls-rhyme.md)
- [docs/src/content/en/reference/observability/tracing/exporters/default-exporter.mdx](docs/src/content/en/reference/observability/tracing/exporters/default-exporter.mdx)
- [docs/src/content/en/reference/observability/tracing/interfaces.mdx](docs/src/content/en/reference/observability/tracing/interfaces.mdx)
- [observability/mastra/src/agent-terminal-tracing.test.ts](observability/mastra/src/agent-terminal-tracing.test.ts)
- [observability/mastra/src/bus/observability-bus.test.ts](observability/mastra/src/bus/observability-bus.test.ts)
- [observability/mastra/src/bus/observability-bus.ts](observability/mastra/src/bus/observability-bus.ts)
- [observability/mastra/src/bus/route-event.ts](observability/mastra/src/bus/route-event.ts)
- [observability/mastra/src/context/logger.test.ts](observability/mastra/src/context/logger.test.ts)
- [observability/mastra/src/context/logger.ts](observability/mastra/src/context/logger.ts)
- [observability/mastra/src/context/metrics.test.ts](observability/mastra/src/context/metrics.test.ts)
- [observability/mastra/src/context/metrics.ts](observability/mastra/src/context/metrics.ts)
- [observability/mastra/src/default.ts](observability/mastra/src/default.ts)
- [observability/mastra/src/exporters/default.test.ts](observability/mastra/src/exporters/default.test.ts)
- [observability/mastra/src/exporters/default.ts](observability/mastra/src/exporters/default.ts)
- [observability/mastra/src/exporters/event-buffer.test.ts](observability/mastra/src/exporters/event-buffer.test.ts)
- [observability/mastra/src/exporters/event-buffer.ts](observability/mastra/src/exporters/event-buffer.ts)
- [observability/mastra/src/exporters/mastra-storage.test.ts](observability/mastra/src/exporters/mastra-storage.test.ts)
- [observability/mastra/src/exporters/mastra-storage.ts](observability/mastra/src/exporters/mastra-storage.ts)
- [observability/mastra/src/exporters/test.test.ts](observability/mastra/src/exporters/test.test.ts)
- [observability/mastra/src/exporters/test.ts](observability/mastra/src/exporters/test.ts)
- [observability/mastra/src/instances/base.ts](observability/mastra/src/instances/base.ts)
- [observability/mastra/src/integration-tests.test.ts](observability/mastra/src/integration-tests.test.ts)
- [observability/mastra/src/metrics/auto-extract.test.ts](observability/mastra/src/metrics/auto-extract.test.ts)
- [observability/mastra/src/metrics/auto-extract.ts](observability/mastra/src/metrics/auto-extract.ts)
- [observability/mastra/src/metrics/estimator.test.ts](observability/mastra/src/metrics/estimator.test.ts)
- [observability/mastra/src/metrics/estimator.ts](observability/mastra/src/metrics/estimator.ts)
- [observability/mastra/src/metrics/models-dev.ts](observability/mastra/src/metrics/models-dev.ts)
- [observability/mastra/src/metrics/pricing-registry.test.ts](observability/mastra/src/metrics/pricing-registry.test.ts)
- [observability/mastra/src/metrics/pricing-registry.ts](observability/mastra/src/metrics/pricing-registry.ts)
- [observability/mastra/src/metrics/usage-metrics.ts](observability/mastra/src/metrics/usage-metrics.ts)
- [observability/mastra/src/model-tracing.test.ts](observability/mastra/src/model-tracing.test.ts)
- [observability/mastra/src/model-tracing.ts](observability/mastra/src/model-tracing.ts)
- [observability/mastra/src/rebuild-span.test.ts](observability/mastra/src/rebuild-span.test.ts)
- [observability/mastra/src/recorded.test.ts](observability/mastra/src/recorded.test.ts)
- [observability/mastra/src/recorded.ts](observability/mastra/src/recorded.ts)
- [observability/mastra/src/span-filtering.test.ts](observability/mastra/src/span-filtering.test.ts)
- [observability/mastra/src/spans/base.test.ts](observability/mastra/src/spans/base.test.ts)
- [observability/mastra/src/spans/base.ts](observability/mastra/src/spans/base.ts)
- [observability/mastra/src/spans/default.ts](observability/mastra/src/spans/default.ts)
- [observability/mastra/src/spans/end-tree.test.ts](observability/mastra/src/spans/end-tree.test.ts)
- [observability/mastra/src/spans/serialization.test.ts](observability/mastra/src/spans/serialization.test.ts)
- [observability/mastra/src/spans/serialization.ts](observability/mastra/src/spans/serialization.ts)
- [observability/mastra/src/tracing.test.ts](observability/mastra/src/tracing.test.ts)
- [observability/mastra/src/usage-rollup.test.ts](observability/mastra/src/usage-rollup.test.ts)
- [packages/_internal-core/src/request-context/index.ts](packages/_internal-core/src/request-context/index.ts)
- [packages/_internal-core/src/storage/domains/observability/discovery.ts](packages/_internal-core/src/storage/domains/observability/discovery.ts)
- [packages/_internal-core/src/storage/domains/observability/logs.ts](packages/_internal-core/src/storage/domains/observability/logs.ts)
- [packages/_internal-core/src/storage/domains/observability/metrics.ts](packages/_internal-core/src/storage/domains/observability/metrics.ts)
- [packages/_internal-core/src/storage/domains/shared.ts](packages/_internal-core/src/storage/domains/shared.ts)
- [packages/core/src/agent/__tests__/delegation-memory-inheritance.test.ts](packages/core/src/agent/__tests__/delegation-memory-inheritance.test.ts)
- [packages/core/src/observability/no-op.ts](packages/core/src/observability/no-op.ts)
- [packages/core/src/observability/types/core.ts](packages/core/src/observability/types/core.ts)
- [packages/core/src/observability/types/logging.ts](packages/core/src/observability/types/logging.ts)
- [packages/core/src/observability/types/metrics.ts](packages/core/src/observability/types/metrics.ts)
- [packages/core/src/observability/types/tracing.ts](packages/core/src/observability/types/tracing.ts)
- [packages/core/src/request-context/index.test.ts](packages/core/src/request-context/index.test.ts)
- [packages/core/src/request-context/index.ts](packages/core/src/request-context/index.ts)
- [packages/core/src/storage/domains/observability/logs.test.ts](packages/core/src/storage/domains/observability/logs.test.ts)
- [packages/core/src/storage/domains/observability/metrics.test.ts](packages/core/src/storage/domains/observability/metrics.test.ts)
- [packages/core/src/storage/domains/observability/metrics.ts](packages/core/src/storage/domains/observability/metrics.ts)
- [packages/core/src/storage/domains/observability/record-builders.test.ts](packages/core/src/storage/domains/observability/record-builders.test.ts)
- [packages/core/src/storage/domains/observability/record-builders.ts](packages/core/src/storage/domains/observability/record-builders.ts)
- [packages/server/src/server/constants.test.ts](packages/server/src/server/constants.test.ts)
- [packages/server/src/server/constants.ts](packages/server/src/server/constants.ts)
- [server-adapters/hono/src/__tests__/agent-scopes-security.test.ts](server-adapters/hono/src/__tests__/agent-scopes-security.test.ts)
- [stores/pg/src/storage/db/sanitize-json.ts](stores/pg/src/storage/db/sanitize-json.ts)

</details>



## Purpose and scope

Mastra’s observability and evaluation area provides a way to represent runtime activity as typed spans and route observability signals to exporters and bridges. This page introduces how tracing, integrations, and evaluation relate; implementation details are covered in the child pages [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/instances/base.ts:83-159]().

Sources: [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/instances/base.ts:83-159]()

For details, see:

- [Observability System and Tracing](#11.1) — OpenTelemetry integration, trace and span IDs, observability endpoints, trace query storage, and telemetry configuration.
- [Observability Integration and Exporters](#11.2) — Vendor integrations, bridges, and custom telemetry.
- [Evaluation System and Scorers](#11.3) — `@mastra/evals`, prebuilt scorers, scorer utilities, and custom metrics.
- [Datasets and Experiments](#11.4) — Evaluation datasets, experiments, result comparison, and failure clustering.

Sources: [packages/core/src/observability/types/tracing.ts:35-128]()

---

## Observability system overview

The observability model uses `SpanType` to classify runtime operations, including agent runs, model activity, tool calls, workflow execution, memory operations, RAG work, and scorer execution. A span carries identifiers and other execution data; child spans can represent work nested beneath a parent [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/spans/base.ts:131-170]().

`BaseObservabilityInstance` holds configuration, initializes an `ObservabilityBus`, registers configured exporters, and registers an optional bridge [observability/mastra/src/instances/base.ts:83-159](). For lifecycle and configuration details, see [Observability System and Tracing](#11.1); for backend integrations, see [Observability Integration and Exporters](#11.2).

Sources: [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/instances/base.ts:83-159](), [observability/mastra/src/spans/base.ts:131-170]()

### Span coverage

| Runtime area | Representative span types |
| --- | --- |
| Agent and evaluation | `AGENT_RUN`, `SCORER_RUN`, `SCORER_STEP`, `CLASSIFIER_EVALUATION` |
| Model | `MODEL_GENERATION`, `MODEL_STEP`, `MODEL_INFERENCE`, `MODEL_CHUNK` |
| Tools and processors | `TOOL_CALL`, `CLIENT_TOOL_CALL`, `MCP_TOOL_CALL`, `PROCESSOR_RUN` |
| Workflow | `WORKFLOW_RUN`, `WORKFLOW_STEP`, `WORKFLOW_LOOP`, `WORKFLOW_WAIT_EVENT` |
| Memory and retrieval | `MEMORY_OPERATION`, `RAG_INGESTION`, `RAG_EMBEDDING`, `RAG_VECTOR_OPERATION` |
| Other runtime activity | `WORKSPACE_ACTION`, `SKILL_ACTION`, `AGENT_SIGNAL`, `GENERIC` |

Sources: [packages/core/src/observability/types/tracing.ts:35-128]()

### From runtime activity to tracing entities

Diagram: Tracing Entity Mapping

```mermaid
flowchart LR
  subgraph "Natural language activity"
    AgentActivity["Agent execution"]
    ModelActivity["Model call"]
    ToolActivity["Tool execution"]
    WorkflowActivity["Workflow execution"]
    ScorerActivity["Scorer execution"]
  end

  subgraph "Mastra tracing entities"
    AgentRun["SpanType.AGENT_RUN"]
    ModelGeneration["SpanType.MODEL_GENERATION"]
    ModelInference["SpanType.MODEL_INFERENCE"]
    ToolCall["SpanType.TOOL_CALL"]
    WorkflowRun["SpanType.WORKFLOW_RUN"]
    ScorerRun["SpanType.SCORER_RUN"]
    BaseSpan["BaseSpan"]
    ObservabilityInstance["BaseObservabilityInstance"]
  end

  AgentActivity --> AgentRun
  ModelActivity --> ModelGeneration
  ModelActivity --> ModelInference
  ToolActivity --> ToolCall
  WorkflowActivity --> WorkflowRun
  ScorerActivity --> ScorerRun

  AgentRun --> BaseSpan
  ModelGeneration --> BaseSpan
  ModelInference --> BaseSpan
  ToolCall --> BaseSpan
  WorkflowRun --> BaseSpan
  ScorerRun --> BaseSpan
  BaseSpan --> ObservabilityInstance
```

Sources: [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/instances/base.ts:83-159](), [observability/mastra/src/spans/base.ts:131-170]()

---

## Integrations and exporters

The observability instance provides the routing layer for exporters and an optional bridge. This separates Mastra’s span model from the systems that receive observability data [observability/mastra/src/instances/base.ts:83-159]().

Sources: [observability/mastra/src/instances/base.ts:83-159]()

### From runtime signals to an exporter

Diagram: Exporter Signal Routing

```mermaid
flowchart LR
  subgraph "Natural language signals"
    AgentSignal["Agent and model activity"]
    WorkflowSignal["Workflow activity"]
    EvaluationSignal["Scorer activity"]
  end

  subgraph "Code entities"
    SpanTypes["SpanType.AGENT_RUN / MODEL_GENERATION / WORKFLOW_RUN / SCORER_RUN"]
    BaseSpan["BaseSpan"]
    Instance["BaseObservabilityInstance"]
    Bus["ObservabilityBus"]
    Exporter["ObservabilityExporter"]
  end

  AgentSignal --> SpanTypes
  WorkflowSignal --> SpanTypes
  EvaluationSignal --> SpanTypes
  SpanTypes --> BaseSpan
  BaseSpan --> Instance
  Instance --> Bus
  Bus --> Exporter
```

Sources: [packages/core/src/observability/types/tracing.ts:35-128](), [observability/mastra/src/instances/base.ts:83-159](), [observability/mastra/src/spans/base.ts:131-170]()

---

## Evaluation and experiments

Tracing defines span types for scorer execution and classifier evaluation, so evaluation activity can be represented alongside agent, model, and workflow activity [packages/core/src/observability/types/tracing.ts:35-45]().

Sources: [packages/core/src/observability/types/tracing.ts:35-45]()

---

## Child pages

### 11.1 [Observability System and Tracing](#11.1)

OpenTelemetry integration, trace and span IDs, observability endpoints, trace query storage, and telemetry configuration.

### 11.2 [Observability Integration and Exporters](#11.2)

Vendor integrations, bridges, exporter configuration, and custom telemetry.

### 11.3 [Evaluation System and Scorers](#11.3)

`@mastra/evals`, scorer implementations and utilities, experiment gates, and custom metrics.

### 11.4 [Datasets and Experiments](#11.4)

Evaluation datasets, running experiments, comparing results, and clustering failures.

Sources: [packages/core/src/observability/types/tracing.ts:35-45](), [observability/mastra/src/instances/base.ts:83-159]()

---

