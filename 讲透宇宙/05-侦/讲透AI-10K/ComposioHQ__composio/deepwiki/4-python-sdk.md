<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 4 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/anthropic/pyproject.toml](python/providers/anthropic/pyproject.toml)
- [python/providers/anthropic/setup.py](python/providers/anthropic/setup.py)
- [python/providers/crewai/pyproject.toml](python/providers/crewai/pyproject.toml)
- [python/providers/crewai/setup.py](python/providers/crewai/setup.py)
- [python/providers/gemini/pyproject.toml](python/providers/gemini/pyproject.toml)
- [python/providers/gemini/setup.py](python/providers/gemini/setup.py)
- [python/providers/google/pyproject.toml](python/providers/google/pyproject.toml)
- [python/providers/google/setup.py](python/providers/google/setup.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/providers/langchain/pyproject.toml](python/providers/langchain/pyproject.toml)
- [python/providers/langchain/setup.py](python/providers/langchain/setup.py)
- [python/providers/openai/pyproject.toml](python/providers/openai/pyproject.toml)
- [python/providers/openai/setup.py](python/providers/openai/setup.py)
- [python/providers/openai_agents/pyproject.toml](python/providers/openai_agents/pyproject.toml)
- [python/providers/openai_agents/setup.py](python/providers/openai_agents/setup.py)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)

</details>



The Composio Python SDK provides a unified interface for integrating AI agents with external tools and services. This page introduces the Python SDK architecture, uv workspace layout, dual build configuration, and Python compatibility.

