<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [mem0-ts/package.json](mem0-ts/package.json)
- [mem0-ts/pnpm-lock.yaml](mem0-ts/pnpm-lock.yaml)
- [mem0-ts/src/oss/package.json](mem0-ts/src/oss/package.json)
- [mem0-ts/src/oss/src/config/manager.ts](mem0-ts/src/oss/src/config/manager.ts)
- [mem0-ts/src/oss/src/index.ts](mem0-ts/src/oss/src/index.ts)
- [mem0-ts/src/oss/src/types/index.ts](mem0-ts/src/oss/src/types/index.ts)
- [mem0-ts/src/oss/src/utils/factory.ts](mem0-ts/src/oss/src/utils/factory.ts)
- [mem0-ts/src/oss/tests/config-manager.test.ts](mem0-ts/src/oss/tests/config-manager.test.ts)
- [mem0-ts/src/oss/tests/factory.unit.test.ts](mem0-ts/src/oss/tests/factory.unit.test.ts)
- [mem0-ts/src/oss/tests/vector-stores-compat.test.ts](mem0-ts/src/oss/tests/vector-stores-compat.test.ts)
- [mem0-ts/tsup.config.ts](mem0-ts/tsup.config.ts)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the architectural patterns, factory implementations, and configuration subsystems that power Mem0 across both Python and TypeScript codebases. It details how runtime component instantiation, dynamic loading, and extensible provider registries operate.

For a deep dive into provider factories, see [Factory Pattern and Component System](#2.1). For details on supported backends, see [Provider Ecosystem](#2.2). For configuration rules and normalization, see [Configuration System](#2.3).

## Factory Pattern and Component System

Mem0 uses a factory pattern to decouple core memory orchestration logic from provider-specific implementations. The `LlmFactory`, `EmbedderFactory`, and `VectorStoreFactory` classes handle the dynamic loading and configuration mapping of external dependencies [mem0/utils/factory.py:35-157](). 

In Python, factories leverage `importlib` via `load_class()` to instantiate modules on demand [mem0/utils/factory.py:29-32](). In TypeScript, factories utilize registry maps and static imports [mem0-ts/src/oss/src/utils/factory.ts:76-152]().

### Component Instantiation and Code Entities

The diagram below maps natural language component concepts to their concrete code entities in the Python and TypeScript repositories.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLMComp["LLM Component"]
        EmbedderComp["Embedding Component"]
        VectorComp["Vector Store Component"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LlmFac["LlmFactory<br/>mem0/utils/factory.py:35"]
        EmbedFac["EmbedderFactory<br/>mem0/utils/factory.py:152"]
        VectorFac["VectorStoreConfig<br/>mem0/vector_stores/configs.py:6"]
    end

    LLMComp --> LlmFac
    EmbedderComp --> EmbedFac
    VectorComp --> VectorFac
```
Sources: [mem0/utils/factory.py:29-157](), [mem0/vector_stores/configs.py:6-68](), [mem0-ts/src/oss/src/utils/factory.ts:76-152]()

For detailed implementation of `LlmFactory`, `EmbedderFactory`, `VectorStoreFactory`, `RerankerFactory`, and `HistoryManagerFactory`, refer to [Factory Pattern and Component System](#2.1).

Sources: [mem0/utils/factory.py:35-157](), [mem0/vector_stores/configs.py:6-68]()

## Provider Ecosystem

Mem0 supports a vast ecosystem of modular providers across multiple categories, including LLMs, embedders, vector stores, and rerankers. This decoupling allows applications to swap out backing technologies (e.g., transitioning from Qdrant to Pinecone or OpenAI to Anthropic) with minimal configuration changes.

Optional dependencies are categorized in project definitions, enabling lightweight core installations with modular extensions for vector databases and heavy NLP packages [pyproject.toml:27-77]().

### Provider Ecosystem Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLMProv["LLM Providers"]
        VectorProv["Vector Store Providers"]
        EmbedProv["Embedding Providers"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LlmCfg["BaseLlmConfig / OpenAIConfig<br/>mem0/utils/factory.py:35"]
        VectorCfg["VectorStoreConfig<br/>mem0/vector_stores/configs.py:6"]
        EmbedCfg["BaseEmbedderConfig<br/>mem0/utils/factory.py:152"]
    end

    LLMProv --> LlmCfg
    VectorProv --> VectorCfg
    EmbedProv --> EmbedCfg
```
Sources: [pyproject.toml:27-77](), [mem0/utils/factory.py:152-157](), [mem0/vector_stores/configs.py:13-39]()

For a comprehensive catalog of supported providers and their specific configuration flags, see [Provider Ecosystem](#2.2).

Sources: [pyproject.toml:27-77](), [mem0/utils/factory.py:152-157](), [mem0/vector_stores/configs.py:13-39]()

## Configuration System

The configuration system relies on Pydantic models in Python and Zod schemas in TypeScript to validate user inputs, enforce defaults, and normalize configuration parameters. The `VectorStoreConfig` class uses model validators to dynamically route configuration payloads to provider-specific classes like `QdrantConfig` or `ChromaDbConfig` [mem0/vector_stores/configs.py:41-68]().

Configuration precedence rules handle environment variables, explicit dictionary inputs, and class instances, ensuring smooth initialization across CLI, SDK, and server deployments.

For deep dives into `MemoryConfig`, `ConfigManager`, environment variable parsing, and snake_case normalization, see [Configuration System](#2.3).

Sources: [mem0/vector_stores/configs.py:41-68]()

---

