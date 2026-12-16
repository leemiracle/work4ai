<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/opik-documentation/documentation/fern/docs-v2/development/overview.mdx](apps/opik-documentation/documentation/fern/docs-v2/development/overview.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/evaluation/building_evaluation_suites.mdx](apps/opik-documentation/documentation/fern/docs-v2/evaluation/building_evaluation_suites.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/evaluation/overview.mdx](apps/opik-documentation/documentation/fern/docs-v2/evaluation/overview.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/observability/agent_sandbox.mdx](apps/opik-documentation/documentation/fern/docs-v2/observability/agent_sandbox.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/observability/debug_agents.mdx](apps/opik-documentation/documentation/fern/docs-v2/observability/debug_agents.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/observability/getting-started.mdx](apps/opik-documentation/documentation/fern/docs-v2/observability/getting-started.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/observability/overview.mdx](apps/opik-documentation/documentation/fern/docs-v2/observability/overview.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/ollie.mdx](apps/opik-documentation/documentation/fern/docs-v2/ollie.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/getting-started.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/getting-started.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx](apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx](apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx)
- [apps/opik-documentation/documentation/fern/docs.yml](apps/opik-documentation/documentation/fern/docs.yml)
- [apps/opik-documentation/documentation/fern/img/v2/development/agent_sandbox.png](apps/opik-documentation/documentation/fern/img/v2/development/agent_sandbox.png)
- [apps/opik-documentation/documentation/fern/img/v2/observability/agent-sandbox-demo.mp4](apps/opik-documentation/documentation/fern/img/v2/observability/agent-sandbox-demo.mp4)
- [apps/opik-documentation/documentation/fern/img/v2/observability/agent-sandbox.png](apps/opik-documentation/documentation/fern/img/v2/observability/agent-sandbox.png)
- [apps/opik-documentation/documentation/fern/styles.css](apps/opik-documentation/documentation/fern/styles.css)
- [readme_CN.md](readme_CN.md)
- [readme_DE.md](readme_DE.md)
- [readme_ES.md](readme_ES.md)
- [readme_FR.md](readme_FR.md)

</details>



This page introduces the Opik platform at a high level: what it does, how it is organized, and which subsystems exist. 

Opik is an open-source platform for LLM application observability, evaluation, agent optimization, and production monitoring [README.md:15-18](). It empowers developers to build, test, and optimize generative AI applications—from RAG chatbots to complex agentic systems—using comprehensive tracing, automated evaluations, and dedicated optimization toolkits [README.md:47-56]().

---

## Core Feature Areas

Opik provides a complete lifecycle management system for AI applications:

| Feature Area | Description | Key Capabilities |
|---|---|---|
| **LLM Observability** | Deep tracing of LLM calls, conversation logging, and agent activity. | Track all LLM calls with detailed context; annotate traces and spans with feedback scores [README.md:51-51](), [README.md:61-64](). |
| **Evaluation** | Automated testing using Datasets and Experiments; LLM-as-a-judge metrics. | Hallucination detection, moderation, and RAG assessment (Answer Relevance, Context Precision) [README.md:52-52](), [README.md:67-71](). |
| **Agent Optimization** | Automatic prompt and tool optimization via a dedicated SDK. | Algorithms like Bayesian and evolutionary methods to systematically refine prompts and agent behavior [README.md:54-54](). |
| **Production Monitoring** | Real-time monitoring of feedback scores, trace counts, and token usage. | Scalable to high-volume traces/day with online evaluation rules for production issue detection [README.md:53-53](), [README.md:72-77](). |
| **Guardrails** | Implementation of safe and responsible AI practices. | PII detection and topic restriction validation [README.md:55-55](). |

Sources: [README.md:15-78](), [apps/opik-documentation/documentation/fern/docs.yml:1-119]()

---

## Opik 2.0 Project-Centric Architecture

Opik 2.0 introduces a project-scoped model where all development and monitoring entities are organized under a `Project`. This architecture facilitates workspace isolation and provides a unified context for self-improving agents and debugging workflows [apps/opik-documentation/documentation/fern/docs.yml:97-146](), [apps/opik-documentation/documentation/fern/docs-v2/observability/debug_agents.mdx:1-30]().

**Diagram: High-Level Service Architecture**