For detailed implementation information, see the following child pages:
- [Core Package (composio)](#4.1) — Deep dive into the composio core package, SDK initialization, models layer, types, exceptions and telemetry
- [Provider Packages](#4.2) — Python provider packages (`langchain`, `openai`, `crewai`, `anthropic`, `gemini`, `google_adk`, `autogen`, `langgraph`, `llamaindex`, `typesafe`) and the agentic/non-agentic provider base classes
- [Tools Management & Execution](#4.3) — Python Tools class API, `tool.get()` filtering, `execute()`, schema conversion utilities, custom tools registration, and `proxy()`
- [Authentication & Connected Accounts](#4.4) — Python ConnectedAccounts API, `initiate()` vs `link()`, AuthScheme helpers, ConnectionRequest polling, auth configs and multi-account management
- [File Handling System](#4.5) — Python FileHelper, schema analysis for `file_uploadable` fields, S3 upload/download, safe path guardrails and session files
- [Build, Testing & Distribution](#4.6) — `uv build`, dual `pyproject.toml`/`setup.py` configuration, noxfile and Makefile tasks, provider scaffolding scripts, and PyPI publishing

---

## Package Ecosystem & Python Compatibility

The Python SDK is distributed as a core package (`composio`) alongside various provider-specific packages. All packages use synchronized versioning (`0.31.0`) and target Python `>=3.11,<3.16` as specified in their configuration files [python/providers/crewai/setup.py:9-21](), [python/providers/openai/pyproject.toml:3-6]().

### Core and Provider Packages

| Package | Purpose | Key Requirements / Dependencies |
|---------|---------|---------------------------------|
| `composio` | Core SDK functionality, models, and execution layer | `pydantic>=2.6.4`, Python `>=3.11,<3.16` |
| `composio-openai` | OpenAI integration provider | `openai>=2.48.0,<4`, `composio` [python/providers/openai/setup.py:24]() |
| `composio-anthropic` | Anthropic Claude integration provider | `anthropic>=0.120.0,<3`, `composio` [python/providers/anthropic/setup.py:24]() |
| `composio-langchain` | LangChain integration provider | `langchain>=1.3.14,<2.0.0`, `composio` [python/providers/langchain/setup.py:24]() |
| `composio-crewai` | CrewAI integration provider | `crewai>=1.15.7,<2.0.0`, `composio` [python/providers/crewai/setup.py:22]() |
| `composio-gemini` | Google Gemini integration provider | `google-genai>=2.14.0,<3`, `composio` [python/providers/gemini/setup.py:25]() |
| `composio-google` | Google Cloud Vertex AI / AI Platform | `google-cloud-aiplatform>=1.162.0,<3`, `composio` [python/providers/google/setup.py:25]() |
| `composio-openai-agents` | OpenAI Agents typed tools provider | `openai-agents>=0.18.3,<1`, `composio` [python/providers/openai_agents/setup.py:25]() |

Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/openai/pyproject.toml:1-18](), [python/providers/anthropic/pyproject.toml:1-18](), [python/providers/langchain/pyproject.toml:1-18](), [python/providers/google/setup.py:1-29]()

---

## Architecture & Component Overview

The Python SDK follows a modular design pattern anchored by the main `Composio` client class, which delegates domain-specific duties to manager models such as `Tools`, `Toolkits`, `Triggers`, `AuthConfigs`, `ConnectedAccounts`, and `ToolRouter`.

Diagram: Python SDK Architecture & Manager Layout

```mermaid
graph TB
    subgraph "Python SDK Distribution"
        CORE["composio<br/>Core Package<br/>pyproject.toml"]
        PROV_OPENAI["composio-openai<br/>python/providers/openai/setup.py"]
        PROV_ANTHROPIC["composio-anthropic<br/>python/providers/anthropic/setup.py"]
        PROV_CREWAI["composio-crewai<br/>python/providers/crewai/setup.py"]
        PROV_LANGCHAIN["composio-langchain<br/>python/providers/langchain/setup.py"]
        PROV_GEMINI["composio-gemini<br/>python/providers/gemini/setup.py"]
        PROV_GOOGLE["composio-google<br/>python/providers/google/setup.py"]
    end

    subgraph "Core SDK Entities"
        SDK_CLIENT["Composio<br/>python/composio/sdk.py"]
        TOOLS_MGR["Tools<br/>python/composio/core/models/base.py"]
        TELEMETRY["Telemetry<br/>python/composio/core/models/_telemetry.py"]
    end

    PROV_OPENAI -. "depends on" .-> CORE
    PROV_ANTHROPIC -. "depends on" .-> CORE
    PROV_CREWAI -. "depends on" .-> CORE
    PROV_LANGCHAIN -. "depends on" .-> CORE
    PROV_GEMINI -. "depends on" .-> CORE
    PROV_GOOGLE -. "depends on" .-> CORE

    SDK_CLIENT --> TOOLS_MGR
    SDK_CLIENT --> TELEMETRY
```

Sources: [python/composio/sdk.py:1-1](), [python/composio/core/models/base.py:1-1](), [python/composio/core/models/_telemetry.py:1-1](), [python/providers/crewai/setup.py:1-24]()

---

## Summary of Sub-Topics

### Core Package (`composio`)
The foundational package responsible for client initialization, configuration management, HTTP transport, core models, typing, exception handling, and telemetry tracking. For details, see [Core Package (composio)](#4.1).
Sources: [python/composio/core/models/base.py:1-1](), [python/composio/core/models/_telemetry.py:1-1]()

### Provider Packages
Adapters bridging framework-specific agent architectures (e.g., LangChain, OpenAI, CrewAI, Anthropic, Gemini, Google ADK, AutoGen, LangGraph, LlamaIndex, Typesafe) to Composio's uniform tool representation. For details, see [Provider Packages](#4.2).
Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/langchain/setup.py:1-24](), [python/providers/openai/setup.py:1-26]()

### Tools Management & Execution
Tools API supporting tool discovery, filtering via `tool.get()`, schema translation utilities, local/custom tool registration, and execution handling. For details, see [Tools Management & Execution](#4.3).
Sources: [python/examples/tools.py:1-1]()

### Authentication & Connected Accounts
Management of user authentication states, auth configs, OAuth flows via `initiate()` vs `link()`, and ConnectionRequest polling. For details, see [Authentication & Connected Accounts](#4.4).
Sources: [python/composio/sdk.py:1-1]()

### File Handling System
Automatic or manual schema-driven file uploads/downloads, integration with object storage (S3), and robust file protection guardrails. For details, see [File Handling System](#4.5).
Sources: [python/composio/sdk.py:1-1]()

### Build, Testing & Distribution
Dual `pyproject.toml` and `setup.py` packaging configuration, `uv build` pipelines, Nox automation, and distribution workflows. For details, see [Build, Testing & Distribution](#4.6).
Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/crewai/pyproject.toml:1-21]()

---

