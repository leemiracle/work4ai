<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 3 Client Libraries · fetched 2026-11-22 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx](docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx)
- [docs/phoenix/settings/secrets.mdx](docs/phoenix/settings/secrets.mdx)
- [js/app/package.json](js/app/package.json)
- [js/benchmarks/evals-benchmarks/package.json](js/benchmarks/evals-benchmarks/package.json)
- [js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md](js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md)
- [js/examples/apps/demo-document-relevancy-experiment/package.json](js/examples/apps/demo-document-relevancy-experiment/package.json)
- [js/examples/apps/experiments-quickstart/package.json](js/examples/apps/experiments-quickstart/package.json)
- [js/examples/apps/langchain-quickstart/package.json](js/examples/apps/langchain-quickstart/package.json)
- [js/examples/apps/mastra-agent/package.json](js/examples/apps/mastra-agent/package.json)
- [js/examples/apps/mastra-quickstart/package.json](js/examples/apps/mastra-quickstart/package.json)
- [js/examples/apps/tracing-tutorial/package.json](js/examples/apps/tracing-tutorial/package.json)
- [js/package.json](js/package.json)
- [js/packages/phoenix-cli/CHANGELOG.md](js/packages/phoenix-cli/CHANGELOG.md)
- [js/packages/phoenix-cli/package.json](js/packages/phoenix-cli/package.json)
- [js/packages/phoenix-client/CHANGELOG.md](js/packages/phoenix-client/CHANGELOG.md)
- [js/packages/phoenix-client/README.md](js/packages/phoenix-client/README.md)
- [js/packages/phoenix-client/package.json](js/packages/phoenix-client/package.json)
- [js/packages/phoenix-config/CHANGELOG.md](js/packages/phoenix-config/CHANGELOG.md)
- [js/packages/phoenix-config/package.json](js/packages/phoenix-config/package.json)
- [js/packages/phoenix-evals/CHANGELOG.md](js/packages/phoenix-evals/CHANGELOG.md)
- [js/packages/phoenix-evals/README.md](js/packages/phoenix-evals/README.md)
- [js/packages/phoenix-evals/package.json](js/packages/phoenix-evals/package.json)
- [js/packages/phoenix-otel/CHANGELOG.md](js/packages/phoenix-otel/CHANGELOG.md)
- [js/packages/phoenix-otel/package.json](js/packages/phoenix-otel/package.json)
- [js/pnpm-lock.yaml](js/pnpm-lock.yaml)
- [packages/phoenix-client/README.md](packages/phoenix-client/README.md)
- [packages/phoenix-client/docs/source/api/secrets.rst](packages/phoenix-client/docs/source/api/secrets.rst)
- [packages/phoenix-client/docs/source/index.md](packages/phoenix-client/docs/source/index.md)
- [packages/phoenix-client/src/phoenix/client/client.py](packages/phoenix-client/src/phoenix/client/client.py)
- [packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py](packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py)
- [packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py](packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py)
- [packages/phoenix-client/tests/client/resources/secrets/__init__.py](packages/phoenix-client/tests/client/resources/secrets/__init__.py)
- [packages/phoenix-client/tests/client/resources/secrets/test_secrets.py](packages/phoenix-client/tests/client/resources/secrets/test_secrets.py)
- [packages/phoenix-client/tests/client/test_client.py](packages/phoenix-client/tests/client/test_client.py)
- [packages/phoenix-evals/README.md](packages/phoenix-evals/README.md)
- [tests/integration/client/test_secrets.py](tests/integration/client/test_secrets.py)

</details>



Overview of client libraries available for interacting with Phoenix programmatically, across Python and TypeScript. Links to child pages for each library.

Phoenix provides comprehensive client libraries for programmatic interaction with the platform. These libraries enable developers to instrument applications with OpenTelemetry, manage datasets and experiments, run evaluations, and query trace data without using the web UI. All packages are independently versioned and distributed through PyPI (Python) or NPM (TypeScript) [packages/phoenix-client/README.md:23-36]().

## Ecosystem Architecture

Diagram: Ecosystem Architecture Overview
```mermaid
graph TB
    subgraph "Python Ecosystem"
        PyApp["PythonApplication"] -->|"Instrument spans"| PythonOtel["arize-phoenix-otel"]
        PyApp -->|"Query/mutate data"| PythonClient["arize-phoenix-client"]
        PyApp -->|"Run evaluations"| PythonEvals["arize-phoenix-evals"]
    end
    
    subgraph "TypeScript Ecosystem"
        TSApp["TypeScriptApplication"] -->|"Instrument spans"| TSOtel["@arizeai/phoenix-otel"]
        TSApp -->|"Query/mutate data"| TSClient["@arizeai/phoenix-client"]
        TSApp -->|"Run evaluations"| TSEvals["@arizeai/phoenix-evals"]
        
        TSCLI["@arizeai/phoenix-cli"] -->|"Uses"| TSClient
    end
    
    subgraph "Phoenix Server"
        OTLPIngestion["OTLPIngestion"]
        RESTAPI["RESTAPI"]
        GraphQLAPI["GraphQLAPI"]
    end
    
    PythonOtel -->|"OTLP/HTTP or gRPC"| OTLPIngestion
    TSOtel -->|"OTLP/HTTP or gRPC"| OTLPIngestion
    
    PythonClient -->|"HTTP"| RESTAPI
    TSClient -->|"HTTP"| RESTAPI
    
    PythonClient -.->|"Optional"| GraphQLAPI
    TSClient -.->|"Optional"| GraphQLAPI
```

