<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 7 Core Infrastructure & Utilities · fetched 2026-11-19 -->

# Core Infrastructure & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/__init__.py](semantica/__init__.py)
- [semantica/core/orchestrator.py](semantica/core/orchestrator.py)
- [semantica/server.py](semantica/server.py)
- [tests/core/test_build_knowledge_base_repeat.py](tests/core/test_build_knowledge_base_repeat.py)
- [tests/test_server_build.py](tests/test_server_build.py)

</details>



The **Core Infrastructure & Utilities** page provides a high-level overview of the foundational modules that underpin the entire Semantica framework [semantica/core/orchestrator.py:1-25](). This includes the central orchestrator (`Semantica`), configuration management (`ConfigManager`), lifecycle tracking (`LifecycleManager`), plugin and method registries (`PluginRegistry`) [semantica/core/orchestrator.py:38-90](), shared helper utilities and exception hierarchies (`SemanticaError`), and the unified LLM provider abstraction layer. 

As a parent overview page, this section introduces the core services and outlines their responsibilities. For deep technical details, implementation specifics, and advanced usage, please refer to the respective child pages.

---

### Core Architecture Overview

At the heart of semantica's infrastructure is the `Semantica` orchestrator class, which serves as the primary API entry point and coordinates the operation of all major subsystems [semantica/core/orchestrator.py:38-56](). The orchestrator internally manages configuration via `ConfigManager`, tracks system lifecycle using `LifecycleManager`, and supports runtime extensibility through `PluginRegistry` [semantica/core/orchestrator.py:68-91]().

Title: Core Infrastructure Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""Build a Knowledge Base""]
        B[""Check System Health""]
        C[""Run Extraction Pipeline""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Orchestrator["Semantica<br/>[semantica/core/orchestrator.py:38]"]
        Config["ConfigManager<br/>[semantica/core/config_manager.py:1]"]
        Lifecycle["LifecycleManager<br/>[semantica/core/lifecycle.py]"]
        Registry["PluginRegistry<br/>[semantica/core/plugin_registry.py]"]

        Orchestrator -->|loads| Config
        Orchestrator -->|monitors| Lifecycle
        Orchestrator -->|loads custom logic| Registry
    end

    A --> Orchestrator
    B --> Lifecycle
    C --> Orchestrator
```
Sources: [semantica/core/orchestrator.py:38-91](), [semantica/core/config_manager.py:1-30]()

---

## 7.1 Core Orchestrator & Configuration (`semantica.core`)

The core orchestrator module provides the backbone for the entire framework’s execution [semantica/core/orchestrator.py:1-25](). The primary `Semantica` class offers a unified interface to initialize the system, configure modules, manage lifecycle states, and coordinate plugins [semantica/core/orchestrator.py:38-91](). 

The `ConfigManager` supports deep configuration loading and merging from diverse sources including Python dictionaries, YAML/JSON files, and environment variables (`SEMANTICA_` prefix) with priority management [semantica/core/config_manager.py:1-60](). The `LifecycleManager` governs framework states across initialization, execution, shutdown, and error handling phases. Submodule access across the codebase leverages the lazy `_ModuleProxy` pattern implemented in `semantica/__init__.py` [semantica/__init__.py:48-68]().

For comprehensive details on these subsystems, their APIs, and TOML config loading conventions, see [Core Orchestrator & Configuration (semantica.core)](#7.1).

Sources: [semantica/core/orchestrator.py:1-91](), [semantica/core/config_manager.py:1-60](), [semantica/__init__.py:48-68]()

---

## 7.2 Utilities & Shared Infrastructure (`semantica.utils`)

Semantica's utilities module centralizes common helper functions, error abstractions, logging configuration, validators, and progress tracking tools that are used broadly across the codebase [semantica/utils/__init__.py:1-38]().

Title: Utility and Exception Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Clean messy input text""]
        NL2[""Track execution progress""]
        NL3[""Raise configuration error""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Helpers["clean_text() / merge_dicts()<br/>[semantica/utils/helpers.py]"]
        Progress["get_progress_tracker()<br/>[semantica/utils/progress_tracker.py]"]
        Exceptions["ConfigurationError<br/>[semantica/utils/exceptions.py]"]
    end

    NL1 --> Helpers
    NL2 --> Progress
    NL3 --> Exceptions
```
Sources: [semantica/utils/helpers.py:1-40](), [semantica/utils/progress_tracker.py:1-50](), [semantica/utils/exceptions.py:1-40]()

Key utilities include:
- The error hierarchy rooted at `SemanticaError` provides standardized exceptions with rich context for validation, processing, and configuration faults [semantica/utils/exceptions.py:1-60]().
- Progress tracking, accessed via `get_progress_tracker()`, allows components to report operation progress with pluggable backends [semantica/core/orchestrator.py:110-114]().
- Helper functions offer text cleaning (`clean_text`), data formatting, hash generation, and deep dictionary merging (`merge_dicts`) [semantica/utils/helpers.py:1-50]().
- Validators protect system integrity by verifying schema adherence and configuration correctness before actions.

For a detailed exploration of utility functions, error types, validators, logging setup, and progress tracking backends, see [Utilities & Shared Infrastructure (semantica.utils)](#7.2).

Sources: [semantica/utils/helpers.py:1-50](), [semantica/utils/exceptions.py:1-60](), [semantica/core/orchestrator.py:110-114]()

---

## 7.3 LLM Provider Abstraction (`semantica.llms`)

To harness the power of Large Language Models across various cloud and local runtimes, Semantica defines a unified abstraction for LLM providers. This layer supports switching seamlessly between multiple backends—such as OpenAI, Groq, Anthropic, Gemini, Ollama, LiteLLM, DeepSeek, Novita, and HuggingFace—while guaranteeing consistent structured output formats and provenance metadata.

Core features of this abstraction include:
- Structured output enforcement with typed schemas (`generate_with_schema()`) to convert LLM responses directly into graph data.
- Provenance tracking to securely record prompt and response lineage.
- Robust JSON repair mechanisms to recover from malformed or partial outputs, enhancing reliability during semantic extraction.

| Provider       | Implementation          | Role                                  |
|----------------|-------------------------|---------------------------------------|
| OpenAI         | `OpenAIProvider`        | Standard cloud GPT model integration  |
| Groq           | `GroqProvider`          | High-speed local/LPU inference        |
| Anthropic      | `AnthropicProvider`     | Claude series language models         |
| LiteLLM        | `LiteLLMProvider`       | Universal proxy for multi-provider routing |
| Instructor     | Structured extraction   | Guaranteed schema-compliant outputs   |

This abstraction empowers the framework to leverage diverse LLM models suited to specific use cases and deployment constraints without changing downstream code.

For an in-depth discussion of the `LLMProvider` interface, implementations, and helper functions, see [LLM Provider Abstraction (semantica.llms)](#7.3).

Sources: [semantica/core/orchestrator.py:1-46]()

---

By consolidating these foundational services and abstractions, the Core Infrastructure & Utilities layer ensures that all Semantica subsystems operate on a stable, unified platform that supports extensibility, reproducibility, and robustness. For detailed deep-dives into each sub-module, please explore the linked child pages.

---

