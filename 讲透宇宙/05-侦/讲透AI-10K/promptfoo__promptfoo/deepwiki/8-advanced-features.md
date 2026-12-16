<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/integration-opentelemetry/javascript/README.md](examples/integration-opentelemetry/javascript/README.md)
- [examples/integration-opentelemetry/javascript/promptfooconfig.trajectory.yaml](examples/integration-opentelemetry/javascript/promptfooconfig.trajectory.yaml)
- [examples/integration-opentelemetry/javascript/provider-simple-traced.js](examples/integration-opentelemetry/javascript/provider-simple-traced.js)
- [site/docs/model-audit/ci-cd.md](site/docs/model-audit/ci-cd.md)
- [site/docs/model-audit/index.md](site/docs/model-audit/index.md)
- [site/docs/model-audit/scanners.md](site/docs/model-audit/scanners.md)
- [site/docs/model-audit/usage.md](site/docs/model-audit/usage.md)
- [site/docs/red-team/llm-agents.md](site/docs/red-team/llm-agents.md)
- [site/docs/tracing.md](site/docs/tracing.md)
- [src/app/src/pages/model-audit/ModelAudit.types.ts](src/app/src/pages/model-audit/ModelAudit.types.ts)
- [src/app/src/pages/model-audit/stores/index.ts](src/app/src/pages/model-audit/stores/index.ts)
- [src/app/src/pages/model-audit/stores/useModelAuditConfigStore.test.ts](src/app/src/pages/model-audit/stores/useModelAuditConfigStore.test.ts)
- [src/app/src/pages/model-audit/stores/useModelAuditConfigStore.ts](src/app/src/pages/model-audit/stores/useModelAuditConfigStore.ts)
- [src/assertions/llmRubric.ts](src/assertions/llmRubric.ts)
- [src/assertions/trajectory.ts](src/assertions/trajectory.ts)
- [src/assertions/trajectoryUtils.ts](src/assertions/trajectoryUtils.ts)
- [src/cliState.ts](src/cliState.ts)
- [src/commands/modelScan.ts](src/commands/modelScan.ts)
- [src/redteam/providers/traceFormatting.ts](src/redteam/providers/traceFormatting.ts)
- [src/server/routes/modelAudit.ts](src/server/routes/modelAudit.ts)
- [src/tracing/evaluatorTracing.ts](src/tracing/evaluatorTracing.ts)
- [src/tracing/genaiTracer.ts](src/tracing/genaiTracer.ts)
- [src/tracing/spanFilter.ts](src/tracing/spanFilter.ts)
- [src/tracing/spanRoles.ts](src/tracing/spanRoles.ts)
- [src/tracing/store.ts](src/tracing/store.ts)
- [src/tracing/targetTracer.ts](src/tracing/targetTracer.ts)
- [src/tracing/toolAttributes.ts](src/tracing/toolAttributes.ts)
- [src/types/api/modelAudit.ts](src/types/api/modelAudit.ts)
- [src/types/modelAudit.ts](src/types/modelAudit.ts)
- [src/updates.ts](src/updates.ts)
- [src/util/modelAuditCliParser.ts](src/util/modelAuditCliParser.ts)
- [test/assertions/llmRubric.test.ts](test/assertions/llmRubric.test.ts)
- [test/assertions/trajectory.test.ts](test/assertions/trajectory.test.ts)
- [test/assertions/trajectoryGoalSuccess.test.ts](test/assertions/trajectoryGoalSuccess.test.ts)
- [test/commands/modelScan.test.ts](test/commands/modelScan.test.ts)
- [test/evaluator/trace-integration.test.ts](test/evaluator/trace-integration.test.ts)
- [test/redteam/providers/traceFormatting.test.ts](test/redteam/providers/traceFormatting.test.ts)
- [test/server/routes/modelAudit.test.ts](test/server/routes/modelAudit.test.ts)
- [test/tracing/evaluatorTracing.test.ts](test/tracing/evaluatorTracing.test.ts)
- [test/tracing/executionHierarchy.test.ts](test/tracing/executionHierarchy.test.ts)
- [test/tracing/genaiTracer.test.ts](test/tracing/genaiTracer.test.ts)
- [test/tracing/spanFilter.test.ts](test/tracing/spanFilter.test.ts)
- [test/tracing/storePersistence.test.ts](test/tracing/storePersistence.test.ts)
- [test/tracing/targetTracer.test.ts](test/tracing/targetTracer.test.ts)
- [test/tracing/traceContext.test.ts](test/tracing/traceContext.test.ts)
- [test/updates.test.ts](test/updates.test.ts)
- [test/utils/modelAuditCliParser.test.ts](test/utils/modelAuditCliParser.test.ts)

</details>



This section provides an overview of the advanced capabilities within the promptfoo ecosystem that extend beyond standard evaluation and red teaming. These features include deep observability through OpenTelemetry, static security analysis for machine learning models, automated code vulnerability scanning, and agentic integration via the Model Context Protocol (MCP).

## 8.1 OpenTelemetry Tracing

Promptfoo integrates with the OpenTelemetry (OTLP) ecosystem to provide deep visibility into LLM provider execution flows. It acts as an **OpenTelemetry receiver**, allowing it to ingest traces from external applications or internal provider calls and visualize them directly in the web UI [site/docs/tracing.md:8-16]().