```mermaid
graph TB
    subgraph "Client_Layer"
        PY["Python SDK\n(opik package)"]
        TS["TypeScript SDK\n(opik package)"]
    end

    subgraph "Application_Services"
        FE["opik-frontend\n(React / Vite)"]
        BE["opik-backend\n(Java / Dropwizard)"]
        PYBACK["opik-python-backend\n(PythonEvaluatorService)"]
        GRD["opik-guardrails-backend\n(PII Detection)"]
    end

    subgraph "Storage_Layer"
        MYSQL[("MySQL\nApplication State")]
        CH[("ClickHouse\nTraces & Analytics")]
        RD[("Redis\nStreams & Cache")]
        MN[("MinIO\nObject Storage")]
    end

    PY -- "REST API" --> BE
    TS -- "REST API" --> BE
    FE -- "REST API" --> BE
    BE --> MYSQL
    BE --> CH
    BE --> RD
    BE --> MN
    BE -- "HTTP" --> PYBACK
    BE -- "HTTP" --> GRD
```

Sources: [README.md:15-78](), [apps/opik-documentation/documentation/fern/docs.yml:51-106]()

---

## Repository Layout

The monorepo is organized to separate backend logic, frontend interfaces, and multi-language SDKs.

**Diagram: Code Entity Space Mapping**

```mermaid
graph LR
    ROOT["/ (Repository Root)"]

    ROOT --> APPS["/apps"]
    ROOT --> SDKS["/sdks"]
    ROOT --> DOCS["/apps/opik-documentation"]

    APPS --> BEJAVA["/opik-backend\n(Java/Dropwizard)"]
    APPS --> FEAPP["/opik-frontend\n(React/Vite)"]
    APPS --> GUARD["/opik-guardrails-backend\n(Flask)"]

    SDKS --> PYSDK["/python\n(opik Python SDK)"]
    SDKS --> TSSDK["/typescript\n(opik TS SDK)"]

    PYSDK --> PY_CORE["/src/opik\n(Core Client)"]
    TSSDK --> TS_CORE["/opik\n(Core TS)"]
```

Sources: [README.md:15-78](), [apps/opik-documentation/documentation/fern/docs.yml:1-119]()

---

## Subsystem Summaries

### Java Backend (`opik-backend`)
The central orchestrator, implemented with Dropwizard. It provides the REST API for all clients, manages authentication, and handles data persistence across MySQL (state) and ClickHouse (analytics).

### Python Backend & Sandbox
A Flask-based service used by the Java backend to execute Python code in a sandboxed environment. This is primarily used for running evaluation services to calculate metrics and LLM-as-a-judge scores.

### Agent Optimization System
A dedicated Python toolkit that provides a standardized API for optimization algorithms. It uses LiteLLM for model-agnostic LLM calls and integrates with Opik datasets and experiments to track optimization progress [README.md:54-54](), [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:1-221]().

### Frontend (`opik-frontend`)
A React/Vite application that provides visualization for traces, spans, and experiment comparisons. It includes specialized views like prompt playgrounds and AI assistant integration for debugging [apps/opik-documentation/documentation/fern/docs-v2/observability/debug_agents.mdx:1-30](), [apps/opik-documentation/documentation/fern/docs-v2/observability/getting-started.mdx:1-180]().

### SDKs and Integrations
Opik offers extensive native support for various frameworks:
*   **Python SDK**: Core `Opik` client and `@track` decorator for automated tracing [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:31-66]().
*   **TypeScript SDK**: Full-featured SDK for Node.js environments [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:67-109]().
*   **Integrations**: Native handlers for LangChain, OpenAI, Vercel AI SDK, LlamaIndex, Anthropic, Gemini, and many others [apps/opik-documentation/documentation/fern/docs-v2/observability/getting-started.mdx:99-134]().

---

## Deployment Options

Opik supports flexible deployment models to suit different security and scale requirements:

| Mode | Description |
|---|---|
| **Opik Cloud** | Managed instance on Comet.com; zero maintenance [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:20-25](). |
| **Docker Compose** | Local setup for development using container orchestration scripts [README.md:15-78](). |
| **Kubernetes / Helm** | Recommended for high-scale production environments [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:20-25](). |

Sources: [README.md:15-78](), [apps/opik-documentation/documentation/fern/docs.yml:1-119](), [apps/opik-documentation/documentation/fern/docs-v2/quickstart.mdx:1-221]()

---

