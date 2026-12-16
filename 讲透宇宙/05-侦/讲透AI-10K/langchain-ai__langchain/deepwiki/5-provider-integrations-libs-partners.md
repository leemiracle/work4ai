<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 5 Provider Integrations (libs/partners) · fetched 2026-11-19 -->

# Provider Integrations (libs/partners)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/anthropic/Makefile](libs/partners/anthropic/Makefile)
- [libs/partners/anthropic/README.md](libs/partners/anthropic/README.md)
- [libs/partners/chroma/Makefile](libs/partners/chroma/Makefile)
- [libs/partners/chroma/pyproject.toml](libs/partners/chroma/pyproject.toml)
- [libs/partners/chroma/uv.lock](libs/partners/chroma/uv.lock)
- [libs/partners/deepseek/Makefile](libs/partners/deepseek/Makefile)
- [libs/partners/deepseek/README.md](libs/partners/deepseek/README.md)
- [libs/partners/exa/Makefile](libs/partners/exa/Makefile)
- [libs/partners/fireworks/Makefile](libs/partners/fireworks/Makefile)
- [libs/partners/fireworks/README.md](libs/partners/fireworks/README.md)
- [libs/partners/groq/Makefile](libs/partners/groq/Makefile)
- [libs/partners/groq/README.md](libs/partners/groq/README.md)
- [libs/partners/huggingface/Makefile](libs/partners/huggingface/Makefile)
- [libs/partners/huggingface/README.md](libs/partners/huggingface/README.md)
- [libs/partners/huggingface/pyproject.toml](libs/partners/huggingface/pyproject.toml)
- [libs/partners/huggingface/uv.lock](libs/partners/huggingface/uv.lock)
- [libs/partners/mistralai/Makefile](libs/partners/mistralai/Makefile)
- [libs/partners/mistralai/README.md](libs/partners/mistralai/README.md)
- [libs/partners/mistralai/pyproject.toml](libs/partners/mistralai/pyproject.toml)
- [libs/partners/mistralai/uv.lock](libs/partners/mistralai/uv.lock)
- [libs/partners/nomic/Makefile](libs/partners/nomic/Makefile)
- [libs/partners/nomic/pyproject.toml](libs/partners/nomic/pyproject.toml)
- [libs/partners/nomic/uv.lock](libs/partners/nomic/uv.lock)
- [libs/partners/ollama/Makefile](libs/partners/ollama/Makefile)
- [libs/partners/ollama/README.md](libs/partners/ollama/README.md)
- [libs/partners/openai/Makefile](libs/partners/openai/Makefile)
- [libs/partners/openai/README.md](libs/partners/openai/README.md)
- [libs/partners/perplexity/README.md](libs/partners/perplexity/README.md)
- [libs/partners/qdrant/Makefile](libs/partners/qdrant/Makefile)
- [libs/partners/qdrant/pyproject.toml](libs/partners/qdrant/pyproject.toml)
- [libs/partners/qdrant/uv.lock](libs/partners/qdrant/uv.lock)
- [libs/partners/xai/Makefile](libs/partners/xai/Makefile)
- [libs/partners/xai/README.md](libs/partners/xai/README.md)

</details>



## Purpose and Scope
This section provides a high-level overview of the partner integration packages located under `libs/partners/` in the LangChain monorepo. These packages decouple third-party model, vector store, and tool provider SDKs from `langchain-core` and runtime packages, enabling independent versioning, releasing, and dependency management.

