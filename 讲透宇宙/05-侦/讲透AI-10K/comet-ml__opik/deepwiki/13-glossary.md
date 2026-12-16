<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/SpansResource.java](apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/SpansResource.java)
- [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/TracesResource.java](apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/TracesResource.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreDAO.java](apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreDAO.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreService.java](apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreService.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/SpanDAO.java](apps/opik-backend/src/main/java/com/comet/opik/domain/SpanDAO.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/SpanService.java](apps/opik-backend/src/main/java/com/comet/opik/domain/SpanService.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/TraceDAO.java](apps/opik-backend/src/main/java/com/comet/opik/domain/TraceDAO.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/TraceService.java](apps/opik-backend/src/main/java/com/comet/opik/domain/TraceService.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/SpanResourceClient.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/SpanResourceClient.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/TraceResourceClient.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/TraceResourceClient.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/SpansResourceTest.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/SpansResourceTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/TracesResourceTest.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/TracesResourceTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/domain/TraceServiceImplTest.java](apps/opik-backend/src/test/java/com/comet/opik/domain/TraceServiceImplTest.java)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx](apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx)
- [apps/opik-documentation/documentation/fern/docs.yml](apps/opik-documentation/documentation/fern/docs.yml)
- [apps/opik-documentation/documentation/fern/styles.css](apps/opik-documentation/documentation/fern/styles.css)
- [readme_CN.md](readme_CN.md)
- [readme_DE.md](readme_DE.md)
- [readme_ES.md](readme_ES.md)
- [readme_FR.md](readme_FR.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts essential for navigating the Opik platform. It includes technical details on implementation and data flow, along with diagrams to bridge natural language concepts with specific code entities.

## Core Domain Entities

The following terms represent the primary data objects within the Opik ecosystem.

### Tracing System
*   **Trace**: The top-level entity representing a single execution flow or request (e.g., a complete LLM chain execution). It acts as a container for Spans.
    *   *Code Pointers*: `Trace` [apps/opik-backend/src/main/java/com/comet/opik/api/Trace.java](), `TraceDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/TraceDAO.java](), `TracesResource` [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/TracesResource.java]().
*   **Span**: A granular unit of work within a Trace. Spans can be nested to represent sub-tasks, such as a specific LLM call, a database retrieval, or a tool execution.
    *   *Code Pointers*: `Span` [apps/opik-backend/src/main/java/com/comet/opik/api/Span.java](), `SpanDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/SpanDAO.java](), `SpansResource` [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/SpansResource.java]().
*   **TraceThread**: A grouping of related traces that form a continuous conversation or multi-turn interaction.
    *   *Code Pointers*: `TraceThread` [apps/opik-backend/src/main/java/com/comet/opik/api/TraceThread.java](), `TraceThreadService` [apps/opik-backend/src/main/java/com/comet/opik/domain/threads/TraceThreadService.java]().

### Evaluation & Datasets
*   **Dataset**: A collection of data points (Dataset Items) used for testing or fine-tuning LLM applications. In Opik 2.0, datasets are scoped to a Project.
    *   *Code Pointers*: `Dataset` [sdks/python/src/opik/api_objects/dataset/dataset.py](), `DatasetService` [apps/opik-backend/src/main/java/com/comet/opik/domain/DatasetService.java]().
*   **Dataset Item**: An individual record within a dataset, typically containing an input, expected output, and metadata.
    *   *Code Pointers*: `DatasetItem` [apps/opik-backend/src/main/java/com/comet/opik/api/DatasetItem.java](), `DatasetItemDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/DatasetItemDAO.java]().
*   **Experiment**: A run where a specific version of an LLM application is evaluated against a Dataset. It tracks the results and feedback scores.
    *   *Code Pointers*: `Experiment` [sdks/python/src/opik/api_objects/experiment/experiment.py](), `ExperimentService` [apps/opik-backend/src/main/java/com/comet/opik/domain/ExperimentService.java]().
*   **Feedback Score**: A quantitative or qualitative metric (e.g., "Accuracy", "Toxicity") assigned to a Trace, Span, or Experiment Item.
    *   *Code Pointers*: `FeedbackScore` [apps/opik-backend/src/main/java/com/comet/opik/api/FeedbackScore.java](), `FeedbackScoreDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreDAO.java]().

### LLM Management & Optimization
*   **Prompt & Prompt Version**: Managed templates for LLM inputs. Versions are tracked via commit hashes to ensure reproducibility.
    *   *Code Pointers*: `Prompt` [apps/opik-backend/src/main/java/com/comet/opik/api/Prompt.java](), `PromptVersion` [apps/opik-backend/src/main/java/com/comet/opik/api/PromptVersion.java]().
*   **Self-Improving Agent Flywheel**: The iterative process where agents are traced, evaluated via experiments, and then optimized using the `opik-optimizer` to update prompts or configurations.
    *   *Code Pointers*: `BaseOptimizer` [sdks/python/src/opik/api_objects/optimization.py]().

---

## Technical Infrastructure Terms

### Backend & Storage
*   **Dropwizard**: The Java framework used for the main `opik-backend`. It bundles Jetty, Jersey, and Jackson.
    *   *Code Pointers*: `OpikConfiguration` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java](), `config.yml` [apps/opik-backend/config.yml]().
*   **ClickHouse**: The primary OLAP database used for storing and querying high-volume trace and span data for analytics.
    *   *Code Pointers*: `databaseAnalytics` [apps/opik-backend/config.yml:62-62](), `databaseAnalyticsMigrations` [apps/opik-backend/config.yml:30-30]().