Sources: [packages/phoenix-client/README.md:23-36](), [js/packages/phoenix-client/package.json:2-15](), [js/packages/phoenix-cli/package.json:2-25]()

---

## 3.1. Python Client (`arize-phoenix-client`)

The `arize-phoenix-client` package provides an interface for interacting with the Phoenix platform via its REST API [packages/phoenix-client/README.md:23-27](). It enables developers to manage datasets, run experiments, analyze traces, and collect feedback programmatically using Python objects and pandas DataFrames [packages/phoenix-client/README.md:27-35]().

For deep technical details, installation options, resource models, Harbor contract testing, and ATIF helpers, see [Python Client (arize-phoenix-client)](#3.1).

Sources: [packages/phoenix-client/README.md:23-35](), [docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx:12-24]()

---

## 3.2. Python OpenTelemetry (`arize-phoenix-otel`)

The `arize-phoenix-otel` package supplies a lightweight wrapper around OpenTelemetry primitives with Phoenix-aware defaults. It simplifies OpenTelemetry configuration via the `register()` function and supports auto-instrumentation for popular AI frameworks.

For detailed configuration parameters, TracerProvider initialization, endpoint inference, and auto-instrumentation setup, see [Python OpenTelemetry (arize-phoenix-otel)](#3.2).

Sources: [packages/phoenix-otel/README.md:25-36]()

---

## 3.3. Python Evaluations (`arize-phoenix-evals`)

The `arize-phoenix-evals` package provides lightweight, composable building blocks for writing and running evaluations on LLM applications. It includes built-in metrics (hallucination detection, toxicity, faithfulness), prompt templates, and adapters for model SDKs like OpenAI, LiteLLM, and LangChain.

For complete evaluation metrics, custom classifier creation, DataFrame evaluation helpers, and the async executor pattern, see [Python Evaluations (arize-phoenix-evals)](#3.3).

Sources: [packages/phoenix-evals/README.md:13-21]()

---

## 3.4. TypeScript Client

The `@arizeai/phoenix-client` package is a type-safe TypeScript/JavaScript client generated from Phoenix's OpenAPI schema [js/packages/phoenix-client/package.json:112-112](). It offers modular entrypoints for projects, prompts, datasets, experiments, spans, sessions, and traces [js/packages/phoenix-client/package.json:39-79]().

For comprehensive usage examples, SDK converters for Vercel AI SDK and OpenAI, and type definitions, see [TypeScript Client](#3.4).

Sources: [js/packages/phoenix-client/package.json:39-112](), [js/packages/phoenix-client/README.md:25-45]()

---

## 3.5. Command Line Interface (CLI)

The command-line tool (`px`/`pxi`) provides administrative capabilities and developer workflows directly from the terminal [js/packages/phoenix-cli/package.json:21-25](). It includes commands for project management, dataset ingestion, prompt versioning, annotations, and the interactive PXI terminal agent [js/packages/phoenix-cli/CHANGELOG.md:18-32]().

For command syntax, configuration profiles, and instrumentation scaffolding, see [Command Line Interface (CLI)](#3.5).

Sources: [js/packages/phoenix-cli/package.json:21-25](), [js/packages/phoenix-cli/CHANGELOG.md:18-32]()

---

## 3.6. MCP Server

The Model Context Protocol server implementation integrates Phoenix directly with AI coding assistants like Claude Desktop and Cursor. It exposes tools for querying projects, traces, spans, sessions, prompts, datasets, and experiments.

For transport configuration, tool coverage details, and setup instructions, see [MCP Server](#3.6).

Sources: [js/packages/phoenix-client/README.md:25-36]()

### Code Entity Mapping

Diagram: Client Library Code Entities and Capabilities
```mermaid
graph LR
    subgraph "Code Entity Space"
        createClient["Client() / createClient()"] --> PhoenixClientClass["PhoenixClient Class"]
        updatePrompt["updatePrompt() / createPrompt()"] --> PromptManagementAPI["PromptManagementAPI"]
        pxi["pxi terminal agent"] --> AgentChatTerminal["AgentChatPanel"]
    end
    
    subgraph "Natural Language Space"
        InitializeSDK["InitializePhoenixSDK"]
        ManagePromptVersions["ManagePromptVersions"]
        InteractiveDebugging["InteractiveDebugging"]
    end
    
    InitializeSDK --> createClient
    ManagePromptVersions --> updatePrompt
    InteractiveDebugging --> pxi
    
    PhoenixClientClass --> "REST v1 Endpoints"
    PromptManagementAPI --> "PATCH /v1/prompts/{prompt_identifier}"
    AgentChatTerminal --> "Phoenix Intelligence (PXI)"
```

Sources: [packages/phoenix-client/src/phoenix/client/client.py:1-50](), [js/packages/phoenix-client/README.md:92-120]()

---