As a parent page, this section covers high-level architecture, shared conventions, conformance testing, and provider mapping. For deep technical details, refer to the child pages:
- [OpenAI Integration](#5.1) — ChatOpenAI/BaseChatOpenAI, Chat Completions vs Responses API, _compat output versions, client utils, Codex, embeddings and LLMs.
- [Anthropic Integration](#5.2) — ChatAnthropic message formatting, beta headers, built-in tools, caching, output parsers.
- [OpenAI-Compatible Providers](#5.3) — Groq, Fireworks, DeepSeek, xAI, Perplexity, OpenRouter chat models and their compat layers.
- [Local and Open-Source Providers](#5.4) — Ollama and HuggingFace chat models, LLMs, embeddings and pipelines.
- [Mistral AI Integration](#5.5) — ChatMistralAI and Mistral embeddings.
- [Vector Stores and Retrieval Partners](#5.6) — Chroma, Qdrant, Nomic embeddings, Exa retrievers/tools.
- [Typesafe Partner Package](#5.7) — langchain-typesafe classifier, client, experimental model router and auto-mode middleware.

Sources:
- `libs/partners/chroma/pyproject.toml:8`

---

## 1. Overview of Partner Package Architecture

Partner packages in `libs/partners/` follow a uniform layout powered by Hatchling [libs/partners/chroma/pyproject.toml:1-3]() and managed using the `uv` tool. Each provider package defines its own `pyproject.toml` configuration, specifying dependency constraints, development tools, and test dependencies while relying on common core abstractions in `langchain-core` [libs/partners/chroma/pyproject.toml:23-28](). Conformance tests are shared across packages by leveraging `langchain-tests` for quality assurance [libs/partners/chroma/pyproject.toml:51]().

The packages are versioned and released independently but depend on `langchain-core` for fundamental interfaces like chat models, embeddings, and vector stores.

Title: "Partner Package Dependency Graph"
```mermaid
graph TD
    subTypesafe["libs/partners/typesafe"]
    subChroma["libs/partners/chroma"]
    subMistralAI["libs/partners/mistralai"]
    subHuggingFace["libs/partners/huggingface"]
    subFireworks["libs/partners/fireworks"]
    subGroq["libs/partners/groq"]
    subOpenAI["libs/partners/openai"]
    subPerplexity["libs/partners/perplexity"]
    subQdrant["libs/partners/qdrant"]
    subNomic["libs/partners/nomic"]

    Core["libs/core (langchain-core)"]
    Tests["libs/standard-tests (langchain-tests)"]

    subOpenAI -->|depends on| Core
    subGroq -->|depends on| Core
    subFireworks -->|depends on| Core
    subHuggingFace -->|depends on| Core
    subMistralAI -->|depends on| Core
    subChroma -->|depends on| Core
    subTypesafe -->|depends on| Core
    subPerplexity -->|depends on| Core
    subQdrant -->|depends on| Core
    subNomic -->|depends on| Core

    subOpenAI -.->|tested via| Tests
    subGroq -.->|tested via| Tests
    subFireworks -.->|tested via| Tests
    subHuggingFace -.->|tested via| Tests
    subMistralAI -.->|tested via| Tests
    subChroma -.->|tested via| Tests
    subTypesafe -.->|tested via| Tests
    subPerplexity -.->|tested via| Tests
    subQdrant -.->|tested via| Tests
    subNomic -.->|tested via| Tests
```

Sources:  
- `libs/partners/chroma/pyproject.toml:23-28`  
- `libs/partners/huggingface/pyproject.toml:25-29`  
- `libs/partners/qdrant/pyproject.toml:24-28`  
- `libs/partners/nomic/pyproject.toml:24-28`  

---

## 2. Child Pages and Integration Index

The `libs/partners/` directory houses specialized integration packages tailored to different third-party providers, each implementing models, embeddings, clients, tools, or vector store connectors that conform to LangChain's core interfaces.

### 5.1 OpenAI Integration  
This package encapsulates primary OpenAI chat model classes such as `ChatOpenAI` and `BaseChatOpenAI`. It handles differences between Chat Completions and Responses API, supports multiple output compatibility versions, client utilities, Codex models, embeddings, and LLM wrappers.  
For details, see [OpenAI Integration](#5.1).

### 5.2 Anthropic Integration  
Focused on the Anthropic API, this package manages Anthropic message formatting conventions, usage of beta headers, built-in tools, caching strategies, and output parsers specialized for Anthropic's models.  
For details, see [Anthropic Integration](#5.2).

### 5.3 OpenAI-Compatible Providers  
Includes OpenAI-compatible providers such as Groq, Fireworks, DeepSeek, xAI, Perplexity, and OpenRouter. This package cluster provides adaptors and compatibility layers that allow these providers to be used interchangeably within LangChain.  
For details, see [OpenAI-Compatible Providers](#5.3).

### 5.4 Local and Open-Source Providers  
Focuses on local or open-source models including Ollama and HuggingFace [libs/partners/huggingface/pyproject.toml:7](). Provides implementations for chat models, generic LLMs, embeddings pipelines, and utilities for managing model hosting and inference locally or through external hubs.  
For details, see [Local and Open-Source Providers](#5.4).

### 5.5 Mistral AI Integration  
Targets Mistral AI's models with `ChatMistralAI` and associated Mistral embeddings [libs/partners/mistralai/pyproject.toml:6](). This package uses libraries like `httpx` and `tokenizers` for performant API calls and tokenizer handling.  
For details, see [Mistral AI Integration](#5.5).

### 5.6 Vector Stores and Retrieval Partners  
Encompasses connectors for vector stores and retrieval systems such as Chroma [libs/partners/chroma/pyproject.toml:6](), Qdrant [libs/partners/qdrant/pyproject.toml:6](), and Nomic embeddings [libs/partners/nomic/pyproject.toml:6](), along with Exa retrievers and tools that provide enhanced lookup and search capabilities.  
For details, see [Vector Stores and Retrieval Partners](#5.6).

### 5.7 Typesafe Partner Package  
Contains typesafe models, classifiers, client interfaces, an experimental model router, and auto-mode middleware enabling safer and more robust integrations for model orchestration.  
For details, see [Typesafe Partner Package](#5.7).

Sources:
- `libs/partners/huggingface/pyproject.toml:7`
- `libs/partners/chroma/pyproject.toml:6`
- `libs/partners/qdrant/pyproject.toml:6`
- `libs/partners/nomic/pyproject.toml:6`
- `libs/partners/mistralai/pyproject.toml:6`

---

## 3. Conformance and Validation

All partner integration packages include test suites that leverage the `langchain-tests` standard conformance tests to verify adherence to interface contracts for chat models, embeddings, and vector stores [libs/partners/chroma/pyproject.toml:51]().

Title: "Validation Workflow executing standard conformance test suites"
```mermaid
graph TD
    TestRunner["pytest_libs_partners_tests"] --> StandardSuite["langchain_tests_libs_standard_tests"]
    StandardSuite --> ChatModelConformance["BaseChatModel_Conformance"]
    StandardSuite --> EmbeddingConformance["Embeddings_Conformance"]
    StandardSuite --> VectorStoreConformance["VectorStore_Conformance"]

    ChatModelConformance --> ModelImpl["BaseChatModel_subclass"]
    EmbeddingConformance --> EmbedImpl["Embeddings_subclass"]
    VectorStoreConformance --> VSImpl["VectorStore_subclass"]
```

This automated conformance suite ensures all provider integrations behave reliably when plugged into the LangChain ecosystem.

Sources:  
- `libs/partners/chroma/pyproject.toml:51`  
- `libs/partners/huggingface/pyproject.toml:59`  
- `libs/partners/qdrant/pyproject.toml:57`  
- `libs/partners/nomic/pyproject.toml:50`  

---

## 4. Bridging Natural Language Providers to Code Entities

The following diagrams illustrate how popular natural language model providers relate to code entities in LangChain’s partner packages, helping developers quickly locate implementation specifics.

Title: "Mapping of Natural Language Providers to Core Chat Model Classes"
```mermaid
graph LR
    NL["NaturalLanguageSpace"] -->|implemented as| Code["CodeEntitySpace"]

    OpenAI["OpenAI"] --> ChatOpenAI["ChatOpenAI"]
    Anthropic["Anthropic"] --> ChatAnthropic["ChatAnthropic"]
    Fireworks["Fireworks"] --> FireworksChat["FireworksChat"]
    Groq["Groq"] --> GroqChat["GroqChat"]
    HuggingFace["HuggingFace"] --> HuggingFaceChat["HuggingFaceChat"]
    MistralAI["MistralAI"] --> ChatMistralAI["ChatMistralAI"]
    xAI["xAI"] --> xAIChat["xAIChat"]
    Perplexity["Perplexity"] --> PerplexityChat["PerplexityChat"]
    Ollama["Ollama"] --> ChatOllama["ChatOllama"]
    DeepSeek["DeepSeek"] --> DeepSeekChat["DeepSeekChat"]
```

Sources:
- `libs/partners/huggingface/pyproject.toml:1-173`
- `libs/partners/chroma/pyproject.toml:1-141`
- `libs/partners/qdrant/pyproject.toml:1-135`
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

Title: "Directory Structure of Partner Packages and Key Entities"
```mermaid
graph LR
    subgraph langchain-partners
        OpenAI["openai_package"]
        Anthropic["anthropic_package"]
        Fireworks["fireworks_package"]
        Groq["groq_package"]
        HuggingFace["huggingface_package"]
        MistralAI["mistralai_package"]
        xAI["xai_package"]
        Perplexity["perplexity_package"]
        Ollama["ollama_package"]
        DeepSeek["deepseek_package"]
        Typesafe["typesafe_package"]
        VectorStores["vectorstores_package"]
    end

    OpenAI -->|contains| ChatOpenAI["ChatOpenAI_class"]
    Anthropic -->|contains| ChatAnthropic["ChatAnthropic_class"]
    Fireworks -->|contains| FireworksChat["FireworksChat_class"]
    Groq -->|contains| GroqChat["GroqChat_class"]
    HuggingFace -->|contains| HuggingFaceChat["HuggingFaceChat_class"]
    MistralAI -->|contains| ChatMistralAI["ChatMistralAI_class"]
    xAI -->|contains| xAIChat["xAIChat_class"]
    Perplexity -->|contains| PerplexityChat["PerplexityChat_class"]
    Ollama -->|contains| ChatOllama["ChatOllama_class"]
    DeepSeek -->|contains| DeepSeekChat["DeepSeekChat_class"]
    Typesafe -->|contains| TypesafeClient["Typesafe_client"]
    VectorStores -->|contains| ChromaQdrantNomic["VectorStore_connectors"]
```

Sources:
- `libs/partners/huggingface/pyproject.toml:1-173`
- `libs/partners/chroma/pyproject.toml:1-141`
- `libs/partners/qdrant/pyproject.toml:1-135`
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

---

### Summary

The `libs/partners/` directory is architected to cleanly separate external provider SDKs from core LangChain abstractions, leveraging uniform build, testing, and dependency conventions. Each package targets a specific provider or ecosystem, exposing chat models, LLMs, embeddings, or vector store connectors that integrate seamlessly with the LangChain APIs. The strict usage of shared conformance tests ensures robustness and interchangeability.

For more detailed information on each specific integration, please visit the linked child pages:

- [OpenAI Integration](#5.1)  
- [Anthropic Integration](#5.2)  
- [OpenAI-Compatible Providers](#5.3)  
- [Local and Open-Source Providers](#5.4)  
- [Mistral AI Integration](#5.5)  
- [Vector Stores and Retrieval Partners](#5.6)  
- [Typesafe Partner Package](#5.7)  

Sources:  
- `libs/partners/chroma/pyproject.toml:1-141`  
- `libs/partners/huggingface/pyproject.toml:1-173`  
- `libs/partners/qdrant/pyproject.toml:1-135`  
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

---