*   **Redis Streams**: Used for asynchronous processing, such as online scoring and trace thread management.
    *   *Code Pointers*: `redis` configuration [apps/opik-backend/config.yml:131-136](), `distributedLock` [apps/opik-backend/config.yml:148-148]().

### Opik 2.0 Concepts
*   **Project-Centric Architecture**: A structural change where entities like Datasets, Experiments, and Prompts are now explicitly scoped to a `Project` rather than just a `Workspace`.
    *   *Code Pointers*: `ProjectDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/ProjectDAO.java](), `DatasetProjectMigrationConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:149-149]().
*   **CUJ (Critical User Journey)**: A naming convention used in E2E testing to organize tests by high-level user goals.
    *   *Code Pointers*: `tests_end_to_end/e2e/` directory.
*   **Ollie**: The AI assistant feature within Opik that helps debug and improve agents.
    *   *Code Pointers*: `OllieStateConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:185-185]().
*   **Opik Connect**: The pairing flow mechanism that allows local developer environments or external agents to securely connect to the Opik platform.
    *   *Code Pointers*: `LocalRunnerConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:170-170]().
*   **CIPX (Cost Intelligence Platform X)**: Refers to the cost intelligence system within Opik, which tracks and analyzes LLM usage costs.
    *   *Code Pointers*: `CostService` [apps/opik-backend/src/main/java/com/comet/opik/domain/cost/CostService.java](), `TraceCostIntelligenceChanged` [apps/opik-backend/src/main/java/com/comet/opik/api/events/TraceCostIntelligenceChanged.java]().

---

## Conceptual Mapping Diagrams

### Diagram 1: Tracing Data Flow (Natural Language to Code Entities)
This diagram maps the logical flow of an LLM request to the specific Java classes and REST resources that handle it.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["User starts LLM Request"]
        B["LLM calls a Tool"]
        C["Request Completes"]
    end

    subgraph "Code Entity Space (Java/REST)"
        A -->|"POST /v1/private/traces"| D["TracesResource"]
        D --> E["TraceService"]
        E --> F["TraceDAO"]
        
        B -->|"POST /v1/private/spans"| G["SpansResource"]
        G --> H["SpanService"]
        H --> I["SpanDAO"]
        
        C -->|"PATCH /v1/private/traces/{id}"| D
    end

    subgraph "Persistence"
        F --> J[("MySQL/ClickHouse")]
        I --> J
    end
```
**Sources:** [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/TracesResource.java](), [apps/opik-backend/src/main/java/com/comet/opik/domain/TraceService.java](), [apps/opik-backend/src/main/java/com/comet/opik/domain/TraceDAO.java](), [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/SpansResource.java](), [apps/opik-backend/src/main/java/com/comet/opik/domain/SpanDAO.java]().

### Diagram 2: Evaluation Lifecycle (Natural Language to Code Entities)
This diagram maps the process of running an evaluation to the SDK and Backend components involved.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        Step1["Prepare Test Data"]
        Step2["Run Model on Data"]
        Step3["Compare Results"]
    end

    subgraph "Code Entity Space (Python SDK & Backend)"
        Step1 -->|"Opik.create_dataset()"| K["OpikClient"]
        K -->|"POST /v1/private/datasets"| L["DatasetResourceClient"]
        
        Step2 -->|"evaluate()"| M["Evaluator"]
        M -->|"POST /v1/private/experiments"| N["ExperimentResourceClient"]
        
        Step3 -->|"score_entity()"| O["FeedbackScoreService"]
        O --> P["FeedbackScoreDAO"]
    end
```
**Sources:** [sdks/python/src/opik/api_objects/opik_client.py:113-113](), [sdks/python/src/opik/evaluation/evaluator.py:109-109](), [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/DatasetResourceClient.java](), [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/ExperimentResourceClient.java](), [apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreService.java](), [apps/opik-backend/src/main/java/com/comet/opik/domain/FeedbackScoreDAO.java]().

---

## Glossary Table

| Term | Definition | Primary Code Location |
| :--- | :--- | :--- |
| **Workspace** | A multi-tenancy unit; all data is scoped to a workspace ID. | `com.comet.opik.infrastructure.auth` |
| **Project** | A logical grouping of traces, datasets, and experiments. | `ProjectDAO` [apps/opik-backend/src/main/java/com/comet/opik/domain/ProjectDAO.java]() |
| **LiteLLM Sync** | A daily workflow that updates model pricing and context window data. | `model_prices_and_context_window.json` [apps/opik-backend/src/main/resources/model_prices_and_context_window.json]() |
| **Batching** | The mechanism in the SDK to queue and send multiple traces/spans in a single request. | `Opik(batching=True)` [sdks/python/src/opik/api_objects/opik_client.py:133-136]() |
| **Cost Calculator** | Logic to compute LLM usage cost based on token counts and model pricing. | `SpanCostCalculator` [apps/opik-backend/src/main/java/com/comet/opik/domain/cost/SpanCostCalculator.java]() |
| **Provider Model** | Metadata describing LLM capabilities like `max_input_tokens` and `litellm_provider`. | `model_prices_and_context_window.json` [apps/opik-backend/src/main/resources/model_prices_and_context_window.json]() |
| **Feature Toggle** | Configuration flags (e.g., `agentInsightsEnabled`) used to control platform features. | `ServiceTogglesConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java]() |
| **Version Truth** | The single source of truth for the platform version across Helm and SDKs. | `AppVersion` [deployment/helm_chart/opik/README.md:5-5]() |

**Sources:** [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java](), [apps/opik-backend/src/main/resources/model_prices_and_context_window.json](), [sdks/python/src/opik/api_objects/opik_client.py](), [deployment/helm_chart/opik/README.md]().