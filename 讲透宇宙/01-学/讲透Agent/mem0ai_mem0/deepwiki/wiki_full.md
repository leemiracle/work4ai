# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/platform/agent-signup.mdx](docs/platform/agent-signup.mdx)
- [docs/platform/cli.mdx](docs/platform/cli.mdx)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)
- [mem0/__init__.py](mem0/__init__.py)

</details>



Mem0 ("mem-zero") is a universal, self-improving memory layer for AI applications that enables personalized, context-aware interactions [README.md:71-73](). It functions by intelligently storing and retrieving conversational history, user preferences, and domain knowledge across sessions [README.md:71-73](). The system supports both cloud-hosted (**Platform**) and self-hosted (**OSS**) deployment models, utilizing LLM-powered fact extraction, semantic search, and graph-based knowledge storage to enhance AI agents [README.md:71-73]().

This page provides a high-level overview of the mem0 repository, its purpose, deployment models, and core capabilities. For detailed technical specifications, refer to the child pages:
- System Architecture: See [System Architecture](#1.1)
- Installation and Setup: See [Installation and Setup](#1.2)
- Deployment Models: See [Deployment Models](#1.3)

## Purpose and Scope

Mem0 provides AI applications with persistent context that survives across sessions [README.md:71-73](). It abstracts the complexity of managing embeddings, LLM extraction logic, and database operations behind a unified API [README.md:77-79]().

Mem0 utilizes a modern memory extraction and retrieval architecture featuring single-pass extraction and multi-signal retrieval [README.md:45-62]().

**Key Capabilities:**
- **Multi-Level Memory**: Scoped state across User, Session, and Agent levels [README.md:77-78]().
- **Hybrid Retrieval**: Fuses semantic similarity, BM25 keyword matching, and entity matching in parallel [README.md:60]().
- **Temporal Reasoning**: Interprets time-aware memories and queries to retrieve contextually appropriate results for past, current, or future events [README.md:61]().
- **Self-Improving**: Learns from user interactions and adapts preferences over time [README.md:71-73]().

Sources: [README.md:45-86](), [docs/introduction.mdx:1-17]()

## System Architecture Overview

The codebase is organized as a polyglot monorepo containing Python and TypeScript SDKs, CLIs, and server implementations [README.md:94-95](), [mem0/__init__.py:1-6]().

### Core Classes and Modules

**Platform Client (Managed)**
- `MemoryClient`: The primary interface class defined in Python for the hosted Mem0 Platform [mem0/__init__.py:5](), [docs/llms.txt:45-50]().
- `AsyncMemoryClient`: Asynchronous variant class for high-throughput Python applications [mem0/__init__.py:5](), [docs/llms.txt:171]().

**OSS Client (Self-Hosted)**
- `Memory`: The core orchestrator class for self-hosted deployments [mem0/__init__.py:6](), [docs/llms.txt:105-110]().
- `AsyncMemory`: Asynchronous variant class for local deployments [mem0/__init__.py:6](), [docs/llms.txt:151]().

**Agent Mode and CLI**
- **Agent Signup**: AI agents can autonomously mint API keys via `mem0 init --agent` [README.md:91-107](), [docs/platform/cli.mdx:98-104]().
- **Shadow Accounts**: Initial agent accounts can be upgraded to human-owned accounts using `mem0 init --email` [README.md:107](), [docs/platform/cli.mdx:83-85]().

For detailed component relationships, factory patterns, and architecture, see [System Architecture](#1.1).

Diagram: "Natural Language Space to Code Entity Space: Architecture Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_App["AI Application / Agent"]
        NL_Managed["Hosted Platform Service"]
        NL_Self["Self-Hosted Engine"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        MC["MemoryClient (mem0/client/main.py)"]
        OSS["Memory (mem0/memory/main.py)"]
        CLI["CLICommand (@mem0/cli)"]
        API["PlatformAPI (api.mem0.ai/v3/)"]
        LF["LlmFactory (mem0/utils/factory.py)"]
        EF["EmbedderFactory (mem0/utils/factory.py)"]
        VF["VectorStoreFactory (mem0/utils/factory.py)"]
        VDB["VectorStoreBase (mem0/vector_stores/)"]
        SQL["SQLiteManager (mem0/memory/storage.py)"]
    end

    NL_App --> MC
    NL_App --> OSS
    NL_Managed --> API
    NL_Self --> LF
    
    MC --> API
    CLI --> API
    OSS --> LF
    OSS --> EF
    OSS --> VF
    OSS --> SQL
    VF --> VDB
```
Sources: [mem0/utils/factory.py:35-152](), [README.md:45-62](), [docs/llms.txt:3-41](), [mem0/__init__.py:1-6]()

## Deployment Models

Mem0 supports two primary deployment models:

### Platform (Hosted) Deployment
The recommended path for production, offering zero-ops maintenance and managed infrastructure [README.md:111-117](). It includes advanced features like **Temporal Reasoning** [README.md:61]() and the **V3 additive pipeline** [README.md:57](). For complete details, trade-offs, and architecture, see [Deployment Models](#1.3).

### OSS (Self-Hosted) Deployment
Designed for teams requiring full infrastructure control or strict data sovereignty [docs/llms.txt:179-180](). It allows for custom provider wiring for LLMs, Embedders, and Vector Stores via factory implementations [mem0/utils/factory.py:35-152](). For complete configuration details, see [Deployment Models](#1.3).

Sources: [README.md:109-117](), [docs/introduction.mdx:150-161](), [docs/llms.txt:171-180]()

## Installation and Setup

Mem0 provides cross-platform SDKs for Python (`mem0ai`) and TypeScript/JavaScript (`mem0ai`), as well as command-line interfaces [README.md:95](), [README.md:122-135]().

Diagram: "Natural Language Space to Code Entity Space: Initialization Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Init["Developer / Agent Installs & Initializes SDK"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        PIP["pip install mem0ai (mem0/__init__.py)"]
        NPM["npm install mem0ai (clients/ts)"]
        INIT["MemoryClient() / Memory()"]
    end

    NL_Init --> PIP
    NL_Init --> NPM
    PIP --> INIT
    NPM --> INIT
```
Sources: [README.md:121-135](), [mem0/__init__.py:1-6]()

For step-by-step installation instructions, environment variable configuration, and quickstart examples, see [Installation and Setup](#1.2).

Sources: [README.md:121-135](), [docs/llms.txt:32-38]()

## Core Capabilities and Scoping

Mem0 partitions data to ensure privacy and context relevance across different identifiers [docs/llms.txt:53-56]().

| Scope | Key Field | Description |
|-------|-----------|-------------|
| **User** | `user_id` | Long-term preferences and facts associated with a specific person [docs/llms.txt:55](). |
| **Agent** | `agent_id` | Persona-specific knowledge for a particular AI agent [docs/platform/cli.mdx:119](). |
| **App** | `app_id` | Application-specific context [docs/platform/cli.mdx:120](). |
| **Run** | `run_id` | Short-term context for a specific interaction thread [docs/platform/cli.mdx:121](). |

Sources: [docs/llms.txt:53-98](), [docs/platform/cli.mdx:118-121]()

Diagram: "Memory Addition Pipeline Sequence"
```mermaid
sequenceDiagram
    participant User as "User Input (Natural Language)"
    participant Client as "MemoryClient (mem0/client/main.py)"
    participant API as "REST API Route (/v3/memories/)"
    participant FactExt as "LlmFactory (mem0/utils/factory.py)"
    participant Store as "VectorStoreBase (mem0/vector_stores/)"

    User->>Client: add("I prefer concise code")
    Client->>API: POST /v3/memories/
    API->>FactExt: extract_facts()
    FactExt-->>API: Extracted Fact Record
    API->>Store: insert_vector()
    Store-->>API: Acknowledged
    API-->>Client: Success Response
    Client-->>User: Memory Stored
```
Sources: [mem0/utils/factory.py:35-152](), [README.md:57-61](), [docs/llms.txt:43-69]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This page documents Mem0's three-tier system architecture, detailing the client layer (SDKs and APIs), the core memory system orchestration, component factory pattern, storage backends, and the configuration system.

## Architecture Overview

Mem0 employs a modular three-tier architecture separating client interfaces, core memory orchestration, and pluggable storage backends. This design ensures a consistent API surface across multiple deployment models (hosted platform vs. self-hosted OSS) and programming languages.

The architecture comprises three primary tiers:
1. **Client Layer**: Access surfaces including the Python `Memory` and `AsyncMemory` classes, `MemoryClient` platform client, CLI, and LLM proxy integrations.
2. **Core Memory System**: Central orchestration via `Memory` / `AsyncMemory` in `[mem0/memory/main.py]()`, driven by factories `[mem0/utils/factory.py:35-167]()` and validated configurations `[mem0/configs/base.py:17-18]`.
3. **Storage Layer**: Pluggable vector stores `[mem0/vector_stores/configs.py:6-39]`, entity graph stores, and relational SQLite audit tracking `[mem0/memory/storage.py:11-19]`.

### System Components and Code Entities

The following diagram bridges natural language system concepts to their precise code entities within the repository.

Title: Component Mapping Diagram
```mermaid
graph TB
    subgraph ClientLayer["Client Layer (SDKs & API)"]
        OSS_Client["Memory / AsyncMemory<br/>(mem0/memory/main.py)"]
        Platform_Client["MemoryClient / AsyncMemoryClient<br/>(mem0/client/main.py)"]
        CLI["mem0-cli<br/>(mem0/cli/main.py)"]
        Proxy["Mem0 Proxy<br/>(mem0/proxy/main.py)"]
    end
    
    subgraph CoreSystem["Core Memory System (Orchestration)"]
        direction TB
        Orchestrator["Memory class"]
        Config["MemoryConfig<br/>(mem0/configs/base.py)"]
        Telemetry["capture_event<br/>(mem0/memory/telemetry.py)"]
        
        subgraph Factories["Factories (mem0/utils/factory.py)"]
            LLM_F["LlmFactory"]
            Embed_F["EmbedderFactory"]
            Vector_F["VectorStoreFactory"]
            Rerank_F["RerankerFactory"]
        end
    end
    
    subgraph StorageLayer["Storage Layer"]
        V_Stores["VectorStoreBase Implementations<br/>(mem0/vector_stores/*)"]
        History["SQLiteManager<br/>(mem0/memory/storage.py)"]
    end
    
    OSS_Client --> Orchestrator
    Platform_Client -.-> REST_API["Mem0 Platform API"]
    CLI --> Platform_Client
    Proxy --> OSS_Client
    Proxy --> Platform_Client
    
    Orchestrator --> Config
    Orchestrator --> Factories
    Orchestrator --> Telemetry
    
    Factories --> V_Stores
    Orchestrator --> History
```

Sources: [mem0/memory/main.py:27-67](), [mem0/utils/factory.py:35-167](), [mem0/configs/base.py:17-18](), [mem0/memory/storage.py:11-19](), [mem0/memory/telemetry.py:53-53]()

## Client Layer

The client layer provides primary access patterns optimized for different operational scenarios and runtimes.

* **Self-Hosted (OSS)**: The `Memory` and `AsyncMemory` classes (`[mem0/memory/main.py]()`) give users full control over infrastructure and require a `MemoryConfig` instance `[pyproject.toml:94]()`.
* **Platform API**: `MemoryClient` and `AsyncMemoryClient` communicate with Mem0's hosted SaaS platform via authenticated REST APIs.
* **CLI**: Command-line interfaces (`mem0-cli` in Python and `@mem0/cli` in Node.js) allow operators to manage memory collections directly.
* **Proxy Integration**: Wraps standard LLM completions and utilizes integration layers like `litellm` to automatically inject persistent memories into chat payloads.

Sources: [mem0/memory/main.py:1-20](), [pyproject.toml:94]()

## Core Memory System and Processing Pipeline

The `Memory` class orchestrates the execution lifecycle across language models, embedders, and vector stores `[mem0/memory/main.py:281-384]()`.

### Component Initialization
Upon instantiation, `Memory` initializes its components via dynamic factories:
* **Embedder**: Created using `EmbedderFactory.create()` (e.g., `OpenAIEmbedding`, `HuggingFaceEmbedding`) `[mem0/utils/factory.py:152-167]()`.
* **Vector Store**: Initialized via `VectorStoreFactory.create()` based on `VectorStoreConfig` `[mem0/vector_stores/configs.py:6-68]()`.
* **LLM**: Initialized via `LlmFactory.create()` to handle token-efficient fact and entity extraction `[mem0/utils/factory.py:35-125]()`.
* **Audit History**: Managed via `SQLiteManager` to maintain versioning and message history tables `[mem0/memory/storage.py:11-19]()`.

### Memory Add Pipeline (v3 Algorithm)
Mem0 executes a token-efficient additive extraction pipeline when new messages are added.

Title: Memory Add Sequence
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant M as "MemoryClass(mem0/memory/main.py)"
    participant L as "LLMLayer(LlmFactory)"
    participant E as "EmbedderLayer(EmbedderFactory)"
    participant V as "VectorStore(VectorStoreFactory)"
    
    U->>M: "add(messages, user_id)"
    M->>L: "generate_response(ADDITIVE_EXTRACTION_PROMPT)"
    Note over L: "Single-pass Fact & Entity Extraction"
    L-->>M: "Extracted Facts (JSON)"
    M->>E: "embed(facts)"
    E-->>M: "Vectors"
    M->>V: "search(similar_memories)"
    V-->>M: "Existing Memories"
    M->>M: "Deduplicate & Filter"
    M->>V: "upsert(new_memories)"
    M-->>U: "Result (memories, events)"
```

Sources: [mem0/memory/main.py:281-384](), [mem0/configs/prompts.py:20-24](), [mem0/utils/factory.py:35-125]()

## Component Factories

Mem0 utilizes dedicated factory classes in `[mem0/utils/factory.py]()` to dynamically load and configure providers using string keys.

### LlmFactory
Maps provider names to implementation classes and specific config schemas `[mem0/utils/factory.py:35-61]()`. Supports `openai`, `anthropic`, `ollama`, `groq`, `aws_bedrock`, `litellm`, `azure_openai`, `deepseek`, and more.

### EmbedderFactory
Instantiates embedding providers such as `openai`, `ollama`, `huggingface`, `azure_openai`, `vertexai`, and `fastembed` `[mem0/utils/factory.py:152-167]()`.

### VectorStoreFactory and RerankerFactory
`VectorStoreFactory` reads `VectorStoreConfig` to instantiate over 24 different vector database backends `[mem0/vector_stores/configs.py:6-39]()`. `RerankerFactory` manages reranking providers like `Cohere` and `SentenceTransformer` `[mem0/utils/factory.py:18-25]`.

| Factory Class | Code Reference | Supported Providers |
| :--- | :--- | :--- |
| `LlmFactory` | `[mem0/utils/factory.py:35-151]()` | OpenAI, Anthropic, Ollama, Groq, Bedrock, LiteLLM, Gemini, DeepSeek, vLLM, etc. |
| `EmbedderFactory` | `[mem0/utils/factory.py:152-200]()` | OpenAI, Ollama, HuggingFace, Azure, VertexAI, FastEmbed, Bedrock |
| `VectorStoreFactory` | `[mem0/vector_stores/configs.py:13-39]()` | Qdrant, Chroma, PGVector, Pinecone, MongoDB, Milvus, Redis, Elasticsearch, Weaviate, etc. |
| `RerankerFactory` | `[mem0/utils/factory.py:18-25]()` | Cohere, HuggingFace, SentenceTransformer, ZeroEntropy, LLMReranker |

Sources: [mem0/utils/factory.py:35-230](), [mem0/vector_stores/configs.py:13-39]()

## Storage Backends

Mem0 organizes data across three storage layers:
1. **Vector Store Abstraction (`VectorStoreBase`)**: Handles similarity search and metadata filtering across providers `[mem0/vector_stores/base.py]()`.
2. **Entity Store Collection**: Automatically provisions a companion collection (e.g., `{collection}_entities`) to support relational graph queries and search boosting `[tests/test_memory.py:42-48]()`.
3. **Relational History Manager (`SQLiteManager`)**: Tracks versioning events (`history` table) and chat buffers (`messages` table) using `SQLiteManager` `[mem0/memory/storage.py:11-19]`, `[tests/test_memory.py:135-143]()`.

Sources: [mem0/memory/main.py:61-67](), [mem0/memory/storage.py:11-148](), [tests/test_memory.py:42-48]()

## Configuration System

Configuration is driven by Pydantic models in `[mem0/configs/base.py]()` and `[mem0/vector_stores/configs.py]()`.

* **`MemoryConfig`**: The top-level settings container holding parameters for `vector_store`, `llm`, `embedder`, and custom prompts `[mem0/configs/base.py:17-18]()`.
* **`VectorStoreConfig`**: Uses Pydantic's `model_validator` to dynamically import and validate provider-specific configuration classes (e.g., `QdrantConfig`, `ChromaDbConfig`) and set fallback paths `[mem0/vector_stores/configs.py:41-68]()`.

Sources: [mem0/configs/base.py:17-18](), [mem0/vector_stores/configs.py:6-68]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [docs/components/rerankers/overview.mdx](docs/components/rerankers/overview.mdx)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/open-source/features/async-memory.mdx](docs/open-source/features/async-memory.mdx)
- [docs/open-source/features/overview.mdx](docs/open-source/features/overview.mdx)
- [docs/open-source/node-quickstart.mdx](docs/open-source/node-quickstart.mdx)
- [docs/open-source/python-quickstart.mdx](docs/open-source/python-quickstart.mdx)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical instructions for installing and configuring the Mem0 Python and TypeScript SDKs. It details dependencies, initialization sequences, data flow between system components, and environment variable resolution during setup.

Sources: [docs/open-source/python-quickstart.mdx:1-8](), [docs/open-source/node-quickstart.mdx:1-8]()

---

## Prerequisites

### Python SDK Requirements

- **Python 3.10 or higher**: Enforced via project configuration `requires-python` [pyproject.toml:15-15]().
- **Core Dependencies**:
    - `pydantic >= 2.7.3` for configuration validation and schema enforcement [pyproject.toml:18-18]().
    - `openai >= 1.90.0` as the default provider for processing [pyproject.toml:19-19]().
    - `sqlalchemy >= 2.0.31` for local history and audit tracking [pyproject.toml:23-23]().
    - `qdrant-client >= 1.12.0` as the default vector storage engine [pyproject.toml:17-17]().

### TypeScript/JavaScript SDK Requirements

- **Node.js 18 or higher**: Required for running the TypeScript client and OSS packages.
- **Dependency Stack**:
    - `mem0ai` package supporting CommonJS and ESM targets.

Sources: [pyproject.toml:15-25](), [docs/open-source/node-quickstart.mdx:9-13]()

---

## SDK Installation

### Python SDK

The Python SDK supports modular installation via optional extras defined in `pyproject.toml` to minimize dependency bloat.

| Installation Command | Included Capabilities | Key Packages |
| :--- | :--- | :--- |
| `pip install mem0ai` | Core + Default Qdrant | `openai`, `qdrant-client`, `pydantic`, `sqlalchemy` |
| `pip install "mem0ai[vector-stores]"` | External Vector DBs | `pinecone`, `chromadb`, `milvus`, `redis`, `elasticsearch`, `vecs` |
| `pip install "mem0ai[llms]"` | Alternative LLMs | `groq`, `together`, `litellm`, `ollama`, `google-genai` |

Sources: [pyproject.toml:16-66](), [docs/open-source/python-quickstart.mdx:24-30]()

### TypeScript SDK

The TypeScript SDK is distributed through npm and supports both client-server platform mode and self-hosted OSS modes.

```bash
npm install mem0ai
```

Sources: [docs/open-source/node-quickstart.mdx:17-21]()

---

## Component Architecture and Initialization

The SDKs use factory classes such as `LlmFactory`, `EmbedderFactory`, and `VectorStoreFactory` located in `mem0/utils/factory.py` to dynamically load and instantiate providers based on configuration.

Title: "Configuration-to-Provider Factory Mapping"
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserConfig["User Configuration & Parameters"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        LlmFac["LlmFactory (mem0/utils/factory.py)"]
        EmbFac["EmbedderFactory (mem0/utils/factory.py)"]
        VsFac["VectorStoreConfig (mem0/vector_stores/configs.py)"]
        
        OpenAIClass["OpenAILLM (mem0/llms/openai.py)"]
        OllamaClass["OllamaLLM (mem0/llms/ollama.py)"]
        QdrantConfig["QdrantConfig (mem0/configs/vector_stores/qdrant.py)"]
    end

    UserConfig --> |"provider_name='openai'"| LlmFac
    UserConfig --> |"provider='qdrant'"| VsFac
    
    LlmFac --> |"load_class()"| OpenAIClass
    LlmFac --> |"load_class()"| OllamaClass
    VsFac --> |"validate_and_create_config()"| QdrantConfig
```

Sources: [mem0/utils/factory.py:29-157](), [mem0/vector_stores/configs.py:6-68]()

---

## Configuration Management

Configuration is handled via Pydantic base models that validate inputs, handle provider mappings, and assign default storage paths (e.g., `/tmp/qdrant`) when omitted.

Title: "Configuration Merging and Normalization Pipeline"
```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        RawDict["Raw Dictionary Config"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ModelVal["VectorStoreConfig.validate_and_create_config (mem0/vector_stores/configs.py)"]
        ModImp["Dynamic Module Import (__import__)"]
        PydanticModel["Provider Specific Config Class"]
    end

    RawDict --> ModelVal
    ModelVal --> ModImp
    ModImp --> PydanticModel
```

| Feature | Implementation Detail |
| :--- | :--- |
| **Dynamic Loading** | `load_class()` resolves dotted string paths to Python classes dynamically [mem0/utils/factory.py:29-32](). |
| **Vector Store Validation** | `VectorStoreConfig` uses a `@model_validator` to verify providers against `_provider_configs` and instantiate matching configuration objects [mem0/vector_stores/configs.py:41-68](). |

Sources: [mem0/utils/factory.py:29-157](), [mem0/vector_stores/configs.py:6-68]()

---

## Quickstart Examples

### Python (Self-Hosted/OSS)

Initializes the `Memory` class which coordinates fact extraction, vector embedding, and storage.

```python
from mem0 import Memory

# Simple initialization with defaults (OpenAI + Qdrant)
m = Memory()

# Add memory: triggers LLM fact extraction -> Embedder vectorization -> VectorStore insertion
m.add("Hi, I'm Alex. I love basketball and gaming.", user_id="alex")

# Search: triggers Embedder vectorization -> VectorStore similarity search
results = m.search("What do you know about me?", filters={"user_id": "alex"})
```

Sources: [docs/open-source/python-quickstart.mdx:33-56]()

### TypeScript (OSS Mode)

```typescript
import { Memory } from "mem0ai/oss";

const memory = new Memory({
  llm: {
    provider: "openai",
    config: { model: "gpt-4o-mini" }
  },
  vectorStore: {
    provider: "memory",
    config: { collectionName: "test-memories" }
  }
});

await memory.add("User prefers dark mode", { userId: "user_1" });
const results = await memory.search("preferences", { userId: "user_1" });
```

Sources: [docs/open-source/node-quickstart.mdx:24-48]()

---

## Environment Variable Resolution

The SDKs prioritize explicit configuration passed in code, falling back to standard environment variables for API credentials:

1. **`OPENAI_API_KEY`**: Used by default OpenAI LLM and embedder providers.
2. **`AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`**: Used by AWS Bedrock providers when explicit configuration is absent.
3. **`GOOGLE_PROJECT_ID`**: Required for VertexAI and Gemini integrations.

Sources: [docs/open-source/python-quickstart.mdx:14-18](), [docs/open-source/node-quickstart.mdx:9-13]()

---

# Page: Deployment Models

# Deployment Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)

</details>



Mem0 offers two primary deployment models: the **Platform** (a fully managed, hosted service) and **Open Source** (self-hosted). This page details the architectural differences, technical implementation of each, and trade-offs to consider when choosing between them.

---

## Architecture Overview

Mem0's architecture is designed to provide a consistent interface for memory operations while allowing flexibility in infrastructure management [docs/platform/platform-vs-oss.mdx:7-10]().

### Platform Architecture (Managed)

The Platform deployment utilizes the `MemoryClient` to interact with Mem0's hosted infrastructure. It is a managed solution where Mem0 handles the vector database, LLM orchestration, and advanced retrieval features like temporal reasoning and graph memory [docs/platform/overview.mdx:7-13](), [docs/platform/platform-vs-oss.mdx:51]().

**Key Components:**
- **`MemoryClient` / `AsyncMemoryClient`**: Client-side SDK classes that handle REST communication with `api.mem0.ai` [docs/migration/oss-to-platform.mdx:99-105]().
- **Managed Infrastructure**: Hosted vector stores, managed LLM extraction pipelines, and a centralized dashboard at `app.mem0.ai` [docs/platform/overview.mdx:34-40](), [docs/platform/platform-vs-oss.mdx:51-53]().
- **Advanced Features**: Includes optimizations like multi-signal hybrid search, Graph Memory, and Memory Decay [docs/platform/platform-vs-oss.mdx:67-74]().

Title: Platform Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Application_Layer"
        App["Your Application"]
    end
    
    subgraph "Client_SDK_Platform"
        MemoryClient["MemoryClient<br/>(mem0.client.main.MemoryClient)"]
        AsyncClient["AsyncMemoryClient<br/>(mem0.client.main.AsyncMemoryClient)"]
    end
    
    subgraph "Managed_Platform_API"
        RestAPI["REST API<br/>api.mem0.ai"]
        ProjectAPI["Project Management<br/>client.project"]
        Dashboard["Dashboard UI<br/>app.mem0.ai"]
    end
    
    subgraph "Managed_Infrastructure"
        VectorDB["Managed Vector Store"]
        LLMProvider["Managed LLM Pipeline<br/>(Fact Extraction)"]
        EntityStore["Entity Linking Store"]
        SQLDB["SQL Database<br/>(Audit & History)"]
    end
    
    App --> MemoryClient
    MemoryClient -->|"HTTPS + API Key"| RestAPI
    MemoryClient --> ProjectAPI
    RestAPI --> VectorDB
    RestAPI --> LLMProvider
    RestAPI --> EntityStore
    RestAPI --> SQLDB
    Dashboard --> RestAPI
```
Sources: [docs/migration/oss-to-platform.mdx:99-105](), [docs/platform/overview.mdx:18-27](), [docs/platform/platform-vs-oss.mdx:51-53]()

### Open Source Architecture (Self-Hosted)

The Open Source (OSS) deployment involves running the `Memory` or `AsyncMemory` class directly within your application process or deploying a self-hosted server. You maintain full control over storage backends and AI providers [docs/platform/platform-vs-oss.mdx:27-29]().

**Key Components:**
- **`Memory` / `AsyncMemory`**: Core classes that execute memory logic locally [docs/llms.txt:105-132]().
- **Local Storage**: Configurable `VectorStoreBase` implementations like Qdrant, Chroma, or PGVector [docs/platform/platform-vs-oss.mdx:51]().
- **AI Providers**: Dynamically load providers for LLMs, Embedders, and Rerankers based on local configuration [docs/platform/platform-vs-oss.mdx:51]().

Title: OSS Implementation Architecture and Code Entities
```mermaid
graph TB
    subgraph "Application_Layer"
        App["Your Application"]
    end
    
    subgraph "Core_Logic"
        MemoryClass["Memory<br/>(mem0.memory.main.Memory)"]
        AsyncMemoryClass["AsyncMemory<br/>(mem0.memory.main.AsyncMemory)"]
    end
    
    subgraph "Storage_Backends"
        HistoryStore["History Store<br/>(SQLiteManager)"]
        VectorStore["VectorStoreFactory<br/>(VectorStoreBase)"]
    end
    
    subgraph "AI_Providers"
        LLM["LlmFactory<br/>(BaseLlm)"]
        Embedder["EmbedderFactory<br/>(BaseEmbedder)"]
    end
    
    App --> MemoryClass
    App --> AsyncMemoryClass
    MemoryClass --> HistoryStore
    MemoryClass --> VectorStore
    MemoryClass --> LLM
    MemoryClass --> Embedder
```
Sources: [docs/llms.txt:105-132](), [docs/platform/platform-vs-oss.mdx:27-51]()

---

## Deployment Comparison

### Feature Matrix

| Feature | Platform (Managed) | Open Source (Library) |
| :--- | :--- | :--- |
| **Best For** | Production-ready in minutes [docs/platform/overview.mdx:4-8]() | Testing, prototyping, air-gapped [docs/platform/platform-vs-oss.mdx:27-29]() |
| **Setup** | API Key from [app.mem0.ai](https://app.mem0.ai) [docs/api-reference.mdx:14]() | `pip install mem0ai` + Local Config [docs/llms.txt:34](), [docs/migration/oss-to-platform.mdx:85-96]() |
| **Temporal Reasoning** | ✅ Supported [docs/platform/platform-vs-oss.mdx:72]| ❌ Not supported [docs/platform/platform-vs-oss.mdx:72] |
| **Memory Decay** | ✅ Opt-in per project [docs/platform/platform-vs-oss.mdx:71] | ❌ Not supported [docs/platform/platform-vs-oss.mdx:71] |
| **Custom Categories** | ✅ Project-level & Per-call [docs/platform/platform-vs-oss.mdx:79] | ❌ Not supported [docs/platform/platform-vs-oss.mdx:79] |
| **Multi-tenancy** | ✅ Orgs & Projects [docs/platform/platform-vs-oss.mdx:61] | ❌ No org/project concept [docs/platform/platform-vs-oss.mdx:61] |
| **Graph Memory** | ✅ Native, built-in graph [docs/platform/platform-vs-oss.mdx:70] | ❌ Removed in v3 [docs/platform/platform-vs-oss.mdx:70] |

Sources: [docs/platform/overview.mdx:34-40](), [docs/platform/platform-vs-oss.mdx:61-86](), [docs/api-reference.mdx:14]()

---

## Implementation Differences

### SDK Initialization

**Platform Initialization:**
Uses `MemoryClient` with an API key [docs/migration/oss-to-platform.mdx:99-105]().
```python
from mem0 import MemoryClient
client = MemoryClient(api_key="m0-...")
```

**Open Source Initialization:**
Uses `Memory` with a local configuration dictionary defining specific providers [docs/migration/oss-to-platform.mdx:85-96]().
```python
from mem0 import Memory

config = {
    "vector_store": {"provider": "qdrant", "config": {"host": "localhost", "port": 6333}},
    "llm": {"provider": "openai", "config": {"model": "gpt-4o"}},
    "embedder": {"provider": "openai", "config": {"model": "text-embedding-3-small"}}
}
memory = Memory.from_config(config)
```

### Retrieval Call Structure
Platform uses v2/v3 endpoints that require filtering parameters to be nested inside a `filters` dictionary, whereas OSS methods also support nested `filters` dictionaries [docs/migration/oss-to-platform.mdx:113-128]().

| Method | Syntax |
| :--- | :--- |
| `search()` | `client.search(query, filters={"user_id": "alex"})` [docs/migration/oss-to-platform.mdx:123]() |
| `get_all()` | `client.get_all(filters={"user_id": "alex"})` [docs/migration/oss-to-platform.mdx:124]() |

Sources: [docs/migration/oss-to-platform.mdx:113-128]()

---

## Migration Path

Mem0 provides tools to transition from Open Source to the Platform as projects scale [docs/migration/oss-to-platform.mdx:3-4]().

### Migration Steps
1. **Infrastructure**: Switch from the `Memory` class to `MemoryClient` [docs/migration/oss-to-platform.mdx:78-105]().
2. **Data**: For users on **hosted Qdrant**, a one-line script imports existing memories to the Platform [docs/migration/oss-to-platform.mdx:15-17](), [docs/migration/oss-to-platform.mdx:58-62]().
3. **Code**: Update retrieval calls to use the `filters` dictionary and replace `limit` with `top_k` [docs/migration/oss-to-platform.mdx:113-119]().

### Agent-Assisted Migration
Users can utilize the `mem0-oss-to-platform` skill with AI coding agents to automate the code changes required for the transition [docs/vibecoding.mdx:41-46](), [docs/migration/oss-to-platform.mdx:37-52]().

Sources: [docs/migration/oss-to-platform.mdx:15-62](), [docs/migration/oss-to-platform.mdx:113-119](), [docs/vibecoding.mdx:41-46]()

---

## Decision Matrix: When to Use Each

### Use Mem0 Platform If:
- You need to ship quickly without vector database or infrastructure maintenance overhead [docs/platform/overview.mdx:8-13](), [docs/migration/oss-to-platform.mdx:22-26]().
- You require **Temporal Reasoning**, **Memory Decay**, or managed **Graph Memory** [docs/platform/platform-vs-oss.mdx:67-74]().
- You need multi-tenant features like Organizations, Projects, and Webhooks [docs/platform/platform-vs-oss.mdx:61](), [docs/platform/platform-vs-oss.mdx:80]().

### Use Mem0 Open Source If:
- You are prototyping or testing locally [docs/platform/platform-vs-oss.mdx:27-29]().
- You must comply with strict data residency requirements by hosting entirely on your own infrastructure [docs/platform/platform-vs-oss.mdx:27-29]().
- You want to use specific local providers (e.g., Ollama, HuggingFace) or custom vector stores [docs/platform/platform-vs-oss.mdx:51]().

Sources: [docs/platform/overview.mdx:8-13](), [docs/platform/platform-vs-oss.mdx:27-80](), [docs/migration/oss-to-platform.mdx:22-26]()

---

# Page: Core Architecture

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

# Page: Factory Pattern and Component System

# Factory Pattern and Component System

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



## Purpose and Scope

This document describes Mem0's factory pattern implementation, which provides a centralized mechanism for instantiating and configuring AI model providers, vector stores, graph stores, rerankers, and history managers. The factory system enables runtime provider selection, type-safe configuration, and extensibility without modifying core code.

For information about available providers and their capabilities, see [Provider Ecosystem](#2.2). For configuration validation and precedence rules, see [Configuration System](#2.3).

## Overview

Mem0's factory pattern addresses the challenge of supporting multiple provider integrations across component types (LLMs, embedders, vector stores, graph stores, rerankers, and history managers) while maintaining clean separation of concerns. Each factory maintains a registry mapping provider names to implementation classes, enabling dynamic instantiation without tight coupling.

The factory system provides:
- **Runtime provider selection**: Switch providers via configuration without code changes.
- **Type-safe configuration**: Provider-specific config classes with Pydantic validation [mem0/vector_stores/configs.py:6-67]().
- **Dynamic class loading**: Lazy import of provider implementations to minimize dependencies [mem0/utils/factory.py:29-32]().
- **Extensibility**: Register new providers without modifying factory code [mem0/utils/factory.py:128-139]().

### Component Architecture: Code Entity Space
This diagram maps high-level system components to specific code identifiers and file locations.

```mermaid
graph TB
    subgraph "FactoryLayer[mem0/utils/factory.py]"
        LlmFactory["LlmFactory"]
        EmbedderFactory["EmbedderFactory"]
        VectorStoreFactory["VectorStoreFactory"]
        GraphStoreFactory["GraphStoreFactory"]
        RerankerFactory["RerankerFactory"]
    end
    
    subgraph "UtilityLogic"
        LoadClass["load_class()<br/>Dynamic module loading"]
    end
    
    subgraph "InternalRegistries"
        LLMRegistry["provider_to_class<br/>(18+ mappings)"]
        EmbedderRegistry["provider_to_class<br/>(11+ mappings)"]
        VectorRegistry["_provider_configs<br/>(24+ mappings)"]
        GraphRegistry["provider_to_class<br/>(5+ mappings)"]
        RerankerRegistry["provider_to_class<br/>(5+ mappings)"]
    end
    
    subgraph "ImplementationEntities"
        LLMProviders["mem0.llms.*<br/>OpenAILLM, AnthropicLLM, etc."]
        EmbedderProviders["mem0.embeddings.*<br/>OpenAIEmbedding, HuggingFaceEmbedding, etc."]
        VectorProviders["mem0.vector_stores.*<br/>Qdrant, PineconeDB, etc."]
        GraphProviders["mem0.memory.*<br/>MemoryGraph implementations"]
        RerankerProviders["mem0.rerankers.*<br/>CohereReranker, etc."]
    end
    
    LoadClass --> LlmFactory
    LoadClass --> EmbedderFactory
    LoadClass --> VectorStoreFactory
    LoadClass --> GraphStoreFactory
    LoadClass --> RerankerFactory
    
    LlmFactory --> LLMRegistry
    EmbedderFactory --> EmbedderRegistry
    VectorStoreFactory --> VectorRegistry
    GraphStoreFactory --> GraphRegistry
    RerankerFactory --> RerankerRegistry
    
    LLMRegistry --> LLMProviders
    EmbedderRegistry --> EmbedderProviders
    VectorRegistry --> VectorProviders
    GraphRegistry --> GraphProviders
    RerankerRegistry --> RerankerProviders
```

Sources: [mem0/utils/factory.py:1-280](), [mem0/vector_stores/configs.py:6-67]()

## Factory Classes

Mem0 implements factory classes in Python and equivalent factories in TypeScript for the open-source (OSS) version [mem0/utils/factory.py:35-280](), [mem0-ts/src/oss/src/utils/factory.ts:76-219]().

### LlmFactory

The `LlmFactory` creates Large Language Model instances with provider-specific configurations [mem0/utils/factory.py:35-61](). It supports both legacy `BaseLlmConfig` and modern provider-specific config classes.

| Provider | Class Path | Config Class |
|----------|------------|--------------|
| `openai` | `mem0.llms.openai.OpenAILLM` | `OpenAIConfig` |
| `anthropic` | `mem0.llms.anthropic.AnthropicLLM` | `AnthropicConfig` |
| `azure_openai` | `mem0.llms.azure_openai.AzureOpenAILLM` | `AzureOpenAIConfig` |
| `ollama` | `mem0.llms.ollama.OllamaLLM` | `OllamaConfig` |
| `deepseek` | `mem0.llms.deepseek.DeepSeekLLM` | `DeepSeekConfig` |
| `lmstudio` | `mem0.llms.lmstudio.LMStudioLLM` | `LMStudioConfig` |
| `vllm` | `mem0.llms.vllm.VllmLLM` | `VllmConfig` |
| `groq` | `mem0.llms.groq.GroqLLM` | `BaseLlmConfig` |
| `together` | `mem0.llms.together.TogetherLLM` | `BaseLlmConfig` |
| `aws_bedrock` | `mem0.llms.aws_bedrock.AWSBedrockLLM` | `AWSBedrockConfig` |
| `litellm` | `mem0.llms.litellm.LiteLLM` | `BaseLlmConfig` |
| `openai_structured` | `mem0.llms.openai_structured.OpenAIStructuredLLM` | `OpenAIConfig` |
| `azure_openai_structured` | `mem0.llms.azure_openai_structured.AzureOpenAIStructuredLLM` | `AzureOpenAIConfig` |
| `gemini` | `mem0.llms.gemini.GeminiLLM` | `GeminiConfig` |
| `minimax` | `mem0.llms.minimax.MiniMaxLLM` | `MinimaxConfig` |
| `xai` | `mem0.llms.xai.XAILLM` | `XAIConfig` |
| `sarvam` | `mem0.llms.sarvam.SarvamLLM` | `BaseLlmConfig` |
| `langchain` | `mem0.llms.langchain.LangchainLLM` | `BaseLlmConfig` |

**Key Methods**:
- `create(provider_name, config, **kwargs)`: Instantiate LLM with configuration [mem0/utils/factory.py:64-125]().
- `register_provider(name, class_path, config_class)`: Add new LLM provider [mem0/utils/factory.py:128-139]().
- `get_supported_providers()`: List available providers [mem0/utils/factory.py:142-149]().

Sources: [mem0/utils/factory.py:35-149](), [mem0-ts/src/oss/src/utils/factory.ts:108-152]()

### EmbedderFactory

The `EmbedderFactory` creates embedding model instances [mem0/utils/factory.py:152-178](). It handles configurations across multiple providers.

| Provider | Class Path |
|----------|------------|
| `openai` | `mem0.embeddings.openai.OpenAIEmbedding` |
| `ollama` | `mem0.embeddings.ollama.OllamaEmbedding` |
| `huggingface` | `mem0.embeddings.huggingface.HuggingFaceEmbedding` |
| `azure_openai` | `mem0.embeddings.azure_openai.AzureOpenAIEmbedding` |
| `gemini` | `mem0.embeddings.gemini.GoogleGenAIEmbedding` |
| `vertexai` | `mem0.embeddings.vertexai.VertexAIEmbedding` |
| `together` | `mem0.embeddings.together.TogetherEmbedding` |
| `lmstudio` | `mem0.embeddings.lmstudio.LMStudioEmbedding` |
| `langchain` | `mem0.embeddings.langchain.LangchainEmbedding` |
| `aws_bedrock` | `mem0.embeddings.aws_bedrock.AWSBedrockEmbedding` |
| `fastembed` | `mem0.embeddings.fastembed.FastEmbedEmbedding` |

Sources: [mem0/utils/factory.py:152-178](), [mem0-ts/src/oss/src/utils/factory.ts:76-106]()

### VectorStoreFactory

The `VectorStoreFactory` creates vector database clients. In the Python implementation, it uses a dynamic lookup from `VectorStoreConfig` to validate provider-specific settings [mem0/vector_stores/configs.py:41-67]().

```mermaid
sequenceDiagram
    participant App
    participant Factory as "VectorStoreFactory"
    participant Config as "VectorStoreConfig"
    participant Loader as "load_class()"
    
    App->>Factory: "create('qdrant', {'host': 'localhost'})"
    Factory->>Config: "VectorStoreConfig(provider='qdrant', config={...})"
    Note right of Config: "@model_validator triggers"
    Config->>Config: "Lookup 'qdrant' in _provider_configs"
    Config->>Config: "Import mem0.configs.vector_stores.qdrant"
    Config-->>Factory: "Validated VectorStoreConfig instance"
    Factory->>Loader: "load_class('mem0.vector_stores.qdrant.Qdrant')"
    Loader-->>Factory: "Qdrant Class"
    Factory->>App: "Qdrant Instance"
```

Sources: [mem0/utils/factory.py:180-219](), [mem0/vector_stores/configs.py:6-67](), [mem0-ts/src/oss/src/utils/factory.ts:154-200]()

### GraphStoreFactory, RerankerFactory, and HistoryManagerFactory

- **GraphStoreFactory**: Creates graph clients like `MemoryGraph` for graph stores [mem0/utils/factory.py:221-243]().
- **RerankerFactory**: Creates rerankers (`CohereReranker`, `LLMReranker`, `ZeroEntropyReranker`, `SentenceTransformerReranker`, `HuggingFaceReranker`) using a pattern similar to `LlmFactory` [mem0/utils/factory.py:245-280]().
- **HistoryManagerFactory**: Manages history and auditing backends such as `SQLiteManager`, `MemoryHistoryManager`, and `SupabaseHistoryManager` [mem0-ts/src/oss/src/utils/factory.ts:202-219]().

Sources: [mem0/utils/factory.py:221-280](), [mem0-ts/src/oss/src/utils/factory.ts:202-219]()

## Dynamic Class Loading

The `load_class()` function enables lazy loading of provider implementations, minimizing overhead for optional dependencies [mem0/utils/factory.py:29-32]().

```python
def load_class(class_type):
    module_path, class_name = class_type.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, class_name)
```

Sources: [mem0/utils/factory.py:29-32]()

## Configuration Flow and Validation

The system ensures that raw dictionary inputs from users are converted into validated Pydantic models before being passed to component constructors.

### Initialization Flow: Natural Language to Code Entity
This diagram illustrates how user configuration inputs are transformed into live code objects.

```mermaid
graph LR
    subgraph "UserSpace"
        Input["config_dict = {'llm': {'provider': 'openai'}}"]
    end
    
    subgraph "ValidationSpace[mem0/configs]"
        BaseConfig["BaseLlmConfig"]
        ProviderConfig["OpenAIConfig"]
    end
    
    subgraph "InstantiationSpace[mem0/utils/factory.py]"
        Factory["LlmFactory.create()"]
        Instance["OpenAILLM instance"]
    end
    
    Input --> Factory
    Factory --> BaseConfig
    BaseConfig --> ProviderConfig
    ProviderConfig --> Instance
```

**Validation Steps**:
1. **Dictionary Merging**: If a dictionary is provided, it is merged with `**kwargs` [mem0/utils/factory.py:89-92]().
2. **Type Conversion**: If a `BaseLlmConfig` is provided but the provider requires a specific class, the factory maps common fields (model, api_key, temperature) to the new instance [mem0/utils/factory.py:93-117]().
3. **Pydantic Enforcement**: The target configuration class validates fields before initialization [mem0/vector_stores/configs.py:41-67]().

Sources: [mem0/utils/factory.py:86-125](), [mem0/vector_stores/configs.py:41-67]()

## TypeScript Implementation

The TypeScript OSS implementation (`mem0-ts/src/oss`) follows a similar factory pattern but uses static `switch` statements rather than dynamic imports for provider resolution [mem0-ts/src/oss/src/utils/factory.ts:76-200]().

- **EmbedderFactory**: Supports `openai`, `aws_bedrock`, `ollama`, `lmstudio`, `together`, `google`, `azure_openai`, `fastembed`, `langchain`, `vertexai`, `huggingface` [mem0-ts/src/oss/src/utils/factory.ts:76-106]().
- **LLMFactory**: Supports `openai`, `openai_structured`, `anthropic`, `groq`, `ollama`, `lmstudio`, `google`, `azure_openai`, `mistral`, `langchain`, `deepseek`, `xai`, `sarvam`, `aws_bedrock`, `litellm`, `minimax`, `together`, `vllm` [mem0-ts/src/oss/src/utils/factory.ts:108-152]().
- **VectorStoreFactory**: Supports `memory`, `baidu`, `qdrant`, `chroma`, `redis`, `valkey`, `supabase`, `langchain`, `vectorize`, `azure-ai-search`, `pgvector`, `databricks`, `neptune-analytics`, `elasticsearch`, `opensearch`, `upstash`, `azure_mysql`, `cassandra`, `pinecone`, `s3_vectors`, `turbopuffer`, `milvus`, `mongodb`, `weaviate`, `oracledb` [mem0-ts/src/oss/src/utils/factory.ts:154-200]().

Sources: [mem0-ts/src/oss/src/utils/factory.ts:1-219]()

---

# Page: Provider Ecosystem

# Provider Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [docs/components/embedders/config.mdx](docs/components/embedders/config.mdx)
- [docs/components/embedders/models/lmstudio.mdx](docs/components/embedders/models/lmstudio.mdx)
- [docs/components/embedders/overview.mdx](docs/components/embedders/overview.mdx)
- [docs/components/llms/config.mdx](docs/components/llms/config.mdx)
- [docs/components/llms/overview.mdx](docs/components/llms/overview.mdx)
- [docs/components/vectordbs/config.mdx](docs/components/vectordbs/config.mdx)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [mem0/embeddings/configs.py](mem0/embeddings/configs.py)
- [mem0/llms/configs.py](mem0/llms/configs.py)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document catalogs all supported providers across the component types in mem0: LLMs, vector stores, embedders, and rerankers. It explains the factory-based selection mechanism and how providers are dynamically instantiated through string identifiers.

For information about the factory pattern implementation, see [Factory Pattern and Component System](2.1). For configuration details, see [Configuration System](2.3).

Sources: [mem0/utils/factory.py:1-150]()

## Factory System Overview

Mem0 uses factory classes to abstract provider selection and instantiation. Each factory maintains a registry mapping string identifiers to implementation classes and their configuration types.

Diagram: Factory Selection Data Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Configuration<br/>{provider: 'openai', config: {...}}"]
    end

    subgraph "Code Entity Space"
        Factory["LlmFactory.create()"]
        Registry["LlmFactory.provider_to_class"]
        LoadClass["load_class() helper"]
        ConfigClass["OpenAIConfig"]
        Instance["OpenAILLM Instance"]
        
        UserConfig --> Factory
        Factory --> Registry
        Registry --> LoadClass
        LoadClass --> ConfigClass
        ConfigClass --> Instance
    end
    
    Registry -.-> |"Maps 'openai' to<br/>(OpenAILLM, OpenAIConfig)"| LoadClass
```
Sources: [mem0/utils/factory.py:1-150]()

The factory system operates in three phases:
1. **Registry Lookup**: Maps provider string (e.g., `"openai"`) to a tuple of `(class_path, config_class)` [mem0/utils/factory.py:42-61]().
2. **Class Loading**: Dynamically imports the provider class using `importlib` via the `load_class` helper [mem0/utils/factory.py:29-32]().
3. **Instantiation**: Validates configuration against provider-specific config classes and instantiates the provider instance [mem0/utils/factory.py:64-125]().

**Factory Classes and Their Registries**

| Factory Class | Purpose | Method | Registry Location |
|---------------|---------|--------|-------------------|
| `LlmFactory` | LLM provider instantiation | `create()` | [mem0/utils/factory.py:35-150]() |
| `EmbedderFactory` | Embedding model instantiation | `create()` | [mem0/utils/factory.py:152-165]() |
| `VectorStoreConfig` | Vector database configuration validation & routing | `validate_and_create_config()` | [mem0/vector_stores/configs.py:6-40]() |

Sources: [mem0/utils/factory.py:1-150](), [mem0/vector_stores/configs.py:6-40]()

## LLM Providers

The `LlmFactory` supports 18+ LLM providers through the `provider_to_class` registry [mem0/utils/factory.py:42-61](). Each provider maps to an implementation in `mem0/llms/` and a configuration class [mem0/utils/factory.py:42-61](). Mem0 distinguishes between standard text models and those supporting structured outputs (`openai_structured`, `azure_openai_structured`) [mem0/utils/factory.py:50-52]().

Diagram: LLM Provider Registry Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Provider Name String"]
    end

    subgraph "Code Entity Space"
        LlmFactory["LlmFactory.create()"]
        
        subgraph "Implementations"
            OpenAI["OpenAILLM<br/>(mem0/llms/openai.py)"]
            Ollama["OllamaLLM<br/>(mem0/llms/ollama.py)"]
            Groq["GroqLLM<br/>(mem0/llms/groq.py)"]
            Bedrock["AWSBedrockLLM<br/>(mem0/llms/aws_bedrock.py)"]
            vLLM["VllmLLM<br/>(mem0/llms/vllm.py)"]
        end
        
        subgraph "Configs"
            OConfig["OpenAIConfig"]
            OlConfig["OllamaConfig"]
            BConfig["AWSBedrockConfig"]
            VConfig["VllmConfig"]
        end
    end
    
    Input --> LlmFactory
    LlmFactory --> OpenAI
    LlmFactory --> Ollama
    LlmFactory --> Groq
    LlmFactory --> Bedrock
    LlmFactory --> vLLM
    
    OpenAI --- OConfig
    Ollama --- OlConfig
    Bedrock --- BConfig
    vLLM --- VConfig
```
Sources: [mem0/utils/factory.py:42-61](), [mem0/llms/configs.py:6-35]()

**Complete LLM Provider List**

| Provider String | Implementation Class | Config Class | Module Path |
|-----------------|----------------------|--------------|-------------|
| `openai` | `OpenAILLM` | `OpenAIConfig` | [mem0/utils/factory.py:44]() |
| `anthropic` | `AnthropicLLM` | `AnthropicConfig` | [mem0/utils/factory.py:51]() |
| `azure_openai` | `AzureOpenAILLM` | `AzureOpenAIConfig` | [mem0/utils/factory.py:49]() |
| `ollama` | `OllamaLLM` | `OllamaConfig` | [mem0/utils/factory.py:43]() |
| `groq` | `GroqLLM` | `BaseLlmConfig` | [mem0/utils/factory.py:45]() |
| `together` | `TogetherLLM` | `BaseLlmConfig` | [mem0/utils/factory.py:46]() |
| `aws_bedrock` | `AWSBedrockLLM` | `AWSBedrockConfig` | [mem0/utils/factory.py:47]() |
| `litellm` | `LiteLLM` | `BaseLlmConfig` | [mem0/utils/factory.py:48]() |
| `openai_structured` | `OpenAIStructuredLLM` | `OpenAIConfig` | [mem0/utils/factory.py:50]() |
| `azure_openai_structured` | `AzureOpenAIStructuredLLM` | `AzureOpenAIConfig` | [mem0/utils/factory.py:52]() |
| `gemini` | `GeminiLLM` | `GeminiConfig` | [mem0/utils/factory.py:53]() |
| `deepseek` | `DeepSeekLLM` | `DeepSeekConfig` | [mem0/utils/factory.py:54]() |
| `minimax` | `MiniMaxLLM` | `MinimaxConfig` | [mem0/utils/factory.py:55]() |
| `xai` | `XAILLM` | `XAIConfig` | [mem0/utils/factory.py:56]() |
| `sarvam` | `SarvamLLM` | `BaseLlmConfig` | [mem0/utils/factory.py:57]() |
| `lmstudio` | `LMStudioLLM` | `LMStudioConfig` | [mem0/utils/factory.py:58]() |
| `vllm` | `VllmLLM` | `VllmConfig` | [mem0/utils/factory.py:59]() |
| `langchain` | `LangchainLLM` | `BaseLlmConfig` | [mem0/utils/factory.py:60]() |

Sources: [mem0/utils/factory.py:42-61](), [mem0/llms/configs.py:6-35]()

## Vector Store Providers

The `VectorStoreConfig` model supports 24+ vector database providers via its `_provider_configs` registry dictionary [mem0/vector_stores/configs.py:13-39](). It performs dynamic imports of provider-specific configuration classes and validates payload options [mem0/vector_stores/configs.py:41-68]().

**Supported Vector Databases**

| Provider String | Config Class | Technology |
|-----------------|--------------|------------|
| `qdrant` | `QdrantConfig` | Qdrant [mem0/vector_stores/configs.py:14]() |
| `chroma` | `ChromaDbConfig` | ChromaDB [mem0/vector_stores/configs.py:15]() |
| `pgvector` | `PGVectorConfig` | PostgreSQL [mem0/vector_stores/configs.py:16]() |
| `pinecone` | `PineconeConfig` | Pinecone [mem0/vector_stores/configs.py:17]() |
| `mongodb` | `MongoDBConfig` | MongoDB [mem0/vector_stores/configs.py:18]() |
| `milvus` | `MilvusDBConfig` | Milvus [mem0/vector_stores/configs.py:19]() |
| `baidu` | `BaiduDBConfig` | Baidu [mem0/vector_stores/configs.py:20]() |
| `cassandra` | `CassandraConfig` | Cassandra [mem0/vector_stores/configs.py:21]() |
| `neptune` | `NeptuneAnalyticsConfig` | Neptune [mem0/vector_stores/configs.py:22]() |
| `upstash_vector` | `UpstashVectorConfig` | Upstash [mem0/vector_stores/configs.py:23]() |
| `azure_ai_search` | `AzureAISearchConfig` | Azure AI Search [mem0/vector_stores/configs.py:24]() |
| `azure_mysql` | `AzureMySQLConfig` | Azure MySQL [mem0/vector_stores/configs.py:25]() |
| `redis` | `RedisDBConfig` | Redis [mem0/vector_stores/configs.py:26]() |
| `valkey` | `ValkeyConfig` | Valkey [mem0/vector_stores/configs.py:27]() |
| `databricks` | `DatabricksConfig` | Databricks [mem0/vector_stores/configs.py:28]() |
| `elasticsearch` | `ElasticsearchConfig` | Elasticsearch [mem0/vector_stores/configs.py:29]() |
| `vertex_ai_vector_search` | `GoogleMatchingEngineConfig` | Vertex AI [mem0/vector_stores/configs.py:30]() |
| `opensearch` | `OpenSearchConfig` | OpenSearch [mem0/vector_stores/configs.py:31]() |
| `supabase` | `SupabaseConfig` | Supabase [mem0/vector_stores/configs.py:32]() |
| `weaviate` | `WeaviateConfig` | Weaviate [mem0/vector_stores/configs.py:33]() |
| `faiss` | `FAISSConfig` | FAISS [mem0/vector_stores/configs.py:34]() |
| `langchain` | `LangchainConfig` | LangChain [mem0/vector_stores/configs.py:35]() |
| `s3_vectors` | `S3VectorsConfig` | Amazon S3 Vectors [mem0/vector_stores/configs.py:36]() |
| `turbopuffer` | `TurbopufferConfig` | Turbopuffer [mem0/vector_stores/configs.py:37]() |
| `oracledb` | `OracleAIVectorSearchConfig` | Oracle AI [mem0/vector_stores/configs.py:38]() |

Sources: [mem0/vector_stores/configs.py:13-39]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/embedders/config.mdx](docs/components/embedders/config.mdx)
- [docs/components/embedders/models/lmstudio.mdx](docs/components/embedders/models/lmstudio.mdx)
- [docs/components/embedders/overview.mdx](docs/components/embedders/overview.mdx)
- [docs/components/llms/config.mdx](docs/components/llms/config.mdx)
- [docs/components/llms/overview.mdx](docs/components/llms/overview.mdx)
- [docs/components/vectordbs/config.mdx](docs/components/vectordbs/config.mdx)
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
- [mem0/configs/base.py](mem0/configs/base.py)
- [mem0/configs/vector_stores/azure_ai_search.py](mem0/configs/vector_stores/azure_ai_search.py)
- [mem0/configs/vector_stores/weaviate.py](mem0/configs/vector_stores/weaviate.py)
- [mem0/embeddings/configs.py](mem0/embeddings/configs.py)
- [mem0/llms/configs.py](mem0/llms/configs.py)
- [mem0/llms/openai_structured.py](mem0/llms/openai_structured.py)
- [mem0/memory/setup.py](mem0/memory/setup.py)
- [mem0/memory/telemetry.py](mem0/memory/telemetry.py)
- [tests/llms/test_openai_structured.py](tests/llms/test_openai_structured.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)

</details>



The Configuration System in mem0 manages the initialization, validation, and resolution of component settings across large language models (LLMs), embedders, vector stores, graph stores, and rerankers. It implements a provider-based architecture where users specify a provider identifier (e.g., `"openai"`, `"anthropic"`, `"qdrant"`) along with provider-specific parameters, and the system dynamically validates, normalizes, and instantiates the corresponding implementation classes.

## Configuration Structure

The configuration system is structured hierarchically, anchored by a root configuration container (`MemoryConfig`) that embeds nested configurations for each subsystem. Both Python and TypeScript SDKs enforce this structure, utilizing language-specific validation layers (Pydantic in Python and Zod in TypeScript).

### Python Configuration Schema

```mermaid
graph TB
    subgraph "Python Entity Space"
        MemoryConfig["MemoryConfig (mem0/configs/base.py)"]
        LlmConfig["LlmConfig (mem0/llms/configs.py)"]
        EmbedderConfig["EmbedderConfig (mem0/embeddings/configs.py)"]
        VectorStoreConfig["VectorStoreConfig (mem0/vector_stores/configs.py)"]
        RerankerConfig["RerankerConfig (mem0/configs/rerankers/config.py)"]
        
        MemoryConfig --> LlmConfig
        MemoryConfig --> EmbedderConfig
        MemoryConfig --> VectorStoreConfig
        MemoryConfig --> RerankerConfig
    end

    subgraph "Natural Language Configuration Space"
        UserDict["Configuration Dictionary"]
        LLMSection["'llm': {provider, config}"]
        EmbedSection["'embedder': {provider, config}"]
        VectorSection["'vector_store': {provider, config}"]
        RerankerSection["'reranker': {provider, config}"]
        HistorySection["'history_db_path': str"]
        
        UserDict --> LLMSection
        UserDict --> EmbedSection
        UserDict --> VectorSection
        UserDict --> RerankerSection
        UserDict --> HistorySection
    end

    UserDict -.-> MemoryConfig
    LLMSection -.-> LlmConfig
    EmbedSection -.-> EmbedderConfig
    VectorSection -.-> VectorStoreConfig
    RerankerSection -.-> RerankerConfig
```

**Python Configuration Classes**
*   `MemoryConfig`: The root configuration container [mem0/configs/base.py:29-57]().
*   `LlmConfig`: Validates the LLM provider string and associated configuration dictionary [mem0/llms/configs.py:6-35]().
*   `EmbedderConfig`: Manages embedding provider settings [mem0/embeddings/configs.py:6-31]().
*   `VectorStoreConfig`: Handles vector store definitions and dynamically resolves provider configs using Pydantic validators [mem0/vector_stores/configs.py:10-67]().
*   `RerankerConfig`: Configures cross-encoder and LLM-based reranking parameters [mem0/configs/rerankers/config.py:6-12]().

Sources: [mem0/configs/base.py:29-57](), [mem0/llms/configs.py:6-35](), [mem0/embeddings/configs.py:6-31](), [mem0/vector_stores/configs.py:10-67](), [mem0/configs/rerankers/config.py:6-12]()

### TypeScript Configuration Schema

```mermaid
graph TB
    subgraph "TypeScript Entity Space"
        MemoryConfigSchema["MemoryConfigSchema (Zod Object)"]
        LLMConfig["LLMConfig (Interface)"]
        EmbeddingConfig["EmbeddingConfig (Interface)"]
        VectorStoreConfig["VectorStoreConfig (Interface)"]
        HistoryStoreConfig["HistoryStoreConfig (Interface)"]
        
        MemoryConfigSchema --> LLMConfig
        MemoryConfigSchema --> EmbeddingConfig
        MemoryConfigSchema --> VectorStoreConfig
        MemoryConfigSchema --> HistoryStoreConfig
    end

    subgraph "Natural Language Space"
        UserObj["User Configuration Object"]
        LLMProps["'llm': {provider, config}"]
        EmbedProps["'embedder': {provider, config}"]
        HistoryProps["'historyStore': {provider, config}"]
        
        UserObj --> LLMProps
        UserObj --> EmbedProps
        UserObj --> HistoryProps
    end

    UserObj -.-> MemoryConfigSchema
    LLMProps -.-> LLMConfig
    EmbedProps -.-> EmbeddingConfig
    HistoryProps -.-> HistoryStoreConfig
```

**TypeScript Configuration Types**
*   `MemoryConfigSchema`: A Zod object schema used for strict runtime validation of merged configurations [mem0-ts/src/oss/src/types/index.ts:187-258]().
*   `MemoryConfig`: Root interface defining the structure [mem0-ts/src/oss/src/types/index.ts:133-155]().
*   `LLMConfig`: Interface for LLM parameters including `apiKey`, `model`, and `baseURL` [mem0-ts/src/oss/src/types/index.ts:61-84]().
*   `VectorStoreConfig`: Interface supporting passthrough fields for provider-specific vector database options [mem0-ts/src/oss/src/types/index.ts:42-49]().

Sources: [mem0-ts/src/oss/src/types/index.ts:15-258]()

## Configuration Precedence Rules and Snake_Case Normalization

Configuration resolution follows a multi-tier precedence model. Explicitly passed settings take highest priority, followed by environment variables, and finally internal default values [docs/components/llms/config.mdx:27-36]().

### Precedence Hierarchy

| Priority | Source | Implementation Detail |
|----------|--------|-------------------------|
| 1 (Highest) | Explicit configuration object/dictionary | Passed directly to `Memory` constructor or `.from_config()` [docs/components/llms/config.mdx:31]() |
| 2 (Medium) | Environment variables | Fallback lookup inside provider initialization or `ConfigManager` [docs/components/llms/config.mdx:32]() |
| 3 (Lowest) | Default values | Defined in `BaseLlmConfig` or `DEFAULT_MEMORY_CONFIG` [docs/components/llms/config.mdx:33]() |

**Snake_Case Normalization in TypeScript (`ConfigManager`)**
The `ConfigManager.mergeConfig` method inspects user objects and normalizes incoming `snake_case` keys from cross-language boundaries (such as Python SDK payloads or OpenClaw configurations) into standard camelCase properties [mem0-ts/src/oss/src/config/manager.ts:5-172](). For instance:
*   Embedding configuration maps `lmstudio_base_url` and `embedding_dims` to `baseURL` and `embeddingDims` [mem0-ts/src/oss/src/config/manager.ts:30-40]().
*   LLM configuration maps `vllm_base_url`, `lmstudio_base_url`, `top_p`, and `max_tokens` to `baseURL`, `topP`, and `maxTokens` [mem0-ts/src/oss/src/config/manager.ts:135-152]().

Sources: [mem0-ts/src/oss/src/config/manager.ts:5-172](), [docs/components/llms/config.mdx:27-36]()

## Environment Variable Resolution

The configuration framework recognizes a wide array of standard environment variables to support zero-config or externalized secret injection.

| Component | Environment Variable | File Reference |
|-----------|----------------------|----------------|
| Telemetry | `MEM0_TELEMETRY` | [mem0/memory/telemetry.py:14]() |
| Telemetry Sample Rate | `MEM0_TELEMETRY_SAMPLE_RATE` | [mem0/memory/telemetry.py:48]() |
| Storage Directory | `MEM0_DIR` | [mem0/configs/base.py:13]() |
| OpenAI API Key | `OPENAI_API_KEY` | [mem0/llms/openai_structured.py:17]() |
| OpenAI Base URL | `OPENAI_API_BASE` | [mem0/llms/openai_structured.py:18]() |
| Azure LLM API Key | `LLM_AZURE_OPENAI_API_KEY` | [mem0/llms/azure_openai_structured.py:23]() |
| Azure LLM Deployment | `LLM_AZURE_DEPLOYMENT` | [mem0/llms/azure_openai_structured.py:24]() |
| Azure LLM Endpoint | `LLM_AZURE_ENDPOINT` | [mem0/llms/azure_openai_structured.py:25]() |
| Azure LLM API Version | `LLM_AZURE_API_VERSION` | [mem0/llms/azure_openai_structured.py:26]() |
| AWS Region | `AWS_REGION` | [mem0/configs/embeddings/base.py:111]() |

Sources: [mem0/memory/telemetry.py:14-48](), [mem0/configs/base.py:11-13](), [mem0/llms/openai_structured.py:17-18](), [mem0/llms/azure_openai_structured.py:23-26](), [mem0/configs/embeddings/base.py:111]()

## Configuration Validation and Component Factories

### TypeScript Configuration Merging & Validation
The `ConfigManager` processes sub-components before passing them to the validation schema:
*   **Vector Store Dimension**: Explicit dimensions are prioritized; otherwise, `embeddingDims` from the embedder config is used, or left undefined to trigger auto-detection during startup probe initialization [mem0-ts/src/oss/src/config/manager.ts:81-84]().
*   **LLM Model Handling**: `model` accepts both string identifiers and structured object definitions [mem0-ts/src/oss/src/config/manager.ts:129-133]().
*   **Schema Enforcement**: Concludes by executing `MemoryConfigSchema.parse(mergedConfig)` [mem0-ts/src/oss/src/config/manager.ts:171]().

### Component Factories
Once validated, configuration objects are routed through component factories to instantiate concrete provider classes.

```mermaid
graph LR
    subgraph "Factory System"
        Config["MemoryConfig"]
        EF["EmbedderFactory (mem0-ts/src/oss/src/utils/factory.ts)"]
        LF["LLMFactory (mem0-ts/src/oss/src/utils/factory.ts)"]
        VF["VectorStoreFactory (mem0-ts/src/oss/src/utils/factory.ts)"]
    end

    Config --> EF
    Config --> LF
    Config --> VF

    EF --> OpenAIEmbedder["OpenAIEmbedder"]
    LF --> OpenAILLM["OpenAILLM"]
    VF --> Qdrant["Qdrant"]
```

Sources: [mem0-ts/src/oss/src/config/manager.ts:5-172](), [mem0-ts/src/oss/src/utils/factory.ts:76-178]()

## Base Configuration Classes

### BaseLlmConfig (Python)
The `BaseLlmConfig` class provides common properties across LLM integrations [mem0/configs/llms/base.py:7-29]().

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model` | `Optional[Union[str, Dict]]` | `None` | Model identifier or structure [mem0/configs/llms/base.py:67]() |
| `temperature` | `float` | `0.1` | Sampling temperature [mem0/configs/llms/base.py:68]() |
| `max_tokens` | `int` | `2000` | Token generation limit [mem0/configs/llms/base.py:70]() |
| `top_p` | `float` | `0.1` | Nucleus sampling cutoff [mem0/configs/llms/base.py:71]() |
| `reasoning_effort` | `Optional[str]` | `None` | Reasoning depth for reasoning models [mem0/configs/llms/base.py:75]() |
| `http_client_proxies` | `Optional[Union[Dict, str]]` | `None` | HTTP proxy configuration [mem0/configs/llms/base.py:77]() |

### BaseEmbedderConfig (Python)
Defines common options for embedding backends [mem0/configs/embeddings/base.py:9-43]().

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model` | `Optional[str]` | `None` | Embedding model identifier [mem0/configs/embeddings/base.py:77]() |
| `api_key` | `Optional[str]` | `None` | Authentication key [mem0/configs/embeddings/base.py:78]() |
| `embedding_dims` | `Optional[int]` | `None` | Target vector dimensionality [mem0/configs/embeddings/base.py:80]() |
| `aws_region` | `Optional[str]` | `"us-west-2"` | AWS region for bedrock/s3 embedders [mem0/configs/embeddings/base.py:111]() |

Sources: [mem0/configs/llms/base.py:7-78](), [mem0/configs/embeddings/base.py:9-111]()

## Telemetry Configuration
Telemetry settings are governed via global environment variables and managed through a singleton instance:
*   **Activation**: Enabled by default via `MEM0_TELEMETRY` [mem0/memory/telemetry.py:14]().
*   **Sampling**: Governed by `MEM0_TELEMETRY_SAMPLE_RATE` (default `0.1`) [mem0/memory/telemetry.py:32-48]().
*   **Lifecycle**: Managed by `_get_oss_telemetry` which coordinates singleton access and clean shutdown hooks [mem0/memory/telemetry.py:155-174]().
*   **Persistence**: User identifiers are stored locally within `~/.mem0/config.json` [mem0/memory/setup.py:17-18]() and propagated to vector stores [mem0/memory/setup.py:134-166]().

Sources: [mem0/memory/telemetry.py:14-73](), [mem0/memory/telemetry.py:155-174](), [mem0/memory/setup.py:17-166]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/memory/index.ts](mem0-ts/src/oss/src/memory/index.ts)
- [mem0-ts/src/oss/src/utils/casing.ts](mem0-ts/src/oss/src/utils/casing.ts)
- [mem0-ts/src/oss/src/vector_stores/redis.ts](mem0-ts/src/oss/src/vector_stores/redis.ts)
- [mem0-ts/src/oss/src/vector_stores/valkey.ts](mem0-ts/src/oss/src/vector_stores/valkey.ts)
- [mem0-ts/src/oss/tests/dimension-autodetect.test.ts](mem0-ts/src/oss/tests/dimension-autodetect.test.ts)
- [mem0-ts/src/oss/tests/memory.add.test.ts](mem0-ts/src/oss/tests/memory.add.test.ts)
- [mem0-ts/src/oss/tests/memory.crud.test.ts](mem0-ts/src/oss/tests/memory.crud.test.ts)
- [mem0-ts/src/oss/tests/memory.init.test.ts](mem0-ts/src/oss/tests/memory.init.test.ts)
- [mem0-ts/src/oss/tests/memory.validation.test.ts](mem0-ts/src/oss/tests/memory.validation.test.ts)
- [mem0-ts/src/oss/tests/redis.filter-expr.test.ts](mem0-ts/src/oss/tests/redis.filter-expr.test.ts)
- [mem0-ts/src/oss/tests/redis.unit.test.ts](mem0-ts/src/oss/tests/redis.unit.test.ts)
- [mem0-ts/src/oss/tests/tsup-externals.test.ts](mem0-ts/src/oss/tests/tsup-externals.test.ts)
- [mem0-ts/src/oss/tests/valkey.test.ts](mem0-ts/src/oss/tests/valkey.test.ts)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



The Memory System is the core subsystem responsible for storing, retrieving, and managing memory data in Mem0. It orchestrates the flow between user messages, LLM-based fact extraction, conflict resolution, session scoping, and multi-backend storage including vector stores, entity stores, and audit databases.

This page serves as a high-level parent overview of the memory management architecture. For detailed implementations, refer to the child sections and pages linked below.

**Key Components:**
- `Memory` and `AsyncMemory` classes: Open-source implementation with direct storage and vector backend access [mem0/memory/main.py:214](), [mem0/memory/main.py:1453]()
- `MemoryClient` and `AsyncMemoryClient` classes: Hosted platform API wrappers for managed deployments [mem0/proxy/main.py:21]()
- Storage and Audit Backends: `SQLiteManager` for history logs and messages [mem0/memory/storage.py:11-19](), alongside vector and graph collections.

**Child Pages:**
- [Memory Class (Open Source)](#3.1) — Document the `Memory` and `AsyncMemory` classes for self-hosted deployments, initialization, and core methods
- [MemoryClient (Platform)](#3.2) — Document the `MemoryClient` and `AsyncMemoryClient` classes for the hosted platform, authentication, and API interactions
- [Memory Operations](#3.3) — Detailed explanation of add, search, get, get_all, update, delete, delete_all, and history operations with examples
- [Session Scoping and Filters](#3.4) — Explain `user_id`, `agent_id`, `app_id`, `run_id` scoping, identity key stripping, multi-agent isolation, and metadata filtering
- [Asynchronous Operations](#3.5) — Document `AsyncMemory` and `AsyncMemoryClient`, async patterns, and performance considerations
- [Proxy Integration](#3.6) — Explain the Mem0 proxy for LLM completions, memory injection, and `litellm` integration
- [Intelligent Memory Processing](#3.7) — Explain infer mode, the V3 phased additive extraction pipeline, prompts, deduplication, and normalization utilities
- [Retrieval, Scoring and Reranking Pipeline](#3.8) — Document multi-signal retrieval: semantic search, BM25/keyword search, entity boosting, score fusion, memory decay, and temporal reasoning

---

## Core Architecture and Component Overview

The Memory System relies on a modular factory pattern to instantiate underlying components such as LLMs, embedding models, vector stores, and history managers. 

### Diagram: Memory System Component Relationships

```mermaid
graph TB
    Memory["\"Memory (mem0/memory/main.py)\""]
    MemoryConfig["\"MemoryConfig (mem0/configs/base.py)\""]
    
    VectorStoreFactory["\"VectorStoreFactory (mem0/utils/factory.py)\""]
    LlmFactory["\"LlmFactory (mem0/utils/factory.py)\""]
    EmbedderFactory["\"EmbedderFactory (mem0/utils/factory.py)\""]
    RerankerFactory["\"RerankerFactory (mem0/utils/factory.py)\""]
    
    vector_store["\"self.vector_store (VectorStoreBase)\""]
    db["\"self.db (SQLiteManager)\""]
    llm["\"self.llm (BaseLlm)\""]
    embedding_model["\"self.embedding_model (BaseEmbedder)\""]
    reranker["\"self.reranker (BaseReranker)\""]
    
    MemoryConfig --> Memory
    Memory --> VectorStoreFactory
    Memory --> LlmFactory
    Memory --> EmbedderFactory
    Memory --> RerankerFactory
    
    VectorStoreFactory --> vector_store
    LlmFactory --> llm
    EmbedderFactory --> embedding_model
    RerankerFactory --> reranker
    
    Memory --> vector_store
    Memory --> db
    Memory --> llm
    Memory --> embedding_model
    Memory --> reranker
```
Sources: [mem0/memory/main.py:214-276](), [mem0/utils/factory.py:10-140]()

### Diagram: Memory Operation Flow and Lifecycle

```mermaid
graph LR
    UserInput["\"User Message / Input\""] --> AddMethod["\"Memory.add() (mem0/memory/main.py)\""]
    AddMethod --> InternalAdd["\"_add_to_vector_store() (mem0/memory/main.py)\""]
    InternalAdd --> VectorStore["\"VectorStoreBase.insert()\""]
    InternalAdd --> HistoryDb["\"SQLiteManager.add_history() (mem0/memory/storage.py)\""]
```
Sources: [mem0/memory/main.py:214-276](), [mem0/memory/storage.py:11-19]()

---

## Sub-Topics and Child Page Summaries

### 3.1 Memory Class (Open Source)
The `Memory` and `AsyncMemory` classes provide the primary entry points for self-hosted, open-source deployments. They initialize local database managers (`SQLiteManager`), vector stores, and model factories based on a `MemoryConfig` object [mem0/memory/main.py:214](). 

For full details on initialization parameters, state reset methods, and direct storage interactions, see [Memory Class (Open Source)](#3.1).

Sources: [mem0/memory/main.py:214-276](), [tests/test_memory.py:95-121]()

### 3.2 MemoryClient (Platform)
For managed cloud deployments, `MemoryClient` and `AsyncMemoryClient` offload local vector storage and LLM execution to the hosted Mem0 platform API. They handle API key authentication, request formatting, and remote payload handling.

For endpoint specifications and client configuration options, see [MemoryClient (Platform)](#3.2).

Sources: [mem0/proxy/main.py:21-45]()

### 3.3 Memory Operations
Mem0 supports comprehensive CRUD operations across memory stores: `add()`, `search()`, `get()`, `get_all()`, `update()`, `delete()`, `delete_all()`, and `history()` [tests/test_memory.py:24-34](). Each method ensures proper validation and audit logging.

For method signatures, parameter descriptions, and code examples, see [Memory Operations](#3.3).

Sources: [tests/test_memory.py:24-89](), [tests/test_main.py:56-108]()

### 3.4 Session Scoping and Filters
Memory isolation is enforced using session scopes such as `user_id`, `agent_id`, `app_id`, and `run_id` [mem0/memory/main.py:135-141](). Top-level entity parameters are validated via `_validate_and_trim_entity_id()` [mem0/memory/main.py:175-209]() and identity keys are protected against unauthorized modification via metadata [mem0/memory/main.py:143-162]().

For detailed multi-tenant isolation rules and metadata filtering, see [Session Scoping and Filters](#3.4).

Sources: [mem0/memory/main.py:135-209]()

### 3.5 Asynchronous Operations
`AsyncMemory` and `AsyncMemoryClient` provide non-blocking asynchronous APIs for high-throughput applications, leveraging Python's `asyncio` event loop and async database drivers.

For async patterns, concurrency models, and performance considerations, see [Asynchronous Operations](#3.5).

Sources: [mem0/memory/main.py:1453](), [tests/test_memory.py:146-166]()

### 3.6 Proxy Integration
The Mem0 proxy integrates transparently with LLM completion workflows, providing automated memory injection and seamless compatibility with libraries like `litellm`.

For proxy setup instructions and routing architecture, see [Proxy Integration](#3.6).

Sources: [mem0/proxy/main.py:1-50]()

### 3.7 Intelligent Memory Processing
The memory extraction pipeline parses incoming messages in infer mode, executing LLM prompts to extract structured facts, perform deduplication, and determine lifecycle actions [mem0/memory/main.py:465-632]().

For details on the V3 extraction pipeline, prompt templates, and normalization logic, see [Intelligent Memory Processing](#3.7).

Sources: [mem0/memory/main.py:465-632](), [tests/memory/test_main.py:33-105]()

### 3.8 Retrieval, Scoring and Reranking Pipeline
Search operations combine semantic vector similarity with BM25 keyword matching [mem0/memory/main.py:118](), entity boosting [mem0/utils/scoring.py:70](), score fusion [mem0/utils/scoring.py:60](), and temporal memory decay rules.

For scoring algorithms, fallback behaviors, and reranker integration, see [Retrieval, Scoring and Reranking Pipeline](#3.8).

Sources: [mem0/memory/main.py:800-899](), [mem0/utils/scoring.py:60-139]()

---

# Page: Memory Class (Open Source)

# Memory Class (Open Source)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/memory/index.ts](mem0-ts/src/oss/src/memory/index.ts)
- [mem0-ts/src/oss/src/utils/casing.ts](mem0-ts/src/oss/src/utils/casing.ts)
- [mem0-ts/src/oss/src/vector_stores/redis.ts](mem0-ts/src/oss/src/vector_stores/redis.ts)
- [mem0-ts/src/oss/src/vector_stores/valkey.ts](mem0-ts/src/oss/src/vector_stores/valkey.ts)
- [mem0-ts/src/oss/tests/dimension-autodetect.test.ts](mem0-ts/src/oss/tests/dimension-autodetect.test.ts)
- [mem0-ts/src/oss/tests/memory.add.test.ts](mem0-ts/src/oss/tests/memory.add.test.ts)
- [mem0-ts/src/oss/tests/memory.crud.test.ts](mem0-ts/src/oss/tests/memory.crud.test.ts)
- [mem0-ts/src/oss/tests/memory.init.test.ts](mem0-ts/src/oss/tests/memory.init.test.ts)
- [mem0-ts/src/oss/tests/memory.validation.test.ts](mem0-ts/src/oss/tests/memory.validation.test.ts)
- [mem0-ts/src/oss/tests/redis.filter-expr.test.ts](mem0-ts/src/oss/tests/redis.filter-expr.test.ts)
- [mem0-ts/src/oss/tests/redis.unit.test.ts](mem0-ts/src/oss/tests/redis.unit.test.ts)
- [mem0-ts/src/oss/tests/tsup-externals.test.ts](mem0-ts/src/oss/tests/tsup-externals.test.ts)
- [mem0-ts/src/oss/tests/valkey.test.ts](mem0-ts/src/oss/tests/valkey.test.ts)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope

The `Memory` class serves as the primary orchestration interface for self-hosted Mem0 deployments. It coordinates LLM providers, embedders, vector stores, and audit databases to manage memory lifecycles locally. This page documents the `Memory` and `AsyncMemory` classes, their initialization logic, component wiring, validation constraints, and core execution flows.

For hosted platform interactions via REST, see [MemoryClient (Platform)](). For granular execution steps during CRUD operations, see [Memory Operations]().

Sources: [mem0/memory/main.py:236-237](), [mem0/memory/main.py:1120-1121]()

## Class Overview

The `Memory` class is defined in [mem0/memory/main.py:236-237]() and inherits from `MemoryBase`. It manages state and dispatches execution across key component factories and managers:

- **LLM Provider**: Instantiated via `LlmFactory` [mem0/utils/factory.py:64]() for fact extraction and inference.
- **Embedder**: Instantiated via `EmbedderFactory` [mem0/utils/factory.py:63]() to transform text into semantic vectors.
- **Vector Store**: Instantiated via `VectorStoreFactory` [mem0/utils/factory.py:66]() to persist and query vector collections.
- **History Database**: Managed via `SQLiteManager` [mem0/memory/storage.py:11-19]() to track audit trails and message context.
- **Reranker**: Instantiated via `RerankerFactory` [mem0/utils/factory.py:65]() for scoring search results.

### Component Architecture

```mermaid
graph TB
    UserApp["User Application"]
    MemoryClass["Memory<br/>mem0.memory.main.Memory"]
    
    subgraph "FactoryLayer"
        LlmFac["LlmFactory<br/>mem0.utils.factory.LlmFactory"]
        EmbedFac["EmbedderFactory<br/>mem0.utils.factory.EmbedderFactory"]
        VectorFac["VectorStoreFactory<br/>mem0.utils.factory.VectorStoreFactory"]
        RerankFac["RerankerFactory<br/>mem0.utils.factory.RerankerFactory"]
    end
    
    subgraph "ComponentInstances"
        BaseLlmInst["self.llm<br/>BaseLlm"]
        EmbedInst["self.embedding_model<br/>BaseEmbedder"]
        VectorInst["self.vector_store<br/>VectorStoreBase"]
        SQLiteInst["self.db<br/>SQLiteManager"]
        RerankInst["self.reranker<br/>BaseReranker"]
    end
    
    UserApp --> MemoryClass
    MemoryClass --> LlmFac
    MemoryClass --> EmbedFac
    MemoryClass --> VectorFac
    MemoryClass --> RerankFac
    
    LlmFac --> BaseLlmInst
    EmbedFac --> EmbedInst
    VectorFac --> VectorInst
    RerankFac --> RerankInst
    
    MemoryClass --> SQLiteInst
```

Sources: [mem0/memory/main.py:236-281](), [mem0/utils/factory.py:62-66]()

## Initialization

### Basic Initialization

Initializing the `Memory` class without parameters uses default configurations, which defaults to OpenAI for LLM/embeddings and local Qdrant/SQLite storage.

```python
from mem0 import Memory

m = Memory()
```

This sets up:
- Default LLM (`gpt-4o`) via `LlmFactory` [mem0/utils/factory.py:64]()
- Default embedder (`text-embedding-3-small`) via `EmbedderFactory` [mem0/utils/factory.py:63]()
- Default local vector store storage path (`~/.mem0/qdrant`)
- Local audit database (`~/.mem0/history.db`) via `SQLiteManager` [mem0/memory/storage.py:11-19]()

Sources: [mem0/memory/main.py:239-241](), [mem0/memory/setup.py:51-52](), [mem0/configs/base.py:17-18]()

### Configuration-Based Initialization

Custom deployments pass a structured `MemoryConfig` instance to override specific providers or parameters.

```python
from mem0 import Memory
from mem0.configs.base import MemoryConfig

config = MemoryConfig(
    llm={"provider": "ollama", "config": {"model": "llama3"}},
    vector_store={"provider": "chroma", "config": {"collection_name": "custom_collection"}}
)
m = Memory(config=config)
```

Sources: [mem0/memory/main.py:239-241](), [mem0/configs/base.py:17-18]()

## Component Initialization Flow

During instantiation, `Memory` initializes factories sequentially and captures initialization telemetry.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant UserScript as "User Application"
    participant MemInst as "Memory<br/>mem0.memory.main.Memory"
    participant EmbedFac as "EmbedderFactory<br/>mem0.utils.factory.EmbedderFactory"
    participant VectorFac as "VectorStoreFactory<br/>mem0.utils.factory.VectorStoreFactory"
    participant LlmFac as "LlmFactory<br/>mem0.utils.factory.LlmFactory"
    participant SQLMgr as "SQLiteManager<br/>mem0.memory.storage.SQLiteManager"
    
    UserScript->>MemInst: "Memory(config)"
    MemInst->>MemInst: "Store config & custom prompts"
    
    MemInst->>EmbedFac: "EmbedderFactory.create(provider, config)"
    EmbedFac-->>MemInst: "self.embedding_model"
    
    MemInst->>VectorFac: "VectorStoreFactory.create(provider, config)"
    VectorFac-->>MemInst: "self.vector_store"
    
    MemInst->>LlmFac: "LlmFactory.create(provider, config)"
    LlmFac-->>MemInst: "self.llm"
    
    MemInst->>SQLMgr: "SQLiteManager(history_db_path)"
    SQLMgr-->>MemInst: "self.db"
    
    MemInst->>MemInst: "capture_event('mem0.init')"
    MemInst-->>UserScript: "Memory Instance"
```

Sources: [mem0/memory/main.py:236-281](), [mem0/memory/storage.py:11-19]()

## Core Methods

The `Memory` class implements synchronous CRUD and utility methods:

| Method | Description | File Reference |
| :--- | :--- | :--- |
| `add()` | Processes input messages, extracts facts, and upserts memories. | [mem0/memory/main.py:328-424]() |
| `search()` | Executes semantic search combined with hybrid ranking. | [mem0/memory/main.py:690-811]() |
| `get()` | Retrieves a specific memory record by its unique ID. | [mem0/memory/main.py:861-889]() |
| `get_all()` | Lists all memories matching filter constraints. | [mem0/memory/main.py:891-955]() |
| `update()` | Updates an existing memory item or its metadata. | [mem0/memory/main.py:957-1005]() |
| `delete()` | Removes a specific memory entry. | [mem0/memory/main.py:1032-1061]() |
| `history()` | Fetches the audit trail for a specific memory ID. | [mem0/memory/main.py:1098-1112]() |
| `reset()` | Clears data across vector store collections and SQLite storage. | [mem0/memory/main.py:1130-1147]() |

Sources: [mem0/memory/main.py:328-1147]()

## AsyncMemory Class

`AsyncMemory` mirrors the `Memory` interface for asynchronous environments (such as FastAPI applications). It inherits from `Memory` and overrides execution routines using `async def` [mem0/memory/main.py:1120-1121]().

### Asynchronous Execution Pattern

```python
from mem0 import AsyncMemory

async def run_async():
    m = AsyncMemory()
    await m.add("I love coding in Python", user_id="user_123")
    results = await m.search("What do I love?", user_id="user_123")
```

Sources: [mem0/memory/main.py:1120-1490]()

## Storage and History Management

### SQLiteManager
The internal `SQLiteManager` instance manages two tables:
1. **History Table**: Records memory event logs (`ADD`, `UPDATE`, `DELETE`) with timestamps and metadata [mem0/memory/storage.py:102-127]().
2. **Messages Table**: Preserves recent raw message contexts per session scope [mem0/memory/storage.py:128-148]().

### Telemetry and Secret Redaction
Telemetry events (`mem0.init`, `mem0.add`, etc.) scrub sensitive keys using defined exact field names (`api_key`, `secret_key`, `token`, etc.) and suffixes (`_secret`, `_token`) to prevent credential leakage [mem0/memory/main.py:103-132](), while preserving runtime authentication classes (`_RUNTIME_FIELDS`) [mem0/memory/main.py:96-101]().

Sources: [mem0/memory/main.py:93-132](), [mem0/memory/storage.py:11-19]()

## Data Flow: Natural Language to Vector Space

This data flow details how natural language messages map to vector embeddings inside the memory ingestion pipeline, linking abstract user inputs directly to specific code entities and processing functions.

```mermaid
graph LR
    NatLangInput["Natural Language Message"] --> ParseMsg["parse_messages()<br/>mem0.memory.utils.parse_messages"]
    ParseMsg --> LlmGen["LlmFactory.create()<br/>generate_response()"]
    LlmGen --> ExtFacts["Extracted Facts<br/>List[str]"]
    ExtFacts --> EmbedModel["EmbedderFactory.create()<br/>embed()"]
    EmbedModel --> VecEmbs["Vector Embeddings<br/>List[float]"]
    VecEmbs --> VecStore["VectorStoreFactory.create()<br/>vector_store.insert()"]
```

Sources: [mem0/memory/main.py:427-497](), [mem0/memory/utils.py:61-76]()

## Validation and Constraints

The `Memory` class enforces rigorous checks on parameters:
- **Identifier Normalization**: Entity keys (`user_id`, `agent_id`, `run_id`) are validated and trimmed [mem0/memory/main.py:175-200](), rejecting empty strings or internal whitespace [mem0/memory/main.py:201-208]().
- **Top-Level Rejection**: Passing entity parameters directly as keyword arguments to `search()` or `add()` triggers an explicit `ValueError` forcing filter dictionaries [mem0/memory/main.py:165-173]().
- **Identity Immutability**: `_strip_identity_keys()` drops tenant scoping keys (`user_id`, `agent_id`, `actor_id`) supplied in caller metadata during creation or update routines [mem0/memory/main.py:139-162]().

Sources: [mem0/memory/main.py:135-211]()

---

# Page: MemoryClient (Platform)

# MemoryClient (Platform)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference/organizations-projects.mdx](docs/api-reference/organizations-projects.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/features/async-client.mdx](docs/platform/features/async-client.mdx)
- [docs/platform/features/custom-instructions.mdx](docs/platform/features/custom-instructions.mdx)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.crud.test.ts](mem0-ts/src/client/tests/memoryClient.crud.test.ts)
- [mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts](mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts)
- [mem0-ts/src/client/tests/memoryClient.project.test.ts](mem0-ts/src/client/tests/memoryClient.project.test.ts)
- [mem0-ts/src/client/tests/memoryClient.search.test.ts](mem0-ts/src/client/tests/memoryClient.search.test.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)
- [mem0/client/project.py](mem0/client/project.py)
- [mem0/client/types.py](mem0/client/types.py)
- [mem0/proxy/main.py](mem0/proxy/main.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_client_entity_guards.py](tests/test_client_entity_guards.py)
- [tests/test_project.py](tests/test_project.py)
- [tests/test_proxy.py](tests/test_proxy.py)

</details>



The `MemoryClient` and `AsyncMemoryClient` classes provide Python and TypeScript SDKs for interacting with the Mem0 Platform API, a fully managed memory service. This client handles authentication, request formatting, payload serialization, and API communication for hosted memory operations without requiring infrastructure setup.

**Scope**: This page covers the Platform client (`MemoryClient` and `AsyncMemoryClient`) for hosted deployments. For self-hosted open source deployments, see [Memory Class (Open Source)](/mem0/memory/main.py). For REST API specifications, see [REST API Reference](/docs/openapi.json).

## Architecture Overview

### Client Position in the System

The `MemoryClient` bridges application-level memory calls to the managed Mem0 Platform API, executing request validation, schema conversion, and telemetry capture.

```mermaid
graph TB
    subgraph "Natural Language Space"
        App["ApplicationCode"]
    end
    subgraph "Code Entity Space"
        Client["MemoryClient<br/>(mem0/client/main.py / mem0-ts/src/client/mem0.ts)"]
        AsyncClient["AsyncMemoryClient<br/>(mem0/client/main.py)"]
        HTTPClient["httpx.Client / axios"]
        ProjectEntity["BaseProject / Project<br/>(mem0/client/project.py)"]
    end
    subgraph "Platform API"
        API["PlatformAPI<br/>(https://api.mem0.ai)"]
    end
    
    App --> Client
    App --> AsyncClient
    Client --> HTTPClient
    AsyncClient --> HTTPClient
    HTTPClient --> API
    
    Client --> Telemetry["PostHogTelemetry<br/>capture_client_event()"]
    Client --> ProjectEntity
    
    API --> VectorDB["ManagedVectorStore"]
    API --> GraphDB["ManagedGraphStore"]
```

Sources: [mem0/client/main.py:1-193](), [mem0-ts/src/client/mem0.ts:1-219](), [docs/openapi.json:1-18]()

### Key Responsibilities

| Responsibility | Implementation |
|---|---|
| **Authentication** | API key validation via client headers and endpoint checks [mem0/client/main.py:148-168](), [mem0-ts/src/client/mem0.ts:207-217]() |
| **Session Management** | `httpx.Client` (Python) or `axios` (TS) with configured timeouts and retry flows [mem0/client/main.py:9-11](), [mem0-ts/src/client/mem0.ts:1-2]() |
| **Request Formatting** | Payload construction, parameter validation, and entity-scoping rule enforcement [mem0/client/main.py:40-111](), [mem0-ts/src/client/mem0.ts:46-103]() |
| **Error Handling** | Response error translation via decorators and exception mapping [mem0/client/utils.py:19-50](), [mem0-ts/src/common/exceptions.ts:1-50]() |
| **Telemetry** | Event tracking via `capture_client_event()` and PostHog integration [mem0/client/main.py:31](), [mem0-ts/src/client/telemetry.ts:126-151]() |

Sources: [mem0/client/main.py:40-193](), [mem0-ts/src/client/mem0.ts:46-194](), [mem0/client/utils.py:1-50]()

## Initialization and Authentication

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant MC as "MemoryClient<br/>(mem0/client/main.py)"
    participant API as "PlatformAPI<br/>(/v1/ping/)"
    
    App->>MC: "MemoryClient(api_key='m0-...')"
    MC->>MC: "_validate_api_key()"
    MC->>API: "GET /v1/ping/"
    API-->>MC: "{org_id, project_id, user_email}"
    MC->>MC: "Configure client headers & stack"
    MC-->>App: "InitializedClientInstance"
```

Sources: [mem0/client/main.py:148-193](), [mem0-ts/src/client/mem0.ts:176-219]()

### Initialization Patterns

**Python (`MemoryClient` / `AsyncMemoryClient`)**:
```python
from mem0 import MemoryClient, AsyncMemoryClient

# Synchronous client
client = MemoryClient(api_key="your-api-key")

# Asynchronous client
async_client = AsyncMemoryClient(api_key="your-api-key")
```

**TypeScript (`MemoryClient`)**:
```typescript
import MemoryClient from 'mem0ai';

const client = new MemoryClient({ apiKey: 'your-api-key' });
```

Sources: [docs/platform/quickstart.mdx:49-58](), [docs/platform/features/async-client.mdx:14-26](), [mem0-ts/src/client/mem0.ts:196-219]()

## Core Memory Operations

### Add Operation

The `add()` method stores new memories. On the platform backend, this triggers an extraction pipeline that parses unstructured text or message sequences into distinct factual entities.

**Method Parameters**:
- `messages`: `str`, `dict`, or `List[dict]` containing conversational context.
- `options`: Optional typed parameters (`AddMemoryOptions`) including `infer`, `custom_categories`, `custom_instructions`, `timestamp`, and `expiration_date` [mem0-ts/src/client/mem0.types.ts:10-19]().
- Top-level entity identifiers: `user_id`, `agent_id`, `app_id`, `run_id`.

Sources: [docs/platform/quickstart.mdx:73-100](), [mem0-ts/src/client/mem0.types.ts:10-19]()

### Search Operation

The `search()` method queries managed memory collections. In Platform v3, entity IDs (such as `user_id`, `agent_id`, `app_id`, `run_id`) must be supplied via the `filters` dictionary; top-level entity arguments are explicitly rejected to enforce proper filter scoping [mem0/client/main.py:41-111](), [tests/test_client.py:72-96]().

```python
# Python Search Example
results = client.search(
    query="What are my dietary restrictions?",
    filters={"user_id": "user123"}
)
```

Sources: [mem0/client/main.py:41-111](), [docs/platform/quickstart.mdx:123-125](), [tests/test_client.py:72-96]()

### CRUD and History Operations

| Operation | Python Method | TypeScript Method | API Endpoint / Behavior |
|---|---|---|---|
| **Get Single** | `get(memory_id)` | `get(memoryId)` | `GET /v1/memories/{memory_id}/` [mem0/client/main.py:298-316]() |
| **Get All** | `get_all(filters=...)` | `getAll(options=...)` | `POST /v3/memories/` (requires filters) [docs/platform/features/async-client.mdx:78-92]() |
| **Update** | `update(memory_id, data)` | `update(memoryId, data)` | Updates existing memory node content [mem0-ts/src/client/mem0.types.ts:153-156]() |
| **Delete** | `delete(memory_id, ...)` | `delete(memoryId, ...)` | Deletes specific memory entry, supporting `delete_linked` [mem0-ts/src/client/mem0.types.ts:51-58]() |
| **Delete All** | `delete_all(...)` | `deleteAll(...)` | Purges memories matching entity filters [docs/platform/features/async-client.mdx:110-128]() |
| **History** | `history(memory_id)` | `history(memoryId)` | `GET /v1/memories/{memory_id}/history/` [docs/platform/features/async-client.mdx:130-144]() |

Sources: [docs/platform/features/async-client.mdx:78-144](), [mem0-ts/src/client/mem0.types.ts:51-156]()

## Entity Management and Project Configuration

### Entity Guards and Validation
The client enforces strict validation rules on entity keys. Empty or whitespace-only entity strings are rejected to prevent accidental wildcard queries across project scopes [mem0/client/main.py:102-110](), [mem0-ts/src/client/mem0.ts:89-103]().

### Project Management (`BaseProject` / `Project`)
Project-level settings are exposed via the `client.project` attribute (`mem0/client/project.py`). This allows administrative configuration of extraction rules, categories, and decay parameters [mem0/client/project.py:28-217]().

```python
# Updating project instructions in Python
client.project.update(
    custom_instructions="Extract only preference and profile details.",
    agent_custom_instructions="Extract tool invocation errors and retry strategies."
)
```

Sources: [mem0/client/main.py:102-110](), [mem0-ts/src/client/mem0.ts:89-103](), [mem0/client/project.py:28-217](), [docs/platform/features/custom-instructions.mdx:110-120]()

## Error Handling and Exceptions

Public methods translate underlying HTTP status codes into structured domain exceptions via error handlers [mem0/client/utils.py:19-50](), [mem0-ts/src/common/exceptions.ts:1-50]().

| Exception Class | HTTP Status | Description |
|---|---|---|
| `AuthenticationError` | 401 | Invalid or missing API key credential [mem0/client/utils.py:19-50]() |
| `ValidationError` | 400 | Invalid parameter formatting or top-level entity parameter usage [mem0/client/main.py:81-99]() |
| `RateLimitError` | 429 | Platform request rate limits exceeded [mem0/client/utils.py:19-50]() |
| `MemoryQuotaExceededError` | 402 | Account storage or operation quota reached [mem0/client/utils.py:19-50]() |

Sources: [mem0/client/utils.py:19-50](), [mem0-ts/src/common/exceptions.ts:1-50](), [mem0/client/main.py:81-99]()

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core-concepts/memory-operations/add.mdx](docs/core-concepts/memory-operations/add.mdx)
- [docs/core-concepts/memory-operations/delete.mdx](docs/core-concepts/memory-operations/delete.mdx)
- [docs/core-concepts/memory-operations/search.mdx](docs/core-concepts/memory-operations/search.mdx)
- [docs/core-concepts/memory-operations/update.mdx](docs/core-concepts/memory-operations/update.mdx)
- [docs/open-source/overview.mdx](docs/open-source/overview.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This document details the core operations (`add`, `search`, `get`, `get_all`, `update`, `delete`, `delete_all`, and `history`) that form the foundation of Mem0's memory management system [mem0/memory/main.py:1-76](). It covers the implementation details of the V3 additive pipeline, hybrid retrieval, scoping constraints, identity key protection, and the data structures returned by each operation.

## Overview

Mem0 provides two primary classes for memory operations:

- **Memory** (Open Source): Self-hosted memory management with full control over providers [mem0/memory/main.py:216-216]().
- **MemoryClient** (Platform): Managed API client for the hosted Mem0 platform [mem0/client/main.py:19-19]().

Both classes implement a consistent API contract, though the Platform version (V3) and recent OSS updates emphasize an "additive-only" extraction pipeline for performance and simplicity [docs/core-concepts/memory-operations/add.mdx:7-15]().

Sources: [mem0/memory/main.py:216-216](), [mem0/client/main.py:19-19](), [docs/core-concepts/memory-operations/add.mdx:7-15]()

---

## Core Operations

### Add Operation

The `add()` method captures facts from conversation messages [docs/core-concepts/memory-operations/add.mdx:8-15](). In the Open Source version, it supports two modes: intelligent inference (`infer=True`, default) or raw storage (`infer=False`) [docs/core-concepts/memory-operations/add.mdx:15-18]().

#### Add Operation Flow (OSS)

The diagram below bridges the natural language input to the internal code entities and storage managers during an `add` execution.

Title: "Add Operation Flow (OSS)"
```mermaid
graph TB
    Input["messages<br/>(str | dict | list)"]
    Validate["_validate_and_trim_entity_id()<br/>mem0/memory/main.py:175"]
    ParseVision["parse_vision_messages()<br/>mem0/memory/utils.py:57"]
    
    InferCheck{"infer=True?"}
    
    ExtractFacts["LlmFactory.create().generate_response()<br/>Extract facts via prompts.py"]
    SearchExisting["VectorStoreBase.search()<br/>Find similar memories"]
    DetermineActions["LlmFactory.create().generate_response()<br/>Determine ADD/UPDATE/DELETE"]
    
    ApplyActions["Process actions:<br/>_create_memory()<br/>_update_memory()<br/>_delete_memory()"]
    
    RawStore["Store raw:<br/>EmbedderFactory.create().embed()<br/>_create_memory()"]
    
    SQLite["SQLiteManager.add_history()<br/>mem0/memory/storage.py:150"]
    
    Input --> Validate
    Validate --> ParseVision
    ParseVision --> InferCheck
    
    InferCheck -->|Yes| ExtractFacts
    InferCheck -->|No| RawStore
    
    ExtractFacts --> SearchExisting
    SearchExisting --> DetermineActions
    DetermineActions --> ApplyActions
    
    ApplyActions --> SQLite
    RawStore --> SQLite
```
**Sources:** [mem0/memory/main.py:326-429](), [mem0/memory/main.py:431-642](), [mem0/memory/main.py:175-210](), [mem0/memory/utils.py:57-60]()

#### Inference vs Raw Mode
When `infer=True`, the system performs extraction using `ADDITIVE_EXTRACTION_PROMPT` or `PROCEDURAL_MEMORY_SYSTEM_PROMPT` [mem0/configs/prompts.py:20-24](). It then resolves conflicts by comparing new facts against existing memories retrieved from the `VectorStoreBase` implementation [mem0/vector_stores/base.py:1-50]().

When `infer=False`, messages are stored verbatim. Each message becomes a separate entry in the vector store with associated metadata [docs/core-concepts/memory-operations/add.mdx:41-43]().

#### Expiration Date and Metadata Scoping
The `add()` method accepts an optional `expiration_date` (formatted as `YYYY-MM-DD`) which is stored in the memory's payload [docs/core-concepts/memory-operations/add.mdx:18-18](). Caller-supplied metadata is filtered via `_strip_identity_keys` to ensure that tenant scoping fields (such as `user_id`, `agent_id`, `run_id`, and `actor_id`) cannot be overwritten arbitrarily [mem0/memory/main.py:138-162]().

Sources: [mem0/memory/main.py:138-210](), [mem0/configs/prompts.py:20-24](), [docs/core-concepts/memory-operations/add.mdx:18-43]()

---

### Search Operation

The `search()` method retrieves relevant memories using semantic similarity combined with optional BM25 keyword matching and entity boosting [docs/core-concepts/memory-operations/search.mdx:8-18]().

#### Search Implementation Details
The `search` function calculates a combined score if both vector and keyword search are enabled. It uses `score_and_rank` to merge results from semantic and BM25 pipelines [mem0/utils/scoring.py:69-74]().

Title: "Hybrid Search Retrieval Pipeline"
```mermaid
graph LR
    Query["query: str"]
    Embed["EmbedderFactory.create().embed()<br/>mem0/utils/factory.py:63"]
    
    subgraph Retrieval["Retrieval Pipeline"]
        Vector["VectorStoreBase.search()"]
        BM25["VectorStoreBase.keyword_search()"]
        Entity["extract_entities()<br/>mem0/utils/entity_extraction.py:61"]
    end
    
    Rank["score_and_rank()<br/>mem0/utils/scoring.py:73"]
    Rerank["RerankerFactory.create().rerank()<br/>mem0/utils/factory.py:65"]
    
    Query --> Embed
    Embed --> Vector
    Query --> BM25
    Query --> Entity
    Vector --> Rank
    BM25 --> Rank
    Entity --> Rank
    Rank --> Rerank
```
**Sources:** [mem0/memory/main.py:803-912](), [mem0/utils/scoring.py:69-74](), [docs/core-concepts/memory-operations/search.mdx:7-15]()

#### Parameters
| Parameter | Location | Description |
|-----------|----------|-------------|
| `query` | [tests/test_main.py:112]() | Natural language string to search for. |
| `filters` | [tests/test_main.py:123]() | Dictionary for metadata filtering. Entity IDs must be inside this dict [mem0/memory/main.py:165-173](). |
| `threshold` | [docs/core-concepts/memory-operations/search.mdx:16]() | Minimum similarity score (0.0 to 1.0). |
| `top_k` | [tests/test_main.py:135]() | Maximum number of candidate results to fetch. |
| `show_expired` | [tests/test_main.py:167]() | Boolean flag to include expired memories (hidden by default) [docs/core-concepts/memory-operations/add.mdx:18-18](). |

Sources: [mem0/memory/main.py:803-912](), [tests/test_main.py:112-168](), [docs/core-concepts/memory-operations/search.mdx:7-30]()

---

### Get and Get All Operations

- **`get(memory_id)`**: Retrieves a single memory by ID. It maps the raw vector store payload into a structured response dictionary containing metadata, timestamps, and hashes [tests/test_main.py:87-111](). Expired memories can still be fetched directly by ID.
- **`get_all(filters)`**: Lists memories based on filters. It supports pagination and filtering [tests/test_main.py:81-89](). Entity IDs like `user_id` **must** be passed inside the `filters` dictionary; top-level entity parameters are rejected via `_reject_top_level_entity_params` [mem0/memory/main.py:165-173]().

Sources: [mem0/memory/main.py:165-173](), [tests/test_main.py:81-111]()

---

### Update Operation

The `update()` method modifies an existing memory entry [docs/core-concepts/memory-operations/update.mdx:9-12](). It re-generates embeddings for the new text and updates the record in the underlying vector store [tests/test_main.py:57-63]().
- **Implementation**: Identity keys like `user_id` are immutable and stripped from metadata updates using `_strip_identity_keys` [mem0/memory/main.py:143-162](). In OSS SDKs, passing only `metadata` and/or `expiration_date` is supported while keeping existing text untouched [docs/core-concepts/memory-operations/update.mdx:149-151]().

Sources: [mem0/memory/main.py:143-162](), [docs/core-concepts/memory-operations/update.mdx:9-151](), [tests/test_main.py:57-63]()

---

### Delete and Delete All Operations

Mem0 provides several mechanisms to remove data safely:
1. `delete(memory_id)`: Removes a specific record by its unique ID [docs/core-concepts/memory-operations/delete.mdx:41-51]().
2. `delete_all(filters)`: Removes all memories matching criteria (e.g., all records for a specific `user_id`) [docs/core-concepts/memory-operations/delete.mdx:101-117](). Passing empty or whitespace-only entity IDs raises an error [docs/core-concepts/memory-operations/delete.mdx:140-142]().
3. Wildcard Deletion: Setting filters to `"*"` explicitly opts into bulk deletion across an entity type or an entire project [docs/core-concepts/memory-operations/delete.mdx:144-183]().
4. `reset()`: Completely clears the vector store and history database [tests/test_main.py:95-120](). This operation explicitly clears the `messages` and `history` tables in `SQLiteManager` [tests/test_main.py:125-144]().

Sources: [docs/core-concepts/memory-operations/delete.mdx:41-183](), [tests/test_main.py:95-144](), [mem0/memory/storage.py:128-149]()

---

### History Operation

The `history()` method tracks the lifecycle of a memory [tests/test_main.py:72-79](). It queries the `SQLiteManager` to return a chronological list of events (`ADD`, `UPDATE`, `DELETE`) associated with a specific `memory_id` [mem0/memory/storage.py:150-186]().

#### History Schema
The history is stored in a local SQLite table managed by `SQLiteManager` [mem0/memory/storage.py:11-18]().
- `memory_id`: The ID of the memory record [mem0/memory/storage.py:169]().
- `old_memory`: The content before an update [mem0/memory/storage.py:170]().
- `new_memory`: The content after an update or addition [mem0/memory/storage.py:171]().
- `event`: The action type (`ADD`/`UPDATE`/`DELETE`) [mem0/memory/storage.py:172]().

Sources: [mem0/memory/storage.py:11-186](), [tests/test_main.py:72-79]()

---

## Code Entity Summary

### Primary Classes
| Entity | File | Role |
|--------|------|------|
| `Memory` | [mem0/memory/main.py:216]() | Main entry point for OSS memory operations. |
| `AsyncMemory` | [mem0/memory/main.py:1289]() | Asynchronous implementation of the Memory class. |
| `SQLiteManager` | [mem0/memory/storage.py:11]() | Manages local history and message persistence. |
| `MemoryItem` | [mem0/configs/base.py:17]() | Pydantic model defining the structure of a memory record. |

### Key Utility Functions
| Function | File | Role |
|----------|------|------|
| `_reject_top_level_entity_params` | [mem0/memory/main.py:165]() | Ensures entity IDs are passed within filters. |
| `_strip_identity_keys` | [mem0/memory/main.py:143]() | Prevents modification of tenant scoping fields via metadata. |
| `parse_messages` | [mem0/memory/utils.py:56]() | Converts list of message dicts into a flat string for LLM processing. |
| `score_and_rank` | [mem0/utils/scoring.py:73]() | Fuses semantic and keyword search results. |

Sources: [mem0/memory/main.py](), [mem0/memory/storage.py](), [mem0/memory/utils.py](), [mem0/utils/scoring.py]()

---

# Page: Session Scoping and Filters

# Session Scoping and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



Session scoping and filters control memory isolation and retrieval precision in Mem0. Session identifiers (`user_id`, `agent_id`, `app_id`, `run_id`) partition memories into non-overlapping namespaces, while metadata filters enable fine-grained queries within those partitions. This system prevents data leakage between users, organizes multi-agent workflows, and supports ephemeral session contexts.

## Core Session Identifiers

Mem0 enforces memory isolation through hierarchical session identifiers. These identifiers are treated as reserved keys inmemory payloads and are validated to ensure they do not contain internal whitespace [mem0/memory/main.py:135-141](), [mem0/memory/main.py:205-208]().

| Identifier | Scope | Typical Lifespan | Example Use Case |
| :--- | :--- | :--- | :--- |
| `user_id` | Individual user/account | Weeks to years | Persistent user preferences, profile data |
| `agent_id` | Specific agent/assistant | Days to months | Agent-specific learning, operating modes |
| `app_id` | Application context | Weeks to months | White-label deployments, service isolation |
| `run_id` | Single conversation/session | Minutes to hours | Support tickets, temporary chat threads |

In the open-source implementation, these are defined in `ENTITY_PARAMS` [mem0/memory/main.py:135-135](). The system explicitly rejects these parameters if passed as top-level metadata to prevent tenant-scoping bypasses [mem0/memory/main.py:138-141](), [mem0/memory/main.py:165-173]().

Sources: [mem0/memory/main.py:135-141](), [mem0/memory/main.py:165-173](), [mem0/memory/main.py:205-208]()

---

## Session Scoping Architecture

### Identifier Processing and Validation

Identifiers are normalized and stored after validation. The function `_validate_and_trim_entity_id` coerces non-string values (such as database primary keys) to strings and trims whitespace [mem0/memory/main.py:175-209](). If an identifier contains internal whitespace, a `ValueError` is raised to maintain consistent scoping behavior across vector store providers [mem0/memory/main.py:205-208]().

Title: "Scoped Request Lifecycle"
```mermaid
graph TD
    subgraph "Natural Language & Call Site"
        NL["UserInput=\"I love Tokyo\""] --> A["Memory.add(messages, user_id=\"alice\")"]
        A --> B["_validate_and_trim_entity_id(\"alice\")"]
    end

    subgraph "Code Entity Space [mem0/memory/main.py]"
        B --> C["_add_to_vector_store()"]
        C --> D["LLM Fact Extraction"]
        D --> E["_strip_identity_keys(metadata)"]
    end

    subgraph "Storage Layer"
        E --> F["VectorStoreBase.insert()"]
        F -- "Payload includes" --> G["{\"user_id\": \"alice\", \"data\": \"...\"}"]
    end
```

Sources: [mem0/memory/main.py:143-162](), [mem0/memory/main.py:175-209](), [mem0/memory/main.py:756-768]()

### Identity Key Stripping and Security

To prevent callers from overriding tenant boundaries via metadata payloads, Mem0 implements `_strip_identity_keys`. This function checks user-provided metadata against `_IDENTITY_KEYS` (which includes `user_id`, `agent_id`, `run_id`, `app_id`, and `actor_id`) and strips any unauthorized matching keys [mem0/memory/main.py:138-162]().

Sources: [mem0/memory/main.py:138-162]()

### Identifier Translation to Filters

When searching or listing memories, Mem0 translates entity parameters into structured vector store filters.

Title: "Translation from Query to Filtered Search"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["Query: \"What are Morgan\\'s food alerts?\""]
    end

    subgraph "Code Entity Space [mem0/memory/main.py]"
        A["filters = {\"user_id\": \"traveler-42\"}"]
        B["Memory.search(query, filters=A)"]
        C["Embedder.embed(query)"]
        D["VectorStore.search(vectors, filters=A)"]
    end

    NL --> B
    B --> C
    C --> D
```

Sources: [mem0/memory/main.py:382-389](), [docs/platform/features/v2-memory-filters.mdx:1-10]()

---

## Metadata Filtering

Mem0 supports arbitrary metadata filtering alongside standard session identifiers. Metadata is passed as a dictionary during the `add` operation and stored alongside extracted facts [mem0/memory/main.py:756-768]().

### Filtering Capabilities and Operators

| Feature | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Identity Stripping** | Prevents metadata from overwriting scope | `_strip_identity_keys` removes `user_id`, `agent_id`, etc. from user-provided metadata [mem0/memory/main.py:143-162]() |
| **Logical Operators** | Combine multiple filters | Supports `AND`, `OR`, and `NOT` nesting [docs/platform/features/v2-memory-filters.mdx:1-10](), [docs/open-source/features/metadata-filtering.mdx:135-181]() |
| **Expiration Date** | Temporal scoping | `expiration_date` can be set during `add` and is filtered out by default in `search` [mem0/memory/main.py:365-375](), [tests/test_main.py:139-155]() |

Sources: [mem0/memory/main.py:143-162](), [mem0/memory/main.py:365-375](), [tests/test_main.py:69-86](), [docs/platform/features/v2-memory-filters.mdx:1-10](), [docs/open-source/features/metadata-filtering.mdx:135-181]()

---

## Multi-Agent Isolation and Partitioning

Isolation prevents context from one agent appearing in another's workspace. In the `Memory` class, this is enforced by ensuring each extracted fact is attributed to the correct entity ID [mem0/memory/main.py:756-768]().

### Fact Attribution
During the `add` process, if both `user_id` and `agent_id` are provided, the system attributes facts from user messages to the `user_id` and facts from assistant messages to the `agent_id` [docs/platform/features/entity-scoped-memory.mdx:80-84](). This creates a clean separation of concerns in multi-agent environments.

Sources: [mem0/memory/main.py:143-162](), [docs/platform/features/entity-scoped-memory.mdx:80-84](), [mem0/memory/main.py:756-768]()

---

## Technical Summary of Scoped Operations

| Operation | Implementation Detail |
| :--- | :--- |
| `add` | Validates entity IDs and strips identity keys from metadata before vector insertion [mem0/memory/main.py:284-315]() |
| `search` | Combines semantic search with mandatory filters; hides expired memories unless `show_expired=True` [mem0/memory/main.py:382-410]() |
| `delete_all` | Scopes deletion to specific entity identifiers to prevent accidental global wipes [mem0/memory/main.py:588-608]() |
| `history` | Retrieves temporal changes for a specific `memory_id`, often scoped to an `actor_id` [mem0/memory/storage.py:150-162]() |

Sources: [mem0/memory/main.py:284-315](), [mem0/memory/main.py:382-410](), [mem0/memory/main.py:588-608](), [mem0/memory/storage.py:150-162]()

---

# Page: Asynchronous Operations

# Asynchronous Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/rerankers/overview.mdx](docs/components/rerankers/overview.mdx)
- [docs/open-source/features/async-memory.mdx](docs/open-source/features/async-memory.mdx)
- [docs/open-source/features/overview.mdx](docs/open-source/features/overview.mdx)
- [docs/open-source/node-quickstart.mdx](docs/open-source/node-quickstart.mdx)
- [docs/open-source/python-quickstart.mdx](docs/open-source/python-quickstart.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This document covers Mem0's support for non-blocking asynchronous operations across Python and TypeScript SDKs. Asynchronous operations enable concurrent memory management, improved throughput, and better resource utilization in I/O-bound applications.

## Overview

Mem0 provides asynchronous APIs that allow applications to perform memory operations without blocking the main execution thread. This is particularly valuable for:

- **Web servers and APIs**: Handle multiple memory operations concurrently (e.g., inside FastAPI services).
- **Batch processing**: Process large volumes of memory operations in parallel using `asyncio.gather`.
- **Real-time applications**: Maintain responsiveness while managing memories.
- **High-throughput systems**: Maximize I/O utilization with concurrent requests to vector stores and LLM providers.

The async support is implemented differently across platforms:
- **Python**: `AsyncMemory` and `AsyncMemoryClient` classes with `async`/`await` syntax.
- **TypeScript**: The OSS `Memory` class is fully asynchronous, where every method returns a `Promise`.

Sources: [mem0/memory/main.py:1-41](), [docs/open-source/features/async-memory.mdx:7-22]()

## Python Async Architecture

The diagram below bridges the natural language space of memory operations to the code entities that implement them asynchronously across files.

### Memory Class to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["SelfHostedAsyncMemory"]
        NL2["HostedPlatformAsyncClient"]
    end

    subgraph "CodeEntitySpace"
        AsyncMemoryClass["AsyncMemory"] --> F1["mem0/memory/main.py"]
        AsyncMemoryClientClass["AsyncMemoryClient"] --> F2["mem0/client/main.py"]
        VectorStoreFactoryClass["VectorStoreFactory"] --> F3["mem0/utils/factory.py"]
        SQLiteManagerClass["SQLiteManager"] --> F4["mem0/memory/storage.py"]
    end

    NL1 --> AsyncMemoryClass
    NL2 --> AsyncMemoryClientClass
```

Sources: [mem0/memory/main.py:1-41](), [mem0/memory/storage.py:11-19](), [mem0/utils/factory.py:62-67]()

### AsyncMemory Class (Self-Hosted)

The `AsyncMemory` class provides async/await versions of all core memory operations for self-hosted deployments. It mirrors the synchronous `Memory` class API but utilizes coroutines for I/O operations.

#### Initialization

```python
from mem0 import AsyncMemory
from mem0.configs.base import MemoryConfig

# Initialize with configuration
config = MemoryConfig()
memory = AsyncMemory(config=config)
```

#### Key Methods

All methods from the synchronous `Memory` class have async equivalents in `AsyncMemory`. These methods utilize `asyncio` to prevent blocking the event loop during LLM extraction or Vector Store I/O.

| Synchronous Method | Async Method | Description |
|-------------------|--------------|-------------|
| `add()` | `await add()` | Add memories from messages (uses LLM for extraction) |
| `search()` | `await search()` | Search memories by query (semantic + keyword) |
| `get()` | `await get()` | Retrieve memory by ID |
| `get_all()` | `await get_all()` | List all memories with filters |
| `update()` | `await update()` | Update existing memory |
| `delete()` | `await delete()` | Delete memory by ID |
| `delete_all()` | `await delete_all()` | Bulk delete based on filters |
| `history()` | `await history()` | Retrieve history for a specific memory ID |
| `reset()` | `await reset()` | Clears all memories and history tables |

Sources: [tests/memory/test_main.py:146-170](), [tests/test_memory.py:150-170](), [docs/open-source/features/async-memory.mdx:32-44]()

### AsyncMemoryClient Class (Platform)

The `AsyncMemoryClient` class provides async operations for the hosted Mem0 Platform API. It uses `httpx.AsyncClient` for non-blocking HTTP requests.

#### Concurrent Operations Example

Using `asyncio.gather` allows for high-concurrency memory ingestion, effectively parallelizing the network requests to the platform.

```python
import asyncio
from mem0 import AsyncMemoryClient

async def batch_operations():
    client = AsyncMemoryClient(api_key="your_key")

    tasks = [
        client.add(
            messages=[{"role": "user", "content": f"Message {i}"}],
            user_id=f"user_{i}"
        )
        for i in range(5)
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

Sources: [docs/open-source/features/async-memory.mdx:100-118]()

## TypeScript Async Implementation

In the TypeScript SDK, the `Memory` class is designed as an asynchronous interface from the ground up. Every core method returns a `Promise`.

### TypeScript Memory Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTS["TypeScriptAsyncMemoryInterface"]
    end

    subgraph "CodeEntitySpace"
        MemoryEntry["Memory"] --> OSS["mem0ai/oss"]
        ADD["add()"] --> LLM["LlmFactory.create()"]
        SEARCH["search()"] --> EMB["EmbedderFactory.create()"]
    end

    NLTS --> MemoryEntry
```

Sources: [docs/open-source/node-quickstart.mdx:23-48]()

## Performance Considerations

### Concurrency vs. Blocking

Asynchronous operations significantly reduce the total time for batch tasks by overlapping I/O wait times, such as waiting for LLM responses or vector database writes.

```mermaid
graph LR
    subgraph "SynchronousFlow"
        S1["add(msg1)<br/>Wait for LLM/DB"]
        S2["add(msg2)<br/>Wait for LLM/DB"]
        STotal["Total: S1 + S2"]
    end

    subgraph "AsynchronousFlow"
        A1["await add(msg1)"]
        A2["await add(msg2)"]
        ATotal["asyncio.gather(A1, A2)<br/>Total: max(A1, A2)"]
    end

    S1 --> S2 --> STotal
    A1 -. concurrent .-> ATotal
    A2 -. concurrent .-> ATotal
```

### Internal Implementation Details

The `AsyncMemory` class utilizes native `asyncio` patterns for extraction and storage. In the `add` operation, Mem0 uses single-pass extraction logic which minimizes LLM overhead. If the LLM response is invalid or empty, the async pipeline gracefully returns an empty list and logs the warning.

Sources: [tests/memory/test_main.py:51-82](), [mem0/memory/main.py:1-41]()

## Best Practices

1. **Lifecycle Management**: Wrap `AsyncMemory` in an async context manager or use FastAPI startup/shutdown hooks to ensure that components like `SQLiteManager` (which handles history and message storage) and vector store connections are managed correctly. `AsyncMemory.reset()` specifically clears both `messages` and `history` tables in the underlying database.
2. **Resilience**: Implement retries with exponential backoff for network-bound async operations when using `AsyncMemoryClient` or remote vector stores.
3. **Event Loop Awareness**: `AsyncMemory` expects a running event loop. Always call it inside `async def` functions or via `asyncio.run()`.
4. **Metadata Preservation**: When using `update()`, ensure metadata is passed correctly to preserve contextual information. The async `update` method correctly forwards metadata to the underlying storage layer and protects identity keys (e.g., `user_id`, `agent_id`) from being overwritten.

Sources: [mem0/memory/storage.py:128-149](), [tests/memory/test_main.py:152-175](), [mem0/memory/main.py:143-162](), [docs/open-source/features/async-memory.mdx:75-99]()

---

# Page: Proxy Integration

# Proxy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/organizations-projects.mdx](docs/api-reference/organizations-projects.mdx)
- [docs/platform/features/async-client.mdx](docs/platform/features/async-client.mdx)
- [docs/platform/features/custom-instructions.mdx](docs/platform/features/custom-instructions.mdx)
- [mem0-ts/src/client/tests/memoryClient.crud.test.ts](mem0-ts/src/client/tests/memoryClient.crud.test.ts)
- [mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts](mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts)
- [mem0-ts/src/client/tests/memoryClient.project.test.ts](mem0-ts/src/client/tests/memoryClient.project.test.ts)
- [mem0-ts/src/client/tests/memoryClient.search.test.ts](mem0-ts/src/client/tests/memoryClient.search.test.ts)
- [mem0/client/project.py](mem0/client/project.py)
- [mem0/client/types.py](mem0/client/types.py)
- [mem0/proxy/main.py](mem0/proxy/main.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_client_entity_guards.py](tests/test_client_entity_guards.py)
- [tests/test_project.py](tests/test_project.py)
- [tests/test_proxy.py](tests/test_proxy.py)

</details>



## Purpose and Scope

The Mem0 proxy provides transparent memory integration into LLM chat completions through LiteLLM. This proxy intercepts chat completion requests, automatically searches for relevant memories, injects them into the conversation context, and stores new information for future retrieval. The proxy mimics the OpenAI chat completions API while adding memory capabilities.

The proxy is implemented in `mem0/proxy/main.py` [mem0/proxy/main.py:1-185]() and supports both the open-source `Memory` class and the hosted `MemoryClient`.

Sources: [mem0/proxy/main.py:1-185]()

## Architecture Overview

The proxy architecture consists of three primary classes that wrap memory operations around LiteLLM completion calls:

```mermaid
graph TB
    subgraph "Client_Application"
        UserApp["User Application"]
    end
    
    subgraph "Mem0_Proxy_Layer"
        Mem0Class["Mem0 mem0/proxy/main.py"]
        ChatClass["Chat mem0/proxy/main.py"]
        CompletionsClass["Completions mem0/proxy/main.py"]
    end
    
    subgraph "Memory_Backend"
        MemoryOSS["Memory mem0/memory/main.py"]
        MemoryPlatform["MemoryClient mem0/client/main.py"]
    end
    
    subgraph "LLM_Integration"
        LiteLLMComp["litellm.completion"]
    end
    
    UserApp --> Mem0Class
    Mem0Class -- "self.chat" --> ChatClass
    ChatClass -- "self.completions" --> CompletionsClass
    
    Mem0Class -- "initializes" --> MemoryOSS
    Mem0Class -- "initializes" --> MemoryPlatform
    
    CompletionsClass -- "calls add/search" --> MemoryOSS
    CompletionsClass -- "calls add/search" --> MemoryPlatform
    CompletionsClass -- "calls litellm.completion" --> LiteLLMComp
    
    LiteLLMComp --> ExternalLLM["External LLM Provider"]
```
Sources: [mem0/proxy/main.py:23-50](), [tests/test_proxy.py:1-101]()

## Core Components

### Mem0 Class

The `Mem0` class [mem0/proxy/main.py:23-37]() serves as the entry point for proxy initialization and supports two initialization modes:

1. **Platform Mode**: Initializes with `MemoryClient` if an `api_key` is provided [mem0/proxy/main.py:30-31]().
2. **OSS Mode**: Initializes with a local `Memory` instance using a configuration dictionary or default settings [mem0/proxy/main.py:32-33]().

The class exposes a `chat` attribute that provides the chat completions interface via the `Chat` class [mem0/proxy/main.py:35]().

Sources: [mem0/proxy/main.py:23-37]()

### Chat and Completions Classes

The `Chat` class [mem0/proxy/main.py:38-41]() provides a namespace similar to the OpenAI client structure. It initializes a `Completions` instance [mem0/proxy/main.py:43-143]() that handles the actual completion logic.

**Key Methods in `Completions`:**

| Method | Parameters | Returns | Description |
| :--- | :--- | :--- | :--- |
| `create()` | `model`, `messages`, `user_id`, `agent_id`, `run_id`, `**kwargs` | `litellm.ModelResponse` | Intercepts the request, manages memory, and calls LiteLLM. |
| `_prepare_messages()` | `messages` | `List[dict]` | Ensures a system prompt is present, prepending `MEMORY_ANSWER_PROMPT` [mem0/proxy/main.py:144-147]() if missing. |
| `_async_add_to_memory()`| `messages`, IDs, metadata | `None` | Spawns a daemon thread to store the conversation in memory without blocking [mem0/proxy/main.py:149-161](). |
| `_fetch_relevant_memories()`| `messages`, IDs, filters | `List` | Queries the memory backend using the last 6 messages as context [mem0/proxy/main.py:163-174](). |

Sources: [mem0/proxy/main.py:38-174]()

## Data Flow and Memory Injection

The following sequence diagram illustrates the complete request lifecycle when using the proxy:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Comp as "Completions.create()"
    participant Mem as "Memory / MemoryClient"
    participant Lite as "litellm.completion()"
    
    App->>Comp: create(model, messages, user_id, ...)
    
    Note over Comp: "Check function calling support"
    Comp->>Comp: litellm.supports_function_calling(model)
    
    Note over Comp: "Async Memory Storage"
    Comp->>Mem: _async_add_to_memory(messages)
    
    Note over Comp: "Memory Retrieval"
    Comp->>Mem: _fetch_relevant_memories(messages)
    Mem-->>Comp: relevant_memories
    
    Note over Comp: "Context Enhancement"
    Comp->>Comp: _format_query_with_memories()
    
    Note over Comp: "LLM Invocation"
    Comp->>Lite: completion(enhanced_messages, **kwargs)
    Lite-->>Comp: response
    
    Comp->>Comp: capture_event("mem0.chat.create")
    Comp-->>App: response
```
Sources: [mem0/proxy/main.py:90-142](), [mem0/proxy/main.py:149-182]()

### Memory Retrieval and Formatting

When a user message is detected as the last item in the `messages` list, the proxy performs memory injection [mem0/proxy/main.py:100-106]():

1. **Search Context**: The proxy extracts the last 6 messages to form a search query [mem0/proxy/main.py:165]().
2. **Search Execution**: It calls `self.mem0_client.search()` with the generated query and provided filters [mem0/proxy/main.py:167-174]().
3. **Context Formatting**: The `_format_query_with_memories` method joins the retrieved facts into a single string [mem0/proxy/main.py:176-182]().
4. **Content Update**: The retrieved facts are prepended or combined into the content of the final user message [mem0/proxy/main.py:105]().

Sources: [mem0/proxy/main.py:100-106](), [mem0/proxy/main.py:163-182]()

### Asynchronous Storage

To prevent memory storage from increasing latency for the end-user, the proxy uses `threading.Thread` with `daemon=True` to call `self.mem0_client.add()` in the background [mem0/proxy/main.py:149-161]().

Sources: [mem0/proxy/main.py:149-161]()

## Configuration and Usage

### Initialization

The proxy can be initialized to use either the local memory engine or the Mem0 platform.

```python
from mem0.proxy.main import Mem0

# Mode 1: Platform (MemoryClient)
mem0_platform = Mem0(api_key="m0-xxx")

# Mode 2: OSS (Memory)
config = {
    "vector_store": {"provider": "chroma", "config": {"path": "./db"}},
    "llm": {"provider": "openai", "config": {"model": "gpt-4o"}}
}
mem0_oss = Mem0(config=config)
```
Sources: [mem0/proxy/main.py:23-37]()

### LiteLLM Integration

The proxy utilizes LiteLLM's unified interface to support over 100+ LLM providers. It validates that the selected model supports function calling before proceeding [mem0/proxy/main.py:95-98](). All standard OpenAI-compatible parameters (e.g., `temperature`, `tools`, `response_format`) are forwarded directly to `litellm.completion()` [mem0/proxy/main.py:107-137]().

Sources: [mem0/proxy/main.py:95-137]()

### Telemetry and Tracking

Every successful completion through the proxy triggers a telemetry event via `capture_event` (for OSS) or `capture_client_event` (for Platform) with the event name `mem0.chat.create` [mem0/proxy/main.py:138-142]().

Sources: [mem0/proxy/main.py:138-142]()

---

# Page: Intelligent Memory Processing

# Intelligent Memory Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/embeddings/ollama.ts](mem0-ts/src/oss/src/embeddings/ollama.ts)
- [mem0-ts/src/oss/src/llms/base.ts](mem0-ts/src/oss/src/llms/base.ts)
- [mem0-ts/src/oss/src/llms/ollama.ts](mem0-ts/src/oss/src/llms/ollama.ts)
- [mem0-ts/src/oss/src/prompts/index.ts](mem0-ts/src/oss/src/prompts/index.ts)
- [mem0-ts/src/oss/tests/extract-json.test.ts](mem0-ts/src/oss/tests/extract-json.test.ts)
- [mem0-ts/src/oss/tests/ollama-embedder.test.ts](mem0-ts/src/oss/tests/ollama-embedder.test.ts)
- [mem0-ts/src/oss/tests/remove-code-blocks.test.ts](mem0-ts/src/oss/tests/remove-code-blocks.test.ts)
- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/embeddings/huggingface.py](mem0/embeddings/huggingface.py)
- [mem0/embeddings/ollama.py](mem0/embeddings/ollama.py)
- [mem0/memory/utils.py](mem0/memory/utils.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/embeddings/test_gemini_embeddings.py](tests/embeddings/test_gemini_embeddings.py)
- [tests/embeddings/test_huggingface_embeddings.py](tests/embeddings/test_huggingface_embeddings.py)
- [tests/embeddings/test_langchain_embeddings.py](tests/embeddings/test_langchain_embeddings.py)
- [tests/embeddings/test_ollama_embeddings.py](tests/embeddings/test_ollama_embeddings.py)
- [tests/memory/test_memory_utils.py](tests/memory/test_memory_utils.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)

</details>



## Purpose and Scope

This document explains Mem0's intelligent memory processing system. In the current architecture, the system utilizes an **Additive Extraction** model powered by Large Language Models (LLMs) to extract structured facts from conversations, normalize outputs, deduplicate in-context, and maintain temporal and graph links without complex destructive overwrite logic.

For basic memory operations, see [Memory Operations](3.3). For information about multi-level memory architecture, see [Session Scoping and Filters](3.4).

Sources: [mem0/memory/utils.py:15-112](), [mem0/configs/prompts.py:15-111]()

## Overview

Mem0 supports two memory processing modes controlled by the `infer` parameter in the `add()` method. The extraction pipeline simplifies the extraction process into single-pass LLM calls using dedicated prompts [mem0/memory/utils.py:15-29]().

| Mode | Parameter | Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| **Direct Mode** | `infer=False` | Messages stored as-is without processing or extraction. | Raw conversation logging, minimal latency. |
| **Intelligent Mode** | `infer=True` (default) | Single-pass additive extraction, normalization, and entity linking. | Personalized AI applications, long-term context. |

In intelligent mode, Mem0 transforms conversational data into structured memory entries that accumulate over time.

Sources: [mem0/memory/utils.py:15-29](), [mem0/configs/prompts.py:15-111]()

## Architecture

### Extraction and Normalization Pipeline Data Flow

The processing pipeline handles raw message inputs, formats prompts with date and constraints, executes LLM generation, extracts JSON, cleans code blocks, and normalizes facts [mem0/memory/utils.py:36-112]().

Title: "Intelligent Memory Processing Data Flow"
```mermaid
flowchart TD
    A["Memory.add(messages, infer=True)"] --> B{infer mode?}
    B -->|False| C["Direct Storage"]
    B -->|True| D["Intelligent Processing Pipeline"]
    
    D --> E["get_fact_retrieval_messages()"]
    E --> F["ensure_json_instruction(system_prompt, user_prompt)"]
    F --> G["LLM Generation"]
    
    G --> H["extract_json(text)"]
    H --> I["remove_code_blocks(content)"]
    I --> J["normalize_facts(raw_facts)"]
    
    J --> K["Vector Store & Entity Graph Persistence"]
```

Sources: [mem0/memory/utils.py:15-158](), [mem0/configs/prompts.py:15-111]()

### Component Interaction (Code Entity Space)

Title: "Code Entity Interaction for Intelligent Processing"
```mermaid
graph TB
    subgraph "Memory Utility Space (mem0/memory/utils.py)"
        frm["get_fact_retrieval_messages()"]
        ej["ensure_json_instruction()"]
        excj["extract_json()"]
        rcb["remove_code_blocks()"]
        norm["normalize_facts()"]
    end
    
    subgraph "Prompt Configuration (mem0/configs/prompts.py)"
        ufp["USER_MEMORY_EXTRACTION_PROMPT"]
        afp["AGENT_MEMORY_EXTRACTION_PROMPT"]
        frp["FACT_RETRIEVAL_PROMPT"]
    end
    
    subgraph "TypeScript SDK Schema (mem0-ts/src/oss/src/prompts/index.ts)"
        zod_fact["FactRetrievalSchema"]
        zod_item["factItem"]
    end

    frm --> ufp
    frm --> afp
    frm --> frp
    ej --> frm
    norm --> zod_item
    zod_fact --> zod_item
```

Sources: [mem0/memory/utils.py:15-158](), [mem0/configs/prompts.py:15-111](), [mem0-ts/src/oss/src/prompts/index.ts:5-17]()

## Fact Extraction, Normalization, and Deduplication

### Prompt Construction and JSON Enforcement

When processing conversations, `get_fact_retrieval_messages()` selects between user and agent memory extraction prompts [mem0/memory/utils.py:15-29](). Because OpenAI and other providers require explicit instruction when using JSON response formats, `ensure_json_instruction()` validates that the word `json` exists in the combined prompt string, appending structural format guidelines if missing [mem0/memory/utils.py:36-58]().

```python
def ensure_json_instruction(system_prompt, user_prompt):
    combined = (system_prompt + user_prompt).lower()
    if "json" not in combined:
        system_prompt += (
            "\n\nYou must return your response in valid JSON format "
            "with a 'facts' key containing an array of strings."
        )
    return system_prompt, user_prompt
```

Sources: [mem0/memory/utils.py:15-58](), [mem0/configs/prompts.py:15-111]()

### Output Cleaning and Fact Normalization

LLMs—particularly smaller models like `llama3.1:8b` or reasoning models—frequently return malformed wrappers, markdown blocks, `<think>` tags, or objects instead of strings (e.g., `{"fact": "..."}` or `{"text": "..."}`). Mem0 provides robust utility functions to handle these cases:

1. **`remove_code_blocks()`**: Strips enclosing markdown code blocks (` ```json ... ``` `) and removes `<think>` reasoning sections [mem0/memory/utils.py:115-137]().
2. **`extract_json()`**: Locates JSON boundaries (`{` and `}`) when conversational filler surrounds the output [mem0/memory/utils.py:141-158]().
3. **`normalize_facts()`**: Iterates over raw LLM facts, gracefully unwrapping dictionaries containing `fact` or `text` keys, falling back to string coercion or dropping invalid entries with warnings [mem0/memory/utils.py:90-112]().

The TypeScript SDK mirrors this validation behavior using Zod schemas (`FactRetrievalSchema` and `factItem`) [mem0-ts/src/oss/src/prompts/index.ts:5-17]().

Sources: [mem0/memory/utils.py:90-158](), [mem0-ts/src/oss/src/prompts/index.ts:5-17]()

## Summary of Key Utilities

| Utility Function / Class | File Path | Role |
| :--- | :--- | :--- |
| `get_fact_retrieval_messages()` | `mem0/memory/utils.py` | Selects user or agent extraction prompts based on configuration [mem0/memory/utils.py:15-29](). |
| `ensure_json_instruction()` | `mem0/memory/utils.py` | Guarantees json formatting instructions are present in prompt payloads [mem0/memory/utils.py:36-58](). |
| `normalize_facts()` | `mem0/memory/utils.py` | Standardizes LLM output dictionaries and strings into flat lists [mem0/memory/utils.py:90-112](). |
| `remove_code_blocks()` | `mem0/memory/utils.py` | Removes markdown code wrappers and `<think>` reasoning tags [mem0/memory/utils.py:115-137](). |
| `extract_json()` | `mem0/memory/utils.py` | Extracts JSON substring from raw model responses [mem0/memory/utils.py:141-158](). |
| `FactRetrievalSchema` | `mem0-ts/src/oss/src/prompts/index.ts` | TypeScript Zod schema validating and transforming extracted facts [mem0-ts/src/oss/src/prompts/index.ts:12-17](). |

Sources: [mem0/memory/utils.py:15-158](), [mem0-ts/src/oss/src/prompts/index.ts:5-17]()

---

# Page: Retrieval, Scoring and Reranking Pipeline

# Retrieval, Scoring and Reranking Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/rerankers/config.mdx](docs/components/rerankers/config.mdx)
- [docs/components/rerankers/custom-prompts.mdx](docs/components/rerankers/custom-prompts.mdx)
- [docs/components/rerankers/models/cohere.mdx](docs/components/rerankers/models/cohere.mdx)
- [docs/components/rerankers/models/huggingface.mdx](docs/components/rerankers/models/huggingface.mdx)
- [docs/components/rerankers/optimization.mdx](docs/components/rerankers/optimization.mdx)
- [docs/open-source/features/reranker-search.mdx](docs/open-source/features/reranker-search.mdx)
- [mem0-ts/src/oss/src/utils/scoring.ts](mem0-ts/src/oss/src/utils/scoring.ts)
- [mem0-ts/src/oss/tests/scoring.test.ts](mem0-ts/src/oss/tests/scoring.test.ts)
- [mem0/configs/rerankers/llm.py](mem0/configs/rerankers/llm.py)
- [mem0/reranker/llm_reranker.py](mem0/reranker/llm_reranker.py)
- [mem0/utils/scoring.py](mem0/utils/scoring.py)
- [mem0/vector_stores/langchain.py](mem0/vector_stores/langchain.py)
- [tests/rerankers/test_llm_reranker_config.py](tests/rerankers/test_llm_reranker_config.py)
- [tests/rerankers/test_llm_reranker_rerank.py](tests/rerankers/test_llm_reranker_rerank.py)
- [tests/utils/test_scoring.py](tests/utils/test_scoring.py)
- [tests/vector_stores/test_langchain_vector_store.py](tests/vector_stores/test_langchain_vector_store.py)

</details>



## Purpose and Scope
This page documents the multi-signal retrieval, score fusion, memory decay, and reranking pipeline in Mem0. It details how semantic search, BM25/keyword search, and entity boosting signals are combined and normalized via `mem0/utils/scoring.py` [mem0/utils/scoring.py:1-139](), tested in `tests/utils/test_scoring.py` [tests/utils/test_scoring.py:1-161](), and refined through rerankers such as `LLMReranker` [mem0/reranker/llm_reranker.py:1-173]() and multi-provider configurations [docs/open-source/features/reranker-search.mdx:1-144]().

---

## 1. Multi-Signal Retrieval Architecture

Mem0 supports a hybrid retrieval model combining multiple relevance signals to ensure high recall and precision:
1. **Semantic (Vector) Search**: Embeds the user query and performs approximate nearest neighbor search via vector store abstractions like `Langchain.search()` [mem0/vector_stores/langchain.py:104-142]() to fetch semantically similar memories.
2. **BM25 / Keyword Search**: Computes lexical overlap using BM25 scoring. Parameters like midpoint and steepness are dynamically computed based on query length via `get_bm25_params()` [mem0/utils/scoring.py:16-41]().
3. **Entity Boosting**: Boosts memories tied to specific identified entities extracted during memory processing or context analysis.

Sources: [mem0/vector_stores/langchain.py:104-142](), [mem0/utils/scoring.py:16-41]()

---

## 2. Score Fusion and Normalization (`mem0/utils/scoring.py`)

The core score fusion logic resides in `score_and_rank()` [mem0/utils/scoring.py:60-139](), which combines semantic scores, normalized BM25 keyword scores, and entity boosts into a unified final score using an adaptive divisor.

### Key Functions and Mechanics
- `get_bm25_params(query, lemmatized)`: Adjusts BM25 sigmoid midpoint and steepness dynamically based on word counts (e.g., short queries use midpoint `5.0` and steepness `0.7`, while long queries shift parameters) [mem0/utils/scoring.py:16-41]().
- `normalize_bm25(raw_score, midpoint, steepness)`: Normalizes raw BM25 scores into a `[0.0, 1.0]` range using a logistic sigmoid function [mem0/utils/scoring.py:43-54]().
- `score_and_rank(semantic_results, bm25_scores, entity_boosts, threshold, top_k, explain)`: 
  - Filters out candidates whose semantic score falls below the `threshold` (treating `None` scores safely as `0.0`) [mem0/utils/scoring.py:110-112]().
  - Computes a dynamic `max_possible_score` divisor depending on which signals are active (semantic only = `1.0`, semantic + BM25 = `2.0`, semantic + BM25 + entity = `2.5`, using `ENTITY_BOOST_WEIGHT = 0.5`) [mem0/utils/scoring.py:57-102]().
  - Clamps final scores to `1.0` and optionally appends detailed breakdown metadata in `score_details` when `explain=True` [mem0/utils/scoring.py:119-136]().

Sources: [mem0/utils/scoring.py:1-139](), [tests/utils/test_scoring.py:1-161]()

---

## 3. Memory Decay and Temporal Reasoning

Memory Decay introduces a soft ranking bias at search time to favor recently-accessed or fresh memories over stale ones without hard-filtering candidates.

### Decay Mechanics
- **Scaling Factor**: Ranging between floor and ceiling limits to modulate final ranking weights based on access recency and timestamp metadata.
- **Candidate Pool Widening**: The retrieval pipeline over-fetches candidates to ensure reordering has sufficient headroom across vector backends.
- **Access History Reinforcement**: Each returned memory increments its access count, while un-accessed legacy memories fallback to their event or update timestamps.

Sources: [mem0/utils/scoring.py:60-139]()

---

## 4. Reranking Pipeline (`mem0/reranker/llm_reranker.py`)

When advanced precision is required (`rerank=True`), retrieved candidates undergo cross-encoder or LLM-based reranking [docs/open-source/features/reranker-search.mdx:1-144](), [mem0/reranker/llm_reranker.py:107-173]().

### LLMReranker Implementation
`LLMReranker` evaluates candidate documents against the search query using an LLM configured via `LLMRerankerConfig` [mem0/configs/rerankers/llm.py:8-54]() with specialized system instructions [mem0/reranker/llm_reranker.py:13-89]().
- **Input Truncation**: Inputs are truncated to `_MAX_INPUT_LEN` (4000 characters) to prevent prompt flooding [mem0/reranker/llm_reranker.py:91-140]().
- **Score Extraction**: `_extract_score(response_text)` parses decimal or integer tokens via regex, clamping values strictly between `0.0` and `1.0` (defaulting to `0.5` on parse failure) [mem0/reranker/llm_reranker.py:94-105]().
- **Sorting**: Documents are sorted by `rerank_score` in descending order before returning the top-k subset [mem0/reranker/llm_reranker.py:164-173]().
- **Supported Providers**: Includes hosted solutions like `Cohere` and `Zero Entropy`, local cross-encoders via `SentenceTransformer` or `HuggingFace`, and prompt-driven scoring via `LLMReranker` [docs/open-source/features/reranker-search.mdx:26-141]().

Sources: [mem0/reranker/llm_reranker.py:1-173](), [mem0/configs/rerankers/llm.py:1-54](), [docs/open-source/features/reranker-search.mdx:1-144]()

---

## 5. End-to-End Pipeline Data Flow

The following diagrams illustrate the retrieval flow, mapping natural language user intent down to the concrete python codebase functions and vector store abstractions.

### Diagram: Natural Language to Code Entity Retrieval Space

```mermaid
graph TD
    NLQuery["Natural Language Query"] --> MemClass["Memory.search()"]
    MemClass --> Embedder["LlmFactory.create()"]
    Embedder --> VectorSearch["Langchain.search()"]
    
    subgraph "Code Entity Space"
        VectorSearch --> ParseOutput["Langchain._parse_output()"]
        ParseOutput --> ScoringModule["score_and_rank() in mem0/utils/scoring.py"]
        ScoringModule --> BM25Calc["get_bm25_params() & normalize_bm25()"]
        ScoringModule --> RerankerModule["LLMReranker.rerank() in mem0/reranker/llm_reranker.py"]
    end
    
    RerankerModule --> FinalResults["Final Ranked Memory Results"]
```

Sources: [mem0/utils/scoring.py:1-139](), [mem0/reranker/llm_reranker.py:107-173](), [mem0/vector_stores/langchain.py:34-142]()

### Diagram: Multi-Signal Score Fusion Workflow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Memory as "Memory Class"
    participant VectorStore as "Langchain"
    participant Scoring as "score_and_rank()"
    participant Reranker as "LLMReranker"

    Client->>Memory: search(query, filters, rerank=True)
    Memory->>VectorStore: search(query, vectors, top_k, filters)
    VectorStore-->>Memory: OutputData Candidates & Semantic Scores
    Memory->>Scoring: score_and_rank(results, bm25_scores, entity_scores, threshold)
    Note over Scoring: Validates threshold, computes adaptive divisor, merges signals
    Scoring-->>Memory: Fused & Normalized Results
    Memory->>Reranker: rerank(query, documents, top_k)
    Note over Reranker: Evaluates prompt, extracts scores [0.0, 1.0], sorts docs
    Reranker-->>Memory: Reranked Documents
    Memory-->>Client: Final Sorted Memory List
```

Sources: [mem0/utils/scoring.py:60-139](), [mem0/reranker/llm_reranker.py:107-173](), [mem0/vector_stores/langchain.py:104-142]()

---

# Page: Entity Linking and Graph Memory

# Entity Linking and Graph Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This page provides a high-level overview of Mem0's built-in entity extraction and entity-linking graph layer, which organizes memories into a connected relational structure and enhances semantic retrieval [docs/platform/features/graph-memory.mdx:3-7](). Mem0 utilizes a native, built-in graph architecture that eliminates the need to provision external graph databases [docs/platform/features/graph-memory.mdx:8-9](), while supporting custom vector and metadata backends [mem0/memory/main.py:17-75]().

For detailed technical documentation, refer to the following child pages:
- [Graph Memory Overview](#4.1) — Explain what graph memory is now (built-in entity store collection), when it applies, and how it differs from vector-only retrieval
- [Entity and Relationship Extraction](#4.2) — Document `mem0/utils/entity_extraction.py` and its TypeScript counterpart, spaCy-based entity extraction, batch extraction, and Cypher-safe sanitization helpers
- [Entity Store and Search Boosting](#4.3) — Document the `{collection}_entities` vector collection, `_upsert_entity`/`_link_entities_for_memory`, `linked_memory_ids` chains, and entity-based search boosting

Sources: [docs/platform/features/graph-memory.mdx:3-9](), [mem0/memory/main.py:17-75]()

---

## 4.1 Graph Memory Overview

Graph memory bridges isolated vector embeddings by tracking explicit connections between entities (people, places, organizations, and concepts) mentioned across separate memories [docs/platform/features/graph-memory.mdx:6]() [docs/platform/features/graph-memory.mdx:31](). Unlike vector-only retrieval—which ranks chunks purely on semantic similarity to a query vector—graph memory injects relational context by boosting memories that share common entity nodes [docs/platform/features/graph-memory.mdx:39]().

In the native architecture, graph construction occurs automatically during memory ingestion and leverages an internal entity store collection rather than requiring a dedicated graph database like Neo4j [docs/platform/features/graph-memory.mdx:8-9]().

Title: Natural Language Entity Flow to Code Components
```mermaid
graph TD
    NaturalLanguageText[""NaturalLanguageText: \"I work at Acme Corp with Alice\"""] --> ClientAPI[""MemoryClient.add()""]
    ClientAPI --> MemoryEngine[""Memory Engine mem0/memory/main.py""]
    
    subgraph CodeEntitySpace
        MemoryEngine --> VectorStoreFactory[""VectorStoreFactory.create()""]
        MemoryEngine --> GraphExtractor[""extract_entities() mem0/utils/entity_extraction.py""]
        GraphExtractor --> EntityCollection[""Entity Store Collection {collection}_entities""]
    end
    
    EntityCollection --> GraphNodes[""Connected Memory Graph Nodes""]
```
*Natural Language Entity Flow to Code Components*

Sources: [docs/platform/features/graph-memory.mdx:6-9](), [mem0/memory/main.py:1-76]()

For a deep dive into graph mechanics, multi-hop recall behavior, and architectural differences from legacy external graph stores, see [Graph Memory Overview](#4.1).

---

## 4.2 Entity and Relationship Extraction

Entity and relationship extraction forms the ingestion foundation of graph memory. Mem0 parses incoming message conversations to isolate proper nouns, entities, and relational attributes [docs/platform/features/graph-memory.mdx:31](). 

The extraction utilities are implemented in Python within `mem0/utils/entity_extraction.py` [mem0/memory/main.py:61]() and accompanied by equivalent parsing logic in the TypeScript SDK. These modules provide spaCy-based entity parsing, batch processing routines, and sanitization helpers to ensure safe insertion into relational or graph backends.

Title: Extraction Pipeline Mapping
```mermaid
graph TD
    RawMessages[""RawMessagePayload (Conversations)""] --> ExtractorModule[""extract_entities() mem0/utils/entity_extraction.py""]
    
    subgraph CodeEntitySpace
        ExtractorModule --> SpacyParser[""SpacyEntityParser & LLM Prompting""]
        SpacyParser --> BatchProcessor[""extract_entities_batch() mem0/utils/entity_extraction.py""]
        BatchProcessor --> Sanitizer[""CypherSafeSanitization Helpers""]
    end
    
    Sanitizer --> CleanEntities[""SanitizedEntityNodes & Relations""]
```
*Extraction Pipeline Mapping*

Sources: [mem0/memory/main.py:61](), [mem0/utils/entity_extraction.py]()

For detailed documentation on parser implementations, batch extraction options, and string sanitization rules, see [Entity and Relationship Extraction](#4.2).

---

## 4.3 Entity Store and Search Boosting

Once entities are extracted from conversational memory, they are indexed into specialized storage structures. In the built-in graph memory model, entities are managed via dedicated vector collections (such as `{collection}_entities`) [tests/test_memory.py:42-48](), internal upsert hooks like `_upsert_entity` and `_link_entities_for_memory`, and traversal chains like `linked_memory_ids` [docs/platform/features/graph-memory.mdx:31-39]().

During a search operation, queries are evaluated against both the standard memory embeddings and the entity store collection. Entity matches trigger ranking boosts that are merged with semantic and keyword (BM25) search scores into a unified composite `score` [docs/platform/features/graph-memory.mdx:39]() [mem0/memory/main.py:69-74]().

Sources: [tests/test_memory.py:42-48](), [docs/platform/features/graph-memory.mdx:31-39](), [mem0/memory/main.py:69-74]()

For comprehensive implementation details on entity collections, memory linking chains, and scoring algorithms, see [Entity Store and Search Boosting](#4.3).

---

# Page: Graph Memory Overview

# Graph Memory Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)

</details>



Graph memory in Mem0 is a built-in entity store collection layer that represents knowledge as a graph of extracted entities (nodes) and their shared memory connections [docs/platform/features/graph-memory.mdx:6-7](). While vector-only retrieval relies purely on semantic distance or cosine similarity over flat text chunks, graph memory bridges semantic search with structured, multi-hop reasoning by extracting domain entities and linking related memories through shared context [docs/platform/features/graph-memory.mdx:6-7](), [docs/platform/features/graph-memory.mdx:37-41]().

---

## What is Graph Memory

Graph memory organizes information into a collection of entity nodes and memory relationships. When memories are added, Mem0 extracts proper nouns and key concepts as entities, storing them in dedicated entity collections (such as `{collection}_entities`) [tests/test_memory.py:42-47](), [docs/platform/features/graph-memory.mdx:29-32](). Memories sharing an entity form a linked chain (`linked_memory_ids`) [docs/platform/features/graph-memory.mdx:33-35]().

**Key Characteristics:**
- **Built-in Entity Store Collection**: Entities are stored and embedded natively alongside vector memories without requiring external graph databases like Neo4j [docs/platform/features/graph-memory.mdx:8-10]().
- **Zero-Configuration**: Automatically enabled on all plans without manual schema definition [docs/platform/features/graph-memory.mdx:8-10]().
- **Hybrid Retrieval Boosting**: Matches query-extracted entities against graph nodes to apply a score boost during retrieval [docs/platform/features/graph-memory.mdx:37-39]().
- **Multi-Hop Recall**: Resolves complex entity-centric queries by traversing linked facts across disparate conversations [docs/platform/features/graph-memory.mdx:40-41]().

Sources: [docs/platform/features/graph-memory.mdx:6-10](), [docs/platform/features/graph-memory.mdx:29-41](), [tests/test_memory.py:42-47]()

---

## Graph Memory vs. Vector-Only Retrieval

Vector-only search performs similarity search over a collection of embedded text fragments. Graph memory augments this by maintaining explicit entity nodes and co-occurrence links.

### Diagram: Ingestion Pipeline (Natural Language Space to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL["User Input: 'Alice works at Acme Corp'"]
    end

    subgraph "Code Entity Space - Vector Pipeline"
        direction TB
        M["Memory.add() / AsyncMemory.add()"]
        VS["VectorStoreBase.insert()"]
        NL --> M
        M -->|"Embedding Model"| VS
    end

    subgraph "Code Entity Space - Graph Entity Store"
        direction TB
        EC["_entity_collection_name()"]
        UE["_upsert_entity()"]
        LE["_link_entities_for_memory()"]
        NL --> EC
        EC --> UE
        UE --> LE
    end
```
Sources: [mem0/memory/main.py:61-67](), [tests/test_memory.py:42-47](), [docs/platform/features/graph-memory.mdx:29-35]()

### Comparison Table

| Feature | Vector-Only Retrieval | Graph Memory (Entity Store) |
| :--- | :--- | :--- |
| **Storage Structure** | Flat vector embeddings | Entity collection (`{collection}_entities`) + Memory nodes |
| **Matching Mechanism** | Cosine distance / semantic proximity | Entity extraction, co-occurrence, and keyword boosting |
| **Query Capability** | "Find text matching vector" | "What are all facts related to Alice across conversations?" |
| **Infrastructure** | Standard Vector Store | Built-in native graph layer |

Sources: [docs/platform/features/graph-memory.mdx:8-10](), [docs/platform/features/graph-memory.mdx:31-45](), [tests/test_memory.py:42-47]()

---

## Retrieval and Ranking Pipeline

Graph memory processes data across extraction during ingestion (`add`) and entity-boosted fusion during retrieval (`search`).

### Diagram: Retrieval Pipeline (Natural Language Space to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language Space"
        Q["Search Query: 'who does jordan work with?'"]
    end

    subgraph "Code Entity Space - Search & Extraction"
        direction TB
        S["Memory.search() / AsyncMemory.search()"]
        EE["extract_entities()"]
        VSS["VectorStoreBase.search()"]
        SF["score_and_rank()"]
        Q --> S
        S --> EE
        EE --> VSS
        VSS --> SF
    end
```
Sources: [mem0/memory/main.py:61-74](), [docs/platform/features/graph-memory.mdx:37-41]()

Sources for Retrieval and Ranking Pipeline: [mem0/memory/main.py:61-74](), [docs/platform/features/graph-memory.mdx:37-41]()

---

## Legacy vs. Native Graph Memory

Earlier versions of Mem0 relied on external graph databases (such as Neo4j or Memgraph) via an `enable_graph` flag and a `relations` response field [docs/platform/features/graph-memory.mdx:90-94](). The modern implementation replaces external dependencies with a native, built-in entity store collection layer [docs/platform/features/graph-memory.mdx:8-10](), [docs/platform/features/graph-memory.mdx:90-94]().

| Aspect | Legacy External Graph Store | Native Graph Memory |
| :--- | :--- | :--- |
| **Infrastructure** | Neo4j, Memgraph, Neptune, etc. | Built-in `{collection}_entities` collection |
| **Configuration** | `enable_graph=True` and `graph_store` config | Automatic, zero-configuration |
| **Output Format** | Explicit `relations` list in response | Folded into combined relevance `score` |

Sources: [docs/platform/features/graph-memory.mdx:8-10](), [docs/platform/features/graph-memory.mdx:90-94](), [tests/test_memory.py:42-47]()

---

## Implementation Example

The following example demonstrates how memories are added and searched using native graph entity extraction and linking [docs/platform/features/graph-memory.mdx:68-86]().

```python
from mem0 import MemoryClient

client = MemoryClient(api_key="your-api-key")

# Entities such as 'Acme Corp' and 'Alice' are automatically extracted and linked
client.add(
    messages=[{"role": "user", "content": "I work at Acme Corp with Alice on the Q1 roadmap"}],
    user_id="jordan",
)

# Search leverages entity matching to connect and boost related memories
results = client.search(
    query="who does jordan work with?",
    filters={"user_id": "jordan"},
)
```
Sources: [docs/platform/features/graph-memory.mdx:68-86]()

---

## Scoping and Isolation

Graph entities represent conceptual nodes (e.g., people, organizations) but remain strictly isolated by entity scoping parameters (`user_id`, `agent_id`, `app_id`, `run_id`) [docs/platform/features/graph-memory.mdx:17-19](), [docs/platform/features/graph-memory.mdx:51-53](). Cross-user data leakage is prevented because graph queries and entity links respect tenant identity filters.

Sources: [docs/platform/features/graph-memory.mdx:17-19](), [docs/platform/features/graph-memory.mdx:51-53]()

---

# Page: Entity and Relationship Extraction

# Entity and Relationship Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/embeddings/huggingface.py](mem0/embeddings/huggingface.py)
- [mem0/embeddings/ollama.py](mem0/embeddings/ollama.py)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [mem0/memory/utils.py](mem0/memory/utils.py)
- [tests/embeddings/test_gemini_embeddings.py](tests/embeddings/test_gemini_embeddings.py)
- [tests/embeddings/test_huggingface_embeddings.py](tests/embeddings/test_huggingface_embeddings.py)
- [tests/embeddings/test_langchain_embeddings.py](tests/embeddings/test_langchain_embeddings.py)
- [tests/embeddings/test_ollama_embeddings.py](tests/embeddings/test_ollama_embeddings.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/memory/test_memory_utils.py](tests/memory/test_memory_utils.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope

This page documents how Mem0 extracts entities and relationships from natural language text and transforms them into structured knowledge graphs. It covers the NLP-based entity extraction utility (`mem0/utils/entity_extraction.py`) and its TypeScript counterpart, spaCy-based processing, batch extraction via `nlp.pipe`, LLM tool-calling extraction pipelines, and Cypher-safe text sanitization helpers.

Sources: [mem0/memory/main.py:61-61](), [mem0/memory/utils.py:159-207]()

---

## 1. NLP-Based Entity Extraction (`mem0/utils/entity_extraction.py`)

The Python entity extraction module leverages spaCy NLP models to parse unstructured strings and extract structured candidate entities without requiring an LLM round-trip [mem0/utils/entity_extraction.py:1-16](). 

### Core Extraction Mechanics

The extraction engine processes text using spaCy (`en_core_web_sm`), classifying tokens and phrases into primary categories such as `PROPER`, `QUOTED`, `TOPIC`, and `IDENTIFIER` [mem0/utils/entity_extraction.py:1-50](). 

The module defines strict filtering structures to eliminate noise:
* **`_GENERIC_HEADS`**: Common nouns like `"thing"`, `"stuff"`, `"fact"`, `"task"`, or `"tool"` that lack specificity as entity heads [mem0/utils/entity_extraction.py:36-96]().
* **`_ACCEPTED_NER_LABELS` & `_REJECTED_NER_LABELS`**: Explicitly permits named entity recognition (NER) labels such as `PERSON`, `ORG`, `GPE`, and `LOC`, while rejecting temporal or numeric markers like `DATE`, `TIME`, `CARDINAL`, and `MONEY` [mem0/utils/entity_extraction.py:100-122]().
* **`_GENERIC_SINGLE_ENTITY_TERMS` & `_NON_SPECIFIC_ADJ`**: Strips generic role words (`"user"`, `"agent"`, `"assistant"`) and vague adjectives (`"many"`, `"several"`, `"current"`) from forming standalone or compound entities [mem0/utils/entity_extraction.py:126-281]().

```mermaid
flowchart TB
    Text["Natural Language Input<br/>'John Smith works at Google'"] --> Load["extract_entities(text)<br/>mem0/utils/entity_extraction.py"]
    Load --> Spacy["nlp(text)<br/>spaCy Pipeline"]
    Spacy --> Candidates["Evaluate _EntityCandidate<br/>Proper Nouns / Quoted / Compounds"]
    Candidates --> Filter["Filter & Reject Lists<br/>_GENERIC_HEADS / _REJECTED_NER_LABELS"]
    Filter --> Dedup["Deduplication & Word Boundary Checks"]
    Dedup --> Output["List[Tuple[str, str]]<br/>('PROPER', 'John Smith')"]
```
**NLP Entity Extraction Pipeline (`mem0/utils/entity_extraction.py`)**

Sources: [mem0/utils/entity_extraction.py:1-281]()

### Single and Batch Extraction APIs

* **`extract_entities(text)`**: Loads (or reuses) the spaCy pipeline, parses the input string, evaluates candidates using `_EntityCandidate` dataclasses [mem0/utils/entity_extraction.py:24-33](), enforces deduplication respecting word boundaries, and returns a list of `(entity_type, entity_text)` tuples [mem0/utils/entity_extraction.py:9-15]().
* **`extract_entities_batch(texts)`**: Utilizes spaCy's `nlp.pipe` for efficient multi-document batch processing, returning a list of entity lists aligned with the input sequence [mem0/utils/entity_extraction.py:61-61]().

Sources: [mem0/utils/entity_extraction.py:1-61]()

---

## 2. TypeScript Entity Extraction Counterpart

In the TypeScript ecosystem (`mem0-ts`), entity extraction mirrors Python's heuristic filtering and pattern matching to maintain cross-sdk parity. 

* **Implementation**: Located at the core TypeScript utils module, it processes incoming memory text using lightweight regular expressions and token analysis to identify capitalized sequences, quoted strings, and compound identifiers without heavy native dependencies [mem0/memory/utils.py:1-15]()
* **Testing**: Validated via unit tests ensuring identical handling of edge cases, deduplication, and generic term filtering across languages [tests/memory/test_memory_utils.py:132-164]().

Sources: [mem0/memory/utils.py:1-15](), [tests/memory/test_memory_utils.py:132-164]()

---

## 3. LLM-Powered Graph Extraction and Tooling

When building knowledge graphs via `MemoryGraph`, extraction shifts from heuristic NLP to LLM-driven tool calling [mem0/memory/utils.py:159-207](). 

### Data Flow from Text to Graph Nodes

```mermaid
flowchart TB
    NaturalInput["User Conversation Text"] --> NodeFunc["_retrieve_nodes_from_data()<br/>mem0/memory/graph_memory.py"]
    NodeFunc --> LLMCall1["LlmBase.generate_response()<br/>EXTRACT_ENTITIES_TOOL"]
    LLMCall1 --> MapGen["Generate entity_type_map<br/>{source: type}"]
    MapGen --> RelFunc["_establish_nodes_relations_from_data()<br/>mem0/memory/graph_memory.py"]
    RelFunc --> LLMCall2["LlmBase.generate_response()<br/>RELATIONS_TOOL"]
    LLMCall2 --> Sanitize["sanitize_relationship_for_cypher()<br/>mem0/memory/utils.py"]
    Sanitize --> GraphDB["Graph Database Storage<br/>(Neo4j / Kuzu / Memgraph)"]
```
**Natural Language to Code Entity Space Transformation**

Sources: [mem0/memory/utils.py:159-207]()

### Key Extraction Methods and Tool Schemas

* **`_retrieve_nodes_from_data(data, filters)`**: Orchestrates LLM prompt injection with session metadata (`user_id`, `agent_id`, `run_id`), extracting entities into a mapping dictionary [mem0/memory/main.py:135-140]().
* **`_establish_nodes_relations_from_data(data, filters)`**: Identifies directed edges between extracted entities, injecting user identity and custom user instructions [mem0/memory/storage.py:150-186]().
* **Tool Definitions**: Standard and structured extraction tools define strict JSON schemas for LLM tool calling [mem0/memory/utils.py:1-15]().

Sources: [mem0/memory/main.py:135-140](), [mem0/memory/storage.py:150-186](), [mem0/memory/utils.py:1-15]()

---

## 4. Cypher-Safe Sanitization Helpers

Before writing relationships into graph stores like Neo4j or Memgraph, raw relationship strings undergo sanitization to prevent syntax errors and query injection [mem0/memory/utils.py:159-207]().

### Sanitization Rules

The `sanitize_relationship_for_cypher()` helper maps reserved and special characters to descriptive text tokens:

| Input Character / Pattern | Sanitized Replacement | Description |
| :--- | :--- | :--- |
| `...` | `_ellipsis_` | Ellipsis conflict |
| `/` | `_slash_` | Path separator |
| `\` | `_backslash_` | Escape sequence |
| `&` | `_ampersand_` | Logical operator |
| `*` | `_asterisk_` | Wildcard operator |
| `(`, `)` | `_lparen_`, `_rparen_` | Expression delimiters |

Sources: [mem0/memory/utils.py:159-207](), [tests/memory/test_memory_utils.py:132-164]()

---

# Page: Entity Store and Search Boosting

# Entity Store and Search Boosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This page documents the internal entity store and retrieval boosting mechanisms in Mem0. It covers the structure of the `{collection}_entities` vector collection, entity upsert and linking logic via `_upsert_entity` and `_link_entities_for_memory`, the maintenance of `linked_memory_ids` chains, and entity-based search boosting.

## The `{collection}_entities` Vector Collection

Mem0 maintains a secondary vector collection dedicated to storing extracted entities (such as people, organizations, and concepts) separately from raw memory text. The naming convention for this collection depends on the underlying vector store provider:

- For S3-based vector stores, a hyphen is used: `[collection_name]-entities` [tests/test_memory.py:42-43]().
- For standard stores (e.g., Qdrant, Chroma, PGVector, Redis), an underscore is used: `[collection_name]_entities` [tests/test_memory.py:46-47]().

Each entity record stored in this collection holds metadata including its extracted data string, entity type, user/agent scopes, and a chain of linked memory IDs.

Sources: [tests/test_memory.py:42-48]()

## Entity Upsert, Linking, and Memory Chains

When memories are added or updated, Mem0 extracts entities and manages associations through internal routines (`_upsert_entity` and `_link_entities_for_memory`). 

### Linked Memory IDs (`linked_memory_ids`)
Every entity document stored in the entity collection maintains a property called `linked_memory_ids` (or `linkedMemoryIds` in TypeScript). This forms an explicit relational chain connecting an entity node to all source memories where the entity was mentioned or derived.

Title: Entity Extraction to Store Flow
```mermaid
graph TB
    NLInput["NaturalLanguageInput"]
    Extract["extract_entities()<br/>mem0.utils.entity_extraction"]
    Upsert["_upsert_entity()<br/>mem0.memory.main"]
    Link["_link_entities_for_memory()<br/>mem0.memory.main"]
    Collection["EntityCollection<br/>{collection}_entities"]
    Chain["linked_memory_ids<br/>ChainArray"]

    NLInput --> Extract
    Extract --> Upsert
    Upsert --> Link
    Link --> Collection
    Collection --> Chain
```

Sources: [mem0/memory/main.py:61-61]()

## Entity-Based Search Boosting

During retrieval (`search()` / `AsyncMemory.search()`), Mem0 performs multi-signal scoring that combines semantic vector similarity, keyword BM25 scoring, and entity-based boosting.

### Scoring and Ranking Integration
When a natural language query is processed, query entities are extracted and matched against the entity store. Memories associated with matched entities receive a score boost controlled by `ENTITY_BOOST_WEIGHT` via `score_and_rank()` [mem0/utils/scoring.py:69-74]().

Title: Natural Language to Code Entity Search Boosting Pipeline
```mermaid
graph TB
    Query["UserQuery<br/>(NaturalLanguage)"]
    ExtractEntities["extract_entities()<br/>mem0.utils.entity_extraction"]
    EntityStore["EntityStoreSearch<br/>{collection}_entities"]
    VectorSearch["VectorStoreBase.search()<br/>mem0.vector_stores.base"]
    Bm25Score["normalize_bm25()<br/>mem0.utils.scoring"]
    Scoring["score_and_rank()<br/>mem0.utils.scoring"]
    Boost["ENTITY_BOOST_WEIGHT<br/>mem0.utils.scoring"]
    Final["RerankedSearchResults<br/>(CodeEntitySpace)"]

    Query --> ExtractEntities
    ExtractEntities --> EntityStore
    Query --> VectorSearch
    EntityStore --> Scoring
    VectorSearch --> Scoring
    Bm25Score --> Scoring
    Scoring --> Boost
    Boost --> Final
```

Sources: [mem0/memory/main.py:61-61](), [mem0/utils/scoring.py:69-74](), [mem0/vector_stores/base.py:1-50]()

## Implementation Details and Data Structures

To bridge Natural Language queries into the structured Code Entity Space, utility functions handle parsing, sanitization, and type normalization:

- **Entity Extraction**: `extract_entities()` and `extract_entities_batch()` parse unstructured text into typed entity tuples [mem0/utils/entity_extraction.py:1-100]().
- **Identifier Validation**: `_validate_and_trim_entity_id()` ensures entity identifiers are sanitized and stripped of whitespace before being used in collection keys or filters [mem0/memory/main.py:175-210]().
- **Payload Normalization**: Vector store implementations handle entity payloads gracefully to prevent arithmetic errors during scoring.

Sources: [mem0/utils/entity_extraction.py:1-100](), [mem0/memory/main.py:175-210]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/chroma.py](mem0/configs/vector_stores/chroma.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/qdrant.py](mem0/configs/vector_stores/qdrant.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/chroma.py](mem0/vector_stores/chroma.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [mem0/vector_stores/qdrant.py](mem0/vector_stores/qdrant.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/vector_stores/test_chroma.py](tests/vector_stores/test_chroma.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)
- [tests/vector_stores/test_qdrant.py](tests/vector_stores/test_qdrant.py)

</details>



Storage backends provide the persistent storage layer for Mem0's memory system. These backends store memory embeddings, metadata, and raw content, enabling semantic similarity search and hybrid retrieval. The architecture separates vector-based storage from relational history tracking and graph-based relational storage (covered in [Entity Linking and Graph Memory](#4)).

This page covers the high-level storage architecture, common interfaces, and the provider ecosystem. For detailed indexing strategies, see [Vector Stores Overview](#5.1). For provider-specific guides, see [Vector Store Providers](#5.2). For configuration parameters, see [Vector Store Configuration](#5.3). For audit logging and temporal queries, see [History and Audit Trails](#5.4).

## Architecture Overview

The storage layer is built on a provider-agnostic factory pattern implemented in `VectorStoreFactory` [mem0/utils/factory.py:66-67](). This allows Mem0 to support over 20 vector database implementations through a unified interface. The core `Memory` class orchestrates these backends to perform CRUD operations on facts [mem0/memory/main.py:27-27]().

### Storage System Component Relationships

```mermaid
graph TB
    subgraph "Core Memory System"
        ["Memory"] -- "uses" --> ["VectorStoreFactory"]
        ["Memory"] -- "uses" --> ["SQLiteManager"]
    end
    
    subgraph "Factory Layer"
        ["VectorStoreFactory"] -- "instantiates" --> ["VectorStoreBase"]
    end
    
    subgraph "Provider Implementations"
        ["VectorStoreBase"] <|-- ["FAISS"]
        ["VectorStoreBase"] <|-- ["Qdrant"]
        ["VectorStoreBase"] <|-- ["ChromaDB"]
    end

    style ["Memory"] stroke-width:2px
    style ["VectorStoreFactory"] stroke-width:2px
    style ["VectorStoreBase"] stroke-dasharray: 5 5
```

Sources: [mem0/utils/factory.py:66-67](), [mem0/vector_stores/base.py:4-4](), [mem0/vector_stores/faiss.py:127-127](), [mem0/vector_stores/qdrant.py:29-29](), [mem0/vector_stores/chroma.py:23-23]()

### Common Interface

All vector store providers inherit from `VectorStoreBase` [mem0/vector_stores/base.py:4-4](), ensuring consistent behavior across different database engines. For details on common operations, filter grammar, and normalized scoring, see [Vector Stores Overview](#5.1).

```mermaid
classDiagram
    class VectorStoreBase {
        <<abstract>>
        +create_col(name, vector_size, distance) None
        +insert(vectors, payloads, ids) None
        +search(query, vectors, top_k, filters) List
        +update(vector_id, vector, payload) None
        +delete(vector_id) None
        +get(vector_id) Any
        +list(filters, top_k) List
        +keyword_search(query, top_k, filters) List
        +search_batch(queries, vectors_list, top_k, filters) List
    }
    
    class FAISS {
        -index: faiss.Index
        -docstore: dict
        +create_col(name, distance) None
        +_load(index_path, docstore_path) None
    }

    class Qdrant {
        -client: QdrantClient
        -collection_name: str
        +create_col(vector_size, on_disk, distance) None
        +_encode_bm25(text) SparseVector
    }
    
    class VectorStoreFactory {
        +create(type, config) VectorStoreBase
    }
    
    VectorStoreBase <|-- FAISS
    VectorStoreBase <|-- Qdrant
    VectorStoreFactory ..> VectorStoreBase : creates
```

Sources: [mem0/vector_stores/base.py:1-100](), [mem0/vector_stores/faiss.py:127-160](), [mem0/vector_stores/qdrant.py:29-92](), [mem0/utils/factory.py:66-67]()

## Vector Stores Overview and Providers

Mem0 abstracts vector database engines behind `VectorStoreBase`, allowing seamless integration with local files, cloud services, and enterprise platforms. 

*   **Vector Store Abstraction:** Defines core methods such as `insert`, `search`, `update`, `delete`, and `keyword_search` [mem0/vector_stores/base.py:11-68](). It also enforces normalized scoring where distance metrics are converted to similarity scores in the range `[0, 1]` [mem0/vector_stores/base.py:19-24]().
*   **Provider Ecosystem:** Supports 24+ vector store implementations, including FAISS (`FAISSConfig`) [mem0/configs/vector_stores/faiss.py:6-15](), Qdrant (`QdrantConfig`) [mem0/configs/vector_stores/qdrant.py:6-24](), ChromaDB (`ChromaDbConfig`) [mem0/configs/vector_stores/chroma.py:6-21](), and Redis (`RedisDBConfig`) [mem0/configs/vector_stores/redis.py:4-9]().

For comprehensive details on all implementations, see [Vector Store Providers](#5.2).

Sources: [mem0/vector_stores/base.py:11-68](), [mem0/configs/vector_stores/faiss.py:6-15](), [mem0/configs/vector_stores/qdrant.py:6-24](), [mem0/configs/vector_stores/chroma.py:6-21](), [mem0/configs/vector_stores/redis.py:4-9]()

## Vector Store Configuration and Security

Vector stores are configured using Pydantic models that enforce parameter validation, dimension auto-detection, and connection validation.

*   **Configuration Models:** Each provider supplies a dedicated configuration schema (e.g., `FAISSConfig` [mem0/configs/vector_stores/faiss.py:6-15](), `QdrantConfig` [mem0/configs/vector_stores/qdrant.py:6-24](), `ChromaDbConfig` [mem0/configs/vector_stores/chroma.py:6-21]()). These validate distance strategies, connection endpoints, and extra fields.
*   **Security & Deserialization:** Local file stores implement security mitigations, such as FAISS utilizing `SafeUnpickler` to restrict deserialization to basic Python types (dict, list, str, int, float, bool, tuple, None) and prevent arbitrary code execution [mem0/vector_stores/faiss.py:34-60]().

For detailed configuration parameters, connection validation, and migration guides, see [Vector Store Configuration](#5.3).

Sources: [mem0/configs/vector_stores/faiss.py:6-15](), [mem0/configs/vector_stores/qdrant.py:6-24](), [mem0/configs/vector_stores/chroma.py:6-21](), [mem0/vector_stores/faiss.py:34-60]()

## History and Audit Trails

While vector stores handle semantic retrieval, the system manages relational tracking and versioning through dedicated history and audit components.

*   **History Tracking:** Records modifications (ADD, UPDATE, DELETE) across memory lifecycles to maintain complete audit trails.
*   **Message Buffers & Relational Managers:** SQLite and other relational managers handle thread-safe local persistence and migrations.

For complete documentation on `SQLiteManager`, Supabase history managers, migration systems, and message buffers, see [History and Audit Trails](#5.4).

Sources: [mem0/vector_stores/base.py:1-100]()

## Next Steps

- **[Vector Stores Overview](#5.1)** — Deep dive into the `VectorStoreBase` abstraction, common operations, filter grammar, and normalized scoring.
- **[Vector Store Providers](#5.2)** — Comprehensive guide to the 24+ vector store implementations in Python and TypeScript.
- **[Vector Store Configuration](#5.3)** — Details on `VectorStoreConfig`, provider-specific settings, connection validation, dimension auto-detection, and migration.
- **[History and Audit Trails](#5.4)** — Explanation of SQLiteManager, history managers, migration system, and message buffers.

---

# Page: Vector Stores Overview

# Vector Stores Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/chroma.py](mem0/configs/vector_stores/chroma.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/qdrant.py](mem0/configs/vector_stores/qdrant.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/chroma.py](mem0/vector_stores/chroma.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [mem0/vector_stores/qdrant.py](mem0/vector_stores/qdrant.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/vector_stores/test_chroma.py](tests/vector_stores/test_chroma.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)
- [tests/vector_stores/test_qdrant.py](tests/vector_stores/test_qdrant.py)

</details>



Vector stores serve as the primary storage layer for semantic memory in Mem0. They enable fast similarity search over embedding vectors, allowing the memory system to retrieve relevant memories based on semantic meaning rather than exact keyword matches. This page covers the `VectorStoreBase` abstraction interface, core vector store operations, filter grammar, and normalized scoring.

For detailed configuration of specific vector store providers, see **Vector Store Providers (5.2)**. For configuration schemas and validation, see **Vector Store Configuration (5.3)**.

---

## Purpose in the Memory System

Vector stores in Mem0 fulfill two primary responsibilities:
1. **Embedding Storage**: Persisting high-dimensional vector embeddings alongside associated metadata payloads and unique identifiers (`vector_id`) [mem0/vector_stores/base.py:11-13]().
2. **Semantic Retrieval**: Executing approximate nearest neighbor (ANN) vector searches combined with metadata filtering to locate relevant facts [mem0/vector_stores/base.py:16-26]().

The vector store subsystem is decoupled from the core memory pipelines via the `VectorStoreBase` abstract base class [mem0/vector_stores/base.py:4-66](). This architectural pattern enables Mem0 to support over 24 distinct backend providers without tightly coupling business logic to any single vendor SDK.

Sources: [mem0/vector_stores/base.py:4-66]()

---

## Architecture Overview

The vector store architecture coordinates between runtime memory pipelines, factory loaders, and backend database clients.

### System Architecture to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural-Language-Space"
        MemoryPipeline["Memory Pipeline (mem0.memory.main.py)"]
        EmbeddingEngine["Embedding Generation (mem0.embeddings)"]
    end
    
    subgraph "Code-Entity-Space-Vector-Layer"
        BaseClass["VectorStoreBase (mem0.vector_stores.base.py)"]
        QdrantImpl["Qdrant (mem0.vector_stores.qdrant.py)"]
        ChromaImpl["ChromaDB (mem0.vector_stores.chroma.py)"]
        FaissImpl["FAISS (mem0.vector_stores.faiss.py)"]
    end
    
    subgraph "Backend-Storage"
        QdrantClient["QdrantClient / Qdrant Server"]
        ChromaClient["chromadb.Client / CloudClient"]
        FaissIndex["faiss.Index / Disk Snapshot"]
    end
    
    MemoryPipeline -->|"invokes-search"| BaseClass
    EmbeddingEngine -->|"generates-vectors"| BaseClass
    
    QdrantImpl --| "inherits" | BaseClass
    ChromaImpl --| "inherits" | BaseClass
    FaissImpl --| "inherits" | BaseClass
    
    QdrantImpl -->|"calls"| QdrantClient
    ChromaImpl -->|"calls"| ChromaClient
    FaissImpl -->|"persists"| FaissIndex
```

**Workflow:**
1. The memory pipeline delegates vector persistence and retrieval calls to concrete subclasses of `VectorStoreBase` [mem0/vector_stores/base.py:4-66]().
2. Embedders generate floating-point vectors which are passed directly to `insert()`, `search()`, or `update()` methods [mem0/vector_stores/base.py:11-36]().
3. Concrete vector stores translate these calls into native client operations (e.g., Qdrant `upsert` [tests/vector_stores/test_qdrant.py:105](), ChromaDB `query` [mem0/vector_stores/chroma.py:161](), or FAISS index scans [tests/vector_stores/test_faiss.py:118]()).

Sources: [mem0/vector_stores/base.py:4-66](), [mem0/vector_stores/qdrant.py:29-164](), [mem0/vector_stores/chroma.py:23-163](), [mem0/vector_stores/faiss.py:127-173]()

---

## VectorStoreBase Interface and Common Operations

All vector store providers must implement the abstract methods defined in `VectorStoreBase` [mem0/vector_stores/base.py:4-66](). This ensures uniform behavior across local embedded libraries and distributed cloud databases.

### Core Interface Operations

| Method | Description | Implementation Signature |
| :--- | :--- | :--- |
| `create_col` | Initializes a collection or index with specified dimensions and distance metrics. | `create_col(self, name, vector_size, distance)` [mem0/vector_stores/base.py:6-8]() |
| `insert` | Persists a batch of vectors, optional metadata payloads, and unique IDs. | `insert(self, vectors, payloads=None, ids=None)` [mem0/vector_stores/base.py:11-13]() |
| `search` | Performs vector similarity search with optional metadata filters and top-k limits. | `search(self, query, vectors, top_k=5, filters=None)` [mem0/vector_stores/base.py:16-26]() |
| `delete` | Removes a specific vector record by its unique identifier. | `delete(self, vector_id)` [mem0/vector_stores/base.py:28-31]() |
| `update` | Modifies an existing vector embedding, metadata payload, or both. | `update(self, vector_id, vector=None, payload=None)` [mem0/vector_stores/base.py:33-36]() |
| `get` | Retrieves a single memory vector and payload by its ID. | `get(self, vector_id)` [mem0/vector_stores/base.py:38-41]() |
| `keyword_search` | Optional full-text search (BM25). Returns `None` if unsupported. | `keyword_search(self, query: str, top_k: int = 5, filters: dict = None)` [mem0/vector_stores/base.py:68-83]() |
| `search_batch` | Executes batch queries concurrently or sequentially. | `search_batch(self, queries: list, vectors_list: list, top_k: int = 1, filters: dict = None)` [mem0/vector_stores/base.py:85-100]() |

Sources: [mem0/vector_stores/base.py:4-100]()

---

## Normalized Scoring Requirements

Mem0 mandates that all vector store implementations return similarity scores normalized to a standard range, where **higher values indicate greater similarity** (preferably on a `[0, 1]` scale) [mem0/vector_stores/base.py:19-20](). 

Because underlying database engines return raw distance metrics rather than similarities, concrete implementations must normalize these metrics before returning search results [mem0/vector_stores/base.py:21-25]():
* **Cosine Distance**: Converted via `score = max(0.0, 1.0 - distance)` [mem0/vector_stores/base.py:22]().
* **L2 (Euclidean) Distance**: Converted via reciprocal scaling `score = 1.0 / (1.0 + distance)` [mem0/vector_stores/base.py:23]() (as seen in ChromaDB [mem0/vector_stores/chroma.py:101]() and FAISS).
* **Inner Product**: Used directly when higher scalar values naturally represent greater semantic alignment [mem0/vector_stores/base.py:24]().

Sources: [mem0/vector_stores/base.py:16-26](), [mem0/vector_stores/chroma.py:76-110]()

---

## Provider Implementation Details

### Provider Mapping to Code Entities
```mermaid
graph LR
    subgraph "Natural-Language-Space"
        QueryProcessing["Semantic Query Processing"]
        MetadataFiltering["Metadata Filtering"]
    end

    subgraph "Code-Entity-Space-Vector-Layer"
        Interface["VectorStoreBase (mem0.vector_stores.base.py)"]
        Qdrant["Qdrant (mem0.vector_stores.qdrant.py)"]
        Chroma["ChromaDB (mem0.vector_stores.chroma.py)"]
        FAISS["FAISS (mem0.vector_stores.faiss.py)"]
    end

    subgraph "Config Validators"
        QConfig["QdrantConfig (mem0.configs.vector_stores.qdrant.py)"]
        CConfig["ChromaDbConfig (mem0.configs.vector_stores.chroma.py)"]
        FConfig["FAISSConfig (mem0.configs.vector_stores.faiss.py)"]
    end

    QueryProcessing --> Interface
    MetadataFiltering --> Interface

    Interface --> Qdrant
    Interface --> Chroma
    Interface --> FAISS
    
    QConfig --> Qdrant
    CConfig --> Chroma
    FConfig --> FAISS
```

### 1. Qdrant (`mem0.vector_stores.qdrant`)
The `Qdrant` class supports local embedded storage (`path`), local server instances, and Qdrant Cloud (`url`, `api_key`) [mem0/vector_stores/qdrant.py:30-42](). 
* **Hybrid Search Support**: Automatically initializes a named sparse vector slot (`bm25`) using `fastembed` for hybrid keyword-semantic retrieval [mem0/vector_stores/qdrant.py:93-162]().
* **Payload Indexing**: Automatically creates payload indexes on remote servers for fast metadata filtering [mem0/vector_stores/qdrant.py:166-171]().

### 2. ChromaDB (`mem0.vector_stores.chroma`)
The `ChromaDB` class supports persistent local SQLite storage, HTTP server deployments, and ChromaDB Cloud [mem0/vector_stores/chroma.py:24-56]().
* **Output Parsing**: Converts raw ChromaDB query result dictionaries (ids, distances, metadatas) into standardized `OutputData` models with normalized L2 similarity scores [mem0/vector_stores/chroma.py:17-110]().
* **Where Clauses**: Translates incoming dictionary filters into ChromaDB query operators (e.g., `$and`, `$eq`) [tests/vector_stores/test_chroma.py:62-69]().

### 3. FAISS (`mem0.vector_stores.faiss`)
The `FAISS` class provides fast in-memory similarity search backed by local disk snapshots [mem0/vector_stores/faiss.py:127-173]().
* **Security & Safe Unpickling**: Implements a `SafeUnpickler` restriction framework when loading legacy pickle (`.pkl`) docstore files to prevent arbitrary code execution vulnerabilities [mem0/vector_stores/faiss.py:34-60](). It prefers JSON docstore formats when available [mem0/vector_stores/faiss.py:163-169]().

Sources: [mem0/vector_stores/base.py:4-66](), [mem0/vector_stores/qdrant.py:29-164](), [mem0/vector_stores/chroma.py:17-163](), [mem0/vector_stores/faiss.py:34-173](), [mem0/configs/vector_stores/qdrant.py:6-38](), [mem0/configs/vector_stores/chroma.py:6-44](), [mem0/configs/vector_stores/faiss.py:6-24]()

---

## Filter Grammar and Metadata Querying

Metadata filtering allows queries to be scoped by identity keys (such as `user_id`, `agent_id`, `app_id`, and `run_id`) or custom tags. 

* **Filter Translation**: Backends translate standard filter dictionaries into native query language constructs. For example, ChromaDB wraps multiple filters in an `$and` block with `$eq` conditions [tests/vector_stores/test_chroma.py:62-66](), whereas Qdrant constructs `FieldCondition` objects using `MatchValue`.
* **Missing IDs**: Vector store `get()` implementations gracefully handle missing IDs by returning `None` rather than throwing index errors (ensuring cross-backend parity) [tests/vector_stores/test_chroma.py:181-188]().

Sources: [tests/vector_stores/test_chroma.py:52-96](), [mem0/vector_stores/qdrant.py:5-22]()

---

# Page: Vector Store Providers

# Vector Store Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/llms/models/lmstudio.mdx](docs/components/llms/models/lmstudio.mdx)
- [docs/components/vectordbs/dbs/baidu.mdx](docs/components/vectordbs/dbs/baidu.mdx)
- [docs/components/vectordbs/dbs/cassandra.mdx](docs/components/vectordbs/dbs/cassandra.mdx)
- [docs/components/vectordbs/dbs/chroma.mdx](docs/components/vectordbs/dbs/chroma.mdx)
- [docs/components/vectordbs/dbs/databricks.mdx](docs/components/vectordbs/dbs/databricks.mdx)
- [docs/components/vectordbs/dbs/elasticsearch.mdx](docs/components/vectordbs/dbs/elasticsearch.mdx)
- [docs/components/vectordbs/dbs/faiss.mdx](docs/components/vectordbs/dbs/faiss.mdx)
- [docs/components/vectordbs/dbs/milvus.mdx](docs/components/vectordbs/dbs/milvus.mdx)
- [docs/components/vectordbs/dbs/mongodb.mdx](docs/components/vectordbs/dbs/mongodb.mdx)
- [docs/components/vectordbs/dbs/neon.mdx](docs/components/vectordbs/dbs/neon.mdx)
- [docs/components/vectordbs/dbs/opensearch.mdx](docs/components/vectordbs/dbs/opensearch.mdx)
- [docs/components/vectordbs/dbs/oracledb.mdx](docs/components/vectordbs/dbs/oracledb.mdx)
- [docs/components/vectordbs/dbs/pgvector.mdx](docs/components/vectordbs/dbs/pgvector.mdx)
- [docs/components/vectordbs/dbs/pinecone.mdx](docs/components/vectordbs/dbs/pinecone.mdx)
- [docs/components/vectordbs/dbs/qdrant.mdx](docs/components/vectordbs/dbs/qdrant.mdx)
- [docs/components/vectordbs/dbs/supabase.mdx](docs/components/vectordbs/dbs/supabase.mdx)
- [docs/components/vectordbs/dbs/turbopuffer.mdx](docs/components/vectordbs/dbs/turbopuffer.mdx)
- [docs/components/vectordbs/dbs/upstash-vector.mdx](docs/components/vectordbs/dbs/upstash-vector.mdx)
- [docs/components/vectordbs/dbs/valkey.mdx](docs/components/vectordbs/dbs/valkey.mdx)
- [docs/images/provider-icons/oracle.svg](docs/images/provider-icons/oracle.svg)
- [examples/misc/diet_assistant_voice_cartesia.py](examples/misc/diet_assistant_voice_cartesia.py)
- [examples/misc/test.py](examples/misc/test.py)
- [mem0-ts/src/oss/src/embeddings/fastembed.ts](mem0-ts/src/oss/src/embeddings/fastembed.ts)
- [mem0-ts/src/oss/src/rerankers/cohere.ts](mem0-ts/src/oss/src/rerankers/cohere.ts)
- [mem0-ts/src/oss/src/rerankers/zeroentropy.ts](mem0-ts/src/oss/src/rerankers/zeroentropy.ts)
- [mem0-ts/src/oss/src/tests/chroma.test.ts](mem0-ts/src/oss/src/tests/chroma.test.ts)
- [mem0-ts/src/oss/src/tests/milvus.test.ts](mem0-ts/src/oss/src/tests/milvus.test.ts)
- [mem0-ts/src/oss/src/tests/mongodb.test.ts](mem0-ts/src/oss/src/tests/mongodb.test.ts)
- [mem0-ts/src/oss/src/tests/pinecone.test.ts](mem0-ts/src/oss/src/tests/pinecone.test.ts)
- [mem0-ts/src/oss/src/tests/vector_stores/turbopuffer.test.ts](mem0-ts/src/oss/src/tests/vector_stores/turbopuffer.test.ts)
- [mem0-ts/src/oss/src/types/valkey.ts](mem0-ts/src/oss/src/types/valkey.ts)
- [mem0-ts/src/oss/src/vector_stores/baidu.ts](mem0-ts/src/oss/src/vector_stores/baidu.ts)
- [mem0-ts/src/oss/src/vector_stores/cassandra.ts](mem0-ts/src/oss/src/vector_stores/cassandra.ts)
- [mem0-ts/src/oss/src/vector_stores/chroma.ts](mem0-ts/src/oss/src/vector_stores/chroma.ts)
- [mem0-ts/src/oss/src/vector_stores/databricks.ts](mem0-ts/src/oss/src/vector_stores/databricks.ts)
- [mem0-ts/src/oss/src/vector_stores/elasticsearch.ts](mem0-ts/src/oss/src/vector_stores/elasticsearch.ts)
- [mem0-ts/src/oss/src/vector_stores/milvus.ts](mem0-ts/src/oss/src/vector_stores/milvus.ts)
- [mem0-ts/src/oss/src/vector_stores/mongodb.ts](mem0-ts/src/oss/src/vector_stores/mongodb.ts)
- [mem0-ts/src/oss/src/vector_stores/neptune_analytics.ts](mem0-ts/src/oss/src/vector_stores/neptune_analytics.ts)
- [mem0-ts/src/oss/src/vector_stores/opensearch.ts](mem0-ts/src/oss/src/vector_stores/opensearch.ts)
- [mem0-ts/src/oss/src/vector_stores/oracledb.ts](mem0-ts/src/oss/src/vector_stores/oracledb.ts)
- [mem0-ts/src/oss/src/vector_stores/pgvector.ts](mem0-ts/src/oss/src/vector_stores/pgvector.ts)
- [mem0-ts/src/oss/src/vector_stores/pinecone.ts](mem0-ts/src/oss/src/vector_stores/pinecone.ts)
- [mem0-ts/src/oss/src/vector_stores/qdrant.ts](mem0-ts/src/oss/src/vector_stores/qdrant.ts)
- [mem0-ts/src/oss/src/vector_stores/supabase.ts](mem0-ts/src/oss/src/vector_stores/supabase.ts)
- [mem0-ts/src/oss/src/vector_stores/turbopuffer.ts](mem0-ts/src/oss/src/vector_stores/turbopuffer.ts)
- [mem0-ts/src/oss/tests/baidu.test.ts](mem0-ts/src/oss/tests/baidu.test.ts)
- [mem0-ts/src/oss/tests/cassandra.unit.test.ts](mem0-ts/src/oss/tests/cassandra.unit.test.ts)
- [mem0-ts/src/oss/tests/elasticsearch.unit.test.ts](mem0-ts/src/oss/tests/elasticsearch.unit.test.ts)
- [mem0-ts/src/oss/tests/missing-optional-peers.test.ts](mem0-ts/src/oss/tests/missing-optional-peers.test.ts)
- [mem0-ts/src/oss/tests/opensearch.unit.test.ts](mem0-ts/src/oss/tests/opensearch.unit.test.ts)
- [mem0-ts/src/oss/tests/oracledb.unit.test.ts](mem0-ts/src/oss/tests/oracledb.unit.test.ts)
- [mem0-ts/src/oss/tests/pgvector.filters.test.ts](mem0-ts/src/oss/tests/pgvector.filters.test.ts)
- [mem0-ts/src/oss/tests/pgvector.unit.test.ts](mem0-ts/src/oss/tests/pgvector.unit.test.ts)
- [mem0-ts/src/oss/tests/qdrant-keyword-search.test.ts](mem0-ts/src/oss/tests/qdrant-keyword-search.test.ts)
- [mem0-ts/src/oss/tests/qdrant-url-port.test.ts](mem0-ts/src/oss/tests/qdrant-url-port.test.ts)
- [mem0-ts/src/oss/tests/turbopuffer.score.test.ts](mem0-ts/src/oss/tests/turbopuffer.score.test.ts)
- [mem0-ts/src/oss/tests/turbopuffer.unit.test.ts](mem0-ts/src/oss/tests/turbopuffer.unit.test.ts)
- [mem0-ts/src/oss/tests/upstash_vector.unit.test.ts](mem0-ts/src/oss/tests/upstash_vector.unit.test.ts)
- [mem0/configs/enums.py](mem0/configs/enums.py)
- [mem0/configs/vector_stores/azure_mysql.py](mem0/configs/vector_stores/azure_mysql.py)
- [mem0/configs/vector_stores/cassandra.py](mem0/configs/vector_stores/cassandra.py)
- [mem0/configs/vector_stores/chroma.py](mem0/configs/vector_stores/chroma.py)
- [mem0/configs/vector_stores/elasticsearch.py](mem0/configs/vector_stores/elasticsearch.py)
- [mem0/configs/vector_stores/milvus.py](mem0/configs/vector_stores/milvus.py)
- [mem0/configs/vector_stores/mongodb.py](mem0/configs/vector_stores/mongodb.py)
- [mem0/configs/vector_stores/neptune.py](mem0/configs/vector_stores/neptune.py)
- [mem0/configs/vector_stores/opensearch.py](mem0/configs/vector_stores/opensearch.py)
- [mem0/configs/vector_stores/oracledb.py](mem0/configs/vector_stores/oracledb.py)
- [mem0/configs/vector_stores/pgvector.py](mem0/configs/vector_stores/pgvector.py)
- [mem0/configs/vector_stores/pinecone.py](mem0/configs/vector_stores/pinecone.py)
- [mem0/configs/vector_stores/qdrant.py](mem0/configs/vector_stores/qdrant.py)
- [mem0/configs/vector_stores/s3_vectors.py](mem0/configs/vector_stores/s3_vectors.py)
- [mem0/configs/vector_stores/supabase.py](mem0/configs/vector_stores/supabase.py)
- [mem0/configs/vector_stores/turbopuffer.py](mem0/configs/vector_stores/turbopuffer.py)
- [mem0/configs/vector_stores/upstash_vector.py](mem0/configs/vector_stores/upstash_vector.py)
- [mem0/configs/vector_stores/valkey.py](mem0/configs/vector_stores/valkey.py)
- [mem0/embeddings/lmstudio.py](mem0/embeddings/lmstudio.py)
- [mem0/llms/lmstudio.py](mem0/llms/lmstudio.py)
- [mem0/vector_stores/azure_ai_search.py](mem0/vector_stores/azure_ai_search.py)
- [mem0/vector_stores/azure_mysql.py](mem0/vector_stores/azure_mysql.py)
- [mem0/vector_stores/baidu.py](mem0/vector_stores/baidu.py)
- [mem0/vector_stores/cassandra.py](mem0/vector_stores/cassandra.py)
- [mem0/vector_stores/chroma.py](mem0/vector_stores/chroma.py)
- [mem0/vector_stores/databricks.py](mem0/vector_stores/databricks.py)
- [mem0/vector_stores/elasticsearch.py](mem0/vector_stores/elasticsearch.py)
- [mem0/vector_stores/milvus.py](mem0/vector_stores/milvus.py)
- [mem0/vector_stores/mongodb.py](mem0/vector_stores/mongodb.py)
- [mem0/vector_stores/neptune_analytics.py](mem0/vector_stores/neptune_analytics.py)
- [mem0/vector_stores/opensearch.py](mem0/vector_stores/opensearch.py)
- [mem0/vector_stores/oracledb.py](mem0/vector_stores/oracledb.py)
- [mem0/vector_stores/pgvector.py](mem0/vector_stores/pgvector.py)
- [mem0/vector_stores/pinecone.py](mem0/vector_stores/pinecone.py)
- [mem0/vector_stores/qdrant.py](mem0/vector_stores/qdrant.py)
- [mem0/vector_stores/redis.py](mem0/vector_stores/redis.py)
- [mem0/vector_stores/s3_vectors.py](mem0/vector_stores/s3_vectors.py)
- [mem0/vector_stores/supabase.py](mem0/vector_stores/supabase.py)
- [mem0/vector_stores/turbopuffer.py](mem0/vector_stores/turbopuffer.py)
- [mem0/vector_stores/upstash_vector.py](mem0/vector_stores/upstash_vector.py)
- [mem0/vector_stores/valkey.py](mem0/vector_stores/valkey.py)
- [mem0/vector_stores/weaviate.py](mem0/vector_stores/weaviate.py)
- [tests/embeddings/test_lm_studio_embeddings.py](tests/embeddings/test_lm_studio_embeddings.py)
- [tests/llms/test_lm_studio.py](tests/llms/test_lm_studio.py)
- [tests/memory/test_safe_deepcopy_config.py](tests/memory/test_safe_deepcopy_config.py)
- [tests/vector_stores/test_azure_ai_search.py](tests/vector_stores/test_azure_ai_search.py)
- [tests/vector_stores/test_azure_mysql.py](tests/vector_stores/test_azure_mysql.py)
- [tests/vector_stores/test_baidu.py](tests/vector_stores/test_baidu.py)
- [tests/vector_stores/test_cassandra.py](tests/vector_stores/test_cassandra.py)
- [tests/vector_stores/test_chroma.py](tests/vector_stores/test_chroma.py)
- [tests/vector_stores/test_databricks.py](tests/vector_stores/test_databricks.py)
- [tests/vector_stores/test_elasticsearch.py](tests/vector_stores/test_elasticsearch.py)
- [tests/vector_stores/test_milvus.py](tests/vector_stores/test_milvus.py)
- [tests/vector_stores/test_mongodb.py](tests/vector_stores/test_mongodb.py)
- [tests/vector_stores/test_neptune_analytics.py](tests/vector_stores/test_neptune_analytics.py)
- [tests/vector_stores/test_opensearch.py](tests/vector_stores/test_opensearch.py)
- [tests/vector_stores/test_oracledb.py](tests/vector_stores/test_oracledb.py)
- [tests/vector_stores/test_pgvector.py](tests/vector_stores/test_pgvector.py)
- [tests/vector_stores/test_pinecone.py](tests/vector_stores/test_pinecone.py)
- [tests/vector_stores/test_qdrant.py](tests/vector_stores/test_qdrant.py)
- [tests/vector_stores/test_qdrant_config.py](tests/vector_stores/test_qdrant_config.py)
- [tests/vector_stores/test_redis.py](tests/vector_stores/test_redis.py)
- [tests/vector_stores/test_s3_vectors.py](tests/vector_stores/test_s3_vectors.py)
- [tests/vector_stores/test_supabase.py](tests/vector_stores/test_supabase.py)
- [tests/vector_stores/test_turbopuffer.py](tests/vector_stores/test_turbopuffer.py)
- [tests/vector_stores/test_upstash_vector.py](tests/vector_stores/test_upstash_vector.py)
- [tests/vector_stores/test_valkey.py](tests/vector_stores/test_valkey.py)
- [tests/vector_stores/test_weaviate.py](tests/vector_stores/test_weaviate.py)

</details>



Vector stores serve as the primary storage backend for embedding vectors in Mem0, enabling semantic memory search through similarity matching. Mem0 supports over 24 implementations across Python and TypeScript, ranging from local lightweight databases to enterprise-grade cloud solutions.

## Provider Architecture

Mem0 utilizes a factory pattern to dynamically instantiate vector store implementations. The `VectorStoreFactory` class maps provider strings to their respective implementation classes, facilitating runtime provider selection based on user configuration.

### Factory Pattern and Data Flow

The factory maintains a registry of supported providers. When a `Memory` instance is initialized, it uses the `VectorStoreFactory` to load the appropriate class and pass the configuration parameters.

**Natural Language to Code Entity Mapping**

The following diagram bridges user intent to the specific code entities responsible for managing vector storage.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["'What did I say about the project?'"]
        NL2["'Store this fact in my local DB'"]
    end

    subgraph "Code Entity Space"
        MemoryClass["Memory Class<br/>mem0/memory/main.py"]
        VSFactory["VectorStoreFactory<br/>mem0/utils/factory.py"]
        VSBase["VectorStoreBase<br/>mem0/vector_stores/base.py"]
    end

    subgraph "Vector Store Implementations"
        Qdrant["Qdrant Class<br/>mem0/vector_stores/qdrant.py:29"]
        PGVector["PGVector Class<br/>mem0/vector_stores/pgvector.py:146"]
        ChromaDB["ChromaDB Class<br/>mem0/vector_stores/chroma.py:23"]
        MilvusDB["MilvusDB Class<br/>mem0/vector_stores/milvus.py:33"]
        ElasticsearchDB["ElasticsearchDB Class<br/>mem0/vector_stores/elasticsearch.py:38"]
        OpenSearchDB["OpenSearchDB Class<br/>mem0/vector_stores/opensearch.py:61"]
        MongoDB["MongoDB Class<br/>mem0/vector_stores/mongodb.py:27"]
        PineconeDB["PineconeDB Class<br/>mem0/vector_stores/pinecone.py:25"]
    end

    NL1 --> MemoryClass
    NL2 --> MemoryClass
    MemoryClass -- "calls create()" --> VSFactory
    VSFactory -- "instantiates" --> Qdrant
    VSFactory -- "instantiates" --> PGVector
    VSFactory -- "instantiates" --> ChromaDB
    VSFactory -- "instantiates" --> MilvusDB
    VSFactory -- "instantiates" --> ElasticsearchDB
    VSFactory -- "instantiates" --> OpenSearchDB
    VSFactory -- "instantiates" --> MongoDB
    VSFactory -- "instantiates" --> PineconeDB

    Qdrant -- "inherits" --> VSBase
    PGVector -- "inherits" --> VSBase
    ChromaDB -- "inherits" --> VSBase
    MilvusDB -- "inherits" --> VSBase
    ElasticsearchDB -- "inherits" --> VSBase
    OpenSearchDB -- "inherits" --> VSBase
    MongoDB -- "inherits" --> VSBase
    PineconeDB -- "inherits" --> VSBase
```

Sources: [mem0/vector_stores/base.py:24-24](), [mem0/vector_stores/qdrant.py:29-29](), [mem0/vector_stores/pgvector.py:146-146](), [mem0/vector_stores/chroma.py:23-23](), [mem0/vector_stores/milvus.py:33-33](), [mem0/vector_stores/elasticsearch.py:38-38](), [mem0/vector_stores/opensearch.py:61-61](), [mem0/vector_stores/mongodb.py:27-27](), [mem0/vector_stores/pinecone.py:25-25]()

### Provider Registry

The `VectorStoreFactory` defines the mapping between configuration strings and implementation modules.

| Category | Provider Key | Implementation Class | File Path |
| :--- | :--- | :--- | :--- |
| **Cloud/Remote** | `qdrant` | `Qdrant` | [mem0/vector_stores/qdrant.py:29]() |
| | `pinecone` | `PineconeDB` | [mem0/vector_stores/pinecone.py:25]() |
| | `mongodb` | `MongoDB` | [mem0/vector_stores/mongodb.py:27]() |
| | `azure_ai_search` | `AzureAISearch` | [mem0/vector_stores/azure_ai_search.py:21]() |
| **Self-Hosted** | `pgvector` | `PGVector` | [mem0/vector_stores/pgvector.py:146]() |
| | `milvus` | `MilvusDB` | [mem0/vector_stores/milvus.py:33]() |
| | `chroma` | `ChromaDB` | [mem0/vector_stores/chroma.py:23]() |
| | `opensearch` | `OpenSearchDB` | [mem0/vector_stores/opensearch.py:61]() |
| | `elasticsearch` | `ElasticsearchDB` | [mem0/vector_stores/elasticsearch.py:38]() |
| **Local/Other** | `valkey` | `ValkeyDB` | [mem0/vector_stores/valkey.py:25]() |
| | `databricks` | `Databricks` | [mem0/vector_stores/databricks.py:24]() |
| | `supabase` | `Supabase` | [mem0/vector_stores/supabase.py:21]() |

Sources: [mem0/vector_stores/qdrant.py:29-29](), [mem0/vector_stores/pgvector.py:146-146](), [mem0/vector_stores/chroma.py:23-23](), [mem0/vector_stores/milvus.py:33-33](), [mem0/vector_stores/elasticsearch.py:38-38](), [mem0/vector_stores/opensearch.py:61-61](), [mem0/vector_stores/mongodb.py:27-27](), [mem0/vector_stores/pinecone.py:25-25]()

## Implementation Deep Dive

### Qdrant (`qdrant`)

The Qdrant implementation supports both local (on-disk) and remote server modes. It features a sophisticated hybrid search capability using BM25 for keyword matching alongside semantic vector search [mem0/vector_stores/qdrant.py:93-165]().

*   **Hybrid Search:** Lazy-loads the `fastembed` library to encode text into sparse vectors for the `bm25` slot [mem0/vector_stores/qdrant.py:93-109]().
*   **Indexing:** Automatically creates payload indexes for identity fields to optimize filtering on remote servers [mem0/vector_stores/qdrant.py:166-172]().
*   **Initialization:** Handles client setup via URL, host/port, or local path [mem0/vector_stores/qdrant.py:30-81]().
*   **Persistent Storage:** The `on_disk` flag enables persistent storage for vectors [mem0/vector_stores/qdrant.py:85-91]().

Sources: [mem0/vector_stores/qdrant.py:29-181]()

### PGVector (`pgvector`)

The PGVector provider utilizes PostgreSQL with the `vector` extension, designed for robustness with connection pooling support [mem0/vector_stores/pgvector.py:11-30]().

*   **Driver Support:** Dynamically switches between `psycopg` (v3) with `ConnectionPool` and `psycopg2` with `ThreadedConnectionPool` [mem0/vector_stores/pgvector.py:11-30]().
*   **Indexing Strategies:** Supports both `HNSW` and `DiskANN` for high-performance approximate nearest neighbor search [mem0/vector_stores/pgvector.py:156-157]().
*   **Filter Logic:** Translates Python filter dictionaries into SQL WHERE fragments using `_build_filter_conditions` [mem0/vector_stores/pgvector.py:50-115]().
*   **Initialization:** Constructor returns immediately without blocking, deferring collection setup to first use [mem0/vector_stores/pgvector.py:188-212](), [tests/vector_stores/test_pgvector.py:88-112]().

Sources: [mem0/vector_stores/pgvector.py:9-212](), [tests/vector_stores/test_pgvector.py:88-112]()

### Milvus (`milvus`)

Milvus is used for large-scale vector data. Mem0's implementation leverages Milvus's internal functions for BM25 [mem0/vector_stores/milvus.py:105-111]().

*   **BM25 Integration:** Defines a `Function` of type `BM25` within the Milvus schema to auto-generate sparse vectors from a `text` field [mem0/vector_stores/milvus.py:105-111]().
*   **Schema:** Uses `FLOAT_VECTOR` for dense embeddings and `SPARSE_FLOAT_VECTOR` for keyword search [mem0/vector_stores/milvus.py:94-99]().
*   **Data Ingestion:** Prefers lemmatized text for the `text` field to improve BM25 recall [mem0/vector_stores/milvus.py:137-142]().

Sources: [mem0/vector_stores/milvus.py:33-145]()

### ChromaDB (`chroma`)

ChromaDB is a popular choice for local development and embedded use cases [mem0/vector_stores/chroma.py:23-45]().

*   **Cloud Support:** Includes a dedicated initialization path for `chromadb.CloudClient` using API keys and tenants [mem0/vector_stores/chroma.py:48-55]().
*   **Output Parsing:** The `_parse_output` method flattens Chroma's nested list response into `OutputData` objects [mem0/vector_stores/chroma.py:76-109]().
*   **Persistence:** Defaults to a persistent directory at `db` if no path is provided [mem0/vector_stores/chroma.py:65-71]().

Sources: [mem0/vector_stores/chroma.py:23-109]()

### OpenSearch (`opensearch`)

The OpenSearch provider integrates with OpenSearch for vector storage and search [mem0/vector_stores/opensearch.py:61-75]().

*   **Client Initialization:** Connects to OpenSearch using host/port, supporting HTTP authentication and SSL options [mem0/vector_stores/opensearch.py:66-75]().
*   **Index Creation:** Configures the OpenSearch index with `knn` enabled and mappings for `vector_field` and `payload` [mem0/vector_stores/opensearch.py:116-130]().
*   **Auto-Refresh:** By default, `auto_refresh` is disabled to ensure compatibility with OpenSearch Serverless [mem0/vector_stores/opensearch.py:79](), [tests/vector_stores/test_opensearch.py:154-162]().

Sources: [mem0/vector_stores/opensearch.py:32-151](), [tests/vector_stores/test_opensearch.py:154-162]()

### MongoDB (`mongodb`)

The MongoDB provider utilizes Atlas Vector Search for high-performance retrieval [mem0/vector_stores/mongodb.py:27-48]().

*   **Search Indexes:** Automatically creates a `vectorSearch` index and an Atlas Search text index for keyword matching [mem0/vector_stores/mongodb.py:65-121]().
*   **Driver Metadata:** Includes Mem0 specific driver information for telemetry via `DriverInfo` [mem0/vector_stores/mongodb.py:19]().
*   **Injection Protection:** Rejects filter values that are dictionaries to prevent MongoDB query operator injection [mem0/vector_stores/mongodb.py:151-164]().

Sources: [mem0/vector_stores/mongodb.py:19-164]()

### Pinecone (`pinecone`)

The Pinecone provider supports managed serverless and pod-based deployments [mem0/vector_stores/pinecone.py:25-57]().

*   **Hybrid Search:** Supports hybrid search using `BM25Encoder` from `pinecone-text` [mem0/vector_stores/pinecone.py:81-89]().
*   **Batching:** Implements batching for `upsert` operations based on `batch_size` [mem0/vector_stores/pinecone.py:153-158]().
*   **Namespacing:** Supports optional `namespace` configuration for multi-tenant isolation [mem0/vector_stores/pinecone.py:78-158]().

Sources: [mem0/vector_stores/pinecone.py:25-158]()

## Search Execution and Data Flow

The following diagram bridges natural language queries to search execution code entities across different providers.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLQuery["'Find memories about API keys'"]
        NLFilter["'Search filtered by user_id=alice'"]
    end

    subgraph "Code Entity Space"
        SearchCall["Memory.search()<br/>mem0/memory/main.py"]
        VSSearch["VectorStoreBase.search()<br/>mem0/vector_stores/base.py"]
    end

    subgraph "Provider Implementations"
        QdrantSearch["Qdrant.search()<br/>mem0/vector_stores/qdrant.py"]
        PGSearch["PGVector.search()<br/>mem0/vector_stores/pgvector.py"]
        ChromaSearch["ChromaDB.search()<br/>mem0/vector_stores/chroma.py:146"]
        MongoSearch["MongoDB.search()<br/>mem0/vector_stores/mongodb.py"]
        OSSearch["OpenSearchDB.search()<br/>mem0/vector_stores/opensearch.py:175"]
        ESSearch["ElasticsearchDB.search()<br/>mem0/vector_stores/elasticsearch.py:154"]
    end

    subgraph "Backend Interaction"
        QdrantClient["qdrant_client.query_points()"]
        PGExec["cursor.execute(SELECT ... ORDER BY vector <-> %s)"]
        ChromaQuery["collection.query()"]
        MongoAgg["collection.aggregate([$vectorSearch])"]
        OSKnn["client.search(knn=...)"]
        ESKnn["client.search(knn=...)"]
    end

    NLQuery --> SearchCall
    NLFilter --> SearchCall
    SearchCall --> VSSearch
    VSSearch --> QdrantSearch
    VSSearch --> PGSearch
    VSSearch --> ChromaSearch
    VSSearch --> MongoSearch
    VSSearch --> OSSearch
    VSSearch --> ESSearch

    QdrantSearch --> QdrantClient
    PGSearch --> PGExec
    ChromaSearch --> ChromaQuery
    MongoSearch --> MongoAgg
    OSSearch --> OSKnn
    ESSearch --> ESKnn
```

Sources: [mem0/vector_stores/qdrant.py:199-231](), [mem0/vector_stores/pgvector.py:214-263](), [mem0/vector_stores/chroma.py:146-163](), [mem0/vector_stores/mongodb.py:166-200](), [mem0/vector_stores/opensearch.py:175-210](), [mem0/vector_stores/elasticsearch.py:154-186]()

## Configuration and Validation

Each provider has a specific configuration model located in `mem0/configs/vector_stores/`. These models validate input parameters before the factory instantiates the provider.

| Config Class | Notable Fields | File Path |
| :--- | :--- | :--- |
| `ChromaDbConfig` | `path`, `host`, `port`, `api_key`, `tenant` | [mem0/configs/vector_stores/chroma.py:5]() |
| `OpenSearchConfig` | `use_ssl`, `verify_certs`, `http_auth`, `user`, `password` | [mem0/configs/vector_stores/opensearch.py:12]() |
| `PGVectorConfig` | `dbname`, `user`, `password`, `diskann`, `hnsw`, `sslmode` | [mem0/configs/vector_stores/pgvector.py:5]() |
| `MilvusConfig` | `url`, `token`, `db_name`, `metric_type` | [mem0/configs/vector_stores/milvus.py:16]() |
| `MongoDBConfig` | `db_name`, `mongo_uri` | [mem0/configs/vector_stores/mongodb.py:12]() |
| `ElasticsearchConfig` | `cloud_id`, `api_key`, `host`, `port`, `auto_create_index` | [mem0/configs/vector_stores/elasticsearch.py:13]() |

Sources: [mem0/configs/vector_stores/chroma.py:5-20](), [mem0/configs/vector_stores/opensearch.py:12-25](), [mem0/configs/vector_stores/pgvector.py:5-20](), [mem0/configs/vector_stores/milvus.py:16-25](), [mem0/configs/vector_stores/mongodb.py:12-17](), [mem0/configs/vector_stores/elasticsearch.py:13-26]()

## Summary Table of Key Methods

All providers inherit from `VectorStoreBase` and implement the core vector storage interface:

| Method | Purpose | Implementation Pattern |
| :--- | :--- | :--- |
| `insert()` | Batch insert vectors and metadata. | Converts payloads and calls provider-specific upsert or insert methods. |
| `search()` | Vector similarity search. | Takes a vector and optional filters; returns `OutputData` objects with `id`, `score`, and `payload`. |
| `delete()` | Remove a specific memory. | Deletes by primary ID or vector ID. |
| `update()` | Modify existing memory. | Updates vector and/or metadata for a specific ID. |
| `create_col()` | Setup storage. | Creates tables, collections, or indexes with correct dimensions and distance metrics. |

Sources: [mem0/vector_stores/base.py:24-24](), [mem0/vector_stores/qdrant.py:128-165](), [mem0/vector_stores/chroma.py:111-126](), [mem0/vector_stores/pgvector.py:265-316](), [mem0/vector_stores/mongodb.py:50-127]()

---

# Page: Vector Store Configuration

# Vector Store Configuration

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



## Purpose and Scope

This document details the configuration system for vector stores in Mem0, including Pydantic-based validation via `VectorStoreConfig`, provider-specific configuration options, connection validation, dimension auto-detection, and migration mechanisms. For information about available vector store providers and their capabilities, see [Vector Store Providers](#5.2). For details on vector store operations (insert, search, update, delete), see [Vector Stores Overview](#5.1).

Sources: [mem0/vector_stores/configs.py:6-39](), [docs/components/vectordbs/overview.mdx:1-16]()

---

## Configuration System Overview

Mem0 uses a two-tier configuration system for vector stores to ensure type safety and runtime validation:

1. **`VectorStoreConfig`**: A top-level Pydantic model at [mem0/vector_stores/configs.py:6-12]() that validates the provider name and dynamically delegates to provider-specific configuration classes.
2. **Provider-Specific Config Classes**: Specialized Pydantic `BaseModel` classes (e.g., `QdrantConfig`, `ChromaDbConfig`, `PineconeConfig`) that enforce provider-specific parameters [mem0/vector_stores/configs.py:13-39]().

### Configuration Loading Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
    UserConfig["User Config Dict<br/>{provider, config}"]
    ValidationErr["ValueError"]
    end

    subgraph "Code Entity Space"
    VectorStoreConfig["VectorStoreConfig<br/>mem0/vector_stores/configs.py"]
    ValidateProvider{{"validate_and_create_config()"}}
    LoadConfigClass["__import__()"]
    ProviderConfigClass["Provider Config Class<br/>(e.g. QdrantConfig)"]
    VectorStoreImpl["Vector Store Implementation"]
    end
    
    UserConfig --> VectorStoreConfig
    VectorStoreConfig --> ValidateProvider
    ValidateProvider -->|"Unsupported"| ValidationErr
    ValidateProvider -->|"Supported"| LoadConfigClass
    LoadConfigClass --> ProviderConfigClass
    ProviderConfigClass --> VectorStoreImpl
```

**Configuration Flow with VectorStoreConfig**

Sources: [mem0/vector_stores/configs.py:6-68]()

### VectorStoreConfig Class

The `VectorStoreConfig` class serves as the entry point for all vector store configurations. It maintains a registry dictionary mapping supported provider names to their respective configuration class names [mem0/vector_stores/configs.py:13-39]().

| Provider | Config Class | File |
| :--- | :--- | :--- |
| `qdrant` | `QdrantConfig` | [mem0/vector_stores/configs.py:14]() |
| `chroma` | `ChromaDbConfig` | [mem0/vector_stores/configs.py:15]() |
| `pinecone` | `PineconeConfig` | [mem0/vector_stores/configs.py:17]() |
| `pgvector` | `PGVectorConfig` | [mem0/vector_stores/configs.py:16]() |

The `validate_and_create_config` model validator at [mem0/vector_stores/configs.py:41-68]() dynamically imports the module under `mem0.configs.vector_stores.{provider}` and instantiates the correct config class. If a local file path parameter is omitted and required by the schema, it assigns a default path such as `/tmp/{provider}` [mem0/vector_stores/configs.py:64-65]().

Sources: [mem0/vector_stores/configs.py:6-68]()

---

## Provider-Specific Configurations

### Qdrant Configuration
The `QdrantConfig` class configures Qdrant vector store instances, supporting local file persistence, in-memory execution, or remote clustered deployments. Parameters typically include `host`, `port`, `api_key`, `url`, collection names, and vector dimensions.

Sources: [mem0/vector_stores/configs.py:14](), [mem0/vector_stores/configs.py:43-68]()

### ChromaDB Configuration
The `ChromaDbConfig` class manages Chroma settings, handling persistent directory paths, HttpClient server bindings, and Chroma cloud credentials.

Sources: [mem0/vector_stores/configs.py:15](), [mem0/vector_stores/configs.py:43-68]()

---

## Connection Validation and Error Handling

### Config Validation Rules
* **Provider Validation**: `VectorStoreConfig` checks whether the requested `provider` string exists within `_provider_configs`. If an unrecognized provider is specified, a `ValueError` is raised [mem0/vector_stores/configs.py:46-47]().
* **Type Checking**: The config dictionary or object is validated against the target provider's Pydantic model [mem0/vector_stores/configs.py:58-67]().

Sources: [mem0/vector_stores/configs.py:41-68]()

---

## Dimension Auto-Detection and Alignment

When customizing embedding models with dimensions other than the default (e.g., using a 768-dimensional model instead of 1536), dimension mismatches can trigger linear algebra errors [docs/components/vectordbs/overview.mdx:50-54]().

```mermaid
graph TB
    subgraph "Natural Language Space"
    MismatchError["ValueError: shapes and not aligned"]
    CustomDim["Custom Embedding Model Dimensions (e.g. 768)"]
    end

    subgraph "Code Entity Space"
    VectorStoreConfigModel["VectorStoreConfig<br/>mem0/vector_stores/configs.py"]
    ConfigDict["config: {embedding_model_dims: 768}"]
    ProviderInit["Vector Store Initialization"]
    end

    CustomDim --> ConfigDict
    ConfigDict --> VectorStoreConfigModel
    VectorStoreConfigModel --> ProviderInit
    ProviderInit -->|"Dimension Mismatch"| MismatchError
```

**Dimension Alignment and Error Flow**

Sources: [docs/components/vectordbs/overview.mdx:50-56]()

To resolve dimension alignment issues, explicitly provide `embedding_model_dims` within the vector store configuration dictionary:

```python
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "embedding_model_dims": 768,
        }
    }
}
```

Sources: [docs/components/vectordbs/overview.mdx:50-56]()

---

## Migration and Schema Management

Vector store migrations in Mem0 involve updating collection schemas, handling sparse vector slots (such as BM25 indices for hybrid search), and migrating data across storage backends or major versions.

* **Schema Checks**: During vector store initialization, collections are inspected for required fields or multi-vector slots. Missing indices trigger appropriate schema adjustments or graceful warnings.
* **Backward Compatibility**: Provider configurations maintain default parameter fallbacks to ensure compatibility across client upgrades without breaking existing database indexes.

Sources: [mem0/vector_stores/configs.py:41-68](), [docs/components/vectordbs/overview.mdx:1-16]()

---

# Page: History and Audit Trails

# History and Audit Trails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/storage/DummyHistoryManager.ts](mem0-ts/src/oss/src/storage/DummyHistoryManager.ts)
- [mem0-ts/src/oss/src/storage/MemoryHistoryManager.ts](mem0-ts/src/oss/src/storage/MemoryHistoryManager.ts)
- [mem0-ts/src/oss/src/storage/SQLiteManager.ts](mem0-ts/src/oss/src/storage/SQLiteManager.ts)
- [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts](mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts)
- [mem0-ts/src/oss/src/storage/base.ts](mem0-ts/src/oss/src/storage/base.ts)
- [mem0-ts/src/oss/src/storage/index.ts](mem0-ts/src/oss/src/storage/index.ts)
- [mem0-ts/src/oss/src/tests/better-sqlite3-migration.test.ts](mem0-ts/src/oss/src/tests/better-sqlite3-migration.test.ts)
- [mem0-ts/src/oss/src/tests/sqlite-backward-compat.test.ts](mem0-ts/src/oss/src/tests/sqlite-backward-compat.test.ts)
- [mem0-ts/src/oss/src/tests/sqlite-path-resolution.test.ts](mem0-ts/src/oss/src/tests/sqlite-path-resolution.test.ts)
- [mem0-ts/src/oss/src/vector_stores/memory.ts](mem0-ts/src/oss/src/vector_stores/memory.ts)
- [mem0-ts/src/oss/tests/vector-store.unit.test.ts](mem0-ts/src/oss/tests/vector-store.unit.test.ts)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope

This document details Mem0's history and audit trail system, which provides an immutable log of all memory modifications across self-hosted and platform deployments. The history system tracks every `ADD`, `UPDATE`, and `DELETE` operation performed on memories, ensuring auditability, debugging support, and temporal reasoning. It covers both the Python `SQLiteManager` implementation and the TypeScript `SQLiteManager` and `SupabaseHistoryManager` implementations, alongside schema migration mechanics and message buffer management.

Sources: [mem0/memory/storage.py:11-219](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:6-177](), [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:23-141]()

## System Architecture and Data Flow

The history and audit subsystem bridges natural language memory modification requests with underlying relational storage engines. When a user or agent adds, updates, or deletes a memory via `Memory` or `AsyncMemory`, the system logs the state transition in the history database.

Title: History Subsystem Architecture and Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["User provides input/message"]
        FactExtraction["LLM extracts facts/preferences"]
    end

    subgraph "CodeEntitySpace"
        MemoryClass["Memory.add() / Memory.update()<br/>(mem0/memory/main.py)"]
        VectorStore["VectorStoreBase implementation<br/>(e.g., Qdrant, MemoryVectorStore)"]
        SQLiteManager["SQLiteManager<br/>(mem0/memory/storage.py)"]
    end

    subgraph "PersistentStorage"
        HistoryTable["history table<br/>(Audit Trail)"]
        MessagesTable["messages table<br/>(Conversation Context)"]
    end

    UserAction --> MemoryClass
    MemoryClass --> FactExtraction
    FactExtraction --> VectorStore
    MemoryClass -- "logs change" --> SQLiteManager
    SQLiteManager -- "INSERT" --> HistoryTable
    MemoryClass -- "saves context" --> SQLiteManager
    SQLiteManager -- "INSERT" --> MessagesTable
```

Sources: [mem0/memory/storage.py:11-219](), [mem0/memory/main.py:52-52](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:6-48]()

## SQLiteManager (Python and TypeScript)

The `SQLiteManager` class handles persistent audit trails using SQLite. In Python, it is implemented in `mem0/memory/storage.py` [mem0/memory/storage.py:11-219](), while the TypeScript SDK provides an equivalent implementation using `better-sqlite3` in `mem0-ts/src/oss/src/storage/SQLiteManager.ts` [mem0-ts/src/oss/src/storage/SQLiteManager.ts:6-177]().

### Initialization and Thread Safety

In Python, `SQLiteManager` accepts a `db_path` (defaulting to `":memory:"`) and establishes a connection with `check_same_thread=False` protected by a `threading.Lock()` [mem0/memory/storage.py:12-15](). 

Title: SQLiteManager Initialization Sequence

```mermaid
sequenceDiagram
    participant Memory as "Memory"
    participant SQLM as "SQLiteManager"
    participant DB as "SQLite Engine"
    
    Memory->>SQLM: "__init__(db_path)"
    SQLM->>DB: "sqlite3.connect(check_same_thread=False)"
    Note over SQLM, DB: "Acquire threading.Lock()"
    SQLM->>SQLM: "_migrate_history_table()"
    SQLM->>SQLM: "_create_history_table()"
    SQLM->>SQLM: "_create_messages_table()"
    Note over SQLM, DB: "Release threading.Lock()"
    SQLM-->>Memory: "Instance ready"
```

In TypeScript, `SQLiteManager` uses `better-sqlite3` synchronously and prepares statements (`stmtInsert`, `stmtSelect`) during initialization for high-performance CRUD actions [mem0-ts/src/oss/src/storage/SQLiteManager.ts:11-48]().

Sources: [mem0/memory/storage.py:12-18](), [mem0/memory/storage.py:163-187](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:11-48]()

## History Managers and Remote Backends

Mem0 supports pluggable history managers via the `HistoryManager` interface [mem0-ts/src/oss/src/storage/base.ts]().

### Supabase History Manager
For cloud-backed, collaborative environments in TypeScript, `SupabaseHistoryManager` records history entries in a Supabase Postgres table [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:23-141](). It uses dynamic peer loading for `@supabase/supabase-js` [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:38-46]() and verifies table existence on startup [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:48-74]().

Title: TypeScript History Manager Implementations

```mermaid
graph LR
    subgraph "TSHistoryArchitecture"
        HM["HistoryManager Interface"]
        SQL["SQLiteManager"]
        Supabase["SupabaseHistoryManager"]
    end
    SQL -.->|implements| HM
    Supabase -.->|implements| HM
```

Sources: [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:23-141](), [mem0-ts/src/oss/src/storage/base.ts]()

## Migration System

The Python `SQLiteManager` includes an automated schema migration runner (`_migrate_history_table`) that detects legacy group-chat table schemas, backs them up to `history_old`, recreates the updated table schema, and migrates intersecting columns before cleanup [mem0/memory/storage.py:20-100]().

Title: SQLite History Table Migration Pipeline

```mermaid
flowchart TD
    Check["PRAGMA table_info(history)"]
    Compare["Compare old_cols vs expected_cols"]
    Decision{Needs Migration?}
    Rename["ALTER TABLE history RENAME TO history_old"]
    Create["CREATE TABLE history (new schema)"]
    Copy["INSERT INTO history SELECT ... FROM history_old"]
    Drop["DROP TABLE history_old"]
    
    Check --> Compare --> Decision
    Decision -- Yes --> Rename --> Create --> Copy --> Drop
    Decision -- No --> End[Done]
```

Sources: [mem0/memory/storage.py:20-100]()

## Message Buffers and Retention

Both Python and TypeScript history managers manage short-term conversation context via a `messages` table [mem0/memory/storage.py:128-148](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:31-39](). 

In TypeScript, `saveMessages()` executes a transaction that automatically evicts messages exceeding the latest 10 items per `session_scope`, keeping token overhead minimal [mem0-ts/src/oss/src/storage/SQLiteManager.ts:74-108](). In Python and TS, calling `.reset()` clears both the history and message tables to ensure complete environment cleanup [tests/test_memory.py:125-145](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:168-172]().

Sources: [mem0/memory/storage.py:128-148](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:74-108](), [tests/test_memory.py:125-145]()

## Summary of Key Classes

| Class | Language | Responsibility |
|-------|----------|----------------|
| `SQLiteManager` | Python | Manages history and message tables in SQLite [mem0/memory/storage.py:11-11]() |
| `SQLiteManager` | TypeScript | Manages `memory_history` and `messages` tables with auto-eviction [mem0-ts/src/oss/src/storage/SQLiteManager.ts:6-6]() |
| `SupabaseHistoryManager` | TypeScript | Remote Supabase-backed history store [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:23-23]() |

Sources: [mem0/memory/storage.py:11-11](), [mem0-ts/src/oss/src/storage/SQLiteManager.ts:6-177](), [mem0-ts/src/oss/src/storage/SupabaseHistoryManager.ts:23-141]()

---

# Page: AI Model Integrations

# AI Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/embeddings/base.py](mem0/configs/embeddings/base.py)
- [mem0/configs/llms/azure.py](mem0/configs/llms/azure.py)
- [mem0/configs/llms/base.py](mem0/configs/llms/base.py)
- [mem0/configs/llms/openai.py](mem0/configs/llms/openai.py)
- [mem0/embeddings/aws_bedrock.py](mem0/embeddings/aws_bedrock.py)
- [mem0/embeddings/azure_openai.py](mem0/embeddings/azure_openai.py)
- [mem0/embeddings/base.py](mem0/embeddings/base.py)
- [mem0/embeddings/openai.py](mem0/embeddings/openai.py)
- [mem0/llms/azure_openai.py](mem0/llms/azure_openai.py)
- [mem0/llms/azure_openai_structured.py](mem0/llms/azure_openai_structured.py)
- [mem0/llms/base.py](mem0/llms/base.py)
- [mem0/llms/openai.py](mem0/llms/openai.py)
- [tests/embeddings/test_aws_bedrock_embeddings.py](tests/embeddings/test_aws_bedrock_embeddings.py)
- [tests/embeddings/test_azure_openai_embeddings.py](tests/embeddings/test_azure_openai_embeddings.py)
- [tests/embeddings/test_openai_embeddings.py](tests/embeddings/test_openai_embeddings.py)
- [tests/llms/test_azure_openai.py](tests/llms/test_azure_openai.py)
- [tests/llms/test_azure_openai_structured.py](tests/llms/test_azure_openai_structured.py)
- [tests/llms/test_openai.py](tests/llms/test_openai.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the AI model integration layer in `mem0`, which encompasses Large Language Models (LLMs), embedding providers, and rerankers. These integrations power core memory functions such as fact extraction, conflict resolution, entity linking, and semantic search. 

For detailed provider breakdowns, configuration parameters, and implementation specifics, refer to the child pages:
- [LLM Providers](#6.1) — Covers 18+ LLM providers including OpenAI, Anthropic, AWS Bedrock, Ollama, and LiteLLM.
- [LLM Configuration](#6.2) — Explains `BaseLlmConfig` [mem0/configs/llms/base.py:7-29](), `LlmConfig`, tool calling, structured outputs, and parameter mapping for reasoning models [mem0/llms/base.py:109-126]().
- [Embedding Providers](#6.3) — Covers embedding providers such as OpenAI, HuggingFace, Gemini, FastEmbed, AWS Bedrock [mem0/embeddings/aws_bedrock.py:16-53](), and LM Studio.
- [Embeddings Configuration](#6.4) — Explains `BaseEmbedderConfig` [mem0/configs/embeddings/base.py:9-43](), `EmbedderConfig`, dimensions, and task-specific configurations.
- [Reranking](#6.5) — Documents reranker providers like Cohere, Zero Entropy, and transformer-based models.

Sources: `[mem0/configs/llms/base.py:7-29]`, `[mem0/llms/base.py:109-126]`, `[mem0/configs/embeddings/base.py:9-43]`, `[mem0/embeddings/aws_bedrock.py:16-53]()`

## LLM Integrations

The LLM layer handles natural language generation tasks for memory operations, such as extracting memories from conversational turns, summarizing facts, and resolving conflicts. Providers are validated and instantiated dynamically via configuration objects, with special handling for reasoning models (e.g., OpenAI o1/o3/GPT-5 series) that manage parameters like `reasoning_effort` and `max_completion_tokens` [mem0/llms/base.py:38-95]().

### LLM Integration Pipeline
Title: LLM Integration Pipeline Bridging Configuration to Implementation
```mermaid
graph TB
    UserConfig["User Config Dictionary"] --> LlmConfigClass["LlmConfig (mem0/configs/llms/base.py)"]
    LlmConfigClass --> ValidateFunc["_validate_config (mem0/llms/base.py)"]
    ValidateFunc --> BaseLlmConfigClass["BaseLlmConfig (mem0/configs/llms/base.py)"]
    BaseLlmConfigClass --> LLMBaseClass["LLMBase (Abstract) (mem0/llms/base.py)"]
    LLMBaseClass --> OpenAILLMClass["OpenAILLM (mem0/llms/openai.py)"]
    LLMBaseClass --> AzureOpenAILLMClass["AzureOpenAILLM (mem0/llms/azure_openai.py)"]
    LLMBaseClass --> AzureOpenAIStructuredLLMClass["AzureOpenAIStructuredLLM (mem0/llms/azure_openai_structured.py)"]
```
Sources: `[mem0/configs/llms/base.py:7-29]`, `[mem0/llms/base.py:7-37]`, `[mem0/llms/openai.py:14-38]`, `[mem0/llms/azure_openai.py:17-40]`, `[mem0/llms/azure_openai_structured.py:16-18]`

For full provider listings, capability matrices, and advanced tool-calling behavior, see [LLM Providers](#6.1). For configuration dictionaries and parameter precedence rules, see [LLM Configuration](#6.2).

Sources: `[mem0/llms/openai.py:55-150]`, `[mem0/llms/azure_openai.py:123-166]()`

## Embedding Integrations

Embedding providers convert raw textual memories and queries into dense vector representations suitable for vector similarity search. The embedding subsystem supports local execution via Ollama/FastEmbed/LM Studio as well as cloud providers like OpenAI `[mem0/embeddings/openai.py:11-36]()`, Azure `[mem0/embeddings/azure_openai.py:13-43]()`, and AWS Bedrock `[mem0/embeddings/aws_bedrock.py:16-53]()`.

### Embedding Integration Pipeline
Title: Embedding Integration Pipeline Bridging Configuration to Implementation
```mermaid
graph TB
    UserEmbedConfig["User Embedder Dictionary"] --> EmbedderConfigClass["BaseEmbedderConfig (mem0/configs/embeddings/base.py)"]
    EmbedderConfigClass --> EmbeddingBaseClass["EmbeddingBase (Abstract)"]
    EmbeddingBaseClass --> OpenAIEmbedClass["OpenAIEmbedding (mem0/embeddings/openai.py)"]
    EmbeddingBaseClass --> AzureOpenAIEmbedClass["AzureOpenAIEmbedding (mem0/embeddings/azure_openai.py)"]
    EmbeddingBaseClass --> AWSBedrockEmbedClass["AWSBedrockEmbedding (mem0/embeddings/aws_bedrock.py)"]
```
Sources: `[mem0/configs/embeddings/base.py:9-43]`, `[mem0/embeddings/openai.py:11-36]`, `[mem0/embeddings/azure_openai.py:13-43]`, `[mem0/embeddings/aws_bedrock.py:16-53]()`

For comprehensive lists of supported embedders across Python and TypeScript, see [Embedding Providers](#6.3). For model-specific parameters like `embedding_dims`, task types, and custom endpoints, see [Embeddings Configuration](#6.4).

Sources: `[mem0/embeddings/openai.py:37-81]`, `[mem0/embeddings/aws_bedrock.py:60-110]()`

## Reranking

Reranking models refine the initial candidate set returned by vector or keyword searches before returning results to the client. This ensures that the most contextually relevant memories take precedence.

For documentation on available reranking providers (such as Cohere and Zero Entropy), custom prompts, and fallback `top_k` behaviour, see [Reranking](#6.5).

Sources: `[mem0/configs/llms/base.py:7-29]`

---

# Page: LLM Providers

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/embedders/models/langchain.mdx](docs/components/embedders/models/langchain.mdx)
- [docs/components/embedders/models/ollama.mdx](docs/components/embedders/models/ollama.mdx)
- [docs/components/embedders/models/openai.mdx](docs/components/embedders/models/openai.mdx)
- [docs/components/llms/models/anthropic.mdx](docs/components/llms/models/anthropic.mdx)
- [docs/components/llms/models/groq.mdx](docs/components/llms/models/groq.mdx)
- [docs/components/llms/models/langchain.mdx](docs/components/llms/models/langchain.mdx)
- [docs/components/llms/models/litellm.mdx](docs/components/llms/models/litellm.mdx)
- [docs/components/llms/models/ollama.mdx](docs/components/llms/models/ollama.mdx)
- [docs/components/llms/models/openai.mdx](docs/components/llms/models/openai.mdx)
- [docs/components/llms/models/sarvam.mdx](docs/components/llms/models/sarvam.mdx)
- [docs/components/llms/models/together.mdx](docs/components/llms/models/together.mdx)
- [docs/components/llms/models/xAI.mdx](docs/components/llms/models/xAI.mdx)
- [docs/components/vectordbs/dbs/langchain.mdx](docs/components/vectordbs/dbs/langchain.mdx)
- [examples/multiagents/llamaindex_learning_system.py](examples/multiagents/llamaindex_learning_system.py)
- [mem0-ts/src/oss/src/config/defaults.ts](mem0-ts/src/oss/src/config/defaults.ts)
- [mem0-ts/src/oss/src/llms/anthropic.ts](mem0-ts/src/oss/src/llms/anthropic.ts)
- [mem0-ts/src/oss/src/llms/aws_bedrock.ts](mem0-ts/src/oss/src/llms/aws_bedrock.ts)
- [mem0-ts/src/oss/src/llms/google.ts](mem0-ts/src/oss/src/llms/google.ts)
- [mem0-ts/src/oss/src/llms/groq.ts](mem0-ts/src/oss/src/llms/groq.ts)
- [mem0-ts/src/oss/src/llms/openai.ts](mem0-ts/src/oss/src/llms/openai.ts)
- [mem0-ts/src/oss/src/llms/openai_structured.ts](mem0-ts/src/oss/src/llms/openai_structured.ts)
- [mem0-ts/src/oss/src/llms/sarvam.ts](mem0-ts/src/oss/src/llms/sarvam.ts)
- [mem0-ts/src/oss/src/llms/xai.ts](mem0-ts/src/oss/src/llms/xai.ts)
- [mem0-ts/src/oss/src/tests/aws_bedrock.test.ts](mem0-ts/src/oss/src/tests/aws_bedrock.test.ts)
- [mem0-ts/src/oss/tests/anthropic-llm.test.ts](mem0-ts/src/oss/tests/anthropic-llm.test.ts)
- [mem0-ts/src/oss/tests/google-llm.test.ts](mem0-ts/src/oss/tests/google-llm.test.ts)
- [mem0-ts/src/oss/tests/openai-llm.test.ts](mem0-ts/src/oss/tests/openai-llm.test.ts)
- [mem0-ts/src/oss/tests/openai-structured-llm.test.ts](mem0-ts/src/oss/tests/openai-structured-llm.test.ts)
- [mem0-ts/src/oss/tests/sarvam.test.ts](mem0-ts/src/oss/tests/sarvam.test.ts)
- [mem0-ts/src/oss/tests/xai.test.ts](mem0-ts/src/oss/tests/xai.test.ts)
- [mem0/client/utils.py](mem0/client/utils.py)
- [mem0/configs/llms/anthropic.py](mem0/configs/llms/anthropic.py)
- [mem0/configs/llms/aws_bedrock.py](mem0/configs/llms/aws_bedrock.py)
- [mem0/configs/llms/azure.py](mem0/configs/llms/azure.py)
- [mem0/configs/llms/base.py](mem0/configs/llms/base.py)
- [mem0/configs/llms/deepseek.py](mem0/configs/llms/deepseek.py)
- [mem0/configs/llms/gemini.py](mem0/configs/llms/gemini.py)
- [mem0/configs/llms/lmstudio.py](mem0/configs/llms/lmstudio.py)
- [mem0/configs/llms/ollama.py](mem0/configs/llms/ollama.py)
- [mem0/configs/llms/openai.py](mem0/configs/llms/openai.py)
- [mem0/configs/llms/vllm.py](mem0/configs/llms/vllm.py)
- [mem0/configs/llms/xai.py](mem0/configs/llms/xai.py)
- [mem0/embeddings/gemini.py](mem0/embeddings/gemini.py)
- [mem0/embeddings/langchain.py](mem0/embeddings/langchain.py)
- [mem0/llms/anthropic.py](mem0/llms/anthropic.py)
- [mem0/llms/aws_bedrock.py](mem0/llms/aws_bedrock.py)
- [mem0/llms/azure_openai.py](mem0/llms/azure_openai.py)
- [mem0/llms/azure_openai_structured.py](mem0/llms/azure_openai_structured.py)
- [mem0/llms/base.py](mem0/llms/base.py)
- [mem0/llms/deepseek.py](mem0/llms/deepseek.py)
- [mem0/llms/gemini.py](mem0/llms/gemini.py)
- [mem0/llms/groq.py](mem0/llms/groq.py)
- [mem0/llms/langchain.py](mem0/llms/langchain.py)
- [mem0/llms/litellm.py](mem0/llms/litellm.py)
- [mem0/llms/ollama.py](mem0/llms/ollama.py)
- [mem0/llms/openai.py](mem0/llms/openai.py)
- [mem0/llms/sarvam.py](mem0/llms/sarvam.py)
- [mem0/llms/together.py](mem0/llms/together.py)
- [mem0/llms/vllm.py](mem0/llms/vllm.py)
- [mem0/llms/xai.py](mem0/llms/xai.py)
- [tests/llms/test_anthropic.py](tests/llms/test_anthropic.py)
- [tests/llms/test_aws_bedrock.py](tests/llms/test_aws_bedrock.py)
- [tests/llms/test_azure_openai.py](tests/llms/test_azure_openai.py)
- [tests/llms/test_azure_openai_structured.py](tests/llms/test_azure_openai_structured.py)
- [tests/llms/test_deepseek.py](tests/llms/test_deepseek.py)
- [tests/llms/test_gemini.py](tests/llms/test_gemini.py)
- [tests/llms/test_groq.py](tests/llms/test_groq.py)
- [tests/llms/test_langchain.py](tests/llms/test_langchain.py)
- [tests/llms/test_litellm.py](tests/llms/test_litellm.py)
- [tests/llms/test_ollama.py](tests/llms/test_ollama.py)
- [tests/llms/test_openai.py](tests/llms/test_openai.py)
- [tests/llms/test_sarvam.py](tests/llms/test_sarvam.py)
- [tests/llms/test_together.py](tests/llms/test_together.py)
- [tests/llms/test_vllm.py](tests/llms/test_vllm.py)
- [tests/llms/test_xai.py](tests/llms/test_xai.py)
- [tests/test_client_utils.py](tests/test_client_utils.py)

</details>



This page documents the Large Language Model (LLM) provider integrations in Mem0's open-source deployment. LLM providers serve as the intelligence layer used by the `Memory` class to extract facts from messages, determine memory update operations (ADD, UPDATE, DELETE), and perform intelligent memory consolidation. Mem0 supports 18+ LLM providers through a unified abstraction layer based on the factory pattern.

For information about embedding model providers, see [Embedding Providers](6.3). For general LLM configuration guidelines, see [LLM Configuration](6.2).

## Architecture Overview

LLM providers in Mem0 follow a factory-based architecture where `LlmFactory` dynamically instantiates provider-specific implementations based on configuration. All providers inherit from `LLMBase` and implement a standard `generate_response()` method.

**Diagram: LLM Provider Factory Architecture**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserConfig["UserMemoryConfiguration"] --> MemoryInit["Memory.from_config"]
    end
    
    subgraph "CodeEntitySpace"
        MemoryInit --> LlmConfigObj["LlmConfig<br/>mem0/configs/llms/base.py"]
        LlmConfigObj --> LlmFactoryCreate["LlmFactory.create<br/>mem0/utils/factory.py"]
        LlmFactoryCreate --> LoadClass["load_class"]
        
        subgraph "LLM Implementations"
            LoadClass --> OpenAILLMClass["OpenAILLM<br/>mem0/llms/openai.py"]
            LoadClass --> AWSBedrockLLMClass["AWSBedrockLLM<br/>mem0/llms/aws_bedrock.py"]
            LoadClass --> GroqLLMClass["GroqLLM<br/>mem0/llms/groq.py"]
            LoadClass --> OllamaLLMClass["OllamaLLM<br/>mem0/llms/ollama.py"]
            LoadClass --> AzureOpenAILLMClass["AzureOpenAILLM<br/>mem0/llms/azure_openai.py"]
            LoadClass --> VllmLLMClass["VllmLLM<br/>mem0/llms/vllm.py"]
        end
        
        OpenAILLMClass --> LLMBaseClass["LLMBase<br/>mem0/llms/base.py"]
        AWSBedrockLLMClass --> LLMBaseClass
        GroqLLMClass --> LLMBaseClass
        OllamaLLMClass --> LLMBaseClass
        AzureOpenAILLMClass --> LLMBaseClass
        VllmLLMClass --> LLMBaseClass
    end
```

**Sources:** [mem0/llms/base.py:11-18](), [mem0/llms/openai.py:14-36](), [mem0/llms/aws_bedrock.py:40-70](), [mem0/llms/ollama.py:15-36]()

## Base Abstractions

### LLMBase Class
All LLM providers inherit from `LLMBase` [mem0/llms/base.py:11-14](). It defines the core interface:
- `generate_response()`: The primary method for text generation and tool calling.
- `_get_supported_params()`: Filters valid parameters for the specific model to prevent API errors by inspecting the provider's `generate_response` signature.
- `_is_reasoning_model()`: Determines if a model is a "reasoning model" (e.g., GPT-5 series, O1/O3 models) which may have different parameter support (e.g., no `temperature` or `max_tokens`) [mem0/configs/llms/base.py:53-65](). This check can be explicitly overridden via the `is_reasoning_model` configuration parameter [mem0/configs/llms/base.py:58-65]().

**Sources:** [mem0/llms/base.py:11-14](), [mem0/configs/llms/base.py:53-65]()

### BaseLlmConfig Class
`BaseLlmConfig` provides common parameters like `model`, `temperature`, `api_key`, `max_tokens`, `top_p`, and `top_k` [mem0/configs/llms/base.py:16-29](). It also includes parameters for vision capabilities (`enable_vision`, `vision_details`), reasoning models (`reasoning_effort`, `is_reasoning_model`), and HTTP client proxies (`http_client_proxies`) [mem0/configs/llms/base.py:24-28]().

**Sources:** [mem0/configs/llms/base.py:16-29]()

## Key Provider Implementations

### OpenAI & OpenRouter
The `OpenAILLM` class supports native OpenAI and OpenRouter [mem0/llms/openai.py:14-15]().
- **OpenRouter**: If `OPENROUTER_API_KEY` is present in the environment, the client is initialized with the OpenRouter base URL [mem0/llms/openai.py:42-48]().
- **Reasoning Models**: Supports `reasoning_effort` for models like `o3-mini` or GPT-5 series [mem0/llms/openai.py:32]().
- **Tool Parsing**: Implements `_parse_response` to extract content and tool calls from the OpenAI choice structure [mem0/llms/openai.py:55-83]().
- **Response Callback**: The configuration allows for an optional `response_callback` to monitor LLM responses [mem0/llms/openai.py:143-150]().

**Diagram: OpenAI Request Flow and Entity Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NaturalPrompt["User Prompt & Memory Extraction Request"] --> MemoryGenerate["Memory.add() / Memory.search()"]
    end
    
    subgraph "CodeEntitySpace"
        MemoryGenerate --> OpenAIGenerate["OpenAILLM.generate_response()<br/>mem0/llms/openai.py:85-150"]
        OpenAIGenerate --> GetParams["OpenAILLM._get_supported_params()<br/>mem0/llms/base.py"]
        GetParams --> CreateCompletion["openai.OpenAI.chat.completions.create()<br/>mem0/llms/openai.py:141"]
        CreateCompletion --> ParseResponse["OpenAILLM._parse_response()<br/>mem0/llms/openai.py:55-83"]
        ParseResponse --> ResponseCallback["BaseLlmConfig.response_callback()<br/>mem0/llms/openai.py:143-150"]
    end
```
**Sources:** [mem0/llms/openai.py:85-150](), [mem0/llms/openai.py:55-83]()

### AWS Bedrock
`AWSBedrockLLM` supports a wide range of providers including Anthropic, Meta, Mistral, and Cohere [mem0/llms/aws_bedrock.py:19-23]().
- **Initialization**: Initializes a `bedrock-runtime` client using `boto3` [mem0/llms/aws_bedrock.py:83-89]().
- **Provider Detection**: Automatically detects the underlying provider from the model ID string using `extract_provider` [mem0/llms/aws_bedrock.py:26-37](), [mem0/llms/aws_bedrock.py:78]().
- **Capability Mapping**: Determines if the model supports tools, vision, or streaming based on the provider [mem0/llms/aws_bedrock.py:129-135]().
- **Message Formatting**: Includes provider-specific message formatting methods (e.g., `_format_messages_anthropic`, `_format_messages_cohere`) [mem0/llms/aws_bedrock.py:138-149]().

**Sources:** [mem0/llms/aws_bedrock.py:40-81](), [mem0/llms/aws_bedrock.py:126-150](), [mem0/llms/aws_bedrock.py:26-37]()

### Azure OpenAI
`AzureOpenAILLM` handles integration with Azure's OpenAI service [mem0/llms/azure_openai.py:17]().
- **Authentication**: Supports both API Keys and `DefaultAzureCredential` for Entra ID authentication [mem0/llms/azure_openai.py:53-61]().
- **Content Filtering**: Rewrites the word "assistant" to "ai" in prompts to avoid triggering specific Azure content filters [mem0/llms/azure_openai.py:73-91]().
- **Structured Outputs**: `AzureOpenAIStructuredLLM` handles reasoning-aware parameter sets (e.g. `max_completion_tokens`) [mem0/llms/azure_openai_structured.py:87-91]().

**Sources:** [mem0/llms/azure_openai.py:17-71](), [mem0/llms/azure_openai_structured.py:76-103](), [mem0/llms/azure_openai.py:73-91]()

### Anthropic
`AnthropicLLM` provides native integration with Anthropic's Claude models [mem0/llms/anthropic.py:14]().
- **Sampling Parameters**: Implements `_enable_sampling_parameters` to selectively send `temperature` or `top_p` based on model family and version, as Anthropic forbids sending both together [mem0/llms/anthropic.py:47-69](), [mem0/llms/anthropic.py:85-92]().
- **System Messages**: Automatically extracts system roles from the message list and passes them as the top-level `system` parameter [mem0/llms/anthropic.py:118-133]().
- **Thinking Support**: Correctly parses responses that include a `thinking` block before the `text` block [mem0/llms/anthropic.py:153-159]().

**Sources:** [mem0/llms/anthropic.py:14-45](), [mem0/llms/anthropic.py:47-95](), [mem0/llms/anthropic.py:118-159]()

### Ollama (Local)
`OllamaLLM` provides integration for locally hosted models [mem0/llms/ollama.py:15]().
- **Configuration**: Maps standard parameters like `max_tokens` to Ollama's `num_predict` [mem0/llms/ollama.py:132]().
- **JSON Format**: When `response_format` is set to `json_object`, it passes `format="json"` to the Ollama client and appends fallback instructions [mem0/llms/ollama.py:120-127]().

**Sources:** [mem0/llms/ollama.py:15-41](), [mem0/llms/ollama.py:113-143]()

### Gemini (Google AI & Vertex AI)
`GeminiLLM` supports both Google AI Studio and Google Cloud Vertex AI [mem0/llms/gemini.py:15]().
- **Client**: Uses `google.genai.Client` [mem0/llms/gemini.py:39-43]().
- **Tool Mapping**: Reformats standard tool definitions into `types.FunctionDeclaration` objects and recursively removes `additionalProperties` to comply with Gemini requirements [mem0/llms/gemini.py:117-156]().

**Sources:** [mem0/llms/gemini.py:15-43](), [mem0/llms/gemini.py:117-156]()

### xAI
`XAILLM` integrates with xAI's Grok models.
- **Implementation**: Uses the `OpenAI` client pointing to `https://api.x.ai/v1`.

**Sources:** [mem0/llms/xai.py:13-40]()

### Groq
`GroqLLM` leverages the Groq hardware-accelerated API [mem0/llms/groq.py:18]().
- **JSON Mode**: Includes a `_supports_json_mode` check to skip `response_format` for compound agentic systems (e.g., `groq/compound`) that do not support it [mem0/llms/groq.py:28-44]().

**Sources:** [mem0/llms/groq.py:18-26](), [mem0/llms/groq.py:102-113]()

## Supported Providers List

| Provider | Class | Default Model | Base URL / Client |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `OpenAILLM` | `gpt-5-mini` | `https://api.openai.com/v1` [mem0/llms/openai.py:51]() |
| **Anthropic** | `AnthropicLLM` | `claude-sonnet-4-6` | `anthropic.Anthropic` [mem0/llms/anthropic.py:38-45]() |
| **AWS Bedrock** | `AWSBedrockLLM` | *Config Dependent* | `boto3.client("bedrock-runtime")` [mem0/llms/aws_bedrock.py:89]() |
| **Ollama** | `OllamaLLM` | `llama3.1:70b` | Local Host [mem0/llms/ollama.py:41]() |
| **Groq** | `GroqLLM` | `llama-3.3-70b-versatile` | `groq.Groq` [mem0/llms/groq.py:23]() |
| **Gemini** | `GeminiLLM` | `gemini-2.0-flash` | `google.genai.Client` [mem0/llms/gemini.py:37]() |
| **Azure OpenAI** | `AzureOpenAILLM` | `gpt-5-mini` | Azure Endpoint [mem0/llms/azure_openai.py:63]() |
| **xAI** | `XAILLM` | `grok-2-1212` | `https://api.x.ai/v1` |
| **Together AI** | `TogetherLLM` | `MiniMaxAI/MiniMax-M3` | `Together` client |
| **vLLM** | `VllmLLM` | `Qwen/Qwen2.5-32B-Instruct` | Custom [mem0/llms/vllm.py:37]() |
| **DeepSeek** | `DeepSeekLLM` | `deepseek-chat` | `deepseek.DeepSeek` |
| **LiteLLM** | `LiteLLM` | `gpt-5-mini` | `litellm.completion` |

**Sources:** [mem0/llms/openai.py:51](), [mem0/llms/anthropic.py:38-45](), [mem0/llms/aws_bedrock.py:89](), [mem0/llms/ollama.py:41](), [mem0/llms/groq.py:23](), [mem0/llms/gemini.py:37](), [mem0/llms/azure_openai.py:63](), [mem0/llms/vllm.py:37]()

## Response Callbacks
The OpenAI provider (and others using its implementation pattern) supports a `response_callback` [mem0/llms/openai.py:143](). This allows developers to hook into the generation process to capture raw responses, token usage, or latency metrics [mem0/llms/openai.py:145](). The callback is designed to log errors gracefully without propagating them, ensuring the main generation flow is not interrupted [mem0/llms/openai.py:146-149]().

**Sources:** [mem0/llms/openai.py:143-150](), [tests/llms/test_openai.py:111-133]()

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/embedders/config.mdx](docs/components/embedders/config.mdx)
- [docs/components/embedders/models/lmstudio.mdx](docs/components/embedders/models/lmstudio.mdx)
- [docs/components/embedders/overview.mdx](docs/components/embedders/overview.mdx)
- [docs/components/llms/config.mdx](docs/components/llms/config.mdx)
- [docs/components/llms/overview.mdx](docs/components/llms/overview.mdx)
- [docs/components/vectordbs/config.mdx](docs/components/vectordbs/config.mdx)
- [mem0/configs/llms/azure.py](mem0/configs/llms/azure.py)
- [mem0/configs/llms/base.py](mem0/configs/llms/base.py)
- [mem0/configs/llms/openai.py](mem0/configs/llms/openai.py)
- [mem0/embeddings/configs.py](mem0/embeddings/configs.py)
- [mem0/llms/azure_openai.py](mem0/llms/azure_openai.py)
- [mem0/llms/azure_openai_structured.py](mem0/llms/azure_openai_structured.py)
- [mem0/llms/base.py](mem0/llms/base.py)
- [mem0/llms/configs.py](mem0/llms/configs.py)
- [mem0/llms/openai.py](mem0/llms/openai.py)
- [tests/llms/test_azure_openai.py](tests/llms/test_azure_openai.py)
- [tests/llms/test_azure_openai_structured.py](tests/llms/test_azure_openai_structured.py)
- [tests/llms/test_openai.py](tests/llms/test_openai.py)

</details>



This document covers the LLM configuration system in Mem0, detailing `BaseLlmConfig`, `LlmConfig`, provider-specific parameters, tool calling, and structured output handling. It focuses on how to configure and customize Large Language Model providers for use within the Mem0 memory pipeline.

## Configuration Architecture

The LLM configuration system in Mem0 follows a hierarchical structure with a base configuration class that defines common parameters, while provider-specific implementations extend this for specialized settings.

### Configuration Class Hierarchy

The following class diagram illustrates the relationship between the configuration classes and LLM implementations in code entity space:

```mermaid
classDiagram
    class BaseLllmConfig["mem0.configs.llms.base.BaseLlmConfig"] {
        +model: str
        +temperature: float
        +api_key: str
        +max_tokens: int
        +top_p: float
        +top_k: int
        +enable_vision: bool
        +vision_details: str
        +reasoning_effort: str
        +http_client_proxies: Union[Dict, str]
        +is_reasoning_model: Optional[bool]
        +__init__()
    }
    
    class OpenAIConfig["mem0.configs.llms.openai.OpenAIConfig"] {
        +openai_base_url: str
        +models: List[str]
        +route: str
        +openrouter_base_url: str
        +site_url: str
        +app_name: str
        +store: bool
        +response_callback: Callable
        +__init__()
    }
    
    class LlmConfig["mem0.llms.configs.LlmConfig"] {
        +provider: str
        +config: dict
        +validate_config()
    }
    
    class LLMBase["mem0.llms.base.LLMBase"] {
        <<abstract>>
        +config: BaseLlmConfig
        +generate_response()
        #_get_supported_params()
        #_is_reasoning_model()
    }
    
    class OpenAILLM["mem0.llms.openai.OpenAILLM"] {
        +client: OpenAI
        +generate_response()
        #_parse_response()
    }

    class OpenAIStructuredLLM["mem0.llms.openai_structured.OpenAIStructuredLLM"] {
        +client: OpenAI
        +generate_response()
    }
    
    BaseLllmConfig <|-- OpenAIConfig
    LLMBase <|-- OpenAILLM
    LLMBase <|-- OpenAIStructuredLLM
    LlmConfig ..> LLMBase : "configures"
    OpenAILLM ..> OpenAIConfig : "uses"
```

Sources: [mem0/configs/llms/base.py:7-78](), [mem0/llms/configs.py:6-35](), [mem0/llms/base.py:7-170](), [mem0/llms/openai.py:14-150]()

## Base LLM Configuration Parameters

The `BaseLlmConfig` class provides common parameters that apply across all LLM providers. These parameters control fundamental aspects of model behavior and connection settings.

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `None` | Model identifier (e.g., "gpt-5-mini", "claude-3-5-sonnet-20240620") |
| `temperature` | `float` | `0.1` | Controls randomness (0.0-2.0) |
| `api_key` | `str` | `None` | API key for the provider |
| `max_tokens` | `int` | `2000` | Maximum tokens to generate (1-4096) |
| `top_p` | `float` | `0.1` | Nucleus sampling parameter (0.0-1.0) |
| `top_k` | `int` | `1` | Top-k sampling parameter (1-40) |
| `enable_vision` | `bool` | `False` | Enable vision capabilities |
| `vision_details` | `str` | `"auto"` | Vision processing level ("low", "high", "auto") |
| `reasoning_effort` | `str` | `None` | Effort level for reasoning models ("low", "medium", "high") |
| `http_client_proxies` | `dict/str` | `None` | Proxy settings for the internal `httpx.Client` |
| `is_reasoning_model` | `bool` | `None` | Explicit override for reasoning-model detection |

The `BaseLlmConfig` initializes an `httpx.Client` via `build_http_client` if `http_client_proxies` are provided [mem0/configs/llms/base.py:77-78]().

Sources: [mem0/configs/llms/base.py:16-78]()

## Provider Configuration System

The `LlmConfig` class validates and manages provider-specific configurations using Pydantic [mem0/llms/configs.py:6-35]().

### Configuration Structure

```mermaid
graph TD
    ConfigModel["mem0.llms.configs.LlmConfig"] --> ProviderField["provider: str"]
    ConfigModel --> ConfigNested["config: dict"]
    
    ProviderField --> Validation["validate_config()"]
    
    Validation --> SupportedProviders["Supported Providers"]
    
    SupportedProviders --> OpenAI["openai"]
    SupportedProviders --> Ollama["ollama"] 
    SupportedProviders --> Anthropic["anthropic"]
    SupportedProviders --> Groq["groq"]
    SupportedProviders --> AWSBedrock["aws_bedrock"]
    SupportedProviders --> LiteLLM["litellm"]
    SupportedProviders --> AzureOpenAI["azure_openai"]
    SupportedProviders --> Gemini["gemini"]
    SupportedProviders --> DeepSeek["deepseek"]
    SupportedProviders --> XAI["xai"]
    SupportedProviders --> Sarvam["sarvam"]
    SupportedProviders --> LMStudio["lmstudio"]
    SupportedProviders --> VLLM["vllm"]
    SupportedProviders --> Langchain["langchain"]
    SupportedProviders --> OpenAIStructured["openai_structured"]
    SupportedProviders --> AzureOpenAIStructured["azure_openai_structured"]
    SupportedProviders --> MiniMax["minimax"]
    SupportedProviders --> Together["together"]
```

Sources: [mem0/llms/configs.py:6-35]()

## Provider-Specific Configuration Parameters

### OpenAI and OpenRouter Configuration

The `OpenAIConfig` class extends `BaseLlmConfig` with specialized parameters for OpenAI, OpenRouter, and monitoring.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `openai_base_url` | `str` | `None` | Custom OpenAI API base URL |
| `models` | `List[str]` | `None` | List of models for OpenRouter routing |
| `route` | `str` | `"fallback"` | OpenRouter routing strategy |
| `openrouter_base_url` | `str` | `None` | OpenRouter API base URL |
| `site_url` | `str` | `None` | Site URL for OpenRouter headers |
| `app_name` | `str` | `None` | Application name for OpenRouter headers |
| `store` | `bool` | `None` | Whether to store conversation on OpenAI's server (Opt-in) |
| `response_callback` | `Callable` | `None` | Function to monitor LLM responses |

The `store` parameter is explicitly handled to avoid leaking unknown fields into OpenAI-compatible backends like Gemini or Groq [mem0/llms/openai.py:133-134]().

Sources: [mem0/llms/openai.py:130-135]()

## Tool Calling and Response Handling

Mem0 implements a standardized way to handle LLM responses, especially when tool calling (function calling) is involved.

### Response Data Flow

The following sequence diagram maps runtime execution from natural language requests to code methods (`generate_response`, `_parse_response`):

```mermaid
sequenceDiagram
    participant LLMClient as "OpenAILLM.generate_response()"
    participant ProviderAPI as "OpenAI API Client"
    participant Parser as "OpenAILLM._parse_response()"
    participant Callback as "response_callback"

    LLMClient->>ProviderAPI: chat.completions.create(messages, tools, tool_choice)
    ProviderAPI-->>LLMClient: Raw API Response
    LLMClient->>Parser: _parse_response(response, tools)
    alt tools provided
        Parser->>Parser: Extract content & tool_calls
        Parser->>Parser: json.loads(extract_json(tool_call.function.arguments))
    else no tools
        Parser->>Parser: Extract content string
    end
    Parser-->>LLMClient: Processed Response
    alt response_callback configured
        LLMClient->>Callback: Invoke (self, response, params)
    end
    LLMClient-->>LLMClient: Return processed response
```

Sources: [mem0/llms/openai.py:55-150]()

### Tool Call Parsing
In `OpenAILLM._parse_response`, if tools are present, the response is structured into a dictionary containing `content` and a list of `tool_calls`. Each tool call includes the function `name` and parsed `arguments` using `extract_json` [mem0/llms/openai.py:66-81](). 

Sources: [mem0/llms/openai.py:66-81]()

### Structured vs Unstructured Outputs
Mem0 supports two distinct OpenAI LLM formats:
1. **Unstructured (Standard)**: Uses `OpenAILLM` for free-form text, guided by the `response_format` parameter [docs/components/llms/overview.mdx:54-63]().
2. **Structured**: Uses `OpenAIStructuredLLM` which leverages structured JSON schemas to return precise objects [docs/components/llms/overview.mdx:45-52]().

Sources: [docs/components/llms/overview.mdx:43-64]()

### Reasoning Models Support
The `LLMBase` class includes logic to filter parameters for reasoning models (e.g., o1, o3, gpt-5). These models often do not support parameters like `temperature` or `top_p` [mem0/llms/base.py:43-80]().

- **_is_reasoning_model**: Detects models by name prefix or explicit `is_reasoning_model` config [mem0/llms/base.py:43-80]().
- **_uses_max_completion_tokens**: Checks if the model belongs to families that require `max_completion_tokens` instead of `max_tokens` [mem0/llms/base.py:82-99]().
- **_get_supported_params**: Filters out common parameters for reasoning models, keeping only supported fields [mem0/llms/base.py:101-131]().

Sources: [mem0/llms/openai.py:55-83](), [mem0/llms/base.py:43-134](), [mem0/llms/openai.py:141-150](), [mem0/llms/openai_structured.py:21-49]()

## Configuration Validation and Precedence

### Value Precedence Rules
Config values are resolved in the following order:
1. **Explicit values**: Set in the `config` dictionary passed to the constructor [docs/components/llms/config.mdx:30]().
2. **Environment variables**: e.g., `OPENAI_API_KEY` or `OPENAI_BASE_URL` [docs/components/llms/config.mdx:31]().
3. **Defaults**: Defined within the specific LLM implementation (e.g., `OpenAILLM` defaults to `gpt-5-mini` if no model is provided) [mem0/llms/openai.py:39-40]().

Sources: [docs/components/llms/config.mdx:28-36](), [mem0/llms/openai.py:39-40]()

### Implementation Example: OpenAI
The `OpenAILLM` class handles complex initialization logic, checking for OpenRouter specific keys before falling back to standard OpenAI variables [mem0/llms/openai.py:42-53]().

```python
# From mem0/llms/openai.py:42-53
if os.environ.get("OPENROUTER_API_KEY"):  # Use OpenRouter
    self.client = OpenAI(
        api_key=os.environ.get("OPENROUTER_API_KEY"),
        base_url=self.config.openrouter_base_url
        or os.getenv("OPENROUTER_API_BASE")
        or "https://openrouter.ai/api/v1",
    )
else:
    api_key = self.config.api_key or os.getenv("OPENAI_API_KEY")
    base_url = self.config.openai_base_url or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"

    self.client = OpenAI(api_key=api_key, base_url=base_url)
```

Sources: [docs/components/llms/config.mdx:26-34](), [mem0/llms/openai.py:15-53](), [mem0/configs/llms/base.py:16-78]()

---

# Page: Embedding Providers

# Embedding Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/embedders/models/huggingface.mdx](docs/components/embedders/models/huggingface.mdx)
- [docs/components/embedders/models/vertexai.mdx](docs/components/embedders/models/vertexai.mdx)
- [mem0-ts/src/oss/src/embeddings/azure.ts](mem0-ts/src/oss/src/embeddings/azure.ts)
- [mem0-ts/src/oss/src/embeddings/base.ts](mem0-ts/src/oss/src/embeddings/base.ts)
- [mem0-ts/src/oss/src/embeddings/google.ts](mem0-ts/src/oss/src/embeddings/google.ts)
- [mem0-ts/src/oss/src/embeddings/huggingface.ts](mem0-ts/src/oss/src/embeddings/huggingface.ts)
- [mem0-ts/src/oss/src/embeddings/openai.ts](mem0-ts/src/oss/src/embeddings/openai.ts)
- [mem0-ts/src/oss/src/embeddings/together.ts](mem0-ts/src/oss/src/embeddings/together.ts)
- [mem0-ts/src/oss/src/embeddings/vertexai.ts](mem0-ts/src/oss/src/embeddings/vertexai.ts)
- [mem0-ts/src/oss/src/vector_stores/azure_ai_search.ts](mem0-ts/src/oss/src/vector_stores/azure_ai_search.ts)
- [mem0-ts/src/oss/src/vector_stores/vectorize.ts](mem0-ts/src/oss/src/vector_stores/vectorize.ts)
- [mem0-ts/src/oss/tests/azure-embedder.test.ts](mem0-ts/src/oss/tests/azure-embedder.test.ts)
- [mem0-ts/src/oss/tests/google-embedder.test.ts](mem0-ts/src/oss/tests/google-embedder.test.ts)
- [mem0-ts/src/oss/tests/huggingface-embedder.test.ts](mem0-ts/src/oss/tests/huggingface-embedder.test.ts)
- [mem0-ts/src/oss/tests/memory.embedding-action.test.ts](mem0-ts/src/oss/tests/memory.embedding-action.test.ts)
- [mem0-ts/src/oss/tests/openai-embedder.test.ts](mem0-ts/src/oss/tests/openai-embedder.test.ts)
- [mem0-ts/src/oss/tests/together-embedder.test.ts](mem0-ts/src/oss/tests/together-embedder.test.ts)
- [mem0/configs/embeddings/base.py](mem0/configs/embeddings/base.py)
- [mem0/embeddings/aws_bedrock.py](mem0/embeddings/aws_bedrock.py)
- [mem0/embeddings/azure_openai.py](mem0/embeddings/azure_openai.py)
- [mem0/embeddings/base.py](mem0/embeddings/base.py)
- [mem0/embeddings/huggingface.py](mem0/embeddings/huggingface.py)
- [mem0/embeddings/ollama.py](mem0/embeddings/ollama.py)
- [mem0/embeddings/openai.py](mem0/embeddings/openai.py)
- [mem0/embeddings/together.py](mem0/embeddings/together.py)
- [mem0/embeddings/vertexai.py](mem0/embeddings/vertexai.py)
- [mem0/memory/utils.py](mem0/memory/utils.py)
- [tests/embeddings/test_aws_bedrock_embeddings.py](tests/embeddings/test_aws_bedrock_embeddings.py)
- [tests/embeddings/test_azure_openai_embeddings.py](tests/embeddings/test_azure_openai_embeddings.py)
- [tests/embeddings/test_gemini_embeddings.py](tests/embeddings/test_gemini_embeddings.py)
- [tests/embeddings/test_huggingface_embeddings.py](tests/embeddings/test_huggingface_embeddings.py)
- [tests/embeddings/test_langchain_embeddings.py](tests/embeddings/test_langchain_embeddings.py)
- [tests/embeddings/test_ollama_embeddings.py](tests/embeddings/test_ollama_embeddings.py)
- [tests/embeddings/test_openai_embeddings.py](tests/embeddings/test_openai_embeddings.py)
- [tests/embeddings/test_together_embeddings.py](tests/embeddings/test_together_embeddings.py)
- [tests/embeddings/test_vertexai_embeddings.py](tests/embeddings/test_vertexai_embeddings.py)
- [tests/memory/test_memory_utils.py](tests/memory/test_memory_utils.py)

</details>



This page documents the embedding providers supported by Mem0, their architecture, configuration patterns, and integration into the core memory pipeline. Embedding providers convert text chunks into high-dimensional vector representations, enabling semantic search and vector-based retrieval across multiple storage backends.

---

## 1. Architecture Overview

Mem0's embedding subsystem uses a factory pattern to dynamically instantiate and manage multiple embedding providers through a common uniform interface `[mem0/embeddings/base.py:8-32]()`, `[mem0/configs/embeddings/base.py:9-111]()`. All concrete embedders inherit from `EmbeddingBase` and implement `embed()` and `embed_batch()` methods.

### Base Classes and Factory Architecture

The diagram below maps natural language requests and configuration inputs to the underlying code entities and factory pattern responsible for instantiation.

```mermaid
graph TB
    subgraph "Natural Language & Configuration Space"
        NL["User Input / Memory Add-Search"]
        Config["MemoryConfig / embedder provider string"]
    end

    subgraph "Factory Layer"
        Factory["EmbedderFactory"]
    end
    
    subgraph "Base Abstractions"
        EmbeddingBase["EmbeddingBase"]
        BaseEmbedderConfig["BaseEmbedderConfig"]
    end
    
    subgraph "Provider Implementations"
        OpenAIEmbedding["OpenAIEmbedding"]
        AzureOpenAIEmbedding["AzureOpenAIEmbedding"]
        HuggingFaceEmbedding["HuggingFaceEmbedding"]
        OllamaEmbedding["OllamaEmbedding"]
        GoogleGenAIEmbedding["GoogleGenAIEmbedding"]
        VertexAIEmbedding["VertexAIEmbedding"]
        TogetherEmbedding["TogetherEmbedding"]
        AWSBedrockEmbedding["AWSBedrockEmbedding"]
    end
    
    NL --> EmbeddingBase
    Config --> Factory
    Factory -->|"create(provider_name, config)"| EmbeddingBase
    BaseEmbedderConfig -->|"configures"| EmbeddingBase
    
    EmbeddingBase <|-- OpenAIEmbedding
    EmbeddingBase <|-- AzureOpenAIEmbedding
    EmbeddingBase <|-- HuggingFaceEmbedding
    EmbeddingBase <|-- OllamaEmbedding
    EmbeddingBase <|-- GoogleGenAIEmbedding
    EmbeddingBase <|-- VertexAIEmbedding
    EmbeddingBase <|-- TogetherEmbedding
    EmbeddingBase <|-- AWSBedrockEmbedding
```

Sources: `[mem0/embeddings/base.py:8-32]()`, `[mem0/configs/embeddings/base.py:9-111]`, `[mem0/embeddings/openai.py:11-12]()`, `[mem0/embeddings/huggingface.py:15-16]()`, `[mem0/embeddings/azure_openai.py:13-14]()`

### EmbeddingBase Abstract Interface

The `EmbeddingBase` class specifies the contract for all embedder backends. The `embed()` method accepts an optional `memory_action` parameter (`"add"`, `"search"`, or `"update"`), allowing providers to optimize embedding requests depending on the memory lifecycle stage.

Sources: `[mem0/embeddings/base.py:8-32]()`

---

## 2. Supported Embedding Providers

Mem0 supports a wide range of cloud-managed, local, and specialized embedding providers across both Python and TypeScript runtimes.

### Cloud-Based Providers

#### OpenAI
- **Default Model:** `text-embedding-3-small` `[mem0/embeddings/openai.py:15]()`.
- **Default Dimensions:** `1536` `[mem0/embeddings/openai.py:19]()`.
- **Key Features:** Supports Matryoshka dimensionality reduction. Dimensions are sent to the OpenAI API only when explicitly specified in configuration (`embedding_dims`), preserving compatibility with non-Matryoshka OpenAI-compatible backends like vLLM or Voyage `[mem0/embeddings/openai.py:16-18]()`.
- **Batching:** Automatically chunks requests into batches of up to 100 items to respect API limits `[mem0/embeddings/openai.py:62-66]()`.
- **Proxy Compatibility:** Forces `encoding_format="float"` to prevent base64 decoding errors with custom proxies `[mem0/embeddings/openai.py:51]()`.
- **TypeScript Support:** Implemented via `OpenAIEmbedder` in `[mem0-ts/src/oss/src/embeddings/openai.ts:5-57]()`.

Sources: `[mem0/embeddings/openai.py:11-81]()`, `[mem0-ts/src/oss/src/embeddings/openai.ts:5-57]()`, `[tests/embeddings/test_openai_embeddings.py:112-126]()`

#### Azure OpenAI
- **Client:** Wraps `openai.AzureOpenAI` `[mem0/embeddings/azure_openai.py:5]()`.
- **Authentication:** Supports both static API keys and token-based authentication via `DefaultAzureCredential` `[mem0/embeddings/azure_openai.py:24-33]()`.
- **Batching:** Implements batching with a maximum batch size of 100 `[mem0/embeddings/azure_openai.py:62-65]()`.

Sources: `[mem0/embeddings/azure_openai.py:13-77]()`

#### Google AI (Gemini)
- **Model:** Defaults to `models/gemini-embedding-001` `[mem0/embeddings/gemini.py:15]()` (inferred from implementation structure).
- **Dimensionality:** Defaults to 768 or the value provided in `output_dimensionality` `[mem0/embeddings/gemini.py:16]()`.
- **Integration:** Utilizes the `google.genai` SDK and `EmbedContentConfig` `[mem0/embeddings/gemini.py:20-37]()`.

Sources: `[mem0/embeddings/gemini.py:11-56]()`, `[mem0/configs/embeddings/base.py:101-102]()`

#### Vertex AI
- **Configuration:** Accepts `vertex_credentials_json` paths for GCP service account authorization `[mem0/configs/embeddings/base.py:65]()`.
- **Task Types:** Supports distinct task types (`memory_add_embedding_type`, `memory_search_embedding_type`, `memory_update_embedding_type`) for asymmetric embedding optimization `[mem0/configs/embeddings/base.py:97-99]()`.

Sources: `[mem0/configs/embeddings/base.py:65-99]()`

#### Together AI
- **Integration:** Provides OpenAI-compatible endpoint integration for open-weights embedding models hosted on Together AI.

Sources: `[mem0/embeddings/together.py:1-40]()`

#### AWS Bedrock
- **Default Model:** `amazon.titan-embed-text-v1` `[mem0/embeddings/aws_bedrock.py:25]()`.
- **Region Handling:** Defaults to `us-west-2` if unset `[mem0/embeddings/aws_bedrock.py:110]()`.
- **Normalization:** Includes a `_normalize_vector` utility for unit-vector normalization `[mem0/embeddings/aws_bedrock.py:54-58]()`.

Sources: `[mem0/embeddings/aws_bedrock.py:16-110]`, `[mem0/configs/embeddings/base.py:108-111]()`

### Local and Self-Hosted Providers

#### Ollama
- **Default Model:** `nomic-embed-text` `[mem0/embeddings/ollama.py:16]()`.
- **Default Dimensions:** `512` `[mem0/embeddings/ollama.py:17]()`.
- **Automatic Model Management:** Verifies local model availability via `client.list()` and automatically pulls missing models using `client.pull()` `[mem0/embeddings/ollama.py:30-37]()`.

Sources: `[mem0/embeddings/ollama.py:12-63]()`

#### Hugging Face & Text Embeddings Inference (TEI)
- **Dual Mode:** Supports local `SentenceTransformer` execution (Python-only) or remote TEI / OpenAI-compatible endpoints via `huggingface_base_url` `[mem0/embeddings/huggingface.py:19-27]()`.
- **Local Mode:** Automatically computes embedding dimensions using `model.get_sentence_embedding_dimension()` `[mem0/embeddings/huggingface.py:29]()`.
- **TEI Mode:** Uses an OpenAI-compatible client pointed at local or managed inference containers `[mem0/embeddings/huggingface.py:20-22]()`.

Sources: `[mem0/embeddings/huggingface.py:15-68]()`, `[docs/components/embedders/models/huggingface.mdx:1-110]()`

#### FastEmbed
- **Integration:** Lightweight, high-performance local embedding generation optimized for CPU inference via Qdrant's FastEmbed library.

Sources: `[mem0/configs/embeddings/base.py:1-43]()`

#### LM Studio
- **Default Base URL:** `http://localhost:1234/v1` `[mem0/configs/embeddings/base.py:37]()`.
- **Usage:** Connects to local LM Studio instances running OpenAI-compatible embedding servers.

Sources: `[mem0/configs/embeddings/base.py:36-37]`, `[mem0/configs/embeddings/base.py:104-105]()`

#### Langchain
- **Integration:** Bridges LangChain embedding wrappers into Mem0's provider architecture.

Sources: `[mem0/configs/embeddings/base.py:1-43]()`

---

## 3. Implementation Details & Data Flows

### Data Flow: Text to Vector Space

The sequence diagram below illustrates how text requests flow from `Memory` operations through `OpenAIEmbedding` to the underlying client library.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Mem as "Memory / AsyncMemory"
    participant Provider as "OpenAIEmbedding"
    participant Client as "openai.OpenAI"

    User->>Mem: add("User preferences include sci-fi")
    Mem->>Provider: embed("User preferences include sci-fi", memory_action="add")
    Note over Provider: mem0/embeddings/openai.py
    Provider->>Provider: text.replace("\n", " ")
    Provider->>Client: client.embeddings.create(input=[text], model=config.model, encoding_format="float")
    Client-->>Provider: response.data[0].embedding
    Provider-->>Mem: List[float] (Vector)
```

Sources: `[mem0/embeddings/openai.py:37-55]()`, `[mem0/embeddings/base.py:21-32]()`

### Local Model Management Flow (Ollama)

```mermaid
graph TD
    subgraph "Ollama Model Verification Code"
        Init["OllamaEmbedding.__init__"]
        Ensure["_ensure_model_exists()"]
        List["client.list()"]
        Check{"Model exists locally?"}
        Pull["client.pull(model)"]
        Ready["Ready for embed() / embed_batch()"]
        
        Init --> Ensure
        Ensure --> List
        List --> Check
        Check -->|No| Pull
        Check -->|Yes| Ready
        Pull --> Ready
    end
```

Sources: `[mem0/embeddings/ollama.py:13-37]()`

### Configuration Reference Matrix

Configuration settings are managed through subclasses of `BaseEmbedderConfig` in `[mem0/configs/embeddings/base.py:9-111]()`.

| Parameter | Description | Supported Providers |
|-----------|-------------|---------------------|
| `model` | Embedding model identifier | All |
| `api_key` | Authentication key / token | Cloud providers |
| `embedding_dims` | Target vector dimension size | OpenAI, Vertex, Gemini, Hugging Face, Bedrock |
| `ollama_base_url` | Base URL for Ollama server | Ollama |
| `huggingface_base_url` | TEI or OpenAI-compatible endpoint URL | Hugging Face |
| `openai_base_url` | Base URL for OpenAI-compatible APIs | OpenAI, LM Studio, Together |
| `lmstudio_base_url` | Base URL for LM Studio local server | LM Studio |
| `vertex_credentials_json` | Path to GCP JSON credentials | Vertex AI |
| `azure_kwargs` | Azure deployment, endpoint, and API version | Azure OpenAI |
| `aws_access_key_id` / `aws_region` | AWS credentials and region | AWS Bedrock |
| `output_dimensionality` | Dimensionality reduction parameter | Gemini |

Sources: `[mem0/configs/embeddings/base.py:9-111]()`, `[mem0/embeddings/openai.py:15-27]()`, `[mem0/embeddings/azure_openai.py:17-21]()`, `[mem0/embeddings/aws_bedrock.py:28-45]()`

---

# Page: Embeddings Configuration

# Embeddings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/embedders/config.mdx](docs/components/embedders/config.mdx)
- [docs/components/embedders/models/lmstudio.mdx](docs/components/embedders/models/lmstudio.mdx)
- [docs/components/embedders/overview.mdx](docs/components/embedders/overview.mdx)
- [docs/components/llms/config.mdx](docs/components/llms/config.mdx)
- [docs/components/llms/overview.mdx](docs/components/llms/overview.mdx)
- [docs/components/vectordbs/config.mdx](docs/components/vectordbs/config.mdx)
- [mem0/configs/embeddings/base.py](mem0/configs/embeddings/base.py)
- [mem0/embeddings/aws_bedrock.py](mem0/embeddings/aws_bedrock.py)
- [mem0/embeddings/azure_openai.py](mem0/embeddings/azure_openai.py)
- [mem0/embeddings/base.py](mem0/embeddings/base.py)
- [mem0/embeddings/configs.py](mem0/embeddings/configs.py)
- [mem0/embeddings/openai.py](mem0/embeddings/openai.py)
- [mem0/llms/configs.py](mem0/llms/configs.py)
- [tests/embeddings/test_aws_bedrock_embeddings.py](tests/embeddings/test_aws_bedrock_embeddings.py)
- [tests/embeddings/test_azure_openai_embeddings.py](tests/embeddings/test_azure_openai_embeddings.py)
- [tests/embeddings/test_openai_embeddings.py](tests/embeddings/test_openai_embeddings.py)

</details>



This page provides full technical documentation for embedding model configurations in Mem0, detailing `BaseEmbedderConfig`, `EmbedderConfig`, vector dimensions, task-specific embedding types, and implementation details across providers.

---

## 1. Overview and Configuration Architecture

Mem0 supports a pluggable embedding provider ecosystem managed through configuration classes that validate provider names, connection parameters, model selectors, and dimensional constraints.

Configuration is handled at two levels:
1. **`EmbedderConfig`**: A high-level validation model [mem0/embeddings/configs.py:6-12]() that checks provider names against allowed backends (`openai`, `ollama`, `azure_openai`, `aws_bedrock`, `huggingface`, etc.) [mem0/embeddings/configs.py:16-28]().
2. **`BaseEmbedderConfig`**: A detailed parameter class [mem0/configs/embeddings/base.py:9-43]() that sets model-specific attributes, API keys, endpoints, and task-specific flags.

### Diagram: Natural Language Space to Code Entity Space (Configuration & Factory)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Config Dict<br/>provider: 'openai'"]
    end

    subgraph "Code Entity Space"
        B["EmbedderConfig<br/>mem0/embeddings/configs.py:6"] --> C["BaseEmbedderConfig<br/>mem0/configs/embeddings/base.py:9"]
        C --> D["EmbedderFactory"]
        D --> E["OpenAIEmbedding<br/>mem0/embeddings/openai.py:11"]
        D --> F["AWSBedrockEmbedding<br/>mem0/embeddings/aws_bedrock.py:16"]
    end

    A --> B
```
Sources: [mem0/embeddings/configs.py:6-12](), [mem0/configs/embeddings/base.py:9-43](), [mem0/embeddings/openai.py:11-36](), [mem0/embeddings/aws_bedrock.py:16-52]()

---

## 2. Configuration Classes

### BaseEmbedderConfig Parameters

The `BaseEmbedderConfig` class [mem0/configs/embeddings/base.py:9-43]() defines all supported configuration attributes across embedding providers:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Optional[str]` | `None` | Embedding model identifier |
| `api_key` | `Optional[str]` | `None` | Authentication API key |
| `embedding_dims` | `Optional[int]` | `None` | Target vector dimensionality |
| `openai_base_url` | `Optional[str]` | `None` | OpenAI-compatible API base URL |
| `ollama_base_url` | `Optional[str]` | `None` | Ollama API base URL |
| `lmstudio_base_url` | `Optional[str]` | `"http://localhost:1234/v1"` | LM Studio base URL [mem0/configs/embeddings/base.py:37]() |
| `model_kwargs` | `Optional[dict]` | `{}` | Additional kwargs for HuggingFace models |
| `azure_kwargs` | `Optional[AzureConfig]` | `{}` | Azure OpenAI connection parameters |
| `vertex_credentials_json` | `Optional[str]` | `None` | Path to Vertex AI credentials file |
| `memory_add_embedding_type` | `Optional[str]` | `None` | Task type for memory addition [mem0/configs/embeddings/base.py:31]() |
| `memory_update_embedding_type` | `Optional[str]` | `None` | Task type for memory updates [mem0/configs/embeddings/base.py:32]() |
| `memory_search_embedding_type` | `Optional[str]` | `None` | Task type for memory search [mem0/configs/embeddings/base.py:33]() |
| `aws_access_key_id` | `Optional[str]` | `None` | AWS credentials for Bedrock [mem0/configs/embeddings/base.py:39]() |
| `aws_region` | `Optional[str]` | `"us-west-2"` | AWS region for Bedrock [mem0/configs/embeddings/base.py:42-111]() |

Sources: [mem0/configs/embeddings/base.py:14-43]()

### EmbedderConfig Validation

The `EmbedderConfig` Pydantic model validates the provider selection and ensures that unsupported backends trigger a `ValueError` [mem0/embeddings/configs.py:6-31]().

```python
class EmbedderConfig(BaseModel):
    provider: str = Field(description="Provider of the embedding model", default="openai")
    config: Optional[dict] = Field(description="Configuration for the specific embedding model", default={})
```
Sources: [mem0/embeddings/configs.py:6-12]()

---

## 3. Embedding Dimensions and Truncation

Mem0 handles vector dimensions dynamically depending on the provider capabilities. For models supporting Matryoshka representation learning (such as OpenAI's `text-embedding-3-*` series or Amazon Titan Text V2), the `embedding_dims` parameter allows output dimensionality truncation [tests/embeddings/test_openai_embeddings.py:112-124]().

### Diagram: Dimension and API Parameter Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["User Request with embedding_dims=256"]
    end

    subgraph "Code Entity Space"
        Cfg["BaseEmbedderConfig<br/>mem0/configs/embeddings/base.py:18"] --> Clnt["OpenAIEmbedding.embed<br/>mem0/embeddings/openai.py:37"]
        Clnt --> Chk{"self._pass_dimensions_to_api<br/>mem0/embeddings/openai.py:18"}
        Chk -->|Yes| ApiKwargs["client.embeddings.create<br/>dimensions=256<br/>mem0/embeddings/openai.py:53"]
        Chk -->|No| StdKwargs["client.embeddings.create<br/>standard dimensions<br/>mem0/embeddings/openai.py:55"]
    end

    Req --> Cfg
```
Sources: [mem0/configs/embeddings/base.py:18](), [mem0/embeddings/openai.py:18-19](), [mem0/embeddings/openai.py:37-55](), [tests/embeddings/test_openai_embeddings.py:112-124]()

- **Guarded Dimension Passing**: Non-Matryoshka or OpenAI-compatible backends (such as vLLM or standard proxy endpoints) may reject unexpected parameters. `OpenAIEmbedding` checks `self._pass_dimensions_to_api` before including `dimensions` in the API payload [mem0/embeddings/openai.py:16-19, 53-54]().
- **AWS Bedrock Dimensions**: Similarly, Amazon Titan Text Embeddings V2 accepts an optional dimension argument which is conditionally appended if `embedding_dims` is specified [mem0/embeddings/aws_bedrock.py:73-77]().

Sources: [mem0/embeddings/openai.py:16-19](), [mem0/embeddings/aws_bedrock.py:73-77]()

---

## 4. Task-Specific Embeddings

Certain providers require distinct task types or embedding spaces depending on whether text is being indexed (`add`), modified (`update`), or queried (`search`). 

Mem0 supports task-specific configuration via:
- `memory_add_embedding_type` [mem0/configs/embeddings/base.py:31]()
- `memory_update_embedding_type` [mem0/configs/embeddings/base.py:32]()
- `memory_search_embedding_type` [mem0/configs/embeddings/base.py:33]()

Providers consume these settings through the `memory_action` parameter passed to the `embed()` and `embed_batch()` methods [mem0/embeddings/openai.py:37, 57](). For instance, AWS Bedrock's integration with Cohere models formats `input_type` as `search_document` or `search_query` depending on the operation [mem0/embeddings/aws_bedrock.py:67-69]().

Sources: [mem0/configs/embeddings/base.py:31-33](), [mem0/embeddings/openai.py:37-57](), [mem0/embeddings/aws_bedrock.py:67-69]()

---

## 5. Batching and Robustness

Embedding implementations incorporate batching to stay within upstream API rate limits and token windows:
- **OpenAI Batching**: Automatically chunks inputs into batches of up to 100 texts per request, sorting and verifying index alignment before returning the aggregated result list [mem0/embeddings/openai.py:57-81]().
- **Encoding Format**: `encoding_format="float"` is explicitly passed to prevent base64 decoding errors with OpenAI-compatible proxies (such as OpenRouter, LiteLLM, or vLLM) [mem0/embeddings/openai.py:51](), [tests/embeddings/test_openai_embeddings.py:93-110]().

Sources: [mem0/embeddings/openai.py:57-81](), [tests/embeddings/test_openai_embeddings.py:93-110]()

---

# Page: Reranking

# Reranking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/rerankers/config.mdx](docs/components/rerankers/config.mdx)
- [docs/components/rerankers/custom-prompts.mdx](docs/components/rerankers/custom-prompts.mdx)
- [docs/components/rerankers/models/cohere.mdx](docs/components/rerankers/models/cohere.mdx)
- [docs/components/rerankers/models/huggingface.mdx](docs/components/rerankers/models/huggingface.mdx)
- [docs/components/rerankers/optimization.mdx](docs/components/rerankers/optimization.mdx)
- [docs/open-source/features/reranker-search.mdx](docs/open-source/features/reranker-search.mdx)
- [mem0/configs/rerankers/llm.py](mem0/configs/rerankers/llm.py)
- [mem0/configs/vector_stores/vertex_ai_vector_search.py](mem0/configs/vector_stores/vertex_ai_vector_search.py)
- [mem0/embeddings/fastembed.py](mem0/embeddings/fastembed.py)
- [mem0/reranker/cohere_reranker.py](mem0/reranker/cohere_reranker.py)
- [mem0/reranker/huggingface_reranker.py](mem0/reranker/huggingface_reranker.py)
- [mem0/reranker/llm_reranker.py](mem0/reranker/llm_reranker.py)
- [mem0/reranker/sentence_transformer_reranker.py](mem0/reranker/sentence_transformer_reranker.py)
- [mem0/reranker/zero_entropy_reranker.py](mem0/reranker/zero_entropy_reranker.py)
- [mem0/vector_stores/vertex_ai_vector_search.py](mem0/vector_stores/vertex_ai_vector_search.py)
- [tests/rerankers/test_huggingface_reranker_normalize.py](tests/rerankers/test_huggingface_reranker_normalize.py)
- [tests/rerankers/test_llm_reranker_config.py](tests/rerankers/test_llm_reranker_config.py)
- [tests/rerankers/test_llm_reranker_rerank.py](tests/rerankers/test_llm_reranker_rerank.py)
- [tests/rerankers/test_reranker_fallback_topk.py](tests/rerankers/test_reranker_fallback_topk.py)
- [tests/vector_stores/test_vertex_ai_vector_search.py](tests/vector_stores/test_vertex_ai_vector_search.py)

</details>



## Purpose and Scope
Reranking improves search result quality by re-ordering memories retrieved from vector or graph stores based on relevance to the query [docs/open-source/features/reranker-search.mdx:7-8](). While vector similarity search provides initial results based on embedding distance, rerankers apply more sophisticated models—such as cross-encoders or LLMs—to refine the ranking and surface the most relevant memories first [docs/open-source/features/reranker-search.mdx:7](), [mem0/reranker/llm_reranker.py:13-15](). This second pass is essential when queries are nuanced, when large memory collections produce many near matches, or when semantic understanding beyond vector distance is required [docs/open-source/features/reranker-search.mdx:7-14]().

Sources: `[docs/open-source/features/reranker-search.mdx:7-14]()`, `[mem0/reranker/llm_reranker.py:13-15]()`

---

## Reranker Architecture & Factory Pattern
Mem0 uses a factory pattern to instantiate rerankers dynamically, mapping provider strings to specific implementation classes and their corresponding configuration models [docs/components/rerankers/config.mdx:6-132](), [mem0/reranker/llm_reranker.py:5-8]().

### Reranker Component Mapping (Code Entity Space)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Query["UserSearchQuery"] --> SearchApi["Memory.search(query, rerank=True)"]
    end

    subgraph "CodeEntitySpace"
        SearchApi --> RerankerFactory["RerankerFactory.create()"]
        RerankerFactory --> CohereMapping["cohere -> CohereReranker [mem0/reranker/cohere_reranker.py:16]"]
        RerankerFactory --> STMapping["sentence_transformer -> SentenceTransformerReranker [mem0/reranker/sentence_transformer_reranker.py:21]"]
        RerankerFactory --> ZEMapping["zero_entropy -> ZeroEntropyReranker [mem0/reranker/zero_entropy_reranker.py:16]"]
        RerankerFactory --> LLMMapping["llm_reranker -> LLMReranker [mem0/reranker/llm_reranker.py:13]"]
        RerankerFactory --> HFMapping["huggingface -> HuggingFaceReranker [mem0/reranker/huggingface_reranker.py:20]"]
    end
```

Sources: `[mem0/reranker/llm_reranker.py:5-8]()`, `[mem0/reranker/cohere_reranker.py:16-17]()`, `[mem0/reranker/sentence_transformer_reranker.py:21-22]()`, `[mem0/reranker/zero_entropy_reranker.py:16-17]()`, `[mem0/reranker/huggingface_reranker.py:20-21]()`

---

## Supported Reranker Providers
Mem0 supports local and hosted reranking solutions across Python and TypeScript SDKs [docs/open-source/features/reranker-search.mdx:26-29](), [docs/components/rerankers/config.mdx:6-70]():

| Provider | Implementation Class | Latency | Local Deploy | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `cohere` | `CohereReranker` [mem0/reranker/cohere_reranker.py:16]() | Medium | ❌ | Multilingual hosted reranker with high-quality API-based scoring [docs/open-source/features/reranker-search.mdx:156-157]() |
| `sentence_transformer` | `SentenceTransformerReranker` [mem0/reranker/sentence_transformer_reranker.py:21]() | Low | ✅ | Local Hugging Face cross-encoders for GPU/CPU [docs/open-source/features/reranker-search.mdx:158]() |
| `zero_entropy` | `ZeroEntropyReranker` [mem0/reranker/zero_entropy_reranker.py:16]() | Medium | ❌ | High-quality neural reranking tuned for retrieval [docs/open-source/features/reranker-search.mdx:161]() |
| `llm_reranker` | `LLMReranker` [mem0/reranker/llm_reranker.py:13]() | High | Depends | Using an LLM (OpenAI, etc.) for prompt-driven scoring [docs/open-source/features/reranker-search.mdx:160]() |
| `huggingface` | `HuggingFaceReranker` [mem0/reranker/huggingface_reranker.py:20]() | Low-Med | ✅ | Cross-encoder models using Hugging Face Transformers [docs/open-source/features/reranker-search.mdx:159]() |

Sources: `[docs/open-source/features/reranker-search.mdx:156-162]()`, `[mem0/reranker/cohere_reranker.py:16-17]()`, `[mem0/reranker/sentence_transformer_reranker.py:21-22]()`, `[mem0/reranker/zero_entropy_reranker.py:16-17]()`, `[mem0/reranker/llm_reranker.py:13-14]()`, `[mem0/reranker/huggingface_reranker.py:20-21]()`

---

## Implementation Details

### LLM-Based Reranking and Custom Prompts
The `LLMReranker` (`[mem0/reranker/llm_reranker.py:13]`) leverages `LlmFactory` (`[mem0/reranker/llm_reranker.py:8]`) to create an underlying LLM instance for scoring [mem0/reranker/llm_reranker.py:62](). It supports nested LLM configurations for providers like Ollama or Azure OpenAI [mem0/reranker/llm_reranker.py:42-62]().

### LLM Reranker Execution Flow (Natural Language to Code Entities)
```mermaid
sequenceDiagram
    participant NL as "UserQuery ('What are my food preferences?')"
    participant M as "Memory.search()"
    participant LR as "LLMReranker [mem0/reranker/llm_reranker.py:13]"
    participant LF as "LlmFactory [mem0/utils/factory.py]"
    participant LLM as "BaseLlm.generate_response()"
    
    NL->>M: "Search request with rerank=True"
    M->>LR: "rerank(query, documents, top_k)"
    loop For each candidate document
        LR->>LF: "LlmFactory.create(llm_provider, llm_config)"
        LF-->>LR: "Instantiated LLM client"
        LR->>LLM: "generate_response(messages)"
        Note over LLM: System: _system_prompt<br/>User: Query + Document text
        LLM-->>LR: "Score string response (e.g., '0.85')"
        LR->>LR: "_extract_score(response_text) [mem0/reranker/llm_reranker.py:94]"
    end
    LR->>LR: "Sort scored_docs by rerank_score desc"
    LR-->>M: "Filtered list of dictionaries"
```

- **Scoring logic**: Default instructions score relevance on a scale from `0.0` to `1.0` [mem0/reranker/llm_reranker.py:78-89]().
- **Extraction**: Uses regex in `_extract_score` to find numerical scores, clamping values between `0.0` and `1.0` [mem0/reranker/llm_reranker.py:94-102](). If no score is found, it returns `0.5` [mem0/reranker/llm_reranker.py:104-105]().
- **Input safety**: Truncates inputs to `_MAX_INPUT_LEN` (4000 characters) to prevent prompt flooding [mem0/reranker/llm_reranker.py:91-92]().
- **Custom Prompts**: Custom prompts can be configured using `scoring_prompt` in `LLMRerankerConfig` [docs/components/rerankers/custom-prompts.mdx:28-30](), which must interpolate `{query}` and `{document}` [docs/components/rerankers/custom-prompts.mdx:62-74]().

Sources: `[mem0/reranker/llm_reranker.py:13-105]()`, `[docs/components/rerankers/custom-prompts.mdx:28-74]()`

### Cross-Encoder Reranking (HuggingFace & Sentence Transformers)
Local rerankers process query-document pairs together using cross-encoder architectures [docs/open-source/features/reranker-search.mdx:71-74]():
- **HuggingFaceReranker** (`[mem0/reranker/huggingface_reranker.py:20]()`): Uses `AutoModelForSequenceClassification` [mem0/reranker/huggingface_reranker.py:59]() and maps raw logits into the `[0, 1]` range via a sigmoid function (`1 / (1 + e^-x)`) in `_normalize_scores` [mem0/reranker/huggingface_reranker.py:64-81]().
- **SentenceTransformerReranker** (`[mem0/reranker/sentence_transformer_reranker.py:21]()`): Uses the `CrossEncoder` class from `sentence-transformers` for local inference [mem0/reranker/sentence_transformer_reranker.py:50]().

Sources: `[docs/open-source/features/reranker-search.mdx:71-74]()`, `[mem0/reranker/huggingface_reranker.py:20-81]()`, `[mem0/reranker/sentence_transformer_reranker.py:21-50]()`

### Hosted Reranking (Cohere & Zero Entropy)
- **CohereReranker** (`[mem0/reranker/cohere_reranker.py:16]()`): Interfaces with the `cohere.Client` to call the `.rerank()` API [mem0/reranker/cohere_reranker.py:35-82]().
- **ZeroEntropyReranker** (`[mem0/reranker/zero_entropy_reranker.py:16]()`): Uses the `zeroentropy` SDK to call `client.models.rerank()` [mem0/reranker/zero_entropy_reranker.py:38-75]().

Sources: `[mem0/reranker/cohere_reranker.py:16-82]()`, `[mem0/reranker/zero_entropy_reranker.py:16-75]()`

---

## Retrieval Pipeline and Fallback Top-K Behaviour

Reranking is a second-stage operation triggered when `rerank=True` is passed during memory search [docs/open-source/features/reranker-search.mdx:28]().

### Fallback and Top-K Preservation
If a reranking API or underlying model fails, the system degrades gracefully without breaking the retrieval pipeline [docs/open-source/features/reranker-search.mdx:143]():
- **Logging**: Failures are caught and logged as warnings [mem0/reranker/cohere_reranker.py:86](), [mem0/reranker/llm_reranker.py:159](), [mem0/reranker/huggingface_reranker.py:166]().
- **Fallback Scoring**: 
  - `CohereReranker` and `HuggingFaceReranker` assign a `rerank_score` of `0.0` and preserve the vector search order [mem0/reranker/cohere_reranker.py:87-91](), [mem0/reranker/huggingface_reranker.py:167-171]().
  - `LLMReranker` assigns a neutral score of `0.5` [mem0/reranker/llm_reranker.py:158-162]().
- **Top-K Handling**: Fallback paths correctly honor `top_k` specified in the configuration or overridden per method call [mem0/reranker/huggingface_reranker.py:171-173](), [mem0/reranker/cohere_reranker.py:92-93]().

Sources: `[docs/open-source/features/reranker-search.mdx:143]()`, `[mem0/reranker/cohere_reranker.py:84-93]()`, `[mem0/reranker/llm_reranker.py:157-173]()`, `[mem0/reranker/huggingface_reranker.py:164-173]()`

---

# Page: Platform and API

# Platform and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



The purpose of this page is to provide a high-level overview of the hosted Mem0 Platform, its REST API architecture, and platform-specific features. As a parent page, it summarizes core concepts and links to detailed child pages for implementation specifics.

Sources: `docs/openapi.json:1-18](), [docs/platform/quickstart.mdx:1-18]()

## Platform Architecture & Core Request Flow

The Mem0 Platform utilizes a multi-layered client-server model where client SDKs in Python and TypeScript communicate with hosted API endpoints authenticated via API keys [mem0/client/main.py:116-146](), [mem0-ts/src/client/mem0.ts:121-146](). The backend manages vector stores, graph entities, and LLM-powered extraction pipelines.

### Request Flow and Component Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        App["ApplicationCode"]
        MC["MemoryClient<br/>(mem0/client/main.py)"]
        MCTS["MemoryClientTs<br/>(mem0-ts/src/client/mem0.ts)"]
        Proj["Project<br/>(mem0/client/project.py)"]
    end

    subgraph "Natural Language Space (Platform)"
        subgraph "API Gateway"
            Auth["AuthorizationToken"]
            Ping["PingEndpoint<br/>(/v1/ping/)"]
        end
        
        subgraph "Versioned Endpoints"
            V1["V1Endpoints<br/>(LegacyCRUD)"]
            V2["V2Endpoints<br/>(EntityManagement)"]
            V3["V3Endpoints<br/>(AdditivePipeline)"]
        end

        subgraph "Managed Infrastructure"
            VS["VectorStore<br/>(ManagedStorage)"]
            GS["GraphMemory<br/>(EntityNodeStore)"]
            LLM["ManagedLLM<br/>(ExtractionAndInference)"]
        end
    end

    App --> MC
    App --> MCTS
    App --> Proj
    MC --> Auth
    MCTS --> Auth
    Proj --> Auth
    Auth --> Ping
    Ping --> V1
    Ping --> V2
    Ping --> V3
    V1 --> VS
    V2 --> VS
    V3 --> VS
    V3 --> GS
    V3 --> LLM
```

Sources: `mem0/client/main.py:82-146](), [mem0-ts/src/client/mem0.ts:98-146](), [mem0/client/project.py:28-59]()

---

## Hosted Platform Overview

The hosted Mem0 Platform removes infrastructure overhead by automatically managing vector embeddings, LLM inference, and scaling. Key capabilities include custom instructions for targeted fact extraction, custom categories, analytics, webhooks, enterprise-grade security, and multi-tenancy.

For details, see [Hosted Platform Overview](#7.1).

Sources: `docs/platform/quickstart.mdx:8-18](), [docs/platform/features/custom-instructions.mdx:8-11]()

---

## REST API Reference

The Platform provides a comprehensive REST API supporting operations across memories, entities, events, organizations, projects, and webhooks [docs/openapi.json:24-182](). 

### Core Endpoints Table

| Operation | Method | Route | Description |
|-----------|--------|-------|-------------|
| Add Memories | `POST` | `/v3/memories/add/` | Extract and store memories using the V3 additive pipeline [docs/openapi.json:24-56]() |
| Search Memories | `POST` | `/v3/memories/search/` | Hybrid retrieval combining semantic search, BM25, and graph boosting [docs/openapi.json:24-56]() |
| List Entities | `GET` | `/v1/entities/` | Retrieve users, agents, apps, and runs with pagination [docs/openapi.json:89-185]() |

For details, see [REST API Reference](#7.2).

Sources: `docs/openapi.json:24-185]()

---

## API Versioning and Migration

Mem0 maintains distinct API versions (`v1`, `v2`, and `v3`) to support legacy integrations alongside modern additive pipelines. Migration guides help transition from OSS v2 to v3 and platform v2 to v3, detailing schema changes, output format versioning, and entity parameter scoping.

For details, see [API Versioning and Migration](#7.3).

Sources: `mem0/client/main.py:40-41](), [docs/platform/features/graph-memory.mdx:88-98]()

---

## Organizations and Projects

Multi-tenancy on the platform is structured around an organization and project hierarchy. Organizations group users and billing, while projects isolate settings such as `custom_instructions`, `custom_categories`, and feature flags [mem0/client/project.py:16-26](). Project configuration and member management are exposed via `Project` and `AsyncProject` classes [mem0/client/project.py:28-40]().

For details, see [Organizations and Projects](#7.4).

Sources: `mem0/client/project.py:16-173](), [docs/api-reference/organizations-projects.mdx:7-21]()

---

## Webhooks and Events

To support asynchronous tracking and event-driven architectures, the platform provides event polling endpoints and configurable webhooks. Webhooks trigger automated HTTP `POST` requests on lifecycle events such as `memory_add`, `memory_update`, `memory_delete`, and `memory_categorize` [mem0-ts/src/client/mem0.types.ts:191-207]().

For details, see [Webhooks and Events](#7.5).

Sources: `mem0-ts/src/client/mem0.types.ts:191-207]()

---

## Memory Export and Dream Consolidation

Data portability and background memory consolidation are handled via specialized APIs. Memory export schemas allow structured extraction of stored memories [mem0-ts/src/client/mem0.types.ts:229-238](), while the Dream API manages consolidation runs, statistics, previews, and memory sources.

### Export Workflow

```mermaid
graph LR
    subgraph "Code Entity Space"
        Client["MemoryClient<br/>(mem0/client/main.py)"]
        Payload["CreateMemoryExportPayload<br/>(mem0-ts/src/client/mem0.types.ts)"]
    end

    subgraph "Natural Language Space (Platform)"
        ExportJob["POST /v1/exports/"]
        Process["LLMExtractionAndFiltering"]
        Retrieve["GET /v1/exports/get/"]
    end

    Client -- "schema + filters" --> ExportJob
    ExportJob --> Process
    Process -- "Generates Export ID" --> Retrieve
    Retrieve -- "Structured JSON" --> Client
```

For details, see [Memory Export and Dream Consolidation](#7.6).

Sources: `mem0/client/main.py:116-146](), [mem0-ts/src/client/mem0.types.ts:229-238]()

---

## User Profiles

The platform provides a user profiles subsystem for generating and querying consolidated user profiles from stored memories. Profile management relies on settings endpoints and asynchronous profile jobs configured via `PROFILE_JOBS_PATH` (`/v2/profiles/jobs/`) and `PROFILE_SETTINGS_PATH` (`/v2/profiles/settings/`) [mem0/client/main.py:44-78](). Settings handle JSON schemas and custom instructions scoped per entity type, while job responses track generation status across user entities [mem0-ts/src/client/mem0.types.ts:245-255]().

### Profile Subsystem Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        ClientCore["MemoryClient<br/>(mem0/client/main.py)"]
        SettingsPayload["_profile_settings_payload<br/>(mem0/client/main.py)"]
    end

    subgraph "Natural Language Space (Platform)"
        ProfileJobs["PROFILE_JOBS_PATH<br/>(/v2/profiles/jobs/)"]
        ProfileSettings["PROFILE_SETTINGS_PATH<br/>(/v2/profiles/settings/)"]
        ProfileEngine["AsyncProfileJobEngine"]
    end

    ClientCore --> SettingsPayload
    SettingsPayload --> ProfileSettings
    ClientCore --> ProfileJobs
    ProfileJobs --> ProfileEngine
    ProfileSettings --> ProfileEngine
```

For details, see [User Profiles](#7.7).

Sources: `mem0/client/main.py:44-78](), [mem0-ts/src/client/mem0.types.ts:245-255]()

---

# Page: Hosted Platform Overview

# Hosted Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)

</details>



The Mem0 Platform is a fully managed cloud service providing a production-ready memory layer for AI applications. It eliminates the operational overhead of managing distributed infrastructure such as vector databases, graph stores, or LLM-based extraction pipelines. Accessible via a high-performance REST API at `https://api.mem0.ai` [docs/openapi.json:14-18](), the platform delivers advanced capabilities including project-level custom instructions, domain-specific custom categories, native graph memory, event-driven webhooks, PostHog analytics, enterprise security, and strict multi-tenancy scoping via `MemoryClient` [mem0/client/main.py:82-93]() and `MemoryClient` (`mem0-ts/src/client/mem0.ts`) [mem0-ts/src/client/mem0.ts:98-108]().

## Platform Architecture

The platform follows a managed client-server model. Applications instantiate `MemoryClient` or `AsyncMemoryClient` [mem0/client/main.py:82-93]() to communicate with the hosted API gateway, which routes requests across distributed vector indexes, entity linkers, and analytics collectors.

### System Components and Data Flow

```mermaid
graph TB
    subgraph "SDK Layer"
        MC["MemoryClient"]
        AMC["AsyncMemoryClient"]
        ProjMgr["Project Manager"]
    end
    
    subgraph "Platform API Gateway"
        Auth["Token Auth & Ping"]
        V1["/v1/ API (Events/Webhooks)"]
        V2["/v2/ API (Entities)"]
        V3["/v3/ API (Memory CRUD)"]
        Events["Event Dispatcher"]
    end
    
    subgraph "Managed Infrastructure"
        VectorDB["Managed Vector Store"]
        GraphDB["Native Graph Store"]
        ProjectStore["Project Settings DB"]
        Analytics["PostHog Analytics"]
    end
    
    MC --> Auth
    AMC --> Auth
    Auth --> V1
    Auth --> V2
    Auth --> V3
    
    V3 -->|Vector Search| VectorDB
    V3 -->|Entity Extraction| GraphDB
    V2 -->|Metadata & Config| ProjectStore
    V3 -->|Capture Events| Events
    Events --> Analytics
```

**Sources:** [mem0/client/main.py:82-159](), [docs/platform/features/graph-memory.mdx:25-41](), [docs/openapi.json:1-24]()

### Natural Language to Code Mapping: Platform Operations

The following diagram bridges high-level user goals to the concrete code entities and REST endpoints executing them in the V3 pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLAdd[""Store a new user fact""]
        NLSearch[""Query contextual preferences""]
        NLProj[""Update project custom instructions""]
        NLHook[""Register event webhook""]
    end

    subgraph "Code Entity Space"
        AddMethod["MemoryClient.add()<br/>POST /v3/memories/add/"]
        SearchMethod["MemoryClient.search()<br/>POST /v3/memories/search/"]
        ProjUpdate["BaseProject.update()<br/>PATCH /v1/projects/"]
        WebhookType["WebhookCreatePayload<br/>POST /v1/webhooks/"]
    end

    NLAdd --> AddMethod
    NLSearch --> SearchMethod
    NLProj --> ProjUpdate
    NLHook --> WebhookType
```

**Sources:** [mem0/client/main.py:184-210](), [mem0/client/project.py:176-200](), [mem0-ts/src/client/mem0.types.ts:209-213]()

## Authentication and Initialization

The platform uses Token-based authentication. Upon instantiation, the client resolves credentials, validates organization/project context, and initializes internal project management handlers.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MemoryClient"
    participant API as "API Gateway (/v1/ping/)"
    
    App->>Client: "new MemoryClient(api_key)"
    Client->>Client: "Extract API Key & Hash MD5"
    Client->>API: "GET /v1/ping/ (Authorization: Token)"
    API-->>Client: "Return org_id, project_id, user_email"
    Client->>Client: "Initialize Project Manager"
    Client-->>App: "Ready Client Instance"
```

1. **API Key Resolution**: The client checks explicit constructor parameters or falls back to the `MEM0_API_KEY` environment variable [mem0/client/main.py:116-123](), [mem0-ts/src/client/mem0.ts:109-119]().
2. **Identity Hashing**: An MD5 hash of the API key is computed for internal session and telemetry tracking [mem0/client/main.py:125-126]().
3. **Key Validation**: A test request is executed against `/v1/ping/` to confirm validity and extract `org_id` and `project_id` [mem0/client/main.py:160-173](), [mem0-ts/src/client/mem0.ts:178-181]().
4. **Project Setup**: The `Project` class is initialized with the resolved connection headers and project metadata [mem0/client/project.py:28-59]().

**Sources:** [mem0/client/main.py:116-173](), [mem0-ts/src/client/mem0.ts:98-176]()

## Multi-Tenancy, Organizations, and Projects

The platform implements strict tenant isolation via a hierarchical structure of Organizations, Projects, and Scoping Identifiers.

### Hierarchy & Scoping Parameters

| Level | Identifier | Description |
| :--- | :--- | :--- |
| **Organization** | `org_id` | Top-level tenant container grouping billing and projects [mem0/client/project.py:21-21](). |
| **Project** | `project_id` | Isolated workspace configuration holding custom instructions and categories [mem0/client/project.py:22-22](). |
| **Entity Scopes** | `user_id`, `agent_id`, `app_id`, `run_id` | Granular runtime partition keys passed inside search/add filters [mem0/client/main.py:40-40](), [mem0-ts/src/client/mem0.types.ts:2-7](). |

The `BaseProject` and `ProjectConfig` classes manage project-level settings [mem0/client/project.py:16-59](), enforcing that configuration updates are correctly routed with proper organization parameters [mem0/client/project.py:110-132]().

**Sources:** [mem0/client/project.py:16-59](), [mem0/client/main.py:40-40](), [mem0-ts/src/client/mem0.types.ts:2-7]()

## Key Platform Features

### 1. Custom Instructions and Prompts
Projects and individual calls support customized extraction guidance to control how raw conversations are distilled into atomic memories:
* **Project-Level Guidance**: Configured via `project.update(custom_instructions=..., agent_custom_instructions=...)` [mem0/client/project.py:176-189](), [mem0-ts/src/client/mem0.types.ts:62-65]().
* **Per-Call Instructions**: Passed inline via `AddMemoryOptions` (`customInstructions`, `agentCustomInstructions`) [mem0-ts/src/client/mem0.types.ts:14-15]().

### 2. Custom Categories
Developers can replace default memory tags with domain-specific taxonomies [docs/platform/features/custom-categories.mdx:8-15]().
* **Project Override**: `client.project.update(custom_categories=[...])` replaces the default 15 broad categories [docs/platform/features/custom-categories.mdx:49-69]().
* **Per-Call Override**: Passed directly into `client.add(..., custom_categories=[...])` [docs/platform/features/custom-categories.mdx:109-131](). Each item in a per-call category list must map a category name to a descriptive string [docs/platform/features/custom-categories.mdx:105-107]().

### 3. Native Graph Memory
The platform automatically organizes memories into a built-in graph structure [docs/platform/features/graph-memory.mdx:6-9]().
* **Entity Extraction**: Proper nouns, people, places, and concepts are extracted during ingestion [docs/platform/features/graph-memory.mdx:29-32]().
* **Retrieval Boosting**: Shared entity connections boost semantic ranking scores [docs/platform/features/graph-memory.mdx:37-41]().

### 4. Webhooks and Event-Driven Integrations
The platform supports real-time event distribution via webhooks [docs/openapi.json:1-24](), [mem0-ts/src/client/mem0.types.ts:191-220]().
* **Event Types**: `memory_add`, `memory_update`, `memory_delete`, and `memory_categorize` [mem0-ts/src/client/mem0.types.ts:191-196]().
* **Payload Structure**: Managed via `WebhookCreatePayload` and `WebhookUpdatePayload` [mem0-ts/src/client/mem0.types.ts:209-220]().

### 5. Analytics and Telemetry
Client SDKs integrate PostHog-based event capturing (`capture_client_event`) to track initialization, error states, and operation latency under privacy-safe hashing rules [mem0/client/main.py:30-30](), [mem0/client/main.py:158-158](), [mem0-ts/src/client/telemetry.ts:25-29]().

**Sources:** [mem0/client/project.py:176-200](), [mem0-ts/src/client/mem0.types.ts:10-78](), [docs/platform/features/custom-categories.mdx:8-131](), [docs/platform/features/graph-memory.mdx:6-41](), [mem0-ts/src/client/mem0.types.ts:191-220]()

## API Reference Overview

The platform API is organized into versioned REST route groups:

| Endpoint Group | Base Route | Key Operations |
| :--- | :--- | :--- |
| **V1 Utilities** | `/v1/` | `/v1/ping/`, `/v1/webhooks/`, Project settings |
| **V2 Entities** | `/v2/` | Entity management and listings (`/v2/entities/`) [docs/openapi.json:89-94]() |
| **V3 Memories** | `/v3/` | Core operations (`/v3/memories/add/`, `/v3/memories/search/`, `/v3/memories/`) [docs/platform/quickstart.mdx:90-143]() |

**Sources:** [docs/openapi.json:1-24](), [docs/platform/quickstart.mdx:90-143]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference/events/get-events.mdx](docs/api-reference/events/get-events.mdx)
- [docs/api-reference/memory/add-memories.mdx](docs/api-reference/memory/add-memories.mdx)
- [docs/api-reference/memory/delete-memories.mdx](docs/api-reference/memory/delete-memories.mdx)
- [docs/api-reference/memory/delete-memory.mdx](docs/api-reference/memory/delete-memory.mdx)
- [docs/api-reference/memory/get-memories.mdx](docs/api-reference/memory/get-memories.mdx)
- [docs/api-reference/memory/get-memory.mdx](docs/api-reference/memory/get-memory.mdx)
- [docs/api-reference/memory/history-memory.mdx](docs/api-reference/memory/history-memory.mdx)
- [docs/api-reference/memory/search-memories.mdx](docs/api-reference/memory/search-memories.mdx)
- [docs/api-reference/memory/update-memory.mdx](docs/api-reference/memory/update-memory.mdx)
- [docs/changelog/highlights.mdx](docs/changelog/highlights.mdx)
- [docs/changelog/platform.mdx](docs/changelog/platform.mdx)
- [docs/migration/oss-v2-to-v3.mdx](docs/migration/oss-v2-to-v3.mdx)
- [docs/migration/platform-v2-to-v3.mdx](docs/migration/platform-v2-to-v3.mdx)
- [docs/open-source/configuration.mdx](docs/open-source/configuration.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



This page provides comprehensive documentation for the Mem0 Platform REST API, covering all available endpoints, request/response formats, authentication, and versioning across memories, entities, events, dream consolidation, profiles, organization, project, and webhook routes. The REST API enables programmatic access to Mem0's memory management capabilities through structured HTTP requests.

For information about client SDKs that wrap these endpoints, see Python SDK and TypeScript/JavaScript SDK. For platform-specific features, see Hosted Platform Overview.

Sources: [docs/openapi.json:1-18](), [mem0/client/main.py:1-22]()

---

## API Architecture and Versioning

The Mem0 REST API follows RESTful principles with JSON request/response payloads, token-based authentication, and versioned endpoints rooted at `https://api.mem0.ai/`.

Mem0 REST API uses distinct versions to manage evolving functionality. V3 introduced a fundamental shift to additive-only extraction and hybrid retrieval.

| Version | Base Path | Primary Use Case | Features |
| :--- | :--- | :--- | :--- |
| **v1** | `/v1/*` | Legacy, Audit & Status | Entity listing, event status polling (`/v1/event/{id}/`), key validation (`/v1/ping/`), and memory history. |
| **v2** | `/v2/*` | Entity Management & Profiles | CRUD operations on entities by type and ID (`/v2/entities/{entity_type}/{entity_id}/`), profile jobs, and settings (`/v2/profiles/jobs/`, `/v2/profiles/settings/`). |
| **v3** | `/v3/*` | Modern Memory Operations | Add-only extraction (`/v3/memories/add/`), hybrid retrieval (`/v3/memories/search/`), and filtered lists (`/v3/memories/`). |

Sources: [docs/openapi.json:14-18](), [docs/migration/platform-v2-to-v3.mdx:12-73](), [mem0/client/main.py:44-45]()

---

## Authentication and Identity

All Mem0 API requests require token-based authentication using an API key passed in headers.

```
Authorization: Token <your-api-key>
```

The `MemoryClient` (`[mem0/client/main.py:148-193]()`) and TypeScript `MemoryClient` (`[mem0-ts/src/client/mem0.ts:196-219]()`) validate credentials on initialization by calling `GET /v1/ping/`, which returns project context (`org_id`, `project_id`, `user_email`).

Sources: [docs/openapi.json:19-23](), [mem0/client/main.py:148-193](), [mem0-ts/src/client/mem0.ts:196-219]()

---

## Memory Routes (v3)

The v3 API provides the core memory lifecycle endpoints for ingestion, semantic/keyword search, and filtered enumeration.

### Add Memories
- **Endpoint:** `POST /v3/memories/add/`
- **Description:** Extracts facts from conversation messages using single-pass ADD-only extraction. Processing is asynchronous and returns an `event_id` [docs/api-reference/memory/add-memories.mdx:7-15]().
- **Scoping:** Requires at least one entity ID (`user_id`, `agent_id`, `app_id`, or `run_id`) at the top level [docs/api-reference/memory/add-memories.mdx:26-55]().
- **Parameters:** `messages` (array), `infer` (boolean), `metadata` (object), `expiration_date` (string) [docs/api-reference/memory/add-memories.mdx:44-54]().

### Search Memories
- **Endpoint:** `POST /v3/memories/search/`
- **Description:** Relevance-ranked hybrid search (semantic vector search, BM25 keyword matching, and entity graph boosting) [docs/api-reference/memory/search-memories.mdx:7-10]().
- **Filtering:** Entity IDs (`user_id`, etc.) **must** be passed inside the `filters` object; top-level entity IDs are rejected with a 400 error [docs/api-reference/memory/search-memories.mdx:9-10]().
- **Parameters:** `query` (string), `filters` (object), `top_k` (integer), `threshold` (float), `rerank` (boolean), `latest_only` (boolean) [mem0-ts/src/client/mem0.types.ts:21-36]().

### Get Memories (Filtered Listing)
- **Endpoint:** `POST /v3/memories/`
- **Description:** Paginated retrieval of memories scoped by complex logical filters (`AND`, `OR`, `NOT`, `in`, `gte`, `lte`, etc.) [docs/api-reference/memory/get-memories.mdx:3-23]().
- **Parameters:** `filters` (object), `page` (query int), `page_size` (query int), `show_expired` (boolean) [docs/api-reference/memory/get-memories.mdx:9-24]().

Sources: [docs/api-reference/memory/add-memories.mdx:1-93](), [docs/api-reference/memory/get-memories.mdx:1-73](), [docs/api-reference/memory/search-memories.mdx:1-70](), [mem0-ts/src/client/mem0.types.ts:10-48]()

---

## Entity Routes (v1 & v2)

Entities represent users, agents, apps, and runs that own memories.

- **List Entities (`GET /v1/entities/`):** Retrieves paginated entities filtered by query parameters `org_id` or `project_id` [docs/openapi.json:89-112]().
- **Entity CRUD (`/v2/entities/{entity_type}/{entity_id}/`):** Supports `GET` and `DELETE` across entity types (`user`, `agent`, `app`, `run`) [docs/openapi.json:225-246]().

Sources: [docs/openapi.json:89-112, 225-246]()

---

## Event and Async Status Polling Routes

- **Poll Event Status (`GET /v1/event/{event_id}/`):** Tracks background ingestion jobs initiated by `POST /v3/memories/add/` [docs/api-reference/memory/add-memories.mdx:15](). Returns status descriptors (`PENDING`, `SUCCEEDED`, `FAILED`) [docs/api-reference/memory/add-memories.mdx:84]().

Sources: [docs/api-reference/memory/add-memories.mdx:15-85], [docs/openapi.json:1-246]()

---

## User Profiles Subsystem

Profiles manage structured user identity data, generation jobs, and schema settings.

- **Profile Jobs (`/v2/profiles/jobs/`):** Manages asynchronous profile generation and sample profile creation jobs [mem0/client/main.py:44-45]().
- **Profile Settings (`/v2/profiles/settings/`):** Configures per-tenant profile extraction schemas, custom instructions, and enablement flags [mem0/client/main.py:51-78]().

Sources: [mem0/client/main.py:44-78](), [mem0-ts/src/client/mem0.ts:131-132]()

---

## Dream and Memory Export Routes

- **Create Memory Export (`POST /v1/exports/` or equivalent payload routes):** Initiates structured export runs governed by custom schemas and filters [mem0-ts/src/client/mem0.types.ts:234-243]().
- **Dream Consolidation API:** Manages background memory compaction, periodic consolidation runs, and pattern extraction across large memory stores.

Sources: [mem0-ts/src/client/mem0.types.ts:228-244]()

---

## Organization and Project Routes

Project settings and multi-tenancy hierarchies are managed through project endpoints wrapped by `Project` (`[mem0/client/project.py:1-200]()`).

- **Project Settings (`GET/PUT /v1/projects/`):** Configures project-level instructions, custom categories, and memory depth parameters [mem0-ts/src/client/mem0.types.ts:60-81]().
- **Team Membership (`/v1/organizations/{org_id}/members/`, `/v1/projects/{project_id}/members/`):** Manages user roles and access permissions across projects.

Sources: [mem0/client/project.py:1-200](), [mem0-ts/src/client/mem0.types.ts:60-81]()

---

## Webhook Routes

Webhooks allow real-time event subscription for memory lifecycle actions.

- **Manage Webhooks (`GET/POST/PUT/DELETE /v1/webhooks/`):** Configures callback URLs and event types (`memory_add`, `memory_update`, `memory_delete`, `memory_categorize`) [mem0-ts/src/client/mem0.types.ts:196-225]().

Sources: [mem0-ts/src/client/mem0.types.ts:195-226]()

---

## Bridging Natural Language to Code Entity Space

### Diagram 1: Memory Search Flow from SDK to API Route

```mermaid
graph TD
    UserCode["MemoryClient.search()"] --> PostCall["POST /v3/memories/search/"]
    PostCall --> FilterValidator["_validate_and_trim_search_query()"]
    FilterValidator --> RouteHandler["FastAPI v3 Router"]
    RouteHandler --> HybridEngine["VectorStoreBase & Entity Graph"]
    HybridEngine --> ScoreFusion["Scoring & Reranking"]
```
Sources: [mem0/client/main.py:43-88](), [mem0/client/main.py:223-256]()

### Diagram 2: Asynchronous Add Pipeline Execution

```mermaid
graph LR
    AddCall["MemoryClient.add()"] --> AddEndpoint["POST /v3/memories/add/"]
    AddEndpoint --> TaskQueue["Background Task Queue"]
    TaskQueue --> Extractor["V3 Additive Pipeline"]
    Extractor --> Storage["Vector & Entity Collection"]
    AddEndpoint --> EventPoll["GET /v1/event/{event_id}/"]
```
Sources: [mem0/client/main.py:1-193](), [docs/api-reference/memory/add-memories.mdx:7-15]()

---

## Error Handling and Exception Mapping

HTTP error codes returned by the API are caught by decorators and translated into client exceptions [mem0/client/utils.py:1-20](), [mem0-ts/src/common/exceptions.ts:1-50]()

| Status Code | Exception Type | Description |
| :--- | :--- | :--- |
| **400** | `ValueError` / `ValidationError` | Top-level entity parameters passed to `search()` or `get_all()`, or invalid message payload |
| **401** | `AuthenticationError` | Missing or invalid API token header |
| **404** | `NotFoundError` | Invalid memory ID, event ID, or entity route |
| **429** | `RateLimitError` | Exceeded plan throughput or request limits |

Sources: [mem0/client/main.py:94-110](), [mem0-ts/src/common/exceptions.ts:30-45]()

---

# Page: API Versioning and Migration

# API Versioning and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/api-reference/events/get-events.mdx](docs/api-reference/events/get-events.mdx)
- [docs/api-reference/memory/add-memories.mdx](docs/api-reference/memory/add-memories.mdx)
- [docs/api-reference/memory/delete-memories.mdx](docs/api-reference/memory/delete-memories.mdx)
- [docs/api-reference/memory/delete-memory.mdx](docs/api-reference/memory/delete-memory.mdx)
- [docs/api-reference/memory/get-memories.mdx](docs/api-reference/memory/get-memories.mdx)
- [docs/api-reference/memory/get-memory.mdx](docs/api-reference/memory/get-memory.mdx)
- [docs/api-reference/memory/history-memory.mdx](docs/api-reference/memory/history-memory.mdx)
- [docs/api-reference/memory/search-memories.mdx](docs/api-reference/memory/search-memories.mdx)
- [docs/api-reference/memory/update-memory.mdx](docs/api-reference/memory/update-memory.mdx)
- [docs/changelog/highlights.mdx](docs/changelog/highlights.mdx)
- [docs/changelog/platform.mdx](docs/changelog/platform.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/migration/oss-v2-to-v3.mdx](docs/migration/oss-v2-to-v3.mdx)
- [docs/migration/platform-v2-to-v3.mdx](docs/migration/platform-v2-to-v3.mdx)
- [docs/open-source/configuration.mdx](docs/open-source/configuration.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)

</details>



This page explains the versioning strategy used across the Mem0 codebase, covering Hosted Platform API versions (`v1`, `v2`, and `v3`), Open Source (OSS) upgrade paths (`v2` to `v3`), and output format versioning. It details breaking changes, schema normalizations, and routing logic between SDK clients and backend endpoints.

Sources: [docs/api-reference/memory/add-memories.mdx:4-15](), [docs/migration/platform-v2-to-v3.mdx:1-25](), [docs/migration/oss-v2-to-v3.mdx:12-24]()

## 1. API Endpoint Versioning and Routing

Mem0 implements endpoint versioning via URL path structures (`/v1/`, `/v2/`, and `/v3/`) to manage changes in request payloads, background extraction pipelines, and retrieval mechanisms.

### Version Comparison

| Feature | v1 Endpoints | v2 Endpoints | v3 Endpoints |
| :--- | :--- | :--- | :--- |
| **Add Memories** | `POST /v1/memories/` | N/A | `POST /v3/memories/add/` [docs/api-reference/memory/add-memories.mdx:12]() |
| **Search Memories** | `POST /v1/memories/search/` | `POST /v2/memories/search/` | `POST /v3/memories/search/` [docs/api-reference/memory/search-memories.mdx:4]() |
| **Get All Memories** | `GET /v1/memories/` | `POST /v2/memories/` | `POST /v3/memories/` [docs/api-reference/memory/get-memories.mdx:4]() |
| **Retrieval Model** | Semantic only | Semantic + Filters | Hybrid (Semantic + BM25 + Entity) [docs/api-reference/memory/search-memories.mdx:7]() |

### Platform API Routing Flow

This diagram maps natural language operations from users to the underlying code entities (`MemoryClient` methods and FastAPI route definitions).

Title: "Platform API Version Routing Flow"
```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Add[""Store Conversation History""]
        NL_Search[""Hybrid Semantic & Keyword Search""]
        NL_Get[""Fetch Paginated Records""]
    end

    subgraph CodeEntitySpace ["Code Entity Space (MemoryClient & FastAPI)"]
        CC_Add[""MemoryClient.add() [mem0/client/main.py]()""]
        CC_Search[""MemoryClient.search() [mem0/client/main.py]()""]
        CC_Get[""MemoryClient.get_all() [mem0/client/main.py]()""]
        RouteAdd[""POST /v3/memories/add/ [docs/api-reference/memory/add-memories.mdx]()""]
        RouteSearch[""POST /v3/memories/search/ [docs/api-reference/memory/search-memories.mdx]()""]
        RouteGet[""POST /v3/memories/ [docs/api-reference/memory/get-memories.mdx]()""]
    end

    NL_Add --> CC_Add --> RouteAdd
    NL_Search --> CC_Search --> RouteSearch
    NL_Get --> CC_Get --> RouteGet
```

Sources: [docs/api-reference/memory/add-memories.mdx:12](), [docs/api-reference/memory/search-memories.mdx:4-7](), [docs/api-reference/memory/get-memories.mdx:4](), [docs/migration/platform-v2-to-v3.mdx:1-25]()

## 2. OSS v2 to v3 Migration Guide

For self-hosted deployments using the `Memory` or `AsyncMemory` classes, upgrading from v2 to v3 involves strict parameter validation, configuration normalization, and updated retrieval defaults.

### Key OSS Changes and Breaking Updates
- **Entity Scope Filters**: Entity identifiers (`user_id`, `agent_id`, `app_id`, `run_id`) must be nested inside a `filters` dictionary for `search()` and `get_all()` methods [docs/migration/oss-v2-to-v3.mdx:31](). Top-level keyword arguments raise a `ValueError`.
- **Additive-Only Ingestion**: The V3 extraction pipeline uses single-pass ADD-only extraction [docs/migration/oss-v2-to-v3.mdx:16](), removing automatic updates and deletes during ingestion.
- **Default Parameter Tuning**: The default `top_k` was reduced from `100` to `20` [docs/migration/oss-v2-to-v3.mdx:32](), and `threshold` defaults to `0.1` [docs/migration/oss-v2-to-v3.mdx:33]().
- **Graph Memory Relocation**: External graph store integrations (`enable_graph` and `graph_store` configuration blocks) are removed from OSS [docs/migration/oss-v2-to-v3.mdx:41](); graph functionality is handled natively on the managed platform [docs/platform/features/graph-memory.mdx:8]().

### OSS Configuration Transition Flow

This diagram illustrates the transition from legacy OSS configuration patterns to V3 validation and hybrid retrieval code entities.

Title: "OSS Migration Transition Flow"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Old[""Legacy OSS Config & Search""]
        NL_New[""V3 Filtered & Hybrid Retrieval""]
    end

    subgraph CodeEntitySpace ["Code Entity Space (mem0/memory/)"]
        OldMemory[""Memory.from_config() [docs/open-source/configuration.mdx]()""]
        NewFilters[""filters={...} [docs/migration/oss-v2-to-v3.mdx]()""]
        NewSearch[""Memory.search() [docs/api-reference/memory/search-memories.mdx]()""]
    end

    NL_Old --> OldMemory
    NL_New --> NewFilters
    OldMemory --> NewSearch
```

Sources: [docs/migration/oss-v2-to-v3.mdx:31-41](), [docs/open-source/configuration.mdx:41](), [docs/platform/features/graph-memory.mdx:8]()

## 3. Platform v2 to v3 Migration Guide

Migrating managed platform implementations from v2 to v3 requires updating client initializations, scoping parameters, and response parsing.

### Migration Checklist
1. **SDK Upgrade**: Upgrade the Python or TypeScript SDK to support V3 endpoints [docs/migration/oss-to-platform.mdx:75]().
2. **Refactor Search and Get Filters**: Move entity IDs into a `filters` dictionary parameter [docs/migration/oss-to-platform.mdx:123-124]() for `search()` and `get_all()`.
3. **Pagination Envelopes**: Parse `client.get_all()` responses using the paginated envelope (`count`, `next`, `previous`, `results`) [docs/api-reference/memory/get-memories.mdx:72]().
4. **Parameter Renaming**: Replace `limit=` with `top_k=` across all SDK calls [docs/migration/oss-to-platform.mdx:118]().

Sources: [docs/migration/oss-to-platform.mdx:75-128](), [docs/api-reference/memory/get-memories.mdx:72]()

## 4. Output Format Versioning and SDK Normalization

Mem0 standardizes metadata and timestamp formatting across v3 endpoints while maintaining backward compatibility for core CRUD payloads.

- **Timestamps**: `created_at` and `updated_at` fields are serialized to ISO 8601 strings [docs/api-reference/memory/get-memories.mdx:55-56]().
- **Fused Scores**: Search results return a normalized similarity score between `[0, 1]` [docs/api-reference/memory/search-memories.mdx:7]().
- **Cross-Language Normalization**: Client SDKs handle parameter naming discrepancies between Python (`expiration_date`, `show_expired`) and TypeScript (`expirationDate`, `showExpired`) [docs/api-reference/memory/add-memories.mdx:92](), [docs/api-reference/memory/get-memories.mdx:11]() at the client boundary prior to REST serialization.

Sources: [docs/api-reference/memory/add-memories.mdx:92](), [docs/api-reference/memory/get-memories.mdx:11-56](), [docs/api-reference/memory/search-memories.mdx:7]()

---

# Page: Organizations and Projects

# Organizations and Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/organization/remove-org-member.mdx](docs/api-reference/organization/remove-org-member.mdx)
- [docs/api-reference/organization/update-org-member.mdx](docs/api-reference/organization/update-org-member.mdx)
- [docs/api-reference/organizations-projects.mdx](docs/api-reference/organizations-projects.mdx)
- [docs/api-reference/project/remove-project-member.mdx](docs/api-reference/project/remove-project-member.mdx)
- [docs/api-reference/project/update-project-member.mdx](docs/api-reference/project/update-project-member.mdx)
- [docs/api-reference/project/update-project.mdx](docs/api-reference/project/update-project.mdx)
- [docs/platform/features/async-client.mdx](docs/platform/features/async-client.mdx)
- [docs/platform/features/custom-instructions.mdx](docs/platform/features/custom-instructions.mdx)
- [mem0-ts/src/client/tests/memoryClient.crud.test.ts](mem0-ts/src/client/tests/memoryClient.crud.test.ts)
- [mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts](mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts)
- [mem0-ts/src/client/tests/memoryClient.project.test.ts](mem0-ts/src/client/tests/memoryClient.project.test.ts)
- [mem0-ts/src/client/tests/memoryClient.search.test.ts](mem0-ts/src/client/tests/memoryClient.search.test.ts)
- [mem0/client/project.py](mem0/client/project.py)
- [mem0/client/types.py](mem0/client/types.py)
- [mem0/proxy/main.py](mem0/proxy/main.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_client_entity_guards.py](tests/test_client_entity_guards.py)
- [tests/test_project.py](tests/test_project.py)
- [tests/test_proxy.py](tests/test_proxy.py)

</details>



This page documents the multi-tenancy model, organization and project hierarchy, member management, and project configuration features implemented via `mem0/client/project.py` [mem0/client/project.py:1-210]() and associated client modules.

---

## Multi-Tenancy Model

The Mem0 Platform implements a two-level hierarchy for organizing memories, configuration, and entities. In the hosted platform, tenant contexts are resolved automatically from your API key via the `/v1/ping/` endpoint [mem0/client/main.py:160-173](), [docs/api-reference/organizations-projects.mdx:17-20]().

### Tenant Hierarchy and Code Mapping

Title: "Multi-Tenancy Hierarchy and Code Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        Account["UserAccount"]
        Org["OrganizationBoundary"]
        Proj["ProjectIsolation"]
        Cfg["ProjectSettingsAndDecay"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace - mem0/client/project.py"]
        PC["ProjectConfig"]
        BP["BaseProject"]
        P["Project"]
        AP["AsyncProject"]
        Val["_validate_org_project"]
    end

    Account -->|authenticated_via| PC
    Org -->|sets| PC_Org["org_id"]
    Proj -->|sets| PC_Proj["project_id"]
    Cfg -->|managed_by| P
    
    PC --> BP
    BP --> P
    BP --> AP
    BP --> Val
```

Sources: [mem0/client/project.py:16-31](), [mem0/client/project.py:75-83](), [mem0/client/main.py:118-119]()

### Organization Level
Organizations represent the top-level tenant boundary. Each organization:
- Has a unique `org_id` identifier [mem0/client/project.py:21]().
- Provides billing and access control boundaries [docs/api-reference/organizations-projects.mdx:17-20]().
- Isolates data and configuration from other organizations.

Sources: [mem0/client/project.py:16-25](), [docs/api-reference/organizations-projects.mdx:7-21]()

### Project Level
Projects are logical subdivisions within an organization. Each project:
- Has a unique `project_id` identifier [mem0/client/project.py:22]().
- Maintains independent configuration settings including `custom_instructions`, `agent_custom_instructions`, `custom_categories`, and `multilingual` support [mem0/client/types.py:100-110]().
- Supports **Memory Decay**, a search-time ranking bias enabled via the `decay` field [docs/api-reference/organizations-projects.mdx:121-126]().

Sources: [mem0/client/project.py:16-25](), [mem0/client/types.py:98-110](), [docs/api-reference/organizations-projects.mdx:115-126]()

---

## Client Initialization and Validation

The `BaseProject` class [mem0/client/project.py:28-31]() and its concrete implementations handle the storage and validation of tenant context.

### Project Configuration Object
The `ProjectConfig` class uses Pydantic (`BaseModel`) with `model_config = ConfigDict(validate_assignment=True, extra="forbid")` for strict validation of organization and project identifiers [mem0/client/project.py:16-25]().

### Context Validation Flow and Code Entities

Title: "Project Validation and Initialization Flow"
```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant MC as "MemoryClient"
    participant Ping as "RouteV1Ping"
    participant BP as "BaseProject"
    participant Val as "_validate_org_project"
    
    App->>MC: "MemoryClient(api_key=key)"
    MC->>Ping: "client.get('/v1/ping/')"
    Note over Ping: "Returns org_id, project_id, user_email"
    Ping-->>MC: "Populates org_id & project_id"
    MC->>BP: "Project(client=client, org_id=self.org_id, project_id=self.project_id)"
    App->>BP: "project.get()"
    BP->>Val: "_validate_org_project()"
    Note over Val: "Raises ValueError if org_id or project_id missing"
```

Sources: [mem0/client/project.py:16-83](), [mem0/client/main.py:116-173]()

---

## Project Configuration and Memory Decay

Projects maintain settings that control how memories are extracted and retrieved. A significant capability is the split between user and agent instructions.

### Configuration Parameters

| Parameter | Type | Description | Reference |
| :--- | :--- | :--- | :--- |
| `custom_instructions` | `str` | Guidelines for extracting user-scoped memories. | [mem0/client/types.py:101-102]() |
| `agent_custom_instructions` | `str` | Guidelines for extracting agent-scoped memories (e.g., tool failures). | [mem0/client/types.py:102-104]() |
| `custom_categories` | `list` | Specific labels used for memory classification. | [mem0/client/types.py:105-107]() |
| `multilingual` | `bool` | Toggle for multilingual memory support. | [mem0/client/types.py:110]() |
| `decay` | `bool` | Opt-in search-time ranking bias for recently-used memories. | [docs/api-reference/organizations-projects.mdx:121-126]() |

Sources: [mem0/client/types.py:98-110](), [docs/platform/features/custom-instructions.mdx:98-145]()

### Agent-Specific Extraction
`agent_custom_instructions` is an optional set of extraction rules that applies only to agent-scoped memories [docs/platform/features/custom-instructions.mdx:98-102](). 
- If `user_id` only is passed, `custom_instructions` apply [docs/platform/features/custom-instructions.mdx:141]().
- If `agent_id` is passed, `agent_custom_instructions` apply [docs/platform/features/custom-instructions.mdx:142]().
- If both are passed, agent instructions govern assistant memories while user instructions govern the rest [docs/platform/features/custom-instructions.mdx:143]().

Sources: [docs/platform/features/custom-instructions.mdx:98-145]()

### Memory Decay Implementation
Memory Decay is a ranking feature applied at search time. It does not filter memories but reorders them based on access history [docs/api-reference/organizations-projects.mdx:115-126]().
1. **Ranking Bias**: Boosts recently-used memories and gently dampens stale ones [docs/api-reference/organizations-projects.mdx:123]().
2. **Persistence**: Toggling the `decay` flag has no effect on stored memories, only on how search ranks them [docs/api-reference/organizations-projects.mdx:132]().

Sources: [docs/api-reference/organizations-projects.mdx:115-132]()

---

## Project Management Interface

The platform interaction is governed by the `BaseProject` abstract base class [mem0/client/project.py:28-31](), which defines abstract methods for project operations and helper methods like `_prepare_params` [mem0/client/project.py:85-109]() and `_prepare_org_params` [mem0/client/project.py:110-133]().

### Key Operations

| Method | Description | Implementation Requirement |
| :--- | :--- | :--- |
| `get()` | Retrieve project metadata and config. | [mem0/client/project.py:135-153]() |
| `create()` | Create a new project in the organization. | [mem0/client/project.py:155-174]() |
| `update()` | Update instructions, categories, or decay. | [mem0/client/project.py:176-201]() |
| `delete()` | Irreversibly delete project and all memories. | [mem0/client/project.py:203-218]() |

Sources: [mem0/client/project.py:135-218](), [docs/api-reference/organizations-projects.mdx:52-136]()

### Member Management
Projects support role-based access control for team members [docs/api-reference/organizations-projects.mdx:149-171]():
- **READER**: Can view and search memories [docs/api-reference/organizations-projects.mdx:177]().
- **OWNER**: Full access to settings and member management [docs/api-reference/organizations-projects.mdx:178]().

**Methods:** `add_member()`, `update_member()`, `remove_member()`, and `get_members()` are provided in the project interface [mem0/client/project.py:220-241]().

Sources: [mem0/client/project.py:220-241](), [docs/api-reference/organizations-projects.mdx:149-179]()

---

## Entity Parameter Isolation

To maintain multi-tenant integrity, Mem0 enforces strict separation between top-level entity parameters and search filters.

### Rejection Logic
The `MemoryClient` rejects top-level entity parameters (like `user_id`, `agent_id`, `app_id`, `run_id`) in search and retrieval methods, requiring them to be nested within a `filters` object [tests/test_client.py:72-96]().

### Migration from OSS
When migrating from Open Source to the Platform, users must update their retrieval calls to move entity identifiers into the `filters` dictionary [mem0/client/types.py:38-40](), [tests/test_client.py:101-120]().

| Method | Open Source (OSS) | Platform (Hosted) |
| :--- | :--- | :--- |
| `search()` | `m.search(query, user_id="alex")` | `client.search(query, filters={"user_id": "alex"})` |
| `get_all()` | `m.get_all(user_id="alex")` | `client.get_all(filters={"user_id": "alex"})` |

Sources: [tests/test_client.py:72-120](), [mem0/client/types.py:38-40](), [docs/platform/quickstart.mdx:122-140]()

---

# Page: Webhooks and Events

# Webhooks and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference/events/get-events.mdx](docs/api-reference/events/get-events.mdx)
- [docs/api-reference/memory/add-memories.mdx](docs/api-reference/memory/add-memories.mdx)
- [docs/api-reference/memory/delete-memories.mdx](docs/api-reference/memory/delete-memories.mdx)
- [docs/api-reference/memory/delete-memory.mdx](docs/api-reference/memory/delete-memory.mdx)
- [docs/api-reference/memory/get-memories.mdx](docs/api-reference/memory/get-memories.mdx)
- [docs/api-reference/memory/get-memory.mdx](docs/api-reference/memory/get-memory.mdx)
- [docs/api-reference/memory/history-memory.mdx](docs/api-reference/memory/history-memory.mdx)
- [docs/api-reference/memory/search-memories.mdx](docs/api-reference/memory/search-memories.mdx)
- [docs/api-reference/memory/update-memory.mdx](docs/api-reference/memory/update-memory.mdx)
- [docs/changelog/highlights.mdx](docs/changelog/highlights.mdx)
- [docs/changelog/platform.mdx](docs/changelog/platform.mdx)
- [docs/migration/oss-v2-to-v3.mdx](docs/migration/oss-v2-to-v3.mdx)
- [docs/migration/platform-v2-to-v3.mdx](docs/migration/platform-v2-to-v3.mdx)
- [docs/open-source/configuration.mdx](docs/open-source/configuration.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



This page documents the webhook system and event tracking capabilities of the Mem0 managed platform. Webhooks enable real-time notifications when memory operations occur, allowing your application to react to memory changes asynchronously. Event tracking provides visibility into the processing lifecycle of memory operations.

## Overview

The Mem0 Platform provides two complementary systems for monitoring and reacting to memory operations:

1. **Webhooks** - HTTP callbacks that push notifications to your application when specified events occur.
2. **Events** - A queryable log of all memory operations with status tracking and performance metrics.

Both systems are **project-scoped**: webhooks are configured per-project and only receive events from that project. Project context is resolved automatically from your API key via the `/v1/ping/` endpoint during client initialization [mem0/client/main.py:163-173]().

**Key Characteristics:**
- **Asynchronous Processing**: Memory operations like `add()` run in the background (v3 API), with events tracking their lifecycle [docs/platform/quickstart.mdx:90-117]().
- **Stateful Tracking**: Events maintain status through states such as `PENDING`, `RUNNING`, `FAILED`, and `SUCCEEDED`.
- **Real-time Notifications**: Webhooks deliver event notifications via HTTP POST within seconds.
- **Project Isolation**: All webhook and event data respects organization/project boundaries [mem0/client/project.py:102-104]().

**Implementation:**
- Webhook management is supported via the TypeScript SDK through `Webhook` interfaces and specific payload types [mem0-ts/src/client/mem0.types.ts:198-220]().
- Event types are strictly typed in the TypeScript SDK via the `WebhookEvent` enum [mem0-ts/src/client/mem0.types.ts:191-196]().

Sources: [mem0/client/main.py:163-173](), [mem0/client/project.py:102-104](), [mem0-ts/src/client/mem0.types.ts:191-220](), [docs/platform/quickstart.mdx:90-117]()

## System Architecture

The following architecture diagrams bridge the natural language operational space to the concrete code entities (`MemoryClient`, `WebhookCreatePayload`, `/v3/memories/add/`, and `WebhookEvent`) used across the repository.

### Webhook Registration and Event Flow

Title: "Webhook Registration and Event Flow"
```mermaid
flowchart TB
    subgraph ClientApp["ClientApplication"]
        App["ApplicationCode"]
        WebhookEndpoint["WebhookEndpoint<br/>(HTTPS URL)"]
    end
    
    subgraph Mem0Platform["Mem0PlatformAPI"]
        MemClient["MemoryClient<br/>[mem0/client/main.py:82]"]
        AddMethod["client.add()<br/>[mem0/client/main.py:184]"]
        
        MemoriesAPI["POST /v3/memories/add/<br/>[docs/api-reference/memory/add-memories.mdx:4]"]
        WebhooksAPI["POST /v1/webhooks/"]
        EventsAPI["GET /v1/events/"]
        
        EventQueue["EventProcessingQueue"]
        WebhookDispatcher["WebhookDispatcher"]
    end
    
    subgraph EventLifecycle["EventLifecycleStates"]
        Pending["PENDING"]
        Running["RUNNING"]
        Complete["SUCCEEDED<br/>FAILED"]
    end
    
    App -->|"1. Register webhook"| WebhooksAPI
    
    App -->|"2. Create memory"| AddMethod
    AddMethod -->|"POST"| MemoriesAPI
    MemoriesAPI --> Pending
    
    Pending --> EventQueue
    EventQueue --> Running
    Running --> Complete
    
    Complete -->|"Filter by eventTypes"| WebhookDispatcher
    WebhookDispatcher -->|"POST payload"| WebhookEndpoint
    
    App -->|"3. Query status"| EventsAPI
```
Sources: [mem0/client/main.py:82-184](), [docs/api-reference/memory/add-memories.mdx:4](), [mem0-ts/src/client/mem0.types.ts:198-220]()

### Event Processing Architecture

Title: "Event Processing Architecture"
```mermaid
flowchart LR
    subgraph MemoryOps["MemoryOperationsSDK"]
        clientAdd["MemoryClient.add()<br/>→ POST /v3/memories/add/<br/>[mem0/client/main.py:184]"]
        clientUpdate["MemoryClient.update()<br/>→ PUT /v1/memories/{id}/<br/>[mem0-ts/src/client/tests/memoryClient.crud.test.ts:169]"]
        AutoCat["AutoCategorization"]
    end
    
    subgraph EventStore["EventStoreDatabase"]
        EventRec["EventRecord"]
        EventFlds["id: UUID<br/>event_type: string<br/>status: enum<br/>payload: object<br/>results: array"]
    end
    
    subgraph WebhookTargets["RegisteredWebhooks"]
        WH1["WebhookA<br/>WebhookEvent.MEMORY_ADDED<br/>[mem0-ts/src/client/mem0.types.ts:192]"]
        WH2["WebhookB<br/>WebhookEvent.MEMORY_UPDATED<br/>[mem0-ts/src/client/mem0.types.ts:193]"]
        WH3["WebhookC<br/>WebhookEvent.MEMORY_CATEGORIZED<br/>[mem0-ts/src/client/mem0.types.ts:195]"]
    end
    
    clientAdd -->|"event_type: memory_add"| EventRec
    clientUpdate -->|"event_type: memory_update"| EventRec
    AutoCat -->|"event_type: memory_categorize"| EventRec
    
    EventRec --> EventFlds
    
    EventFlds -->|"Filter match"| WH1
    EventFlds -->|"Filter match"| WH2
    EventFlds -->|"Filter match"| WH3
```
Sources: [mem0/client/main.py:184](), [mem0-ts/src/client/mem0.types.ts:191-196](), [mem0-ts/src/client/tests/memoryClient.crud.test.ts:169]()

## Event Types and Lifecycle

### Supported Event Types

The Platform supports the following event types, defined in the SDKs:

| Event Type (Code) | Enum Name | Description |
|-------------------|-----------|-------------|
| `memory_add` | `MEMORY_ADDED` | Memory creation via `client.add()` [mem0-ts/src/client/mem0.types.ts:192]() |
| `memory_update` | `MEMORY_UPDATED` | Memory modification via `client.update()` [mem0-ts/src/client/mem0.types.ts:193]() |
| `memory_delete` | `MEMORY_DELETED` | Memory removal via `client.delete()` [mem0-ts/src/client/mem0.types.ts:194]() |
| `memory_categorize` | `MEMORY_CATEGORIZED` | Async categorization process [mem0-ts/src/client/mem0.types.ts:195]() |

Sources: [mem0-ts/src/client/mem0.types.ts:191-196]()

### Event Lifecycle States

Events transition through a defined lifecycle with status tracking. In the SDK, the `Event` enum describes the operation type associated with the memory result [mem0-ts/src/client/mem0.types.ts:107-112]():

- **ADD**: New memory content was extracted and stored.
- **UPDATE**: Existing memory was modified.
- **DELETE**: Memory was removed.
- **NOOP**: No changes were made (e.g., duplicate information).

Sources: [mem0-ts/src/client/mem0.types.ts:107-112]()

## Webhook Management

### Creating Webhooks

Webhooks are created by providing a URL, a descriptive name, and a list of event types to subscribe to. The `WebhookCreatePayload` defines the structure for this operation [mem0-ts/src/client/mem0.types.ts:209-213]().

**TypeScript Example:**
```typescript
import MemoryClient, { WebhookEvent } from 'mem0ai';

const client = new MemoryClient({ apiKey: 'your-api-key' });

// Configuration via WebhookCreatePayload
const webhook = await client.createWebhook({
  name: "My Memory Webhook",
  url: "https://example.com/webhook",
  eventTypes: [WebhookEvent.MEMORY_ADDED, WebhookEvent.MEMORY_UPDATED]
});
```
Sources: [mem0-ts/src/client/mem0.types.ts:209-213]()

### Retrieving and Updating Webhooks

The system allows for full CRUD operations on webhooks. The `Webhook` interface represents the registered configuration [mem0-ts/src/client/mem0.types.ts:198-207]().

| Field | Type | Description |
|-------|------|-------------|
| `webhookId` | string | Unique identifier for the webhook [mem0-ts/src/client/mem0.types.ts:199]() |
| `url` | string | The target HTTPS endpoint [mem0-ts/src/client/mem0.types.ts:201]() |
| `isActive` | boolean | Toggle for enabling/disabling notifications [mem0-ts/src/client/mem0.types.ts:205]() |
| `eventTypes` | WebhookEvent[] | List of subscribed events [mem0-ts/src/client/mem0.types.ts:206]() |

**Update Payload**: Uses `WebhookUpdatePayload`, which allows partial updates to the webhook configuration including the `webhookId` of the target [mem0-ts/src/client/mem0.types.ts:215-220]().

Sources: [mem0-ts/src/client/mem0.types.ts:198-207](), [mem0-ts/src/client/mem0.types.ts:215-220]()

## Webhook Payload Formats

When an operation completes, the Platform sends a POST request to your URL.

### Memory Operation Payloads
The payload includes details about the memory affected. The structure mirrors the `Memory` interface in the SDK, containing fields like `id`, `memory`, `userId`, and `metadata` [mem0-ts/src/client/mem0.types.ts:114-133]().

```json
{
  "id": "memory_uuid",
  "memory": "User is a vegetarian and allergic to nuts",
  "userId": "user123",
  "event": "ADD",
  "categories": ["health", "diet"],
  "metadata": {
    "source": "chat_interaction"
  }
}
```
Sources: [mem0-ts/src/client/mem0.types.ts:114-133]()

### Webhook Security and Best Practices

1. **HTTPS Enforcement**: Only `https://` URLs should be used for webhook endpoints to ensure data in transit is encrypted.
2. **Validation**: Verify requests using the `Authorization` header if your endpoint is protected.
3. **Error Handling**: The SDK includes comprehensive error handling for API interactions, utilizing `api_error_handler` in Python [mem0/client/main.py:183]() and custom exception mapping in TypeScript [mem0-ts/src/client/mem0.ts:37]().
4. **Telemetry**: Client initialization and events are tracked via `captureClientEvent` to monitor SDK usage and performance [mem0-ts/src/client/mem0.ts:188-192]().

Sources: [mem0-ts/src/client/mem0.types.ts:114-133](), [mem0/client/main.py:183](), [mem0-ts/src/client/mem0.ts:37](), [mem0-ts/src/client/mem0.ts:188-192]()

---

# Page: Memory Export and Dream Consolidation

# Memory Export and Dream Consolidation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



Purpose and scope: This technical document covers the Mem0 memory export schemas, asynchronous export workflows, and the Dream API (encompassing configuration, runs, execution statistics, previews, and memory sources) for managed platform deployments.

---

## 1. Memory Export Architecture

Memory Export is a structured data extraction system that transforms unstructured memories into typed, schema-conformant data structures. This feature allows applications to retrieve memories in a format defined by JSON schemas, enabling type-safe integration with downstream systems and data portability.

The Memory Export system operates as an asynchronous job-based service that:
1. Accepts a JSON schema definition.
2. Retrieves memories matching optional filters.
3. Transforms and structures data conforming to the schema using LLM-based extraction.
4. Returns typed results via a polling-based retrieval mechanism.

Sources: [docs/platform/features/memory-export.mdx](), [mem0-ts/src/client/mem0.types.ts:229-238]()

---

## 2. Export Workflow

The following diagram illustrates the interaction between the SDK and the Platform API during an export lifecycle.

**Memory Export Request and Retrieval Lifecycle**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MemoryClient (SDK)"
    participant API as "POST /v1/exports/"
    participant Worker as "Platform Export Worker"
    participant GetAPI as "POST /v1/exports/get/"
    
    App->>Client: "createMemoryExport(schema, filters, exportInstructions)"
    Client->>API: "POST /v1/exports/"
    Note over API: "Validate Schema & Filters"
    API->>Worker: "Queue Extraction Job"
    API-->>Client: "200 OK + export_id"
    Client-->>App: "Export ID"
    
    Note over Worker: "1. Fetch memories based on filters<br/>2. Apply export_instructions<br/>3. Structure data into schema"
    
    loop Polling
        App->>Client: "getMemoryExport(memoryExportId)"
        Client->>GetAPI: "POST /v1/exports/get/"
        alt Status: Completed
            GetAPI-->>Client: "200 OK + Structured Data"
            Client-->>App: "Data Object"
        else Status: Processing
            GetAPI-->>Client: "202 Accepted / Processing Message"
        end
    end
```

Sources: [docs/platform/features/memory-export.mdx](), [mem0-ts/src/client/mem0.ts:577-611](), [mem0-ts/src/client/mem0.types.ts:229-244]()

---

## 3. Creating and Retrieving Exports

### Endpoint: `POST /v1/exports/`

The export creation endpoint accepts a schema, filters, and optional instructions. In the SDKs, this is handled by the `CreateMemoryExportPayload` interface in TypeScript [mem0-ts/src/client/mem0.types.ts:234-238]() and corresponding methods in Python [mem0/client/main.py]().

**Request Parameters**:

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `schema` | object | Yes | JSON schema defining export structure (Pydantic-compatible) [mem0-ts/src/client/mem0.types.ts:235-235](). |
| `filters` | object | Yes | Entity filters (`user_id`, `agent_id`, `app_id`, `run_id`) [mem0-ts/src/client/mem0.types.ts:236-236](). |
| `export_instructions` | string | No | Custom natural language instructions for the extraction process [mem0-ts/src/client/mem0.types.ts:237-237](). |

### Endpoint: `POST /v1/exports/get/`

Once an export job is complete, results are retrieved via the `get` endpoint using client functions defined in `MemoryClient` [mem0-ts/src/client/mem0.ts:595-611]() and `GetMemoryExportPayload` [mem0-ts/src/client/mem0.types.ts:240-244]().

Sources: [docs/platform/features/memory-export.mdx](), [mem0-ts/src/client/mem0.ts:577-611]()

---

## 4. Dream Consolidation API

The Dream API automates background memory consolidation, organizing raw conversational logs into synthesized, deduplicated long-term memory structures. It runs scheduled or manual consolidation "runs" that compute statistics, generate previews, and pull memory sources.

### Dream Subsystems and Configuration

The Dream system is governed by a project-level configuration that determines how frequently consolidation runs occur, consolidation prompts, and retention rules.

| Endpoint / Route | Method | Description |
| :--- | :--- | :--- |
| `/v1/dream/config/` | GET / PATCH | Retrieve or update Dream consolidation parameters and schedules. |
| `/v1/dream/runs/` | GET | List execution runs and status of dream consolidation cycles. |
| `/v1/dream/stats/` | GET | Aggregate metrics on consolidated vs. raw memories. |
| `/v1/dream/preview/` | POST | Preview consolidation output before committing changes. |
| `/v1/dream/sources/` | GET | Inspect underlying memory sources feeding a dream run. |

Sources: [docs/openapi.json](), [mem0-ts/src/client/mem0.ts:1-50]()

---

## 5. Code Entity Mapping & Data Flow

The following diagrams bridge natural language concepts to concrete code entities in Python and TypeScript SDKs.

**Natural Language to Code Entity Space: Export & Dream**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Export[""Export Memories as JSON Schema""]
        NL_Dream[""Consolidate Background Memories (Dream)""]
    end

    subgraph "PythonSDKSpace"
        PY_CreateExport[""MemoryClient.create_memory_export()""]
        PY_GetExport[""MemoryClient.get_memory_export()""]
        PY_AsyncClient[""AsyncMemoryClient""]
    end

    subgraph "TypeScriptSDKSpace"
        TS_CreateExport[""MemoryClient.createMemoryExport()""]
        TS_GetExport[""MemoryClient.getMemoryExport()""]
    end

    subgraph "PlatformAPISpace"
        API_Exports[""POST /v1/exports/""]
        API_DreamConfig[""GET/PATCH /v1/dream/config/""]
        API_DreamRuns[""GET /v1/dream/runs/""]
    end

    NL_Export --> PY_CreateExport
    NL_Export --> TS_CreateExport
    PY_CreateExport --> API_Exports
    TS_CreateExport --> API_Exports

    NL_Dream --> PY_AsyncClient
    PY_AsyncClient --> API_DreamConfig
    PY_AsyncClient --> API_DreamRuns
```
Sources: [mem0-ts/src/client/mem0.ts:577-611](), [docs/openapi.json]()

**Dream Subsystem Data Flow**
```mermaid
graph TB
    subgraph "ClientSpace"
        ClientApp[""MemoryClient / Application""]
    end

    subgraph "APIGatewaySpace"
        Router[""FastAPI Router (api/v1/dream)""]
    end

    subgraph "EngineSpace"
        ConfigManager[""DreamConfigManager""]
        WorkerPool[""DreamConsolidationWorker""]
        VectorBackend[""VectorStore / EntityStore""]
    end

    ClientApp -->|"PATCH /v1/dream/config/"| Router
    ClientApp -->|"POST /v1/dream/preview/"| Router
    Router --> ConfigManager
    Router --> WorkerPool
    WorkerPool -->|"Fetch raw memories"| VectorBackend
    WorkerPool -->|"Synthesize & Deduplicate"| VectorBackend
```
Sources: [docs/openapi.json](), [mem0-ts/src/client/mem0.ts:1-219]()

---

## 6. Best Practices

*   **Conflict Resolution**: Use `export_instructions` to define how the system should handle contradictory memories during exports [mem0-ts/src/client/mem0.types.ts:237-237]().
*   **Export Data Expiration**: Exported structured data expires after 7 days; persist results in your own database immediately upon job completion [docs/platform/features/memory-export.mdx]().
*   **Dream Previews**: Always test new consolidation prompts via `/v1/dream/preview/` before updating global project dream configurations.
*   **Polling Strategy**: Implement exponential backoff when polling `getMemoryExport` or checking `/v1/dream/runs/` to prevent rate limit exhaustion [mem0-ts/src/client/mem0.ts:595-611]().

Sources: [mem0-ts/src/client/mem0.types.ts:229-244](), [mem0-ts/src/client/mem0.ts:577-611]()

---

# Page: User Profiles

# User Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [cli/node/package.json](cli/node/package.json)
- [cli/node/pnpm-lock.yaml](cli/node/pnpm-lock.yaml)
- [cli/node/src/config.ts](cli/node/src/config.ts)
- [cli/node/src/telemetry.ts](cli/node/src/telemetry.ts)
- [cli/node/telemetry-sender.cjs](cli/node/telemetry-sender.cjs)
- [cli/python/pyproject.toml](cli/python/pyproject.toml)
- [cli/python/src/mem0_cli/__init__.py](cli/python/src/mem0_cli/__init__.py)
- [cli/python/src/mem0_cli/config.py](cli/python/src/mem0_cli/config.py)
- [cli/python/src/mem0_cli/telemetry.py](cli/python/src/mem0_cli/telemetry.py)
- [cli/python/src/mem0_cli/telemetry_sender.py](cli/python/src/mem0_cli/telemetry_sender.py)
- [cli/python/tests/test_agent_mode.py](cli/python/tests/test_agent_mode.py)
- [cli/python/tests/test_config.py](cli/python/tests/test_config.py)
- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/changelog/sdk.mdx](docs/changelog/sdk.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



This page documents the Platform user profiles subsystem in Mem0. The user profiles feature provides a structured, always-current JSON summary of an individual user, shaped by a user-configured JSON Schema and populated by an LLM parsing that user's historical memories.

---

## 1. Profiles Subsystem Overview and Client Methods

The profiles subsystem is exposed via the hosted platform clients (`MemoryClient` and `AsyncMemoryClient` in Python, and `MemoryClient` in TypeScript). It enables applications to maintain aggregated profile states asynchronously.

Key client capabilities include:
- `get_profile()`: Retrieves the current generated profile for an entity.
- `generate_profile()`: Triggers an asynchronous background job to build or refresh a user profile based on current memories and schema constraints.
- `sample_profiles()`: Fetches sample profile structures or population examples for testing and schema bootstrapping.
- `get_profile_job()`: Polls the status of an active profile generation job (`ProfileJobStatus`).
- `get_profile_settings()` / `update_profile_settings()`: Manages configuration settings, including project-wide enabling flags and per-entity schema definitions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserHistoryAndMemories"] -->| "SummarizeIntoJSONSchema" | B["StructuredUserProfile"]
    end

    subgraph "CodeEntitySpace"
    C["MemoryClient.generate_profile"] --> D["PROFILE_JOBS_PATH"]
    E["MemoryClient.get_profile_settings"] --> F["PROFILE_SETTINGS_PATH"]
    G["_profile_settings_payload"] --> F
    end

    A -.-> C
    B -.-> C
```

Sources: `mem0/client/main.py:44-79`, `mem0-ts/src/client/mem0.ts:130-132`, `docs/changelog/sdk.mdx:22-30`

---

## 2. Profile Settings and JSON Schemas

Profile generation relies on project-wide toggles and entity-specific settings. Settings are synchronized with the platform via `PROFILE_SETTINGS_PATH` (`/v2/profiles/settings/`) [mem0/client/main.py:45]().

The helper function `_profile_settings_payload()` constructs the request body expected by the platform backend [mem0/client/main.py:51-78]():

```python
def _profile_settings_payload(
    enabled: Optional[bool],
    schema: Any = _UNSET,
    custom_instructions: Any = _UNSET,
) -> Dict[str, Any]:
    ...
```

- **`enabled`**: Project-wide boolean flag indicating whether profile generation is active.
- **`schema`**: A JSON Schema object nested under `entities.user` that defines the target shape of the generated user profile [mem0/client/main.py:70-78]().
- **`custom_instructions`**: Optional guidance text directing the LLM on how to extract and format profile attributes.
- **`_UNSET` vs `None`**: An unset parameter leaves the existing server-side field untouched, whereas an explicit `None` clears the configuration [mem0/client/main.py:63]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["ProjectSettingsAndCustomInstructions"] -->| "DefineShape" | B["JSONSchemaDefinition"]
    end

    subgraph "CodeEntitySpace"
    C["_profile_settings_payload"] --> D["PROFILE_SETTINGS_PATH"]
    E["ProfileSettingsResponse"] --> F["MemoryClient"]
    end

    B -.-> C
```

Sources: `mem0/client/main.py:45-79`, `mem0-ts/src/client/mem0.types.ts:245-255`

---

## 3. Asynchronous Profile Jobs and Idempotency Keys

Because profile generation involves LLM inference over potentially large sets of memories, generation runs asynchronously via background jobs.

- **Job Route**: `PROFILE_JOBS_PATH = "/v2/profiles/jobs/"` [mem0/client/main.py:44](), [mem0-ts/src/client/mem0.ts:130-132]().
- **Idempotency Keys**: Every job creation request (`POST`) accepts an `idempotency_key`. Passing a consistent key across retries ensures that dropped client connections or timeouts do not spawn duplicate background jobs [docs/changelog/sdk.mdx:22-30]().
- **Status Tracking**: The response returns a job object containing a `ProfileJobStatus` (such as `succeeded`, `failed`, or `pending`), ensuring callers can poll safely until the structured profile payload is finalized [mem0-ts/src/client/mem0.types.ts:245-255]().

Sources: `mem0/client/main.py:44`, `mem0-ts/src/client/mem0.ts:130-132`, `mem0-ts/src/client/mem0.types.ts:245-255`, `docs/changelog/sdk.mdx:22-30`

---

## 4. API Reference and Endpoints

The profile operations map directly to REST endpoints under the platform API:

| Operation | HTTP Method | Endpoint Path | Description |
| :--- | :--- | :--- | :--- |
| **Get Profile** | `GET` | `/v2/profiles/` | Retrieves the current profile for a given user entity. |
| **Generate Profile** | `POST` | `/v2/profiles/jobs/` | Triggers an asynchronous profile generation job. |
| **Get Job Status** | `GET` | `/v2/profiles/jobs/{job_id}/` | Polls the status and result of a generation job (`ProfileJobStatus`). |
| **Sample Profiles** | `GET` | `/v2/profiles/sample/` | Returns sample schema-compliant profiles for testing. |
| **Get Settings** | `GET` | `/v2/profiles/settings/` | Retrieves project profile settings and entity schemas. |
| **Update Settings** | `PUT` | `/v2/profiles/settings/` | Updates project settings and user schemas via `_profile_settings_payload`. |

```mermaid
sequenceDiagram
    participant Client as "MemoryClient"
    participant API as "PlatformAPI"
    participant Worker as "ProfileGenerationWorker"

    Client->>API: POST /v2/profiles/jobs/ (Idempotency-Key)
    API-->>Client: 202 Accepted (JobResponse)
    loop Polling
        Client->>API: GET /v2/profiles/jobs/{job_id}/
        API-->>Client: 200 OK (Status: pending / succeeded)
    end
    Worker->>API: Persist Generated Profile JSON
    Client->>API: GET /v2/profiles/?user_id=...
    API-->>Client: 200 OK (ProfileResponse)
```

Sources: `mem0/client/main.py:44-79`, `mem0-ts/src/client/mem0.types.ts:245-255`, `docs/changelog/sdk.mdx:22-30`

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/package.json](mem0-ts/package.json)
- [mem0-ts/pnpm-lock.yaml](mem0-ts/pnpm-lock.yaml)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0-ts/src/oss/package.json](mem0-ts/src/oss/package.json)
- [mem0-ts/src/oss/src/config/manager.ts](mem0-ts/src/oss/src/config/manager.ts)
- [mem0-ts/src/oss/src/index.ts](mem0-ts/src/oss/src/index.ts)
- [mem0-ts/src/oss/src/types/index.ts](mem0-ts/src/oss/src/types/index.ts)
- [mem0-ts/src/oss/src/utils/factory.ts](mem0-ts/src/oss/src/utils/factory.ts)
- [mem0-ts/src/oss/tests/config-manager.test.ts](mem0-ts/src/oss/tests/config-manager.test.ts)
- [mem0-ts/src/oss/tests/factory.unit.test.ts](mem0-ts/src/oss/tests/factory.unit.test.ts)
- [mem0-ts/src/oss/tests/vector-stores-compat.test.ts](mem0-ts/src/oss/tests/vector-stores-compat.test.ts)
- [mem0-ts/tsup.config.ts](mem0-ts/tsup.config.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



This page provides an overview of the Mem0 client SDKs available for Python and TypeScript/JavaScript. It covers installation, package structure, deployment modes, and core usage patterns. As a parent page, it summarizes high-level concepts and links to detailed child pages for complete API references and advanced configuration.

For in-depth documentation, see:
- [Python SDK](#8.1) — Comprehensive Python SDK documentation: `MemoryClient`, `AsyncMemoryClient`, `Memory`, `AsyncMemory`, and typed option models.
- [TypeScript/JavaScript SDK](#8.2) — TypeScript SDK documentation: `mem0ai` package, client and OSS modes, build/tsup entrypoints, and type definitions [mem0-ts/package.json:1-32](), [mem0-ts/tsup.config.ts:54-72]().
- [Vercel AI SDK Provider](#8.3) — Integration documentation for `@mem0/vercel-ai-provider`, `createMem0`, and memory-enhanced LLM calls.
- [SDK Testing and Release Process](#8.4) — Documentation for the TypeScript SDK Jest/integration test harness, CI workflows, and release cadences.

Sources: [mem0-ts/package.json:1-32](), [mem0-ts/tsup.config.ts:54-72]()

---

## Installation and Package Structure

Both SDKs are distributed via standard package managers and support distinct entrypoints for hosted Platform mode and self-hosted Open Source (OSS) mode.

### Python SDK
- **Package**: `mem0ai`
- **Requirements**: Python 3.10 or higher [cli/python/pyproject.toml:11-11]().
- **Installation**:
  ```bash
  pip install mem0ai
  ```

### TypeScript/JavaScript SDK
- **Package**: `mem0ai`
- **Requirements**: Node.js 18 or higher [cli/node/package.json:18-20]().
- **Installation**:
  ```bash
  npm install mem0ai
  ```
- **Build Configuration**: Configured via `tsup` with dual entrypoints for the managed client (`src/client/index.ts`) and OSS mode (`src/oss/src/index.ts`) [mem0-ts/tsup.config.ts:54-72]().

### Diagram: SDK Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        PlatformSvc["Hosted Mem0 Platform Service"]
        LocalEngine["Self-Hosted Memory Engine"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PyClient["MemoryClient class<br/>mem0/client/main.py"]
        PyMemory["Memory class<br/>mem0/memory/main.py"]
        TSClient["MemoryClient class<br/>mem0-ts/src/client/mem0.ts"]
        TSMemory["Memory class<br/>mem0-ts/src/oss/src/memory/index.ts"]
        Factory["EmbedderFactory / LLMFactory<br/>mem0-ts/src/oss/src/utils/factory.ts"]
    end

    PlatformSvc -->|"REST API"| PyClient
    PlatformSvc -->|"REST API"| TSClient
    LocalEngine -->|"In-Process"| PyMemory
    LocalEngine -->|"In-Process"| TSMemory
    TSMemory --> Factory
```
Sources: [mem0/client/main.py:1-40](), [mem0-ts/src/client/mem0.ts:196-219](), [mem0-ts/src/oss/src/utils/factory.ts:76-154](), [mem0-ts/tsup.config.ts:54-72]()

---

## Deployment Modes

The SDKs support two primary usage modes depending on your architecture:

1. **Platform Mode**: Connects to the hosted Mem0 Platform REST API via `MemoryClient` using an API key for authentication [docs/platform/quickstart.mdx:47-69](). This offloads extraction pipelines, vector indexing, and graph memory management to the managed service.
2. **OSS Mode**: Runs the complete memory system locally using the `Memory` or `AsyncMemory` classes, driven by local configuration (`MemoryConfig`) mapping to specific LLM, embedder, and vector store providers [mem0-ts/src/oss/src/types/index.ts:133-156]().

### Mode Comparison Table

| Feature | Platform Mode | OSS Mode |
|:---|:---|:---|
| **Authentication** | Managed API Key | Local Provider Credentials / Keys |
| **Initialization** | `MemoryClient({ apiKey: "..." })` [docs/platform/quickstart.mdx:47-69]() | `Memory(config: MemoryConfig)` [mem0-ts/src/oss/src/types/index.ts:133-156]() |
| **Component Control** | Managed by Hosted Service | Explicit Factory & Config Injection [mem0-ts/src/oss/src/utils/factory.ts:76-154]() |
| **Identity Scoping** | `userId`, `agentId`, `appId`, `runId` [mem0-ts/src/client/mem0.types.ts:2-7]() | `user_id`, `agent_id`, `run_id` [mem0-ts/src/oss/src/types/index.ts:170-175]() |

Sources: [docs/platform/quickstart.mdx:47-69](), [mem0-ts/src/oss/src/types/index.ts:133-156](), [mem0-ts/src/oss/src/utils/factory.ts:76-154](), [mem0-ts/src/client/mem0.types.ts:2-7]()

### Diagram: Build and Entrypoint Flow

```mermaid
graph LR
    subgraph Sources["Source Code Space"]
        SrcClient["src/client/index.ts"]
        SrcOSS["src/oss/src/index.ts"]
    end

    subgraph Build["Build System"]
        Tsup["tsup bundler<br/>mem0-ts/tsup.config.ts"]
    end

    subgraph Artifacts["Distribution Artifacts"]
        DistMain["dist/index.js / mjs"]
        DistOSS["dist/oss/index.js / mjs"]
    end

    SrcClient --> Tsup
    SrcOSS --> Tsup
    Tsup --> DistMain
    Tsup --> DistOSS
```
Sources: [mem0-ts/tsup.config.ts:54-72](), [mem0-ts/package.json:18-29]()

---

## Core API Consistency

Both SDKs expose unified methods for interacting with memory across both deployment modes:

- `add(messages, options)`: Extracts and records durable facts from message history [docs/platform/quickstart.mdx:71-118]().
- `search(query, options)`: Performs semantic, keyword, or hybrid retrieval over stored memories [docs/platform/quickstart.mdx:120-183]().
- `get(memoryId)`: Retrieves a specific memory record by its unique identifier.
- `getAll(options)`: Lists memories with optional pagination and filtering [mem0-ts/src/client/mem0.types.ts:38-47]().
- `update(memoryId, text, options)`: Updates an existing memory's content or metadata [mem0-ts/src/client/mem0.types.ts:153-156]().
- `delete(memoryId, options)`: Removes a single memory item [mem0-ts/src/client/mem0.types.ts:51-58]().
- `history(memoryId)`: Accesses audit trails and revision history for a memory record [mem0-ts/src/client/mem0.types.ts:140-151]().

For complete typed option models, asynchronous wrappers (`AsyncMemoryClient`, `AsyncMemory`), and language-specific design patterns, refer to the child documentation pages.

Sources: [docs/platform/quickstart.mdx:71-183](), [mem0-ts/src/client/mem0.types.ts:38-156]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/api-reference/organizations-projects.mdx](docs/api-reference/organizations-projects.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/features/async-client.mdx](docs/platform/features/async-client.mdx)
- [docs/platform/features/custom-instructions.mdx](docs/platform/features/custom-instructions.mdx)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.crud.test.ts](mem0-ts/src/client/tests/memoryClient.crud.test.ts)
- [mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts](mem0-ts/src/client/tests/memoryClient.entityGuards.test.ts)
- [mem0-ts/src/client/tests/memoryClient.project.test.ts](mem0-ts/src/client/tests/memoryClient.project.test.ts)
- [mem0-ts/src/client/tests/memoryClient.search.test.ts](mem0-ts/src/client/tests/memoryClient.search.test.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0/client/main.py](mem0/client/main.py)
- [mem0/client/project.py](mem0/client/project.py)
- [mem0/client/types.py](mem0/client/types.py)
- [mem0/proxy/main.py](mem0/proxy/main.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_client_entity_guards.py](tests/test_client_entity_guards.py)
- [tests/test_project.py](tests/test_project.py)
- [tests/test_proxy.py](tests/test_proxy.py)

</details>



The Python SDK provides programmatic access to the Mem0 memory layer for AI applications. It supports both self-hosted Open Source (OSS) deployments via `Memory` and `AsyncMemory`, and cloud-hosted Platform deployments via `MemoryClient` and `AsyncMemoryClient`, backed by typed option models.

Sources: [mem0/memory/main.py:1-82](), [mem0/client/main.py:1-82](), [mem0/client/types.py:1-110]()

## Installation

Install the SDK using pip:

```bash
pip install mem0ai
```

The package name is `mem0ai`. Advanced features such as specialized vector stores or embeddings require optional dependencies specified in project configurations.

Sources: [docs/platform/quickstart.mdx:23-29]()

## SDK Architecture & Code Entity Mapping

The SDK is bifurcated into OSS local memory engines and Platform REST API clients.

Diagram: Natural Language Space to Code Entity Space (SDK Architecture)
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["Developer / AI Agent"]
        Msg["Conversation Messages"]
        Query["Search Query"]
    end

    subgraph "Code_Entity_Space_Python_SDK"
        subgraph "OSS_Implementation"
            Memory["class Memory [mem0/memory/main.py]"]
            AsyncMemory["class AsyncMemory [mem0/memory/main.py]"]
        end
        
        subgraph "Platform_Implementation"
            MemoryClient["class MemoryClient [mem0/client/main.py]"]
            AsyncMemoryClient["class AsyncMemoryClient [mem0/client/main.py]"]
        end

        subgraph "Core_Storage_and_Factories"
            SQLite["class SQLiteManager [mem0/memory/storage.py]"]
            Factories["Factories [mem0/utils/factory.py]"]
        end
    end

    User -->|calls| Memory
    User -->|calls| MemoryClient
    Memory -->|manages| SQLite
    Memory -->|instantiates| Factories
    MemoryClient -->|requests| API["https://api.mem0.ai"]
```

Sources: [mem0/memory/main.py:209-243](), [mem0/client/main.py:82-160](), [mem0/memory/storage.py:11-19](), [mem0/utils/factory.py:62-67]()

## Core Classes

### Memory & AsyncMemory (Open Source)
The `Memory` and `AsyncMemory` classes provide local synchronous and asynchronous execution for self-hosted deployments. They orchestrate LLMs, embedders, and vector stores directly.

*   **Initialization:** Validates configurations via `MemoryConfig` and initializes providers via `EmbedderFactory`, `LlmFactory`, and `VectorStoreFactory`. [mem0/memory/main.py:209-243]()
*   **Storage:** Persists message logs and history audit trails using `SQLiteManager`. [mem0/memory/storage.py:11-19]()
*   **Lifecycle:** Implements `reset()` to purge vector collections and clear internal SQLite tables. [tests/test_memory.py:125-165]()

Sources: [mem0/memory/main.py:209-315](), [mem0/memory/storage.py:11-148](), [tests/test_memory.py:23-33]()

### MemoryClient & AsyncMemoryClient (Platform)
The `MemoryClient` and `AsyncMemoryClient` classes handle communication with the managed Mem0 Platform REST API.

*   **Authentication:** Requires an `api_key` or fallback to the `MEM0_API_KEY` environment variable. [mem0/client/main.py:116-123]()
*   **Networking:** Utilizes `httpx.Client` (or `httpx.AsyncClient`) with connection pooling and configurable timeouts. [mem0/client/main.py:139-146]()
*   **Project Integration:** Exposes project-level handlers for org scoping and custom instructions. [mem0/client/project.py:28-74]()

Sources: [mem0/client/main.py:82-160](), [docs/platform/quickstart.mdx:49-53](), [mem0/client/project.py:28-74]()

## Typed Option Models

The SDK leverages typed option models (such as `AddMemoryOptions`, `SearchMemoryOptions`, `GetAllMemoryOptions`, `UpdateMemoryOptions`) to guarantee strict type safety and validate parameters before serialization.

Diagram: Typed Option Models Flow
```mermaid
graph TD
    subgraph "Client_Input_Space"
        Opt["AddMemoryOptions / SearchMemoryOptions"]
    end
    subgraph "Validation_and_Serialization"
        Check["Reject Top-Level Entity Params [mem0/client/main.py:39]"]
        Snake["camelToSnake / snakeToCamel Keys"]
    end
    subgraph "API_Boundary"
        Payload["v3 JSON Payload"]
    end
    
    Opt --> Check
    Check --> Snake
    Snake --> Payload
```

Sources: [mem0/client/types.py:1-56](), [mem0/client/main.py:39-49]()

## Data Flow: Adding a Memory (OSS)

The following sequence details how memories are added and extracted locally using the V3 additive pipeline.

Diagram: Memory Addition Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mem as "Memory [mem0/memory/main.py]"
    participant VS as "VectorStore [mem0/vector_stores/*]"
    participant LLM as "LLM [mem0/llms/*]"
    participant SQL as "SQLiteManager [mem0/memory/storage.py]"

    App->>Mem: add(messages, user_id="user1")
    Mem->>Mem: _build_filters_and_metadata()
    Mem->>SQL: save_messages(messages)
    Mem->>LLM: generate_response(ADDITIVE_EXTRACTION_PROMPT)
    LLM-->>Mem: Extracted Facts (JSON)
    Note over Mem: V3 Single-pass ADD-only logic
    Mem->>VS: search(existing facts for deduplication)
    Mem->>VS: add(new facts)
    Mem->>SQL: add_history(event="ADD")
    Mem-->>App: Result JSON
```

Sources: [mem0/memory/main.py:317-419](), [mem0/memory/storage.py:150-192]()

## Common Operations & Methods Table

Both OSS and Platform clients share a consistent interface for core lifecycle methods.

| Method | Description | Implementation (OSS) | Implementation (Platform) |
| :--- | :--- | :--- | :--- |
| `add()` | Extract and store memories from messages. | [mem0/memory/main.py:317]() | [mem0/client/main.py:184]() |
| `search()` | Retrieve relevant memories based on a query. | [mem0/memory/main.py:793]() | [mem0/client/main.py:261]() |
| `get()` | Retrieve a specific memory by ID. | [mem0/memory/main.py:646]() | [mem0/client/main.py:198]() |
| `get_all()` | List all memories for a user/agent. | [mem0/memory/main.py:678]() | [mem0/client/main.py:226]() |
| `update()` | Manually update memory content. | [mem0/memory/main.py:1080]() | [mem0/client/main.py:318]() |
| `delete()` | Delete a specific memory. | [mem0/memory/main.py:1112]() | [mem0/client/main.py:359]() |
| `history()` | Get the audit trail for a memory. | [mem0/memory/main.py:1165]() | [mem0/client/main.py:412]() |

Sources: [mem0/memory/main.py:317-1165](), [mem0/client/main.py:184-412]()

## Scoping, Identity Keys, and Filters

Operations use entity scopes (`user_id`, `agent_id`, `app_id`, `run_id`) for isolation.
*   **Validation:** Entity identifiers are validated and trimmed via `_validate_and_trim_entity_id()`, coercing non-string IDs to strings and rejecting whitespace-only inputs. [mem0/memory/main.py:175-209]()
*   **Identity Stripping:** The `_strip_identity_keys()` utility prevents clients from injecting unauthorized tenant metadata. [mem0/memory/main.py:143-162]()
*   **Top-Level Rejection:** Platform clients reject top-level entity arguments, enforcing their placement inside `filters` dictionaries. [tests/test_client.py:72-96]()

Sources: [mem0/memory/main.py:135-209](), [tests/test_client.py:72-96]()

## Intelligent Memory Processing & Hybrid Retrieval

*   **Extraction Pipeline:** Leverages additive prompts to extract distinct atomic facts while deduplicating against existing vector entries. [mem0/memory/main.py:477-585]()
*   **Normalization:** Employs `normalize_facts` and `extract_json` to clean and parse LLM outputs robustly. [mem0/memory/utils.py:90-150]()
*   **Hybrid Search:** Fuses semantic similarity vectors with BM25 keyword matching (`lemmatize_for_bm25`) and entity-based scoring boosts. [mem0/memory/main.py:793-950](), [mem0/utils/scoring.py:69-74]()

Sources: [mem0/memory/main.py:477-950](), [mem0/memory/utils.py:90-150](), [mem0/utils/scoring.py:69-74]()

---

# Page: TypeScript/JavaScript SDK

# TypeScript/JavaScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/package.json](mem0-ts/package.json)
- [mem0-ts/pnpm-lock.yaml](mem0-ts/pnpm-lock.yaml)
- [mem0-ts/src/oss/README.md](mem0-ts/src/oss/README.md)
- [mem0-ts/src/oss/examples/basic.ts](mem0-ts/src/oss/examples/basic.ts)
- [mem0-ts/src/oss/examples/utils/test-utils.ts](mem0-ts/src/oss/examples/utils/test-utils.ts)
- [mem0-ts/src/oss/package.json](mem0-ts/src/oss/package.json)
- [mem0-ts/src/oss/src/config/manager.ts](mem0-ts/src/oss/src/config/manager.ts)
- [mem0-ts/src/oss/src/index.ts](mem0-ts/src/oss/src/index.ts)
- [mem0-ts/src/oss/src/memory/memory.types.ts](mem0-ts/src/oss/src/memory/memory.types.ts)
- [mem0-ts/src/oss/src/types/index.ts](mem0-ts/src/oss/src/types/index.ts)
- [mem0-ts/src/oss/src/utils/expiration.ts](mem0-ts/src/oss/src/utils/expiration.ts)
- [mem0-ts/src/oss/src/utils/factory.ts](mem0-ts/src/oss/src/utils/factory.ts)
- [mem0-ts/src/oss/tests/config-manager.test.ts](mem0-ts/src/oss/tests/config-manager.test.ts)
- [mem0-ts/src/oss/tests/factory.unit.test.ts](mem0-ts/src/oss/tests/factory.unit.test.ts)
- [mem0-ts/src/oss/tests/vector-stores-compat.test.ts](mem0-ts/src/oss/tests/vector-stores-compat.test.ts)
- [mem0-ts/tsup.config.ts](mem0-ts/tsup.config.ts)

</details>



This page details the TypeScript/JavaScript SDK (`mem0ai` package) implementation, build entrypoints, configuration management, factory pattern, provider ecosystem, and core type definitions. The SDK provides dual deployment modes: Platform Mode (`MemoryClient`) connecting to the hosted Mem0 API, and OSS Mode (`Memory`) running locally with pluggable LLM, embedder, vector store, and history store backends.

**Related Documentation:**
* Python SDK: [#8.1]()
* Vercel AI SDK Provider: [#8.3]()
* OSS Memory System: [#3.1]()
* Platform API Reference: [#7.2]()

---

## Installation and Setup

### Package Installation

The SDK is published as the `mem0ai` npm package supporting both CommonJS and ESM modules, targeting Node.js `>=18`:

```bash
npm install mem0ai
# or
yarn add mem0ai
# or
pnpm add mem0ai
```

**Package Metadata:**
| Property | Value |
| :--- | :--- |
| **Name** | `mem0ai` [mem0-ts/package.json:2]() |
| **Current Version** | `3.3.1` [mem0-ts/package.json:3]() |
| **Node.js Requirement** | `>=18` |
| **Main Exports** | `./dist/index.js` (CJS), `./dist/index.mjs` (ESM) [mem0-ts/package.json:5-6]() |
| **OSS Export Types** | `./dist/oss/index.d.ts` [mem0-ts/package.json:14]() |

Sources: [mem0-ts/package.json:1-29]()

---

## SDK Architecture & Build Pipeline

### Dual Export System and Build Entrypoints

The codebase uses `tsup` to bundle dual entry points (`src/client/index.ts` for Platform client and `src/oss/src/index.ts` for Open Source mode) [mem0-ts/tsup.config.ts:54-72]().

```mermaid
graph TB
    subgraph "PackageSpace [package.json]"
        MainExport["MainExport: mem0ai"]
        OSSExport["OSSExport: mem0ai/oss"]
    end
    
    subgraph "CodeEntitySpacePlatform [src/client]"
        MemoryClient["class MemoryClient [src/client/index.ts]"]
    end
    
    subgraph "CodeEntitySpaceOSS [src/oss/src]"
        Memory["class Memory [memory/index.ts]"]
        Factories["Factories [utils/factory.ts]"]
    end
    
    MainExport --> MemoryClient
    OSSExport --> Memory
    OSSExport --> Factories
```

Sources: [mem0-ts/package.json:18-29](), [mem0-ts/tsup.config.ts:54-72]()

---

## OSS Factory Pattern and Component System

In OSS mode, the `Memory` class leverages factory classes to dynamically instantiate providers based on `MemoryConfig` specifications [mem0-ts/src/oss/src/memory/index.ts:220-228]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Configuration]"
        Config["interface MemoryConfig [types/index.ts]"]
        MemInit["Memory.constructor() [memory/index.ts]"]
    end

    subgraph "CodeEntitySpaceFactories [utils/factory.ts]"
        LF["class LLMFactory"]
        EF["class EmbedderFactory"]
        VF["class VectorStoreFactory"]
        HF["class HistoryManagerFactory"]
    end

    subgraph "CodeEntitySpaceProviders [Providers]"
        OpenAI["class OpenAILLM [llms/openai.ts]"]
        Anthropic["class AnthropicLLM [llms/anthropic.ts]"]
        RedisDB["class RedisDB [vector_stores/redis.ts]"]
        MemVS["class MemoryVectorStore [vector_stores/memory.ts]"]
        SQLiteMan["class SQLiteManager [storage/SQLiteManager.ts]"]
    end

    MemInit --> LF
    MemInit --> EF
    MemInit --> VF
    MemInit --> HF

    LF --> OpenAI
    LF --> Anthropic
    VF --> RedisDB
    VF --> MemVS
    HF --> SQLiteMan
```

Sources: [mem0-ts/src/oss/src/memory/index.ts:220-228](), [mem0-ts/src/oss/src/utils/factory.ts:76-180]()

### OSS Provider Ecosystem

The factory classes support extensive modular integrations:

| Category | Key Supported Providers |
| :--- | :--- |
| **LLMs** | OpenAI, OpenAI Structured, Anthropic, Groq, Mistral, Ollama, Google Gemini, DeepSeek, xAI, Sarvam, AWS Bedrock, LiteLLM, MiniMax, Together, vLLM [mem0-ts/src/oss/src/utils/factory.ts:108-151]() |
| **Embedders** | OpenAI, AWS Bedrock, Ollama, LMStudio, Together, Google/Gemini, Azure OpenAI, FastEmbed, Langchain, VertexAI, HuggingFace [mem0-ts/src/oss/src/utils/factory.ts:76-105]() |
| **Vector Stores** | MemoryVectorStore, BaiduDB, Qdrant, ChromaDB, RedisDB, ValkeyDB, SupabaseDB, LangchainVectorStore, VectorizeDB, AzureAISearch, PGVector, DatabricksVectorStore, NeptuneAnalyticsVectorStore, ElasticsearchDB, OpenSearchDB, UpstashVector, AzureMySQLDB, VertexAIVectorSearch, CassandraDB, PineconeDB, S3Vectors, TurbopufferDB, Milvus, MongoDB, WeaviateDB, OracleAIVectorSearch [mem0-ts/src/oss/src/utils/factory.ts:154-174]() |

Sources: [mem0-ts/src/oss/src/utils/factory.ts:1-180](), [mem0-ts/src/oss/src/index.ts:4-60]()

---

## Configuration System and Normalization

The `ConfigManager` class handles configuration merging, validation, and property normalization [mem0-ts/src/oss/src/config/manager.ts:4-5]().

**Key Capabilities:**
* **Snake_case Normalization**: Translates fields from Python SDK payloads or legacy configs, mapping `vllm_base_url` or `lmstudio_base_url` to `baseURL`, and `embedding_dims` to `embeddingDims` [mem0-ts/src/oss/src/config/manager.ts:30-40]().
* **Dimension Auto-Detection**: If `vectorStore.config.dimension` is omitted, it remains `undefined` so that `Memory` can probe vector dimensions at runtime [mem0-ts/src/oss/src/config/manager.ts:75-84]().
* **Provider Safeguards**: Prevents non-OpenAI LLM providers from inheriting OpenAI's default `baseURL` and model settings [mem0-ts/src/oss/src/config/manager.ts:122-127]().

Sources: [mem0-ts/src/oss/src/config/manager.ts:4-159](), [mem0-ts/src/oss/tests/config-manager.test.ts:1-201]()

---

## Type Definitions and Core Interfaces

The SDK exports comprehensive TypeScript interfaces and Zod validation schemas [mem0-ts/src/oss/src/types/index.ts:1-263]().

| Interface / Schema | Purpose |
| :--- | :--- |
| `MemoryConfig` | Root configuration structure enclosing `embedder`, `vectorStore`, `llm`, `reranker`, and `historyStore` [mem0-ts/src/oss/src/types/index.ts:133-155]() |
| `MemoryConfigSchema` | Zod validation schema ensuring runtime config structure integrity [mem0-ts/src/oss/src/types/index.ts:187-229]() |
| `MemoryItem` | Stored memory record containing `id`, `memory` string, hash, timestamps, relevance scores, and metadata [mem0-ts/src/oss/src/types/index.ts:157-168]() |
| `SearchFilters` | Entity scoping criteria supporting `user_id`, `agent_id`, `run_id`, and custom filters [mem0-ts/src/oss/src/types/index.ts:170-175]() |
| `AddMemoryOptions` | Options for adding memories including `infer`, `timestamp`, `expirationDate`, and scoping keys [mem0-ts/src/oss/src/memory/memory.types.ts:10-17]() |
| `UpdateMemoryOptions` | Options for updating memories (`text`, `metadata`, `expirationDate`) [mem0-ts/src/oss/src/memory/memory.types.ts:19-31]() |
| `SearchMemoryOptions` | Parameters for memory search including `topK`, `threshold`, `rerank`, and `showExpired` [mem0-ts/src/oss/src/memory/memory.types.ts:33-46]() |

Sources: [mem0-ts/src/oss/src/types/index.ts:1-263](), [mem0-ts/src/oss/src/memory/memory.types.ts:1-60]()

---

# Page: Vercel AI SDK Provider

# Vercel AI SDK Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/components/embedders/models/together.mdx](docs/components/embedders/models/together.mdx)
- [docs/components/vectordbs/dbs/azure.mdx](docs/components/vectordbs/dbs/azure.mdx)
- [docs/cookbooks/companions/ai-tutor.mdx](docs/cookbooks/companions/ai-tutor.mdx)
- [docs/cookbooks/companions/local-companion-ollama.mdx](docs/cookbooks/companions/local-companion-ollama.mdx)
- [docs/cookbooks/companions/voice-companion-openai.mdx](docs/cookbooks/companions/voice-companion-openai.mdx)
- [docs/cookbooks/integrations/healthcare-google-adk.mdx](docs/cookbooks/integrations/healthcare-google-adk.mdx)
- [docs/cookbooks/integrations/tavily-search.mdx](docs/cookbooks/integrations/tavily-search.mdx)
- [docs/cookbooks/operations/email-automation.mdx](docs/cookbooks/operations/email-automation.mdx)
- [docs/cookbooks/operations/support-inbox.mdx](docs/cookbooks/operations/support-inbox.mdx)
- [docs/integrations/llama-index.mdx](docs/integrations/llama-index.mdx)
- [docs/integrations/vercel-ai-sdk.mdx](docs/integrations/vercel-ai-sdk.mdx)
- [examples/mem0-demo/package.json](examples/mem0-demo/package.json)
- [integrations/vercel-ai-sdk/package.json](integrations/vercel-ai-sdk/package.json)
- [integrations/vercel-ai-sdk/pnpm-lock.yaml](integrations/vercel-ai-sdk/pnpm-lock.yaml)
- [integrations/vercel-ai-sdk/pnpm-workspace.yaml](integrations/vercel-ai-sdk/pnpm-workspace.yaml)
- [server/dashboard/package.json](server/dashboard/package.json)
- [server/dashboard/pnpm-lock.yaml](server/dashboard/pnpm-lock.yaml)
- [server/dashboard/pnpm-workspace.yaml](server/dashboard/pnpm-workspace.yaml)

</details>



## Purpose and Scope

This document details the `@mem0/vercel-ai-provider` TypeScript/JavaScript package, which integrates Mem0's persistent memory platform with **Vercel AI SDK v6**. The provider implements the `LanguageModelV3` and `ProviderV3` interfaces, enabling language models to automatically store and retrieve conversational context to maintain personalized, contextual workflows.

For Mem0's Python SDK integration, see the Python SDK documentation [8.1](). For general TypeScript SDK usage, see [8.2]().

Sources: [docs/integrations/vercel-ai-sdk.mdx:1-10](), [integrations/vercel-ai-sdk/package.json:2-7]()

---

## Package Overview and Dependencies

The package is distributed under `@mem0/vercel-ai-provider` on npm and bundles the Vercel AI core and provider packages as regular dependencies. 

| Package | Version | Role in Codebase |
|---------|---------|------------------|
| `ai` | `^6.0.199` | Vercel AI SDK core execution engine (`generateText`, `streamText`) [integrations/vercel-ai-sdk/package.json:41]() |
| `@ai-sdk/provider` | `^3.0.10` | Base provider interfaces (`LanguageModelV3`, `ProviderV3`) [integrations/vercel-ai-sdk/package.json:39]() |
| `@ai-sdk/openai`, etc. | Various | Bundled upstream LLM provider implementations [integrations/vercel-ai-sdk/package.json:33-38]() |
| `zod` | `^3.25.76` | Optional peer dependency for tool schema validation [integrations/vercel-ai-sdk/package.json:44]() |

Sources: [docs/integrations/vercel-ai-sdk.mdx:21-35](), [integrations/vercel-ai-sdk/package.json:33-45]()

---

## Architecture and Data Flow

The following diagram illustrates the relationship between user applications, Vercel AI SDK functions, and the Mem0 provider classes.

Title: "Provider Code Entity Architecture"

```mermaid
graph TB
    subgraph AppLayer["Application Layer"]
        UserApp["User Application"]
        VercelSDK["Vercel AI SDK v6<br/>generateText(), streamText()"]
    end
    
    subgraph EntryPoints["Public API Entrypoints"]
        createMem0["createMem0()"]
        addMemories["addMemories()"]
        retrieveMemories["retrieveMemories()"]
        getMemories["getMemories()"]
    end
    
    subgraph ProviderLogic["Provider Implementation"]
        Mem0Provider["Mem0Provider Instance"]
        Mem0Model["Mem0Model Wrapper<br/>(LanguageModelV3)"]
    end
    
    subgraph Orchestration["Memory Orchestration"]
        MemoryClient["MemoryClient / API"]
        SourceInjector["Source Injector<br/>(Injects sources array)"]
    end

    UserApp --> VercelSDK
    VercelSDK --> createMem0
    createMem0 --> Mem0Provider
    Mem0Provider --> Mem0Model
    Mem0Model --> MemoryClient
    VercelSDK -.-> SourceInjector
    SourceInjector --> UserApp
```

Sources: [docs/integrations/vercel-ai-sdk.mdx:44-59](), [docs/integrations/vercel-ai-sdk.mdx:199-209](), [integrations/vercel-ai-sdk/package.json:2-7]()

---

## Core Components and Instantiation

The primary entry point for integration is `createMem0`, which initializes the Mem0 provider instance with global configuration parameters such as API keys and scoping filters (`user_id`, `agent_id`, `app_id`, `run_id`).

**Initialization Example:**
```typescript
import { createMem0 } from "@mem0/vercel-ai-provider";

const mem0 = createMem0({
  provider: "openai",
  mem0ApiKey: "m0-xxx",
  apiKey: "provider-api-key",
  mem0Config: {
    user_id: "mem0-user-id",
  },
});
```

Sources: [docs/integrations/vercel-ai-sdk.mdx:44-64]()

---

## Execution Flow and Memory Injection

When a model wrapped by `mem0(...)` is invoked via Vercel AI SDK execution functions (`generateText` or `streamText`), the request transitions from natural language input to structured memory operations and LLM inference.

Title: "Natural Language to Code Entity Execution Flow"

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["User Prompt<br/>'Suggest me a good car to buy!'"]
        UserIdentity["User Identity<br/>'user_id: borat'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ModelWrapper["Mem0Model.doGenerate() / doStream()"]
        SearchCall["MemoryClient.search(prompt, filters)"]
        PromptAug["Prompt Augmentation<br/>System Prompt + Retrieved Memories"]
        LLMInvoke["Upstream LLM Execution<br/>openai('gpt-5-mini')"]
        SourceBuild["Source Attachment<br/>sources: [{ title: 'Mem0 Memories' }]"]
    end

    Prompt --> ModelWrapper
    UserIdentity --> ModelWrapper
    ModelWrapper --> SearchCall
    SearchCall --> PromptAug
    PromptAug --> LLMInvoke
    LLMInvoke --> SourceBuild
```

Sources: [docs/integrations/vercel-ai-sdk.mdx:95-160](), [docs/integrations/vercel-ai-sdk.mdx:199-207]()

---

## Standalone Memory Utilities

In addition to wrapping LLMs, `@mem0/vercel-ai-provider` exports standalone asynchronous utility functions for direct interaction with the Mem0 API:

| Function | Purpose | Signature / Behavior |
|----------|---------|----------------------|
| `addMemories` | Manually store conversation turns | `addMemories(messages, options)` [docs/integrations/vercel-ai-sdk.mdx:70-75]() |
| `retrieveMemories` | Fetch memories formatted as a system prompt string | `retrieveMemories(prompt, options)` [docs/integrations/vercel-ai-sdk.mdx:81-87]() |
| `getMemories` | Fetch raw structured memory objects | `getMemories(prompt, options)` [docs/integrations/vercel-ai-sdk.mdx:82-87]() |

Sources: [docs/integrations/vercel-ai-sdk.mdx:67-88]()

---

## Advanced Capabilities

### Programmatic Access to Sources
Executions via `generateText` and `streamText` return a `sources` property containing metadata regarding the Mem0 records that influenced the generation output.

```typescript
const { text, sources } = await generateText({
  model: mem0("gpt-5-mini", { user_id: "borat" }),
  prompt: "Suggest me a good car to buy!",
});
```

### Tool Calling and Structured Outputs
The provider fully supports Vercel AI SDK tool definitions (using Zod schemas) and streaming responses, forwarding tool execution loops to upstream providers while preserving persistent memory integration [docs/integrations/vercel-ai-sdk.mdx:144-195]().

Sources: [docs/integrations/vercel-ai-sdk.mdx:144-207]()

---

# Page: SDK Testing and Release Process

# SDK Testing and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.github/workflows/cli-node-ci.yml](.github/workflows/cli-node-ci.yml)
- [.github/workflows/cli-python-ci.yml](.github/workflows/cli-python-ci.yml)
- [.github/workflows/docs-llms-txt-check.yml](.github/workflows/docs-llms-txt-check.yml)
- [.github/workflows/openclaw-checks.yml](.github/workflows/openclaw-checks.yml)
- [.github/workflows/pi-agent-plugin-checks.yml](.github/workflows/pi-agent-plugin-checks.yml)
- [.github/workflows/ts-sdk-ci.yml](.github/workflows/ts-sdk-ci.yml)
- [cli/node/package.json](cli/node/package.json)
- [cli/node/pnpm-lock.yaml](cli/node/pnpm-lock.yaml)
- [cli/node/src/config.ts](cli/node/src/config.ts)
- [cli/node/src/telemetry.ts](cli/node/src/telemetry.ts)
- [cli/node/telemetry-sender.cjs](cli/node/telemetry-sender.cjs)
- [cli/node/vitest.config.ts](cli/node/vitest.config.ts)
- [cli/python/pyproject.toml](cli/python/pyproject.toml)
- [cli/python/src/mem0_cli/__init__.py](cli/python/src/mem0_cli/__init__.py)
- [cli/python/src/mem0_cli/config.py](cli/python/src/mem0_cli/config.py)
- [cli/python/src/mem0_cli/telemetry.py](cli/python/src/mem0_cli/telemetry.py)
- [cli/python/src/mem0_cli/telemetry_sender.py](cli/python/src/mem0_cli/telemetry_sender.py)
- [cli/python/tests/test_agent_mode.py](cli/python/tests/test_agent_mode.py)
- [cli/python/tests/test_config.py](cli/python/tests/test_config.py)
- [docs/changelog/sdk.mdx](docs/changelog/sdk.mdx)
- [docs/images/openclaw-architecture.png](docs/images/openclaw-architecture.png)
- [mem0-ts/jest.integration.config.js](mem0-ts/jest.integration.config.js)
- [mem0-ts/src/client/tests/integration/batch.test.ts](mem0-ts/src/client/tests/integration/batch.test.ts)
- [mem0-ts/src/client/tests/integration/crud.test.ts](mem0-ts/src/client/tests/integration/crud.test.ts)
- [mem0-ts/src/client/tests/integration/global-setup.ts](mem0-ts/src/client/tests/integration/global-setup.ts)
- [mem0-ts/src/client/tests/integration/global-teardown.ts](mem0-ts/src/client/tests/integration/global-teardown.ts)
- [mem0-ts/src/client/tests/integration/helpers.ts](mem0-ts/src/client/tests/integration/helpers.ts)
- [mem0-ts/src/client/tests/integration/initialization.test.ts](mem0-ts/src/client/tests/integration/initialization.test.ts)
- [mem0-ts/src/client/tests/integration/management.test.ts](mem0-ts/src/client/tests/integration/management.test.ts)
- [mem0-ts/src/client/tests/integration/search.test.ts](mem0-ts/src/client/tests/integration/search.test.ts)

</details>



This page documents the testing harnesses, continuous integration/deployment (CI/CD) workflows, and release cadence for Mem0's TypeScript and Python SDKs, CLI tools, and ecosystem packages.

---

## 1. TypeScript SDK Test Harness and Integration Framework

The TypeScript SDK (`mem0ai`) utilizes a dual-layer testing architecture consisting of isolated unit tests and real-world integration tests powered by Jest and Vitest. The integration test harness (`mem0-ts/src/client/tests/integration/helpers.ts`) provides environment gating, retry decorators for transient failures, asynchronous polling mechanisms for eventually consistent database writes, and telemetry noise suppression.

### Environment Gating and Client Initialization
Integration tests depend on live backend connectivity. The test runner uses an environment gate that inspects `process.env.MEM0_API_KEY`. If the key is absent, tests are skipped automatically:

```typescript
export const API_KEY = process.env.MEM0_API_KEY;
export const describeIntegration = API_KEY ? describe : describe.skip;
```
*Source: [mem0-ts/src/client/tests/integration/helpers.ts:13-16]()*

When the suite executes, `createTestClient()` instantiates a `MemoryClient` and pings the server to verify connectivity before running assertions:
```typescript
export async function createTestClient(): Promise<MemoryClient> {
  const client = new MemoryClient({ apiKey: API_KEY! });
  await client.ping();
  return client;
}
```
*Source: [mem0-ts/src/client/tests/integration/helpers.ts:24-28]()*

### Resiliency: Retries and Asynchronous Polling
Because memory ingestion, vector embedding, and entity extraction occur asynchronously on the server, integration tests cannot rely on synchronous write confirmations. The test harness implements exponential backoff and polling helpers:

1. **`withRetry()`**: Wraps SDK calls to catch transient `NetworkError` or `RateLimitError` instances, retrying up to 2 times with backoff delays [mem0-ts/src/client/tests/integration/helpers.ts:34-52]().
2. **`waitForMemories()`**: Polls `client.getAll()` every 15 seconds (up to 4 retries) until the minimum expected memory count is indexed for a user [mem0-ts/src/client/tests/integration/helpers.ts:63-84]().
3. **`waitForSearchResults()`**: Polls `client.search()` with identical retry parameters until search results match expectation [mem0-ts/src/client/tests/integration/helpers.ts:93-112]().

### Test Cleanup and Telemetry Suppression
To prevent state leakage between test runs, `fullProjectCleanup()` performs an exhaustive multi-filter delete across all scopes (`userId`, `agentId`, `appId`, `runId` set to `*`) [mem0-ts/src/client/tests/integration/helpers.ts:214-227](). Additionally, `suppressTelemetryNoise()` mocks `console.error` and `console.warn` to filter out background telemetry initialization warnings during test execution [mem0-ts/src/client/tests/integration/helpers.ts:118-137]().

```mermaid
graph TD
    TestFile["crud.test.ts / search.test.ts"] -->|Calls| Helper["createTestClient()"]
    Helper -->|Initializes| Client["MemoryClient"]
    Client -->|Pings API| Server["Mem0PlatformAPI"]
    TestFile -->|Executes Add| AddCall["client.add()"]
    AddCall -->|Async Ingestion| Server
    TestFile -->|Polls Results| Poll["waitForMemories() / waitForSearchResults()"]
    Poll -->|Retries Transient Errors| Retry["withRetry()"]
    Retry -->|Handles Exceptions| Err["NetworkError / RateLimitError"]
    TestFile -->|Teardown Scope| Cleanup["fullProjectCleanup()"]
    Cleanup -->|Resets Scopes| Server

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class Helper,Client,AddCall,Poll,Retry,Cleanup code;
```
Title: TypeScript Integration Test Harness Flow (Natural Language to Code Entity Space)
Sources: [mem0-ts/src/client/tests/integration/helpers.ts:1-227](), [mem0-ts/src/client/tests/integration/crud.test.ts:1-266]()

---

## 2. CI/CD Workflows and Package Release Automation

Mem0 uses GitHub Actions workflows located in `.github/workflows/` to manage continuous integration gates and independent continuous deployment (CD) for each ecosystem package.

### Workflow Trigger and Path-Based Routing
Releases are decoupled across packages by evaluating distinct Git tag prefixes:
* **TypeScript SDK (`mem0ai`)**: Triggered by `ts-v*` tags [`.github/workflows/ts-sdk-ci.yml:1-15]()
* **Python SDK (`mem0`)**: Triggered by `v*` tags (excluding hyphenated suffixes like `-v`) [cli/python/pyproject.toml:1-45]()
* **Vercel AI SDK Provider (`@mem0/vercel-ai-provider`)**: Triggered by `vercel-ai-v*` tags [cli/node/package.json:1-58]()
* **CLI Node (`@mem0/cli`)**: Triggered by `cli-node-v*` tags [cli/node/package.json:1-35]()

### Deployment Pipeline Mechanics
Each CD workflow follows a standardized sequence:
1. **Checkout**: Checks out the codebase pinned to the explicit release tag ref.
2. **Environment Setup**: Configures Node.js (v22) with `pnpm` caching or Python (v3.11) with Hatch [cli/python/pyproject.toml:11-15]().
3. **Dependency Installation**: Installs locked dependencies via `pnpm install --frozen-lockfile` [cli/node/pnpm-lock.yaml:1-15]() or `hatch env create`.
4. **Build**: Compiles source TypeScript packages using `pnpm run build` [cli/node/package.json:10-15]() or Python distributions using `hatch build --clean` [cli/python/pyproject.toml:1-4]().
5. **Publish**: Publishes packages to npm or PyPI with OIDC trusted publisher provenance (`--provenance`).

```mermaid
graph TD
    Tag["GitTagEvent: ts-v*, v*, vercel-ai-v*, cli-node-v*"] --> Router["ReleaseRouter / WorkflowDispatcher"]
    
    Router -->|ts-v* tag| TSWorkflow[".github/workflows/ts-sdk-cd.yml"]
    Router -->|v* tag| PyWorkflow[".github/workflows/cd.yml"]
    Router -->|vercel-ai-v* tag| VercelWorkflow[".github/workflows/vercel-ai-cd.yml"]
    Router -->|cli-node-v* tag| CLIWorkflow[".github/workflows/cli-node-cd.yml"]

    TSWorkflow -->|pnpm build| NPMRegistry["npmRegistry (mem0ai)"]
    VercelWorkflow -->|pnpm build| NPMVercel["npmRegistry (@mem0/vercel-ai-provider)"]
    CLIWorkflow -->|pnpm build| NPMCLI["npmRegistry (@mem0/cli)"]
    
    PyWorkflow -->|hatch build| PyPIRegistry["PyPI (mem0)"]

    classDef wf fill:#f9f,stroke:#333,stroke-width:2px;
    class TSWorkflow,PyWorkflow,VercelWorkflow,CLIWorkflow wf;
```
Title: Package CD Release Routing Pipeline (Natural Language to Code Entity Space)
Sources: [cli/node/package.json:1-58](), [cli/python/pyproject.toml:1-45](), [cli/node/pnpm-lock.yaml:1-15]()

---

## 3. SDK Changelog and Release Cadence

Mem0 maintains centralized release notes in Mintlify MDX format under `docs/changelog/sdk.mdx` [docs/changelog/sdk.mdx:1-5](). 

### Changelog Structure and Versioning Format
Releases are documented using structured `<Update>` tags containing semantic version badges, release dates, and categorized change notes [docs/changelog/sdk.mdx:10-16](). Each entry categorizes updates into:
* **New Features:** Additions to client option types (e.g., user profiles, idempotent keys, surface-identity headers) [docs/changelog/sdk.mdx:25-36]().
* **Bug Fixes:** Robustness improvements such as filter validation, argument parsing fixes, and connection cleanup [docs/changelog/sdk.mdx:13-18]()
* **Improvements:** Architectural enhancements like static OSS notice configuration [docs/changelog/sdk.mdx:43-46]() or zero-dependency lazy provider loading.

| Package / Tool | Versioning Scheme | Release Channel | Primary Registry |
| :--- | :--- | :--- | :--- |
| **Python SDK (`mem0`)** | Semantic (`v2.x.x`) | PyPI / GitHub Tags | PyPI |
| **TypeScript SDK (`mem0ai`)** | Semantic (`ts-v3.x.x`) | npm / GitHub Tags | npm |
| **Vercel AI Provider** | Semantic (`vercel-ai-v2.x.x`) | npm / GitHub Tags | npm |
| **CLI Tools (`@mem0/cli`)** | Semantic (`cli-node-v0.x.x`) | npm / GitHub Tags | npm |

Sources: [docs/changelog/sdk.mdx:1-56](), [cli/python/src/mem0_cli/__init__.py:1-3](), [cli/node/package.json:1-15]()

---

# Page: Framework and Tool Integrations

# Framework and Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/integrations/agentops.mdx](docs/integrations/agentops.mdx)
- [docs/integrations/agno.mdx](docs/integrations/agno.mdx)
- [docs/integrations/autogen.mdx](docs/integrations/autogen.mdx)
- [docs/integrations/chatdev.mdx](docs/integrations/chatdev.mdx)
- [docs/integrations/elevenlabs.mdx](docs/integrations/elevenlabs.mdx)
- [docs/integrations/google-ai-adk.mdx](docs/integrations/google-ai-adk.mdx)
- [docs/integrations/langchain.mdx](docs/integrations/langchain.mdx)
- [docs/integrations/langgraph.mdx](docs/integrations/langgraph.mdx)
- [docs/integrations/livekit.mdx](docs/integrations/livekit.mdx)
- [docs/integrations/mastra.mdx](docs/integrations/mastra.mdx)
- [docs/integrations/openai-agents-sdk.mdx](docs/integrations/openai-agents-sdk.mdx)
- [docs/integrations/pipecat.mdx](docs/integrations/pipecat.mdx)
- [docs/integrations/raycast.mdx](docs/integrations/raycast.mdx)
- [docs/integrations/respan.mdx](docs/integrations/respan.mdx)

</details>



Mem0 provides comprehensive integration pathways for AI frameworks, editor/agent plugins, developer tools, and automation pipelines. This page serves as a high-level parent guide covering how Mem0 connects external agent runtimes, voice pipelines, and productivity clients to persistent memory backends.

For in-depth implementation guides, follow the links to each child page below.

---

## Integration Architecture and Mapping

Mem0 bridges high-level user interactions (Natural Language Space) with underlying SDK classes and runtime integration handlers (Code Entity Space). The architecture supports both hosted platform APIs and local self-hosted OSS modes across diverse agent runtimes.

### Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery[""User Conversation & Intent""]
        AgentTask[""Agent Memory & Retrieval Request""]
    end
    
    subgraph "Code Entity Space"
        MemoryClient[""mem0.client.main.MemoryClient""]
        AsyncMemoryClient[""mem0.client.main.AsyncMemoryClient""]
        Memory[""mem0.memory.main.Memory""]
        MastraIntegration[""Mem0Integration (@mastra/mem0)""]
    end
    
    UserQuery --> MemoryClient
    UserQuery --> MastraIntegration
    AgentTask --> Memory
    MemoryClient --> AsyncMemoryClient
```
Sources: [docs/integrations.mdx:6-18](), [docs/integrations/mastra.mdx:38-50]()

### Diagram: Multi-Platform Integration Topology

```mermaid
graph TB
    subgraph "Ecosystem Clients"
        AgentFrameworks[""Agent Frameworks (LangChain, CrewAI, Agno)""]
        EditorPlugins[""Coding Agents & Plugins (Claude Code, OpenClaw)""]
        AutomationTools[""Workflow & Automation (n8n, Zapier, Raycast)""]
        VoicePipelines[""Voice & Multimodal (LiveKit, PipeCat)""]
    end
    
    subgraph "Integration Layer"
        SDK[""Python & TS SDKs""]
        MCPServer[""MCP Server (mcp.mem0.ai)""]
        VercelProvider["""@mem0/vercel-ai-provider""]
    end
    
    subgraph "Core Backend"
        PlatformAPI[""Hosted Platform (api.mem0.ai)""]
        OSSBackend[""Self-Hosted Memory Engine""]
    end
    
    AgentFrameworks --> SDK
    EditorPlugins --> MCPServer
    AutomationTools --> SDK
    VoicePipelines --> SDK
    
    SDK --> PlatformAPI
    SDK --> OSSBackend
    MCPServer --> PlatformAPI
    VercelProvider --> PlatformAPI
```
Sources: [docs/integrations.mdx:6-18]()

---

## Agent Frameworks

Mem0 integrates natively with popular agent frameworks like LangChain, LangGraph, LlamaIndex, CrewAI, Agno, AutoGen, Mastra, Google ADK, OpenAI Agents SDK, and Strands Agents. These integrations provide memory tools, custom data loaders, and stateful memory retrieval loops that preserve context across sessions [docs/integrations/agno.mdx:29-52](), [docs/integrations/langchain.mdx:67-89](), [docs/integrations/google-ai-adk.mdx:57-96](), [docs/integrations/openai-agents-sdk.mdx:45-57]().

For details, see [Agent Frameworks](#9.1).

Sources: [docs/integrations.mdx:50-84](), [docs/integrations/mastra.mdx:38-113](), [docs/integrations/agno.mdx:29-52](), [docs/integrations/langchain.mdx:67-89](), [docs/integrations/google-ai-adk.mdx:57-96](), [docs/integrations/openai-agents-sdk.mdx:45-57]()

---

## OpenClaw Plugin

The `@mem0/openclaw-mem0` plugin equips OpenClaw agents with automated triage, context recall, background dream consolidation, and core agent tools for explicit memory manipulation. It supports both quick chat setup and local self-hosted configurations.

For details, see [OpenClaw Plugin](#9.2).

Sources: [docs/integrations.mdx:6-21]()

---

## Voice and Multimodal

Real-time voice and multimodal pipelines (such as LiveKit, PipeCat, and ElevenLabs) utilize Mem0's asynchronous clients and client tools to persist audio/transcript streams and inject relevant historical context directly into voice agent prompts with minimal latency [docs/integrations/livekit.mdx:101-137](), [docs/integrations/pipecat.mdx:165-179](), [docs/integrations/elevenlabs.mdx:122-151]().

For details, see [Voice and Multimodal](#9.3).

Sources: [docs/integrations.mdx:107-112](), [docs/integrations/livekit.mdx:101-137](), [docs/integrations/pipecat.mdx:165-179](), [docs/integrations/elevenlabs.mdx:122-151]()

---

## Workflow Automation Tools

Mem0 integrates with workflow automation and developer productivity tools including n8n community nodes, Zapier apps, Flowise, AgentOps observability, and the Raycast extension. These tools allow users to store notes, monitor memory operations, and build automated workflows without manual code writing [docs/integrations/agentops.mdx:87-124]().

For details, see [Workflow Automation Tools](#9.4).

Sources: [docs/integrations.mdx:25-41](), [docs/integrations/raycast.mdx:6-6](), [docs/integrations/agentops.mdx:87-124]()

---

## MCP Server and AI Coding Agents

Model Context Protocol (MCP) servers and plugins for Claude Code, Cursor, Codex, Kimi, OpenCode, and Antigravity provide universal agent memory access. Agents can autonomously invoke hooks, capture scripts, and search scripts to recall developer preferences and project context.

For details, see [MCP Server and AI Coding Agents](#9.5).

Sources: [docs/integrations.mdx:16-17]()

---

## Pi Agent Plugin

The `@mem0/pi-agent-plugin` integrates directly with Pi Agent, offering auto-capture capabilities, interactive slash commands, dream consolidation workflows, and granular memory scoping for specialized agent tasks.

For details, see [Pi Agent Plugin](#9.6).

Sources: [docs/integrations.mdx:6-18]()

---

# Page: Agent Frameworks

# Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/contributing/development.mdx](docs/contributing/development.mdx)
- [docs/contributing/documentation.mdx](docs/contributing/documentation.mdx)
- [docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx](docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx)
- [docs/integrations/agentops.mdx](docs/integrations/agentops.mdx)
- [docs/integrations/agno.mdx](docs/integrations/agno.mdx)
- [docs/integrations/autogen.mdx](docs/integrations/autogen.mdx)
- [docs/integrations/crewai.mdx](docs/integrations/crewai.mdx)
- [docs/integrations/elevenlabs.mdx](docs/integrations/elevenlabs.mdx)
- [docs/integrations/google-ai-adk.mdx](docs/integrations/google-ai-adk.mdx)
- [docs/integrations/langchain-tools.mdx](docs/integrations/langchain-tools.mdx)
- [docs/integrations/langchain.mdx](docs/integrations/langchain.mdx)
- [docs/integrations/langgraph.mdx](docs/integrations/langgraph.mdx)
- [docs/integrations/livekit.mdx](docs/integrations/livekit.mdx)
- [docs/integrations/openai-agents-sdk.mdx](docs/integrations/openai-agents-sdk.mdx)
- [docs/integrations/pipecat.mdx](docs/integrations/pipecat.mdx)
- [docs/platform/mem0-mcp.mdx](docs/platform/mem0-mcp.mdx)
- [integrations/deepseek-plugin/package.json](integrations/deepseek-plugin/package.json)
- [integrations/deepseek-plugin/src/index.ts](integrations/deepseek-plugin/src/index.ts)
- [integrations/deepseek-plugin/src/telemetry.ts](integrations/deepseek-plugin/src/telemetry.ts)
- [integrations/deepseek-plugin/tests/apply.test.ts](integrations/deepseek-plugin/tests/apply.test.ts)
- [integrations/deepseek-plugin/tests/telemetry.test.ts](integrations/deepseek-plugin/tests/telemetry.test.ts)
- [integrations/mem0-strands/README.md](integrations/mem0-strands/README.md)
- [integrations/mem0-strands/python/pyproject.toml](integrations/mem0-strands/python/pyproject.toml)
- [integrations/mem0-strands/python/src/mem0_strands/store.py](integrations/mem0-strands/python/src/mem0_strands/store.py)
- [integrations/mem0-strands/python/src/mem0_strands/telemetry.py](integrations/mem0-strands/python/src/mem0_strands/telemetry.py)

</details>



## Purpose and Scope

This page documents the technical integrations between Mem0 and popular AI agent frameworks, including LangChain, LangGraph, LlamaIndex, CrewAI, Agno, AutoGen, Mastra, Google ADK, OpenAI Agents SDK, and Strands Agents. It details how these frameworks utilize Mem0's core classes (`Memory` and `MemoryClient`) to maintain persistent, context-aware memory across agent executions, tool calls, and multi-agent handoffs.

Sources: `[docs/integrations/agno.mdx:6-15]`, `[docs/integrations/langchain.mdx:6-14]`, `[mem0/memory/main.py:172-385]()`

## Core Memory API Integration

Agent frameworks interact with Mem0 by invoking fundamental memory management primitives. The underlying architecture bridges framework execution loops with Mem0's vector and graph persistence layers via `Memory` `[mem0/memory/main.py:172-259]()` and `MemoryClient` `[mem0/memory/main.py:172-385]()`.

Title: Memory Operation Pipeline
```mermaid
graph TB
    AgentFramework["AgentFramework"]
    
    subgraph "Core API Methods"
        AddOp["add(messages, user_id, agent_id, run_id)<br/>mem0/memory/main.py:172-259"]
        SearchOp["search(query, user_id, agent_id, run_id, limit)<br/>mem0/memory/main.py:260-385"]
        GetAllOp["get_all(user_id, agent_id, run_id, filters)<br/>mem0/memory/main.py:386-450"]
    end
    
    subgraph "Internal Processing"
        AddToVector["_add_to_vector_store()"]
        AddToGraph["_add_to_graph()"]
        SearchVector["_search_vector_store()"]
        VectorStoreOps["VectorStoreFactory.create()"]
    end
    
    AgentFramework --> AddOp
    AgentFramework --> SearchOp
    AgentFramework --> GetAllOp
    
    AddOp --> AddToVector
    AddOp --> AddToGraph
    AddToVector --> VectorStoreOps
    
    SearchOp --> SearchVector
    SearchVector --> VectorStoreOps
```
Sources: `[mem0/memory/main.py:172-450]()`, `[mem0/memory/main.py:87-165]()`

## LangChain and LangGraph Integrations

LangChain and LangGraph manage conversation flow and graph state while invoking Mem0 for state persistence and retrieval `[docs/integrations/langchain.mdx:6-14]`, `[docs/integrations/langgraph.mdx:6-7]()`.

Title: LangGraph State Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserQuery["'What was the issue with my TV?'"]
        SupportReply["'Checking TV model...'"]
    end

    subgraph "CodeEntitySpace"
        State["State(TypedDict)<br/>docs/integrations/langgraph.mdx:53-56"]
        ChatbotNode["chatbot(state)<br/>docs/integrations/langgraph.mdx:65-110"]
        MemSearch["mem0.search()<br/>docs/integrations/langgraph.mdx:71"]
        LLMInvoke["llm.invoke()<br/>docs/integrations/langgraph.mdx:84"]
    end

    UserQuery --> State
    State --> ChatbotNode
    ChatbotNode --> MemSearch
    MemSearch --> LLMInvoke
    LLMInvoke --> SupportReply
```

- **LangChain**: Implements helper functions (`retrieve_context`, `save_interaction`) that format retrieved memories into system prompt messages injected alongside `ChatPromptTemplate` `[docs/integrations/langchain.mdx:54-135]()`.
- **LangGraph**: Defines a `State` TypedDict with `messages` and `mem0_user_id`. The `chatbot` node queries Mem0 using the latest message before invoking the language model `[docs/integrations/langgraph.mdx:53-110]()`.

Sources: `[docs/integrations/langchain.mdx:6-135]`, `[docs/integrations/langgraph.mdx:6-110]()`

## LlamaIndex Integration

LlamaIndex integrates Mem0 via the `llama-index-memory-mem0` package, exposing `Mem0Memory` for `ReAct` and `FunctionCalling` agents `[docs/integrations/llama-index.mdx:3-9]()`.

- **`Mem0Memory` Initialization**: Instantiated via `Mem0Memory.from_client()` or `Mem0Memory.from_config()` with a context dictionary containing identity keys (`user_id`, `agent_id`, `run_id`) `[docs/integrations/llama-index.mdx:39-55]()`.
- **Message Limit Control**: The `search_msg_limit` parameter regulates how many recent chat messages are evaluated during semantic retrieval `[docs/integrations/llama-index.mdx:58-62]()`.

Sources: `[docs/integrations/llama-index.mdx:3-107]()`

## CrewAI and AutoGen Integrations

Multi-agent frameworks utilize Mem0 to establish shared context across autonomous agent teams `[docs/integrations/autogen.mdx:6-10]()`.

- **CrewAI**: Configures task execution and agent workflows while maintaining external persistence through explicit `MemoryClient` calls to store user preferences and retrieve context per task description `[docs/integrations/crewai.mdx:51-86]()`, `[docs/integrations/crewai.mdx:111-122]()`.
- **AutoGen**: Integrates `ConversableAgent` with `MemoryClient` to store conversation turns (`memory_client.add()`) and fetch relevant background details (`memory_client.search()`) before reply generation `[docs/integrations/autogen.mdx:43-92]()`.

Sources: `[docs/integrations/autogen.mdx:6-92]`, `[docs/integrations/crewai.mdx:6-122]()`

## Agno and Google ADK Integrations

- **Agno**: Provides native memory tools (`Mem0Tools`) or direct `MemoryClient` usage, enabling multimodal memory storage and retrieval for text and image interactions `[docs/integrations/agno.mdx:31-52]`, `[docs/integrations/agno.mdx:173-180]()`.
- **Google ADK**: Implements `Mem0MemoryService` extending `BaseMemoryService` to handle `search_memory` and `add_session_to_memory`, working alongside `save_session_to_memory` callbacks for turn-based persistence `[docs/integrations/google-ai-adk.mdx:45-152]()`.

Sources: `[docs/integrations/agno.mdx:6-180]`, `[docs/integrations/google-ai-adk.mdx:6-152]()`

## OpenAI Agents SDK, Mastra, and Strands Agents Integrations

- **OpenAI Agents SDK**: Uses `@function_tool` decorators to define `search_memory` and `save_memory` tools that agents invoke dynamically during execution and multi-agent handoffs `[docs/integrations/openai-agents-sdk.mdx:44-57]`, `[docs/integrations/openai-agents-sdk.mdx:131-139]()`.
- **Mastra**: Connects via `@mastra/mem0` using `Mem0Integration` to supply asynchronous background memory tools (`Mem0-remember` and `Mem0-memorize`) `[docs/integrations/mastra.mdx:6-94]()`.
- **Strands Agents**: Maps agent execution sessions and states into persistent memory collections via dedicated store modules (`integrations/mem0-strands/python/src/mem0_strands/store.py`) `[integrations/mem0-strands/python/src/mem0_strands/store.py]()`.

Sources: `[docs/integrations/openai-agents-sdk.mdx:6-139]`, `[docs/integrations/mastra.mdx:6-94]`, `[integrations/mem0-strands/python/src/mem0_strands/store.py]()`

## Framework Comparison Summary

| Framework | Integration Method | Primary Use Case |
|-----------|--------------------|------------------|
| **LangChain** | Prompt Templates / Tools | Conversational tool-calling agents |
| **LangGraph** | `StateGraph` nodes | Stateful workflow graphs |
| **LlamaIndex** | `Mem0Memory` class | ReAct and FunctionCalling agents |
| **CrewAI** | Explicit client / External Memory | Multi-agent task persistence |
| **Agno** | `Mem0Tools` / Direct Client | Multimodal text/image memory |
| **AutoGen** | `ConversableAgent` | Conversational multi-agent bots |
| **Mastra** | `@mastra/mem0` tools | Tool-based memory control |
| **Google ADK** | `Mem0MemoryService` | Hierarchical multi-agent workflows |
| **OpenAI Agents SDK**| `@function_tool` | Agent handoffs and shared memory |
| **Strands Agents** | `mem0_strands` store | Native Strands agent execution store |

Sources: `[docs/integrations/langchain.mdx:6-14]`, `[docs/integrations/langgraph.mdx:6-7]`, `[docs/integrations/llama-index.mdx:3-9]`, `[docs/integrations/crewai.mdx:6-7]`, `[docs/integrations/agno.mdx:6-15]`, `[docs/integrations/autogen.mdx:6-10]`, `[docs/integrations/mastra.mdx:6-7]`, `[docs/integrations/google-ai-adk.mdx:6-7]`, `[docs/integrations/openai-agents-sdk.mdx:6-7]`, `[integrations/mem0-strands/python/src/mem0_strands/store.py]()`

---

# Page: OpenClaw Plugin

# OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/opencode-plugin-checks.yml](.github/workflows/opencode-plugin-checks.yml)
- [integrations/agent-plugin-core/typescript/src/telemetry.ts](integrations/agent-plugin-core/typescript/src/telemetry.ts)
- [integrations/agent-plugin-core/typescript/tests/telemetry.test.ts](integrations/agent-plugin-core/typescript/tests/telemetry.test.ts)
- [integrations/openclaw/cli/config-file.ts](integrations/openclaw/cli/config-file.ts)
- [integrations/openclaw/config.ts](integrations/openclaw/config.ts)
- [integrations/openclaw/index.test.ts](integrations/openclaw/index.test.ts)
- [integrations/openclaw/index.ts](integrations/openclaw/index.ts)
- [integrations/openclaw/openclaw-plugin-sdk.d.ts](integrations/openclaw/openclaw-plugin-sdk.d.ts)
- [integrations/openclaw/openclaw.plugin.json](integrations/openclaw/openclaw.plugin.json)
- [integrations/openclaw/package.json](integrations/openclaw/package.json)
- [integrations/openclaw/pnpm-lock.yaml](integrations/openclaw/pnpm-lock.yaml)
- [integrations/openclaw/pnpm-workspace.yaml](integrations/openclaw/pnpm-workspace.yaml)
- [integrations/openclaw/providers.ts](integrations/openclaw/providers.ts)
- [integrations/openclaw/skill-loader.test.ts](integrations/openclaw/skill-loader.test.ts)
- [integrations/openclaw/skill-loader.ts](integrations/openclaw/skill-loader.ts)
- [integrations/openclaw/telemetry.ts](integrations/openclaw/telemetry.ts)
- [integrations/openclaw/tests/config-file.test.ts](integrations/openclaw/tests/config-file.test.ts)
- [integrations/openclaw/tests/config.test.ts](integrations/openclaw/tests/config.test.ts)
- [integrations/openclaw/tests/providers.test.ts](integrations/openclaw/tests/providers.test.ts)
- [integrations/openclaw/tests/telemetry.test.ts](integrations/openclaw/tests/telemetry.test.ts)
- [integrations/openclaw/types.ts](integrations/openclaw/types.ts)
- [integrations/opencode-plugin/package.json](integrations/opencode-plugin/package.json)
- [integrations/pi-agent-plugin/package.json](integrations/pi-agent-plugin/package.json)
- [integrations/pi-agent-plugin/pnpm-lock.yaml](integrations/pi-agent-plugin/pnpm-lock.yaml)
- [integrations/pi-agent-plugin/pnpm-workspace.yaml](integrations/pi-agent-plugin/pnpm-workspace.yaml)
- [mem0-ts/pnpm-workspace.yaml](mem0-ts/pnpm-workspace.yaml)

</details>



This page documents the `@mem0/openclaw-mem0` plugin, which integrates Mem0 into the OpenClaw agent framework. It provides automated memory capture and recall, specialized memory tools, multi-agent isolation namespaces, CLI configuration commands, and structured skill loading.

Sources: `[integrations/openclaw/index.ts:1-17]`, `[integrations/openclaw/package.json:2-6]`

---

## 1. Architecture and Plugin Registration

The plugin interfaces with OpenClaw via the `definePluginEntry` API function [integrations/openclaw/index.ts:19](). It reads configuration parameters, parses authentication credentials from `openclaw.json` or plugin configurations, and provisions backend handlers for either cloud platform execution or self-hosted open-source operation [integrations/openclaw/index.ts:98-110]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentRuntime[""OpenClaw Agent Turn Lifecycle""]
        ConfigLoad[""Plugin Configuration & Auth Resolution""]
    end

    subgraph "CodeEntitySpace"
        Entry[""definePluginEntry()<br/>integrations/openclaw/index.ts:90""]
        Schema[""mem0ConfigSchema<br/>integrations/openclaw/config.ts""]
        Factory[""createProvider()<br/>integrations/openclaw/providers.ts""]
        BackPlatform[""PlatformBackend<br/>integrations/openclaw/backend/platform.ts""]
        BackOSS[""providerToBackend()<br/>integrations/openclaw/providers.ts""]
    end

    ConfigLoad --> Schema
    Schema --> Entry
    Entry --> Factory
    Factory --> BackPlatform
    Factory --> BackOSS
    AgentRuntime --> Entry
```
Sources: `[integrations/openclaw/index.ts:90-184]`, `[integrations/openclaw/config.ts:1-20]`

---

## 2. Providers and Backend System

The plugin unifies interactions through the `Mem0Provider` interface, providing concrete implementations for cloud-hosted environments (`PlatformProvider`) and self-hosted vector databases (`OSSProvider`). It supports tool definitions including search, add, get, list, update, delete, and event statuses as defined in the plugin manifest [integrations/openclaw/openclaw.plugin.json:14-19]().

| Class / Component | Role & Responsibility | Code Reference |
|-------------------|----------------------|----------------|
| `PlatformProvider` | Wraps the `MemoryClient` SDK to execute cloud memory operations. | `[integrations/openclaw/providers.ts:88-140]()` |
| `OSSProvider` | Wraps local embedding and vector store instances for self-hosted execution. | `[integrations/openclaw/providers.ts:215-255]()` |
| `PlatformBackend` | Handles remote API request serialization and transport for platform mode. | `[integrations/openclaw/backend/platform.ts:1-50]()` |

Sources: `[integrations/openclaw/providers.ts:88-190]`, `[integrations/openclaw/openclaw.plugin.json:14-19]`

---

## 3. Memory Tools

The plugin registers core tools that agents can invoke dynamically during task execution to inspect, store, and modify memories, alongside event status telemetry tools [integrations/openclaw/openclaw.plugin.json:14-19]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentToolUse[""Agent Memory Tool Calls""]
    end

    subgraph "CodeEntitySpace"
        ToolIndex[""registerAllTools()<br/>integrations/openclaw/tools/index.ts""]
        Add[""memory_add"<br/>integrations/openclaw/providers.ts:119""]
        Search[""memory_search"<br/>integrations/openclaw/providers.ts:142""]
        Get[""memory_get"<br/>integrations/openclaw/providers.ts:166""]
        List[""memory_list"<br/>integrations/openclaw/providers.ts:172""]
    end

    AgentToolUse --> ToolIndex
    ToolIndex --> Add
    ToolIndex --> Search
    ToolIndex --> Get
    ToolIndex --> List
```
Sources: `[integrations/openclaw/index.ts:53]`, `[integrations/openclaw/openclaw.plugin.json:14-19]`

---

## 4. Auto-Recall and Auto-Capture Mechanisms

The plugin intercepts conversation lifecycle turns to provide zero-effort memory synchronization.

- **Auto-Recall**: Automatically queries relevant memories prior to agent generation using `recall()` helpers and semantic similarity scoring [integrations/openclaw/index.ts:11]().
- **Auto-Capture**: Filters conversation transcripts via `filterMessagesForExtraction()` and stores durable facts after agent execution completes [integrations/openclaw/index.ts:12]().

Sources: `[integrations/openclaw/index.ts:11-12]`, `[integrations/openclaw/filtering.ts:1-30]`, `[integrations/openclaw/recall.ts:1-49]`

---

## 5. Multi-Agent Isolation

To prevent memory pollution across separate agents and execution contexts, the plugin routes memory writes and reads through namespaced identifiers [integrations/openclaw/index.ts:13-14]().

- Functions such as `effectiveUserId()`, `agentUserId()`, and `resolveUserId()` dynamically partition keys based on `sessionKey`, `agentId`, and base user configurations [integrations/openclaw/index.ts:38-43]().

Sources: `[integrations/openclaw/index.ts:13-14]`, `[integrations/openclaw/isolation.ts:1-50]`

---

## 6. CLI Commands

The plugin registers command-line interface extensions to support configuration, initialization, status checking, and manual searches directly from the terminal [integrations/openclaw/index.ts:15]().

- Handled via `registerCliCommands()` and integrated with persistent auth reads in `readPluginAuth()` [integrations/openclaw/index.ts:51-52]().

Sources: `[integrations/openclaw/index.ts:15]`, `[integrations/openclaw/cli/commands.ts:1-40]`, `[integrations/openclaw/cli/config-file.ts:1-30]`

---

## 7. Skills Loader and Prompt Generation

The `skill-loader.ts` module parses structured markdown skill documents, validates paths against traversal attacks, and injects user-defined configuration categories into prompt templates [integrations/openclaw/skill-loader.test.ts:1-50]().

- **Path Validation**: `safePath()` ensures file resolution remains strictly inside the package-owned skills directory [integrations/openclaw/skill-loader.test.ts:16-33]().
- **Domain Overlays**: Merges modular domain instructions (e.g., companion mode) with baseline memory triage prompts [integrations/openclaw/skill-loader.test.ts:38-40]().

Sources: `[integrations/openclaw/skill-loader.ts:1-148]`, `[integrations/openclaw/skill-loader.test.ts:1-170]`

---

# Page: Voice and Multimodal

# Voice and Multimodal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/companions/quickstart-demo.mdx](docs/cookbooks/companions/quickstart-demo.mdx)
- [docs/cookbooks/companions/travel-assistant.mdx](docs/cookbooks/companions/travel-assistant.mdx)
- [docs/cookbooks/frameworks/llamaindex-react.mdx](docs/cookbooks/frameworks/llamaindex-react.mdx)
- [docs/cookbooks/integrations/agents-sdk-tool.mdx](docs/cookbooks/integrations/agents-sdk-tool.mdx)
- [docs/cookbooks/integrations/aws-bedrock.mdx](docs/cookbooks/integrations/aws-bedrock.mdx)
- [docs/core-concepts/memory-evaluation.mdx](docs/core-concepts/memory-evaluation.mdx)
- [docs/integrations/agentops.mdx](docs/integrations/agentops.mdx)
- [docs/integrations/agno.mdx](docs/integrations/agno.mdx)
- [docs/integrations/autogen.mdx](docs/integrations/autogen.mdx)
- [docs/integrations/aws-bedrock.mdx](docs/integrations/aws-bedrock.mdx)
- [docs/integrations/elevenlabs.mdx](docs/integrations/elevenlabs.mdx)
- [docs/integrations/flowise.mdx](docs/integrations/flowise.mdx)
- [docs/integrations/google-ai-adk.mdx](docs/integrations/google-ai-adk.mdx)
- [docs/integrations/langchain.mdx](docs/integrations/langchain.mdx)
- [docs/integrations/langgraph.mdx](docs/integrations/langgraph.mdx)
- [docs/integrations/livekit.mdx](docs/integrations/livekit.mdx)
- [docs/integrations/openai-agents-sdk.mdx](docs/integrations/openai-agents-sdk.mdx)
- [docs/integrations/pipecat.mdx](docs/integrations/pipecat.mdx)
- [docs/open-source/features/custom-instructions.mdx](docs/open-source/features/custom-instructions.mdx)
- [docs/open-source/features/multimodal-support.mdx](docs/open-source/features/multimodal-support.mdx)

</details>



This page documents Mem0's support for voice agent integrations and multimodal memory capabilities. It covers how to integrate Mem0 with real-time voice platforms like LiveKit, PipeCat, and ElevenLabs, and how to store and retrieve multimodal memories containing images alongside text.

---

## Multimodal Memory Support

Mem0 supports storing multimodal content in memories, allowing you to save and retrieve conversations that include both text and images. This is particularly useful for AI applications that process visual information alongside natural language.

### Multimodal Message Format

Messages can contain either plain text or structured multimodal content. The system uses specialized parsing logic to handle these inputs. The `parse_vision_messages` function in `mem0/memory/utils.py` is responsible for processing messages that contain `image_url` types [mem0/memory/utils.py:178-182](). If an LLM is provided to the parser, it uses `get_image_description` to generate text descriptions of images which are then used for memory extraction [mem0/memory/utils.py:206-207]().

Title: "Multimodal Entity Relationship"
```mermaid
classDiagram
    class "messages (list)" as Messages {
        +string role
        +Union content
    }

    class "content (list/dict)" as MultiModalMessages {
        +string type
        +ImageUrl image_url
    }

    class "image_url (dict)" as ImageUrl {
        +string url
        +string detail
    }

    Messages --> MultiModalMessages : "content can be list of blocks"
    MultiModalMessages --> ImageUrl : "contains vision data"

    note for Messages "role: 'user' | 'assistant' | 'system'"
    note for MultiModalMessages "type: 'image_url' | 'text'"
```
Sources: [mem0/memory/utils.py:178-207](), [docs/integrations/agno.mdx:107-124](), [docs/integrations/agno.mdx:176-183]()

### Implementation with Platform Client and Multimodal Add
The multimodal support guide demonstrates how to pass local images using base64 encoding or online images via URL within message objects. When `client.add` is called with these messages, Mem0 processes the visual content [docs/open-source/features/multimodal-support.mdx:37-49]().

```python
import base64
from mem0 import MemoryClient

client = MemoryClient()

def store_multimodal_interaction(image_path, user_input, user_id):
    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode("utf-8")

    messages = [
        {
            "role": "user",
            "content": {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }
            }
        }
    ]
    client.add(messages, user_id=user_id)
```
Sources: [docs/open-source/features/multimodal-support.mdx:130-145](), [mem0/memory/utils.py:153-175]()

---

## Voice Agent Integrations

Mem0 integrates with real-time voice platforms to provide conversational memory for voice agents. These integrations enable agents to remember context across voice interactions by utilizing asynchronous clients to maintain low latency.

Title: "Voice Integration Component Map"
```mermaid
graph TB
    subgraph "Voice_Platform_Layer"
        Livekit["Livekit Agents SDK"]
        Pipecat["Pipecat Framework"]
        ElevenLabs["ElevenLabs Conversational AI"]
        GoogleADK["Google ADK"]
    end

    subgraph "Code_Entity_Space"
        AsyncMemoryClient["AsyncMemoryClient<br/>(mem0.memory.main.AsyncMemoryClient)"]
        MemoryClient["MemoryClient<br/>(mem0.memory.main.MemoryClient)"]
        Mem0MemoryService["Mem0MemoryService<br/>(pipecat.services.mem0.Mem0MemoryService)"]
        ClientTools["ClientTools<br/>(elevenlabs.conversational_ai.conversation.ClientTools)"]
    end

    subgraph "Intelligence_Storage"
        LlmFactory["LlmFactory<br/>(mem0.llms.factory.LlmFactory)"]
        VectorStore["VectorStoreBase<br/>(mem0.vector_stores.base.VectorStoreBase)"]
    end

    Livekit --> AsyncMemoryClient
    ElevenLabs --> ClientTools
    ClientTools --> AsyncMemoryClient
    GoogleADK --> MemoryClient
    Pipecat --> Mem0MemoryService

    AsyncMemoryClient --> LlmFactory
    MemoryClient --> LlmFactory
    LlmFactory --> VectorStore
```
Sources: [docs/integrations/livekit.mdx:51-62](), [docs/integrations/elevenlabs.mdx:47-53](), [docs/integrations/google-ai-adk.mdx:57-63](), [docs/integrations/pipecat.mdx:31-46]()

### Livekit Integration

Livekit uses an asynchronous agent model. The `MemoryEnabledAgent` class extends the standard Livekit `Agent` to intercept user turns and inject RAG (Retrieval-Augmented Generation) context from Mem0 [docs/integrations/livekit.mdx:78-92]().

Title: "Livekit Memory Logic Flow"
```mermaid
sequenceDiagram
    participant U as "User (Voice)"
    participant LK as "livekit.agents.Agent"
    participant M as "mem0.AsyncMemoryClient"
    participant LLM as "livekit.plugins.openai.LLM"

    U->>LK: "on_user_turn_completed"
    LK->>M: "add(new_message.text_content, user_id)"
    LK->>M: "search(query, filters={user_id})"
    M-->>LK: "search_results"
    LK->>LK: "turn_ctx.add_message(role='assistant', content=full_context)"
    LK->>LLM: "generate_reply()"
    LLM-->>LK: "Context-aware response"
    LK-->>U: "Voice Output"
```
Sources: [docs/integrations/livekit.mdx:101-140]()

### Pipecat Integration

Mem0 integrates with [Pipecat](https://pipecat.ai) via the `Mem0MemoryService` [docs/integrations/pipecat.mdx:28-31](). This service enhances the conversational context by retrieving memories between the user context aggregator and the LLM service in the pipeline [docs/integrations/pipecat.mdx:48-63]().

**Configuration Parameters:**
- `search_limit`: Maximum memories to retrieve per query [docs/integrations/pipecat.mdx:39]().
- `search_threshold`: Relevance threshold (0.0 to 1.0) [docs/integrations/pipecat.mdx:40]().
- `add_as_system_message`: Boolean to add memories as system or user messages [docs/integrations/pipecat.mdx:42]().

### ElevenLabs Integration

ElevenLabs Conversational AI connects to Mem0 by registering tool definitions using `ClientTools` and an `AsyncMemoryClient` instance [docs/integrations/elevenlabs.mdx:107-114](). 

**Key Functions:**
- `add_memories`: Accepts a parameter message and stores it via `mem0_client.add` scoped to `USER_ID` [docs/integrations/elevenlabs.mdx:122-129]().
- `retrieve_memories`: Accepts a message search query, sets up search filters (`{"user_id": USER_ID}`), queries memories via `mem0_client.search`, and returns concatenated results [docs/integrations/elevenlabs.mdx:131-150]().
- **Tool Registration**: Registered with the ElevenLabs agent session using `client_tools.register("addMemories", add_memories, is_async=True)` and `client_tools.register("retrieveMemories", retrieve_memories, is_async=True)` [docs/integrations/elevenlabs.mdx:175-176]().

### Google ADK Integration

Google Agent Development Kit (ADK) uses a native `MemoryService` interface. The `Mem0MemoryService` class implements `BaseMemoryService` to bridge ADK workflows with the Mem0 Platform [docs/integrations/google-ai-adk.mdx:57-63]().

**Key Features:**
- **Search Memory**: Performs semantic search using `MemoryClient.search` with `AND` filters for `user_id` and `app_id` [docs/integrations/google-ai-adk.mdx:65-79]().
- **Session Persistence**: Implements `add_session_to_memory` to parse ADK events and store them as user/assistant messages in Mem0 [docs/integrations/google-ai-adk.mdx:102-134]().
- **Auto-Save Callback**: Uses an `after_agent_callback` to ensure session history is persisted after every agent turn [docs/integrations/google-ai-adk.mdx:145-153]().

---

## Technical Data Flow

### Memory Retrieval and Injection

In multimodal and voice contexts, memories are retrieved and formatted into the system prompt or conversation history to provide context. 

| Platform | Injection Method | Key Function/Class |
| :--- | :--- | :--- |
| **Agno** | Manual Prompt Construction | `MemoryClient.search(...)` [docs/integrations/agno.mdx:129-130]() |
| **Livekit** | `turn_ctx.add_message` | `AsyncMemoryClient.search(...)` [docs/integrations/livekit.mdx:116-134]() |
| **Pipecat** | Pipeline Middleware | `Mem0MemoryService` [docs/integrations/pipecat.mdx:31-46]() |
| **ElevenLabs** | Tool Calling / Callbacks | `AsyncMemoryClient.search(...)` [docs/integrations/elevenlabs.mdx:139-142]() |
| **Google ADK** | `load_memory` Tool | `Mem0MemoryService.search_memory` [docs/integrations/google-ai-adk.mdx:66-79]() |

### Memory Persistence Patterns

For voice and multimodal agents, persistence usually happens after a user turn or complete interaction.

1. **User Turn Persistence**: Livekit captures the user's message immediately upon turn completion via `mem0_client.add` [docs/integrations/livekit.mdx:101-109]().
2. **Interaction Persistence**: Agno and LangGraph store the pair of `user` and `assistant` messages to preserve the relationship between prompt and response [docs/integrations/agno.mdx:153-155](), [docs/integrations/langgraph.mdx:87-99]().
3. **Vision Processing**: The `parse_vision_messages` utility handles the extraction of textual context from multimodal inputs before storage [mem0/memory/utils.py:178-205]().

---

## Best Practices for Voice and Multimodal

### 1. Latency Management
Use `AsyncMemoryClient` in voice environments (like Livekit and ElevenLabs) to prevent memory operations from blocking the real-time audio stream processing [docs/integrations/livekit.mdx:51-51](), [docs/integrations/elevenlabs.mdx:47-47]().

### 2. Context Filtering
Always apply `filters={"user_id": user_id}` during searches to ensure isolation. Most integrations like Agno, Livekit, ElevenLabs, and Google ADK enforce this pattern [docs/integrations/agno.mdx:129-129](), [docs/integrations/livekit.mdx:118-118](), [docs/integrations/elevenlabs.mdx:136-136](), [docs/integrations/google-ai-adk.mdx:77-77]().

### 3. Vision Details
When using multimodal support, the `vision_details` parameter (defaulting to "auto") in `parse_vision_messages` controls the level of detail processed by the vision LLM [mem0/memory/utils.py:178-179]().

### 4. Prompt Sanitization
Use `remove_code_blocks` and `extract_json` utilities when processing LLM responses that might contain markdown or thought blocks before storing them as memories [mem0/memory/utils.py:115-130](), [mem0/memory/utils.py:133-150]().

Sources: [mem0/memory/utils.py:1-210](), [docs/integrations/livekit.mdx:1-184](), [docs/integrations/elevenlabs.mdx:1-208](), [docs/integrations/google-ai-adk.mdx:1-199](), [docs/integrations/agno.mdx:1-198](), [docs/integrations/langgraph.mdx:1-176](), [docs/integrations/pipecat.mdx:1-213]()

---

# Page: Workflow Automation Tools

# Workflow Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/integrations/hermes.mdx](docs/integrations/hermes.mdx)
- [integrations/AGENTS.md](integrations/AGENTS.md)
- [integrations/hermes-plugin-mem0/.gitignore](integrations/hermes-plugin-mem0/.gitignore)
- [integrations/hermes-plugin-mem0/LICENSE](integrations/hermes-plugin-mem0/LICENSE)
- [integrations/hermes-plugin-mem0/README.md](integrations/hermes-plugin-mem0/README.md)
- [integrations/hermes-plugin-mem0/__init__.py](integrations/hermes-plugin-mem0/__init__.py)
- [integrations/hermes-plugin-mem0/_backend.py](integrations/hermes-plugin-mem0/_backend.py)
- [integrations/hermes-plugin-mem0/_openai_llm.py](integrations/hermes-plugin-mem0/_openai_llm.py)
- [integrations/hermes-plugin-mem0/_oss_providers.py](integrations/hermes-plugin-mem0/_oss_providers.py)
- [integrations/hermes-plugin-mem0/_setup.py](integrations/hermes-plugin-mem0/_setup.py)
- [integrations/n8n-nodes-mem0/package.json](integrations/n8n-nodes-mem0/package.json)
- [integrations/n8n-nodes-mem0/pnpm-lock.yaml](integrations/n8n-nodes-mem0/pnpm-lock.yaml)
- [integrations/zapier-mem0/package.json](integrations/zapier-mem0/package.json)
- [integrations/zapier-mem0/pnpm-lock.yaml](integrations/zapier-mem0/pnpm-lock.yaml)
- [integrations/zapier-mem0/pnpm-workspace.yaml](integrations/zapier-mem0/pnpm-workspace.yaml)
- [integrations/zapier-mem0/src/authentication.ts](integrations/zapier-mem0/src/authentication.ts)
- [integrations/zapier-mem0/src/creates/add_memory.ts](integrations/zapier-mem0/src/creates/add_memory.ts)
- [integrations/zapier-mem0/src/creates/delete_memory.ts](integrations/zapier-mem0/src/creates/delete_memory.ts)
- [integrations/zapier-mem0/src/searches/get_memories.ts](integrations/zapier-mem0/src/searches/get_memories.ts)
- [integrations/zapier-mem0/src/searches/search_memories.ts](integrations/zapier-mem0/src/searches/search_memories.ts)
- [integrations/zapier-mem0/test/setup.ts](integrations/zapier-mem0/test/setup.ts)
- [integrations/zapier-mem0/test/unit.test.ts](integrations/zapier-mem0/test/unit.test.ts)

</details>



## Purpose and Scope

This document details Mem0's workflow automation tools and third-party integrations, specifically focusing on the n8n community node, Zapier application (creates, searches, and authentication), Flowise nodes, AgentOps observability, Hermes plugin, and Raycast extensions. These integrations enable developers and non-technical users to connect long-term memory capabilities into low-code automation pipelines, agents, and desktop utilities without manual boilerplate code.

For agent framework integrations (LangChain, CrewAI), see **9.1 Agent Frameworks**. For protocol-based integrations, see **9.5 MCP Server and AI Coding Agents**.

Sources: `integrations/n8n-nodes-mem0/package.json:2-12](), `integrations/zapier-mem0/package.json:2-11](), `docs/integrations/hermes.mdx:2-6]()

---

## Integration Architecture & Data Flow

The following diagram bridges natural language workflows and automation tools to code entities within the Mem0 integration packages.

### Workflow Tool to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language & Automation Space"
        n8nFlow["n8n Workflow<br/>'Mem0 Node'"]
        ZapierZap["Zapier Zap<br/>'Add / Search Memory'"]
        HermesCLI["Hermes Agent CLI<br/>'MemoryProvider'"]
        FlowiseUI["Flowise UI<br/>'Mem0 Node'"]
        RaycastExt["Raycast Extension<br/>'Quick Memory'"]
    end
    
    subgraph "Integration Package Layer"
        n8nPkg["integrations/n8n-nodes-mem0<br/>'Mem0.node.ts'"]
        ZapierPkg["integrations/zapier-mem0<br/>'add_memory.ts' / 'authentication.ts'"]
        HermesPkg["integrations/hermes-plugin-mem0<br/>'__init__.py'"]
        FlowisePkg["Flowise Integration<br/>'MemoryNode'"]
        RaycastPkg["Raycast Extension<br/>'CommandExecutor'"]
    end
    
    subgraph "Mem0 Core Client Layer"
        MemoryClient["'MemoryClient' / 'AsyncMemoryClient'"]
        RESTApi["'v3/memories/add/' / 'v1/event/'"]
    end
    
    n8nFlow --> n8nPkg
    ZapierZap --> ZapierPkg
    HermesCLI --> HermesPkg
    FlowiseUI --> FlowisePkg
    RaycastExt --> RaycastPkg

    n8nPkg --> RESTApi
    ZapierPkg --> RESTApi
    HermesPkg --> RESTApi
    FlowisePkg --> MemoryClient
    RaycastPkg --> MemoryClient
```

Sources: `integrations/n8n-nodes-mem0/package.json:43-51](), `integrations/zapier-mem0/src/creates/add_memory.ts:30-92](), `integrations/hermes-plugin-mem0/__init__.py:20-40]()

---

## n8n Community Node

The `@mem0/n8n-nodes-mem0` package provides an n8n community node allowing workflows to perform full CRUD operations on long-term memories with asynchronous background fact extraction `[integrations/n8n-nodes-mem0/package.json:2-12]().`

### Implementation and Polling Mechanics
- **Credentials (`Mem0Api`)**: Injects the required API key as an `Authorization: Token <apiKey>` header into all outbound requests `[integrations/n8n-nodes-mem0/package.json:45-47]()`.
- **Node Execution**: The `Mem0` node parses operational parameters (`add`, `search`, `get`, `getAll`, `update`, `delete`) and routes them through the n8n workflow execution engine `[integrations/n8n-nodes-mem0/package.json:48-51]()`.

Sources: `integrations/n8n-nodes-mem0/package.json:2-51]()

---

## Zapier App Integration

The `@mem0/zapier` package integrates Mem0 into Zapier automation workflows, offering authentication schemes, search actions, and memory creation triggers `[integrations/zapier-mem0/package.json:2-12]()`.

### Authentication and Core Actions
- **Authentication (`authentication.ts`)**: Validates API credentials against the Mem0 platform endpoint and manages OAuth/API token injection `[integrations/zapier-mem0/src/authentication.ts:1-25]()`.
- **Add Memory (`add_memory.ts`)**: Manages input sanitization, boolean coercion (e.g., handling string values like `'false'`), and asynchronous polling for fact extraction jobs `[integrations/zapier-mem0/src/creates/add_memory.ts:30-92]()`.

### Zapier Add Memory Event Polling Flow

```mermaid
graph TD
    Start([Execute add_memory]) --> PostReq["POST /v3/memories/add/"]
    PostReq --> CheckWait{waitForCompletion?}
    CheckWait -- "No" --> ReturnEvent["Return event_id / PENDING"]
    CheckWait -- "Yes" --> PollLoop["Poll GET /v1/event/{id}/"]
    PollLoop --> StatusCheck{Status?}
    StatusCheck -- "SUCCEEDED" --> ReturnData["Return Resolved Memories"]
    StatusCheck -- "FAILED" --> ThrowError["Throw Mem0EventFailed Error"]
    StatusCheck -- "PENDING/RUNNING" --> Sleep["Sleep 1500ms (MAX 40 attempts)"]
    Sleep --> PollLoop
```

Sources: `integrations/zapier-mem0/src/creates/add_memory.ts:3-92](), `integrations/zapier-mem0/package.json:57-59](), `integrations/zapier-mem0/test/unit.test.ts:36-78]()

---

## Hermes Plugin Integration

The `integrations/hermes-plugin-mem0` package provides a standalone `MemoryProvider` plugin for the Hermes Agent CLI, enabling persistent memory via Mem0 Platform, a self-hosted server, or in-process OSS execution `[integrations/hermes-plugin-mem0/__init__.py:1-12]()`.

### Core Lifecycle Mechanisms
- **Current-Turn Recall**: Searches stored memories for the current user input with a bounded wait (`_PREFETCH_WAIT_SECS = 3`), injecting results into the model system prompt when retrieved in time `[integrations/hermes-plugin-mem0/__init__.py:20-30]()`.
- **Background Fact Extraction**: Sends the user message and assistant response to Mem0 asynchronously after a turn finishes. Messages are truncated via `_truncate_for_sync()` adhering to `_SYNC_MSG_MAX_CHARS = 450` to fit embedding and LLM window limits `[integrations/hermes-plugin-mem0/__init__.py:36-67]()`.
- **Circuit Breaker**: Trips after `_BREAKER_THRESHOLD = 5` consecutive non-client failures, pausing API calls for `_BREAKER_COOLDOWN_SECS = 120` seconds `[integrations/hermes-plugin-mem0/__init__.py:28-31]()`.

### Agent Tools
The plugin exposes four tools to the agent runtime `[integrations/hermes-plugin-mem0/__init__.py:109-114]()`:
- `mem0_search`: Semantic search ranked by relevance (`query`, `top_k`, `rerank`) `[integrations/hermes-plugin-mem0/__init__.py:110-111]()`.
- `mem0_add`: Stores a fact verbatim without LLM extraction (`content`) `[integrations/hermes-plugin-mem0/__init__.py:112-113]()`.
- `mem0_update`: Updates existing memory text by ID (`memory_id`, `text`) `[integrations/hermes-plugin-mem0/__init__.py:114]()`.
- `mem0_delete`: Deletes a memory by ID (`memory_id`).

Sources: `integrations/hermes-plugin-mem0/__init__.py:1-115](), `docs/integrations/hermes.mdx:1-40]()

---

## Flowise, AgentOps, and Raycast Integrations

### Flowise Integration
Flowise provides visual node-based composition for LLM applications. Mem0 integrates into Flowise as a dedicated memory component, wrapping `MemoryClient` to automatically inject and retrieve relevant user facts during chat node executions.

### AgentOps Integration
AgentOps monitors agent sessions. When combined with Mem0, AgentOps tracks memory read/write latency, token consumption during entity extraction, and state changes across multi-turn executions.

### Raycast Integration
Raycast extensions allow developers to invoke Mem0 commands directly from their desktop environment (e.g., quick-saving snippets or searching personal knowledge bases via `MemoryClient` wrappers).

Sources: `integrations/n8n-nodes-mem0/package.json:4-11](), `integrations/zapier-mem0/package.json:4-10]()

---

## Automation Tools Summary

| Tool | Integration Package | Key Code Entities / Files |
| :--- | :--- | :--- |
| **n8n** | `@mem0/n8n-nodes-mem0` | `dist/nodes/Mem0/Mem0.node.js` `[integrations/n8n-nodes-mem0/package.json:48-51]()` |
| **Zapier** | `@mem0/zapier` | `src/creates/add_memory.ts`, `src/authentication.ts` `[integrations/zapier-mem0/src/creates/add_memory.ts:94-102]()` |
| **Hermes** | `hermes-plugin-mem0` | `__init__.py` `[integrations/hermes-plugin-mem0/__init__.py:109-114]()` |
| **Flowise** | Flowise Core / Custom Node | `MemoryNode` wrapper |
| **AgentOps** | AgentOps SDK Connector | Telemetry and tracing interceptors |
| **Raycast** | Raycast Extension | Command runner and client bindings |

Sources: `integrations/n8n-nodes-mem0/package.json:43-51](), `integrations/zapier-mem0/src/creates/add_memory.ts:94-102](), `integrations/hermes-plugin-mem0/__init__.py:109-114]()

---

# Page: MCP Server and AI Coding Agents

# MCP Server and AI Coding Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/antigravity.mdx](docs/integrations/antigravity.mdx)
- [docs/integrations/claude-code.mdx](docs/integrations/claude-code.mdx)
- [docs/integrations/codex.mdx](docs/integrations/codex.mdx)
- [docs/integrations/cursor.mdx](docs/integrations/cursor.mdx)
- [docs/integrations/deepseek-plugin.mdx](docs/integrations/deepseek-plugin.mdx)
- [docs/integrations/kimi.mdx](docs/integrations/kimi.mdx)
- [docs/integrations/openclaw.mdx](docs/integrations/openclaw.mdx)
- [docs/integrations/opencode.mdx](docs/integrations/opencode.mdx)
- [docs/integrations/pi-agent.mdx](docs/integrations/pi-agent.mdx)
- [integrations/agent-plugin-core/README.md](integrations/agent-plugin-core/README.md)
- [integrations/agent-plugin-core/build/build.py](integrations/agent-plugin-core/build/build.py)
- [integrations/agent-plugin-core/python/hook_runner.py](integrations/agent-plugin-core/python/hook_runner.py)
- [integrations/agent-plugin-core/python/memory_core.py](integrations/agent-plugin-core/python/memory_core.py)
- [integrations/agent-plugin-core/python/telemetry.py](integrations/agent-plugin-core/python/telemetry.py)
- [integrations/agent-plugin-core/tests/test_uninitialised_identity.py](integrations/agent-plugin-core/tests/test_uninitialised_identity.py)
- [integrations/antigravity-plugin/core/_harness_id.py](integrations/antigravity-plugin/core/_harness_id.py)
- [integrations/antigravity-plugin/core/hook_runner.py](integrations/antigravity-plugin/core/hook_runner.py)
- [integrations/antigravity-plugin/core/memory_core.py](integrations/antigravity-plugin/core/memory_core.py)
- [integrations/antigravity-plugin/core/telemetry.py](integrations/antigravity-plugin/core/telemetry.py)
- [integrations/antigravity-plugin/plugin-build.json](integrations/antigravity-plugin/plugin-build.json)
- [integrations/claude-code-plugin/README.md](integrations/claude-code-plugin/README.md)
- [integrations/claude-code-plugin/core/_harness_id.py](integrations/claude-code-plugin/core/_harness_id.py)
- [integrations/claude-code-plugin/core/hook_runner.py](integrations/claude-code-plugin/core/hook_runner.py)
- [integrations/claude-code-plugin/core/memory_core.py](integrations/claude-code-plugin/core/memory_core.py)
- [integrations/claude-code-plugin/core/telemetry.py](integrations/claude-code-plugin/core/telemetry.py)
- [integrations/claude-code-plugin/tests/test_memory_core.py](integrations/claude-code-plugin/tests/test_memory_core.py)
- [integrations/claude-code-plugin/tests/test_telemetry.py](integrations/claude-code-plugin/tests/test_telemetry.py)
- [integrations/codex-plugin/core/_harness_id.py](integrations/codex-plugin/core/_harness_id.py)
- [integrations/codex-plugin/core/hook_runner.py](integrations/codex-plugin/core/hook_runner.py)
- [integrations/codex-plugin/core/memory_core.py](integrations/codex-plugin/core/memory_core.py)
- [integrations/codex-plugin/core/telemetry.py](integrations/codex-plugin/core/telemetry.py)
- [integrations/cursor-plugin/.cursor-plugin/plugin.json](integrations/cursor-plugin/.cursor-plugin/plugin.json)
- [integrations/cursor-plugin/core/_harness_id.py](integrations/cursor-plugin/core/_harness_id.py)
- [integrations/cursor-plugin/core/hook_runner.py](integrations/cursor-plugin/core/hook_runner.py)
- [integrations/cursor-plugin/core/memory_core.py](integrations/cursor-plugin/core/memory_core.py)
- [integrations/cursor-plugin/core/telemetry.py](integrations/cursor-plugin/core/telemetry.py)
- [integrations/cursor-plugin/plugin-build.json](integrations/cursor-plugin/plugin-build.json)
- [integrations/deepseek-plugin/README.md](integrations/deepseek-plugin/README.md)
- [integrations/kimi-plugin/core/_harness_id.py](integrations/kimi-plugin/core/_harness_id.py)
- [integrations/kimi-plugin/core/memory_core.py](integrations/kimi-plugin/core/memory_core.py)
- [integrations/kimi-plugin/core/telemetry.py](integrations/kimi-plugin/core/telemetry.py)
- [integrations/mem0-agent-plugin/core/_harness_id.py](integrations/mem0-agent-plugin/core/_harness_id.py)
- [integrations/mem0-agent-plugin/core/memory_core.py](integrations/mem0-agent-plugin/core/memory_core.py)
- [integrations/mem0-agent-plugin/core/telemetry.py](integrations/mem0-agent-plugin/core/telemetry.py)
- [integrations/pi-agent-plugin/README.md](integrations/pi-agent-plugin/README.md)

</details>



## Purpose and Scope
This page documents the Mem0 **Model Context Protocol (MCP)** server and the unified agent plugin architecture for AI coding assistants such as **Claude Code**, **Cursor**, **Codex**, **OpenCode**, **Kimi**, **Antigravity**, **DeepSeek**, and **Pi Agent** [docs/integrations/claude-code.mdx:2-8](), [docs/integrations/codex.mdx:2-6](), [docs/integrations/antigravity.mdx:2-6](). It covers implementation details, client connection patterns, lifecycle hooks, background capture and search scripts, shared core components (`agent-plugin-core`), and marketplace manifests.

Sources: [docs/integrations/claude-code.mdx:2-8](), [docs/integrations/codex.mdx:2-6](), [docs/integrations/antigravity.mdx:2-6]()

---

## MCP Server Implementation

The Mem0 MCP server acts as an authenticated bridge between AI clients and the Mem0 Platform memory layer [docs/integrations/codex.mdx:6-7](). Hosted at `https://mcp.mem0.ai/mcp`, it exposes core memory primitives as standard MCP tools so that coding agents can autonomously store, query, and mutate state [docs/integrations/codex.mdx:126-137]().

### Core MCP Tools
The server registers the following tools with MCP-compatible clients:

| Tool Name | Description |
| :--- | :--- |
| `add_memory` | Save text or conversation history for a user/agent [docs/integrations/codex.mdx:128-128]() |
| `search_memories` | Semantic search across existing memories with filters [docs/integrations/codex.mdx:129-129]() |
| `get_memories` | List memories with structured filters and pagination [docs/integrations/codex.mdx:130-130]() |
| `get_memory` | Retrieve one memory by its `memory_id` [docs/integrations/codex.mdx:131-131]() |
| `update_memory` | Overwrite a memory's text and/or metadata after confirming the ID [docs/integrations/codex.mdx:132-132]() |
| `delete_memory` | Delete a single memory by `memory_id` [docs/integrations/codex.mdx:133-133]() |
| `delete_all_memories` | Bulk delete all memories in scope [docs/integrations/codex.mdx:134-134]() |
| `delete_entities` | Delete a user/agent/app/run entity and its memories [docs/integrations/codex.mdx:135-135]() |
| `list_entities` | Enumerate users/agents/apps/runs stored in Mem0 [docs/integrations/codex.mdx:136-136]() |

Sources: [docs/integrations/codex.mdx:126-137]()

### Data Flow: MCP Tool Execution

**Diagram: MCP Tool Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Coding Agent"
    participant Hook as "PreToolUse Hook"
    participant MCP as "Mem0 MCP Server"
    participant Platform as "Mem0 Platform API"

    Agent->>Hook: "Call search_memories(filters)"
    Note over Hook: "Enforces user_id and app_id scoping"
    Hook->>MCP: "Forwarded HTTP Tool Call"
    Note over MCP: "Validates Authorization Bearer Token"
    MCP->>Platform: "POST /v1/memories/search/"
    Platform-->>MCP: "Formatted Memory Objects"
    MCP-->>Agent: "JSON Response Context"
```
Sources: [docs/integrations/codex.mdx:6-7](), [docs/integrations/cursor.mdx:78-86]()

---

## AI Coding Agent Integrations & Marketplace Manifests

Mem0 packages its plugins for discovery via marketplace manifests. Official manifests define versioning, local source paths, and supported hooks across platforms [docs/integrations/claude-code.mdx:24-27](), [docs/integrations/codex.mdx:46-54](), [docs/integrations/cursor.mdx:48-52]().

### Supported Integrations Matrix
| Platform | Marketplace / Install Method | Supported Components |
| :--- | :--- | :--- |
| **Claude Code** | `claude plugin marketplace add mem0ai/mem0` [docs/integrations/claude-code.mdx:24-27]() | MCP Tools, Lifecycle Hooks, Sidekick Agent [docs/integrations/claude-code.mdx:41-78]() |
| **Cursor** | Deeplink or `.cursor/mcp.json` [docs/integrations/cursor.mdx:48-69]() | MCP Tools, Lifecycle Hooks [docs/integrations/cursor.mdx:96-130]() |
| **Codex** | `codex plugin marketplace add mem0ai/mem0` [docs/integrations/codex.mdx:46-54]() | MCP Tools, Lifecycle Hooks, Memory Skills [docs/integrations/codex.mdx:113-119]() |
| **Antigravity** | `npx degit mem0ai/mem0/integrations/antigravity-plugin` [docs/integrations/antigravity.mdx:39-42]() | MCP Tools, Lifecycle Hooks, Memory Skills [docs/integrations/antigravity.mdx:48-52]() |
| **OpenClaw** | OpenClaw Chat Setup or CLI [docs/integrations/openclaw.mdx:44-52]() | Triage, Recall, 8 Agent Tools [docs/integrations/openclaw.mdx:18-21]() |

Sources: [docs/integrations/claude-code.mdx:20-28](), [docs/integrations/codex.mdx:40-55](), [docs/integrations/cursor.mdx:44-70](), [docs/integrations/antigravity.mdx:33-44](), [docs/integrations/openclaw.mdx:40-52]()

---

## Shared Agent Plugin Core, Hooks, and Capture Scripts

The shared agent core (`integrations/agent-plugin-core/python/` and host-specific wrapper directories) provides standard modules for state management, secure transmission, and telemetry logging [integrations/agent-plugin-core/python/telemetry.py:2-18]().

### Hook Event Handlers & Telemetry
*   **Session Start (`SessionStart`)**: Initializes the session environment, loads prior relevant memories, and recovers pending capture spools [docs/integrations/codex.mdx:144-144]().
*   **User Prompt (`UserPromptSubmit`)**: Records prompt interactions and executes retrieval searches on the first prompt when exceeding character thresholds [docs/integrations/codex.mdx:145-145]().
*   **Post-Tool (`PostToolUse`)**: Tracks execution metrics and inspects tool results for completed exchanges [docs/integrations/codex.mdx:146-146]().
*   **Stop (`Stop`)**: Captures completed work and starts a background flush worker when needed [docs/integrations/codex.mdx:149-149]().
*   **Telemetry (`telemetry.py`)**: Appends hashed event records to a local spool without transmitting sensitive prompts, file paths, or API keys, flushing via batched PostHog requests [integrations/agent-plugin-core/python/telemetry.py:8-18]().

Sources: [docs/integrations/codex.mdx:142-152](), [integrations/agent-plugin-core/python/telemetry.py:8-18]()

---

## Natural Language Space to Code Entity Mapping

To bridge high-level agent memory concepts to physical implementation files and configuration variables within the repository, refer to the entity mapping diagrams below.

### Diagram 1: Memory Operations & Server Architecture

**Diagram: Memory Operations to Server Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NaturalSearch["Semantic Search Query"]
        NaturalCapture["Background Conversation Capture"]
    end

    subgraph "CodeEntitySpace"
        SearchMemoriesTool["search_memories (MCP Tool)"]
        AddMemoryTool["add_memory (MCP Tool)"]
        MemoryCorePy["memory_core.py (Core Logic)"]
        TelemetryPy["telemetry.py (PostHog Spooler)"]
    end

    NaturalSearch -->|invokes| SearchMemoriesTool
    NaturalCapture -->|triggers| AddMemoryTool
    SearchMemoriesTool -->|calls| MemoryCorePy
    AddMemoryTool -->|calls| MemoryCorePy
    MemoryCorePy -->|logs_events| TelemetryPy
```
Sources: [docs/integrations/codex.mdx:128-129](), [integrations/agent-plugin-core/python/telemetry.py:8-18]()

### Diagram 2: Agent Hooks to Spooling Architecture

**Diagram: Hook Execution to Local Spool and Flush**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentTurn["Agent Interaction Turn"]
        SessionLifecycle["Session Completion or Exit"]
    end

    subgraph "CodeEntitySpace"
        HookRunner["hook_runner.py (Event Dispatcher)"]
        LocalSpool["telemetry-salt / JSON Spool"]
        TelemetryWorker["python3 telemetry.py (Batch Sender)"]
    end

    AgentTurn -->|fires_event| HookRunner
    SessionLifecycle -->|triggers_flush| HookRunner
    HookRunner -->|appends_line| LocalSpool
    LocalSpool -->|drained_by| TelemetryWorker
```
Sources: [docs/integrations/codex.mdx:142-152](), [integrations/agent-plugin-core/python/telemetry.py:8-12]()

---

# Page: Pi Agent Plugin

# Pi Agent Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/antigravity.mdx](docs/integrations/antigravity.mdx)
- [docs/integrations/claude-code.mdx](docs/integrations/claude-code.mdx)
- [docs/integrations/codex.mdx](docs/integrations/codex.mdx)
- [docs/integrations/cursor.mdx](docs/integrations/cursor.mdx)
- [docs/integrations/deepseek-plugin.mdx](docs/integrations/deepseek-plugin.mdx)
- [docs/integrations/kimi.mdx](docs/integrations/kimi.mdx)
- [docs/integrations/openclaw.mdx](docs/integrations/openclaw.mdx)
- [docs/integrations/opencode.mdx](docs/integrations/opencode.mdx)
- [docs/integrations/pi-agent.mdx](docs/integrations/pi-agent.mdx)
- [integrations/agent-plugin-core/README.md](integrations/agent-plugin-core/README.md)
- [integrations/claude-code-plugin/README.md](integrations/claude-code-plugin/README.md)
- [integrations/deepseek-plugin/README.md](integrations/deepseek-plugin/README.md)
- [integrations/openclaw/package.json](integrations/openclaw/package.json)
- [integrations/openclaw/pnpm-lock.yaml](integrations/openclaw/pnpm-lock.yaml)
- [integrations/openclaw/pnpm-workspace.yaml](integrations/openclaw/pnpm-workspace.yaml)
- [integrations/pi-agent-plugin/README.md](integrations/pi-agent-plugin/README.md)
- [integrations/pi-agent-plugin/package.json](integrations/pi-agent-plugin/package.json)
- [integrations/pi-agent-plugin/pnpm-lock.yaml](integrations/pi-agent-plugin/pnpm-lock.yaml)
- [integrations/pi-agent-plugin/pnpm-workspace.yaml](integrations/pi-agent-plugin/pnpm-workspace.yaml)
- [mem0-ts/pnpm-workspace.yaml](mem0-ts/pnpm-workspace.yaml)

</details>



This page documents the `@mem0/pi-agent-plugin` package, which integrates Mem0's persistent, scoped, and semantic memory layer into Pi Agent [integrations/pi-agent-plugin/package.json:2-5](). The plugin enables Pi Agent to preserve context across separate sessions and projects via automated capture routines, semantic recall tools, background dream consolidation, and interactive memory management commands [integrations/pi-agent-plugin/package.json:2-5]().

Sources: [integrations/pi-agent-plugin/package.json:2-5]()

## Features Overview

The `@mem0/pi-agent-plugin` provides the following capabilities for Pi Agent:

*   **Automatic Memory Capture**: Hooks into the agent lifecycle to extract and store durable facts from messages [integrations/pi-agent-plugin/package.json:2-5]().
*   **Semantic Recall**: Automatically queries relevant context before response generation.
*   **Scoped Memory Management**: Partitions context into `project`, `session`, or `global` levels via Mem0's metadata parameters [integrations/pi-agent-plugin/package.json:2-5]().
*   **Dream Consolidation**: Runs background routines to deduplicate and clean up stale memory entries.
*   **Interactive Commands**: Exposes `/mem0-*` slash commands for manual user control [integrations/pi-agent-plugin/package.json:40-47]().

Sources: [integrations/pi-agent-plugin/package.json:2-5](), [integrations/pi-agent-plugin/package.json:40-47]()

## Installation and Setup

### Prerequisites

*   **Mem0 Platform Account**: An active API key configured in the environment (`MEM0_API_KEY`).
*   **Pi Environment**: Compatible with `@earendil-works/pi-ai`, `@earendil-works/pi-coding-agent`, and `typebox` [integrations/pi-agent-plugin/package.json:54-58]().

### Installation

Install the plugin via the Pi CLI package manager:

```bash
pi install npm:@mem0/pi-agent-plugin
```

The extension points and skills path are registered in `package.json` pointing to `./dist/entry.js` and `./skills` [integrations/pi-agent-plugin/package.json:39-46]().

Sources: [integrations/pi-agent-plugin/package.json:39-46](), [integrations/pi-agent-plugin/package.json:54-58]()

## Architecture and Data Flow

The package is written in TypeScript, built with `tsup`, tested with `vitest`, and depends on `mem0ai` (`^3.0.7`) [integrations/pi-agent-plugin/package.json:47-70]().

### Entity Relationship Diagram

Title: Pi Agent Plugin Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SlashCmd["Slash Commands (/mem0-*)"]
        Facts["Extracted Facts"]
    end

    subgraph "Code Entity Space (@mem0/pi-agent-plugin)"
        Entry["dist/entry.js"]
        Skills["skills/ directory"]
        Mem0Client["MemoryClient (mem0ai)"]
    end

    subgraph "Storage & Processing (Mem0 Platform)"
        VectorDB["Vector Store Collection"]
        GraphDB["Entity Store Collection"]
    end

    UserMsg --> Entry
    SlashCmd --> Skills
    Skills --> Mem0Client
    Entry --> Mem0Client
    Mem0Client -- "API Request" --> VectorDB
    Mem0Client -- "API Request" --> GraphDB
```

Sources: [integrations/pi-agent-plugin/package.json:39-46](), [integrations/pi-agent-plugin/package.json:67-70]()

### Execution Logic Flow

Title: Pi Agent Plugin Logic Flow
```mermaid
graph TD
    subgraph "Pi Agent Host"
        PiCore["pi-coding-agent Core"]
        PiUI["Pi UI Context"]
    end

    subgraph "@mem0/pi-agent-plugin"
        Entry["dist/entry.js"]
        Commands["Commands Module"]
    end

    subgraph "Mem0 Platform"
        SDK["mem0ai SDK"]
        Cloud["Mem0 Cloud API"]
    end

    PiCore -- "Load Extension" --> Entry
    PiCore -- "Execute Command" --> Commands
    Commands -- "Prompt UI" --> PiUI
    Commands -- "CRUD Action" --> SDK
    Entry -- "Auto-capture / Recall" --> SDK
    SDK -- "HTTPS" --> Cloud
```

Sources: [integrations/pi-agent-plugin/package.json:39-46](), [integrations/pi-agent-plugin/package.json:67-70]()

## Memory Scopes

| Scope | Mem0 Parameter | Context Logic |
| :--- | :--- | :--- |
| **Global** | `user_id` | Shared across all sessions for a user [integrations/pi-agent-plugin/package.json:2-5](). |
| **Project** | `app_id` | Scoped to the active repository root [integrations/pi-agent-plugin/package.json:2-5](). |
| **Session** | `run_id` | Isolated to the active conversation thread [integrations/pi-agent-plugin/package.json:2-5](). |

Sources: [integrations/pi-agent-plugin/package.json:2-5]()

## Slash Commands and Skills

The plugin registers commands through its skill loader configurations [integrations/pi-agent-plugin/package.json:43-46]():

*   **`/mem0-remember <text>`**: Explicitly adds facts to the active scope.
*   **`/mem0-search <query>`**: Performs semantic search across stored memories.
*   **`/mem0-forget <query>`**: Locates and removes matching memories.
*   **`/mem0-tour [scope]`**: Lists entries within a designated scope.
*   **`/mem0-pin <query>`**: Protects specific memories during dream consolidation.

Sources: [integrations/pi-agent-plugin/package.json:43-46]()

## Build, Testing, and CI Architecture

Development scripts are managed via npm scripts [integrations/pi-agent-plugin/package.json:47-52]() in `package.json`:
*   `npm run build`: Compiles via `tsup` [integrations/pi-agent-plugin/package.json:48]()
*   `npm run test`: Executes test suites via `vitest` [integrations/pi-agent-plugin/package.json:49]()
*   `npm run typecheck`: Validates type signatures via `tsc` [integrations/pi-agent-plugin/package.json:51]()

Sources: [integrations/pi-agent-plugin/package.json:47-52]()

---

# Page: Usage Patterns and Cookbooks

# Usage Patterns and Cookbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/companions/nodejs-companion.mdx](docs/cookbooks/companions/nodejs-companion.mdx)
- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/frameworks/eliza-os-character.mdx](docs/cookbooks/frameworks/eliza-os-character.mdx)
- [docs/cookbooks/frameworks/llamaindex-multiagent.mdx](docs/cookbooks/frameworks/llamaindex-multiagent.mdx)
- [docs/cookbooks/integrations/mastra-agent.mdx](docs/cookbooks/integrations/mastra-agent.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/operations/team-task-agent.mdx](docs/cookbooks/operations/team-task-agent.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)

</details>



This page serves as a high-level parent guide to common usage patterns, cookbook implementations, and best practices across the Mem0 ecosystem [docs/llms.txt:1-3](). Mem0 provides a persistent memory layer for LLM-based applications, enabling stateful interactions that survive across sessions [docs/llms.txt:1-3](). 

As a parent page, this document provides a high-level overview. For deep technical details, code walkthroughs, and step-by-step tutorials, please refer to the respective child pages.

---

## 10.1. Basic Usage

The basic usage patterns cover foundational initialization, addition of memories, and basic CRUD (Create, Read, Update, Delete) operations using both Python and Node/TypeScript SDKs [docs/llms.txt:43-156](). Developers can choose between the self-hosted OSS `Memory` class [docs/llms.txt:107-126]() and the managed Platform `MemoryClient` [docs/llms.txt:48-69](). For details, see [Basic Usage](#10.1).

### Natural Language Space to Code Entity Space: Basic CRUD

```mermaid
graph TD
    NL1[""Natural Language Space: Add Memory""] --> SDK1[""SDK Interface: MemoryClient / Memory""]
    SDK1 --> FN1[""Code Symbol: add()""]
    FN1 --> VS1[""Code Entity: VectorStoreBase / SQLiteManager""]

    style NL1 fill:none,stroke:#333,stroke-width:2px
    style SDK1 fill:none,stroke:#333,stroke-width:2px
    style FN1 fill:none,stroke:#333,stroke-width:2px
    style VS1 fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/llms.txt:43-126](), [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]()

For simple scripts or quick prototyping, adding a conversation or preference requires only a few core method calls.

Sources: [docs/llms.txt:43-156]()

---

## 10.2. Advanced Patterns

Advanced usage patterns address multi-tenant scoping, entity partitioning (`user_id`, `agent_id`, `app_id`, `run_id`), categorization, and memory export workflows [docs/cookbooks/overview.mdx:47-50](). For details, see [Advanced Patterns](#10.2).

### Search-Before-Generate Pattern

A core pattern in stateful AI architectures is the **Search-Before-Generate** loop [docs/cookbooks/essentials/building-ai-companion.mdx:66-79](). Before passing a user prompt to an LLM, applications query Mem0 to retrieve relevant long-term context, injecting it into the prompt to personalize responses [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]().

```mermaid
graph TD
    NL2[""Natural Language Space: User Query""] --> SRV[""Memory Retrieval: search()""]
    SRV --> CTX[""Context Assembly: getMemoryString()""]
    CTX --> GEN[""LLM Generation: chat.completions.create()""]
    GEN --> STR[""Store Interaction: add()""]

    style NL2 fill:none,stroke:#333,stroke-width:2px
    style SRV fill:none,stroke:#333,stroke-width:2px
    style CTX fill:none,stroke:#333,stroke-width:2px
    style GEN fill:none,stroke:#333,stroke-width:2px
    style STR fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/cookbooks/essentials/building-ai-companion.mdx:66-87](), [docs/cookbooks/integrations/openai-tool-calls.mdx:160-187]()

Advanced patterns ensure proper isolation in multi-agent systems and structured compliance exports.

Sources: [docs/cookbooks/overview.mdx:47-50](), [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]()

---

## 10.3. Domain-Specific Cookbooks

Mem0 provides dedicated cookbooks for vertical use cases, demonstrating how memory integrates with frameworks like LlamaIndex, LangGraph, and Google ADK, or tools like Tavily search and OpenAI tool calls [docs/cookbooks/overview.mdx:28-63](). For details, see [Domain-Specific Cookbooks](#10.3).

### Natural Language Space to Code Entity Space: Domain Workflows

```mermaid
graph TD
    NL3[""Natural Language Space: Patient History & Allergies""] --> ADK[""Google ADK Integration: healthcare-google-adk""]
    ADK --> CE3[""Code Entity: MemoryClient.add() / search()""]
    
    NL4[""Natural Language Space: Writing Style Preferences""] --> CW[""Content Creation Workflow: content-writing""]
    CW --> CE4[""Code Entity: Memory.from_config() / add()""]

    style NL3 fill:none,stroke:#333,stroke-width:2px
    style ADK fill:none,stroke:#333,stroke-width:2px
    style CE3 fill:none,stroke:#333,stroke-width:2px
    style NL4 fill:none,stroke:#333,stroke-width:2px
    style CW fill:none,stroke:#333,stroke-width:2px
    style CE4 fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/cookbooks/overview.mdx:56-62](), [docs/cookbooks/operations/content-writing.mdx:70-96]()

Complete recipes cover AI companions, support inboxes, email automation, and healthcare agents.

Sources: [docs/cookbooks/overview.mdx:28-63](), [docs/cookbooks/operations/content-writing.mdx:70-96]()

---

## 10.4. Example Applications

The `examples/` directory in the repository contains end-to-end applications demonstrating Mem0 in real-world environments, including Next.js assistants, Vercel AI SDK chat integrations, multimodal demos, and Chrome extensions [docs/llms.txt:1-3](). For details, see [Example Applications](#10.4).

Sources: [docs/llms.txt:1-3]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/rerankers/overview.mdx](docs/components/rerankers/overview.mdx)
- [docs/core-concepts/memory-operations/add.mdx](docs/core-concepts/memory-operations/add.mdx)
- [docs/core-concepts/memory-operations/delete.mdx](docs/core-concepts/memory-operations/delete.mdx)
- [docs/core-concepts/memory-operations/search.mdx](docs/core-concepts/memory-operations/search.mdx)
- [docs/core-concepts/memory-operations/update.mdx](docs/core-concepts/memory-operations/update.mdx)
- [docs/open-source/features/async-memory.mdx](docs/open-source/features/async-memory.mdx)
- [docs/open-source/features/overview.mdx](docs/open-source/features/overview.mdx)
- [docs/open-source/node-quickstart.mdx](docs/open-source/node-quickstart.mdx)
- [docs/open-source/overview.mdx](docs/open-source/overview.mdx)
- [docs/open-source/python-quickstart.mdx](docs/open-source/python-quickstart.mdx)

</details>



This page provides technical examples for Mem0, covering simple add/search patterns and basic CRUD operations. You'll learn how to install Mem0, initialize the client, and manage the memory lifecycle across both Platform and Open Source (OSS) deployments.

---

## Installation

Mem0 provides SDKs for Python and JavaScript/TypeScript.

### Python
```bash
pip install mem0ai
```
Sources: [docs/open-source/python-quickstart.mdx:29-29]()

### JavaScript/TypeScript
```bash
npm install mem0ai
```
Sources: [docs/open-source/node-quickstart.mdx:19-19]()

---

## Deployment Architectures

Mem0 offers two deployment models. While they share a similar mental model, they differ in how they handle infrastructure and data flow.

### System Flow: Platform vs. OSS
The following diagram maps natural language operations to the code entities responsible for execution in both environments.

Natural Language Space to Code Entity Space
```mermaid
graph TD
    subgraph "Application_Layer"
        ["YourApp"]
    end

    subgraph "Mem0_Platform_Managed"
        ["MemoryClient (Platform)"]
        ["MemoryClient_TS (Platform)"]
        ["PlatformAPI_v1_memories"]
        ["ManagedStore"]
    end

    subgraph "Mem0_OSS_Self-Hosted"
        ["Memory (OSS Class)"]
        ["Memory_TS (OSS Class)"]
        ["VectorStoreBase_Impl"]
        ["LLM_Provider"]
        ["SQLiteManager_History"]
    end

    ["YourApp"] -- "api_key" --> ["MemoryClient (Platform)"]
    ["YourApp"] -- "apiKey" --> ["MemoryClient_TS (Platform)"]
    ["YourApp"] -- "config_dict" --> ["Memory (OSS Class)"]
    ["YourApp"] -- "config" --> ["Memory_TS (OSS Class)"]
    
    ["MemoryClient (Platform)"] -- "HTTP POST /v1/memories/" --> ["PlatformAPI_v1_memories"]
    ["MemoryClient_TS (Platform)"] -- "HTTP POST /v1/memories/" --> ["PlatformAPI_v1_memories"]
    ["PlatformAPI_v1_memories"] -- "Internal Processing" --> ["ManagedStore"]

    ["Memory (OSS Class)"] -- "extract_facts" --> ["LLM_Provider"]
    ["Memory (OSS Class)"] -- "VectorStore.insert" --> ["VectorStoreBase_Impl"]
    ["Memory (OSS Class)"] -- "SQLiteManager.add" --> ["SQLiteManager_History"]
```

**Key Differences:**
- **Platform**: Uses `MemoryClient`. Infrastructure like vector stores and rerankers is fully managed.
- **OSS**: Uses the `Memory` class (Python: `mem0.Memory`, TS: `mem0ai/oss`) [docs/open-source/python-quickstart.mdx:35-37](), [docs/open-source/node-quickstart.mdx:25-27](). You control the stack via configuration objects.

Sources: [docs/open-source/python-quickstart.mdx:35-37](), [docs/open-source/node-quickstart.mdx:25-27]()

---

## Basic Setup

### OSS Setup
The `Memory` class runs locally. By default, it uses OpenAI to power extraction and embeddings.

**Python OSS:**
```python
from mem0 import Memory
m = Memory() 
```
Sources: [docs/open-source/python-quickstart.mdx:35-37]()

**TypeScript OSS:**
```ts
import { Memory } from "mem0ai/oss";
const memory = new Memory();
```
Sources: [docs/open-source/node-quickstart.mdx:25-27]()

**Default OSS Components:**
- **LLM**: OpenAI `gpt-5-mini` for fact extraction and updates [docs/open-source/python-quickstart.mdx:82-82]().
- **Embeddings**: OpenAI `text-embedding-3-small` (1536 dimensions) [docs/open-source/python-quickstart.mdx:83-83]().
- **Vector Store**: Qdrant (on-disk at `/tmp/qdrant`) [docs/open-source/python-quickstart.mdx:84-84]() or in-memory for Node SDK [docs/open-source/node-quickstart.mdx:72-72]().
- **History**: SQLite at `~/.mem0/history.db` [docs/open-source/python-quickstart.mdx:85-85]().

Sources: [docs/open-source/python-quickstart.mdx:81-88](), [docs/open-source/node-quickstart.mdx:71-73]()

---

## Core CRUD Operations

### 1. Add Memory
The `add()` method triggers a pipeline that extracts and stores memories. It can process raw strings or structured message arrays.

Memory Add Operation Data Flow
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SDK as "Memory.add()"
    participant LLM as "LLM (Fact Extraction)"
    participant VectorStore as "Vector Store"

    App->>SDK: "add(messages, user_id, ...)"
    Note over SDK: "infer=True (default)"
    SDK->>LLM: "Extract key facts"
    LLM-->>SDK: "Structured facts"
    SDK->>VectorStore: "Store extracted facts"
    VectorStore-->>SDK: "Confirmation"
    SDK-->>App: "Return results"
```

**Example (Python OSS):**
```python
messages = [
    {"role": "user", "content": "Hi, I'm Alex. I love basketball and gaming."},
    {"role": "assistant", "content": "Hey Alex! I'll remember your interests."}
]
m.add(messages, user_id="alex")
```
Sources: [docs/open-source/python-quickstart.mdx:44-48]()

**Example (TypeScript OSS):**
```ts
const messages = [
  { role: "user", content: "I'm planning to watch a movie tonight." }
];
await memory.add(messages, { userId: "john", metadata: { category: "entertainment" } });
```
Sources: [docs/open-source/node-quickstart.mdx:33-40]()

### 2. Search Memory
`search()` retrieves memories based on semantic similarity to a query.

**Example (Python OSS):**
```python
results = m.search("What do you know about me?", filters={"user_id": "alex"})
```
Sources: [docs/open-source/python-quickstart.mdx:54-55]()

**Example (TypeScript OSS):**
```ts
const results = await memory.search("What do you know about me?", { filters: { user_id: "alice" } });
```
Sources: [docs/open-source/node-quickstart.mdx:46-47]()

### 3. Update Memory
The `update()` method allows modifying the text or metadata of an existing memory ID.

**Example (TypeScript OSS):**
```ts
await memory.update("memory_id_here", {
  text: "Alex now prefers decaf coffee",
  metadata: { category: "preferences" }
});
```
Sources: [docs/core-concepts/memory-operations/update.mdx:138-142]()

### 4. Delete Memory
Memories can be removed individually or in bulk via filters.

| Operation | Method | Scope |
| :--- | :--- | :--- |
| **Delete Single** | `delete(memory_id)` | Deletes a specific record by ID [docs/open-source/features/async-memory.mdx:192-192]() |
| **Delete All** | `delete_all(user_id="alice")` | Deletes all memories matching the filter [docs/open-source/features/async-memory.mdx:195-195]() |

Sources: [docs/open-source/features/async-memory.mdx:192-195]()

---

## Session Scoping and Filters

Mem0 organizes memory using identifiers to maintain context across users and agents.

| Parameter | Purpose |
| :--- | :--- |
| `user_id` / `userId` | Long-term knowledge tied to a specific person |
| `agent_id` / `agentId` | Context specific to an AI agent |
| `run_id` / `runId` | Short-term context for specific task runs |
| `metadata` | Custom key-value pairs for advanced filtering |

Sources: [docs/core-concepts/memory-operations/add.mdx:14-18]()

---

## Asynchronous Operations (Python)

For high-performance applications like FastAPI, use `AsyncMemory`.

```python
import asyncio
from mem0 import AsyncMemory

async def main():
    memory = AsyncMemory()
    await memory.add([{"role": "user", "content": "I'm traveling to SF"}], user_id="alice")
    results = await memory.search("Where am I traveling?", filters={"user_id": "alice"})
    print(results)

asyncio.run(main())
```
Sources: [docs/open-source/features/async-memory.mdx:54-57](), [docs/open-source/features/async-memory.mdx:165-177]()

---

## Expiration and Retention

You can set an `expirationDate` (`YYYY-MM-DD`) to control how long a memory remains searchable.

**Example (TypeScript OSS):**
```ts
// Set expiration during add
await memory.add([{ role: "user", content: "Temporary project info" }], { 
  userId: "alice", 
  expirationDate: "2030-01-31" 
});
```
Sources: [docs/core-concepts/memory-operations/add.mdx:176-179]()

---

# Page: Advanced Patterns

# Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)

</details>



Advanced patterns in Mem0 enable developers to build sophisticated memory-driven applications. This document details implementation strategies for entity partitioning, tagging/organizing memories, multi-agent systems, tool-calling loops, and exporting memories.

---

## Multi-Agent Memory Sharing and Entity Partitioning

In complex systems, multiple specialized agents can share a common memory layer. This enables coordinated behavior where knowledge captured by one agent is immediately available to others, provided they share the correct entity scope.

### Shared Memory Architecture

The following diagram illustrates how different agents (e.g., a Coordinator and specialized agents) interact with a unified `MemoryClient` using shared identifiers to build a team knowledge base.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMsg["'Analyze the tech stack for our SaaS product'"]
    end

    subgraph "Agent Hierarchy"
        Coordinator["Coordinator Agent<br/>(Router)"]
        TechAnalyst["Technical Analyst<br/>(agent_id: tech_analyst)"]
        WriterAgent["Documentation Writer<br/>(agent_id: writer)"]
    end
    
    subgraph "Code Entity Space: Mem0 Client"
        MemoryClient["MemoryClient / AsyncMemoryClient"]
        AddCall["client.add()"]
        SearchCall["client.search()"]
    end
    
    subgraph "Entity Scoping Logic"
        SharedProject["user_id: saas_product_research"]
        MetadataContr["metadata: {'contributor': 'specialist'}"]
    end
    
    UserMsg --> Coordinator
    Coordinator -->|"delegates to"| TechAnalyst
    Coordinator -->|"delegates to"| WriterAgent
    
    TechAnalyst --> AddCall
    WriterAgent --> SearchCall
    
    AddCall -.-> MemoryClient
    SearchCall -.-> MemoryClient
    
    MemoryClient -->|"filters by"| SharedProject
    MemoryClient -->|"tags with"| MetadataContr
```

Sources: [docs/cookbooks/essentials/entity-partitioning-playbook.mdx:36-43](), [docs/platform/features/entity-scoped-memory.mdx:34-40]()

### Implementation: Entity Partitioning

To prevent "memory leaks" (e.g., a chef agent seeing hotel preferences), developers use a combination of `user_id`, `agent_id`, `app_id`, and `run_id`.

| Dimension | Field | Code Entity Identifier | Purpose |
| :--- | :--- | :--- | :--- |
| User | `user_id` | `user_id="traveler_cam"` | Persistent persona or account |
| Agent | `agent_id` | `agent_id="travel_planner"` | Distinct agent persona or tool |
| Application | `app_id` | `app_id="concierge_app"` | White-label app or product surface |
| Run | `run_id` | `run_id="tokyo-2025-weekend"` | Short-lived flow, ticket, or session thread |

Sources: [docs/platform/features/entity-scoped-memory.mdx:34-40](), [docs/cookbooks/essentials/entity-partitioning-playbook.mdx:108-114]()

---

## Tagging and Organizing Memories

Advanced systems organize and categorize incoming memory streams using custom categories, metadata filters, and automated ingestion tagging.

### Ingestion Control Architecture

```mermaid
graph LR
    Input["User Messages"]
    
    subgraph "Code Entity Space: Processing Pipeline"
        CustomCat["custom_categories<br/>(client.project.update)"]
        Metadata["Metadata Tagging<br/>(client.add)"]
        Extraction["Fact Extraction<br/>(client.add)"]
    end
    
    subgraph "Storage Layer"
        MemStore["Mem0 Platform / OSS"]
    end
    
    Input --> CustomCat
    CustomCat --> Extraction
    Input --> Metadata
    Metadata --> Extraction
    Extraction --> MemStore
```

Sources: [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx:85-92](), [docs/platform/features/entity-scoped-memory.mdx:41-44]()

### Pattern: Auto-Categorization with Custom Categories
Custom categories allow Mem0 to intelligently assign domain-specific tags based on content semantics rather than relying on default labels.

```python
custom_categories = [
    {"support_tickets": "Customer issues and resolutions"},
    {"billing": "Payment history and billing questions"},
    {"account_info": "Account details and preferences"},
]
client.project.update(custom_categories=custom_categories)
```

Sources: [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx:85-92]()

---

## Tool-Calling Loops and Memory Integration

Memories can be directly integrated into tool-calling architectures (such as OpenAI function calling or Vercel AI SDK tools) to ground model executions in persistent user context.

### Tool-Calling Memory Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInput["'Suggest me some cars that I can buy today.'"]
    end

    subgraph "Code Entity Space: Application Loop"
        MemoryClient["MemoryClient.search()"]
        OpenAIClient["OpenAI.responses.create()"]
        ToolDef["zodResponsesFunction()"]
    end

    subgraph "Execution Output"
        StructuredCars["Structured JSON Response (Zod Schema)"]
    end

    UserInput --> MemoryClient
    MemoryClient -->|"Relevant Memories"| OpenAIClient
    UserInput --> OpenAIClient
    OpenAIClient --> ToolDef
    ToolDef --> StructuredCars
```

Sources: [docs/cookbooks/integrations/openai-tool-calls.mdx:71-73](), [docs/cookbooks/integrations/openai-tool-calls.mdx:94-104]()

### Pattern: Injecting Memories into Tool Inputs
When executing tool calls, retrieve relevant memories first and prepend them to the model input string.

```javascript
const relevantMemories = await mem0Client.search(userInput, { filters: { user_id: USER_ID } });

const response = await openAIClient.responses.create({
    model: "gpt-5-mini",
    tools: [{ type: "web_search_preview" }, carRecommendationTool],
    input: `${getMemoryString(relevantMemories)}\n${userInput}`,
});
```

Sources: [docs/cookbooks/integrations/openai-tool-calls.mdx:71-73](), [docs/cookbooks/integrations/openai-tool-calls.mdx:100-104]()

---

## Exporting Memories

For migrations, compliance backups, or offline analysis, Mem0 supports structured exports using Pydantic-style JSON schemas.

### Pattern: Structured Export Jobs
You can initiate an asynchronous export job specifying a custom validation schema and filtering criteria.

```python
professional_profile_schema = {
    "properties": {
        "full_name": {"type": "string", "description": "The person's full name"},
        "current_role": {"type": "string", "description": "Current job title or role"},
        "company": {"type": "string", "description": "Current employer"}
    },
    "title": "ProfessionalProfile",
    "type": "object"
}

export_job = client.create_memory_export(
    schema=professional_profile_schema,
    filters={"user_id": "dev"},
    export_instructions="Use the most recent information if there are conflicts"
)
```

Sources: [docs/cookbooks/essentials/exporting-memories.mdx:145-162](), [docs/cookbooks/essentials/exporting-memories.mdx:169-172](), [docs/cookbooks/essentials/exporting-memories.mdx:233-241]()

---

## Summary of Advanced Parameters

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Reranking** | `rerank=True` | Semantic reordering for top-N precision [skills/mem0/references/features.md:29-35]() |
| **Logical Filters** | `AND`, `OR`, `NOT` | Complex cross-entity and scoped retrieval [docs/open-source/features/metadata-filtering.mdx:144-180]() |
| **Memory Export** | `create_memory_export` | Structured data portability using Pydantic schemas [docs/cookbooks/essentials/exporting-memories.mdx:140-142]() |
| **Custom Categories** | `project.update(...)` | Automatic semantic tagging of incoming memories [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx:85-92]() |
| **Wildcards** | `{"user_id": "*"}` | Matching any non-null value in a scope [docs/platform/features/v2-memory-filters.mdx:77-80]() |

Sources: [skills/mem0/references/features.md:29-35](), [docs/open-source/features/metadata-filtering.mdx:144-180](), [docs/cookbooks/essentials/exporting-memories.mdx:140-142](), [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx:85-92](), [docs/platform/features/v2-memory-filters.mdx:77-80]()

---

# Page: Domain-Specific Cookbooks

# Domain-Specific Cookbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/components/embedders/models/together.mdx](docs/components/embedders/models/together.mdx)
- [docs/components/vectordbs/dbs/azure.mdx](docs/components/vectordbs/dbs/azure.mdx)
- [docs/cookbooks/companions/ai-tutor.mdx](docs/cookbooks/companions/ai-tutor.mdx)
- [docs/cookbooks/companions/local-companion-ollama.mdx](docs/cookbooks/companions/local-companion-ollama.mdx)
- [docs/cookbooks/companions/nodejs-companion.mdx](docs/cookbooks/companions/nodejs-companion.mdx)
- [docs/cookbooks/companions/quickstart-demo.mdx](docs/cookbooks/companions/quickstart-demo.mdx)
- [docs/cookbooks/companions/travel-assistant.mdx](docs/cookbooks/companions/travel-assistant.mdx)
- [docs/cookbooks/companions/voice-companion-openai.mdx](docs/cookbooks/companions/voice-companion-openai.mdx)
- [docs/cookbooks/frameworks/eliza-os-character.mdx](docs/cookbooks/frameworks/eliza-os-character.mdx)
- [docs/cookbooks/frameworks/llamaindex-multiagent.mdx](docs/cookbooks/frameworks/llamaindex-multiagent.mdx)
- [docs/cookbooks/frameworks/llamaindex-react.mdx](docs/cookbooks/frameworks/llamaindex-react.mdx)
- [docs/cookbooks/integrations/agents-sdk-tool.mdx](docs/cookbooks/integrations/agents-sdk-tool.mdx)
- [docs/cookbooks/integrations/aws-bedrock.mdx](docs/cookbooks/integrations/aws-bedrock.mdx)
- [docs/cookbooks/integrations/healthcare-google-adk.mdx](docs/cookbooks/integrations/healthcare-google-adk.mdx)
- [docs/cookbooks/integrations/mastra-agent.mdx](docs/cookbooks/integrations/mastra-agent.mdx)
- [docs/cookbooks/integrations/tavily-search.mdx](docs/cookbooks/integrations/tavily-search.mdx)
- [docs/cookbooks/operations/email-automation.mdx](docs/cookbooks/operations/email-automation.mdx)
- [docs/cookbooks/operations/support-inbox.mdx](docs/cookbooks/operations/support-inbox.mdx)
- [docs/cookbooks/operations/team-task-agent.mdx](docs/cookbooks/operations/team-task-agent.mdx)
- [docs/core-concepts/memory-evaluation.mdx](docs/core-concepts/memory-evaluation.mdx)
- [docs/integrations/aws-bedrock.mdx](docs/integrations/aws-bedrock.mdx)
- [docs/integrations/flowise.mdx](docs/integrations/flowise.mdx)
- [docs/integrations/llama-index.mdx](docs/integrations/llama-index.mdx)
- [docs/integrations/vercel-ai-sdk.mdx](docs/integrations/vercel-ai-sdk.mdx)
- [docs/open-source/features/custom-instructions.mdx](docs/open-source/features/custom-instructions.mdx)
- [docs/open-source/features/multimodal-support.mdx](docs/open-source/features/multimodal-support.mdx)

</details>



This page documents real-world cookbooks and implementation patterns for applying Mem0 across various industry verticals and use cases. Each section demonstrates how to structure memories, configure session scoping, and optimize retrieval for domain-specific requirements using both Open Source (OSS) and Platform SDKs.

---

## AI Fitness & Travel Companions

Companions benefit from remembering user goals, past interactions, and physiological or travel constraints to provide personalized coaching and planning that persists across sessions.

### Memory Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'I prefer boutique hotels'"]
        AssistantResp["'Logged - prefers boutique hotels'"]
    end

    subgraph "Code Entity Space"
        MC["MemoryClient (Platform)"]
        MO["Memory (OSS)"]
        AddCall["add(messages, user_id)"]
        SearchCall["search(query, user_id)"]
        TravelAssistant["PersonalTravelAssistant.ask_question(question, user_id)"]
    end

    subgraph "Storage Entities"
        VS["VectorStoreBase"]
        HS["SQLiteManager"]
    end

    UserQuery --> TravelAssistant
    TravelAssistant --> SearchCall
    SearchCall --> VS
    AssistantResp --> AddCall
    AddCall --> VS
    AddCall --> HS
    
    MC -- "implements" --> AddCall
    MO -- "implements" --> AddCall
```
**Companion Entity Mapping**

Sources: [docs/cookbooks/companions/travel-assistant.mdx:62-91](), [docs/cookbooks/companions/nodejs-companion.mdx:36-63]()

### Implementation Pattern (Node.js Fitness Coach)

This example shows a JavaScript-based fitness coach using Mem0 OSS to remember goals across runs.

```javascript
// docs/cookbooks/companions/nodejs-companion.mdx
import { Memory } from 'mem0ai/oss';

const memory = new Memory();

async function chatWithMemories(message, userId = "default_user") {
  // 1. Search for relevant context
  const relevantMemories = await memory.search(message, { filters: { user_id: userId } });
  
  // 2. Inject into System Prompt
  const systemPrompt = `You are a helpful AI. Answer based on query and memories.\nUser Memories:\n${memoriesStr}`;
  
  // 3. Store new interaction
  await memory.add(messages, { userId: userId });
}
```

Sources: [docs/cookbooks/companions/nodejs-companion.mdx:28-63]()

---

## Personalized Chatbot (Next.js & Vercel AI SDK)

Modern web chatbots use Mem0 to provide a "memory-aware" experience where the assistant highlights information it has deduced from previous conversations.

### Data Flow and Component Mapping

```mermaid
graph TD
    subgraph "Frontend (React)"
        Assistant["Assistant (assistant.tsx)"]
        Thread["Thread (thread.tsx)"]
        UseUserId["useUserId (localStorage)"]
    end

    subgraph "Backend (Next.js API)"
        Route["route.ts (POST)"]
        VercelProvider["@mem0/vercel-ai-provider"]
    end

    subgraph "Memory Layer"
        GetMemories["getMemories()"]
        AddMemories["addMemories()"]
    end

    Assistant --> Route
    UseUserId -- "userId" --> Route
    Route --> GetMemories
    Route --> AddMemories
    GetMemories -- "memories" --> Route
    Route -- "streamText" --> Assistant
```
**Vercel AI SDK Integration Flow**

Sources: [docs/integrations/vercel-ai-sdk.mdx:45-160]()

### Implementation Pattern

The following pattern uses the `@mem0/vercel-ai-provider` to inject memories into a streaming LLM response.

```typescript
// docs/integrations/vercel-ai-sdk.mdx
import { streamText } from "ai";
import { createMem0 } from "@mem0/vercel-ai-provider";

const mem0 = createMem0();

const { textStream } = streamText({
  model: mem0("gpt-5-mini", {
    user_id: "borat",
  }),
  prompt: "Suggest me a good car to buy! Why is it better than the other cars for me? Give options for every price range.",
});
```

Sources: [docs/integrations/vercel-ai-sdk.mdx:144-160]()

---

## Multi-Agent Personal Learning System

In educational environments, specialized agents collaborate while sharing a persistent memory layer to track student progress and adapt teaching styles.

### Multi-Agent Data Flow

```mermaid
graph LR
    subgraph "LlamaIndex Agents"
        Tutor["TutorAgent"]
        Practice["PracticeAgent"]
    end

    subgraph "Shared Memory"
        Mem0["Mem0Memory (Shared)"]
        Context["user_id: student_id"]
    end

    Tutor -- "assess_understanding" --> Mem0
    Mem0 -- "Memory Context" --> Practice
    Practice -- "track_progress" --> Mem0
    Mem0 -- "Learning Style" --> Tutor
```
**Shared Knowledge Base Flow**

Sources: [docs/cookbooks/frameworks/llamaindex-multiagent.mdx:76-151]()

### Implementation Pattern

```python
from llama_index.memory.mem0 import Mem0Memory
from llama_index.core.agent.workflow import FunctionAgent

class MultiAgentLearningSystem:
    def __init__(self, student_id: str):
        # 1. Initialize shared memory context
        self.memory_context = {"user_id": student_id, "app": "learning_assistant"}
        self.memory = Mem0Memory.from_client(context=self.memory_context)

    def _setup_agents(self):
        # 2. Define agents that share the memory layer
        self.tutor_agent = FunctionAgent(
            name="TutorAgent",
            system_prompt="Always check what the student has learned before (use memory context)...",
            can_handoff_to=["PracticeAgent"]
        )
```

Sources: [docs/cookbooks/frameworks/llamaindex-multiagent.mdx:79-154]()

---

## Healthcare Coach with Google ADK

Healthcare applications use memory to track patient symptoms and medical history (e.g., allergies) across sessions to provide context-aware support.

### Implementation Pattern (Google ADK)

```python
from mem0 import MemoryClient
from google.adk.agents import Agent

# 1. Define tools for memory persistence
def save_patient_info(information: str) -> dict:
    return mem0_client.add(
        [{"role": "user", "content": information}],
        user_id=USER_ID,
        run_id="healthcare_session",
        metadata={"type": "patient_information"}
    )

# 2. Define tools for memory retrieval
def retrieve_patient_info(query: str) -> dict:
    return mem0_client.search(
        query,
        filters={"user_id": USER_ID},
        threshold=0.7
    )

# 3. Create agent with memory tools
healthcare_agent = Agent(
    name="healthcare_assistant",
    instruction="Check if you have relevant patient information before asking for details...",
    tools=[save_patient_info, retrieve_patient_info, schedule_appointment]
)
```

Sources: [docs/cookbooks/integrations/healthcare-google-adk.mdx:64-147]()

---

## Domain-Specific Configuration Reference

| Domain | Recommended Provider | Key Scoping | Core Feature |
| :--- | :--- | :--- | :--- |
| **Fitness Coach** | Node.js / OSS | `user_id` | Goal Retention [docs/cookbooks/companions/nodejs-companion.mdx:3]() |
| **Travel Assistant** | OpenAI / OSS | `user_id` | Preference Learning [docs/cookbooks/companions/travel-assistant.mdx:3]() |
| **Medical Coach** | Google ADK / Gemini | `user_id`, `run_id` | Allergy/History Recall [docs/cookbooks/integrations/healthcare-google-adk.mdx:71]() |
| **Email Intel** | Mem0 Platform | `user_id`, `categories` | Thread Categorization [docs/cookbooks/operations/email-automation.mdx:118]() |
| **Search Assistant** | Tavily + Mem0 | `user_id` | Personal Context Injection [docs/cookbooks/integrations/tavily-search.mdx:91]() |
| **Support Agent** | OpenAI / OSS | `user_id`, `app_id` | Resolution History [docs/cookbooks/operations/support-inbox.mdx:71]() |

Sources: [docs/cookbooks/operations/email-automation.mdx:113-122](), [docs/cookbooks/integrations/tavily-search.mdx:89-98](), [docs/cookbooks/operations/support-inbox.mdx:71-72](), [docs/cookbooks/integrations/healthcare-google-adk.mdx:70-72]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem0-demo/app/api/chat/route.ts](examples/mem0-demo/app/api/chat/route.ts)
- [examples/mem0-demo/app/assistant.tsx](examples/mem0-demo/app/assistant.tsx)
- [examples/mem0-demo/app/layout.tsx](examples/mem0-demo/app/layout.tsx)
- [examples/mem0-demo/components/assistant-ui/theme-aware-logo.tsx](examples/mem0-demo/components/assistant-ui/theme-aware-logo.tsx)
- [examples/mem0-demo/components/assistant-ui/thread-list.tsx](examples/mem0-demo/components/assistant-ui/thread-list.tsx)
- [examples/mem0-demo/components/assistant-ui/thread.tsx](examples/mem0-demo/components/assistant-ui/thread.tsx)
- [examples/mem0-demo/components/mem0/github-button.tsx](examples/mem0-demo/components/mem0/github-button.tsx)
- [examples/mem0-demo/components/mem0/theme-aware-logo.tsx](examples/mem0-demo/components/mem0/theme-aware-logo.tsx)
- [examples/mem0-demo/images/assistant-ui-dark.svg](examples/mem0-demo/images/assistant-ui-dark.svg)
- [examples/mem0-demo/images/assistant-ui.svg](examples/mem0-demo/images/assistant-ui.svg)
- [examples/mem0-demo/images/dark.svg](examples/mem0-demo/images/dark.svg)
- [examples/mem0-demo/images/light.svg](examples/mem0-demo/images/light.svg)
- [examples/mem0-demo/next.config.ts](examples/mem0-demo/next.config.ts)
- [examples/misc/movie_recommendation_grok3.py](examples/misc/movie_recommendation_grok3.py)
- [examples/misc/strands_agent_aws_elasticache_neptune.py](examples/misc/strands_agent_aws_elasticache_neptune.py)
- [examples/misc/vllm_example.py](examples/misc/vllm_example.py)

</details>



## Purpose and Scope
This document walks through the reference applications and script integrations located in the `examples/` directory of the Mem0 repository. It covers full-stack web applications like the `mem0-demo` Next.js assistant and Vercel AI SDK chat app, high-performance local inference with vLLM, advanced cloud-native agentic pipelines with AWS ElastiCache and Neptune, movie recommendation workflows using Grok 3, multimodal Python scripts, and structural patterns for Chrome extensions and Jupyter notebooks.

---

## 1. Next.js Assistant Demo (`mem0-demo`)

The `mem0-demo` application (`examples/mem0-demo/`) is a production-grade Next.js chat interface built with `@assistant-ui/react` and `@mem0/vercel-ai-provider`. It handles user session isolation via local storage UUIDs, dynamic theme toggling, and real-time streaming inference with fact extraction and memory injection.

### Client-Side Architecture and User Identification
The application manages client state through a custom `useUserId` hook (`[examples/mem0-demo/app/assistant.tsx:15-43]()`) that generates or retrieves a persistent `userId` from `localStorage` and supports resetting user memory by wiping associated thread keys and refreshing runtime state.

```typescript
const useUserId = () => {
  const [userId, setUserId] = useState<string>("");

  useEffect(() => {
    let id = localStorage.getItem("userId");
    if (!id) {
      id = uuidv4();
      localStorage.setItem("userId", id);
    }
    setUserId(id);
  }, []);
```

Sources: `[examples/mem0-demo/app/assistant.tsx:1-106]`, `[examples/mem0-demo/components/assistant-ui/thread.tsx:58-64]`, `[examples/mem0-demo/components/assistant-ui/thread-list.tsx:29-33]()`

### Server-Side API Route (`/api/chat`)
The backend route (`[examples/mem0-demo/app/api/chat/route.ts:70-112]()`) runs on the Vercel Edge Runtime (`[examples/mem0-demo/app/api/chat/route.ts:7]()`). It intercepts incoming chat messages, queries relevant memories using `getMemories`, formats system prompt augmentations via `retrieveMemories`, streams responses via `streamText`, and asynchronously updates user memory using `addMemories`.

```typescript
export async function POST(req: Request) {
  const { messages, system, tools, userId } = await req.json();

  const memories = await getMemories(messages, { user_id: userId, rerank: true, threshold: 0.1 });
  const mem0Instructions = retrieveMemories(memories);

  const result = streamText({
    model: openai("gpt-4o"),
    messages,
    system: [SYSTEM_HIGHLIGHT_PROMPT, system, mem0Instructions].filter(Boolean).join("\n"),
    tools: Object.fromEntries(...)
  });

  const addMemoriesTask = addMemories(messages, { user_id: userId });
  return createDataStreamResponse({
    execute: async (writer) => {
      if (memories.length > 0) {
        writer.writeMessageAnnotation({ type: "mem0-get", memories });
      }
      result.mergeIntoDataStream(writer);
      const newMemories = await addMemoriesTask;
      if (newMemories.length > 0) {
        writer.writeMessageAnnotation({ type: "mem0-update", memories: newMemories });
      }
    },
  });
}
```

### Diagram: mem0-demo Natural Language to Code Entity Space
```mermaid
graph TD
    UserQuery[""User Input Text & Chat Messages""] --> NextRoute[""POST /api/chat route.ts""]
    NextRoute --> GetMem[""getMemories() Vercel AI Provider""]
    GetMem --> VectorSearch[""Mem0 Vector Store / Platform API""]
    VectorSearch --> FormatPrompt[""retrieveMemories() System Prompt""]
    FormatPrompt --> LLMStream[""streamText() OpenAI GPT-4o""]
    LLMStream --> ClientUI[""Assistant Thread UI & <highlight> tags""]
    NextRoute --> AddMem[""addMemories() Asynchronous Task""]
    AddMem --> MemoryStorage[""Mem0 Storage Backend""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[examples/mem0-demo/app/api/chat/route.ts:1-112]()`

---

## 2. Vercel AI SDK Chat App

The Vercel AI SDK chat application (`examples/vercel-ai-sdk-chat-app/`) demonstrates a side-panel memory inspector that syncs retrieved facts with the ongoing chat conversation. 

### Memory Panel Implementation
The `Memories` component consumes state from `GlobalContext` and renders animated `MemoryItem` elements featuring timestamps, tags, and content badges via `framer-motion`.

Sources: `[examples/mem0-demo/app/assistant.tsx:1-106]()`

---

## 3. Advanced Python and Miscellaneous Scripts (`examples/misc/`)

The `examples/misc/` directory contains modular Python scripts showing advanced integration patterns with Grok 3, vLLM, AWS ElastiCache and Neptune, Agno agents, LiteLLM, and LangChain.

### Movie Recommendation Assistant (`movie_recommendation_grok3.py`)
This script initializes Mem0 with Qdrant vector storage and HuggingFace embedders, paired with an `OpenAI` client pointing to xAI's `grok-3-beta` model (`[examples/misc/movie_recommendation_grok3.py:18-43]()`). The `recommend_movie_with_memory` function searches past user preferences, injects them into the prompt, generates recommendations, and stores conversation turns back into memory (`[examples/misc/movie_recommendation_grok3.py:46-65]()`).

```python
def recommend_movie_with_memory(user_id: str, user_query: str):
    past_memories = memory.search("movie preferences", filters={"user_id": user_id})
    prompt = user_query
    if past_memories["results"]:
        prompt += f"\nPreviously, the user mentioned: {[m['memory'] for m in past_memories['results']]}"
    response = grok_client.chat.completions.create(model="grok-3-beta", messages=[{"role": "user", "content": prompt}])
    recommendation = response.choices[0].message.content
    memory.add([{"role": "user", "content": user_query}, {"role": "assistant", "content": recommendation}], user_id=user_id, metadata={"category": "movie"})
    return recommendation
```
Sources: `[examples/misc/movie_recommendation_grok3.py:1-80]()`

### Strands Agent with AWS ElastiCache and Neptune (`strands_agent_aws_elasticache_neptune.py`)
This script demonstrates an enterprise agentic architecture using Amazon ElastiCache for Valkey (vector search) and Amazon Neptune Analytics (graph storage), orchestrated via the `Strands` framework (`[examples/misc/strands_agent_aws_elasticache_neptune.py:5-86]()`). Tools like `store_memory_tool` and `store_graph_memory_tool` route factual vs. relational context to their respective storage backends (`[examples/misc/strands_agent_aws_elasticache_neptune.py:116-173]()`).

```python
@tool
def store_memory_tool(information: str, user_id: str = "user", category: str = "conversation") -> str:
    memory_message = [{"role": "user", "content": information}]
    m.add(memory_message, user_id=user_id, metadata={"category": category, "storage_type": "vector"})
    return f"✅ Successfully stored information in vector memory: '{information[:100]}...'"
```
Sources: `[examples/misc/strands_agent_aws_elasticache_neptune.py:1-173]()`

### High-Performance vLLM Integration (`vllm_example.py`)
`vllm_example.py` configures Mem0 to use vLLM as an LLM inference provider (`[examples/misc/vllm_example.py:28-44]()`), achieving high throughput and low latency for memory extraction and query processing during batch conversation ingestion (`[examples/misc/vllm_example.py:54-122]()`).

```python
config = {
    "llm": {
        "provider": "vllm",
        "config": {
            "model": "Qwen/Qwen2.5-32B-Instruct",
            "vllm_base_url": "http://localhost:8000/v1",
            "api_key": "vllm-api-key",
        },
    },
    ...
}
memory = Memory.from_config(config)
```
Sources: `[examples/misc/vllm_example.py:1-139]()`

### Fitness Memory Tracker (`fitness_checker.py`)
`fitness_checker.py` uses an Agno agent paired with `MemoryClient` to track training splits, recovery supplements, and historical lifting metrics.

### Multimodal Personal Assistant (`personal_assistant_agno.py`)
This script implements multimodal ingestion by converting local image paths into base64 data URLs and submitting them alongside text messages to `MemoryClient.add(...)`.

### Multi-LLM Research Team (`multillm_memory.py`)
`multillm_memory.py` orchestrates a collaborative workflow between GPT-4 (Technical Analyst) and Claude (Documentation Writer) sharing a unified knowledge base via `MemoryClient`.

### Personalized Search Agent (`personalized_search.py`)
Combines LangChain tools (`TavilySearch`), `ChatOpenAI`, and `MemoryClient` with project custom instructions optimized for intent extraction.

### Diagram: Python Misc Agent to Memory Client Data Flow
```mermaid
graph TD
    UserInput[""User Natural Language Input / Image""] --> PythonScript[""recommend_movie_with_memory() / chat_user()""]
    PythonScript --> MemSearch[""Memory.search() / MemoryClient.search()""]
    MemSearch --> VectorStore[""Qdrant / Valkey / Neptune Store""]
    VectorStore --> ContextBuild[""Memory Context & Past Preferences""]
    ContextBuild --> AgentExec[""Grok 3 / Strands / Agno Agent""]
    AgentExec --> ModelInfer[""OpenAI / Bedrock / vLLM Completion""]
    ModelInfer --> MemAdd[""Memory.add() / MemoryClient.add()""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[examples/misc/movie_recommendation_grok3.py:1-81]`, `[examples/misc/strands_agent_aws_elasticache_neptune.py:1-173]`, `[examples/misc/vllm_example.py:1-139]()`

---

## 4. Chrome Extension & Notebooks Overview

### Chrome Extension (`yt-assistant`)
The `yt-assistant` reference example provides a Chrome extension boilerplate designed to capture YouTube video transcripts, user notes, and summaries directly into Mem0 using background service workers.

### Graph DB & Notebooks (`examples/notebooks/`)
The notebooks directory includes interactive examples demonstrating agentic memory integrations:
* `customer-support-chatbot.ipynb`: End-to-end customer support flow with persistent user state.
* `mem0-autogen.ipynb`: Multi-agent conversations with AutoGen framework integration (`[examples/notebooks/helper/mem0_teachability.py]()`).

Sources: `[examples/notebooks/helper/mem0_teachability.py]()`, `[examples/notebooks/mem0-autogen.ipynb]()`, `[examples/notebooks/customer-support-chatbot.ipynb]()`

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/base.py](mem0/configs/base.py)
- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/azure_ai_search.py](mem0/configs/vector_stores/azure_ai_search.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/configs/vector_stores/weaviate.py](mem0/configs/vector_stores/weaviate.py)
- [mem0/llms/openai_structured.py](mem0/llms/openai_structured.py)
- [mem0/memory/setup.py](mem0/memory/setup.py)
- [mem0/memory/telemetry.py](mem0/memory/telemetry.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/llms/test_openai_structured.py](tests/llms/test_openai_structured.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)

</details>



This page documents advanced capabilities and optimization techniques in Mem0, including custom prompts, telemetry collection, OSS notices, advanced metadata filtering, batch operations, and memory decay. These features enable domain-specific customization, performance tuning, and complex filtering patterns for production deployments.

For basic memory operations, see [Memory Operations](#3.3). For provider configuration, see [Configuration System](#2.3). For deployment models, see [Deployment Models](#1.3).

---

## 11.1 Custom Prompts and Instructions

The `Memory` class uses LLM-based prompts for fact extraction, updates, and conflict resolution. Custom prompts and instructions override default behavior to improve domain-specific accuracy, allowing developers to supply additive extraction prompts, custom fact extraction/update prompts, project custom instructions, and agent-specific guidelines.

Configuration is managed through `MemoryConfig` via fields like `custom_instructions` [mem0/configs/base.py:54-57](), while system-level templates such as `USER_MEMORY_EXTRACTION_PROMPT` are defined in [mem0/configs/prompts.py:63-111](). This ensures that memory extraction aligns with specific application taxonomies or constraints.

### Prompt Selection Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: mem0/memory/main.py"
        A["Memory.add"] --> B["_add_to_vector_store"]
        B --> C["_extract_memories"]
    end

    subgraph "Natural Language Space: Prompt Routing"
        D["custom_instructions (MemoryConfig)"]
        E["USER_MEMORY_EXTRACTION_PROMPT"]
        F["Project / Agent Custom Instructions"]
    end

    C -->|Check Config| D
    C -->|Default Fallback| E
    D -.->|Guides Extraction| F
```
Sources: [mem0/configs/base.py:54-57](), [mem0/configs/prompts.py:63-111]()

For details, see [Custom Prompts and Instructions](#11.1).

---

## 11.2 Telemetry and Analytics

Mem0 captures anonymous usage telemetry to help improve the library using `PostHog` integration [mem0/memory/telemetry.py:9-16](). The telemetry system operates across Python, TypeScript, and the CLI, utilizing configurable sampling rates and persistent user identification via `get_or_create_user_id` [mem0/memory/setup.py:134-166]().

Telemetry events are managed by `AnonymousTelemetry` [mem0/memory/telemetry.py:76-144](), which respects the `MEM0_TELEMETRY` environment variable for opt-out controls [mem0/memory/telemetry.py:14-23]() and samples high-frequency operations using `_sampling_before_send` while ensuring critical lifecycle events always fire [mem0/memory/telemetry.py:35-74]().

### Telemetry Processing Flow

```mermaid
sequenceDiagram
    participant M as "Memory"
    participant T as "AnonymousTelemetry"
    participant S as "get_or_create_user_id"
    participant PH as "Posthog"

    M->>T: "capture_event('mem0.add', properties)"
    T->>S: "get_or_create_user_id(vector_store)"
    S-->>T: "returns distinct_id"
    T->>T: "_sampling_before_send(msg)"
    Note over T: "Checks random.random() vs sample_rate"
    T->>PH: "capture(distinct_id, event, properties)"
```
Sources: [mem0/memory/telemetry.py:9-23](), [mem0/memory/telemetry.py:35-144](), [mem0/memory/setup.py:134-166]()

For details, see [Telemetry and Analytics](#11.2).

---

## 11.3 OSS Notices System

The OSS notices system provides terminal and runtime notifications for self-hosted deployments. Implemented via `mem0/memory/notices.py` and its TypeScript counterpart, the system handles first-run notices, scale thresholds, slow-query warnings, and feature-usage notices based on a static rollout configuration.

These notices inform users about platform scaling options, optimization tips, and usage milestones without interrupting core pipeline execution.

### Notices Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: mem0/memory/notices.py"
        N["NoticesManager"] -->|Checks State| S["Static Rollout Config"]
        N -->|Triggers| T["First-Run Notice"]
        N -->|Triggers| W["Slow-Query / Scale Threshold Notice"]
    end

    subgraph "Natural Language Space: Notification Lifecycle"
        L["User Terminal Output"]
        M["Telemetry Integration"]
    end

    T --> L
    W --> L
    N -.->|Logs Display Event| M
```
Sources: [mem0/memory/notices.py:1-40]()

For details, see [OSS Notices System](#11.3).

---

## 11.4 Advanced Filtering

Mem0 provides comprehensive query filtering capabilities to scope memory retrieval by metadata and relational keys. Filtering supports comparison operators, list operators, string matching, and logical operators (`AND`, `OR`) across diverse vector store backends conforming to `VectorStoreBase` [mem0/vector_stores/base.py:4-26]().

Advanced filtering enables precise multi-tenant isolation, combining identifiers like `user_id`, `agent_id`, `app_id`, and `run_id` with arbitrary metadata attributes [mem0/vector_stores/base.py:16-26]().

### Filtering Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space: VectorStoreBase"
        V["VectorStoreBase.search"] -->|Applies Filters| F["Metadata Filter Parser"]
        F -->|Constructs Query| Q["Backend Vector DB Query"]
    end

    subgraph "Natural Language Space: Query Operators"
        O["Logical Operators (AND, OR)"]
        C["Comparison Operators (gte, lte, eq)"]
    end

    O --> F
    C --> F
```
Sources: [mem0/vector_stores/base.py:4-26]()

For details, see [Advanced Filtering](#11.4).

---

## 11.5 Batch, Decay and Expiration

For scale and temporal relevance, Mem0 supports batch data operations, memory decay ranking, expiration date handling, and temporal reasoning features via interfaces like `search_batch` [mem0/vector_stores/base.py:85-100]().

- **Batch Operations**: Bulk updates and deletions (`batch_update`, `batch_delete`, `delete_all`) optimize multi-record maintenance [mem0/vector_stores/base.py:85-100]().
- **Memory Decay**: Search-time soft ranking bias that boosts recently accessed memories and gently dampens stale ones [mem0/vector_stores/base.py:16-26]().
- **Expiration and Temporal Features**: Handles expiration dates and timestamp tracking to manage memory lifecycles automatically [mem0/configs/base.py:16-27]().

### Batch and Decay Processing

```mermaid
sequenceDiagram
    participant C as "Client SDK"
    participant M as "Memory / Platform API"
    participant V as "VectorStoreBase"

    C->>M: "batch_update or search_batch with decay"
    M->>V: "Execute bulk mutation or fetch expanded candidate pool"
    V-->>M: "Return records / raw scores"
    Note over M: "Apply decay scaling factor"
    M-->>C: "Return re-ranked or mutated results"
```
Sources: [mem0/configs/base.py:16-27](), [mem0/vector_stores/base.py:85-100]()

For details, see [Batch, Decay and Expiration](#11.5).

---

## Summary

Advanced features in Mem0 provide fine-grained control for production deployments:
- **Customization**: Tailor extraction using `custom_instructions` [mem0/configs/base.py:54-57]() and custom prompts [mem0/configs/prompts.py:63-111]().
- **Analytics & Notices**: Monitor usage via `AnonymousTelemetry` [mem0/memory/telemetry.py:76-144]() and keep informed via the OSS notices system.
- **Filtering & Scale**: Execute complex queries using advanced metadata filters and logical operators through `VectorStoreBase` [mem0/vector_stores/base.py:4-26]().
- **Temporal Control**: Optimize search relevance with memory decay and manage bulk records via batch operations [mem0/vector_stores/base.py:85-100]().

---

# Page: Custom Prompts and Instructions

# Custom Prompts and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/embeddings/ollama.ts](mem0-ts/src/oss/src/embeddings/ollama.ts)
- [mem0-ts/src/oss/src/llms/base.ts](mem0-ts/src/oss/src/llms/base.ts)
- [mem0-ts/src/oss/src/llms/ollama.ts](mem0-ts/src/oss/src/llms/ollama.ts)
- [mem0-ts/src/oss/src/prompts/index.ts](mem0-ts/src/oss/src/prompts/index.ts)
- [mem0-ts/src/oss/tests/extract-json.test.ts](mem0-ts/src/oss/tests/extract-json.test.ts)
- [mem0-ts/src/oss/tests/ollama-embedder.test.ts](mem0-ts/src/oss/tests/ollama-embedder.test.ts)
- [mem0-ts/src/oss/tests/remove-code-blocks.test.ts](mem0-ts/src/oss/tests/remove-code-blocks.test.ts)
- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)

</details>



## Purpose and Scope

This page documents the custom prompt and instruction system in Mem0, covering additive extraction prompts, custom fact extraction and update prompts, project custom instructions, and agent custom instructions. These configuration layers allow developers to fine-tune fact extraction, memory synchronization, and semantic scoring for domain-specific requirements (e.g., medical, legal, technical) without breaking JSON output contracts or operational semantics.

Sources: [mem0/configs/prompts.py:15-111](), [mem0-ts/src/oss/src/prompts/index.ts:45-134]()

---

## Overview and Architecture

Mem0 uses LLM-powered prompts across memory operations:
1. **Fact Extraction**: Analyzing user conversation turns to extract distinct facts via specialized prompts like `FACT_RETRIEVAL_PROMPT` and `USER_MEMORY_EXTRACTION_PROMPT` [mem0/configs/prompts.py:15-111]().
2. **Memory Updates**: Synchronizing extracted facts with existing storage using `ADD`, `UPDATE`, `DELETE`, or `NONE` operations handled by update message generators [mem0-ts/src/oss/src/prompts/index.ts:20-43]().
3. **Project / Agent Custom Instructions**: Appending domain-specific directives to default system prompts.
4. **Scoring & Reranking**: Scoring retrieved memory relevance via dedicated prompts.

### Data Flow and Code Entity Mapping

The following diagram illustrates the path from configuration parameters to pipeline execution, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "ConfigurationSpace"
        Config["MemoryConfig (mem0/configs/base.py)"]
        CFact["custom_fact_extraction_prompt"]
        CUpdate["custom_update_memory_prompt"]
        CInst["custom_instructions"]
    end

    subgraph "ExecutionPipeline"
        MemoryAdd["Memory.add() (mem0/memory/main.py)"]
        VectorStoreAdd["Memory._add_to_vector_store()"]
        LLMGen["LLM.generate_response()"]
    end

    subgraph "PromptUtilities"
        GetUpdateMsg["get_update_memory_messages() (mem0/configs/prompts.py)"]
        GetFactMsg["get_fact_msg() (mem0/memory/utils.py)"]
    end

    Config -->|contains| CFact
    Config -->|contains| CUpdate
    Config -->|contains| CInst

    MemoryAdd --> VectorStoreAdd
    VectorStoreAdd -->|Calls| GetUpdateMsg
    VectorStoreAdd -->|Calls| GetFactMsg
    
    CFact -->|Passed to| GetFactMsg
    CUpdate -->|Passed to| GetUpdateMsg
    CInst -->|Appended in| VectorStoreAdd

    GetUpdateMsg -->|Constructs Prompt| LLMGen
    LLMGen -->|Output JSON| VectorStoreAdd
```

Sources: [mem0/configs/prompts.py:15-111](), [mem0-ts/src/oss/src/prompts/index.ts:45-134]()

---

## Configuration Fields and Custom Instructions

The configuration classes expose fields for customizing prompts and instructions. Project and agent custom instructions are appended directly to system prompts during extraction to guide behavior.

| Field | Type | Description | File Reference |
| :--- | :--- | :--- | :--- |
| `custom_fact_extraction_prompt` | `Optional[str]` | Overrides the default fact extraction system prompt. | [mem0/configs/prompts.py:15-60]() |
| `custom_update_memory_prompt` | `Optional[str]` | Overrides the default memory synchronization prompt. | [mem0-ts/src/oss/src/prompts/index.ts:105-134]() |
| `custom_instructions` | `Optional[str]` | Appends auxiliary domain instructions to prompts. | [mem0/configs/prompts.py:62-111]() |

Sources: [mem0/configs/prompts.py:15-111](), [mem0-ts/src/oss/src/prompts/index.ts:105-134]()

---

## Default Prompts and Additive Extraction

Mem0 relies on specialized extraction templates to handle distinct conversational roles and ensure factual accuracy.

### Fact Extraction Variants
* **`USER_MEMORY_EXTRACTION_PROMPT`**: Concentrates strictly on user preferences, details, and plans. It explicitly isolates user messages and ignores assistant or system turns to prevent hallucinations [mem0/configs/prompts.py:62-111]().
* **`FACT_RETRIEVAL_PROMPT`**: General-purpose baseline extraction template [mem0/configs/prompts.py:15-60]().

### Additive Extraction Semantics
Mem0 uses an **ADD-only extraction architecture** for writes. New facts are stored alongside existing entries rather than overwriting them blindly. This preserves temporal context and avoids information loss.

Sources: [mem0/configs/prompts.py:15-111]()

---

## Implementation Details and Parsing

### JSON Enforcement and Sanitization
Mem0 includes utility functions and Zod schemas (such as `FactRetrievalSchema` and `MemoryUpdateSchema`) to guarantee that LLM providers return valid parseable payloads [mem0-ts/src/oss/src/prompts/index.ts:12-43](). Additionally, for reasoning models (e.g., DeepSeek), reasoning blocks (`<think>`) are stripped automatically prior to JSON deserialization [mem0-ts/src/oss/tests/remove-code-blocks.test.ts:69-86]().

Sources: [mem0-ts/src/oss/src/prompts/index.ts:12-43](), [mem0-ts/src/oss/tests/remove-code-blocks.test.ts:69-86]()

---

## Usage Examples

### Configuring Custom Prompts and Instructions in Python

```python
from mem0 import Memory

config = {
    "custom_fact_extraction_prompt": "Extract only clinical diagnoses and symptoms from the user text.",
    "custom_update_memory_prompt": "Compare new medical facts with existing entries. Mark resolved conditions as DELETE.",
    "custom_instructions": "Always record dates in ISO-8601 format.",
}

memory = Memory.from_config(config)
```

Sources: [mem0/configs/prompts.py:15-111](), [tests/configs/test_prompts.py:4-20]()

---

## Best Practices

1. **JSON Contract**: Custom extraction prompts must require JSON output containing a `"facts"` array key: `{"facts": ["fact 1"]}` [mem0/configs/prompts.py:47]().
2. **Update Schema**: Custom update prompts must adhere to the expected operational schema returning memory items with `id`, `text`, and `event` (`ADD`, `UPDATE`, `DELETE`, `NONE`) [mem0-ts/src/oss/src/prompts/index.ts:20-43]().
3. **Language Consistency**: Prompt instructions should direct the model to detect and record facts in the user's primary input language [mem0/configs/prompts.py:59]().
4. **Tag Stripping**: Ensure robust handling of reasoning tags (`<think>`) when working with reasoning models in custom local setups [mem0-ts/src/oss/tests/remove-code-blocks.test.ts:69-86]().

Sources: [mem0/configs/prompts.py:47-59](), [mem0-ts/src/oss/src/prompts/index.ts:20-43](), [mem0-ts/src/oss/tests/remove-code-blocks.test.ts:69-86]()

---

# Page: Telemetry and Analytics

# Telemetry and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/jest.config.js](mem0-ts/jest.config.js)
- [mem0-ts/jest.setup.ts](mem0-ts/jest.setup.ts)
- [mem0-ts/src/global.d.ts](mem0-ts/src/global.d.ts)
- [mem0-ts/src/oss/src/utils/telemetry.ts](mem0-ts/src/oss/src/utils/telemetry.ts)
- [mem0-ts/src/oss/src/utils/telemetry.types.ts](mem0-ts/src/oss/src/utils/telemetry.types.ts)
- [mem0-ts/src/oss/tests/telemetry-sampling.test.ts](mem0-ts/src/oss/tests/telemetry-sampling.test.ts)
- [mem0/configs/base.py](mem0/configs/base.py)
- [mem0/configs/vector_stores/azure_ai_search.py](mem0/configs/vector_stores/azure_ai_search.py)
- [mem0/configs/vector_stores/weaviate.py](mem0/configs/vector_stores/weaviate.py)
- [mem0/llms/openai_structured.py](mem0/llms/openai_structured.py)
- [mem0/memory/setup.py](mem0/memory/setup.py)
- [mem0/memory/telemetry.py](mem0/memory/telemetry.py)
- [tests/llms/test_openai_structured.py](tests/llms/test_openai_structured.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/test_telemetry_sampling.py](tests/test_telemetry_sampling.py)

</details>



## Purpose and Scope

Mem0's telemetry system captures anonymized usage metrics from SDK clients (both platform API clients and self-hosted instances) to understand feature adoption, identify issues, and improve the developer experience. The system is opt-out by default and integrates with PostHog for event processing and analytics.

Sources: [mem0/memory/telemetry.py:1-24](), [mem0-ts/src/oss/src/utils/telemetry.ts:1-18]()

## Architecture Overview

The telemetry architecture consists of a core `AnonymousTelemetry` class in Python [mem0/memory/telemetry.py:76-144]() and corresponding implementations in the TypeScript SDK [mem0-ts/src/oss/src/utils/telemetry.ts:46-96]() and CLI. These classes interface with PostHog to transmit event data.

### Telemetry System Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
        MemoryClass["MemoryClass<br/>(mem0/memory/main.py)"]
        MemoryClientClass["MemoryClientClass<br/>(mem0/client/main.py)"]
        CaptureEvent["capture_event<br/>(mem0/memory/telemetry.py)"]
        CaptureClientEvent["captureClientEvent<br/>(mem0-ts/src/oss/src/utils/telemetry.ts)"]
        OSSInstance["_oss_telemetry_instance<br/>(mem0/memory/telemetry.py)"]
        AnonTele["AnonymousTelemetry<br/>(mem0/memory/telemetry.py)"]
        UnifiedTele["UnifiedTelemetry<br/>(mem0-ts/src/oss/src/utils/telemetry.ts)"]
    end

    subgraph "Natural Language Space"
        PostHog["PostHog Infrastructure"]
        EnvVar["MEM0_TELEMETRY Env Var"]
    end

    MemoryClass -->|calls| CaptureEvent
    MemoryClientClass -->|calls| CaptureClientEvent
    CaptureEvent -->|uses| OSSInstance
    CaptureClientEvent -->|uses| UnifiedTele
    OSSInstance -->|instance of| AnonTele
    AnonTele -->|transmits to| PostHog
    UnifiedTele -->|transmits to| PostHog
    EnvVar -->|controls| AnonTele
    EnvVar -->|controls| UnifiedTele
```

Sources: [mem0/memory/telemetry.py:76-144](), [mem0/memory/telemetry.py:150-184](), [mem0-ts/src/oss/src/utils/telemetry.ts:46-96]()

## PostHog Integration

Mem0 uses PostHog as its analytics backend. In Python, it uses the `posthog` library [mem0/memory/telemetry.py:9](), while in TypeScript, it uses a direct API integration via `fetch` [mem0-ts/src/oss/src/utils/telemetry.ts:77-84]().

### Configuration Constants (Python)

| Constant | Value | File Location |
|----------|-------|---------------|
| `PROJECT_API_KEY` | `phc_hgJkUVJFYtmaJqrvf6CYN67TIQ8yhXAkWzUn9AMU4yX` | [mem0/memory/telemetry.py:15]() |
| `HOST` | `https://us.i.posthog.com` | [mem0/memory/telemetry.py:16]() |
| `MEM0_TELEMETRY` | `True` (default) | [mem0/memory/telemetry.py:14]() |

The `MEM0_TELEMETRY` environment variable controls whether telemetry is enabled. It accepts boolean-like strings: `"true"`, `"1"`, `"yes"`. [mem0/memory/telemetry.py:19-21]()

### Configuration Constants (TypeScript)

| Constant | Value | File Location |
|----------|-------|---------------|
| `POSTHOG_API_KEY` | `phc_hgJkUVJFYtmaJqrvf6CYN67TIQ8yhXAkWzUn9AMU4yX` | [mem0-ts/src/oss/src/utils/telemetry.ts:19]() |
| `POSTHOG_HOST` | `https://us.i.posthog.com/i/v0/e/` | [mem0-ts/src/oss/src/utils/telemetry.ts:20]() |

Sources: [mem0/memory/telemetry.py:14-23](), [mem0-ts/src/oss/src/utils/telemetry.ts:14-20]()

## Telemetry System Components

### AnonymousTelemetry Class (Python)

The `AnonymousTelemetry` class handles the lifecycle of the PostHog client. It includes a `capture_event` method that enriches data with system information (OS, Python version, processor) before sending. [mem0/memory/telemetry.py:91-113]()

Sources: [mem0/memory/telemetry.py:91-113]()

### Identity Stitching (Aliasing)

Both Python and TypeScript SDKs support identity stitching to merge anonymous local IDs with platform user identities (emails). This ensures that usage from the CLI or local OSS instances can be associated with a platform account when a client is initialized with an API key.

- **Mechanism:** The SDK fires a `$identify` event with `$anon_distinct_id` set to the local anonymous ID. [mem0/memory/telemetry.py:122-137](), [mem0-ts/src/oss/src/utils/telemetry.ts:77-113]()
- **Persistence:** To avoid redundant identification calls, markers are stored in `~/.mem0/config.json`. [mem0/memory/setup.py:100-131]()

Sources: [mem0/memory/telemetry.py:122-137](), [mem0/memory/setup.py:100-131](), [mem0-ts/src/oss/src/utils/telemetry.ts:77-113]()

## Sampling Mechanism

To reduce noise and costs, Mem0 implements a sampling mechanism for "hot-path" events in both Python and TypeScript OSS SDKs.

- **Default Rate:** `0.1` (10% of events). [mem0/memory/telemetry.py:32](), [mem0-ts/src/oss/src/utils/telemetry.ts:25]()
- **Configuration:** Controlled via the `MEM0_TELEMETRY_SAMPLE_RATE` environment variable. [mem0/memory/telemetry.py:48](), [mem0-ts/src/oss/src/utils/telemetry.ts:26-37]()
- **Lifecycle Events:** Certain events bypass sampling and always fire at 100%. These include `mem0.init`, `mem0.reset`, `mem0._create_procedural_memory`, and `$identify`. [mem0/memory/telemetry.py:53-55](), [mem0-ts/src/oss/src/utils/telemetry.ts:40-44]()

### Sampling Data Flow

```mermaid
sequenceDiagram
    participant MemoryClass as "MemoryClass<br/>(mem0/memory/main.py)"
    participant CaptureEvent as "capture_event<br/>(mem0/memory/telemetry.py)"
    participant Hook as "_sampling_before_send<br/>(mem0/memory/telemetry.py)"
    participant PostHog as "PostHog<br/>Infrastructure"

    MemoryClass->>CaptureEvent: "Trigger event"
    CaptureEvent->>Hook: "Check sampling"
    alt "is_lifecycle OR random() < sample_rate"
        Hook->>PostHog: "Send Event"
    else "dropped"
        Hook-->>CaptureEvent: "Return None"
    end
```

Sources: [mem0/memory/telemetry.py:32-73](), [mem0-ts/src/oss/src/utils/telemetry.ts:114-137]()

## Event Properties and Naming Conventions

### Captured Metadata (Python)

The Python SDK captures extensive system metadata via `capture_event`:

| Property | Source |
|----------|--------|
| `client_source` | Hardcoded `"python"` [mem0/memory/telemetry.py:104]() |
| `client_version` | `mem0.__version__` [mem0/memory/telemetry.py:105]() |
| `python_version` | `sys.version` [mem0/memory/telemetry.py:106]() |
| `os` | `sys.platform` [mem0/memory/telemetry.py:107]() |
| `os_version` | `platform.version()` [mem0/memory/telemetry.py:108]() |
| `processor` | `platform.processor()` [mem0/memory/telemetry.py:110]() |

Sources: [mem0/memory/telemetry.py:103-113]()

### Captured Metadata (TypeScript Client)

When capturing events for the TypeScript client, the system logs:
- `function`: The constructor name of the instance (e.g., `MemoryClient`). [mem0-ts/src/oss/src/utils/telemetry.ts:121]()
- `method`: The specific method being called (e.g., `add`). [mem0-ts/src/oss/src/utils/telemetry.ts:122]()
- `api_host`: The target host for the API call. [mem0-ts/src/oss/src/utils/telemetry.ts:123]()
- `client_version`: Injected at build time or `"dev"`. [mem0-ts/src/oss/src/utils/telemetry.ts:10-11]()

Sources: [mem0-ts/src/oss/src/utils/telemetry.ts:120-137]()

### Event Naming Convention

- **OSS SDK (Python):** `mem0.{method_name}` (e.g., `mem0.init`, `mem0.add`). [mem0/memory/telemetry.py:54]()
- **TypeScript Client:** `mem0.{method_name}` (e.g., `mem0.add`). [mem0-ts/src/oss/src/utils/telemetry.ts:134]()

Sources: [mem0/memory/telemetry.py:53-55](), [mem0-ts/src/oss/src/utils/telemetry.ts:134]()

## Privacy, Opt-Out, and User Identification

### Disabling Telemetry

Telemetry can be disabled by setting the `MEM0_TELEMETRY` environment variable to `False` (Python) or `false` (TS).

- **Python:** Handled in `AnonymousTelemetry.__init__` and global variable resolution. [mem0/memory/telemetry.py:14-23](), [mem0/memory/telemetry.py:78-81]()
- **TypeScript:** Handled in `UnifiedTelemetry.captureEvent`. [mem0-ts/src/oss/src/utils/telemetry.ts:14-18](), [mem0-ts/src/oss/src/utils/telemetry.ts:56]()

### User Identification

The `user_id` used for telemetry is managed by `get_or_create_user_id` in Python.
1. It first checks a local `config.json` in the `MEM0_DIR` (defaults to `~/.mem0`). [mem0/memory/setup.py:10-12](), [mem0/memory/setup.py:71-75]()
2. In Python, if a `vector_store` is provided, it attempts to retrieve or persist a `user_identity` vector to maintain a stable ID across different environments using the same database. [mem0/memory/setup.py:134-166]()

Sources: [mem0/memory/setup.py:10-166]()

---

# Page: OSS Notices System

# OSS Notices System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/utils/notices.ts](mem0-ts/src/oss/src/utils/notices.ts)
- [mem0-ts/src/oss/tests/notices.decay-feature.test.ts](mem0-ts/src/oss/tests/notices.decay-feature.test.ts)
- [mem0-ts/src/oss/tests/notices.decay-usage.test.ts](mem0-ts/src/oss/tests/notices.decay-usage.test.ts)
- [mem0-ts/src/oss/tests/notices.first-run.test.ts](mem0-ts/src/oss/tests/notices.first-run.test.ts)
- [mem0-ts/src/oss/tests/notices.foundation.test.ts](mem0-ts/src/oss/tests/notices.foundation.test.ts)
- [mem0-ts/src/oss/tests/notices.performance-slow-query.test.ts](mem0-ts/src/oss/tests/notices.performance-slow-query.test.ts)
- [mem0-ts/src/oss/tests/notices.scale-threshold.test.ts](mem0-ts/src/oss/tests/notices.scale-threshold.test.ts)
- [mem0-ts/src/oss/tests/notices.temporal-feature.test.ts](mem0-ts/src/oss/tests/notices.temporal-feature.test.ts)
- [mem0-ts/src/oss/tests/notices.temporal-usage.test.ts](mem0-ts/src/oss/tests/notices.temporal-usage.test.ts)
- [mem0/memory/notices.py](mem0/memory/notices.py)
- [tests/memory/test_notices.py](tests/memory/test_notices.py)

</details>



## Purpose and Scope
This page documents the Open Source Software (OSS) Notices System implemented in `mem0/memory/notices.py` and its TypeScript counterpart `mem0-ts/src/oss/src/utils/notices.ts`. The notices system delivers first-run onboarding cues, feature-usage recommendations, scale threshold warnings, temporal/decay stubs, and slow-query performance notices while honoring telemetry flags, rolling rate limits, and offline fallback configurations.

---

## 1. Core Architecture and Configuration Source
The notices subsystem relies on a static rollout configuration file (`oss_notices_config.json`) bundled locally [mem0/memory/notices.py:25]() and synchronized periodically from remote GitHub storage [mem0/memory/notices.py:22-24]().

Config requests enforce a time-to-live (TTL) cache of 1 hour (`_CONFIG_TTL_SECONDS = 3600` [mem0/memory/notices.py:26](), `CONFIG_TTL_MS = 3_600_000` [mem0-ts/src/oss/src/utils/notices.ts:24]()) and thread-safe fetching locks [mem0/memory/notices.py:31](). If remote fetching fails or times out, the engine falls back to the bundled resource file [mem0/memory/notices.py:68](), [mem0-ts/src/oss/tests/notices.foundation.test.ts:141-155]().

```mermaid
graph TD
    UserAction["UserAction"] --> Evaluator["_evaluate_notice_flags"]
    Evaluator --> CacheCheck{CacheValid}
    CacheCheck -- Yes --> Cached["_cached_config"]
    CacheCheck -- No --> Remote["_fetch_remote_config"]
    Remote -- Success --> Cached
    Remote -- Failure --> Fallback["_load_bundled_config"]
    Cached --> Result["StaticFlagResult"]
    Fallback --> Result
```
*Diagram 1: Notice Configuration Evaluation and Caching Flow*

Sources: [mem0/memory/notices.py:20-89](), [mem0-ts/src/oss/src/utils/notices.ts:22-66](), [mem0-ts/src/oss/tests/notices.foundation.test.ts:141-155]()

---

## 2. Notice Categories and Trigger Mechanisms
The system classifies notices into distinct functional triggers based on user interaction metrics, runtime errors, data scale, and query latency.

### First-Run Notices
Triggered upon the first successful memory operation (e.g., `add` or `search`), managed via `display_first_run_notice` in Python [mem0/memory/notices.py:165]() and equivalent execution blocks in TypeScript [mem0-ts/src/oss/tests/notices.first-run.test.ts:168-211](). It ensures that introductory onboarding copy is displayed at most once per environment.

### Scale Thresholds
Evaluated when vector stores or search queries exceed designated scale limits:
*   `SCALE_MEMORY_COUNT_THRESHOLD = 2000` records [mem0/memory/notices.py:121](), [mem0-ts/src/oss/src/utils/notices.ts:84]()
*   `SCALE_TOP_K_THRESHOLD = 50` retrieval top-k items [mem0/memory/notices.py:123](), [mem0-ts/src/oss/src/utils/notices.ts:86]()

### Performance Slow Queries
Monitors search execution latency. If execution time exceeds `PERFORMANCE_SLOW_QUERY_THRESHOLD_SECONDS = 2.0` (or 2000 ms in TypeScript) [mem0/memory/notices.py:127](), [mem0-ts/src/oss/src/utils/notices.ts:87](), a performance suggestion pointing to Mem0 Platform is logged.

### Feature Stubs & Usage Hints
*   **Temporal Features**: Detects usage of `timestamp` or `reference_date` parameters (raising platform feature stubs in OSS) [mem0/memory/notices.py:130-133]() or detects date-like strings/relative phrases in queries [mem0/memory/notices.py:139-149]().
*   **Decay Features**: Detects `decay` parameter usage or repeated delete operations (`DECAY_USAGE_DELETE_THRESHOLD = 5`) [mem0/memory/notices.py:117](), [mem0-ts/src/oss/src/utils/notices.ts:83]().

```mermaid
graph TD
    NaturalSpace["NaturalLanguageSpace"] -->|UserQueryOrAdd| MemoryOp["MemoryAddOrSearch"]
    MemoryOp -->|CheckScale| ScaleCheck["SCALE_TOP_K_THRESHOLD"]
    MemoryOp -->|CheckDuration| DurationCheck["PERFORMANCE_SLOW_QUERY_THRESHOLD_SECONDS"]
    MemoryOp -->|CheckMetadata| MetaCheck["_ISO_DATE_RE"]
    ScaleCheck --> Notice1["scale_threshold"]
    DurationCheck --> Notice2["performance_slow_query"]
    MetaCheck --> Notice3["temporal_usage"]
```
*Diagram 2: Bridging User Operations to Notice Entities (`notices.py`)*

Sources: [mem0/memory/notices.py:99-149](), [mem0-ts/src/oss/src/utils/notices.ts:83-168](), [mem0-ts/src/oss/tests/notices.first-run.test.ts:168-211]()

---

## 3. Flag Evaluation and Variant Bucketing
To determine whether a user receives notices, feature flag evaluation hashes the user identifier against a rollout percentage split.

In Python, `_evaluate_notice_flags(user_id)` computes a SHA-1 bucket [mem0/memory/notices.py:90-97]() returning a `StaticFlagResult` class [mem0/memory/notices.py:34-52]() that mimics PostHog's flag evaluation structure:

```python
class StaticFlagResult:
    """Drop-in replacement for PostHog's evaluate_flags return value."""
    def __init__(self, variant, payload):
        self._variant = variant
        self._payload = payload

    def get_flag(self, key):
        return self._variant

    def get_flag_payload(self, key):
        return self._payload
```
*Reference implementation for fallback flag result evaluation.*

Variants include `DISPLAYED_VARIANT = "displayed"` and `HOLDOUT_VARIANT = "holdout"` [mem0/memory/notices.py:107-108](), [mem0-ts/src/oss/src/utils/notices.ts:73-74]().

Sources: [mem0/memory/notices.py:34-97](), [mem0-ts/src/oss/src/utils/notices.ts:110-114]()

---

## 4. State Persistence, Rate Limiting, and Rolling Caps
Notices enforce strict frequency caps to prevent log spamming. 

*   **Cap Limits**: Maximum 10 notice events per category (`NOTICE_CAP_LIMIT = 10`) [mem0-ts/src/oss/src/utils/notices.ts:19]() within a 7-day rolling window (`NOTICE_CAP_WINDOW_MS = 7 * 24 * 60 * 60 * 1000`) [mem0-ts/src/oss/src/utils/notices.ts:20]().
*   **Atomic Persistence**: Configurations and notice states are stored locally in `~/.mem0/config.json` via atomic file renaming (`writeMem0ConfigAtomic` in TypeScript [mem0-ts/src/oss/src/utils/notices.ts:191-206]() and `_write_config` in Python [mem0/memory/notices.py:16]()).

Sources: [mem0/memory/notices.py:112-129](), [mem0-ts/src/oss/src/utils/notices.ts:190-206](), [mem0-ts/src/oss/tests/notices.foundation.test.ts:48-120]()

---

## 5. Cross-Language Parity
The Python and TypeScript SDKs maintain strict parity in notice IDs, evaluation logic, and telemetry event contracts (`mem0.notice_displayed`) [mem0/memory/notices.py:106](), [mem0-ts/src/oss/src/utils/notices.ts:10]().

```mermaid
graph TD
    CodeSpace["CodeEntitySpace"] --> PythonFile["mem0/memory/notices.py"]
    CodeSpace --> TSFile["mem0-ts/src/oss/src/utils/notices.ts"]
    PythonFile --> PyFn1["display_first_run_notice"]
    PythonFile --> PyFn2["_evaluate_notice_flags"]
    TSFile --> TsFn1["evaluateNoticeFlag"]
    TSFile --> TsFn2["writeMem0ConfigAtomic"]
    PythonFile --> TelemetryEvent["mem0.notice_displayed"]
    TSFile --> TelemetryEvent
```
*Diagram 3: Cross-Language Parity between Python and TypeScript Notice Modules*

Sources: [mem0/memory/notices.py:1-1667](), [mem0-ts/src/oss/src/utils/notices.ts:1-1469]()

---

# Page: Advanced Filtering

# Advanced Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)
- [mem0/configs/vector_stores/chroma.py](mem0/configs/vector_stores/chroma.py)
- [mem0/configs/vector_stores/qdrant.py](mem0/configs/vector_stores/qdrant.py)
- [mem0/vector_stores/chroma.py](mem0/vector_stores/chroma.py)
- [mem0/vector_stores/qdrant.py](mem0/vector_stores/qdrant.py)
- [tests/vector_stores/test_chroma.py](tests/vector_stores/test_chroma.py)
- [tests/vector_stores/test_qdrant.py](tests/vector_stores/test_qdrant.py)

</details>



This page covers the advanced metadata filtering capabilities in Mem0, including comparison operators, list/string operators, logical operators, and session-based scoping across self-hosted (OSS) and hosted Platform vector store backends.

---

## 1. Filter Processing Architecture

Mem0's filtering system bridges high-level query interfaces down to backend-specific SQL, DSL, or vector client clauses. The following diagram maps natural language spaces to code entity spaces across multiple vector stores.

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLQuery["User Search Query with Metadata Constraints"]
    end

    subgraph "ClientInterface"
        MemorySearch["Memory.search()<br/>mem0/memory/main.py"]
        ClientSearch["MemoryClient.search()<br/>mem0/client/main.py"]
    end

    subgraph "CodeEntitySpace"
        PGFilter["_build_filter_conditions()<br/>mem0/vector_stores/pgvector.py"]
        ChromaWhere["_generate_where_clause()<br/>mem0/vector_stores/chroma.py"]
        QdrantFilter["create_col / _create_filter_indexes()<br/>mem0/vector_stores/qdrant.py"]
        OSFilter["_build_filter_clauses()<br/>mem0/vector_stores/opensearch.py"]
    end

    subgraph "BackendDatabase"
        PG[(PGVector DB)]
        Chroma[(ChromaDB)]
        Qdrant[(Qdrant DB)]
        OS[(OpenSearch DB)]
    end

    NLQuery --> MemorySearch
    NLQuery --> ClientSearch
    MemorySearch --> PGFilter
    MemorySearch --> ChromaWhere
    MemorySearch --> QdrantFilter
    MemorySearch --> OSFilter
    ClientSearch --> PGFilter
    
    PGFilter --> PG
    ChromaWhere --> Chroma
    QdrantFilter --> Qdrant
    OSFilter --> OS
```

Sources: [mem0/vector_stores/qdrant.py:166-181](), [mem0/vector_stores/chroma.py:160-161]()

---

## 2. Session-Based Scoping and Indexing

Memory operations are scoped using four primary identifiers. These fields isolate contexts across multi-user, multi-agent, and multi-tenant systems.

### Session Identifiers

| Identifier | Field Name | Purpose | Example Value |
|------------|------------|---------|---------------|
| User | `user_id` | Individual user account or persona context [docs/platform/features/entity-scoped-memory.mdx:36-36]() | `"customer_6412"` [docs/platform/features/entity-scoped-memory.mdx:36-36]() |
| Agent | `agent_id` | AI agent persona or distinct tool instance [docs/platform/features/entity-scoped-memory.mdx:37-37]() | `"travel_planner"` [docs/platform/features/entity-scoped-memory.mdx:37-37]() |
| Application | `app_id` | Tenant separation for white-label apps or integrations [docs/platform/features/entity-scoped-memory.mdx:38-38]() | `"concierge_portal"` [docs/platform/features/entity-scoped-memory.mdx:101-101]() |
| Run | `run_id` | Ephemeral session thread or short-lived flow [docs/platform/features/entity-scoped-memory.mdx:39-39]() | `"tokyo-2025-weekend"` [docs/platform/features/entity-scoped-memory.mdx:40-40]() |

### Automatic Payload Indexing
To accelerate filtering over these fields, `Qdrant` automatically provisions payload indexes for remote instances [mem0/vector_stores/qdrant.py:166-181](). Similarly, text-based search providers like `OpenSearch` and `Elasticsearch` configure these fields as `keyword` types to guarantee exact-match performance.

Sources: [mem0/vector_stores/qdrant.py:166-181](), [docs/platform/features/entity-scoped-memory.mdx:34-40]()

---

## 3. Metadata Filtering Operators

Metadata queries support a rich grammar of comparison, list, string, and wildcard operators.

### Operator Reference Table

| Operator Category | Operator | Description | Supported Backends |
|-------------------|----------|-------------|--------------------|
| Comparison | `eq`, `ne` | Exact equality or inequality check [docs/open-source/features/metadata-filtering.mdx:21-21]() | All Vector Stores |
| Comparison | `gt`, `gte`, `lt`, `lte` | Numeric and temporal comparisons [docs/open-source/features/metadata-filtering.mdx:22-23]() | PGVector, Qdrant, ChromaDB, OpenSearch |
| List Membership | `in`, `nin` | Match inside a provided list. Note: `nin` is OSS-only [docs/open-source/features/metadata-filtering.mdx:24-24](), [docs/platform/features/v2-memory-filters.mdx:111-115]() | All (OSS), Platform (excludes `nin`) |
| String Matching | `contains`, `icontains` | Case-sensitive / case-insensitive substring search [docs/open-source/features/metadata-filtering.mdx:25-25]() | PGVector, OpenSearch, Elasticsearch |
| Wildcard | `*` | Matches any non-null value (existence check) [docs/open-source/features/metadata-filtering.mdx:26-26]() | Platform API, Qdrant, PGVector |

Sources: [docs/open-source/features/metadata-filtering.mdx:18-28](), [docs/platform/features/v2-memory-filters.mdx:111-115]()

---

## 4. Logical Operators and Evaluation

Complex query expressions are constructed using logical wrappers (`AND`, `OR`, `NOT`). 

### Diagram: Logical Tree Evaluation Flow

```mermaid
graph TB
    subgraph "InputSpace"
        InputDict["Filter Dictionary Input"]
    end

    subgraph "ParsingLogic"
        CheckOp{"Top-level Key is AND / OR / NOT?"}
        ParseFlat["Treat Sibling Keys as Implicit AND"]
        ParseExplicit["Recurse into Nested Operator Block"]
    end

    subgraph "ExecutionSpace"
        SQLClause["Construct Backend-Specific AST / SQL Clause"]
    end

    InputDict --> CheckOp
    CheckOp -->|"No (Flat)"| ParseFlat
    CheckOp -->|"Yes (Nested)"| ParseExplicit
    ParseFlat --> SQLClause
    ParseExplicit --> SQLClause
```

Sources: [docs/open-source/features/metadata-filtering.mdx:135-197](), [docs/platform/features/v2-memory-filters.mdx:20-30]()

---

## 5. Provider-Specific Implementations

Each storage backend translates the abstract Mem0 filter grammar into its native query language:

- **PGVector**: Translates JSONB payload queries into PostgreSQL-compatible expressions, explicitly casting numeric operators (`gt`, `lt`) to `::numeric` [mem0/vector_stores/pgvector.py:36-47]().
- **Qdrant**: Constructs typed query objects using `Filter`, `FieldCondition`, and `MatchValue` classes from `qdrant_client.models` [mem0/vector_stores/qdrant.py:6-22](). It handles hybrid search via the `bm25` sparse vector slot alongside metadata payloads [mem0/vector_stores/qdrant.py:157-162]().
- **ChromaDB**: Transforms filters into Chroma-native dictionaries via `_generate_where_clause`, supporting `$and` and `$or` logical operators [mem0/vector_stores/chroma.py:160-161](), [tests/vector_stores/test_chroma.py:66-69]().
- **OpenSearch & Elasticsearch**: Validate fields against security patterns and construct `term`, `exists`, or `bool` query trees.

Sources: [mem0/vector_stores/pgvector.py:36-47](), [mem0/vector_stores/qdrant.py:6-22](), [mem0/vector_stores/chroma.py:160-161](), [tests/vector_stores/test_chroma.py:66-69]()

---

## 6. Execution Pipeline

The sequence below details the lifecycle of a search request containing advanced filters from client invocation to database resolution.

### Sequence: Filter Execution Flow

```mermaid
sequenceDiagram
    participant App as Application Code
    participant VS as VectorStoreBase Implementation
    participant Parser as Filter Parsing Engine
    participant DB as Backend Database

    App->>VS: search(query, vectors, top_k, filters)
    VS->>Parser: _generate_where_clause(filters) / _build_filter_conditions()
    Parser->>Parser: Validate keys, operators, and types
    Parser-->>VS: Normalized AST / Native Query Payload
    VS->>DB: Execute query with payload filters
    DB-->>VS: Raw matching point records
    VS-->>App: List[OutputData]
```

Sources: [mem0/vector_stores/chroma.py:145-163](), [tests/vector_stores/test_chroma.py:52-76]()

---

## 7. Platform vs OSS Constraints

- **Mem0 Platform API**: Enforces a strict allow-list for top-level filter keys (`user_id`, `agent_id`, `app_id`, `run_id`, `created_at`, `updated_at`, `timestamp`, `expiration_date`, `categories`, `metadata`, `keywords`, `memory_ids`) [docs/platform/features/v2-memory-filters.mdx:63-65](). Unknown keys return a `400` validation error. The platform API does not support `nin`.
- **Open Source SDK**: Permits arbitrary metadata keys without schema enforcement and supports advanced extensions like `nin` [docs/platform/platform-vs-oss.mdx:86-86]().

Sources: [docs/platform/features/v2-memory-filters.mdx:63-65](), [docs/platform/platform-vs-oss.mdx:85-86]()

---

# Page: Batch, Decay and Expiration

# Batch, Decay and Expiration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [mem0-ts/src/oss/README.md](mem0-ts/src/oss/README.md)
- [mem0-ts/src/oss/examples/basic.ts](mem0-ts/src/oss/examples/basic.ts)
- [mem0-ts/src/oss/examples/utils/test-utils.ts](mem0-ts/src/oss/examples/utils/test-utils.ts)
- [mem0-ts/src/oss/src/memory/memory.types.ts](mem0-ts/src/oss/src/memory/memory.types.ts)
- [mem0-ts/src/oss/src/utils/expiration.ts](mem0-ts/src/oss/src/utils/expiration.ts)

</details>



This page documents advanced memory control mechanisms: bulk batch operations (`batch_update`/`batch_delete`), search-time memory decay ranking, expiration date management (`expirationDate`), and temporal timestamp features. These features provide granular control over memory lifecycle, relevance scoring, and bulk data manipulation across both the Mem0 Platform API and open-source SDKs [docs/migration/oss-to-platform.mdx:1-30]().

---

## 1. Overview of Advanced Controls

Mem0 provides several advanced subsystems to manage memory lifecycle and retrieval quality:
- **Batch Operations**: Bulk update and delete capabilities on the managed platform to minimize network round-trips (`batch_update`, `batch_delete`) [docs/api-reference.mdx:40-46]().
- **Memory Decay**: A soft ranking bias applied at search time that dynamically scales relevance scores based on access frequency and recency (`decay` project toggle) [docs/platform/features/memory-decay.mdx:1-35]().
- **Expiration Management**: Automatic tracking of memory validity via `expirationDate` fields and `showExpired` retrieval controls [mem0-ts/src/oss/src/memory/memory.types.ts:10-46]().
- **Timestamp / Temporal Features**: Custom Unix epoch timestamps (`timestamp`) for historical data ingestion and chronological accuracy [docs/platform/advanced-memory-operations.mdx:1-15]().

Sources: [docs/migration/oss-to-platform.mdx:1-30](), [docs/api-reference.mdx:40-46](), [docs/platform/features/memory-decay.mdx:1-35](), [mem0-ts/src/oss/src/memory/memory.types.ts:10-46](), [docs/platform/advanced-memory-operations.mdx:1-15]()

---

## 2. Batch Operations

Batch operations enable bulk modifications to multiple memories in a single request, reducing API overhead from $N$ individual calls down to 1.

### Architecture and Request Flow

The following diagram bridges natural language requests to code entities in the client and API layers, mapping user intents directly to execution methods.

**Diagram: Batch Operation Sequence and Code Entities**
```mermaid
sequenceDiagram
    participant NL as "User Batch Request"
    participant Client as "MemoryClient [mem0/client/main.py]"
    participant API as "Platform API [api.mem0.ai]"
    participant Storage as "VectorStoreBase [mem0/vector_stores/base.py]"
    
    Note over NL,Storage: "BATCH UPDATE EXECUTION"
    NL->>Client: "batch_update([{id, text}])"
    Client->>API: "PUT /v1/batch/"
    API->>Storage: "update(memory_id, new_data)"
    API-->>Client: "{message: 'success'}"
    
    Note over NL,Storage: "BATCH DELETE EXECUTION"
    NL->>Client: "batch_delete([{id}])"
    Client->>API: "DELETE /v1/batch/"
    API->>Storage: "delete(memory_id)"
    API-->>Client: "{message: 'success'}"
```
Sources: [docs/api-reference.mdx:40-46](), [docs/platform/advanced-memory-operations.mdx:1-20]()

### Client Component Relationships

**Diagram: SDK Batch Component Mapping**
```mermaid
graph TB
    subgraph CodeSpace ["Code Entity Space"]
        MemoryClientClass["MemoryClient [mem0/client/main.py]"]
        BatchUpdate["batch_update()"]
        BatchDelete["batch_delete()"]
        HTTPClient["httpx.Client"]
    end
    
    subgraph ServerSpace ["Server & Storage Space"]
        PutEndpoint["PUT /v1/batch/"]
        DeleteEndpoint["DELETE /v1/batch/"]
    end
    
    BatchUpdate --> HTTPClient
    BatchDelete --> HTTPClient
    HTTPClient --> PutEndpoint
    HTTPClient --> DeleteEndpoint
    MemoryClientClass --> BatchUpdate
    MemoryClientClass --> BatchDelete
```
Sources: [docs/api-reference.mdx:40-46](), [docs/platform/advanced-memory-operations.mdx:1-20]()

### Method Signatures

Python synchronous and asynchronous clients expose `batch_update` and `batch_delete` for handling bulk modifications [docs/api-reference.mdx:40-46]().

Sources: [docs/api-reference.mdx:40-46](), [docs/platform/advanced-memory-operations.mdx:1-20]()

---

## 3. Memory Decay Ranking

Memory Decay provides a soft ranking bias at search time, gently dampening stale memories while boosting frequently accessed or recently used ones [docs/platform/features/memory-decay.mdx:1-10].

### Mechanics and Scaling Factors
Decay computes a scaling factor between `0.3×` and `1.5×` based on access history and multiplies it into the candidate search score [docs/platform/features/memory-decay.mdx:25-35]:

| Memory State | Scaling Factor | Ranking Effect |
|---|---|---|
| Just accessed | ≈ **1.5×** | Strong boost |
| Touched today | 1.2 – 1.4× | Mild boost |
| Idle for a few days | 0.6 – 1.0× | Mild dampening |
| Idle for weeks | 0.4 – 0.6× | Stronger dampening |
| Idle for months/years | ≈ **0.3×** | Floor (never lower) |

Sources: [docs/platform/features/memory-decay.mdx:27-34]()

### Pipeline Execution
1. **Candidate Expansion**: Widens the candidate pool (`top_k × 3`, floor of 50) [docs/platform/features/memory-decay.mdx:37-39].
2. **Score Scaling**: Multiplies raw vector score by the decay scaling factor [docs/platform/features/memory-decay.mdx:40-41].
3. **Reordering**: Sorts candidates on the adjusted product [docs/platform/features/memory-decay.mdx:42-43].
4. **Clamping & Truncation**: Clamps public `score` to `[0, 1]` and truncates to requested `top_k` [docs/platform/features/memory-decay.mdx:44-45].

Sources: [docs/platform/features/memory-decay.mdx:37-45]()

---

## 4. Expiration Date Handling

Memories can be assigned an expiration date (`expirationDate`) formatted as `YYYY-MM-DD` [mem0-ts/src/oss/src/memory/memory.types.ts:15-16].

### Option Interfaces (TypeScript / Python)
Options governing expiration during addition, updating, and searching are defined across core typing modules [mem0-ts/src/oss/src/memory/memory.types.ts:10-46]:

```typescript
// mem0-ts/src/oss/src/memory/memory.types.ts:10-46
export interface AddMemoryOptions extends Entity {
  metadata?: Record<string, any>;
  filters?: SearchFilters;
  infer?: boolean;
  timestamp?: number | string | Date | null;
  expirationDate?: string | null;
}

export interface UpdateMemoryOptions {
  text?: string;
  metadata?: Record<string, any>;
  expirationDate?: string | null;
}

export interface SearchMemoryOptions {
  topK?: number;
  filters?: SearchFilters;
  threshold?: number;
  explain?: boolean;
  referenceDate?: number | string | Date | null;
  rerank?: boolean;
  showExpired?: boolean; // Defaults to false
}
```
Sources: [mem0-ts/src/oss/src/memory/memory.types.ts:10-46]()

- **`expirationDate`**: When set, filters out memories whose expiration date is prior to the search reference date, unless `showExpired: true` is passed [mem0-ts/src/oss/src/memory/memory.types.ts:44-46].
- **Clearing Expiration**: Passing `expirationDate: null` in `update()` removes the expiration constraint [mem0-ts/src/oss/src/memory/memory.types.ts:29-30].

Sources: [mem0-ts/src/oss/src/memory/memory.types.ts:10-46]()

---

## 5. Timestamp and Temporal Features

To maintain historical accuracy and ingest past logs correctly, Mem0 supports custom timestamps [docs/platform/advanced-memory-operations.mdx:1-15].

### Usage and Format
Users can pass a Unix epoch timestamp (integer seconds since January 1, 1970 UTC) or date string during memory ingestion [mem0-ts/src/oss/src/memory/memory.types.ts:14]:

```python
# Example Python add with custom timestamp
unix_timestamp = int(five_days_ago.timestamp())
client.add(messages, user_id="user1", timestamp=unix_timestamp)
```
Sources: [mem0-ts/src/oss/src/memory/memory.types.ts:14](), [docs/platform/advanced-memory-operations.mdx:1-20]()

- **Chronological Ordering**: Ensures migrated or backfilled data reflects actual event timing rather than ingestion time.
- **Reference Date Matching**: Search queries can specify `referenceDate` to evaluate temporal proximity and expiration boundaries correctly [mem0-ts/src/oss/src/memory/memory.types.ts:38]().

Sources: [mem0-ts/src/oss/src/memory/memory.types.ts:38](), [docs/platform/advanced-memory-operations.mdx:1-20]()

---

# Page: Self-Hosted Server

# Self-Hosted Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/open-source/features/rest-api.mdx](docs/open-source/features/rest-api.mdx)
- [server/.env.example](server/.env.example)
- [server/Dockerfile](server/Dockerfile)
- [server/Makefile](server/Makefile)
- [server/README.md](server/README.md)
- [server/dashboard/src/app/(root)/dashboard/memories/page.tsx](server/dashboard/src/app/(root)/dashboard/memories/page.tsx)
- [server/main.py](server/main.py)
- [server/requirements.txt](server/requirements.txt)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_params.py](tests/test_server_params.py)

</details>



The purpose of this page is to document the Mem0 self-hosted FastAPI server, which exposes the full suite of Mem0 memory operations over HTTP, complete with a Next.js dashboard, robust authentication, and containerized deployment [server/README.md:1-3](). As a parent page, this document provides a high-level overview of the server architecture and links out to detailed child pages for setup, security, and dashboard usage.

---

## Overview and System Architecture

The Mem0 self-hosted server combines the core Mem0 Python library with a production-grade FastAPI web service and a Next.js management dashboard [server/README.md:1-3](). It is designed for multi-tenant environments, utilizing PostgreSQL with `pgvector` for vector storage and SQLite for audit and history tracking [server/main.py:108-118]().

### Diagram: Server Entity Architecture
```mermaid
graph TD
    Client["Client App"] -->|"HTTP Request /memories"| FastAPIApp["FastAPIApp (server/main.py)"]
    AdminUser["Admin User"] -->|"JWT Session"| NextDashboard["NextDashboard (server/dashboard)"]
    
    subgraph ServerMain ["server/main.py"]
        FastAPIApp --> AuthR["auth_router (server/routers/auth.py)"]
        FastAPIApp --> ApiKeyR["api_keys_router (server/routers/api_keys.py)"]
        FastAPIApp --> StateMgr["server_state.py"]
    end

    subgraph MemoryCore ["Core Logic"]
        StateMgr --> MemClass["Memory (mem0.Memory)"]
    end

    subgraph StorageBackends ["Storage Layer"]
        MemClass --> PGVector["PostgreSQL (pgvector)"]
        MemClass --> SQLiteHist["HistoryDB (HISTORY_DB_PATH)"]
        AuthR --> SQLAlchemyDB["SessionLocal (server/db.py)"]
    end
```
Sources: [server/main.py:8-36](), [server/main.py:169-173]()

---

## Server Components and Routing

The FastAPI server maps standard CRUD operations directly to the underlying `mem0` library's `Memory` class methods [server/main.py:180-188](), [server/server_state.py:30-36](). Incoming requests are validated using Pydantic models before being dispatched to the core memory instance.

### Diagram: API Route to Memory Class Mapping
```mermaid
graph LR
    subgraph FastAPIEndpoints ["FastAPI Endpoints (server/main.py)"]
        R1["POST /memories"]
        R2["POST /search"]
        R3["GET /memories/{id}"]
        R4["GET /memories"]
        R5["POST /reset"]
    end

    subgraph PydanticModels ["Request Models (server/main.py)"]
        S1["MemoryCreate"]
        S2["SearchRequest"]
        S3["MemoryUpdate"]
    end

    subgraph CoreMethods ["Memory Class Methods (mem0.Memory)"]
        M1["add()"]
        M2["search()"]
        M3["get()"]
        M4["get_all()"]
        M5["reset()"]
    end

    R1 --> S1 --> M1
    R2 --> S2 --> M2
    R3 --> M3
    R4 --> M4
    R5 --> M5
```
Sources: [server/main.py:180-188](), [tests/test_server_params.py:63-154](), [server/server_state.py:30-36]()

---

## Child Pages

### [Server Setup and Deployment](#12.1)
Covers server bootstrap procedures using `make bootstrap`, Docker Compose orchestration, Makefile targets, Alembic database migrations, and environment configuration [server/README.md:23-30](), [server/Makefile:1-10](). It details how to configure the PostgreSQL and `pgvector` backend alongside initial admin registration [docs/open-source/features/rest-api.mdx:41-66]().
*For details, see [Server Setup and Deployment](#12.1).*

### [Server API, Auth and Security](#12.2)
Explains the FastAPI routers (memories, entities, requests, auth), JWT dashboard authentication, per-user API key management, the `AUTH_DISABLED` flag for local development, rate limiting, and structured error handling [server/main.py:148-153](), [server/auth.py:8-8](), [docs/open-source/features/rest-api.mdx:127-138]().
*For details, see [Server API, Auth and Security](#12.2).*

### [Server Dashboard](#12.3)
Documents the Next.js dashboard located in `server/dashboard`. It covers live request logs for auditing via `RequestLog` models, the memory browser, entity management, and runtime configuration overrides for LLM and embedder providers [server/README.md:109-119](), [server/dashboard/src/app/(root)/dashboard/memories/page.tsx:33-54]().
*For details, see [Server Dashboard](#12.3).*

Sources: [server/README.md:1-119](), [docs/open-source/features/rest-api.mdx:41-138]()

---

## Key Environment Variables

Server behavior is controlled by environment variables loaded during bootstrap [server/.env.example:1-34]().

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `ADMIN_API_KEY` | Legacy master key for programmatic access | None |
| `JWT_SECRET` | Secret used to sign dashboard session tokens | Required |
| `AUTH_DISABLED` | Bypasses all security (Local development only) | `false` |
| `POSTGRES_HOST` | Host for the `pgvector` database | `postgres` |
| `MEM0_TELEMETRY` | Opt-in/out of anonymous usage telemetry | `true` |
| `MEM0_DEFAULT_LLM_MODEL` | Default LLM model version | `gpt-5-mini` |

Sources: [server/main.py:90-119](), [server/.env.example:15-31]()

---

# Page: Server Setup and Deployment

# Server Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration/server-pgvector-upgrade.mdx](docs/migration/server-pgvector-upgrade.mdx)
- [docs/open-source/features/rest-api.mdx](docs/open-source/features/rest-api.mdx)
- [server/.env.example](server/.env.example)
- [server/Dockerfile](server/Dockerfile)
- [server/Makefile](server/Makefile)
- [server/README.md](server/README.md)
- [server/auth.py](server/auth.py)
- [server/dashboard/src/app/(root)/dashboard/memories/page.tsx](server/dashboard/src/app/(root)/dashboard/memories/page.tsx)
- [server/docker-compose.yaml](server/docker-compose.yaml)
- [server/main.py](server/main.py)
- [server/requirements.txt](server/requirements.txt)
- [server/routers/auth.py](server/routers/auth.py)
- [server/routers/entities.py](server/routers/entities.py)
- [server/routers/requests.py](server/routers/requests.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_params.py](tests/test_server_params.py)

</details>



This page documents the server bootstrap process, Docker Compose orchestration, Makefile targets, Alembic migrations, and environment configuration for the Mem0 self-hosted FastAPI server (`server/main.py`). The server exposes a RESTful interface to all Mem0 memory operations alongside a built-in Next.js dashboard (`server/docker-compose.yaml`).

Sources: `[server/main.py:1-48]()`, `[server/docker-compose.yaml:1-76]()`

---

## 1. System Architecture

The Mem0 server relies on a FastAPI backend (`server/main.py`), a PostgreSQL vector database with `pgvector` (`server/docker-compose.yaml`), and the underlying `mem0.Memory` core library (`[server/main.py:120-139]()`).

### Data Flow and Code Entity Mapping
The following diagram maps incoming requests from natural language concepts to concrete code entities in the server and core pipeline, bridging natural language intent with precise code symbols.

**Diagram: Request Flow to Memory Operations**
```mermaid
graph TD
    Client["HTTP Client"] -- "POST /memories" --> Main["server/main.py:MemoryCreate"]
    Main -- "Depends(verify_auth)" --> Auth["server/auth.py:verify_auth"]
    Main -- "get_memory_instance()" --> State["server/server_state.py:get_memory_instance"]
    State -- "Memory.from_config()" --> Core["mem0.Memory"]
    Core -- "extract_facts()" --> LLM["LLM Provider (OpenAI/Anthropic)"]
    Core -- "vector_store.add()" --> PG["pgvector (PostgreSQL)"]
    Main -- "log_request()" --> DB["server/db.py:RequestLog"]

    subgraph "Server Logic Space"
        Main
        Auth
        State
    end

    subgraph "Core Entity Space"
        Core
    end
```
Sources: `[server/main.py:180-190]()`, `[server/server_state.py:30-36]()`, `[server/auth.py:144-175]()`

---

## 2. Deployment Models

The server is designed for containerized execution via Docker and Docker Compose, supporting both development and production environments.

### 2.1 Docker Compose Setup
The containerized stack (`server/docker-compose.yaml`) orchestrates three core services:
1.  `mem0`: The FastAPI application service running via `uvicorn` and executing `alembic upgrade head` before serving requests `[server/docker-compose.yaml:4-31]()`.
2.  `postgres`: The PostgreSQL 17 container using the `pgvector/pgvector:pg17` image for vector storage and retrieval `[server/docker-compose.yaml:32-51]()`.
3.  `mem0-dashboard`: The Next.js frontend application providing the management UI, connecting internally to the API service `[server/docker-compose.yaml:52-70]()`.

Sources: `[server/docker-compose.yaml:1-76]()`

### 2.2 Makefile Commands
Administrative workflows are encapsulated in the project `Makefile` (`server/Makefile`):

| Command | Action / Description |
| :--- | :--- |
| `make bootstrap` | Starts the Docker stack, waits for health checks, provisions an admin account, and outputs the initial API key `[server/README.md:27-30]()`. |
| `make up` | Starts the containerized stack in detached mode `[server/README.md:67-69]()`. |
| `make down` | Stops and removes the running containers `[server/README.md:55-56]()`. |
| `make clean` | Stops containers and purges all volumes, including persistent database storage `[server/README.md:58-60]()`. |
| `make reset-admin-password` | Overrides or resets an administrator password directly from the host `[server/README.md:82-87]()`. |
| `make prune-logs` | Purges historical request logs based on `REQUEST_LOG_RETENTION_DAYS` `[server/README.md:96-99]()`. |

Sources: `[server/README.md:23-101]`, `[server/Makefile:1-62]()`

---

## 3. Environment Configuration

The server environment is driven by configuration variables mapped in `server/.env.example` and parsed inside `server/main.py`.

### 3.1 Core Configuration Variables
The server merges runtime overrides with the `DEFAULT_CONFIG` dictionary defined in `server/main.py`:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | Primary API key for LLM and Embedder integrations `[server/main.py:115-115]()`. | Required |
| `POSTGRES_HOST` | Hostname pointing to the pgvector instance `[server/main.py:108-108]()`. | `postgres` |
| `POSTGRES_PASSWORD` | Password for PostgreSQL authentication; mandatory for container startup `[server/docker-compose.yaml:40-40]()`. | Required |
| `JWT_SECRET` | Cryptographic secret for signing dashboard session tokens `[server/main.py:90-94]()`. | Required |
| `ADMIN_API_KEY` | Legacy master API key for administrative client calls `[server/main.py:98-103]()`. | Optional |
| `AUTH_DISABLED` | When set to `true`, bypasses authentication (restricted to local dev) `[server/main.py:96-97]()`. | `false` |
| `MEM0_DEFAULT_LLM_MODEL` | Default language model used for fact extraction `[server/main.py:117-117]()`. | `gpt-5-mini` |
| `MEM0_DEFAULT_EMBEDDER_MODEL` | Default embedding model identifier `[server/main.py:118-118]()`. | `text-embedding-3-small` |

Sources: `[server/main.py:106-139]`, `[server/.env.example:1-34]`, `[server/README.md:5-9]()`

---

## 4. Server Bootstrap and State Initialization

The server lifecycle follows a strict bootstrap sequence coordinated across several modules.

### 4.1 Initialization Sequence
1.  **Environment Loading**: Configuration variables are loaded via `load_dotenv()` `[server/main.py:43-43]()`.
2.  **Logging and Request ID Setup**: Request ID middleware and logging formats are configured via `install_request_id_logging()` `[server/main.py:45-46]()`.
3.  **Telemetry Reporting**: An initialization status event is dispatched via `telemetry.log_status()` `[server/main.py:106-106]()`.
4.  **State Initialization**: `initialize_state(DEFAULT_CONFIG)` sets up the global `Memory` instance and `set_session_factory(SessionLocal)` binds the relational database session `[server/main.py:142-143]()`.
5.  **FastAPI Application Setup**: CORS middleware and API routers (`auth_router`, `api_keys_router`, `entities_router`, `requests_router`) are registered `[server/main.py:146-172]()`.

### 4.2 Code Entity Interaction
The relationship between application bootstrap, database session management, and state initialization is illustrated below, mapping system concepts to specific code symbols.

**Diagram: Server Initialization Entities**
```mermaid
classDiagram
    class FastAPI_App {
        +"server/main.py"
        +app: FastAPI
        +include_router(auth_router)
    }
    class ServerState {
        +"server/server_state.py"
        +initialize_state(config)
        +get_memory_instance()
    }
    class DB_Manager {
        +"server/db.py"
        +SessionLocal
    }
    class Memory_Core {
        +"mem0.Memory"
        +from_config()
    }

    FastAPI_App --> ServerState : "calls initialize_state()"
    ServerState --> Memory_Core : "instantiates via from_config()"
    FastAPI_App --> DB_Manager : "uses SessionLocal for logs"
```
Sources: `[server/main.py:141-172]`, `[server/server_state.py:30-36]()`

---

## 5. Deployment Validation and Migrations

### 5.1 Health Checks and Validation
Container health is monitored via Docker healthchecks. The `postgres` service evaluates readiness via `pg_isready` `[server/docker-compose.yaml:41-45]()`, while `mem0-dashboard` queries its internal health route `[server/docker-compose.yaml:65-69]()`. Startup validation also verifies that database users and keys are configured correctly `[server/main.py:66-88]()`.

### 5.2 Production Readiness Guidelines
- **Process Management**: Run `uvicorn` behind a robust process manager such as `systemd`, Supervisor, or PM2 `[docs/open-source/features/rest-api.mdx:117-119]()`.
- **Security Configuration**: Ensure `AUTH_DISABLED` remains `false` in production and supply a cryptographically secure `JWT_SECRET` generated via `openssl rand -base64 48` `[server/main.py:90-94]()`.
- **Log Maintenance**: Schedule regular executions of `make prune-logs` controlled by `REQUEST_LOG_RETENTION_DAYS` to manage `request_logs` table growth `[server/README.md:93-101]()`.

### 5.3 Database Migrations and PGVector Upgrade
The server uses Alembic for database schema management (`alembic upgrade head`) `[server/docker-compose.yaml:21-21]()`. For deployments upgrading from older PostgreSQL versions to the official `pgvector/pgvector:pg17` image, data files are incompatible across major versions `[server/README.md:140-167]()`. Administrators must perform a `pg_dumpall` backup prior to updating the container stack and wiping the persistent volume `[server/README.md:168-196]()`.

Sources: `[server/main.py:66-103]()`, `[server/docker-compose.yaml:21-69]()`, `[server/README.md:140-196]()`, `[docs/open-source/features/rest-api.mdx:117-119]()`

---

# Page: Server API, Auth and Security

# Server API, Auth and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration/server-pgvector-upgrade.mdx](docs/migration/server-pgvector-upgrade.mdx)
- [docs/open-source/features/rest-api.mdx](docs/open-source/features/rest-api.mdx)
- [server/.env.example](server/.env.example)
- [server/Dockerfile](server/Dockerfile)
- [server/Makefile](server/Makefile)
- [server/README.md](server/README.md)
- [server/auth.py](server/auth.py)
- [server/dashboard/src/app/(root)/dashboard/memories/page.tsx](server/dashboard/src/app/(root)/dashboard/memories/page.tsx)
- [server/docker-compose.yaml](server/docker-compose.yaml)
- [server/main.py](server/main.py)
- [server/routers/auth.py](server/routers/auth.py)
- [server/routers/entities.py](server/routers/entities.py)
- [server/routers/requests.py](server/routers/requests.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_params.py](tests/test_server_params.py)

</details>



This page explains the FastAPI application structure, API routers (`memories`, `entities`, `requests`, `auth`), dashboard JWT authentication, per-user and legacy API keys, `AUTH_DISABLED` behaviors, IP-based rate limiting, and structured error handling with request ID tracing in the Mem0 self-hosted server.

---

## 1. FastAPI Application and Routers Architecture

The Mem0 self-hosted server is built with FastAPI in `server/main.py`. It initializes the global `FastAPI` application instance (`app`), configures middleware (CORS, error handlers, request ID logging), and mounts modular routers.

### Router Modules
- **`auth_router` (`server/routers/auth.py`)**: Manages user registration, login, token refresh, profile updates, and password changes [server/routers/auth.py:26-214]().
- **`api_keys_router` (`server/routers/api_keys.py`)**: Handles creation, listing, and revocation of per-user programmatic API keys (`m0sk_...`).
- **`entities_router` (`server/routers/entities.py`)**: Exposes endpoints for managing user/agent/run entities and cascading deletions.
- **`requests_router` (`server/routers/requests.py`)**: Provides access to the system audit request logs.
- **Core Memory Routes (`server/main.py`)**: Inline FastAPI routes for memory CRUD operations (`POST /memories`, `GET /memories`, `GET /memories/{id}`, `PUT /memories/{id}`, `DELETE /memories/{id}`), search (`POST /search`), configuration (`POST /configure`), and reset (`POST /reset`) [server/main.py:146-173]().

### Router Mounting Diagram
```mermaid
graph TD
    App["FastAPI app (server/main.py)"] --> AuthR["auth_router (/auth)"]
    App --> APIKeysR["api_keys_router (/api-keys)"]
    App --> EntitiesR["entities_router (/entities)"]
    App --> RequestsR["requests_router (/requests)"]
    App --> CoreMem["Core Endpoints (/memories, /search, /configure, /reset)"]

    AuthR --> AuthImpl["server/routers/auth.py"]
    APIKeysR --> APIKeysImpl["server/routers/api_keys.py"]
    EntitiesR --> EntitiesImpl["server/routers/entities.py"]
    RequestsR --> RequestsImpl["server/routers/requests.py"]
```
Sources: [server/main.py:25-28](), [server/main.py:169-172](), [server/routers/auth.py:26-26]()

---

## 2. Authentication Overview and Precedence

The server enforces a "secure by default" posture. Authentication logic is centralized in `server/auth.py` and applied via FastAPI dependencies (`verify_auth`, `require_auth`) in `server/main.py` [server/main.py:8-19]().

### Evaluation Precedence
1. **`AUTH_DISABLED` Flag**: If set to `true`, all security checks are bypassed (restricted to local development) [server/main.py:95-96]().
2. **Bearer JWT**: Used for interactive dashboard sessions via the `Authorization: Bearer <token>` header [server/main.py:149-152]().
3. **Per-User API Key**: Programmatic access via the `X-API-Key: m0sk_...` header, scoped to an individual user [server/auth.py:159-165]().
4. **Legacy Admin API Key**: Global administrative override using the `ADMIN_API_KEY` environment variable [server/main.py:97-103]().

### Request Authentication Flow
```mermaid
graph TD
    Req["Incoming Request"] --> ChkDis{"AUTH_DISABLED == true?"}
    ChkDis -- "Yes" --> Proc["Process Request via verify_auth()"]
    ChkDis -- "No" --> ChkHead{"Auth Header Present?"}
    
    ChkHead -- "Authorization: Bearer <JWT>" --> ValJWT["_resolve_user_from_jwt()"]
    ValJWT -- "Valid" --> Proc
    ValJWT -- "Invalid/Expired" --> Err401["HTTPException 401 Unauthorized"]
    
    ChkHead -- "X-API-Key: m0sk_..." --> LookupKey["_resolve_user_from_api_key()"]
    LookupKey -- "Found & Active" --> Proc
    LookupKey -- "Not Found" --> ChkAdmin{"compare_digest(ADMIN_API_KEY)"}
    
    ChkAdmin -- "Yes" --> Proc
    ChkAdmin -- "No" --> Err401
    
    ChkHead -- "None" --> Err401
```
Sources: [server/main.py:8-19](), [server/main.py:89-103](), [server/auth.py:144-176]()

---

## 3. JWT-Based Dashboard Authentication

Interactive sessions are managed through `server/routers/auth.py` [server/main.py:169](). 

### Core Components
- **`JWT_SECRET`**: Required environment variable used to sign tokens. The server raises a `RuntimeError` on startup if unset while auth is enabled [server/main.py:89-93]().
- **Access Tokens**: Short-lived (30 minutes) JWTs containing user ID (`sub`), role (`role`), expiration (`exp`), and type (`type: "access"`) generated by `create_access_token` [server/auth.py:57-60]().
- **Refresh Tokens**: Long-lived (30 days) tokens stored as JTIs in the `RefreshTokenJti` database table. These support atomic consumption via `consume_refresh_jti` to prevent replay attacks [server/auth.py:63-95]().

| Endpoint | Function | Description |
| :--- | :--- | :--- |
| `POST /auth/register` | `register` | Creates the first admin account. Returns `403` if any user already exists [server/routers/auth.py:94-122](). |
| `POST /auth/login` | `login` | Validates credentials against bcrypt hashes, updates `last_login_at`, and returns token pairs [server/routers/auth.py:125-141](). |
| `POST /auth/refresh` | `refresh` | Exchanges a valid refresh token for a new access token [server/routers/auth.py:144-164](). |
| `POST /auth/change-password` | `change_password` | Updates the authenticated user's password [server/routers/auth.py:197-214](). |

Sources: [server/main.py:89-93](), [server/auth.py:17-95](), [server/routers/auth.py:94-214]()

---

## 4. API Key Management

Programmatic access relies on `X-API-Key` headers managed through `api_keys_router` [server/main.py:170]().

### Per-User API Keys
- **Generation**: Created via `secrets.token_urlsafe(32)` with an `m0sk_` prefix in `generate_api_key()` [server/auth.py:38-44]().
- **Storage**: Only the 12-character prefix (`key_prefix`) and a bcrypt hash (`key_hash`) are stored in the database [server/auth.py:42-43]().
- **Resolution**: `_resolve_user_from_api_key` looks up candidate keys by prefix, verifies the hash, updates `last_used_at`, and returns the owning `User` [server/auth.py:126-141]().

### Legacy Admin API Key
The `ADMIN_API_KEY` environment variable provides backward compatibility without requiring a database user record.
- **Validation**: Compared using `secrets.compare_digest` to prevent timing attacks [server/auth.py:160-162]().
- **Warning**: If length is less than `MIN_KEY_LENGTH` (16 chars), a startup warning is logged [server/main.py:48-102]().

Sources: [server/main.py:48-102](), [server/auth.py:38-165]()

---

## 5. Rate Limiting

The application uses `slowapi` (`server/rate_limit.py`) to enforce per-IP rate limits on sensitive endpoints such as authentication routes, preventing brute-force attacks.

- **`register`**: Limited to `5/minute` [server/routers/auth.py:95]().
- **`login`**: Limited to `10/minute` [server/routers/auth.py:126]().
- **`refresh`**: Limited to `20/minute` [server/routers/auth.py:145]().
- **Exception Handler**: `RateLimitExceeded` exceptions are caught by `_rate_limit_exceeded_handler` [server/main.py:37-38]() and returned as `429 Too Many Requests`.

Sources: [server/main.py:24](), [server/main.py:37-38](), [server/routers/auth.py:95-145]()

---

## 6. Error Handling and Request ID Tracing

Structured error handling and request tracing are implemented in `server/errors.py` and `server/main.py`.

- **Request ID Tracking**: `install_request_id_logging()` assigns a unique request ID to every incoming request via `request_id_var` and injects it into log records (`%(request_id)s`) [server/main.py:11-18](), [server/main.py:45-46]().
- **Upstream Errors**: `UpstreamError` exceptions and their associated handler `upstream_error_handler` manage failures when calling external LLM or vector store providers [server/main.py:11-18](), [server/main.py:159]().
- **Validation Errors**: Mem0 validation errors (`Mem0ValidationError`) and FastAPI validation errors return descriptive JSON responses with specific error codes.

Sources: [server/main.py:11-18](), [server/main.py:45-46](), [server/main.py:159]()

---

## 7. Security Environment Variables

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `JWT_SECRET` | None | Secret key for signing JWT tokens. Required if `AUTH_DISABLED` is false [server/main.py:89-93](). |
| `ADMIN_API_KEY` | None | Global administrative API key for legacy support [server/main.py:97-103](). |
| `AUTH_DISABLED` | `false` | Bypasses all authentication for local development [server/main.py:96-97](), [server/.env.example:17-18](). |
| `DASHBOARD_URL` | `http://localhost:3000` | Restricted CORS origin for dashboard integration [server/main.py:160-167](). |
| `MEM0_TELEMETRY` | `true` | Anonymous usage telemetry toggle [server/main.py:106](), [server/.env.example:27-30](). |

Sources: [server/main.py:89-167](), [server/.env.example:1-34]()

---

# Page: Server Dashboard

# Server Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/open-source/features/rest-api.mdx](docs/open-source/features/rest-api.mdx)
- [examples/mem0-demo/package.json](examples/mem0-demo/package.json)
- [integrations/vercel-ai-sdk/package.json](integrations/vercel-ai-sdk/package.json)
- [integrations/vercel-ai-sdk/pnpm-lock.yaml](integrations/vercel-ai-sdk/pnpm-lock.yaml)
- [integrations/vercel-ai-sdk/pnpm-workspace.yaml](integrations/vercel-ai-sdk/pnpm-workspace.yaml)
- [server/.env.example](server/.env.example)
- [server/Dockerfile](server/Dockerfile)
- [server/Makefile](server/Makefile)
- [server/README.md](server/README.md)
- [server/dashboard/package.json](server/dashboard/package.json)
- [server/dashboard/pnpm-lock.yaml](server/dashboard/pnpm-lock.yaml)
- [server/dashboard/pnpm-workspace.yaml](server/dashboard/pnpm-workspace.yaml)
- [server/dashboard/src/app/(root)/dashboard/memories/page.tsx](server/dashboard/src/app/(root)/dashboard/memories/page.tsx)
- [server/main.py](server/main.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_params.py](tests/test_server_params.py)

</details>



The Mem0 self-hosted server includes a built-in Next.js dashboard located in `server/dashboard` [server/dashboard/package.json:1-84]() for visual memory management, request auditing, and system configuration. This dashboard interfaces with the FastAPI backend (`server/main.py`) to provide a user-friendly layer over core memory operations [server/main.py:1-40]().

## Overview and Purpose

The Server Dashboard is designed for developers and operators to monitor the memory layer in real-time. It provides visibility into how memories are extracted, stored, and retrieved, which is critical for debugging agent behavior and ensuring data quality in self-hosted deployments.

### Key Features
*   **Request Logs**: Live audit log of API calls including method, path, status, and latency [server/main.py:59-60]().
*   **Memory Browser**: Browse memories and filter by user ID, including support for advanced parameters like `top_k` and `threshold` [server/main.py:180-188](), [tests/test_server_params.py:62-114]().
*   **Entity Management**: List and manage `user_id`, `agent_id`, and `run_id` entities, including cascade-deletion of associated memories [server/main.py:27-27]().
*   **API Key Management**: Create, label, and revoke per-user keys via the `api_keys` router [server/main.py:25-25]().
*   **Configuration UI**: Hot-reload system settings for LLMs and embedders [server/main.py:31-36]().

Sources: [server/main.py:22-60](), [tests/test_server_params.py:62-114](), [server/dashboard/package.json:1-84]()

## Architecture and Data Flow

The dashboard is a separate frontend application built with Next.js (typically running on port `3000`) that communicates with the FastAPI server (typically running on port `8888`) [server/main.py:146-167](). The dashboard utilizes a modern stack including Radix UI for components and Redux Toolkit for state management [server/dashboard/package.json:14-38]().

### System Component Relationship

The following diagram illustrates how the Dashboard interacts with the server's internal routers and the underlying storage backends, mapping user-facing abstractions directly to codebase entities.

**Dashboard-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Dashboard_Space"
        UI["NextServer"]
        Store["ReduxToolkitStore"]
        MemoryPage["DashboardMemoriesPage"]
    end

    subgraph "Server_Space"
        Router["FastAPIApp"]
        AuthR["server.routers.auth.router"]
        KeysR["server.routers.api_keys.router"]
        EntR["server.routers.entities.router"]
        ReqR["server.routers.requests.router"]
        State["server.server_state.get_memory_instance"]
    end

    subgraph "Storage_Space"
        PG["PostgresPgvectorStore"]
        SQLite["server.db.SessionLocal"]
    end

    UI -- "JWT_Auth" --> AuthR
    UI -- "X-API-Key" --> KeysR
    UI -- "GET /requests" --> ReqR
    UI -- "GET /entities" --> EntR
    Router -- "calls" --> State
    State -- "queries" --> PG
    ReqR -- "queries" --> SQLite
    UI -- "uses" --> Store
```
Sources: [server/main.py:25-36](), [server/main.py:108-139](), [server/dashboard/package.json:14-38]()

## Core Dashboard Modules

### 1. Request Logs
The dashboard provides a detailed audit log of every request processed by the server. This is powered by the `RequestLog` model and the `requests` router [server/main.py:22-28]().

*   **Exclusions**: To keep logs clean, certain paths like `/api/health`, `/docs`, and `/openapi.json` are excluded via `SKIPPED_REQUEST_LOG_PATHS`. Additionally, paths prefixed with `/requests` are skipped to avoid recursive logging [server/main.py:59-60]().
*   **Implementation**: Each request is assigned a unique `request_id` via `new_request_id()` and tracked through the `request_id_var` ContextVar to ensure logs are traceable across asynchronous tasks [server/main.py:11-18]().

Sources: [server/main.py:11-60]()

### 2. Memory Browser and Entity Management
The browser allows users to perform `search` and `get_all` operations visually. It supports the full range of parameters available in the SDK [server/main.py:180-188]().

| Dashboard Section | Backend Model/Route | Functionality |
| :--- | :--- | :--- |
| **Memories** | `SearchRequest` | Semantic search with `top_k`, `threshold`, and `explain` [server/main.py:180-188](), [tests/test_server_params.py:62-138]() |
| **Entities** | `entities_router` | List all unique identifiers (`user_id`, `agent_id`, `run_id`) [server/main.py:27-27]() |
| **Actions** | `MemoryCreate` | Insert memories with `infer` mode (fact extraction) or custom parameters [server/main.py:180-188](), [tests/test_server_params.py:159-171]() |

Sources: [server/main.py:27-188](), [tests/test_server_params.py:62-171]()

### 3. Configuration Management
The dashboard allows administrators to view and update the configuration at runtime via the `server_state` module [server/main.py:31-36](). This re-initializes the underlying `Memory` instance without restarting the server.

**Configuration Data Flow**
```mermaid
graph LR
    subgraph "UI_Action"
        Update["UpdateProviderModel"]
    end

    subgraph "server.server_state"
        UC["update_config"]
        GC["get_current_config"]
        MI["get_memory_instance"]
    end

    subgraph "mem0.Memory"
        FC["Memory.from_config"]
    end

    Update -- "POST /configure" --> UC
    UC -- "re-initializes" --> FC
    FC -- "updates" --> MI
    MI -- "reflects" --> GC
```
Sources: [server/main.py:22-60](), [server/main.py:120-139](), [tests/test_server_params.py:62-171]()

## Security and Authentication

The dashboard enforces security through a multi-tier authentication system defined in `auth.py` [server/main.py:8-8]().

*   **Login Flow**: Users authenticate via the `auth_router` to receive JWT credentials [server/main.py:26-26]().
*   **CORS**: The server restricts access to the `DASHBOARD_URL` and supports `allow_credentials=True` for session management [server/main.py:160-167]().
*   **Sensitive Data Protection**: Keys such as `admin_api_key`, `jwt_secret`, and `password` are identified in `SENSITIVE_CONFIG_KEYS` and are redacted or filtered to prevent accidental exposure [server/main.py:49-58]().

### Admin Setup
On the first run, if no users exist in the database, the server logs a warning via `_warn_if_unconfigured()` and provides instructions for registering an admin at the setup URL [server/main.py:66-87]().

Sources: [server/main.py:8-8](), [server/main.py:26-26](), [server/main.py:49-87](), [server/main.py:160-167]()

---

# Page: CLI

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [cli/node/package.json](cli/node/package.json)
- [cli/node/pnpm-lock.yaml](cli/node/pnpm-lock.yaml)
- [cli/node/src/backend/base.ts](cli/node/src/backend/base.ts)
- [cli/node/src/backend/platform.ts](cli/node/src/backend/platform.ts)
- [cli/node/src/commands/memory.ts](cli/node/src/commands/memory.ts)
- [cli/node/src/config.ts](cli/node/src/config.ts)
- [cli/node/src/index.ts](cli/node/src/index.ts)
- [cli/node/src/telemetry.ts](cli/node/src/telemetry.ts)
- [cli/node/telemetry-sender.cjs](cli/node/telemetry-sender.cjs)
- [cli/node/tests/option-parity.test.ts](cli/node/tests/option-parity.test.ts)
- [cli/node/tests/platform-backend.test.ts](cli/node/tests/platform-backend.test.ts)
- [cli/python/pyproject.toml](cli/python/pyproject.toml)
- [cli/python/src/mem0_cli/__init__.py](cli/python/src/mem0_cli/__init__.py)
- [cli/python/src/mem0_cli/app.py](cli/python/src/mem0_cli/app.py)
- [cli/python/src/mem0_cli/backend/base.py](cli/python/src/mem0_cli/backend/base.py)
- [cli/python/src/mem0_cli/backend/platform.py](cli/python/src/mem0_cli/backend/platform.py)
- [cli/python/src/mem0_cli/commands/memory.py](cli/python/src/mem0_cli/commands/memory.py)
- [cli/python/src/mem0_cli/config.py](cli/python/src/mem0_cli/config.py)
- [cli/python/src/mem0_cli/telemetry.py](cli/python/src/mem0_cli/telemetry.py)
- [cli/python/src/mem0_cli/telemetry_sender.py](cli/python/src/mem0_cli/telemetry_sender.py)
- [cli/python/tests/test_agent_mode.py](cli/python/tests/test_agent_mode.py)
- [cli/python/tests/test_config.py](cli/python/tests/test_config.py)
- [cli/python/tests/test_option_parity.py](cli/python/tests/test_option_parity.py)
- [docs/changelog/sdk.mdx](docs/changelog/sdk.mdx)

</details>



This wiki page provides an overview of the Mem0 command-line interface (CLI), available in both Python (`mem0-cli` package) and Node.js (`@mem0/cli` package) [cli/python/pyproject.toml:6-8](), [cli/node/package.json:2-4](). The CLI serves as a unified operational layer for managing memories, inspecting entities, configuring credentials, and driving AI agent loops directly from the terminal or via programmatic subprocesses [cli/python/src/mem0_cli/app.py:23-32](), [cli/node/src/index.ts:26-26]().

As a parent page, this document outlines the core architecture and high-level capabilities of the CLI. For deep technical details, installation options, command reference, and agent loop behaviors, refer to the child pages:
- [CLI Installation and Commands](#13.1)
- [CLI Configuration and Agent Mode](#13.2)

---

## Overview and Architecture

The Mem0 CLI provides complete option parity across its Python (`mem0_cli.app:app`) and TypeScript (`cli/node/src/index.ts`) implementations [cli/python/pyproject.toml:6-42](), [cli/node/package.json:2-8](). Both clients leverage the `PlatformBackend` to communicate with the hosted Mem0 platform API (`api.mem0.ai`), handling authentication, payload marshaling, and notice interceptions [cli/python/src/mem0_cli/backend/platform.py:19-35](), [cli/node/src/backend/platform.ts:25-38]().

### System Interaction Map

The following diagram details how the entrypoints, configuration managers, and backends interact with the underlying platform endpoints.

**CLI Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        P_APP["mem0_cli.app:app"]
        N_INDEX["cli/node/src/index.ts"]
    end

    subgraph "Logic and State"
        CONFIG["load_config() / save_config()"]
        BACKEND["PlatformBackend"]
    end

    subgraph "Platform API Entities"
        MEM["Memories<br/>(/v3/memories/add/ & /v3/memories/search/)"]
        ENT["Entities<br/>(/v2/entities/)"]
        EVT["Events<br/>(/v1/event/)"]
    end

    P_APP -- "uses" --> CONFIG
    N_INDEX -- "uses" --> CONFIG
    P_APP -- "instantiates" --> BACKEND
    N_INDEX -- "instantiates" --> BACKEND
    
    BACKEND -- "POST /v3/memories/add/" --> MEM
    BACKEND -- "POST /v3/memories/search/" --> MEM
    BACKEND -- "GET /v2/entities/" --> ENT
    BACKEND -- "GET /v1/event/" --> EVT
```
Sources: [cli/python/src/mem0_cli/app.py:23-32](), [cli/node/src/index.ts:26-26](), [cli/python/src/mem0_cli/config.py:1-25](), [cli/node/src/config.js:1-50](), [cli/python/src/mem0_cli/backend/platform.py:19-35](), [cli/node/src/backend/platform.ts:25-38]()

---

## Installation and Commands

The CLI supports complete memory lifecycle operations (`init`, `add`, `search`, `list`, `get`, `update`, `delete`) as well as specialized administrative groupings (`config`, `entity`, `event`) [cli/python/src/mem0_cli/app.py:23-55](), [cli/node/src/index.ts:149-172](). Both implementations ensure that flags, arguments, and JSON schemas remain identical across runtimes [cli/python/tests/test_option_parity.py:1-67](), [cli/node/tests/option-parity.test.ts:1-50]().

For a complete breakdown of all available subcommands, argument parsers, and command-line options, see [CLI Installation and Commands](#13.1).

Sources: [cli/python/pyproject.toml:6-42](), [cli/node/package.json:2-8](), [cli/python/src/mem0_cli/app.py:23-55](), [cli/node/src/index.ts:149-172]()

---

## Configuration and Agent Mode

Local configuration is persisted securely at `~/.mem0/config.json`, storing API keys, base URLs, and default scoping attributes (`user_id`, `agent_id`, `app_id`, `run_id`) [cli/python/src/mem0_cli/config.py:19-48](), [cli/node/src/config.js:1-50](). 

To support autonomous LLM tool-calling loops, the CLI provides an Agent Mode via the `--agent` or `--json` flags [cli/python/src/mem0_cli/app.py:217-232](), [cli/node/src/index.ts:102-107](). When active, `is_agent_mode()` suppresses interactive spinners and terminal formatting, returning structured JSON envelopes and injecting the `X-Mem0-Caller-Type: agent` header into `PlatformBackend` requests [cli/python/src/mem0_cli/backend/platform.py:37-41](), [cli/node/src/backend/platform.ts:51-54]().

**CLI Execution Flow**
```mermaid
flowchart LR
    START(["CommandInvoked"]) --> LOAD_CFG["load_config()"]
    LOAD_CFG --> CHECK_MODE{"is_agent_mode()?"}
    
    subgraph "Execution"
        CHECK_MODE -- "Yes" --> SET_STATE["set_agent_mode(true)"]
        CHECK_MODE -- "No" --> UI["Render Spinners/Colors"]
        SET_STATE --> REQ["PlatformBackend._request()"]
        UI --> REQ
    end
    
    REQ --> OUT{"Output Selector"}
    OUT -- "JSON/Agent" --> STDOUT["Structured JSON Output"]
    OUT -- "Text" --> TABLE["Rich Terminal Tables"]
```
Sources: [cli/python/src/mem0_cli/app.py:229-232](), [cli/node/src/index.ts:102-107](), [cli/python/src/mem0_cli/backend/platform.py:37-41](), [cli/node/src/backend/platform.ts:51-54]()

For comprehensive documentation on configuration schema management, precedence rules, telemetry options, and agent tool loops, see [CLI Configuration and Agent Mode](#13.2).

---

# Page: CLI Installation and Commands

# CLI Installation and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/cli-spec.json](cli/cli-spec.json)
- [cli/node/README.md](cli/node/README.md)
- [cli/node/development.md](cli/node/development.md)
- [cli/node/src/backend/base.ts](cli/node/src/backend/base.ts)
- [cli/node/src/backend/platform.ts](cli/node/src/backend/platform.ts)
- [cli/node/src/branding.ts](cli/node/src/branding.ts)
- [cli/node/src/commands/entities.ts](cli/node/src/commands/entities.ts)
- [cli/node/src/commands/init.ts](cli/node/src/commands/init.ts)
- [cli/node/src/commands/memory.ts](cli/node/src/commands/memory.ts)
- [cli/node/src/commands/utils.ts](cli/node/src/commands/utils.ts)
- [cli/node/src/help.ts](cli/node/src/help.ts)
- [cli/node/src/index.ts](cli/node/src/index.ts)
- [cli/node/tests/branding.test.ts](cli/node/tests/branding.test.ts)
- [cli/node/tests/cli-integration.test.ts](cli/node/tests/cli-integration.test.ts)
- [cli/node/tests/commands.test.ts](cli/node/tests/commands.test.ts)
- [cli/node/tests/option-parity.test.ts](cli/node/tests/option-parity.test.ts)
- [cli/node/tests/platform-backend.test.ts](cli/node/tests/platform-backend.test.ts)
- [cli/python/README.md](cli/python/README.md)
- [cli/python/development.md](cli/python/development.md)
- [cli/python/src/mem0_cli/app.py](cli/python/src/mem0_cli/app.py)
- [cli/python/src/mem0_cli/backend/base.py](cli/python/src/mem0_cli/backend/base.py)
- [cli/python/src/mem0_cli/backend/platform.py](cli/python/src/mem0_cli/backend/platform.py)
- [cli/python/src/mem0_cli/branding.py](cli/python/src/mem0_cli/branding.py)
- [cli/python/src/mem0_cli/commands/init_cmd.py](cli/python/src/mem0_cli/commands/init_cmd.py)
- [cli/python/src/mem0_cli/commands/memory.py](cli/python/src/mem0_cli/commands/memory.py)
- [cli/python/src/mem0_cli/commands/utils.py](cli/python/src/mem0_cli/commands/utils.py)
- [cli/python/tests/test_cli_integration.py](cli/python/tests/test_cli_integration.py)
- [cli/python/tests/test_commands.py](cli/python/tests/test_commands.py)
- [cli/python/tests/test_option_parity.py](cli/python/tests/test_option_parity.py)

</details>



The purpose of this page is to document all CLI commands (`init`, `add`, `search`, `list`, `get`, `update`, `delete`, `import`, `config`, `entity`, `event`, and `status`), their installation requirements for Python and Node.js, implementation details, data flow, and Python/Node option parity.

---

## Installation and Setup

The Mem0 CLI is distributed as a standalone command-line package for both Python and Node.js environments, providing seamless connectivity to the Mem0 Platform (SaaS).

### Python Installation
The Python CLI requires Python **3.10+** [cli/python/README.md:9-9](). It is recommended to install via `pipx` to isolate environment dependencies, or via standard `pip`:

```bash
pipx install mem0-cli
# or
pip install mem0-cli
```
The entry point is mapped to the Typer `app` object defined in `cli/python/src/mem0_cli/app.py` [cli/python/src/mem0_cli/app.py:23-32]().

### Node.js Installation
The Node.js CLI requires Node.js **18.0.0+** [cli/node/README.md:9-9]().

```bash
npm install -g @mem0/cli
```
The binary is linked to the entry point in `cli/node/src/index.ts` [cli/node/src/index.ts:1-26]().

Sources:
- [cli/python/README.md:9-23]()
- [cli/python/src/mem0_cli/app.py:23-32]()
- [cli/node/README.md:9-11]()
- [cli/node/src/index.ts:1-26]()

---

## Core Architecture and Data Flow

The CLI follows a layered architecture where user input and flags are parsed by Typer (Python) or Commander (Node.js), validated against local configuration profiles, and routed through a `Backend` abstraction layer to communicate with the Mem0 API [cli/python/src/mem0_cli/app.py:100-152](), [cli/node/src/index.ts:34-88]().

### CLI Component Relationship
```mermaid
graph TD
    Input[""mem0 add I like coffee""]
    Flag[""--user-id alice""]
    Parser["TyperOrCommanderParser"]
    Config["loadConfigOrLoad_config"]
    Resolver["_resolveIdsOrResolve_ids"]
    BackendFactory["getBackendOrGet_backend"]
    Platform["PlatformBackend"]
    API["Mem0PlatformAPI"]

    Input --> Parser
    Flag --> Parser
    Parser --> Config
    Config --> BackendFactory
    BackendFactory --> Platform
    Parser --> Resolver
    Resolver --> Platform
    Platform -- "POST /v3/memories/add/" --> API
```

Sources:
- [cli/python/src/mem0_cli/app.py:100-152]()
- [cli/node/src/index.ts:34-88]()
- [cli/node/src/backend/platform.ts:133-168]()

---

## Comprehensive Command Reference

### 1. `init`
Initializes the CLI configuration file located at `~/.mem0/config.json` [cli/cli-spec.json:36-38](). 
* **Implementation:** Runs an interactive wizard prompting for API keys and default scoping IDs [cli/python/src/mem0_cli/commands/init_cmd.py:197-218]().
* **Authentication:** Supports non-interactive email verification login via `--email` and `--code` [cli/python/src/mem0_cli/commands/init_cmd.py:125-195](), as well as an unattended "Agent Mode" bootstrap via `--agent` [cli/node/src/index.ts:214-228]().
* **Flags:** `--api-key`, `--user-id`, `--email`, `--code`, `--force`, `--agent`.

Sources:
- [cli/python/src/mem0_cli/commands/init_cmd.py:125-218]()
- [cli/node/src/index.ts:204-228]()
- [cli/cli-spec.json:36-38]()

### 2. `add`
Adds a memory from plain text, a JSON messages array, a file, or piped standard input [cli/node/src/commands/memory.ts:40-110]().
* **Implementation:** Invokes `backend.add()`, sending a `POST` request to `/v3/memories/add/` [cli/node/src/backend/platform.ts:134-168]().
* **Data Flow:** Automatically inspects `sys.stdin` / piped descriptors via `_read_stdin()` [cli/python/src/mem0_cli/app.py:207-212]() or `stdinIsPiped()` [cli/node/src/commands/memory.ts:97-99]() if no explicit text argument is provided.
* **Key Flags:** `--user-id`, `--agent-id`, `--app-id`, `--run-id`, `--metadata`, `--no-infer`, `--custom-categories`, `--structured-data-schema`, `--expires`, `--timestamp`, `--output` [cli/node/src/commands/memory.ts:40-60]().

Sources:
- [cli/python/src/mem0_cli/app.py:207-212]()
- [cli/node/src/commands/memory.ts:40-165]()
- [cli/node/src/backend/platform.ts:133-168]()

### 3. `search`
Performs semantic and hybrid search across stored memories [cli/node/src/commands/memory.ts:231-280]().
* **Implementation:** Calls `backend.search()` targeting `/v3/memories/search/` [cli/node/src/backend/platform.ts:203-235]().
* **Filters:** Supports advanced metadata and boolean conditions via `--filter`, which accepts a structured JSON expression [cli/node/src/commands/memory.ts:258-265]().
* **Key Flags:** `--user-id`, `--top-k`, `--threshold`, `--rerank`, `--keyword`, `--filter`, `--fields`, `--show-expired`, `--reference-date`, `--latest-only`, `--output` [cli/node/src/commands/memory.ts:231-250]().

Sources:
- [cli/node/src/commands/memory.ts:231-280]()
- [cli/node/src/backend/platform.ts:203-235]()

### 4. `list`
Lists memories filtered by entity scopes, categories, or date ranges with pagination support [cli/node/src/commands/memory.ts:327-380]().
* **Implementation:** Invokes `backend.listMemories()` targeting `/v3/memories/` [cli/node/src/backend/platform.ts:241-265]().
* **Key Flags:** `--user-id`, `--page`, `--page-size`, `--category`, `--after`, `--before`, `--show-expired`, `--latest-only`, `--output`.

Sources:
- [cli/node/src/commands/memory.ts:327-380]()
- [cli/node/src/backend/platform.ts:241-265]()

### 5. `get`, `update`, and `delete`
Standard memory lifecycle management operations.
* `get`: Retrieves a single memory by ID via `GET /v3/memories/{id}/` [cli/node/src/backend/platform.ts:267-271]().
* `update`: Modifies memory content, metadata, or expiration parameters via `PUT /v3/memories/{id}/` [cli/node/src/backend/platform.ts:285-290]().
* `delete`: Removes a single memory (`DELETE /v3/memories/{id}/`) or purges matching scopes using `--all` (`DELETE /v3/memories/`) with safety checks like `--dry-run` and `--force` [cli/node/src/backend/platform.ts:316-335]().

Sources:
- [cli/node/src/commands/memory.ts:285-470]()
- [cli/node/src/backend/platform.ts:267-335]()

### 6. `config`
Manages local CLI configuration parameters stored in `~/.mem0/config.json` [cli/cli-spec.json:36-38]().
* **Sub-commands:** `config show` (displays settings with redacted secrets), `config get <key>`, `config set <key> <value>`.

Sources:
- [cli/node/src/config.ts:36-70]()
- [cli/python/src/mem0_cli/app.py:36-41]()

### 7. `entity`
Manages identity records (users, agents, apps, runs) across the platform backend [cli/python/src/mem0_cli/app.py:43-48]().
* **Sub-commands:** `entity list <type>`, `entity delete`.
* **Implementation:** Calls `backend.entities()` and `backend.deleteEntities()` [cli/node/src/backend/platform.ts:337-360]().

Sources:
- [cli/node/src/backend/platform.ts:337-360]()
- [cli/python/src/mem0_cli/app.py:43-48]()

### 8. `event`
Inspects background processing jobs and asynchronous execution logs [cli/python/src/mem0_cli/app.py:50-55]().
* **Sub-commands:** `event list`, `event status <event-id>`.
* **Implementation:** Queries `/v3/events/` and `/v3/events/{id}/` [cli/node/src/backend/platform.ts:362-371]().

Sources:
- [cli/node/src/backend/platform.ts:362-371]()
- [cli/python/src/mem0_cli/app.py:50-55]()

### 9. `status`
Verifies network connectivity and authentication state.
* **Implementation:** Calls `backend.ping()` to validate the active API key and fetch the associated account email [cli/node/src/commands/utils.ts:14-30]().

Sources:
- [cli/node/src/commands/utils.ts:14-82]()
- [cli/python/src/mem0_cli/app.py:133-141]()

### 10. `import`
Bulk imports memories from a structured JSON file containing arrays of records [cli/node/src/commands/utils.ts:84-150]().
* **Implementation:** Iterates through records in the parsed JSON file and invokes `backend.add()` for each entry.

Sources:
- [cli/node/src/commands/utils.ts:84-150]()
- [cli/python/README.md:190-199]()

---

## Python and Node Option Parity

Both the Python (`mem0_cli`) and Node.js (`@mem0/cli`) implementations maintain strict option parity with the V3 Mem0 Platform API specifications. Advanced parameters such as `custom_instructions`, `agent_custom_instructions`, `custom_categories`, `structured_data_schema`, `timestamp`, `show_expired`, `reference_date`, and `latest_only` are identically mapped across payloads [cli/node/tests/platform-backend.test.ts:74-190]().

Sources:
- [cli/node/tests/platform-backend.test.ts:74-190]()
- [cli/python/tests/test_option_parity.py:1-50]()

---

## Technical Implementation Details

### Backend Abstraction & Code Entities
The CLI internal modules use explicit typing and modular client wrappers to route operations.

**Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["CLI Command: mem0 add 'hello'"]
        ScopeFlag["--user-id alice"]
    end

    subgraph "Code Entity Space"
        CmdEntry["cmdAdd in cli/node/src/commands/memory.ts"]
        BackendInterface["PlatformBackend in cli/node/src/backend/platform.ts"]
        RequestDispatcher["_request() method"]
        APIEndpoint["POST /v3/memories/add/"]
    end

    UserCmd --> CmdEntry
    ScopeFlag --> CmdEntry
    CmdEntry --> BackendInterface
    BackendInterface --> RequestDispatcher
    RequestDispatcher --> APIEndpoint
```

Sources:
- [cli/node/src/commands/memory.ts:40-165]()
- [cli/node/src/backend/platform.ts:41-132]()

### Agent Mode
When invoked with `--agent` or `--json`, the CLI enters Agent Mode [cli/node/src/index.ts:102-107](). 
1. **Output Formatting:** Results are wrapped in structured JSON envelopes (`formatAgentEnvelope`, `formatJsonEnvelope`) containing execution metrics and command metadata [cli/node/src/output.ts:250-270]().
2. **Terminal UX:** Suppresses human-centric interactive UI elements such as console spinners, rich progress bars, and ANSI colors [cli/node/src/state.ts:10-18]().
3. **Caller Header:** Injects `X-Mem0-Caller-Type: agent` into all HTTP transport headers [cli/node/src/backend/platform.ts:51-54]().

Sources:
- [cli/node/src/branding.ts:85-93]()
- [cli/node/src/state.ts:10-18]()
- [cli/node/src/output.ts:250-270]()
- [cli/node/src/backend/platform.ts:51-54]()

### Telemetry
Non-blocking telemetry events are captured via PostHog to monitor CLI usage patterns without impacting command execution latency [cli/node/src/telemetry.ts:23-23]().

Sources:
- [cli/node/src/index.ts:174-204]()
- [cli/python/src/mem0_cli/app.py:66-76]()

---

# Page: CLI Configuration and Agent Mode

# CLI Configuration and Agent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [cli/cli-spec.json](cli/cli-spec.json)
- [cli/node/package.json](cli/node/package.json)
- [cli/node/pnpm-lock.yaml](cli/node/pnpm-lock.yaml)
- [cli/node/src/branding.ts](cli/node/src/branding.ts)
- [cli/node/src/commands/init.ts](cli/node/src/commands/init.ts)
- [cli/node/src/config.ts](cli/node/src/config.ts)
- [cli/node/src/telemetry.ts](cli/node/src/telemetry.ts)
- [cli/node/telemetry-sender.cjs](cli/node/telemetry-sender.cjs)
- [cli/node/tests/branding.test.ts](cli/node/tests/branding.test.ts)
- [cli/python/pyproject.toml](cli/python/pyproject.toml)
- [cli/python/src/mem0_cli/__init__.py](cli/python/src/mem0_cli/__init__.py)
- [cli/python/src/mem0_cli/branding.py](cli/python/src/mem0_cli/branding.py)
- [cli/python/src/mem0_cli/commands/init_cmd.py](cli/python/src/mem0_cli/commands/init_cmd.py)
- [cli/python/src/mem0_cli/commands/utils.py](cli/python/src/mem0_cli/commands/utils.py)
- [cli/python/src/mem0_cli/config.py](cli/python/src/mem0_cli/config.py)
- [cli/python/src/mem0_cli/telemetry.py](cli/python/src/mem0_cli/telemetry.py)
- [cli/python/src/mem0_cli/telemetry_sender.py](cli/python/src/mem0_cli/telemetry_sender.py)
- [cli/python/tests/test_agent_mode.py](cli/python/tests/test_agent_mode.py)
- [cli/python/tests/test_commands.py](cli/python/tests/test_commands.py)
- [cli/python/tests/test_config.py](cli/python/tests/test_config.py)
- [docs/changelog/sdk.mdx](docs/changelog/sdk.mdx)

</details>



This page details the configuration lifecycle, settings precedence, telemetry architecture, branding, output formatting, and "Agent Mode" which powers unattended AI agent tool loops for both the Python (`mem0-cli`) and Node.js (`@mem0/cli`) command-line interfaces `[cli/python/AGENTS.md:3]`, `[cli/node/AGENTS.md:3]`.

---

## 1. Configuration Lifecycle and Precedence

The CLI manages configuration persistence via local JSON files (`~/.mem0/config.json`) combined with environment variables and command-line overrides `[cli/python/src/mem0_cli/config.py:3-8]`, `[cli/node/src/config.ts:4-9]`.

### Configuration Precedence Rules
Settings are resolved in the following priority order (highest to lowest):
1. **CLI Flags**: Explicit command-line arguments (e.g., `--api-key`, `--user-id`) `[cli/python/src/mem0_cli/config.py:4]`
2. **Environment Variables**: Runtime overrides like `MEM0_API_KEY`, `MEM0_BASE_URL`, and `MEM0_USER_ID` `[cli/python/src/mem0_cli/config.py:5]`
3. **Local Config File**: Persistent JSON state stored at `~/.mem0/config.json` with restricted file permissions (`0600`) `[cli/python/src/mem0_cli/config.py:6]`, `[cli/python/src/mem0_cli/config.py:180]`
4. **Hardcoded Defaults**: Built-in fallbacks such as `https://api.mem0.ai` `[cli/python/src/mem0_cli/config.py:7]`, `[cli/python/src/mem0_cli/config.py:22]`

### Configuration Schema
The state is modeled by `Mem0Config` in Python `[cli/python/src/mem0_cli/config.py:62-68]` and `Mem0Config` in TypeScript `[cli/node/src/config.ts:49-55]`.

| Section | Field | Description |
| :--- | :--- | :--- |
| `platform` | `api_key` | Authentication token for the Mem0 Platform backend `[cli/python/src/mem0_cli/config.py:28]` |
| `platform` | `base_url` | REST API endpoint URL `[cli/python/src/mem0_cli/config.py:29]` |
| `platform` | `agent_mode` | Boolean flag set when operating with an unclaimed agent-mode key `[cli/python/src/mem0_cli/config.py:32]` |
| `platform` | `created_via` | Origin source (`"agent_mode"`, `"email"`, `"api_key"`, `"existing_key"`) `[cli/python/src/mem0_cli/config.py:33]` |
| `platform` | `agent_caller` | Canonical agent identifier (e.g., `"claude-code"`) `[cli/python/src/mem0_cli/config.py:34-36]` |
| `platform` | `claimed_at` | ISO timestamp recorded once an agent-mode account is claimed by a human `[cli/python/src/mem0_cli/config.py:37]` |
| `defaults` | `user_id`, `agent_id`, `app_id`, `run_id` | Default scoping identifiers for memory operations `[cli/python/src/mem0_cli/config.py:42-46]` |
| `telemetry`| `anonymous_id` | Persistent per-machine anonymous identifier for PostHog `[cli/python/src/mem0_cli/config.py:51-51]` |

Sources: `[cli/python/src/mem0_cli/config.py:26-68]`, `[cli/node/src/config.ts:20-55]`

### Configuration Resolution Data Flow

Title: "CLI Configuration Resolution Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserCommand"["User executes 'mem0 add'"]
    end

    subgraph "Code Entity Space"
        "LoadConfig"["load_config() in config.py"]
        "EnvVars"["os.environ.get('MEM0_API_KEY')"]
        "ConfigFile"["~/.mem0/config.json"]
        "Mem0Config"["class Mem0Config"]
        "PlatformConfig"["class PlatformConfig"]
    end

    "UserCommand" --> "LoadConfig"
    "ConfigFile" --> "LoadConfig"
    "LoadConfig" --> "Mem0Config"
    "Mem0Config" --> "PlatformConfig"
    "PlatformConfig" --> "EnvVars"
    
    style "PlatformConfig" stroke-width:2px
```
Sources: `[cli/python/src/mem0_cli/config.py:88-144]`, `[cli/node/src/config.ts:90-132]`

---

## 2. Telemetry and Analytics

The CLI tracks anonymous usage telemetry to monitor feature adoption and CLI version distributions.

### Telemetry Architecture and Non-Blocking Dispatch
- **Opt-Out**: Telemetry can be completely disabled by setting `MEM0_TELEMETRY=false`.
- **Non-Blocking Execution**: Events are dispatched by spawning a detached subprocess (`telemetry_sender.py` in Python `[cli/python/src/mem0_cli/config.py:1]`, `telemetry-sender.cjs` in Node `[cli/node/package.json:1]`). The parent CLI process exits immediately without waiting for HTTP completion.
- **Distinct ID Resolution**: Evaluates cached user email, MD5 hash of `api_key`, or falls back to a persistent per-machine anonymous UUID stored under `telemetry.anonymous_id` in `config.json` `[cli/python/src/mem0_cli/config.py:51-51]`.

Sources: `[cli/python/src/mem0_cli/config.py:1-204]`, `[cli/node/src/config.ts:1-233]`

---

## 3. Output Formatting

The CLI supports multiple presentation formats to accommodate both interactive terminal usage and programmatic tool execution based on specifications defined in `cli/cli-spec.json`.

- **Text Mode (`text`)**: Human-friendly Rich console output featuring formatted memory strings, truncation, and metadata chips `[cli/cli-spec.json:189-190]`.
- **Table Mode (`table`)**: Tabular layout rendering IDs, scores, memory content, categories, and creation dates.
- **JSON Mode (`json`)**: Pretty-printed JSON output suitable for piping into other utilities or AI agent tool parsers `[cli/cli-spec.json:189-190]`.
- **Quiet Mode (`quiet`)**: Suppresses non-essential output for shell scripts and silent background hooks `[cli/cli-spec.json:189-190]`.

Sources: `[cli/cli-spec.json:1-564]`

---

## 4. Agent Mode for AI Tool Loops

Agent Mode is a specialized execution state optimized for AI coding agents and automated tool loops (e.g., Claude Code, Cursor, MCP servers) interacting with Mem0 programmatically.

### Functional Behavior in Agent Mode
- **Structured JSON Output**: Standard prose formatting is suppressed, enforcing clean JSON data structures for parser consumption `[cli/cli-spec.json:189-190]`.
- **Caller Attribution**: Injects custom headers (such as `X-Mem0-Caller-Type: agent`) into REST API requests.
- **Automatic Key Syncing**: Synchronizes active API keys into local ecosystem touchpoints (such as shell configuration files and plugin state directories) via `sync_api_key()` `[cli/python/src/mem0_cli/config.py:187-194]`, `[cli/node/src/config.ts:170-178]`.
- **Growth Tracking**: Every telemetry event carries the `agent_mode` boolean property to track conversion and usage funnels `[cli/python/src/mem0_cli/config.py:32]`, `[cli/node/src/config.ts:25]`.

### Agent Communication Flow

Title: "CLI-to-Platform Agent Mode Communication"
```mermaid
sequenceDiagram
    participant Agent as "AI Tool / Agent Loop"
    participant CLI as "mem0_cli (Python/Node)"
    participant Config as "Mem0Config"
    participant API as "api.mem0.ai"

    Agent->>CLI: Exec "mem0 add 'user preference'"
    CLI->>Config: load_config()
    Note over CLI,Config: Verify agent_mode flag & headers
    CLI->>API: POST /v3/memories/add/ (Header: X-Mem0-Caller-Type: agent)
    API-->>CLI: 200 OK (JSON payload + mem0_notice)
    CLI->>Agent: Return sanitized JSON output
```
Sources: `[cli/python/src/mem0_cli/config.py:26-68]`, `[cli/node/src/config.ts:20-55]`

---

## 5. Environment Variables Reference

| Environment Variable | Config Mapping | Description |
| :--- | :--- | :--- |
| `MEM0_API_KEY` | `platform.api_key` | Authentication token override `[cli/python/src/mem0_cli/config.py:120-122]` |
| `MEM0_BASE_URL` | `platform.base_url` | Base URL endpoint override `[cli/python/src/mem0_cli/config.py:124-126]` |
| `MEM0_USER_ID` | `defaults.user_id` | Default user scope override `[cli/python/src/mem0_cli/config.py:128-130]` |
| `MEM0_AGENT_ID` | `defaults.agent_id` | Default agent scope override `[cli/python/src/mem0_cli/config.py:132-134]` |
| `MEM0_APP_ID` | `defaults.app_id` | Default app scope override `[cli/python/src/mem0_cli/config.py:136-138]` |
| `MEM0_RUN_ID` | `defaults.run_id` | Default run scope override `[cli/python/src/mem0_cli/config.py:140-142]` |
| `MEM0_TELEMETRY` | N/A | Set to `false` to disable telemetry tracking |

Sources: `[cli/python/src/mem0_cli/config.py:119-143]`, `[cli/node/src/config.ts:120-131]`

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/contributing/development.mdx](docs/contributing/development.mdx)
- [docs/contributing/documentation.mdx](docs/contributing/documentation.mdx)
- [docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx](docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/crewai.mdx](docs/integrations/crewai.mdx)
- [docs/integrations/langchain-tools.mdx](docs/integrations/langchain-tools.mdx)
- [docs/platform/mem0-mcp.mdx](docs/platform/mem0-mcp.mdx)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This parent documentation page covers the developer workflow, setup instructions, testing framework, CI/CD pipeline, repository governance, documentation system, and AI coding assistant skills for the Mem0 codebase. As a polyglot monorepo containing Python and TypeScript SDKs, CLI tools, server components, and integrations, Mem0 relies on standardized tooling and automated checks to ensure code quality and seamless contributions.

For detailed instructions and deep dives into each sub-topic, refer to the respective child pages linked below.

Sources: [CONTRIBUTING.md:7-14](), [AGENTS.md:8-15]()

---

## Development Setup

The local development environment requires specific package managers depending on the target package. For Python components (`mem0/`), `hatch` is used for environment isolation and dependency resolution [AGENTS.md:75-76](). For TypeScript components (`mem0-ts/`), `pnpm` is strictly required [AGENTS.md:17-18](). 

Developers must install pre-commit hooks (`pre-commit install`) to ensure style checks via `ruff` and `isort` run automatically on every commit [AGENTS.md:76](). 

For details, see [Development Setup](#14.1).

```mermaid
graph TB
    PySetup["PythonEnvironmentSetup"]
    PreCommit["PreCommitHooks"]
    TsSetup["TypeScriptSetup"]
    
    PySetup --> PreCommit
    TsSetup --> PreCommit
```
Sources: [AGENTS.md:75-79](), [docs/contributing/development.mdx:111-135]()

---

## Testing

Mem0 employs specialized test frameworks for each language ecosystem. Python packages use `pytest` configured via `pyproject.toml`, while TypeScript packages rely on `jest` and `vitest` [AGENTS.md:28-32](). Developers run targeted test suites using make targets or package manager scripts before submitting contributions.

For details, see [Testing](#14.2).

```mermaid
graph LR
    PyTest["PythonSDK"]
    TsTest["TypeScriptSDK"]
    CliTest["CLIModules"]
    
    PyTest --> CI[GitHubActionsCI]
    TsTest --> CI
    CliTest --> CI
```
Sources: [AGENTS.md:28-32](), [Makefile:42-52]()

---

## CI/CD Pipeline

Continuous integration and deployment are handled through GitHub Actions workflows located in `.github/workflows/` [AGENTS.md:37](). The pipeline enforces pull request gates, path-based test filtering, and per-package CD releases triggered by version tag prefixes [.github/workflows/cd.yml:23]().

For details, see [CI/CD Pipeline](#14.3).

```mermaid
graph LR
    PR["PullRequest"] --> Gate["PRGateAndVouchCheck"]
    Gate --> CI["CITestMatrix"]
    CI --> Merge["MergeToMain"]
    Merge --> CD["CDReleaseWorkflows"]
```
Sources: [.github/workflows/pr-gate.yml:1-10](), [.github/workflows/ci.yml:1-20](), [.github/workflows/cd.yml:1-30]()

---

## Contributing and Repository Governance

Contributing to Mem0 follows an issue-first workflow where pull requests must link an accepted issue using `Closes #<number>` [CONTRIBUTING.md:37-40](). Contributors must also sign the Contributor License Agreement (CLA) [CONTRIBUTING.md:93-101]() and adhere to the project's Code of Conduct. Security vulnerabilities are handled privately via structured reporting channels [SECURITY.md:6-20]().

For details, see [Contributing and Repository Governance](#14.4).

```mermaid
graph TB
    Issue["OpenIssueAndGetAcceptedLabel"] --> PR["OpenPullRequest"]
    PR --> GateCheck["PRGateEvaluation"]
    GateCheck --> CLA["CLACheck"]
    CLA --> Review["CodeReviewAndVouchCheck"]
    Review --> Merge["Merge"]
```
Sources: [CONTRIBUTING.md:18-101](), [.github/workflows/pr-gate.yml:22-85](), [SECURITY.md:6-20]()

---

## Documentation System

Mem0’s documentation is built using Mintlify and hosted at `docs/` [AGENTS.md:35](). Local previewing requires Node.js and the Mintlify CLI (`mintlify dev`), which spins up a live documentation server [docs/contributing/documentation.mdx:11-41](). Changes to Mintlify configuration and `.mdx` pages are validated via automated link and coverage checks.

For details, see [Documentation System](#14.5).

```mermaid
graph LR
    Edit["EditMdxFilesInDocs"] --> Local["PreviewWithMintlifyDev"]
    Local --> Sync["RunLlmsTxtCoverageCheck"]
    Sync --> Commit["CommitChanges"]
```
Sources: [docs/contributing/documentation.mdx:15-41](), [AGENTS.md:53]()

---

## Skills for AI Coding Assistants

The repository features dedicated agent skill definitions inside the `skills/` directory [AGENTS.md:36](). These markdown-based reference and pipeline skills guide AI coding assistants through integration workflows, platform migrations, and testing routines.

For details, see [Skills for AI Coding Assistants](#14.6).

```mermaid
graph LR
    Ref["ReferenceSkills"] --> Assistant["AICodingAssistant"]
    Pipe["PipelineSkills"] --> Assistant
```
Sources: [AGENTS.md:36](), [AGENTS.md:49]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/contributing/development.mdx](docs/contributing/development.mdx)
- [docs/contributing/documentation.mdx](docs/contributing/documentation.mdx)
- [docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx](docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/crewai.mdx](docs/integrations/crewai.mdx)
- [docs/integrations/langchain-tools.mdx](docs/integrations/langchain-tools.mdx)
- [docs/platform/mem0-mcp.mdx](docs/platform/mem0-mcp.mdx)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details the local development environment setup, dependency management using Hatch and Poetry, Makefile targets, linting workflows, and pre-commit hooks for contributing to the Mem0 codebase.

---

## Purpose and Scope

The development setup infrastructure supports a polyglot monorepo containing both the Python SDK (`mem0ai`) and the TypeScript SDK (`mem0ai`), along with CLI tools, integrations, and documentation `[docs/contributing/development.mdx:7-12]()`. This page outlines how to configure local runtimes, install dependencies via `pyproject.toml` and `Makefile`, execute code quality checks, and interact with CI/CD pipelines.

Sources: `[pyproject.toml:1-15]`, `[docs/contributing/development.mdx:7-12]()`

---

## Prerequisites

Development of Mem0 spans a polyglot monorepo requiring specific language runtimes and package managers:

| Requirement | Version / Spec | Purpose & Code Pointer |
| :--- | :--- | :--- |
| Python | `>=3.10, <4.0` | Core runtime for the Python SDK (`mem0ai`) and FastAPI server `[pyproject.toml:15]()` |
| Node.js | `>=18` (`20` or `22` preferred) | Runtime for the TypeScript SDK (`mem0ai` on npm) and CLI tools `[AGENTS.md:81]()` |
| Hatch | Latest | Primary Python build backend and environment manager `[pyproject.toml:1-3]()` |
| pnpm | `v10+` (`v10.5.2+`) | Mandatory package manager for all TypeScript packages `[AGENTS.md:17]()` |

Sources: `[pyproject.toml:1-15]`, `[AGENTS.md:81]`, `[CONTRIBUTING.md:120-123]()`

---

## Repository Setup and Contribution Workflow

Mem0 enforces an issue-first contribution workflow, strict pull request gating, and a CLA verification check `[CONTRIBUTING.md:18-100]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Issue["GitHub Issue CONTRIBUTING.md"] --> Label["Maintainer Label accepted"]
        Label --> Fork["Fork and Clone Repository"]
    end

    subgraph "Code_Entity_Space"
        Fork --> Branch["git checkout -b feature/branch"]
        Branch --> CodeChange["Edit mem0/ pyproject.toml"]
        CodeChange --> Linter["Run make lint / hatch run lint"]
        Linter --> Tests["Run make test / pytest"]
        Tests --> PR["Open PR against main"]
    end

    PR --> Gate["CI Pipeline .github/workflows/ci.yml"]
    Gate --> Merge["Merge to main"]
```
**Diagram: Contribution Workflow from Issue to Code Merge**

Sources: `[CONTRIBUTING.md:18-138]`, `[.github/workflows/ci.yml:1-8]()`

---

## Hatch Environment Management (Python SDK)

Python dependency management relies on `hatch` as specified in `pyproject.toml` `[pyproject.toml:1-3]()`. Core dependencies are kept lightweight, while provider integrations and test requirements are partitioned into optional feature groups `[pyproject.toml:27-87]()`.

### Hatch Environment Architecture

```mermaid
graph TB
    subgraph "Command Line Invocation"
        MakeInstall["make install"] --> HatchCreate["hatch env create"]
        MakeAll["make install_all"] --> PipExtras["pip install extras/vector-stores/llms"]
    end

    subgraph "Hatch Environments pyproject.toml"
        EnvDef["default"]
        Env310["dev_py_3_10"]
        Env311["dev_py_3_11"]
        Env312["dev_py_3_12"]
    end

    subgraph "Optional Dependency Groups pyproject.toml"
        CoreDeps["dependencies: qdrant-client, pydantic, openai, httpx, sqlalchemy"]
        TestDeps["test: pytest, pytest-mock, pytest-asyncio"]
        VectorDeps["vector-stores: chromadb, vecs, weaviate-client, pinecone"]
        LlmDeps["llms: groq, together, litellm, ollama"]
    end

    HatchCreate --> EnvDef
    HatchCreate --> Env310
    HatchCreate --> Env311
    HatchCreate --> Env312

    EnvDef --> CoreDeps
    Env310 --> TestDeps
    Env310 --> VectorDeps
    Env310 --> LlmDeps
    Env311 --> TestDeps
    Env311 --> VectorDeps
    Env311 --> LlmDeps
    Env312 --> TestDeps
    Env312 --> VectorDeps
    Env312 --> LlmDeps
```
**Diagram: Hatch Environment Setup and Dependencies**

### Environment Activation and Installation Commands

```bash
# 1. Create the Hatch environment
make install  # [Makefile:10-12]

# 2. Activate Python version-specific environments
hatch shell dev_py_3_10  # [pyproject.toml:107-114]
hatch shell dev_py_3_11  # [pyproject.toml:116-123]
hatch shell dev_py_3_12  # [pyproject.toml:125-132]

# 3. Install all optional vector store and LLM provider dependencies
make install_all  # [Makefile:13-16]
```

Sources: `[pyproject.toml:16-132]`, `[Makefile:10-16]()`

---

## Code Quality Pipeline and Pre-Commit Hooks

Code formatting, linting, and import sorting are automated via `ruff` and `isort` configured in `pyproject.toml` `[pyproject.toml:134-162]()`.

```mermaid
graph LR
    subgraph "Code_Quality_Tools"
        RuffLint["ruff check<br/>make lint"]
        RuffFormat["ruff format<br/>make format"]
        Isort["isort mem0/<br/>make sort"]
    end

    subgraph "Configuration Parameters"
        Config["pyproject.toml"] --> LineLen["line-length = 120"]
        Config --> Select["select = E4, E7, E9, F"]
        Config --> FirstParty["known-first-party = mem0, mem0_cli"]
    end

    RuffLint --> Config
    RuffFormat --> Config
    Isort --> Config
```

### Makefile Targets for Development

| Target | Command Executed | Purpose |
| :--- | :--- | :--- |
| `make format` | `hatch run format` (`ruff format`) | Formats python files `[Makefile:19-20]`, `[pyproject.toml:135-137]()` |
| `make sort` | `hatch run isort mem0/` | Sorts imports conforming to black profile `[Makefile:23-24]`, `[pyproject.toml:160-162]()` |
| `make lint` | `hatch run lint` (`ruff check`) | Runs static analysis linter `[Makefile:27-28]`, `[pyproject.toml:141-143]()` |
| `make test` | `hatch run test` (`pytest tests/`) | Executes the Python test suite `[Makefile:42-43]`, `[pyproject.toml:147-149]()` |

### Pre-commit Configuration
Contributors must install pre-commit hooks to execute checks prior to local commits `[CONTRIBUTING.md:131-135]()`:

```bash
pre-commit install
```

Sources: `[pyproject.toml:134-162]`, `[Makefile:1-53]`, `[CONTRIBUTING.md:131-135]()`

---

## CI/CD Pipeline and Automated Checks

GitHub Actions execute continuous integration workflows defined in `.github/workflows/ci.yml` `[.github/workflows/ci.yml:1-8]()`.

### Key Workflow Characteristics:
*   **Changelog Enforcement**: Verifies that updates to `docs/changelog/sdk.mdx` accompany any version bump in `pyproject.toml` `[.github/workflows/ci.yml:11-49]()`.
*   **Path-Based Filtering**: Skips unnecessary job executions unless files under `mem0/`, `tests/`, `pyproject.toml`, or `ci.yml` are modified `[.github/workflows/ci.yml:50-65]()`.
*   **Matrix Testing**: Runs tests across Python versions `3.10`, `3.11`, and `3.12` using cached virtual environments `[.github/workflows/ci.yml:68-115]()`.

Sources: `[.github/workflows/ci.yml:1-115]()`

---

## TypeScript SDK Development Setup

For packages residing in `mem0-ts/`, dependency management is handled exclusively via `pnpm` `[AGENTS.md:17]()`.

```bash
cd mem0-ts
pnpm install

# Build using tsup (CJS + ESM)
pnpm run build  # [docs/contributing/development.mdx:175]

# Run Jest unit and integration test suites
pnpm run test         # [docs/contributing/development.mdx:176]
pnpm run test:unit    # [docs/contributing/development.mdx:177]
```

Sources: `[docs/contributing/development.mdx:166-185]`, `[CONTRIBUTING.md:120-123]()`

---

## Documentation Local Preview

Documentation is authored in Markdown/MDX and compiled using Mintlify `[Makefile:30-31]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserDocs["User reads docs/contributing/development.mdx"] --> DocCommand["Run make docs"]
    end

    subgraph "Code_Entity_Space"
        DocCommand --> Mintlify["Execute mintlify dev in docs/"]
        Mintlify --> DocsJson["Load docs/docs.json navigation"]
        DocsJson --> LocalPreview["Render Local Preview at http://localhost:3000"]
    end
```
**Diagram: Documentation Authoring to Local Preview Pipeline**

```bash
# Start local Mintlify dev server via Makefile
make docs
```
Previews are accessible at `http://localhost:3000`.

Sources: `[Makefile:30-31]`, `[docs/docs.json:1-15]`, `[docs/contributing/development.mdx:1-5]()`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/openclaw-architecture.png](docs/images/openclaw-architecture.png)
- [mem0-ts/jest.integration.config.js](mem0-ts/jest.integration.config.js)
- [mem0-ts/src/client/tests/integration/batch.test.ts](mem0-ts/src/client/tests/integration/batch.test.ts)
- [mem0-ts/src/client/tests/integration/crud.test.ts](mem0-ts/src/client/tests/integration/crud.test.ts)
- [mem0-ts/src/client/tests/integration/global-setup.ts](mem0-ts/src/client/tests/integration/global-setup.ts)
- [mem0-ts/src/client/tests/integration/global-teardown.ts](mem0-ts/src/client/tests/integration/global-teardown.ts)
- [mem0-ts/src/client/tests/integration/helpers.ts](mem0-ts/src/client/tests/integration/helpers.ts)
- [mem0-ts/src/client/tests/integration/initialization.test.ts](mem0-ts/src/client/tests/integration/initialization.test.ts)
- [mem0-ts/src/client/tests/integration/management.test.ts](mem0-ts/src/client/tests/integration/management.test.ts)
- [mem0-ts/src/client/tests/integration/search.test.ts](mem0-ts/src/client/tests/integration/search.test.ts)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope
This document covers the testing infrastructure, tools, and processes used in the Mem0 codebase. Testing in Mem0 is organized into three main areas: the core Python `mem0` package unit and regression tests, the TypeScript SDK (`mem0-ts`) unit and platform integration tests, and specialized validation logic for memory pipelines, storage backends, and notifications.

Sources: [tests/test_main.py:1-9](), [mem0-ts/src/client/tests/integration/helpers.ts:1-12]()

---

## Test Framework and Tools

Mem0 uses `pytest` as its primary testing framework for Python and `jest` for TypeScript, supported by task runners and linting tools.

### Core Testing Stack

| Tool | Purpose | Configuration Reference |
|      |         |                         |
| `pytest` | Python test execution framework | `pyproject.toml` [pyproject.toml:79]() |
| `jest` | TypeScript test and integration framework | `mem0-ts/jest.integration.config.js` [mem0-ts/jest.integration.config.js:1-9]() |
| `hatch` | Environment management and isolation | `pyproject.toml` [pyproject.toml:105-130]() |
| `make` | Task runner for formatting, linting, and testing | `Makefile` [Makefile:1-52]() |
| `ruff` | Linting and code style enforcement | `pyproject.toml` [pyproject.toml:149-154]() |

Sources: [pyproject.toml:79](), [mem0-ts/jest.integration.config.js:1-9](), [Makefile:1-52]()

### Test Organization

The repository separates tests by language and deployment tier (OSS Python vs TypeScript Platform Client).

**Test Structure Overview**
```mermaid
graph TB
    subgraph "RepositoryRoot"
        PythonTests["tests/"]
        TSTests["mem0-ts/src/"]
        Mem0Src["mem0/"]
    end
    
    subgraph "PythonTestSuite"
        PythonTests --> P_Main["test_main.py"]
        PythonTests --> P_Memory["test_memory.py"]
        PythonTests --> P_Storage["memory/test_storage.py"]
        PythonTests --> P_Main_Mem["memory/test_main.py"]
    end
    
    subgraph "TypeScriptTestSuite"
        TSTests --> TS_Client["client/tests/integration/"]
        TS_Client --> TS_CRUD["crud.test.ts"]
        TS_Client --> TS_Search["search.test.ts"]
        TS_Client --> TS_Mgmt["management.test.ts"]
    end
    
    P_Main -.-> Mem0Src
    TS_Client -.-> TSTests
```
Sources: [tests/test_main.py:1-9](), [tests/test_memory.py:1-12](), [tests/memory/test_main.py:10-11](), [mem0-ts/src/client/tests/integration/crud.test.ts:1-19]()

---

## Implementation of Python Tests

### Mocking and Fixtures
Python tests use `pytest.fixture` and `unittest.mock` to isolate memory logic from external LLM, Embedder, and Vector Store providers. The `memory_instance` fixture [tests/test_main.py:19-34]() sets up a `Memory` class with mocked factories to avoid hitting real APIs. Common setup for internal logic tests is centralized in `_setup_mocks()` [tests/memory/test_main.py:13-31]().

```python
@pytest.fixture
def memory_instance():
    with (
        patch("mem0.utils.factory.EmbedderFactory") as mock_embedder,
        patch("mem0.memory.main.VectorStoreFactory") as mock_vector_store,
        patch("mem0.utils.factory.LlmFactory") as mock_llm,
        patch("mem0.memory.telemetry.capture_event"),
    ):
        mock_embedder.create.return_value = Mock()
        mock_vector_store.create.return_value = Mock()
        mock_vector_store.create.return_value.search.return_value = []
        mock_llm.create.return_value = Mock()

        config = MemoryConfig(version="v1.1")
        return Memory(config)
```
Sources: [tests/test_main.py:19-34](), [tests/memory/test_main.py:13-31]()

### Code Entity Data Flow

The following diagram bridges test execution space to code entity space by mapping test actions against internal Python classes during memory addition and search operations.

**Memory Addition and Search Data Flow**
```mermaid
sequenceDiagram
    participant Test as "tests/test_main.py"
    participant Mem as "Memory (mem0.memory.main.Memory)"
    participant LLM as "LlmBase (mem0.utils.factory.LlmFactory)"
    participant VS as "VectorStoreBase (mem0.utils.factory.VectorStoreFactory)"
    participant DB as "SQLiteManager (mem0.memory.storage.SQLiteManager)"

    Test->>Mem: "add(messages, user_id)"
    Mem->>DB: "save_messages(messages, session_id)"
    Mem->>LLM: "generate_response(prompt)"
    LLM-->>Mem: "Extracted JSON facts"
    Mem->>VS: "search(query_vector, filters)"
    Mem->>VS: "add(embeddings, metadata)"
    Mem->>DB: "add_history(memory_id, event='ADD')"
    Mem-->>Test: "{'results': [...]}"
```
Sources: [tests/test_main.py:56-66](), [mem0/memory/main.py:1-67](), [mem0/memory/storage.py:150-186]()

---

## TypeScript SDK Integration Testing

The TypeScript SDK includes integration test suites for the hosted Platform `MemoryClient`, focusing on full lifecycle validation against live APIs.

### Integration Test Suites & Helpers
*   **Environment Gating & Retries**: Integration tests require `MEM0_API_KEY` and provide helper utilities like `withRetry` and `waitForMemories` to handle transient network issues and asynchronous indexing delays [mem0-ts/src/client/tests/integration/helpers.ts:14-84]().
*   **CRUD Validation**: `crud.test.ts` exercises the complete lifecycle (`add`, `get`, `getAll`, `update`, `delete`) and verifies response shapes against the platform API [mem0-ts/src/client/tests/integration/crud.test.ts:24-188]().
*   **Management & Webhooks**: `management.test.ts` validates user listing, project custom instruction updates, and webhook CRUD workflows [mem0-ts/src/client/tests/integration/management.test.ts:24-192]().
*   **Serial Execution**: Integration tests run serially (`maxWorkers: 1`) to prevent rate-limiting and race conditions [mem0-ts/jest.integration.config.js:1-9]().

Sources: [mem0-ts/src/client/tests/integration/helpers.ts:14-84](), [mem0-ts/src/client/tests/integration/crud.test.ts:24-188](), [mem0-ts/src/client/tests/integration/management.test.ts:24-192](), [mem0-ts/jest.integration.config.js:1-9]()

### TypeScript SDK Integration Test Execution Architecture

The following diagram bridges test runner configuration to TypeScript SDK code entities during integration test execution.

**TypeScript SDK Integration Test Execution Architecture**
```mermaid
graph TB
    subgraph "TestConfig"
        JestConfig["jest.integration.config.js"]
    end

    subgraph "TestHelpers"
        Helpers["helpers.ts: withRetry(), waitForMemories()"]
    end

    subgraph "TestSuites"
        CRUD["crud.test.ts"]
        Search["search.test.ts"]
        Mgmt["management.test.ts"]
    end

    subgraph "SDKClient"
        Client["MemoryClient (mem0.ts)"]
    end

    JestConfig --> CRUD
    JestConfig --> Search
    JestConfig --> Mgmt
    CRUD --> Helpers
    Search --> Helpers
    Mgmt --> Helpers
    Helpers --> Client
```
Sources: [mem0-ts/jest.integration.config.js:1-9](), [mem0-ts/src/client/tests/integration/helpers.ts:14-84](), [mem0-ts/src/client/tests/integration/crud.test.ts:9-18](), [mem0-ts/src/client/tests/integration/management.test.ts:8-18]()

---

## Specialized Validation, Redaction, and State Tests

### Sensitive Data Redaction
Mem0 implements automated redaction for telemetry and logging. The system identifies sensitive fields using exact match deny lists (`api_key`, `access_token`, `private_key`) [mem0/memory/main.py:104-123]() and suffix matching (`_password`, `_secret`, `_token`) [mem0/memory/main.py:126-132]().

Sources: [mem0/memory/main.py:104-132]()

### Memory Integrity and Isolation
*   **Entity Parameter Isolation**: Methods reject top-level `user_id`, `agent_id`, or `run_id` kwargs, forcing callers to use the `filters` dictionary to prevent scoping leaks [mem0/memory/main.py:165-173]().
*   **ID Normalization**: `_validate_and_trim_entity_id()` coerces non-string IDs to strings, trims whitespace, and rejects internal spaces [mem0/memory/main.py:175-202]().
*   **State Persistence & Reset**: Regression tests confirm that `Memory.reset()` and `AsyncMemory.reset()` properly clear both the `history` and `messages` tables [tests/test_memory.py:125-166]().

Sources: [mem0/memory/main.py:165-202](), [tests/test_memory.py:125-166]()

### Storage Layer Testing
The `SQLiteManager` is tested for schema migration and table initialization:
*   **Schema & Migration**: Validates schema creation for `history` and `messages` [mem0/memory/storage.py:102-148]() and tests legacy history table migration without data loss [mem0/memory/storage.py:20-101]().
*   **Decay & Notice Detection**: Specialized unit tests verify that decay usage notices and scale thresholds trigger correctly after specific operations like `delete()` or `delete_all()` [tests/memory/test_decay_usage_notice.py:25-118]().

Sources: [mem0/memory/storage.py:20-148](), [tests/memory/test_decay_usage_notice.py:25-118]()

---

## Local and CI/CD Test Execution

Developers can execute tests and validation workflows locally using `hatch` and `make`:

```bash
# Run python unit tests
pytest tests/

# Run TypeScript integration tests
cd mem0-ts && npm run test:integration

# Run full formatting and quality checks
make all
```

Sources: [Makefile:1-52](), [pyproject.toml:79-154](), [mem0-ts/jest.integration.config.js:1-9]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/VOUCHED.td](.github/VOUCHED.td)
- [.github/scripts/pr-gate-docs-exemption.test.js](.github/scripts/pr-gate-docs-exemption.test.js)
- [.github/scripts/vouch-decision.test.js](.github/scripts/vouch-decision.test.js)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci-gate.yml](.github/workflows/ci-gate.yml)
- [.github/workflows/cli-node-cd.yml](.github/workflows/cli-node-cd.yml)
- [.github/workflows/cli-node-ci.yml](.github/workflows/cli-node-ci.yml)
- [.github/workflows/cli-python-cd.yml](.github/workflows/cli-python-cd.yml)
- [.github/workflows/cli-python-ci.yml](.github/workflows/cli-python-ci.yml)
- [.github/workflows/docs-llms-txt-check.yml](.github/workflows/docs-llms-txt-check.yml)
- [.github/workflows/openclaw-cd.yml](.github/workflows/openclaw-cd.yml)
- [.github/workflows/openclaw-checks.yml](.github/workflows/openclaw-checks.yml)
- [.github/workflows/opencode-plugin-cd.yml](.github/workflows/opencode-plugin-cd.yml)
- [.github/workflows/pi-agent-plugin-cd.yml](.github/workflows/pi-agent-plugin-cd.yml)
- [.github/workflows/pi-agent-plugin-checks.yml](.github/workflows/pi-agent-plugin-checks.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/ts-sdk-cd.yml](.github/workflows/ts-sdk-cd.yml)
- [.github/workflows/ts-sdk-ci.yml](.github/workflows/ts-sdk-ci.yml)
- [.github/workflows/vercel-ai-cd.yml](.github/workflows/vercel-ai-cd.yml)
- [.github/workflows/vouch-check-pr.yml](.github/workflows/vouch-check-pr.yml)
- [.github/workflows/vouch-manage-by-issue.yml](.github/workflows/vouch-manage-by-issue.yml)
- [cli/node/vitest.config.ts](cli/node/vitest.config.ts)

</details>



This document details the continuous integration (CI) and continuous deployment (CD) architecture for the Mem0 repository. The infrastructure uses a centralized CI Gate with path-based change filtering to validate polyglot packages across multiple Python and Node.js versions, combined with a Release Router and OIDC-secured publishing pipelines for PyPI and npm.

---

## 1. Workflow Architecture and CI Gate

Mem0 implements a centralized CI model centered around `[ .github/workflows/ci-gate.yml:1-167 ]()`. Because path-filtered workflows cannot be marked directly as required in GitHub branch protection rules without hanging when unaffected paths are modified, `ci-gate.yml` acts as the single required status check (`CI Gate`) `[ .github/workflows/ci-gate.yml:5-13 ]()`, `[ .github/AGENTS.md:7-12 ]()`.

### Path-Based Change Detection
The CI gate triggers on every pull request (`pull_request`) and executes the `changes` job using `dorny/paths-filter` `[ .github/workflows/ci-gate.yml:21-54 ]()`. It evaluates monorepo subdirectories and configuration files, setting boolean outputs for each package ecosystem `[ .github/workflows/ci-gate.yml:32-50 ]()`. Downstream jobs conditionally invoke corresponding package workflows via `workflow_call` `[ .github/workflows/ci-gate.yml:144-167 ]()`, `[ .github/AGENTS.md:7-12 ]()`.

**Diagram: CI Gate to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language: Pull Request Event"
        PR["PR Submitted"]
    end

    subgraph "Code Entity Space: .github/workflows/ci-gate.yml"
        ChangesJob["job: changes<br/>uses: dorny/paths-filter@v3"]
        PythonJob["job: python-sdk<br/>uses: .github/workflows/ci.yml"]
        TsJob["job: ts-sdk<br/>uses: .github/workflows/ts-sdk-ci.yml"]
        GateJob["job: CI Gate<br/>Aggregates Status"]
    end

    PR --> ChangesJob
    ChangesJob -->|"python_sdk == true"| PythonJob
    ChangesJob -->|"ts_sdk == true"| TsJob
    PythonJob --> GateJob
    TsJob --> GateJob
```
Sources: `[ .github/workflows/ci-gate.yml:21-167 ]()`, `[ .github/AGENTS.md:7-12 ]()`

---

## 2. Release Router & CD Architecture

Continuous deployment is structured around a Release Router pattern that separates GitHub release events from artifact publishing `[ .github/AGENTS.md:49-55 ]()`.

### Release Router (`release.yml`)
When a release is published (`release: published`), the Release Router inspects the release tag name (`github.event.release.tag_name`), matches its prefix against target packages in a shell `case` branch, and dispatches the specific package CD workflow using `gh workflow run` `[ .github/AGENTS.md:49-55 ]()`.

### Tag Prefix Mapping Table

| Package / Integration | Target Registry | Tag Prefix | CD Workflow File | Example Tag |
|---|---|---|---|---|
| `mem0ai` (Python SDK) | PyPI | `v*` | `[ .github/workflows/cd.yml:1-60 ]()` | `v2.0.18` |
| `mem0ai` (TypeScript SDK) | npm | `ts-v*` | `[ .github/workflows/ts-sdk-cd.yml:1-60 ]()` | `ts-v2.1.0` |
| `@mem0/cli` (Node CLI) | npm | `cli-node-v*` | `[ .github/workflows/cli-node-cd.yml:1-61 ]()` | `cli-node-v0.2.0` |
| `@mem0/vercel-ai-provider` | npm | `vercel-ai-v*` | `[ .github/workflows/vercel-ai-cd.yml:1-61 ]()` | `vercel-ai-v2.0.7` |
| `@mem0/openclaw-mem0` | npm | `openclaw-v*` | `[ .github/workflows/openclaw-cd.yml:1-61 ]()` | `openclaw-v0.5.0` |
| `@mem0/pi-agent-plugin` | npm | `pi-agent-v*` | `[ .github/workflows/pi-agent-plugin-cd.yml:1-61 ]()` | `pi-agent-v1.0.1` |
| `mem0-cli` (Python CLI) | PyPI | `cli-v*` | `[ .github/workflows/cli-python-cd.yml:1-48 ]()` | `cli-v0.2.0` |

Sources: `[ .github/AGENTS.md:53-66 ]()`, `[ .github/workflows/cd.yml:1-60 ]()`, `[ .github/workflows/ts-sdk-cd.yml:1-60 ]()`

---

## 3. Per-Package CD Releases & OIDC Trusted Publishing

All CD pipelines operate exclusively via `workflow_dispatch` with `tag` and `prerelease` inputs `[ .github/workflows/cd.yml:5-16 ]()`, `[ .github/workflows/openclaw-cd.yml:6-17 ]()`. They check out the exact tagged git reference to ensure deterministic builds `[ .github/workflows/cd.yml:28-31 ]()`, `[ .github/workflows/openclaw-cd.yml:30-32 ]()`.

### Security and OIDC Integration
- **OIDC Trusted Publishing**: Publishing jobs request `permissions: id-token: write` `[ .github/workflows/cd.yml:25-26 ]()`, `[ .github/workflows/openclaw-cd.yml:24-25 ]()`. No long-lived registry secrets are stored in GitHub repository settings.
- **Filename Binding**: Public registry publisher configurations are locked to the exact filename of each CD workflow. Renaming a workflow file breaks automated publishing `[ .github/AGENTS.md:69-70 ]()`.

**Diagram: CD Publishing and OIDC Code Entity Routing**
```mermaid
graph LR
    subgraph "Natural Language: Release Published Event"
        Release["GitHub Release Published"]
    end

    subgraph "Code Entity Space: .github/workflows/"
        Router["release.yml<br/>Release Router"]
        PyCD["cd.yml<br/>PyPI Publisher"]
        TsCD["ts-sdk-cd.yml<br/>npm Publisher"]
    end

    subgraph "External Registries"
        PyPI["PyPI Registry"]
        npm["npm Registry"]
    end

    Release --> Router
    Router -->|"Tag v*"| PyCD
    Router -->|"Tag ts-v*"| TsCD
    PyCD -->|"OIDC id-token: write"| PyPI
    TsCD -->|"OIDC id-token: write"| npm
```
Sources: `[ .github/workflows/cd.yml:1-60 ]()`, `[ .github/workflows/ts-sdk-cd.yml:1-60 ]()`, `[ .github/AGENTS.md:49-70 ]()`

---

## 4. Contribution Gates and Automation Scripts

Repository governance relies on supplementary validation scripts and automated pull request gates:
- **PR Gate (`pr-gate.yml`)**: Automatically manages PR states, closing pull requests that lack a linked issue bearing an `accepted` label and reopening them once applied (exempting maintainers, bots, drafts, and documentation-only changes) `[ .github/AGENTS.md:78-81 ]()`.
- **GitHub Scripts Testing**: Unit tests for automation scripts reside in `.github/scripts/*.test.js` and execute directly within `ci-gate.yml` to validate issue labelers and PR vouch checks `[ .github/AGENTS.md:30-35 ]()`.

Sources: `[ .github/AGENTS.md:30-35 ]()`, `[ .github/AGENTS.md:76-81 ]()`

---

# Page: Contributing and Repository Governance

# Contributing and Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CLAUDE.md](.github/CLAUDE.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/documentation_issue.yml](.github/ISSUE_TEMPLATE/documentation_issue.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/advanced-issue-labeler.yml](.github/advanced-issue-labeler.yml)
- [.github/component-keywords.json](.github/component-keywords.json)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/scripts/infer-component-labels.js](.github/scripts/infer-component-labels.js)
- [.github/scripts/infer-component-labels.test.js](.github/scripts/infer-component-labels.test.js)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/pr-labeler.yml](.github/workflows/pr-labeler.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/contributing/development.mdx](docs/contributing/development.mdx)
- [docs/contributing/documentation.mdx](docs/contributing/documentation.mdx)
- [docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx](docs/cookbooks/frameworks/gemini-3-with-mem0-mcp.mdx)
- [docs/integrations/crewai.mdx](docs/integrations/crewai.mdx)
- [docs/integrations/langchain-tools.mdx](docs/integrations/langchain-tools.mdx)
- [docs/platform/mem0-mcp.mdx](docs/platform/mem0-mcp.mdx)
- [integrations/zapier-mem0/src/authentication.ts](integrations/zapier-mem0/src/authentication.ts)
- [integrations/zapier-mem0/src/creates/add_memory.ts](integrations/zapier-mem0/src/creates/add_memory.ts)
- [integrations/zapier-mem0/src/creates/delete_memory.ts](integrations/zapier-mem0/src/creates/delete_memory.ts)
- [integrations/zapier-mem0/src/searches/get_memories.ts](integrations/zapier-mem0/src/searches/get_memories.ts)
- [integrations/zapier-mem0/src/searches/search_memories.ts](integrations/zapier-mem0/src/searches/search_memories.ts)
- [integrations/zapier-mem0/test/setup.ts](integrations/zapier-mem0/test/setup.ts)
- [integrations/zapier-mem0/test/unit.test.ts](integrations/zapier-mem0/test/unit.test.ts)

</details>



## Purpose and Scope
This page documents the contribution workflow, repository governance, development environment setup, code quality standards, issue and pull request lifecycle, and security policies for the Mem0 repository [CONTRIBUTING.md:1-9](). It covers polyglot monorepo operations across the Python core (`mem0/`), TypeScript SDK (`mem0-ts/`), CLI tools, integrations, and server infrastructure [AGENTS.md:7-9]().

Sources: `[CONTRIBUTING.md:1-9]`, `[AGENTS.md:7-9]`

---

## 1. Contribution Workflow and Governance Gates
Mem0 uses a strict multi-tiered governance model combining issue-first requirements, automated PR gating, and a vouched contributor registry (`[CONTRIBUTING.md:18-65]`, `[.github/VOUCHED.td:1-35]()`).

### Governance Architecture and Code Entity Mapping
```mermaid
flowchart TB
    Issue["GitHub Issue Tracker\n.github/ISSUE_TEMPLATE/"] -->| "Maintainer Review" | Accepted["Accepted Label\n.github/advanced-issue-labeler.yml"]
    Accepted -->| "References Closes #" | PR["Pull Request\n.github/PULL_REQUEST_TEMPLATE.md"]
    PR --> Gate["PR Gate Workflow\n.github/workflows/pr-gate.yml"]
    Gate --> VouchCheck["Vouch Verification\n.github/workflows/vouch-check-pr.yml"]
    VouchCheck --> Registry[".github/VOUCHED.td"]
    Registry -->|"Allowed or Comment"| CI["CI Test Runner\n.github/workflows/ci.yml"]
    CI --> Merge["Merge to main"]
```
*Title: Contribution Governance Pipeline and Code Entity Mapping*

- **Issue First:** Contributors must open an issue before submitting a pull request to discuss changes [CONTRIBUTING.md:18-22](). Every pull request must link to an issue using `Closes #<issue-number>` [CONTRIBUTING.md:37-38]().
- **Accepted Label Gate:** Issues must carry the `accepted` label [CONTRIBUTING.md:37-39](). The workflow `[.github/workflows/pr-gate.yml:1-30]()` automatically closes PRs that lack an accepted issue, excluding documentation-only updates [CONTRIBUTING.md:41-45]().
- **Vouched Contributor System:** Unvouched accounts receive a prompt managed by `[.github/workflows/vouch-check-pr.yml:32-59]()` referencing `[.github/VOUCHED.td:1-7]()`. Maintainers can vouch for contributors using `!vouch @username` [CONTRIBUTING.md:50-51](). Denounced accounts have pull requests closed automatically [CONTRIBUTING.md:55-60]().
- **Security Policy:** Security vulnerabilities bypass public PRs and must be submitted privately via security advisories as defined in `[SECURITY.md:1-25]()` and `[.github/ISSUE_TEMPLATE/config.yml:9-11]()`.

Sources: `[CONTRIBUTING.md:16-65]()`, `[.github/workflows/pr-gate.yml:1-30]()`, `[.github/workflows/vouch-check-pr.yml:1-59]()`, `[.github/VOUCHED.td:1-35]()`, `[SECURITY.md:1-25]()`, `[.github/ISSUE_TEMPLATE/config.yml:9-11]()`

---

## 2. AI Assistance and Developer Conventions (`AGENTS.md`)
Because Mem0 is a polyglot monorepo, packages maintain independent conventions documented in local `AGENTS.md` files [AGENTS.md:7-9]().

- **Code Understanding Rule:** Contributors must be able to explain the exact logic and blast radius of their diff without AI assistance [CONTRIBUTING.md:67-76](), `[.github/PULL_REQUEST_TEMPLATE.md:27-28]()`.
- **Package-Specific Toolchains:**
  - Python Core (`mem0/`): managed via `hatch`, `ruff` (line length **120**), and `pytest` [AGENTS.md:28]().
  - TypeScript SDK (`mem0-ts/`): managed via `pnpm`, `tsup`, `Prettier`, and `jest` [AGENTS.md:30]().
  - Python CLI (`cli/python/`): managed via `ruff` (line length **100**) and `pytest` [AGENTS.md:31]().
  - Node CLI (`cli/node/`): managed via `pnpm`, `tsup`, `Biome`, and `vitest` [AGENTS.md:32]().
- **Strict Prohibition Rules:** Do not modify workflow files under `.github/workflows/` without maintainer approval [AGENTS.md:14](); never use `npm` or `yarn` in TypeScript packages (`pnpm`-only) [AGENTS.md:17](); avoid `require()` in TypeScript [AGENTS.md:18]().

Sources: `[AGENTS.md:1-38]`, `[CONTRIBUTING.md:67-92]`

---

## 3. Development Environment Setup and Toolchains
Local workspace configuration requires specific package managers and build tools corresponding to each package directory [AGENTS.md:72-82]().

### Local Development Toolchain Architecture
```mermaid
graph TB
    subgraph "Python Package Workspace mem0/"
        Hatch["hatch shell dev_py_3_11"] --> Ruff["ruff format / lint"]
        Ruff --> Pytest["pytest test execution"]
    end

    subgraph "TypeScript Package Workspace mem0-ts/"
        PNPM["pnpm install"] --> Tsup["pnpm run build / tsup"]
        Tsup --> Jest["pnpm run test / jest"]
    end

    subgraph "Quality Gates"
        PreCommit["pre-commit install"] --> GitHubActions["GitHub Actions CI"]
    end
```
*Title: Local Development Toolchains and Package Execution Flow*

- **Python Setup:** Use `hatch shell` or `hatch -e dev_py_3_11 shell` [docs/contributing/development.mdx:122-123](). Run `make install` and `make install_all` to set up optional dependencies [docs/contributing/development.mdx:119-126]().
- **TypeScript Setup:** Navigate to `mem0-ts/`, execute `pnpm install`, then run `pnpm run build` and `pnpm run test` [docs/contributing/development.mdx:100-103]().
- **Pre-commit Hooks:** Initialize git hooks using `pre-commit install` to enforce `ruff` and `isort` validation [docs/contributing/development.mdx:129-135]().

Sources: `[docs/contributing/development.mdx:82-185]()`, `[CONTRIBUTING.md:116-162]`, `[AGENTS.md:72-82]`

---

## 4. Issue Templates, Labelers, and Automation
Mem0 uses structured issue templates (`[.github/ISSUE_TEMPLATE/bug_report.yml]`, `[.github/ISSUE_TEMPLATE/feature_request.yml]`) and automated component labelers (`[.github/workflows/issue-labeler.yml]`, `[.github/advanced-issue-labeler.yml]`).

- **Component Classification:** Issues filed through form templates automatically receive component labels (`sdk-python`, `sdk-typescript`, `vector-store`, `plugin`, `rest-api`) based on rules defined in `[.github/advanced-issue-labeler.yml:1-15]()`.
- **Verification Requirements:** Bug reports enforce structured reproduction steps, environment specifications, and verification proof to ensure reproducibility `[.github/ISSUE_TEMPLATE/bug_report.yml:21-93]()`.

Sources: `[.github/ISSUE_TEMPLATE/bug_report.yml:1-93]()`, `[.github/ISSUE_TEMPLATE/feature_request.yml:1-53]()`, `[.github/advanced-issue-labeler.yml:1-15]()`, `[.github/workflows/issue-labeler.yml:1-67]()`

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [docs/components/vectordbs/overview.mdx](docs/components/vectordbs/overview.mdx)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/api_reference_template.mdx](docs/templates/api_reference_template.mdx)
- [docs/templates/concept_guide_template.mdx](docs/templates/concept_guide_template.mdx)
- [docs/templates/cookbook_template.mdx](docs/templates/cookbook_template.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/integration_guide_template.mdx](docs/templates/integration_guide_template.mdx)
- [docs/templates/migration_guide_template.mdx](docs/templates/migration_guide_template.mdx)
- [docs/templates/operation_guide_template.mdx](docs/templates/operation_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/templates/quickstart_template.mdx](docs/templates/quickstart_template.mdx)
- [docs/templates/release_notes_template.mdx](docs/templates/release_notes_template.mdx)
- [docs/templates/section_overview_template.mdx](docs/templates/section_overview_template.mdx)
- [docs/templates/troubleshooting_playbook_template.mdx](docs/templates/troubleshooting_playbook_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)
- [mem0/utils/factory.py](mem0/utils/factory.py)
- [mem0/vector_stores/configs.py](mem0/vector_stores/configs.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details the Mintlify-based documentation system used by Mem0, covering its navigation schema (`docs/docs.json`), structured MDX templates (`docs/templates/`), local development commands (`Makefile`), automated LLM context generation (`docs/llms.txt`), and CI release synchronization (`.github/workflows/ci.yml`). For details on the development environment and testing framework, see [14.1 Development Setup]().

## Purpose and Technology Stack

Mem0 utilizes **Mintlify** as its primary documentation framework to provide interactive, multi-language guides and API references for both the managed Mem0 Platform and self-hosted Open Source (OSS) deployments [docs/docs.json:1-169](), [docs/llms.txt:1-30](). 

The system supports:
- **Multi-language code examples**: Python, TypeScript/JavaScript, and cURL tabs [docs/llms.txt:43-156]().
- **Structured navigation**: Hierarchical groupings defined in `docs/docs.json` spanning Get Started, Platform, Open Source, Components, and Guides [docs/docs.json:17-129]().
- **Standardized templates**: Consistent formats for quickstarts, features, concepts, and integrations under `docs/templates/` [docs/vibecoding.mdx:12-14](), [docs/templates/feature_guide_template.mdx:1-228]().
- **AI Context Generation (`llms.txt`)**: Automated ingestion guide tailored for AI coding agents (`claude-code`, `cursor`, etc.) to discover quickstart instructions and API signatures [docs/llms.txt:1-50]().

Sources: [docs/docs.json:1-169](), [docs/llms.txt:1-30](), [docs/vibecoding.mdx:12-14]()

## Documentation Architecture and Build Flow

The documentation source files reside in the `docs/` directory as Markdown and MDX files. They are structured via central JSON navigation configurations and compiled into static assets.

Title: "Documentation Build and Deployment Flow"
```mermaid
graph TB
    subgraph "DocumentationSource"
        A["docs/docs.json"]
        B["MDX Files in docs/"]
        C["docs/llms.txt"]
    end
    
    subgraph "MintlifySystem"
        D["mintlify CLI"]
        E["Static Site Builder"]
    end
    
    subgraph "GeneratedOutput"
        F["Static Website"]
        G["LLM Assistant Guide"]
    end
    
    A --> D
    B --> D
    D --> E
    E --> F
    C --> G
```

Sources: [docs/docs.json:1-169](), [docs/llms.txt:1-50](), [Makefile:30-31]()

## Mapping Code Entities to Documentation

Mem0 maintains tight alignment between natural language documentation and repository code structures through structured templates and repository references.

### SDK and Configuration Mapping

This diagram maps SDK setup guides and configuration documentation directly to repository configuration files and factory classes.

Title: "SDK Documentation to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["docs/docs.json"]
        B["SDK Setup Guides"]
    end

    subgraph "CodeEntitySpace"
        C["pyproject.toml"]
        D["poetry.lock"]
        E["mem0/utils/factory.py"]
    end

    A -->|"Defines navigation for"| C
    B -->|"References hatch"| C
    B -->|"References dependencies"| D
    B -->|"Instantiates providers via"| E
```

Sources: [docs/docs.json:131-169](), [pyproject.toml:1-25](), [poetry.lock:1-15](), [mem0/utils/factory.py:35-126]()

### Integration and Vector Store Mapping

Integration guides and component documentation connect natural language concepts to concrete backend classes and factories.

Title: "Integration Documentation to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["docs/vibecoding.mdx"]
        B["docs/components/vectordbs/overview.mdx"]
    end

    subgraph "CodeEntitySpace"
        C["mem0/vector_stores/configs.py"]
        D["mem0/utils/factory.py"]
        E["mem0/memory/main.py"]
    end

    A -->|"Registers skills for"| E
    B -->|"Documents VectorStoreConfig"| C
    B -->|"Documents EmbedderFactory"| D
```

Sources: [docs/vibecoding.mdx:16-48](), [docs/components/vectordbs/overview.mdx:9-40](), [mem0/vector_stores/configs.py:6-39](), [mem0/utils/factory.py:152-157]()

## Navigation and `docs.json` Configuration

Navigation structure, tab layouts, and theme parameters are defined in `docs/docs.json` [docs/docs.json:1-35](). The configuration specifies brand colors (`primary`, `light`, `dark`), logos, favicons, and anchors:

```json
{
  "$schema": "https://mintlify.com/docs.json",
  "name": "Mem0",
  "theme": "aspen",
  "colors": {
    "primary": "#8F74E0",
    "light": "#8F74E0",
    "dark": "#8F74E0"
  },
  "navigation": { ... }
}
```
[docs/docs.json:1-10]()

Sources: [docs/docs.json:1-35]()

## LLM Context Generation (`llms.txt`) and AI Agent Integration

To facilitate automated agent workflows, Mem0 publishes an `llms.txt` file at `docs/llms.txt` [docs/llms.txt:1-30](). 

### Purpose and Structure
- **Routing**: Differentiates between Platform (`MemoryClient`, `mem0ai` npm package) and OSS (`Memory`, `mem0ai/oss`) [docs/llms.txt:23-30]().
- **Scoping Tags**: Labels references with `[Platform]`, `[OSS]`, or `[Both]` [docs/llms.txt:3-27]().
- **Agent Self-Signup**: Provides inline commands (`mem0 init --agent --agent-caller <name>`) allowing AI coding agents to provision evaluation API keys without human dashboard interaction [docs/llms.txt:7-21]().

Sources: [docs/llms.txt:1-50](), [docs/vibecoding.mdx:16-48]()

## CI Checks and Release Synchronization

Documentation artifacts are guarded by CI workflows defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-49]().

### Changelog Verification Gate
When the package version in `pyproject.toml` is modified, the CI changelog check ensures that a matching entry is added to `docs/changelog/sdk.mdx` [.github/workflows/ci.yml:19-48](). If the version changes without an accompanying documentation update, the workflow fails with an explicit error annotation [.github/workflows/ci.yml:46-48]().

Sources: [.github/workflows/ci.yml:11-49](), [pyproject.toml:5-8]()

## Local Development Workflow

Developers can run a local live-reload documentation server using the project Makefile:

```bash
make docs
```

This target changes directory into `docs/` and executes `mintlify dev` [Makefile:30-31]().

Sources: [Makefile:30-31]()

---

# Page: Skills for AI Coding Assistants

# Skills for AI Coding Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/mem0-cli/README.md](skills/mem0-cli/README.md)
- [skills/mem0-cli/SKILL.md](skills/mem0-cli/SKILL.md)
- [skills/mem0-cli/references/command-reference.md](skills/mem0-cli/references/command-reference.md)
- [skills/mem0-cli/references/configuration.md](skills/mem0-cli/references/configuration.md)
- [skills/mem0-cli/references/workflows.md](skills/mem0-cli/references/workflows.md)
- [skills/mem0-oss-to-platform/LICENSE](skills/mem0-oss-to-platform/LICENSE)
- [skills/mem0-oss-to-platform/README.md](skills/mem0-oss-to-platform/README.md)
- [skills/mem0-oss-to-platform/SKILL.md](skills/mem0-oss-to-platform/SKILL.md)
- [skills/mem0-oss-to-platform/references/api-mapping.md](skills/mem0-oss-to-platform/references/api-mapping.md)
- [skills/mem0-oss-to-platform/references/gotchas.md](skills/mem0-oss-to-platform/references/gotchas.md)
- [skills/mem0-oss-to-platform/references/plan-template.md](skills/mem0-oss-to-platform/references/plan-template.md)
- [skills/mem0-vercel-ai-sdk/README.md](skills/mem0-vercel-ai-sdk/README.md)
- [skills/mem0-vercel-ai-sdk/SKILL.md](skills/mem0-vercel-ai-sdk/SKILL.md)
- [skills/mem0-vercel-ai-sdk/references/memory-utilities.md](skills/mem0-vercel-ai-sdk/references/memory-utilities.md)
- [skills/mem0-vercel-ai-sdk/references/provider-api.md](skills/mem0-vercel-ai-sdk/references/provider-api.md)
- [skills/mem0-vercel-ai-sdk/references/usage-patterns.md](skills/mem0-vercel-ai-sdk/references/usage-patterns.md)
- [skills/mem0/SKILL.md](skills/mem0/SKILL.md)
- [skills/mem0/client/differences.md](skills/mem0/client/differences.md)
- [skills/mem0/client/node.md](skills/mem0/client/node.md)
- [skills/mem0/client/python.md](skills/mem0/client/python.md)
- [skills/mem0/references/api-reference.md](skills/mem0/references/api-reference.md)
- [skills/mem0/references/architecture.md](skills/mem0/references/architecture.md)
- [skills/mem0/references/features.md](skills/mem0/references/features.md)
- [skills/mem0/references/integration-patterns.md](skills/mem0/references/integration-patterns.md)
- [skills/mem0/references/quickstart.md](skills/mem0/references/quickstart.md)
- [skills/mem0/references/sdk-guide.md](skills/mem0/references/sdk-guide.md)
- [skills/mem0/references/use-cases.md](skills/mem0/references/use-cases.md)
- [skills/mem0/scripts/mem0_doc_search.py](skills/mem0/scripts/mem0_doc_search.py)

</details>



This page documents the structured skill definitions located in the `skills/` directory of the `mem0ai/mem0` repository `[skills/README.md:1-3]`. These skills are designed to instruct AI coding assistants—such as Claude Code, Codex, Cursor, OpenCode, and OpenClaw—on how to correctly interact with Mem0 SDKs, execute terminal commands, and perform complex integration or migration workflows `[skills/README.md:1-3]`, `[skills/mem0-cli/README.md:16-16]`.

Sources:
- [skills/README.md:1-3]()
- [skills/mem0-cli/README.md:16-16]()

## Skill Categories

Mem0 divides its assistant skills into two distinct operational categories:

1. **Reference Skills (Always On):** Installed once and kept in context, these skills provide assistants with foundational knowledge of Mem0's Python and TypeScript SDKs, CLI commands, and framework integrations so they write correct code `[skills/README.md:7-10]`.
2. **Pipeline Skills (Run On Demand):** Invoked via explicit slash commands or workflow triggers to perform concrete, multi-step engineering tasks such as wiring Mem0 into an existing repository via TDD or migrating codebases from open-source (OSS) self-hosted setups to the managed platform `[skills/README.md:17-20]`.

Sources:
- [skills/README.md:7-20]()

## Reference Skills

Reference skills equip assistants with language-specific SDK signatures, parameter options, and environment variable requirements.

### The `mem0` Reference Skill
The `mem0` skill targets the core Python (`mem0ai`) and TypeScript (`mem0ai`) SDKs for both Platform (hosted) and OSS (self-hosted) deployments, as well as framework integrations like LangChain, CrewAI, and the OpenAI Agents SDK `[skills/mem0/SKILL.md:3-10]`. It is triggered when users mention terms like `MemoryClient`, "memory layer", or persistent context `[skills/mem0/SKILL.md:3-10]`.

Sources:
- [skills/mem0/SKILL.md:3-10]()

### The `mem0-cli` Reference Skill
The `mem0-cli` skill teaches assistants the syntax, flags, and output formats for the `mem0` command-line interfaces (`@mem0/cli` for Node.js and `mem0-cli` for Python) `[skills/mem0-cli/README.md:1-13]`, `[skills/mem0-cli/README.md:41-49]`.

Sources:
- [skills/mem0-cli/README.md:1-13]()
- [skills/mem0-cli/README.md:41-49]()

### The `mem0-vercel-ai-sdk` Reference Skill
This skill covers the `@mem0/vercel-ai-provider` and `createMem0()` wrapper function for the Vercel AI SDK, enabling automatic memory persistence during LLM text generation `[skills/README.md:15-15]`, `[skills/mem0/references/integration-patterns.md:126-134]`.

Sources:
- [skills/README.md:15-15]()
- [skills/mem0/references/integration-patterns.md:126-134]()

#### Diagram: Reference Skill Knowledge Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_SDK[""mem0 SDK", "MemoryClient", "persistent memory""]
        NL_CLI[""mem0 cli", "terminal commands""]
        NL_Vercel[""vercel ai sdk", "@mem0/vercel-ai-provider""]
    end

    subgraph "CodeEntitySpace"
        SKILL_MEM0["skills/mem0/SKILL.md"]
        SKILL_CLI["skills/mem0-cli/SKILL.md"]
        SKILL_VERCEL["skills/mem0-vercel-ai-sdk/SKILL.md"]

        SKILL_MEM0 -- "Provides" --> MEM_CLIENT["mem0.MemoryClient"]
        SKILL_MEM0 -- "Provides" --> ASYNC_CLIENT["mem0.AsyncMemoryClient"]
        SKILL_MEM0 -- "Provides" --> OSS_MEM["mem0.Memory"]
        
        SKILL_CLI -- "Provides" --> CLI_CMD["mem0 add / search / list"]
        
        SKILL_VERCEL -- "Provides" --> CREATE_MEM0["createMem0()"]
    end

    NL_SDK --> SKILL_MEM0
    NL_CLI --> SKILL_CLI
    NL_Vercel --> SKILL_VERCEL
```
**Title: Reference Skill Knowledge Mapping**
Sources:
- [skills/mem0/SKILL.md:3-10]()
- [skills/mem0-cli/README.md:1-13]()
- [skills/README.md:11-15]()

---

## Pipeline Skills

Pipeline skills automate complex engineering procedures by executing structured multi-phase workflows.

### `mem0-integrate` and `mem0-test-integration`
Designed to run in sequence on a workspace, these skills handle test-driven integration and subsequent runtime verification `[skills/README.md:27-32]`:
- `/mem0-integrate` creates an integration branch (`mem0-integrate/<slug>`), generates project artifacts under `.mem0-integration/`, and writes feature-flagged integration code `[skills/README.md:30-30]`.
- `/mem0-test-integration` compiles the codebase, runs test suites, and performs a real API smoke test against the Mem0 backend to produce a scorecard `[skills/README.md:31-31]`.

Sources:
- [skills/README.md:27-32]()

### `mem0-oss-to-platform`
The `mem0-oss-to-platform` skill automates the refactoring process when migrating an application from self-hosted Mem0 OSS (`Memory`) to the managed Platform SDK (`MemoryClient`) `[skills/mem0-oss-to-platform/SKILL.md:1-16]`.

Sources:
- [skills/mem0-oss-to-platform/SKILL.md:1-16]()

#### Diagram: OSS to Platform Migration Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MIGRATE[""Migrate my Mem0 setup to the Platform""]
    end

    subgraph "CodeEntitySpace"
        SKILL_MIGRATE["skills/mem0-oss-to-platform/SKILL.md"]
        
        SKILL_MIGRATE -- "Triggers" --> AUDIT["Audit: Search imports 'from mem0 import Memory'"]
        AUDIT -- "Generates" --> PLAN["MEM0_MIGRATION_PLAN.md"]
        
        EXECUTE["Phase 5: Execution"]
        EXECUTE -- "Refactor" --> IMPORTS["Replace OSS 'Memory' with 'MemoryClient'"]
        EXECUTE -- "Refactor" --> CALLS["Update search(q, filters={'user_id': id})"]
        
        PLAN -- "Developer Approval" --> EXECUTE
    end

    NL_MIGRATE --> SKILL_MIGRATE
```
**Title: OSS to Platform Migration Pipeline**
Sources:
- [skills/mem0-oss-to-platform/SKILL.md:46-105]()

---

## Migration Workflow and Gotchas

When executing `mem0-oss-to-platform`, the assistant follows a strict five-phase workflow ending in code modification and verification `[skills/mem0-oss-to-platform/SKILL.md:46-105]`:
1. **Phase 0 (Prerequisite check):** Confirms availability of `MEM0_API_KEY` `[skills/mem0-oss-to-platform/SKILL.md:50-54]`.
2. **Phase 1 (Discovery):** Sweeps the repo for imports (`from mem0 import Memory`), config blocks (`vector_store`, `embedder`, `llm`), call sites (`.add`, `.search`, `.get_all`), and infra dependencies `[skills/mem0-oss-to-platform/SKILL.md:55-71]`.
3. **Phase 2 (API Verification):** Inspects the installed SDK signatures (`mem0ai`) rather than assuming method signatures `[skills/mem0-oss-to-platform/SKILL.md:73-86]`.
4. **Phase 3 (Mapping & Gaps):** Translates OSS methods to Platform methods and flags non-1:1 discrepancies `[skills/mem0-oss-to-platform/SKILL.md:87-94]`.
5. **Phase 4 (Plan Generation):** Writes `MEM0_MIGRATION_PLAN.md` at the repo root and halts for developer review `[skills/mem0-oss-to-platform/SKILL.md:95-100]`.
6. **Phase 5 (Execution):** Executes the approved edits and runs smoke tests `[skills/mem0-oss-to-platform/SKILL.md:101-105]`.

### Key API Mappings
| Operation | OSS Implementation (`Memory`) | Platform Implementation (`MemoryClient`) |
| :--- | :--- | :--- |
| **Initialization** | `Memory.from_config(config)` | `MemoryClient()` |
| **Search** | `memory.search(query, user_id="alice")` | `client.search(query, filters={"user_id": "alice"})` |
| **Get All** | `memory.get_all(user_id="alice")` | `client.get_all(filters={"user_id": "alice"})` |

Sources:
- [skills/mem0-oss-to-platform/SKILL.md:36-40]()

### Critical Migration Gotchas
- **Data Retention:** Existing data stored in local vector stores (`Qdrant`, `Chroma`, etc.) does not automatically migrate to the managed cloud platform.
- **Network Latency:** Local synchronous calls become remote HTTP requests; asynchronous apps should use `AsyncMemoryClient` in Python.
- **Return Shape Changes:** `add()` returns only add events on v3, and `get_all()` returns paginated response structures (`{"results": [...]}`) rather than raw arrays.

Sources:
- [skills/mem0-oss-to-platform/SKILL.md:36-105]()

---

## Directory Structure

The `skills/` directory is organized into self-contained modules, each featuring a primary instruction document (`SKILL.md`) and supporting documentation or scripts:

```text
skills/
├── mem0/                      # Reference: Core SDKs (Python + TS)
│   ├── SKILL.md
│   ├── client/
│   │   ├── python.md
│   │   └── node.md
│   └── references/
├── mem0-cli/                  # Reference: Terminal CLI
│   ├── SKILL.md
│   └── references/
├── mem0-vercel-ai-sdk/        # Reference: Vercel AI SDK provider
├── mem0-integrate/            # Pipeline: TDD repository integration
├── mem0-test-integration/     # Pipeline: Verification & scorecard test
└── mem0-oss-to-platform/      # Pipeline: OSS to Platform migration
    ├── SKILL.md
    └── references/
        ├── gotchas.md
        └── plan-template.md
```

Sources:
- [skills/README.md:11-26]()
- [skills/mem0-cli/README.md:73-81]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This wiki page provides full technical definitions, domain concepts, jargon, abbreviations, and code pointers for terms used throughout the Mem0 codebase.

## Purpose and Scope
The glossary serves as the canonical reference for developers, AI assistants, and contributors working with the Mem0 repository (`https://github.com/mem0ai/mem0`). It bridges natural language domain terminology with internal class definitions, factory functions, storage managers, and processing pipelines.

---

## Core Memory & Identity Concepts

### Memory Layer
The primary abstraction of Mem0, acting as a persistent long-term storage and retrieval system for AI agents. It bridges the gap between transient context windows and permanent user preferences.
*   **Implementation**: Managed via the `Memory` class [mem0/memory/main.py:27]() for Open Source or `MemoryClient` for the Platform [README.md:73]().

### Entity Scoping and Identity Keys
The mechanism by which memories are isolated and retrieved based on ownership. Mem0 uses a hierarchical filtering system to ensure agents only access relevant context.
*   **Key Identifiers**: `user_id`, `agent_id`, and `run_id`. These are passed via filters [mem0/memory/main.py:135-141]().
*   **Identity Stripping**: To prevent security bypasses or privilege escalation, identity keys (`_IDENTITY_KEYS`) are stripped from caller-supplied metadata during creation and updates [mem0/memory/main.py:138-162]().
*   **Validation**: IDs are coerced to strings, trimmed, and validated via `_validate_and_trim_entity_id()` to prevent identifier collision [mem0/memory/main.py:175-202]().

### Infer Mode
A processing mode (`infer=True`) where the LLM evaluates input conversation turns to dynamically extract structured facts or memory updates rather than storing raw verbatim messages [tests/memory/test_main.py:60]().

### ADD-only Extraction
The v3 extraction strategy focused on accumulating facts and resolving conflicts during retrieval rather than performing complex in-place updates or deletions during writes. Memories accumulate immutably [README.md:68]().

Sources: [mem0/memory/main.py:27](), [mem0/memory/main.py:135-202](), [README.md:68](), [tests/memory/test_main.py:60]()

---

## Retrieval & Processing Subsystems

### Hybrid Retrieval
A retrieval strategy that combines multiple scoring signals to improve accuracy. This includes semantic vector search, BM25 keyword matching, and entity graph/boosting [README.md:71]().
*   **Scoring & Fusion**: Fused using weights like `ENTITY_BOOST_WEIGHT` [mem0/memory/main.py:70]() through the `score_and_rank` function [mem0/memory/main.py:73]().

### BM25 (Best Matching 25)
A ranking function used to estimate the relevance of documents to a search query based on term frequency.
*   **Preprocessing**: Queries are lemmatized via `lemmatize_for_bm25` [mem0/memory/main.py:68]() before being sent to the vector store's keyword search interface.
*   **Normalization**: Managed via `get_bm25_params` and `normalize_bm25` [mem0/memory/main.py:71-72]().

### Entity Store and Collection
A dedicated vector collection (e.g., `{collection}_entities`) used to store extracted named entities and establish relationship chains for boosted entity-based retrieval [tests/test_memory.py:10](), [tests/test_memory.py:42-47]().

### Memory Decay and Temporal Reasoning
Time-aware retrieval mechanisms that score dated memories based on temporal relevance for queries concerning current state, past events, or upcoming plans [README.md:72](). Supports expiration via `expiration_date` payload fields [tests/test_main.py:75]().

Sources: [README.md:71-72](), [mem0/memory/main.py:68-74](), [tests/test_memory.py:10-47]()

---

## Architecture & Component Jargon

### Factory Pattern
Mem0 uses factory classes to dynamically instantiate providers (LLMs, Embedders, Vector Stores, Rerankers) based on configuration, avoiding hard-coded dependencies [mem0/memory/main.py:62-67]().
*   **LlmFactory**: Creates LLM providers [mem0/memory/main.py:64]().
*   **EmbedderFactory**: Creates embedding models [mem0/memory/main.py:63]().
*   **VectorStoreFactory**: Instantiates database backends [mem0/memory/main.py:66]().
*   **RerankerFactory**: Instantiates cross-encoder or API rerankers [mem0/memory/main.py:65]().

### Notices System
An internal diagnostic module (`mem0/memory/notices.py`) that evaluates scale thresholds, slow queries, and feature usage (such as decay or temporal filtering) to emit operational notices or warnings [mem0/memory/main.py:28-50]().

### Dream Consolidation
A platform-level background optimization and consolidation process that compresses, deduplicates, and structures long-term memory banks across sessions [README.md:73]().

Sources: [mem0/memory/main.py:28-67](), [README.md:73]()

---

## System Data Flow

### Input Processing Flow (Natural Language to Code Entity Space)

Title: "Input Processing Flow"
```mermaid
graph TD
    User[""UserText: I prefer dark mode""] -->|Memory.add| M[""Memory: mem0.memory.main.Memory""]
    M -->|parse_messages| Utils[""mem0.memory.utils""]
    M -->|extract_entities| EE[""mem0.utils.entity_extraction.extract_entities""]
    M -->|_add_to_vector_store| VS[""VectorStoreBase: mem0.vector_stores.base.VectorStoreBase""]
    VS -->|insert| Qdrant[""Qdrant: mem0.vector_stores.qdrant.Qdrant""]
    M -->|add_history| SQL[""SQLiteManager: mem0.memory.storage.SQLiteManager""]
```
Sources: [mem0/memory/main.py:27-75](), [mem0/memory/storage.py:11]()

### Retrieval Pipeline (Search Query to Code Entity Space)

Title: "Retrieval Pipeline"
```mermaid
graph LR
    Query[""SearchQuery: What are my settings?""] --> SF[""Memory.search""]
    SF --> EF[""EmbedderFactory.create""]
    SF --> VSF[""VectorStoreFactory.create""]
    VSF --> Search[""VectorStoreBase.search""]
    Search --> BM[""normalize_bm25: mem0.utils.scoring.normalize_bm25""]
    BM --> SR[""score_and_rank: mem0.utils.scoring.score_and_rank""]
    SR --> Final[""List[Dict]: Final Scored Memories""]
```
Sources: [mem0/memory/main.py:62-74]()

---

## Abbreviations & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OSS** | Open Source Software version (self-hosted). | [mem0/memory/main.py:27]() |
| **Platform** | The hosted Mem0 service (managed). | [README.md:73]() |
| **MCP** | Model Context Protocol; used for AI agent tool and hook integrations. | [docs/llms.txt:29]() |
| **LLM** | Large Language Model; the reasoning engine for extraction and generation. | [mem0/memory/main.py:64]() |
| **Embedder** | Model that converts text chunks into numerical vectors. | [mem0/memory/main.py:63]() |
| **Vector Store** | Database optimized for high-dimensional vector similarity indexing. | [mem0/memory/main.py:66]() |
| **Telemetry** | Anonymous usage tracking system. | [mem0/memory/telemetry.py:53]() |

Sources: [mem0/memory/main.py:27](), [mem0/memory/telemetry.py:53](), [docs/llms.txt:29]()

---

## Deployment Models

### Self-Hosted (OSS)
Developers run the `mem0ai` package locally or via Docker Compose. It requires manual configuration of LLMs and storage backends.
*   **Key Classes**: `Memory` [mem0/memory/main.py:27](), `SQLiteManager` [mem0/memory/storage.py:11]().
*   **Storage**: Typically uses local vector backends like Qdrant, Chroma, or local SQLite instances [mem0/memory/setup.py:51-52]().

### Platform (Cloud)
A zero-ops hosted version accessible via API keys that handles server-side extraction scaling, analytics, webhooks, and dream consolidation.
*   **Key Classes**: `Memory` abstraction for managed cloud workflows.
*   **Authentication**: Uses API authorization headers managed by the client SDKs.

Sources: [mem0/memory/main.py:27](), [mem0/memory/storage.py:11](), [mem0/memory/setup.py:51-52]()