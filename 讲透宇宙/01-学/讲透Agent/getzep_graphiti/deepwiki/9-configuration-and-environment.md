<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 9 Configuration and Environment · fetched 2026-11-13 -->

# Configuration and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [graphiti_core/search/search_filters.py](graphiti_core/search/search_filters.py)
- [pyproject.toml](pyproject.toml)
- [tests/llm_client/test_anthropic_client_int.py](tests/llm_client/test_anthropic_client_int.py)
- [tests/llm_client/test_client.py](tests/llm_client/test_client.py)
- [uv.lock](uv.lock)

</details>



This document covers all configuration options, environment variables, and dependency management for Graphiti. It explains how to configure LLM providers, embedders, database connections, and concurrency settings for both direct Python usage and MCP server deployment.

For details on configuring specific database drivers, see [Provider Configuration](#9.3). For environment variable specifics, see [Environment Variables and Settings](#9.1).

## Overview

Graphiti's configuration system supports three sources with decreasing precedence:
1. Command-line arguments (highest priority)
2. Environment variables
3. Configuration files (YAML format)

The system uses Python's `python-dotenv` package to load environment variables from `.env` files [pyproject.toml:19-19]() and supports variable expansion in configuration files. The library is built on `pydantic` [pyproject.toml:14-14]() for robust data validation and configuration modeling, such as the `SearchFilters` [graphiti_core/search/search_filters.py:55-67]() used to parameterize graph queries with temporal and property constraints.

**Sources:** [pyproject.toml:1-105](), [.env.example:1-19](), [graphiti_core/search/search_filters.py:55-67]()

## Configuration Precedence and Loading

```mermaid
graph TB
    subgraph "ConfigurationSources"
        CLI["Command-line Arguments<br/>--llm-provider, --model, etc."]
        ENV["Environment Variables<br/>OPENAI_API_KEY, NEO4J_URI, etc."]
        YAML["config.yaml<br/>Default settings"]
        DOTENV[".env File<br/>Local overrides"]
    end

    DOTENV -->|"python-dotenv"| ENV
    CLI -->|"Override"| ENV
    ENV -->|"Override"| YAML
    
    subgraph "CodeEntitySpace"
        G_CLIENTS["GraphitiClients"]
        LLM_CFG["LLMConfig"]
        EMB_CFG["EmbedderConfig"]
        S_FILTERS["SearchFilters"]
    end

    ENV --> LLM_CFG
    ENV --> EMB_CFG
    YAML --> S_FILTERS
    
    LLM_CFG --> G_CLIENTS
    EMB_CFG --> G_CLIENTS
```

**Configuration Loading Flow**

The system implements configuration precedence where environment variables defined in `.env` or the shell environment override file-based defaults. The `python-dotenv` dependency [pyproject.toml:19-19]() ensures that local development environments can easily manage secrets. 

**Sources:** [pyproject.toml:13-21](), [.env.example:1-19](), [graphiti_core/search/search_filters.py:55-67]()

## Core Dependencies and Package Structure

Graphiti uses a modular dependency structure defined in `pyproject.toml` [pyproject.toml:1-63](). Core dependencies are required for basic graph operations, while specific providers are grouped into optional extras.

```mermaid
graph TB
    subgraph "Core Dependencies"
        PYDANTIC["pydantic>=2.11.5"]
        NEO4J_LIB["neo4j>=5.26.0"]
        OPENAI_LIB["openai>=1.91.0"]
        TENACITY["tenacity>=9.0.0"]
        NUMPY["numpy>=1.0.0"]
        DOTENV["python-dotenv>=1.0.1"]
        POSTHOG["posthog>=3.0.0"]
    end
    
    subgraph "Optional Extras"
        ANTHROPIC["[anthropic]<br/>anthropic>=0.49.0"]
        GROQ["[groq]<br/>groq>=0.2.0"]
        GEMINI["[google-genai]<br/>google-genai>=1.62.0"]
        KUZU["[kuzu]<br/>kuzu>=0.11.3"]
        FALKOR["[falkordb]<br/>falkordb>=1.1.2"]
        VOYAGE["[voyageai]<br/>voyageai>=0.2.3"]
        GLINER["[gliner2]<br/>gliner2>=1.2.0"]
        TRACING["[tracing]<br/>opentelemetry-api"]
        NEPTUNE["[neptune]<br/>langchain-aws"]
    end
    
    CORE["graphiti-core"]
    
    CORE --> PYDANTIC
    CORE --> NEO4J_LIB
    CORE --> OPENAI_LIB
    
    CORE -.->|"extra: anthropic"| ANTHROPIC
    CORE -.->|"extra: falkordb"| FALKOR
    CORE -.->|"extra: kuzu"| KUZU
    CORE -.->|"extra: neptune"| NEPTUNE
```

**Dependency Installation**

Core dependencies are always installed. Optional provider dependencies are installed using extras. The project utilizes `uv` for high-performance dependency resolution and locking, maintaining a detailed `uv.lock` [uv.lock:1-10]() for reproducible environments. Note that the `kuzu` extra is currently deprecated [pyproject.toml:31-32]().

```bash
# Install core only
uv sync

# Install with specific providers
uv sync --extra anthropic --extra falkordb
```

For more details on optional features, see [Dependencies and Optional Features](#9.2).

**Sources:** [pyproject.toml:13-63](), [uv.lock:1-10]()

## Environment Variables Reference

Graphiti relies on several environment variables for provider authentication and system tuning.

| Variable | Description | Used By |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | `OpenAIClient`, `OpenAIEmbedder` |
| `ANTHROPIC_API_KEY` | Anthropic API key | `AnthropicClient` [tests/llm_client/test_anthropic_client_int.py:75-75]() |
| `NEO4J_URI` | Neo4j connection URI | `Neo4jDriver` |
| `FALKORDB_URI` | FalkorDB connection URI | `FalkorDriver` |
| `SEMAPHORE_LIMIT` | Concurrency limit for episode processing | `Graphiti` Core |
| `MAX_REFLEXION_ITERATIONS` | Limit for LLM reasoning loops | Extraction Pipeline |
| `USE_PARALLEL_RUNTIME` | Toggle for parallel processing | Core Runtime |

For a complete list of all supported variables, see [Environment Variables and Settings](#9.1).

**Sources:** [.env.example:1-19](), [tests/llm_client/test_anthropic_client_int.py:73-76]()

## Provider Configuration Objects

The `Graphiti` client is initialized using configuration objects that define the behavior of AI services and databases.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PROMPT["LLM Prompting<br/>Extraction/Summarization"]
        EMBED["Semantic Vectors<br/>Similarity Search"]
        GRAPH["Knowledge Storage<br/>Entities & Relationships"]
    end

    subgraph "Code Entity Space"
        LLM_CLIENT["LLMClient<br/>(AnthropicClient, etc.)"]
        LLM_CFG["LLMConfig"]
        EMB_CLIENT["EmbedderClient"]
        EMB_CFG["EmbedderConfig"]
        G_DRIVER["GraphDriver<br/>(Neo4jDriver, FalkorDriver)"]
        G_CLIENTS["GraphitiClients"]
    end

    PROMPT --> LLM_CLIENT
    LLM_CFG --> LLM_CLIENT
    EMBED --> EMB_CLIENT
    EMB_CFG --> EMB_CLIENT
    GRAPH --> G_DRIVER
    
    LLM_CLIENT --> G_CLIENTS
    EMB_CLIENT --> G_CLIENTS
```

**Configuration to Runtime Objects**

Configuration classes like `LLMConfig` [tests/llm_client/test_client.py:18-18]() define parameters for AI providers. These are passed to the `Graphiti` constructor along with a `GraphDriver` implementation. Provider-specific clients like `AnthropicClient` [tests/llm_client/test_anthropic_client_int.py:24-24]() consume these configurations to manage authentication and model parameters. Advanced search behaviors are controlled via models like `SearchFilters` [graphiti_core/search/search_filters.py:55-67](), which provide structured filtering for temporal and property-based queries using `ComparisonOperator` [graphiti_core/search/search_filters.py:27-36]().

For implementation details and code examples, see [Provider Configuration](#9.3).

**Sources:** [tests/llm_client/test_anthropic_client_int.py:24-48](), [pyproject.toml:27-41](), [graphiti_core/search/search_filters.py:27-67](), [tests/llm_client/test_client.py:18-18]()

## Telemetry and Observability

Graphiti includes an anonymous telemetry system using `posthog` [pyproject.toml:20-20]() and supports distributed tracing via OpenTelemetry [pyproject.toml:41-41]().

- **Telemetry:** Enabled by default, can be disabled via `GRAPHITI_TELEMETRY_ENABLED`.
- **Tracing:** Requires the `[tracing]` extra [pyproject.toml:41-41]() and provides visibility into LLM calls and database queries via `opentelemetry-sdk` [pyproject.toml:65-65]().

For details on configuring observability, see [Environment Variables and Settings](#9.1).

**Sources:** [pyproject.toml:20-20](), [pyproject.toml:41-41](), [pyproject.toml:65-65]()

---