### Core Components
*   **OTLP Receiver**: Collects traces during evaluation runs to provide visibility into nested calls and tool executions via `src/tracing/otlpReceiver.ts` [src/cliState.ts:60-67]().
*   **GenAI Instrumentation**: Built-in providers are instrumented using `genaiTracer` and `withGenAISpan` to capture standardized attributes like `gen_ai.system`, `gen_ai.request.model`, and token usage [site/docs/tracing.md:68-82]().
*   **Trajectory Assertions**: Analyzes the sequence of spans (e.g., tool calls, reasoning steps) using `extractTrajectorySteps` to verify agent behavior [src/assertions/trajectoryUtils.ts:177-187]().
*   **Trace-Aware Assertions**: Specialized handlers like `handleTrajectoryStepCount`, `handleTrajectoryToolUsed`, and `handleTrajectoryToolSequence` allow for assertions based on the execution path of the underlying trace [test/assertions/trajectory.test.ts:2-7]().

### Trace-to-Code Mapping
The following diagram illustrates how OpenTelemetry spans are processed from a Provider call into the promptfoo persistence layer.

**Trace Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
    end

    subgraph "Code Entity Space"
        Provider["ApiProvider.callApi()"]
        Tracer["genaiTracer (withGenAISpan)"]
        Exporter["localSpanExporter"]
        SQLite["SQLite (spans table)"]
        TrajUtils["trajectoryUtils.extractTrajectorySteps()"]
    end

    UserPrompt --> Provider
    Provider --> Tracer
    Tracer --> Exporter
    Exporter --> SQLite
    SQLite --> TrajUtils
```
Sources: [src/tracing/genaiTracer.ts:1-20](), [src/assertions/trajectoryUtils.ts:177-197](), [site/docs/tracing.md:38-43]()

For details, see [OpenTelemetry Tracing](#8.1).

---

## 8.2 Model Audit (ModelAudit)

The `scan-model` command provides static security analysis for machine learning models. It leverages the `modelaudit` library to detect malicious code, unsafe configurations, and backdoors in over 30 model formats [site/docs/model-audit/index.md:2-10]().

### Key Capabilities
*   **Static Analysis**: Scans for dangerous Python opcodes in pickle-based models (`.pkl`, `.pt`) and unsafe Lambda layers in Keras [site/docs/model-audit/scanners.md:39-58]().
*   **Remote Scanning**: Supports scanning models directly from HuggingFace (`hf://`), S3, GCS, and JFrog Artifactory using environment-based authentication [site/docs/model-audit/usage.md:34-62]().
*   **Scanner Management**: Users can list available scanners with `--list-scanners` and selectively run or exclude them via CLI flags [src/commands/modelScan.ts:78-80]().
*   **Web UI**: A dedicated interface at `/model-audit` uses `modelAuditRouter` to manage path checks and scan execution [src/server/routes/modelAudit.ts:21-30]().

**Model Scan Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Security Engineer"]
        ModelPath["'s3://bucket/model.pkl'"]
    end

    subgraph "Code Entity Space"
        CLI["promptfoo scan-model (src/commands/modelScan.ts)"]
        Router["modelAuditRouter (src/server/routes/modelAudit.ts)"]
        Spawn["spawnModelAuditCapture"]
        Python["modelaudit (External CLI)"]
        DB["ModelAudit.create() (src/models/modelAudit.ts)"]
    end

    User --> CLI
    CLI --> Spawn
    Router --> Spawn
    Spawn --> Python
    Python --> DB
```
Sources: [src/commands/modelScan.ts:216-230](), [src/server/routes/modelAudit.ts:195-210](), [site/docs/model-audit/scanners.md:27-35]()

For details, see [Model Audit (ModelAudit)](#8.2).

---

## 8.3 Code Scanning

Code scanning identifies LLM-related security vulnerabilities within application source code, such as insecure prompt construction or unsafe handling of LLM outputs.

### Key Components
*   **CLI Command Group**: Managed via `code-scans` commands for local repository analysis.
*   **GitHub Action**: The `code-scan-action` analyzes `git diff` to identify new risks in pull requests.
*   **Vulnerability Detection**: Identifies patterns that lead to prompt injection or data leakage.
*   **Reporting**: Results are reported back to the CLI or CI environment, often in SARIF format for integration with security dashboards [site/docs/model-audit/usage.md:211-217]().

For details, see [Code Scanning](#8.3).

---

## 8.4 MCP Server

Promptfoo implements a **Model Context Protocol (MCP)** server via `mcpCommand`, allowing AI agents to use promptfoo as a toolset.

### Available Tools
The MCP server exposes several capabilities to agents:
*   `runEvaluation`: Execute evaluations from a configuration.
*   `generateDataset`: Synthesize test cases for a given prompt.
*   `redteamGenerate`: Generate adversarial test cases.
*   `testProvider`: Verify provider connectivity and output.
*   `validatePromptfooConfig`: Perform schema validation on `promptfooconfig.yaml`.

### Architecture
The server supports both `stdio` and `http` transport modes, enabling integration with desktop agents like Claude or remote orchestration services.

**MCP Tool Execution Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Agent["AI Agent (e.g. Claude)"]
        Goal["'Evaluate this prompt'"]
    end

    subgraph "Code Entity Space"
        MCP["mcpCommand (src/commands/mcp.ts)"]
        Registry["Tool Registry"]
        EvalFunc["evaluate() (src/evaluator.ts)"]
        Config["readConfig()"]
    end

    Agent -- "Natural Language Request" --> Goal
    Goal -- "Tool Call" --> MCP
    MCP --> Registry
    Registry -- "Execute" --> EvalFunc
    EvalFunc --> Config
```
Sources: [src/cliState.ts:60-67](), [src/server/routes/modelAudit.ts:123-130]()

For details, see [MCP Server](#8.4).

---

