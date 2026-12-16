<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pydantic-ai-runner.lock](.github/scripts/pydantic-ai-runner.lock)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [clai/pyproject.toml](clai/pyproject.toml)
- [docs/coding-agent-skills.md](docs/coding-agent-skills.md)
- [docs/durable_execution/overview.md](docs/durable_execution/overview.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/logfire.md](docs/logfire.md)
- [docs/production.md](docs/production.md)
- [examples/pyproject.toml](examples/pyproject.toml)
- [pydantic_ai_slim/pydantic_ai/_instrumentation.py](pydantic_ai_slim/pydantic_ai/_instrumentation.py)
- [pydantic_ai_slim/pydantic_ai/_otel_messages.py](pydantic_ai_slim/pydantic_ai/_otel_messages.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py](pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py)
- [pydantic_ai_slim/pydantic_ai/models/fallback.py](pydantic_ai_slim/pydantic_ai/models/fallback.py)
- [pydantic_ai_slim/pydantic_ai/models/instrumented.py](pydantic_ai_slim/pydantic_ai/models/instrumented.py)
- [pydantic_ai_slim/pydantic_ai/models/wrapper.py](pydantic_ai_slim/pydantic_ai/models/wrapper.py)
- [pydantic_ai_slim/pyproject.toml](pydantic_ai_slim/pyproject.toml)
- [pydantic_evals/pyproject.toml](pydantic_evals/pyproject.toml)
- [pydantic_graph/pyproject.toml](pydantic_graph/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_fallback.py](tests/models/test_fallback.py)
- [tests/models/test_instrumented.py](tests/models/test_instrumented.py)
- [tests/test_instrumentation_content_redaction.py](tests/test_instrumentation_content_redaction.py)
- [tests/test_logfire.py](tests/test_logfire.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level introduction to Pydantic AI, its architecture, package structure, and core concepts. As a parent page, it introduces high-level architectural concepts and links out to detailed child pages for specific subsystems. For detailed information, see the following child pages:

- [Package Structure and Organization](#1.1) — Detail the workspace packages (`pydantic-ai`, `pydantic-ai-slim`, `pydantic-graph`, `pydantic-evals`, `clai`, `pydantic-ai-harness`, `pydantic-clai2`, `examples`) and their dependencies.
- [Installation and Dependencies](#1.2) — Explain installation options (slim, standard, all-extras), optional dependency groups, and dependency management with `uv`.
- [Project Philosophy and Contribution Guidelines](#1.3) — Describe the project's commitment to quality, type safety, modern Python practices, and contribution standards including the `agent_docs` coding guidelines.

Sources: [docs/index.md:9-46](), [pyproject.toml:98-118]()

## What is Pydantic AI

Pydantic AI is a production-grade, provider-agnostic GenAI agent framework and LLM library for Python. Built by the team behind Pydantic, it brings the ergonomic design of FastAPI to the world of LLMs, leveraging Pydantic V2 for robust validation and full type safety [docs/index.md:9-14](), [README.md:20-27]().

**Key Design Principles:**

- **Model-Agnostic**: Supports virtually every major model and provider (OpenAI, Anthropic, Gemini, DeepSeek, Groq, etc.) via a unified interface [docs/index.md:22-24](), [README.md:26-28]().
- **Type Safety**: Designed for maximum IDE context and static type checking, moving entire classes of errors from runtime to write-time [docs/index.md:28-30](), [README.md:26-28]().
- **Seamless Observability**: Tightly integrates with [Pydantic Logfire](https://pydantic.dev/logfire) and OpenTelemetry for real-time debugging, tracing, and cost tracking [docs/index.md:25-27](), [docs/logfire.md:22-31]().
- **Durable Execution**: Support for preserving agent progress across restarts and handling long-running workflows via Temporal, DBOS, or Prefect [docs/index.md:43-45](), [README.md:26-30]().
- **Structured Output**: Powerful streaming of structured data with immediate Pydantic validation [docs/index.md:46-48](), [README.md:26-30]().
- **Composable Capabilities**: Build agents from reusable units that bundle tools, hooks, instructions, and model settings [docs/index.md:34-36](), [README.md:26-30]().

Sources: [docs/index.md:9-52](), [pyproject.toml:13-47](), [pydantic_ai_slim/pyproject.toml:13-48](), [README.md:20-33]()

## Monorepo Package Structure

Pydantic AI is organized as a `uv` workspace monorepo containing several distinct Python packages [pyproject.toml:98-118](), [uv.lock:37-47]().

### Monorepo Package Relationships
```mermaid
graph TD
    subgraph "Main Packages"
        PYDANTIC_AI["pydantic-ai"]
        SLIM["pydantic-ai-slim"]
        GRAPH["pydantic-graph"]
        EVALS["pydantic-evals"]
        CLAI["clai"]
        EXAMPLES["pydantic-ai-examples"]
        HARNESS["pydantic-ai-harness"]
        CLAI2["pydantic-clai2"]
    end
    
    subgraph "Package Relationships"
        PYDANTIC_AI -->|"bundles"| SLIM
        PYDANTIC_AI -->|"bundles"| GRAPH
        PYDANTIC_AI -->|"bundles"| EVALS
        PYDANTIC_AI -->|"bundles"| CLAI
        PYDANTIC_AI -->|"bundles"| EXAMPLES
        PYDANTIC_AI -->|"bundles"| HARNESS
        PYDANTIC_AI -->|"bundles"| CLAI2
        
        SLIM -->|"depends on"| GRAPH
        EVALS -->|"depends on"| SLIM
        CLAI -->|"depends on"| SLIM
        EXAMPLES -->|"depends on"| SLIM
        EXAMPLES -->|"depends on"| EVALS
        HARNESS -->|"depends on"| SLIM
        CLAI2 -->|"depends on"| HARNESS
    end
    
    subgraph "Core Dependencies (pydantic-ai-slim)"
        ANYIO["anyio>=4.7.0"]
        GRIFFELIB["griffelib>=2.0"]
        HTTPX["httpx2>=2.7"]
        PYDANTIC["pydantic>=2.12"]
        OPENTELEMETRY_API["opentelemetry-api>=1.28.0"]
        TYPING_INSPECTION["typing-inspection>=0.4.0"]
        GENAI_PRICES["genai-prices>=0.2.3"]
    end
    
    SLIM -->|"requires"| ANYIO
    SLIM -->|"requires"| GRIFFELIB
    SLIM -->|"requires"| HTTPX
    SLIM -->|"requires"| PYDANTIC
    SLIM -->|"requires"| OPENTELEMETRY_API
    SLIM -->|"requires"| TYPING_INSPECTION
    SLIM -->|"requires"| GENAI_PRICES
```
Sources: [uv.lock:37-47](), [pyproject.toml:98-118](), [pydantic_ai_slim/pyproject.toml:57-70]()

For complete details on workspace layout, package dependencies, and optional dependency resolution, see [Package Structure and Organization](#1.1).

Sources: [pyproject.toml:98-118](), [pydantic_ai_slim/pyproject.toml:57-70]()

## Core Architecture Components

The architecture bridges the gap between high-level natural language intent and structured code execution using specialized abstractions.

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_PROMPT["UserPromptPart"]
        INSTRUCTIONS["SystemPromptPart"]
        THINKING["ThinkingPart"]
        MESSAGE_HISTORY["ModelMessage"]
    end

    subgraph "Code Entity Space"
        AGENT_CLASS["Agent"]
        MODEL_ABSTRACT["AbstractModel"]
        TOOL_DEFINITION["ToolDefinition"]
        RUN_CONTEXT["RunContext"]
        MODEL_REQUEST_PARAMS["ModelRequestParameters"]
        MODEL_MESSAGES["ModelMessage types"]
        PYDANTIC_VALIDATION["Pydantic validation"]
    end

    USER_PROMPT -->|"encoded_as"| MODEL_MESSAGES
    INSTRUCTIONS -->|"configure"| AGENT_CLASS
    THINKING -->|"influence"| MODEL_REQUEST_PARAMS
    MESSAGE_HISTORY -->|"managed_by"| AGENT_CLASS

    AGENT_CLASS -->|"orchestrates"| MODEL_MESSAGES
    AGENT_CLASS -->|"uses"| MODEL_ABSTRACT
    AGENT_CLASS -->|"executes"| TOOL_DEFINITION
    AGENT_CLASS -->|"provides"| RUN_CONTEXT
    AGENT_CLASS -->|"generates"| MODEL_REQUEST_PARAMS
    MODEL_ABSTRACT -->|"processes"| MODEL_REQUEST_PARAMS
    MODEL_ABSTRACT -->|"returns"| MODEL_MESSAGES
    MODEL_MESSAGES -->|"validated_by"| PYDANTIC_VALIDATION
    TOOL_DEFINITION -->|"validated_by"| PYDANTIC_VALIDATION
```
Sources: [pydantic_ai_slim/pydantic_ai/models/instrumented.py:37-68]()

**Key Code Entities:**

1.  **Agent (`Agent`)**: The central orchestrator managing tools, instructions, and model interaction.
2.  **Model (`AbstractModel`)**: An abstract base class defining how to communicate with LLM providers [pydantic_ai_slim/pydantic_ai/models/instrumented.py:57-67]().
3.  **ModelMessage (`ModelMessage`)**: The core abstraction for conversation history, including `ModelRequest` and `ModelResponse` [pydantic_ai_slim/pydantic_ai/models/instrumented.py:43-47]().
4.  **RunContext (`RunContext`)**: Provides access to dependencies and state within tools and dynamic instructions [pydantic_ai_slim/pydantic_ai/models/instrumented.py:35]().
5.  **ModelRequestParameters**: Configuration for a model request, covering tools, output modes, and instructions [pydantic_ai_slim/pydantic_ai/models/instrumented.py:64]().

Sources: [pydantic_ai_slim/pydantic_ai/models/instrumented.py:33-68]()

## Execution Flow

Agent execution bridges natural language requests with structured control loops and code validation.

### Conversation Execution Flow: Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PROMPT["User prompt and conversational queries"]
        NL_INSTRUCTION["System prompt and behavioral guidelines"]
    end

    subgraph "Code Entity Space"
        AGENT_RUN["Agent.run"]
        REQ_PARAMS["ModelRequestParameters"]
        MODEL_REQ["ModelRequest"]
        LLM_CALL["AbstractModel.request"]
        TOOL_EXEC["FunctionToolset"]
        MODEL_RESP["ModelResponse"]
        VAL_PIPE["Pydantic validation"]
    end

    NL_PROMPT -->|"triggers"| AGENT_RUN
    NL_INSTRUCTION -->|"configures"| REQ_PARAMS
    AGENT_RUN -->|"constructs"| MODEL_REQ
    MODEL_REQ -->|"sent_via"| LLM_CALL
    LLM_CALL -->|"yields"| MODEL_RESP
    MODEL_RESP -->|"contains_tool_call"| TOOL_EXEC
    TOOL_EXEC -->|"returns_tool_result"| MODEL_REQ
    MODEL_RESP -->|"contains_final_output"| VAL_PIPE
```
Sources: [tests/test_logfire.py:43-51](), [pydantic_ai_slim/pydantic_ai/models/instrumented.py:37-67]()

**Execution Loop Steps:**
1.  **Initialization**: The `Agent` is configured with a `Model` and optional static instructions [docs/index.md:81-84]().
2.  **Run Initiation**: Calling `agent.run()` or `agent.run_sync()` triggers the internal execution cycle.
3.  **Loop**: History and instructions are compiled into `ModelRequest` [pydantic_ai_slim/pydantic_ai/models/instrumented.py:44]() and sent to the LLM via the unified `AbstractModel` interface. Tool calls trigger registered Python functions with dependency injection via `RunContext` [tests/test_logfire.py:48]().
4.  **Validation**: Final outputs are validated against the defined Pydantic schema [docs/index.md:18-20]().

For details on the execution loop, see [Execution Flow and State Management](#2.2).

Sources: [docs/index.md:74-91](), [pydantic_ai_slim/pydantic_ai/models/instrumented.py:37-67](), [tests/test_logfire.py:43-52]()

## Installation Overview

Pydantic AI provides flexible installation paths depending on your requirements, managed via `uv`:

-   **Standard**: `pip install pydantic-ai` — Includes core packages and libraries for OpenAI, Anthropic, Google, and key integrations like Logfire and MCP [pyproject.toml:50-54]().
-   **Slim**: `pip install pydantic-ai-slim` — Minimal footprint; add specific providers or features via extras (e.g., `[openai]`, `[bedrock]`, `[temporal]`) [pydantic_ai_slim/pyproject.toml:72-144]().
-   **Examples**: `pip install pydantic-ai[examples]` — Includes usage examples and scripts [pyproject.toml:56]().

Refer to [Installation and Dependencies](#1.2) for a complete list of extras and dependency groups.

Sources: [pyproject.toml:50-88](), [pydantic_ai_slim/pyproject.toml:72-144]()

## Project Philosophy and Contribution Guidelines

Pydantic AI prioritizes **Type Safety**, **Observability**, and **Extensibility**. It avoids hidden magic by favoring explicit dependency injection via `RunContext` and clear separation between model logic and agent orchestration. It is designed to be "FastAPI for Agents", moving entire classes of errors from runtime to development time [docs/index.md:13-52]().

For more about coding standards, AI-assisted development, testing infrastructure, and contribution guidelines, see [Project Philosophy and Contribution Guidelines](#1.3).

Sources: [docs/index.md:13-52](), [.github/workflows/ci.yml:1-68]()

---

