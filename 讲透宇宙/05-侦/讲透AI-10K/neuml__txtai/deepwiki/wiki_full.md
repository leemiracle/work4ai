# Page: Introduction to txtai

# Introduction to txtai

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/further.md](docs/further.md)
- [docs/index.md](docs/index.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [docs/why.md](docs/why.md)
- [examples/01_Introducing_txtai.ipynb](examples/01_Introducing_txtai.ipynb)
- [examples/76_Whats_new_in_txtai_9_0.ipynb](examples/76_Whats_new_in_txtai_9_0.ipynb)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to txtai, covering its core purpose, architectural components, and capabilities. It explains what txtai is, how its major components work together, and how to get started with installation and basic usage.

For detailed technical information about specific components, see:
- **What is txtai**: [What is txtai](#1.1)
- **System Architecture**: [System Architecture](#1.2)
- **Installation**: [Installation](#1.3)
- **Embeddings database architecture and operations**: [Embeddings Database Deep Dive](#3)
- **LLM integration and RAG pipelines**: [LLM and RAG Pipelines](#4)
- **Pipeline framework and available pipelines**: [Pipeline Framework](#5)
- **Workflow orchestration**: [Workflow System](#6)
- **Autonomous agents**: [Agent System](#7)
- **Application and API deployment**: [Application and API](#8)

---

## What is txtai

txtai is an all-in-one AI framework for semantic search, LLM orchestration, and language model workflows [README.md:30-30](). It provides a unified platform that combines vector databases, graph networks, relational databases, and AI pipelines into a cohesive system for building intelligent applications [README.md:35-39]().

The framework is built with Python 3.10+, leveraging Hugging Face Transformers, Sentence Transformers, and FastAPI [README.md:52-52](). It is open-source under an Apache 2.0 license [README.md:52-52]().

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Foundation** | Embeddings database unifying vector indexes (sparse and dense), graph networks, and relational databases [README.md:35-35]() |
| **Primary Use Cases** | Semantic search, retrieval augmented generation (RAG), autonomous agents, multi-model workflows [README.md:39-39]() |
| **Deployment** | Local Python usage, REST API service, Docker containers, Kubernetes, serverless compute [README.md:48-50]() |
| **Language Support** | Python core with bindings for JavaScript, Java, Rust, and Go [README.md:48-48]() |
| **Dependencies** | Optional extras system for lightweight core with on-demand feature installation [README.md:89-89]() |

For more details on the core mission and capabilities, see [What is txtai](#1.1).

**Sources:** [README.md:30-52](), [docs/index.md:32-54](), [examples/01_Introducing_txtai.ipynb:9-30]()

---

## Core Capabilities

txtai provides four major functional areas:

### 1. Vector Search and Embeddings
- Create embeddings for text, documents, audio, images, and video [README.md:44-44]().
- Vector search with support for SQL queries, object storage, and multimodal indexing [README.md:43-43]().
- Hybrid search combining dense and sparse vector approaches, including SPLADE and ColBERT [examples/76_Whats_new_in_txtai_9_0.ipynb:11-15]().

### 2. LLM Orchestration
- Integration with multiple LLM frameworks via `LLM` pipeline [docs/pipeline/llm/llm.md:6-7]().
- Retrieval augmented generation (RAG) for grounded text generation [docs/pipeline/llm/rag.md:6-9]().
- Support for local models (Transformers, llama.cpp) and cloud APIs (LiteLLM, OpenCode) [docs/pipeline/llm/llm.md:61-68]().

### 3. Pipeline Framework
- Modular components for summarization, translation, transcription, and more [README.md:45-45]().
- Training pipelines for fine-tuning and ONNX export [docs/examples.md:144-149]().

### 4. Workflow and Agent Systems
- Workflows for chaining pipelines and aggregating business logic [README.md:46-46]().
- Autonomous agents built on `smolagents` that solve complex problems [docs/usecases.md:45-45]().

**Sources:** [README.md:41-50](), [docs/index.md:43-52](), [docs/examples.md:8-157](), [docs/pipeline/llm/llm.md:61-68]()

---

## System Architecture

txtai employs a modular architecture that separates the application interface from the core AI and storage logic.

### Component Hierarchy

The following diagram bridges the high-level system names with specific code entities:

```mermaid
graph TB
    subgraph "Interface Layer"
        PythonAPI["txtai.Embeddings<br/>txtai.LLM"]
        RESTAPI["txtai.api.app<br/>(FastAPI)"]
        Bindings["txtai.js / .java / .rs / .go"]
    end
    
    subgraph "Application Logic"
        Application["txtai.app.Application<br/>(YAML Configuration)"]
        Agent["txtai.agent.Agent<br/>(smolagents bridge)"]
    end
    
    subgraph "Core AI Engine"
        Embeddings["txtai.embeddings.Embeddings<br/>(Core Orchestrator)"]
        Pipeline["txtai.pipeline.base.Pipeline<br/>(Task Abstraction)"]
        Workflow["txtai.workflow.Workflow<br/>(Orchestration)"]
    end
    
    subgraph "Storage & Retrieval"
        Vectors["txtai.vectors.Vectors<br/>(Dense/Sparse Models)"]
        ANN["txtai.ann.ANN<br/>(Faiss/Hnswlib/IVFSparse)"]
        Database["txtai.database.RDBMS<br/>(SQLite/DuckDB)"]
        Graph["txtai.graph.Graph<br/>(NetworkX)"]
    end
    
    PythonAPI --> Application
    RESTAPI --> Application
    Bindings --> RESTAPI
    
    Application --> Embeddings
    Application --> Pipeline
    Application --> Workflow
    Application --> Agent
    
    Embeddings --> Vectors
    Embeddings --> ANN
    Embeddings --> Database
    Embeddings --> Graph
    
    Agent --> Embeddings
    Agent --> Pipeline
    Workflow --> Pipeline
```

For a detailed breakdown of the four-tier design and YAML configuration, see [System Architecture](#1.2).

**Sources:** [README.md:30-52](), [docs/pipeline/llm/llm.md:13-13](), [docs/pipeline/llm/rag.md:15-15](), [docs/agent/index.md:19-19]()

---

## Core Component Overview

### Embeddings Database
The `Embeddings` class is the foundational component [examples/01_Introducing_txtai.ipynb:72-72](). It manages vector indexes, content storage, and graph networks. It supports `index`, `search`, `upsert`, and `delete` operations [examples/01_Introducing_txtai.ipynb:138-147]().

### LLM and RAG Pipelines
The `LLM` pipeline provides a unified interface for text generation across various backends [docs/pipeline/llm/llm.md:6-7](). The `RAG` pipeline combines an `Embeddings` instance with an `LLM` to provide context-aware answers [docs/pipeline/llm/rag.md:6-9]().

### Agent System
Built on the `smolagents` framework, txtai agents use tools (embeddings, pipelines, or other agents) to autonomously solve multi-step requests [docs/agent/index.md:5-8]().

```mermaid
graph LR
    subgraph "Agent Tooling"
        Agent["txtai.agent.Agent"]
        Tools["Tools List"]
        E_Tool["Embeddings Tool"]
        P_Tool["Pipeline Tool"]
        W_Tool["Workflow Tool"]
    end

    subgraph "Execution"
        LLM["Planning LLM"]
        Step["Iterative Step Loop"]
    end

    Agent --> Tools
    Tools --> E_Tool
    Tools --> P_Tool
    Tools --> W_Tool
    Agent --> LLM
    LLM --> Step
    Step --> Tools
```

**Sources:** [docs/agent/index.md:5-50](), [docs/pipeline/llm/llm.md:6-121](), [docs/pipeline/llm/rag.md:6-87]()

---

## Installation

txtai can be installed via `pip` [README.md:67-67](). It uses a modular extras system to keep the core footprint small [README.md:89-89]().

| Extra | Description |
|-------|-------------|
| `ann` | Additional ANN backends (Hnswlib, Annoy) [docs/install.md]() |
| `api` | API server dependencies (FastAPI, Uvicorn) [README.md:84-84]() |
| `pipeline` | Dependencies for vision, audio, and data pipelines [docs/install.md]() |
| `graph` | Graph network dependencies (NetworkX) [examples/01_Introducing_txtai.ipynb:61-61]() |

For full installation methods and environment setup, see [Installation](#1.3).

**Sources:** [README.md:67-89](), [examples/01_Introducing_txtai.ipynb:60-65]()

---

## Quick Start Example

A simple semantic search implementation in Python:

```python
import txtai

# Initialize with default models
embeddings = txtai.Embeddings()
embeddings.index(["Correct", "Not what we hoped"])

# Search returns (id, score)
results = embeddings.search("positive", 1)
# [(0, 0.29862046241760254)]
```

**Sources:** [README.md:68-76](), [docs/why.md:9-17]()

---

## Next Steps

- **Deep Dive**: [Embeddings Database Deep Dive](#3)
- **LLM Usage**: [LLM and RAG Pipelines](#4)
- **Workflows**: [Workflow System](#6)
- **Agents**: [Agent System](#7)
- **Deployment**: [Deployment](#10)

**Sources:** [README.md:235-254](), [docs/further.md:1-12]()

---

# Page: What is txtai

# What is txtai

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/further.md](docs/further.md)
- [docs/index.md](docs/index.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [docs/why.md](docs/why.md)
- [examples/01_Introducing_txtai.ipynb](examples/01_Introducing_txtai.ipynb)
- [examples/76_Whats_new_in_txtai_9_0.ipynb](examples/76_Whats_new_in_txtai_9_0.ipynb)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)

</details>



txtai is an **all-in-one AI framework** for semantic search, LLM orchestration, and language model workflows. It is designed to be a modular, "batteries-included" solution for building AI-powered applications, ranging from simple similarity search to complex autonomous agents [README.md:30-33]().

## Core Purpose and Value Proposition

The key component of txtai is an **embeddings database**, which serves as a union of vector indexes (sparse and dense), graph networks, and relational databases [README.md:35-37](). This foundation enables:
*   **Semantic Search**: Finding results based on meaning rather than just keywords [docs/usecases.md:11-14]().
*   **LLM Orchestration**: Powering Retrieval Augmented Generation (RAG) and autonomous agents [README.md:39-40]().
*   **Workflows**: Joining multiple AI models and logic into streaming microservices [README.md:46-47]().

### Technical Stack
txtai is built with **Python 3.10+**, leveraging industry-standard libraries:
*   **Hugging Face Transformers** and **Sentence Transformers** for model execution [README.md:52-53]().
*   **FastAPI** for the web and Model Context Protocol (MCP) APIs [README.md:52-53]().
*   **Faiss**, **Hnswlib**, or **DuckDB/SQLite** for various indexing and storage backends [docs/why.md:18-27]().

Sources: [README.md:30-53](), [docs/index.md:32-54](), [docs/why.md:1-31]().

---

## High-Level Architecture

The framework is structured into four primary tiers that bridge the gap between raw data and autonomous intelligence.

### Code Entity Space Mapping
The following diagram maps high-level system concepts to the specific classes and files that implement them.

**System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Interface Layer"
        [Application] --> |"txtai.app.Application"| [YAML_Config]
        [API] --> |"txtai.api.app"| [FastAPI]
    end

    subgraph "Logic & Orchestration"
        [Agent] --> |"txtai.agent.Agent"| [smolagents]
        [Workflow] --> |"txtai.workflow.Workflow"| [Tasks]
        [Pipeline] --> |"txtai.pipeline.Pipeline"| [HF_Models]
    end

    subgraph "Storage & Retrieval"
        [Embeddings] --> |"txtai.embeddings.Embeddings"| [Indexes]
        [Indexes] --> |"txtai.ann.ANN"| [Faiss_Hnswlib]
        [Indexes] --> |"txtai.database.Database"| [SQLite_DuckDB]
        [Indexes] --> |"txtai.graph.Graph"| [NetworkX]
    end

    [Agent] -.-> [Workflow]
    [Agent] -.-> [Pipeline]
    [Workflow] -.-> [Pipeline]
    [Pipeline] -.-> [Embeddings]
```
Sources: [README.md:30-48](), [docs/agent/index.md:19-50](), [docs/pipeline/llm/llm.md:13-16](), [docs/pipeline/llm/rag.md:15-30]().

---

## Key Capabilities

### 1. Semantic Search & Embeddings Database
The `Embeddings` class is the foundational entry point. It handles the transformation of data into vector space and manages the storage of associated metadata [examples/01_Introducing_txtai.ipynb:91-104]().

*   **Vector Search**: Supports dense vectors (SBERT), sparse vectors (SPLADE/BM25), and late interaction (ColBERT/MUVERA) [examples/76_Whats_new_in_txtai_9_0.ipynb:9-17]().
*   **Hybrid Search**: Combines keyword matching with semantic similarity.
*   **SQL Integration**: Allows filtering vector search results using standard SQL via an internal translation engine [README.md:43-44]().

**Data Flow: Indexing and Search**
```mermaid
sequenceDiagram
    participant U as User/App
    participant E as txtai.Embeddings
    participant V as txtai.vectors.Vectors
    participant A as txtai.ann.ANN
    participant D as txtai.database.Database

    U->>E: index(documents)
    E->>V: encode(text)
    V-->>E: return ndarray/sparse
    E->>A: insert(vectors)
    E->>D: insert(metadata/content)
    
    U->>E: search("query")
    E->>V: encode("query")
    E->>A: search(query_vector)
    A-->>E: return IDs/Scores
    E->>D: select * from content where id in (IDs)
    D-->>U: return Combined Results
```
Sources: [examples/01_Introducing_txtai.ipynb:137-147](), [examples/76_Whats_new_in_txtai_9_0.ipynb:101-103](), [docs/pipeline/llm/rag.md:30-31]().

### 2. LLM Orchestration & RAG
txtai provides specialized pipelines for interacting with Large Language Models.
*   **LLM Pipeline**: A unified interface for Transformers, `llama.cpp` (GGUF), LiteLLM (OpenAI/Claude/Gemini), and OpenCode [docs/pipeline/llm/llm.md:6-68]().
*   **RAG Pipeline**: Implements Retrieval Augmented Generation by automatically querying an `Embeddings` instance or other search tools to provide context to an LLM prompt [docs/pipeline/llm/rag.md:6-8]().

### 3. Autonomous Agents
The `Agent` system, built on `smolagents`, allows LLMs to use "tools" (which can be `Embeddings`, `Pipelines`, or `Workflows`) to solve multi-step problems [docs/agent/index.md:5-8]().
*   **Agentic RAG**: Unlike standard RAG, agents can perform multiple iterative searches across different data sources (e.g., Wikipedia + ArXiv) to synthesize an answer [docs/agent/index.md:64-68]().
*   **Agent Teams**: Agents can be nested, where one agent calls another as a specialized tool [docs/agent/index.md:81-84]().

### 4. Workflows
Workflows (`txtai.workflow.Workflow`) are designed for heavy-duty data processing. They use a generator-based streaming approach to chain `Tasks` together [README.md:46-47]().
*   **Modularity**: Tasks can include text extraction, translation, summarization, or custom Python functions.
*   **Scalability**: Supports batch processing and can be deployed as independent microservices [README.md:46-47]().

---

## Feature Summary Table

| Feature | Description | Primary Code Entity |
| :--- | :--- | :--- |
| **Semantic Search** | Vector search with SQL and Graph analysis | `txtai.Embeddings` |
| **LLM Support** | Interface for local and API-based LLMs | `txtai.LLM` |
| **RAG** | Context-aware generation | `txtai.RAG` |
| **Agents** | Autonomous problem solving with tools | `txtai.Agent` |
| **Pipelines** | Modular AI tasks (OCR, TTS, Translation) | `txtai.pipeline` |
| **Workflows** | Multi-model logic chaining | `txtai.workflow` |
| **API** | REST and MCP interfaces | `txtai.api` |

Sources: [README.md:41-53](), [docs/index.md:43-54](), [docs/pipeline/llm/llm.md:13-16](), [docs/pipeline/llm/rag.md:15-34](), [docs/agent/index.md:19-45]().

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/further.md](docs/further.md)
- [docs/index.md](docs/index.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [docs/why.md](docs/why.md)
- [examples/01_Introducing_txtai.ipynb](examples/01_Introducing_txtai.ipynb)
- [examples/76_Whats_new_in_txtai_9_0.ipynb](examples/76_Whats_new_in_txtai_9_0.ipynb)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/__init__.py](src/python/txtai/__init__.py)
- [src/python/txtai/pipeline/__init__.py](src/python/txtai/pipeline/__init__.py)

</details>



This document describes the high-level system architecture of txtai, explaining how the major components interact and how they are organized into architectural layers. For detailed information about individual components, see [Core Components](#2), [Embeddings Database Deep Dive](#3), [LLM and RAG Pipelines](#4), [Pipeline Framework](#5), [Workflow System](#6), and [Agent System](#7).

## Overview

txtai is structured as a multi-layered framework where each layer builds upon the previous one. At its foundation is the embeddings database, which is a union of vector indexes (sparse and dense), graph networks, and relational databases. Above this foundation sit specialized processing components: pipelines, workflows, and agents. These are orchestrated through a YAML-first configuration-driven application layer and exposed via multiple interfaces, including REST and Model Context Protocol (MCP) APIs.

The architecture follows a modular design where components can be used independently or composed together. For example, the `Embeddings` class can be used standalone for vector search, or it can serve as a knowledge source for `RAG` pipelines and `Agent` systems.

Sources: [README.md:30-52](), [src/python/txtai/__init__.py:1-17]()

## Architectural Layers

The system is organized into four primary tiers, from user interfaces down to storage backends:

```mermaid
graph TB
    subgraph "Layer 1: User Interfaces & APIs"
        CLI["Python API<br/>Direct Library Usage"]
        WebAPI["REST API<br/>FastAPI Application<br/>src/python/txtai/api/application.py"]
        MCP["MCP API<br/>Model Context Protocol"]
        Bindings["Language Bindings<br/>JS, Java, Rust, Go"]
        OpenAI["OpenAI Compatible<br/>Endpoints"]
    end
    
    subgraph "Layer 2: Application & Orchestration"
        App["Application<br/>src/python/txtai/app/base.py<br/>Config-driven orchestrator"]
        API["API<br/>src/python/txtai/api/base.py<br/>Extends Application"]
        Cluster["Cluster<br/>Multi-shard distribution"]
    end
    
    subgraph "Layer 3: Core AI Components"
        Embeddings["Embeddings<br/>Vector + Content + Graph"]
        Pipelines["Pipelines<br/>LLM, RAG, Summary, etc"]
        Workflows["Workflow<br/>Task orchestration"]
        Agents["Agent<br/>Autonomous execution"]
    end
    
    subgraph "Layer 4: Storage & Execution"
        Vectors["Vectors<br/>Dense/Sparse generation"]
        ANN["ANN Indexes<br/>Faiss, Hnswlib, etc"]
        Database["Content Database<br/>SQLite, DuckDB"]
        Graph["Graph<br/>NetworkX"]
    end
    
    CLI --> App
    WebAPI --> API
    MCP --> WebAPI
    Bindings --> WebAPI
    OpenAI --> WebAPI
    
    API --> App
    API --> Cluster
    
    App --> Embeddings
    App --> Pipelines
    App --> Workflows
    App --> Agents
    
    Embeddings --> Vectors
    Embeddings --> ANN
    Embeddings --> Database
    Embeddings --> Graph
    
    Pipelines --> Embeddings
    Workflows --> Pipelines
    Agents --> Embeddings
    Agents --> Pipelines
    Agents --> Workflows
```

**Layer 1: User Interfaces & APIs** provides multiple entry points. Users can interact directly with Python classes, call REST endpoints, use language bindings, or connect via OpenAI-compatible clients and the Model Context Protocol (MCP).

**Layer 2: Application & Orchestration** manages component lifecycle and configuration. The `Application` class [src/python/txtai/app/base.py:19-822]() reads YAML configuration files and initializes all components. The `API` class [src/python/txtai/api/base.py:12-160]() extends `Application` to add HTTP endpoints and clustering support.

**Layer 3: Core AI Components** implements the primary AI capabilities. Each component can be used independently or composed with others through the application layer.

**Layer 4: Storage & Execution** handles vector generation, indexing, content persistence, and graph storage using pluggable backend implementations.

Sources: [src/python/txtai/__init__.py:1-17](), [src/python/txtai/app/base.py:19-822](), [src/python/txtai/api/base.py:12-160](), [README.md:41-50]()

## Application Class Architecture

The `Application` class serves as the central orchestrator, managing the lifecycle of all components based on a YAML configuration:

```mermaid
graph LR
    subgraph "Configuration"
        YAML["YAML Config<br/>app.yml"]
        EnvVars["Environment Variables<br/>CONFIG, API_CLASS"]
    end
    
    subgraph "Application Initialization"
        Read["Application.read()<br/>src/python/txtai/app/base.py:24-52"]
        Init["Application.__init__()<br/>src/python/txtai/app/base.py:54-83"]
    end
    
    subgraph "Component Creation"
        CreatePipelines["createpipelines()<br/>base.py:93-142"]
        CreateWorkflows["createworkflows()<br/>base.py:144-178"]
        CreateAgents["createagents()<br/>base.py:179-203"]
        IndexesMethod["indexes()<br/>base.py:204-244"]
    end
    
    subgraph "Component Registries"
        Pipelines["self.pipelines: dict<br/>Pipeline instances"]
        Workflows["self.workflows: dict<br/>Workflow instances"]
        AgentsDict["self.agents: dict<br/>Agent instances"]
        EmbeddingsInst["self.embeddings: Embeddings"]
    end
    
    subgraph "Component Factories"
        PipelineFactory["PipelineFactory.create()<br/>src/python/txtai/pipeline/factory.py"]
        WorkflowFactory["WorkflowFactory.create()<br/>Factory pattern"]
        AgentClass["Agent(**config)<br/>src/python/txtai/agent/base.py"]
    end
    
    YAML --> Read
    EnvVars --> Read
    Read --> Init
    
    Init --> CreatePipelines
    Init --> CreateWorkflows
    Init --> CreateAgents
    Init --> IndexesMethod
    
    CreatePipelines --> PipelineFactory
    CreateWorkflows --> WorkflowFactory
    CreateAgents --> AgentClass
    
    PipelineFactory --> Pipelines
    WorkflowFactory --> Workflows
    AgentClass --> AgentsDict
    IndexesMethod --> EmbeddingsInst
    
    Pipelines --> App["Application Instance"]
    Workflows --> App
    AgentsDict --> App
    EmbeddingsInst --> App
```

The `Application` class initialization sequence:

1. **Configuration Loading**: The `read()` method [src/python/txtai/app/base.py:24-52]() loads YAML configuration from files or strings.
2. **Pipeline Creation**: `createpipelines()` [src/python/txtai/app/base.py:93-142]() instantiates all configured pipelines using `PipelineFactory`.
3. **Workflow Creation**: `createworkflows()` [src/python/txtai/app/base.py:144-178]() creates workflows and optionally schedules them with cron.
4. **Agent Creation**: `createagents()` [src/python/txtai/app/base.py:179-203]() initializes agents with LLM backends and tools.
5. **Index Loading**: `indexes()` [src/python/txtai/app/base.py:204-244]() loads or creates the embeddings index.

The class maintains registries for all components in dictionaries (`self.pipelines`, `self.workflows`, `self.agents`) and provides methods to execute them [src/python/txtai/app/base.py:749-806]().

Sources: [src/python/txtai/app/base.py:19-822](), [src/python/txtai/pipeline/factory.py:1-25]()

## Core Component Relationships

The four core AI components interact in specific patterns, often bridging natural language requests to code entities:

```mermaid
graph TB
    subgraph "Core Components"
        Embeddings["Embeddings<br/>src/python/txtai/embeddings/base.py"]
        LLM["LLM Pipeline<br/>src/python/txtai/pipeline/llm/llm.py"]
        RAG["RAG Pipeline<br/>src/python/txtai/pipeline/llm/rag.py"]
        Agent["Agent<br/>src/python/txtai/agent/base.py"]
        Workflow["Workflow<br/>src/python/txtai/workflow/base.py"]
    end
    
    subgraph "RAG Composition"
        RAGSim["RAG.similarity<br/>Embeddings instance"]
        RAGLLM["RAG.path<br/>LLM instance"]
    end
    
    subgraph "Agent Tools"
        EmbTool["EmbeddingsTool<br/>Vector search"]
        PipeTool["PipelineTool<br/>Execute pipelines"]
        WFTool["WorkflowTool<br/>Run workflows"]
    end
    
    Embeddings --> RAGSim
    LLM --> RAGLLM
    RAGSim --> RAG
    RAGLLM --> RAG
    
    Embeddings --> EmbTool
    LLM --> PipeTool
    RAG --> PipeTool
    Workflow --> WFTool
    
    EmbTool --> Agent
    PipeTool --> Agent
    WFTool --> Agent
    
    Workflow --> LLM
    Workflow --> RAG
    Workflow --> Embeddings
```

**Embeddings as Foundation**: The `Embeddings` class provides vector search, SQL queries, and graph traversal. It serves as the `similarity` parameter for `RAG` pipelines [docs/pipeline/llm/rag.md:30-42]() and as a tool for agents [docs/agent/index.md:45-50]().

**RAG Composition**: The `RAG` pipeline composes an embeddings instance (for retrieval) with an LLM instance (for generation). The `similarity` parameter can be an `Embeddings` instance or any callable that returns search results [docs/pipeline/llm/rag.md:6-9]().

**Workflow Orchestration**: Workflows chain together pipelines, embeddings operations, and other workflows through a task-based system [src/python/txtai/workflow/base.py](). Tasks can invoke any callable, including pipelines resolved from `Application.pipelines` registry.

**Agent Autonomy**: Agents use tools to autonomously solve problems. Tools wrap embeddings, pipelines, and workflows, allowing agents to search knowledge bases, run AI tasks, and execute complex workflows [docs/agent/index.md:5-7]().

| Component | Primary Purpose | Key Dependencies | Access Pattern |
|-----------|----------------|------------------|----------------|
| `Embeddings` | Vector search, content storage | `Vectors`, ANN indexes, `Database` | Direct instantiation or via `Application` |
| `LLM` | Text generation | Transformers, llama.cpp, LiteLLM | Via `PipelineFactory` or `Application.pipelines` |
| `RAG` | Retrieval-augmented generation | `Embeddings`, `LLM` | Composed from embeddings + LLM instances |
| `Workflow` | Task orchestration | Pipelines, callables | Via `WorkflowFactory` or `Application.workflows` |
| `Agent` | Autonomous problem solving | `LLM`, tools (embeddings/pipelines/workflows) | Direct instantiation or via `Application.agents` |

Sources: [src/python/txtai/app/base.py:93-244](), [docs/pipeline/llm/rag.md:1-87](), [docs/agent/index.md:1-53](), [src/python/txtai/pipeline/llm/llm.md:1-68]()

## API Extension Architecture

The `API` class extends `Application` to add web service capabilities, including FastAPI integration and clustering:

```mermaid
graph TB
    subgraph "FastAPI Application"
        FastAPIApp["FastAPI app<br/>src/python/txtai/api/application.py:134"]
        Lifespan["lifespan()<br/>application.py:75-123"]
        Routers["APIRouter instances<br/>src/python/txtai/api/routers/"]
    end
    
    subgraph "API Class Hierarchy"
        Application["Application<br/>base.py:19-822<br/>Base functionality"]
        APIClass["API<br/>api/base.py:12-160<br/>Extends Application"]
        ClusterSupport["Cluster<br/>api/cluster.py<br/>Multi-shard support"]
    end
    
    subgraph "Endpoint Categories"
        EmbeddingsRouter["embeddings.py<br/>search, add, index, delete"]
        SimilarityRouter["similarity.py<br/>similarity, batchsimilarity"]
        WorkflowRouter["workflow.py<br/>Execute workflows"]
        PipelineRouter["pipeline.py<br/>LLM, RAG, etc"]
    end
    
    subgraph "Security & Extensions"
        Auth["Authorization<br/>Token validation"]
        Deps["Custom Dependencies<br/>Middleware"]
        Extensions["Extension classes<br/>Custom endpoints"]
    end
    
    Application --> APIClass
    APIClass --> ClusterSupport
    
    FastAPIApp --> Lifespan
    Lifespan --> APIClass
    
    APIClass --> EmbeddingsRouter
    APIClass --> SimilarityRouter
    APIClass --> WorkflowRouter
    APIClass --> PipelineRouter
    
    Auth --> FastAPIApp
    Deps --> FastAPIApp
    Extensions --> FastAPIApp
    
    EmbeddingsRouter --> Routers
    SimilarityRouter --> Routers
    WorkflowRouter --> Routers
    PipelineRouter --> Routers
```

**API Class Extension**: The `API` class [src/python/txtai/api/base.py:12-160]() inherits from `Application` and overrides methods like `search()` and `batchsearch()` to add cluster support. When a `cluster` configuration is present, operations are distributed across multiple shards.

**FastAPI Integration**: The application entry point [src/python/txtai/api/application.py:134]() creates a FastAPI instance that uses a lifespan context manager [src/python/txtai/api/application.py:75-123]() to initialize the `API` instance. The lifespan handler reads configuration from environment variables (`CONFIG`, `API_CLASS`).

**Router Conditional Loading**: Routers are only included if their corresponding component is configured. For example, the embeddings router is included if `embeddings` or `cluster` is in the configuration [src/python/txtai/api/application.py:96-107]().

**Security Mechanisms**: 
- Token-based authorization via the `Authorization` dependency.
- Custom dependencies injected via the `DEPENDENCIES` environment variable [src/python/txtai/api/application.py:45-50]().
- Extensions for additional endpoints via the `EXTENSIONS` environment variable [src/python/txtai/api/application.py:110-115]().

Sources: [src/python/txtai/api/base.py:12-160](), [src/python/txtai/api/application.py:1-135](), [src/python/txtai/api/routers/embeddings.py:1-281]()

## Deployment Patterns

txtai supports multiple deployment patterns from local Python to distributed cloud deployments:

| Deployment | Configuration | State Management | Scaling | Use Case |
|------------|--------------|------------------|---------|----------|
| **Local Python** | Code | In-memory | Single process | Development, notebooks, embedded [README.md:68-76]() |
| **Local API** | YAML + env vars | In-memory | Single instance | Testing, small deployments [README.md:78-86]() |
| **Docker** | YAML + env vars | Volume mounts | Single container | Reproducible environments [README.md:67]() |
| **Kubernetes** | YAML + ConfigMaps | Persistent volumes | Horizontal | Production workloads |
| **Distributed Cluster** | YAML + shard URLs | Distributed | Multiple shards | Large-scale search [src/python/txtai/api/cluster.py]() |

**Distributed Cluster**: Multiple API instances coordinated through the `Cluster` class. The cluster configuration specifies shard URLs, and the API distributes queries and aggregates results [src/python/txtai/api/base.py:23-26]().

Sources: [README.md:63-86](), [src/python/txtai/api/application.py:20-135](), [src/python/txtai/api/base.py:12-160]()

## Configuration-Driven Architecture

The application layer uses YAML configuration to wire components together without code changes:

```mermaid
graph LR
    subgraph "Configuration Structure"
        YAML["YAML Configuration"]
        EmbConfig["embeddings:<br/>path, content, etc"]
        PipeConfig["pipelines:<br/>llm, rag, summary, etc"]
        WFConfig["workflow:<br/>task definitions"]
        AgentConfig["agent:<br/>tools, llm"]
    end
    
    subgraph "Resolution Process"
        ReadConfig["Application.read()<br/>Load YAML"]
        ResolveTask["resolvetask()<br/>base.py:246-295"]
        ResolveConfig["resolveconfig()<br/>base.py:297-333"]
        FunctionLookup["function()<br/>base.py:335-355"]
    end
    
    subgraph "Component Resolution"
        PipelineLookup["self.pipelines dict<br/>Resolve pipeline names"]
        WorkflowLookup["self.workflows dict<br/>Resolve workflow names"]
        CallableFunc["PipelineFactory.create()<br/>Dynamic callable"]
    end
    
    YAML --> EmbConfig
    YAML --> PipeConfig
    YAML --> WFConfig
    YAML --> AgentConfig
    
    EmbConfig --> ReadConfig
    PipeConfig --> ReadConfig
    WFConfig --> ReadConfig
    AgentConfig --> ReadConfig
    
    ReadConfig --> ResolveTask
    ReadConfig --> ResolveConfig
    
    ResolveTask --> FunctionLookup
    ResolveConfig --> FunctionLookup
    
    FunctionLookup --> PipelineLookup
    FunctionLookup --> WorkflowLookup
    FunctionLookup --> CallableFunc
```

**Function Resolution**: The `function()` method [src/python/txtai/app/base.py:335-355]() resolves string references to actual callables. It first checks the `pipelines` registry, then the `workflows` registry, and finally attempts to create a callable via `PipelineFactory`.

**Task Resolution**: Workflow tasks can reference components by name (e.g., `"llm"`, `"rag"`), which are resolved to actual instances [src/python/txtai/app/base.py:246-295](). Special task types like `"index"` and `"search"` are converted to appropriate method calls [src/python/txtai/app/base.py:263-282]().

Example configuration structure:
```yaml
embeddings:
  path: sentence-transformers/all-MiniLM-L6-v2
  content: true

llm:
  path: Qwen/Qwen3-4B-Instruct

rag:
  path: llm  # References llm pipeline
  
workflow:
  myworkflow:
    tasks:
      - action: rag  # References rag pipeline
      - action: index  # Resolves to Application.add + Application.index
```

Sources: [src/python/txtai/app/base.py:24-355](), [README.md:74-82]()

## Data Flow Patterns

Data flows through the system in different patterns depending on the operation:

```mermaid
graph TB
    subgraph "Search Flow"
        Query["User Query"]
        AppSearch["Application.search()<br/>base.py:357-381"]
        EmbSearch["Embeddings.search()<br/>Vector + SQL + Graph"]
        ANN["ANN.search()<br/>Vector similarity"]
        SQL["Database.search()<br/>SQL WHERE clause"]
        Results["Search Results"]
    end
    
    subgraph "Index Flow"
        Docs["Documents"]
        AppAdd["Application.add()<br/>base.py:412-437"]
        DocumentsClass["Documents()<br/>Batch accumulator"]
        AppIndex["Application.index()<br/>base.py:469-496"]
        EmbIndex["Embeddings.index()<br/>Build vectors"]
        VectorsEncode["Vectors.encode()<br/>Generate embeddings"]
        ANNAdd["ANN.add()<br/>Store vectors"]
        DBInsert["Database.insert()<br/>Store content"]
    end
    
    subgraph "RAG Flow"
        RAGQuery["RAG Query"]
        RAGPipeline["RAG.__call__()<br/>rag.py"]
        Retrieve["Embeddings.search()<br/>Retrieval stage"]
        Context["Build context<br/>Top-K results"]
        Generate["LLM generation<br/>With context"]
        Answer["Generated Answer"]
    end
    
    Query --> AppSearch
    AppSearch --> EmbSearch
    EmbSearch --> ANN
    EmbSearch --> SQL
    ANN --> Results
    SQL --> Results
    
    Docs --> AppAdd
    AppAdd --> DocumentsClass
    DocumentsClass --> AppIndex
    AppIndex --> EmbIndex
    EmbIndex --> VectorsEncode
    VectorsEncode --> ANNAdd
    VectorsEncode --> DBInsert
    
    RAGQuery --> RAGPipeline
    RAGPipeline --> Retrieve
    Retrieve --> Context
    Context --> Generate
    Generate --> Answer
```

**Search Flow**: User query enters through `Application.search()` [src/python/txtai/app/base.py:357-381](), which orchestrates vector, SQL, and graph search via `Embeddings.search()`.

**Index Flow**: Documents are batched via `Application.add()` [src/python/txtai/app/base.py:412-437]() and indexed via `Application.index()` [src/python/txtai/app/base.py:469-496](). Embeddings are generated and stored in both ANN index and content database.

**RAG Flow**: Query enters the `RAG` pipeline [docs/pipeline/llm/rag.md:34-46](). Retrieval finds relevant context, which is formatted into a prompt for the LLM to generate an answer.

Sources: [src/python/txtai/app/base.py:357-496](), [docs/pipeline/llm/rag.md:1-87]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/install.md](docs/install.md)
- [setup.py](setup.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



This page covers the installation methods and requirements for txtai. For information about deployment strategies and running txtai in production environments, see [Deployment](#10). For details on the development environment and build system, see [Build System](#11.1).

## Overview

txtai can be installed through multiple methods depending on your use case:

- **pip** - Standard Python package installation via PyPI [docs/install.md:9]()
- **conda** - Community-supported conda-forge package [docs/install.md:170]()
- **Docker** - Pre-built container images for CPU and GPU [docs/cloud.md:13]()
- **Source** - Direct installation from GitHub repository [docs/install.md:163]()

The base installation provides core functionality (embeddings, basic pipelines). Optional features are available through extras packages that install additional dependencies only when needed [setup.py:15-140]().

Sources: [setup.py:1-170](), [docs/install.md:1-179]()

## Installation Methods

### Standard Installation (pip)

```mermaid
graph TB
    User["User"]
    PyPI["PyPI Package Registry"]
    BaseInstall["pip install txtai"]
    CoreDeps["Core Dependencies"]
    OptionalExtras["Optional Extras"]
    
    User -->|"Basic install"| BaseInstall
    BaseInstall --> PyPI
    PyPI --> CoreDeps
    
    User -->|"Feature install"| OptionalExtras
    OptionalExtras --> PyPI
    
    CoreDeps --> faiss["faiss-cpu>=1.7.1.post2"]
    CoreDeps --> msgpack["msgpack>=1.0.7"]
    CoreDeps --> torch["torch>=2.4"]
    CoreDeps --> transformers["transformers>=4.56.2"]
    CoreDeps --> huggingface["huggingface-hub>=0.34.0"]
    CoreDeps --> numpy["numpy>=1.18.4"]
    CoreDeps --> pyyaml["pyyaml>=5.3"]
    
    OptionalExtras --> all["[all]"]
    OptionalExtras --> api["[api]"]
    OptionalExtras --> pipeline["[pipeline]"]
    OptionalExtras --> vectors["[vectors]"]
```

**Basic Installation:**

The simplest installation provides core txtai functionality:

```bash
pip install txtai
```

This installs the required dependencies defined in `setup.py`:
- `faiss-cpu>=1.7.1.post2` [setup.py:9]()
- `msgpack>=1.0.7` [setup.py:9]()
- `torch>=2.4` [setup.py:9]()
- `transformers>=4.56.2` [setup.py:9]()
- Plus base transformers dependencies: `huggingface-hub`, `numpy`, `pyyaml`, `regex`, `safetensors` [setup.py:12]()

**Python Version Requirement:**

Python 3.10 or higher is required [setup.py:158](). Using a Python virtual environment is recommended [docs/install.md:12]().

Sources: [setup.py:8-12](), [docs/install.md:6-12]()

### Optional Dependencies (Extras)

```mermaid
graph LR
    txtai["txtai base"]
    
    subgraph "Component Extras"
        agent["agent"]
        ann["ann"]
        api["api"]
        cloud["cloud"]
        console["console"]
        database["database"]
        graph["graph"]
        model["model"]
        scoring["scoring"]
        vectors["vectors"]
        workflow["workflow"]
    end
    
    subgraph "Pipeline Extras"
        pipeline_audio["pipeline-audio"]
        pipeline_data["pipeline-data"]
        pipeline_image["pipeline-image"]
        pipeline_llm["pipeline-llm"]
        pipeline_text["pipeline-text"]
        pipeline_train["pipeline-train"]
    end
    
    subgraph "Convenience Extras"
        pipeline["pipeline"]
        similarity["similarity"]
        all["all"]
    end
    
    txtai -.-> agent
    txtai -.-> ann
    txtai -.-> api
    txtai -.-> cloud
    txtai -.-> console
    txtai -.-> database
    txtai -.-> graph
    txtai -.-> model
    txtai -.-> scoring
    txtai -.-> vectors
    txtai -.-> workflow
    
    pipeline --> pipeline_audio
    pipeline --> pipeline_data
    pipeline --> pipeline_image
    pipeline --> pipeline_llm
    pipeline --> pipeline_text
    pipeline --> pipeline_train
    
    similarity --> ann
    similarity --> vectors
    
    all --> agent
    all --> api
    all --> cloud
    all --> console
    all --> database
    all --> graph
    all --> model
    all --> pipeline
    all --> similarity
    all --> workflow
    all --> scoring
```

txtai uses an optional dependency system defined in `setup.py` to minimize required installations. Extras are installed using bracket notation:

```bash
# Single extra
pip install txtai[api]

# Multiple extras
pip install txtai[pipeline,workflow]

# All features
pip install txtai[all]
```

**Available Extras:**

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `agent` | Autonomous agent system | `smolagents>=1.23`, `mcpadapt>=0.1.0`, `jinja2` [setup.py:30]() |
| `ann` | Additional ANN backends | `annoy`, `hnswlib`, `pgvector`, `sqlite-vec`, `scikit-learn` [setup.py:32-42]() |
| `api` | FastAPI web service | `fastapi>=0.94.0`, `uvicorn>=0.12.1`, `fastapi-mcp` [setup.py:44-52]() |
| `cloud` | Cloud storage integration | `apache-libcloud>=3.3.1`, `fasteners` [setup.py:54]() |
| `console` | Rich terminal UI | `rich>=12.0.1` [setup.py:56]() |
| `database` | Additional database backends | `duckdb>=0.8.0`, `sqlalchemy>=2.0.20`, `pillow` [setup.py:58]() |
| `graph` | Graph networks/topic modeling | `grand-cypher`, `grand-graph`, `networkx>=2.7.1` [setup.py:60]() |
| `model` | ONNX export support | `onnx>=1.11.0`, `onnxruntime>=1.11.0` [setup.py:62]() |
| `pipeline-audio` | Audio processing pipelines | `sounddevice`, `soundfile`, `ttstokenizer`, `webrtcvad-wheels` [setup.py:64-72]() |
| `pipeline-data` | Data extraction pipelines | `beautifulsoup4`, `chonkie`, `docling`, `nltk`, `pandas`, `tika` [setup.py:74]() |
| `pipeline-image` | Image processing pipelines | `imagehash`, `pillow`, `timm` [setup.py:76]() |
| `pipeline-llm` | LLM integration | `litellm>=1.37.16`, `llama-cpp-python>=0.2.75`, `httpx` [setup.py:78]() |
| `pipeline-text` | Text processing pipelines | `gliner`, `sentencepiece`, `staticvectors` [setup.py:80]() |
| `pipeline-train` | Model training | `accelerate`, `bitsandbytes`, `peft`, `onnxmltools`, `skl2onnx` [setup.py:82-90]() |
| `pipeline` | All pipeline extras | Combines all `pipeline-*` extras [setup.py:92-99]() |
| `scoring` | Additional scoring methods | `sqlalchemy>=2.0.20` [setup.py:101]() |
| `vectors` | Additional vector methods | `litellm`, `llama-cpp-python`, `model2vec`, `sentence-transformers`, `skops` [setup.py:103-112]() |
| `workflow` | Workflow orchestration | `croniter`, `openpyxl`, `pandas`, `requests`, `xmltodict` [setup.py:114-122]() |
| `similarity` | Legacy combined extra | Combines `ann` + `vectors` [setup.py:125]() |
| `all` | All features except dev | Installs all production extras [setup.py:127-139]() |
| `dev` | Development tools | `black`, `coverage`, `pylint`, `mkdocs-material`, `httpx` [setup.py:18-28]() |

Sources: [setup.py:14-139](), [docs/install.md:14-126]()

## Environment-Specific Prerequisites

### Linux

The `AudioStream` and `Microphone` pipelines require system libraries [docs/install.md:131-133]():

```bash
sudo apt-get update
sudo apt-get install libportaudio2 libsndfile1
```

These are installed in the CI environment [.github/workflows/build.yml:31-32]().

### macOS

Several system dependencies and environment configurations may be needed [docs/install.md:135-140]():

```bash
# PortAudio for audio pipelines
brew install portaudio

# Optional: libomp for older Faiss versions
brew install libomp
```

The CI environment sets specific environment variables for macOS builds [.github/workflows/build.yml:38-41]():

```bash
export PYTORCH_MPS_DISABLE=1
export LLAMA_NO_METAL=1
export TIKA_STARTUP_SLEEP=30
export TIKA_STARTUP_MAX_RETRY=10
```

### Windows

Windows requires Visual C++ Build Tools for compiling optional dependencies [docs/install.md:141-143]():

- Install [C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
- Set encoding environment variable [.github/workflows/build.yml:48]():

```powershell
$env:PYTHONIOENCODING="utf-8"
```

Sources: [docs/install.md:127-146](), [.github/workflows/build.yml:29-52]()

## CPU-Only Installation

```mermaid
graph TB
    Scenario{"GPU Available?"}
    
    Scenario -->|"No"| CPUPath["CPU-Only Installation"]
    Scenario -->|"Yes"| GPUPath["Standard Installation<br/>with GPU support"]
    
    CPUPath --> CPUTorch["Install CPU-only PyTorch"]
    CPUTorch --> InstallTxtai["Install txtai"]
    
    CPUTorch --> Command["pip install txtai torch==2.10.0+cpu<br/>-f https://download.pytorch.org/whl/torch"]
    
    GPUPath --> StandardInstall["pip install txtai"]
    
    CPUPath --> BenefitSize["Smaller image size"]
    CPUPath --> BenefitDeps["Fewer dependencies"]
    
    CPUPath -.->|"Recommended for"| APIServices["API services without local models"]
    CPUPath -.->|"Recommended for"| LlamaCpp["llama.cpp inference"]
    CPUPath -.->|"Recommended for"| CloudLLM["Cloud LLM APIs"]
```

The default installation includes PyTorch with GPU support. For CPU-only environments, install the CPU-only version [docs/install.md:147-154]():

```bash
pip install txtai torch==2.10.0+cpu \
  -f https://download.pytorch.org/whl/torch
```

This approach is used in the `txtai-cpu` Docker image to reduce image size [docker/base/Dockerfile:30]().

Sources: [docs/install.md:147-157](), [docker/base/Dockerfile:30]()

## Installing from Source

For development or accessing unreleased features [docs/install.md:158-162]():

```bash
# Latest from master branch
pip install git+https://github.com/neuml/txtai

# With extras
pip install git+https://github.com/neuml/txtai#egg=txtai[pipeline]
```

Sources: [docs/install.md:158-167]()

## Conda Installation

A community-supported package is available via conda-forge [docs/install.md:168-170]():

```bash
conda install -c conda-forge txtai
```

Sources: [docs/install.md:168-174]()

## Container Installation

```mermaid
graph TB
    subgraph "Docker Hub Images"
        CPUImage["neuml/txtai-cpu<br/>Smaller, CPU-only PyTorch"]
        GPUImage["neuml/txtai-gpu<br/>Full GPU support"]
    end
    
    subgraph "Custom Build"
        Dockerfile["docker/base/Dockerfile"]
        BuildArgs["Build Arguments"]
    end
    
    BuildArgs --> BaseImage["BASE_IMAGE<br/>Default: python:3.10-slim"]
    BuildArgs --> GPU["GPU<br/>Enable GPU support"]
    BuildArgs --> Components["COMPONENTS<br/>Default: [all]"]
    BuildArgs --> PythonVer["PYTHON_VERSION<br/>Default: 3"]
    
    Dockerfile --> Process["Build Process"]
    BaseImage --> Process
    GPU --> Process
    Components --> Process
    PythonVer --> Process
    
    Process --> SystemPkgs["Install system packages<br/>libgomp1, libportaudio2,<br/>libsndfile1, git, gcc, g++"]
    SystemPkgs --> PythonSetup["Setup Python environment"]
    PythonSetup --> TorchInstall["Install PyTorch<br/>(CPU-only if no GPU)"]
    TorchInstall --> TxtaiInstall["pip install txtai[COMPONENTS]"]
    TxtaiInstall --> NLTK["Download NLTK data"]
    NLTK --> Cleanup["Remove build tools"]
```

Pre-built Docker images are available on Docker Hub [docs/cloud.md:13]():

```bash
# CPU-only image (smaller)
docker pull neuml/txtai-cpu

# GPU-enabled image
docker pull neuml/txtai-gpu
```

**Model Caching:**

Base images download models on each container start. For production, cache models by mounting a volume for the transformers cache [docs/cloud.md:15-20]():

```bash
docker run -v /local/models:/models \
  -e TRANSFORMERS_CACHE=/models \
  --rm -it neuml/txtai-cpu
```

**Custom Builds:**

Build locally with custom configuration [docker/base/Dockerfile:1-39]():

```bash
# Build Ubuntu 22.04 with Python 3.10
docker build -t txtai \
  --build-arg BASE_IMAGE=ubuntu:22.04 \
  --build-arg PYTHON_VERSION=3.10 .
```

The Dockerfile supports these build arguments [docker/base/Dockerfile:2-15]():
- `BASE_IMAGE` - Base Python image (default: `python:3.10-slim`)
- `GPU` - Enable GPU PyTorch if set
- `TARGETARCH` - Target CPU architecture
- `PYTHON_VERSION` - Python version for system binaries
- `COMPONENTS` - txtai extras to install (default: `[all]`)

Sources: [docs/cloud.md:13-42](), [docker/base/Dockerfile:1-39]()

## Installation Verification

After installation, verify txtai is working:

```python
from txtai.version import __version__
print(f"txtai version: {__version__}")
```

The current version is defined in `txtai/version.py` [src/python/txtai/version.py:6]().

**CI Verification Process:**

The GitHub Actions workflow [.github/workflows/build.yml:54-59]() demonstrates the verification process:

```bash
pip install -U wheel
pip install .[all,dev]
python -c "import nltk; nltk.download(['punkt', 'punkt_tab', 'averaged_perceptron_tagger_eng'])"
make data coverage
```

Sources: [src/python/txtai/version.py:1-6](), [.github/workflows/build.yml:54-66]()

## Troubleshooting

**Common Issues:**

1. **Missing system libraries** - Install platform-specific prerequisites (PortAudio, libsndfile) [docs/install.md:131-140]().
2. **Build failures on Windows** - Ensure Visual C++ Build Tools are installed [docs/install.md:141-143]().
3. **Import errors with optional features** - Check `testoptional.py` to see which extras are required for specific classes. For example, `Agent` requires the `agent` extra [test/python/testoptional.py:103-106](), and `DuckDB` requires the `database` extra [test/python/testoptional.py:179-180]().

Sources: [docs/install.md:145-146](), [test/python/testoptional.py:1-263]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/__init__.py](src/python/txtai/__init__.py)
- [src/python/txtai/pipeline/__init__.py](src/python/txtai/pipeline/__init__.py)

</details>



This document provides a high-level overview of the four fundamental components that form the architectural foundation of txtai. These components work together to provide an all-in-one solution for semantic search, LLM orchestration, and autonomous agents.

For detailed technical specifications, implementation details, and API references, see the dedicated child pages for [Embeddings Database](#2.1), [Pipelines](#2.2), [Workflows](#2.3), [Agents](#2.4), and [LLM Integration](#2.5).

## Core Architecture Overview

txtai is structured into four primary layers that bridge the gap between raw data and autonomous reasoning.

```mermaid
graph TD
    subgraph "Code Entity Space: txtai.app"
        App["Application [txtai.app.Application]"]
    end
    
    subgraph "Core Components"
        Embeddings["Embeddings [txtai.embeddings.Embeddings]"]
        Pipelines["Pipelines [txtai.pipeline.base.Pipeline]"]
        Workflows["Workflows [txtai.workflow.base.Workflow]"]
        Agents["Agents [txtai.agent.base.Agent]"]
    end
    
    App --> Embeddings
    App --> Pipelines
    App --> Workflows
    App --> Agents
    
    Embeddings --> ANN["ANN Index"]
    Embeddings --> Relational["Relational DB"]
    Embeddings --> Graph["Semantic Graph"]
    
    Workflows --> Tasks["Tasks [txtai.workflow.task.base.Task]"]
    Tasks --> Pipelines
    
    Agents --> Tools["Tools [smolagents.Tool]"]
    Tools --> Embeddings
    Tools --> Pipelines
    Tools --> Workflows
```

Sources:
- [src/python/txtai/__init__.py:8-12]()
- [README.md:30-47]()

## 1. Embeddings Database ([Embeddings Database](#2.1))
The `Embeddings` class is the foundational component of txtai. It is a "unification" of three storage and indexing technologies:
*   **Vector Index**: Dense and sparse indexes (Faiss, Hnswlib, etc.) for similarity search.
*   **Relational Database**: Content storage and SQL query support (SQLite, DuckDB).
*   **Graph Network**: Modeling relationships between data points for topic analysis and path traversal.

It provides a unified interface for `index`, `search`, and `upsert` operations.

Sources:
- [src/python/txtai/embeddings/base.py:24-112]()
- [README.md:35-37]()

## 2. Pipelines ([Pipelines](#2.2))
Pipelines are modular units of AI logic powered by language models. They handle specific tasks such as text extraction, translation, summarization, and transcription.
*   **Text Pipelines**: `LLM`, `RAG`, `Summary`, `Translation`, `Labels`.
*   **Audio/Image**: `Transcription`, `TextToSpeech`, `Caption`, `Objects`.
*   **Data**: `Textractor`, `Segmentation`, `Tabular`.

Pipelines follow a factory pattern via `PipelineFactory` to instantiate the correct model backend.

Sources:
- [src/python/txtai/pipeline/__init__.py:5-17]()
- [docs/pipeline/llm/llm.md:6-12]()

## 3. Workflows ([Workflows](#2.3))
Workflows orchestrate multiple pipelines and functions into a single execution graph. They are designed for high-performance streaming and batch processing of data.
*   **Task Abstraction**: Each step in a workflow is a `Task`.
*   **Streaming**: Workflows use Python generators to process data without loading everything into memory.
*   **Logic**: Workflows can aggregate business logic, connecting disparate pipelines into a cohesive service.

Sources:
- [src/python/txtai/workflow/base.py:1-40]()
- [README.md:46]()

## 4. Agents ([Agents](#2.4))
Agents are autonomous systems built on the `smolagents` framework. They use Large Language Models (LLMs) to reason through complex, multi-step problems by selecting and executing tools.
*   **Tool System**: Agents can use `Embeddings`, `Pipelines`, and `Workflows` as tools.
*   **Autonomy**: Unlike static workflows, agents iteratively plan and act based on intermediate results.
*   **Collaboration**: Agents can be assigned to "teams" where one agent uses another as a specialized tool.

Sources:
- [docs/agent/index.md:5-13]()
- [docs/usecases.md:39-47]()

## LLM Integration ([LLM Integration](#2.5))
txtai provides a unified interface to Large Language Models through the `LLM` pipeline. It supports multiple backends:
*   **Transformers**: Local Hugging Face models.
*   **llama.cpp**: GGUF models for efficient local inference.
*   **LiteLLM**: Integration with external APIs (OpenAI, Anthropic, etc.).
*   **OpenCode**: Integration with OpenCode servers.

Sources:
- [docs/pipeline/llm/llm.md:61-100]()

## System Interaction Diagram

This diagram illustrates how a user request flows through the core code entities.

```mermaid
sequenceDiagram
    participant U as User/Client
    participant A as Agent [txtai.agent.Agent]
    participant W as Workflow [txtai.workflow.Workflow]
    participant P as Pipeline [txtai.pipeline.LLM/RAG]
    participant E as Embeddings [txtai.embeddings.Embeddings]

    U->>A: "Research alien life and write a report"
    A->>A: Reason: Need to search Wikipedia
    A->>E: tool_search("alien life")
    E-->>A: Return vector search results
    A->>A: Reason: Need more current info
    A->>W: execute_web_search_workflow()
    W->>P: Call Textractor/WebSearch
    P-->>W: Raw HTML/Text
    W-->>A: Summarized Web Data
    A->>P: Call LLM(context + prompt)
    P-->>A: Final Markdown Report
    A->>U: Deliver Report
```

Sources:
- [docs/agent/index.md:71-80]()
- [examples/79_RAG_is_more_than_Vector_Search.ipynb:126-142]()

---

# Page: Embeddings Database

# Embeddings Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/further.md](docs/further.md)
- [docs/index.md](docs/index.md)
- [docs/why.md](docs/why.md)
- [examples/01_Introducing_txtai.ipynb](examples/01_Introducing_txtai.ipynb)
- [examples/76_Whats_new_in_txtai_9_0.ipynb](examples/76_Whats_new_in_txtai_9_0.ipynb)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)

</details>



## Purpose and Scope

The Embeddings Database is txtai's foundational component that provides semantic search capabilities by combining three distinct data structures: vector indexes (dense and sparse), relational content storage, and graph networks. This page introduces the architecture, core components, and basic operations of the `Embeddings` class.

The `Embeddings` class serves as the primary interface for indexing, searching, and managing AI-powered data. It integrates vector models (Transformers, word vectors), ANN backends (Faiss, Hnswlib), relational databases (SQLite, DuckDB), and graph libraries (NetworkX) into a unified system.

Sources: [src/python/txtai/embeddings/base.py:22-27](), [docs/index.md:37-41]()

## Architecture Overview

The `Embeddings` class orchestrates multiple specialized subsystems to enable hybrid semantic search. Each subsystem can be enabled or disabled through configuration, allowing lightweight deployments or full-featured semantic databases.

### Core System Architecture

The following diagram bridges the natural language concepts of an embeddings database to the specific code entities in the `txtai` codebase.

```mermaid
graph TB
    subgraph "Embeddings Class [src/python/txtai/embeddings/base.py]"
        Embeddings["Embeddings Class"]
        
        subgraph "Vector Subsystem"
            model["self.model<br/>(Vectors instance)"]
            ann["self.ann<br/>(ANN instance)"]
            reducer["self.reducer<br/>(Reducer instance)"]
            scoring["self.scoring<br/>(Scoring instance)"]
        end
        
        subgraph "Storage Subsystem"
            database["self.database<br/>(Database instance)"]
            ids["self.ids<br/>(IndexIds instance)"]
            functions["self.functions<br/>(Functions instance)"]
        end
        
        subgraph "Graph Subsystem"
            graph["self.graph<br/>(Graph instance)"]
        end
        
        subgraph "Advanced Features"
            indexes["self.indexes<br/>(Indexes instance)"]
            query["self.query<br/>(Query instance)"]
            archive["self.archive<br/>(Archive instance)"]
        end
    end
    
    Embeddings --> model
    Embeddings --> ann
    Embeddings --> database
    Embeddings --> scoring
    Embeddings --> graph
    
    model --> ann
    model --> reducer
    scoring --> ann
    
    database --> functions
    database --> ids
    
    Embeddings --> indexes
    Embeddings --> query
    Embeddings --> archive
```

Sources: [src/python/txtai/embeddings/base.py:40-74](), [src/python/txtai/embeddings/base.py:17-18]()

### Component Initialization Flow

Components are initialized lazily or during the `configure()` call based on the provided configuration dictionary.

```mermaid
graph LR
    Config["Configuration Dict"] --> Configure["self.configure(config)<br/>line 761"]
    Configure --> DefaultSparse["self.defaultsparse()<br/>line 848"]
    Configure --> LoadVectors["self.loadvectors()<br/>line 875"]
    
    DefaultSparse --> ScoringFactory["ScoringFactory.create()<br/>line 14"]
    LoadVectors --> VectorsFactory["VectorsFactory.create()<br/>line 15"]
    
    ScoringFactory --> scoring["self.scoring"]
    VectorsFactory --> model["self.model"]
    
    Index["index() called"] --> InitIndex["self.initindex()<br/>line 785"]
    InitIndex --> CreateDatabase["self.createdatabase()<br/>line 1083"]
    InitIndex --> CreateANN["self.createann()<br/>line 962"]
    InitIndex --> CreateScoring["self.createscoring()<br/>line 1057"]
    InitIndex --> CreateGraph["self.creategraph()<br/>line 1144"]
    
    CreateDatabase --> DatabaseFactory["DatabaseFactory.create()"]
    CreateANN --> ANNFactory["ANNFactory.create()"]
    CreateGraph --> GraphFactory["GraphFactory.create()"]
```

Sources: [src/python/txtai/embeddings/base.py:761-877](), [src/python/txtai/embeddings/base.py:785-821](), [src/python/txtai/embeddings/base.py:9-15]()

## Core Components

### Vector Models and Indexes
The `Embeddings` instance manages the transformation of data into numerical space.
*   **Dense Vectors**: Handled by `self.model` (a `Vectors` object). It transforms input data into dense similarity vectors using models like Sentence Transformers.
*   **ANN Index**: Handled by `self.ann`. It stores vectors and performs Approximate Nearest Neighbor search using backends like `Faiss`, `Hnswlib`, or `NumPy`.
*   **Sparse Vectors**: Handled by `self.scoring`. Supports BM25, TF-IDF, and learned sparse retrieval models like SPLADE.
*   **Dimensionality Reduction**: Handled by `self.reducer`. Uses PCA/LSA to reduce vector sizes, primarily for word vector models.

Sources: [src/python/txtai/embeddings/base.py:43-50](), [src/python/txtai/embeddings/base.py:64-65](), [examples/76_Whats_new_in_txtai_9_0.ipynb:53-61]()

### Content Storage and SQL
The `self.database` attribute (a `Database` object) manages relational storage.
*   **Metadata Storage**: When `content: True` is set, the original text and associated metadata are stored in a relational database (SQLite or DuckDB).
*   **SQL Engine**: Enables complex queries using SQL syntax, including the custom `SIMILAR()` function for hybrid vector-relational search.
*   **Index IDs**: If content storage is disabled, `self.ids` maintains a mapping between internal ANN indices and external document IDs.

Sources: [src/python/txtai/embeddings/base.py:52-60](), [src/python/txtai/embeddings/base.py:1083-1103]()

### Graph Networks
The `self.graph` attribute (a `Graph` object) enables relationship modeling.
*   **Topic Modeling**: Automatically discovers topics and builds a graph of related documents.
*   **Semantic Relationships**: Nodes represent documents, and edges represent semantic similarity, allowing for graph-based RAG and pathfinding.

Sources: [src/python/txtai/embeddings/base.py:61-62](), [src/python/txtai/embeddings/base.py:152-153]()

## Primary Operations

### Indexing Operation
The `index` method builds a new embeddings database. It is a multi-stage process involving data streaming, vector transformation, and index construction.

```mermaid
graph TD
    Docs["documents (iterable)"] --> IndexCall["index(documents)<br/>line 103"]
    IndexCall --> Init["initindex()<br/>line 785"]
    
    subgraph "Transformation Loop [src/python/txtai/embeddings/index.py]"
        Stream["Stream(self)"]
        Transform["Transform(self)"]
        Stream --> Docs
        Transform --> Stream
    end
    
    Transform --> Vectors["Vectors.batchtransform()"]
    Vectors --> Reducer["Reducer(embeddings)<br/>if PCA enabled"]
    
    Reducer --> ANN["ANN.index(embeddings)<br/>line 136"]
    ANN --> Scoring["Scoring.index()<br/>if sparse enabled"]
    Scoring --> Subindexes["Indexes.index()<br/>if subindexes exist"]
    Subindexes --> Graph["Graph.index()<br/>line 153"]
```

Sources: [src/python/txtai/embeddings/base.py:103-153](), [src/python/txtai/embeddings/index.py:17-18]()

### Search Operation
The `search` method provides a unified interface for querying the database.

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Semantic Search** | Natural language queries transformed to vectors. | `self.ann.search()` |
| **SQL Search** | Filtering metadata using SQL `WHERE` clauses. | `self.database.search()` |
| **Hybrid Search** | Combining dense and sparse (keyword) results. | `self.scoring` + `self.ann` |
| **Graph Search** | Traversing the relationship network. | `self.graph.search()` |

Sources: [src/python/txtai/embeddings/base.py:356-404](), [src/python/txtai/embeddings/search.py:18]()

### Persistence
The `save` and `load` methods handle index serialization. `txtai` supports saving to local directories, compressed archives (tar, zip), and cloud storage (S3, Azure, GCS, Hugging Face Hub).

```python
# Saving to a local directory
embeddings.save("index_dir")

# Saving to a compressed archive
embeddings.save("index.tar.gz")

# Loading from cloud storage
embeddings.load("s3://my-bucket/index")
```

Sources: [src/python/txtai/embeddings/base.py:532-662](), [test/python/testembeddings.py:427-448]()

## Summary of Key Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `Embeddings` | `src/python/txtai/embeddings/base.py` | Main entry point and orchestrator. |
| `Transform` | `src/python/txtai/embeddings/index.py` | Handles data transformation into vectors. |
| `Search` | `src/python/txtai/embeddings/search.py` | Logic for executing complex queries. |
| `Stream` | `src/python/txtai/embeddings/index.py` | Manages document iteration and batching. |
| `Configuration` | `src/python/txtai/embeddings/index.py` | Handles parameter validation and persistence. |

Sources: [src/python/txtai/embeddings/base.py:17-18](), [src/python/txtai/embeddings/index.py:17-18]()

---

# Page: Pipelines

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/data/tokenizer.md](docs/pipeline/data/tokenizer.md)
- [docs/pipeline/index.md](docs/pipeline/index.md)
- [mkdocs.yml](mkdocs.yml)
- [src/python/txtai/models/models.py](src/python/txtai/models/models.py)
- [src/python/txtai/pipeline/data/tokenizer.py](src/python/txtai/pipeline/data/tokenizer.py)
- [src/python/txtai/pipeline/factory.py](src/python/txtai/pipeline/factory.py)
- [src/python/txtai/pipeline/hfmodel.py](src/python/txtai/pipeline/hfmodel.py)
- [src/python/txtai/pipeline/hfpipeline.py](src/python/txtai/pipeline/hfpipeline.py)
- [src/python/txtai/pipeline/tensors.py](src/python/txtai/pipeline/tensors.py)
- [src/python/txtai/workflow/task/factory.py](src/python/txtai/workflow/task/factory.py)

</details>



Pipelines are txtai's modular processing framework for AI tasks. Each pipeline wraps a specific capability—such as text generation, transcription, translation, or image captioning—behind a simple callable interface. Pipelines can be instantiated directly in Python, configured via YAML, or invoked through the API service.

This page provides an overview of the pipeline framework, its architecture, and how pipelines integrate with other txtai components.

## Pipeline Interface

All txtai pipelines implement a minimal interface: a `__call__` method that accepts inputs and returns outputs. This design allows pipelines to wrap machine learning models, data processing functions, or any callable logic.

The core architecture relies on a hierarchy of base classes that handle tensor processing, model loading, and Hugging Face Transformers integration.

### Pipeline Class Hierarchy

```mermaid
graph TD
    subgraph "Base Classes"
        Pipeline["Pipeline<br/>(base.py)"]
        Tensors["Tensors<br/>(tensors.py)"]
        HFPipeline["HFPipeline<br/>(hfpipeline.py)"]
        HFModel["HFModel<br/>(hfmodel.py)"]
    end

    subgraph "Specialized Implementations"
        LLM["LLM Pipeline"]
        RAG["RAG Pipeline"]
        Tokenizer["Tokenizer<br/>(tokenizer.py)"]
        Transcription["Transcription Pipeline"]
    end

    Pipeline --> Tensors
    Tensors --> HFPipeline
    Tensors --> HFModel
    Pipeline --> Tokenizer
    HFPipeline --> LLM
    HFModel --> RAG
    HFPipeline --> Transcription

    style Pipeline fill:none,stroke-width:2px
    style Tensors fill:none,stroke-width:2px
```

**Pipeline Base Architecture**

Sources: [src/python/txtai/pipeline/base.py:1-12](), [src/python/txtai/pipeline/tensors.py:10-14](), [src/python/txtai/pipeline/hfpipeline.py:15-19](), [src/python/txtai/pipeline/hfmodel.py:9-12](), [src/python/txtai/pipeline/data/tokenizer.py:13-26]()

### Core Base Classes

| Class | Purpose | Source |
|-------|---------|--------|
| `Pipeline` | The root abstract class requiring a `__call__` method. | [src/python/txtai/pipeline/base.py]() |
| `Tensors` | Adds support for tensor processing frameworks (currently PyTorch) and model quantization. | [src/python/txtai/pipeline/tensors.py:10-14]() |
| `HFPipeline` | A light wrapper around the Hugging Face `transformers.pipeline` component. Handles device placement and quantization. | [src/python/txtai/pipeline/hfpipeline.py:15-21]() |
| `HFModel` | Backed by a raw Hugging Face model. Includes logic for batching and handling overflowing tokens during tokenization. | [src/python/txtai/pipeline/hfmodel.py:9-12]() |

## Pipeline Factory and Creation

Pipelines are typically instantiated through the `PipelineFactory`, which allows for dynamic loading based on short names or full class paths.

```mermaid
graph LR
    Config["YAML/Dict Config"] --> Factory["PipelineFactory.create()"]
    Factory --> Resolver["Resolver<br/>(util.py)"]
    Resolver --> Instance["Pipeline Instance"]
    
    subgraph "Factory Logic"
        Factory -- "Short Name" --> List["PipelineFactory.list()"]
        List -- "Search Modules" --> Members["inspect.getmembers()"]
    end
```

**Pipeline Factory Flow**

Sources: [src/python/txtai/pipeline/factory.py:14-17](), [src/python/txtai/pipeline/factory.py:39-55](), [src/python/txtai/pipeline/factory.py:58-77]()

The `PipelineFactory.list()` method dynamically discovers all classes in the `txtai.pipeline` module that inherit from `Pipeline` and implement `__call__` [src/python/txtai/pipeline/factory.py:72-75]().

## Pipeline Categories

txtai organizes pipelines into several categories based on their input/output modalities:

| Category | Example Pipelines | Purpose |
|----------|-------------------|---------|
| **Text** | LLM, RAG, Summary, Translation, Labels, Similarity, Reranker, Entity | Natural language understanding and generation. |
| **Audio** | Transcription, TextToSpeech, TextToAudio, AudioMixer, AudioStream, Microphone | Speech-to-text and audio synthesis. |
| **Data** | Textractor, Segmentation, Tabular, Tokenizer, FileToHTML, HTMLToMarkdown | Document parsing and structural transformation. |
| **Image** | Caption, Objects, ImageHash | Computer vision and visual metadata extraction. |
| **Training** | Trainer, HF ONNX, ML ONNX | Model fine-tuning and optimization/export. |

Sources: [docs/pipeline/index.md:16-46](), [src/python/txtai/pipeline/data/tokenizer.py:1-12]()

## Usage Patterns

### Direct Python Usage
Pipelines can be used as standard Python objects. Many inherit from `HFPipeline` or `HFModel` to leverage GPU acceleration and automatic model downloading.

```python
from txtai.pipeline import Tokenizer, Translation

# Data pipeline (no ML model)
tokenizer = Tokenizer(lowercase=True)
tokens = tokenizer("Hello World")

# Text pipeline (ML model)
translate = Translation()
result = translate("Hello World", "es")
```

Sources: [src/python/txtai/pipeline/data/tokenizer.py:36-56](), [docs/pipeline/data/tokenizer.md:14-38]()

### Configuration-Driven Usage
Pipelines are often defined in YAML. The `Application` layer uses the `PipelineFactory` to instantiate these during startup.

```yaml
# config.yml
tokenizer:
  lowercase: true
  alphanum: true

translation:
  path: facebook/m2m100_418M
```

Sources: [docs/pipeline/data/tokenizer.md:45-54](), [src/python/txtai/pipeline/factory.py:39-42]()

## Model and Device Management

The `Models` utility class provides centralized logic for handling hardware acceleration and model loading across different frameworks (Transformers, ONNX).

- **Device Detection**: `Models.deviceid` translates boolean/string flags into PyTorch device IDs [src/python/txtai/models/models.py:73-98]().
- **Length Checking**: `Models.checklength` ensures tokenizers are aware of the model's maximum position embeddings, fixing issues with older "unbounded" tokenizers [src/python/txtai/models/models.py:28-50]().
- **Quantization**: Pipelines using the `Tensors` base class can apply dynamic `qint8` quantization when running on CPU to improve performance [src/python/txtai/pipeline/tensors.py:15-27]().

Sources: [src/python/txtai/models/models.py:1-25](), [src/python/txtai/pipeline/hfpipeline.py:58-61]()

## Integration with Workflows

Pipelines are the primary "actions" executed within a `Workflow`. A `Task` in a workflow typically wraps a pipeline's `__call__` method.

```mermaid
graph LR
    Input["Data Input"] --> Task["Workflow Task"]
    Task -- "calls" --> Pipe["Pipeline.__call__"]
    Pipe -- "processes" --> Model["ML Model / Logic"]
    Model --> Output["Data Output"]
```

**Workflow-Pipeline Execution**

Sources: [src/python/txtai/workflow/task/factory.py:36-46](), [docs/pipeline/data/tokenizer.md:49-54]()

For more details on specific pipelines, refer to:
- [Pipeline Architecture](5.1)
- [Text Pipelines](5.2)
- [Audio Pipelines](5.3)
- [Data and Image Pipelines](5.4)
- [Training Pipelines](5.5)

---

# Page: Workflows

# Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



Workflows are task orchestration systems that chain together pipelines and other components to process data in a deterministic, repeatable manner. They provide a structured way to build data processing pipelines that can transform, analyze, and route data through multiple steps using a generator-based streaming architecture.

For autonomous problem-solving with LLMs and tool use, see [Agents](#2.4). For individual AI processing components (LLM, RAG, Translation, etc.), see [Pipelines](#2.2). For detailed workflow implementation and advanced features, see [Workflow System](#6).

## Purpose and Scope

Workflows enable:
- **Sequential data processing** through multiple stages [src/python/txtai/workflow/base.py:168-171]()
- **Batch processing** with configurable batch sizes for memory efficiency [src/python/txtai/workflow/base.py:36-43]()
- **Concurrent execution** using threads or processes [src/python/txtai/workflow/execute.py:40-47]()
- **Task composition** by chaining pipelines, functions, and other callables [src/python/txtai/workflow/task/base.py:35-39]()
- **Scheduled execution** with cron expressions [src/python/txtai/workflow/base.py:78-86]()
- **Stream processing** with generator-based execution [src/python/txtai/workflow/base.py:53-61]()

Workflows excel at deterministic data pipelines where the sequence of operations is known upfront, as opposed to Agents which autonomously decide which tools to use.

Sources: [src/python/txtai/workflow/base.py:25-185](), [src/python/txtai/workflow/task/base.py:16-33]()

## Architecture Overview

Title: Workflow and Task Entity Relationship
```mermaid
graph TB
    subgraph "Workflow Class [src/python/txtai/workflow/base.py]"
        WF["Workflow"]
        Tasks["tasks: List[Task]"]
        Batch["batch: int"]
        Workers["workers: int"]
        Stream["stream: callable"]
        Process["process()"]
        Chunk["chunk()"]
    end
    
    subgraph "Task Class [src/python/txtai/workflow/task/base.py]"
        Task["Task"]
        Action["action: List[callable]"]
        Select["select: regex"]
        Merge["merge: str"]
        Unpack["unpack: bool"]
        ExecuteAction["execute()"]
    end
    
    subgraph "Execution Engine [src/python/txtai/workflow/execute.py]"
        Execute["Execute"]
        Thread["ThreadPool"]
        ProcessPool["Pool"]
    end
    
    subgraph "Specialized Tasks"
        FileTask["FileTask"]
        TemplateTask["TemplateTask"]
        ServiceTask["ServiceTask"]
        RetrieveTask["RetrieveTask"]
        ImageTask["ImageTask"]
        WorkflowTask["WorkflowTask"]
    end
    
    WF --> Tasks
    WF --> Execute
    Tasks --> Task
    Task --> Action
    Execute --> Thread
    Execute --> ProcessPool
    Task --> FileTask
    Task --> TemplateTask
    Task --> ServiceTask
    Task --> RetrieveTask
    Task --> ImageTask
    Task --> WorkflowTask
```

**Workflow Architecture**

The workflow system consists of three main layers:

1. **Workflow Class** ([src/python/txtai/workflow/base.py:25-47]()): Orchestrates task execution with batch processing and worker management.
2. **Task Class** ([src/python/txtai/workflow/task/base.py:16-33]()): Wraps callables with filtering, merging, and lifecycle hooks.
3. **Execute Class** ([src/python/txtai/workflow/execute.py:10-27]()): Manages concurrent execution with thread or process pools.

Sources: [src/python/txtai/workflow/base.py:25-47](), [src/python/txtai/workflow/task/base.py:16-33](), [src/python/txtai/workflow/execute.py:10-27]()

## Core Components

### Workflow Class

The `Workflow` class manages the execution of a sequence of tasks:

```python
from txtai.workflow import Workflow
from txtai.workflow.task import Task

workflow = Workflow(
    tasks=[Task(action=some_function)],  # List of Task instances
    batch=100,                            # Process 100 items at a time
    workers=4,                            # Use 4 concurrent workers
    name="my_workflow"                    # Workflow identifier
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tasks` | List[Task] | Ordered list of tasks to execute [src/python/txtai/workflow/base.py:42]() |
| `batch` | int | Number of elements to process per batch (default: 100) [src/python/txtai/workflow/base.py:43]() |
| `workers` | int | Number of concurrent workers for task actions [src/python/txtai/workflow/base.py:44]() |
| `name` | str | Workflow name for logging and scheduling [src/python/txtai/workflow/base.py:45]() |
| `stream` | callable | Optional stream processor for input elements [src/python/txtai/workflow/base.py:46]() |

The workflow executes tasks sequentially in the `process` method ([src/python/txtai/workflow/base.py:156-174]()), passing the output of one task as input to the next. Processing happens in batches using the `chunk` generator ([src/python/txtai/workflow/base.py:125-154]()).

Sources: [src/python/txtai/workflow/base.py:30-50](), [test/python/testworkflow.py:76-88]()

### Task Class

The `Task` class wraps callable actions with additional capabilities:

```python
from txtai.workflow.task import Task

task = Task(
    action=my_function,              # Single callable
    # OR
    action=[func1, func2],           # Multiple callables (concurrent)
    select=r"\.pdf$",                # Filter inputs by regex
    unpack=True,                     # Extract data from (id, data, tag) tuples
    column=0,                        # Extract specific column from tuples
    merge="hstack",                  # How to merge multi-action outputs
    initialize=setup_function,       # Run once before processing
    finalize=cleanup_function,       # Run once after processing
    concurrency="thread"             # Use threads for multi-action execution
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `action` | callable or List[callable] | Function(s) to execute on data [src/python/txtai/workflow/task/base.py:39]() |
| `select` | str (regex) | Filter which elements to process [src/python/txtai/workflow/task/base.py:40]() |
| `unpack` | bool | Extract data from (id, data, tag) tuples [src/python/txtai/workflow/task/base.py:41]() |
| `column` | int | Extract specific column from tuple inputs [src/python/txtai/workflow/task/base.py:42]() |
| `merge` | str | Merge mode: "hstack", "vstack", "concat" [src/python/txtai/workflow/task/base.py:43]() |
| `initialize` | callable | Setup function run before processing [src/python/txtai/workflow/task/base.py:44]() |
| `finalize` | callable | Cleanup function run after processing [src/python/txtai/workflow/task/base.py:45]() |
| `concurrency` | str | "thread" or "process" for multi-action execution [src/python/txtai/workflow/task/base.py:46]() |

Sources: [src/python/txtai/workflow/task/base.py:21-75](), [test/python/testworkflow.py:142-160]()

## Data Flow and Processing

Title: Workflow Internal Data Processing Pipeline
```mermaid
graph LR
    Input["Input Elements<br/>[e1, e2, e3, ...]"]
    Batch["chunk()<br/>Batching"]
    Task1["Task 1<br/>__call__"]
    Task2["Task 2<br/>__call__"]
    Output["Output Generator<br/>yield from"]
    
    Input --> Batch
    Batch --> Task1
    Task1 --> Task2
    Task2 --> Output
    
    subgraph "process() Loop [src/python/txtai/workflow/base.py]"
        Task1
        Task2
    end
```

**Workflow Data Flow**

Workflows process data through these stages:

1. **Chunking** ([src/python/txtai/workflow/base.py:125-154]()): Input elements are split into batches using `chunk()`.
2. **Task Execution** ([src/python/txtai/workflow/base.py:156-174]()): Each task processes the batch sequentially in the `process()` method.
3. **Filtering** ([src/python/txtai/workflow/task/base.py:93-124]()): `filteredrun()` tags inputs and filters them using the `select` regex via `accept()`.
4. **Action Execution** ([src/python/txtai/workflow/task/base.py:257-287]()): Task actions are called with batch data.
5. **Result Merging** ([src/python/txtai/workflow/task/base.py:336-471]()): Multi-action outputs are merged using the specified strategy.
6. **Streaming Output**: Results are yielded as a generator in `__call__` ([src/python/txtai/workflow/base.py:51-61]()).

Sources: [src/python/txtai/workflow/base.py:51-76](), [src/python/txtai/workflow/task/base.py:76-186]()

## Task Types

Workflows support specialized task types for common operations:

| Task Type | Purpose | Key Methods/Citations |
|-----------|---------|-------------|
| `Task` | Generic callable wrapper | [src/python/txtai/workflow/task/base.py:16]() |
| `FileTask` | Process file URLs with regex filtering | [src/python/txtai/workflow/task/file.py]() |
| `TemplateTask` | Generate text from templates | [src/python/txtai/workflow/task/template.py:11]() |
| `RagTask` | Prepare RAG pipeline inputs | [src/python/txtai/workflow/task/template.py:99]() |
| `ServiceTask` | HTTP service requests (GET/POST) | [src/python/txtai/workflow/task/service.py:17]() |
| `RetrieveTask` | Download URLs to local directory | [src/python/txtai/workflow/task/retrieve.py:14]() |
| `ImageTask` | Load and process images | [src/python/txtai/workflow/task/image.py:18]() |
| `WorkflowTask` | Embed workflows as tasks | [src/python/txtai/workflow/task/workflow.py]() |
| `ConsoleTask` | Print output to console | [src/python/txtai/workflow/task/console.py]() |
| `ExportTask` | Export to CSV/Excel | [src/python/txtai/workflow/task/export.py]() |

### TemplateTask and RagTask

`TemplateTask` generates text from templates, useful for LLM prompt construction. `RagTask` is a specialized version for RAG inputs.

```python
from txtai.workflow.task import TemplateTask, RagTask

# TemplateTask usage
task = TemplateTask(template="Summarize: {text}")
# RagTask usage
rag = RagTask(template="Answer this: {question} using {text}")
```

Sources: [src/python/txtai/workflow/task/template.py:11-117](), [test/python/testworkflow.py:394-423]()

### ServiceTask

`ServiceTask` makes HTTP requests to external services, supporting both GET and POST methods and XML/JSON parsing.

```python
from txtai.workflow.task import ServiceTask

task = ServiceTask(
    url="https://api.example.com/process",
    method="POST",
    params={"key": None},  # None values replaced with input data
    extract=["result", "data"]  # Extract nested response fields
)
```

Sources: [src/python/txtai/workflow/task/service.py:17-103]()

## Execution Modes

Title: Task Concurrency Management
```mermaid
graph TB
    subgraph "Execute Class [src/python/txtai/workflow/execute.py]"
        Exec["Execute(workers)"]
        Run["run(method, function, args)"]
    end
    
    subgraph "Modes"
        Seq["Sequential (method=None)"]
        Thread["Thread (method='thread')"]
        Proc["Process (method='process')"]
    end
    
    Exec --> Run
    Run --> Seq
    Run --> Thread
    Run --> Proc
```

The `Execute` class manages concurrent execution of multi-action tasks:

- **Sequential**: Default mode when `concurrency` is not specified.
- **Thread-Based**: Best for I/O-bound operations like `ServiceTask` [src/python/txtai/workflow/execute.py:59-63]().
- **Process-Based**: Best for CPU-bound operations, utilizing a torch multiprocessing context if available [src/python/txtai/workflow/execute.py:65-84]().

Sources: [src/python/txtai/workflow/execute.py:40-84](), [test/python/testworkflow.py:142-160]()

## Scheduling

Workflows can be scheduled using cron expressions via the `croniter` library.

```python
from txtai.workflow import Workflow

workflow = Workflow(tasks=[...], name="scheduled_task")
workflow.schedule(
    cron="0 */6 * * *",           # Every 6 hours
    elements=["data"],
    iterations=10                  # Run 10 times
)
```

The `schedule()` method calculates the next execution time and sleeps until the workflow should run again [src/python/txtai/workflow/base.py:95-100]().

Sources: [src/python/txtai/workflow/base.py:78-113](), [test/python/testworkflow.py:335-382]()

## Task Lifecycle

Tasks support initialization and finalization hooks:

1. **Initialize** ([src/python/txtai/workflow/base.py:115-123]()): Runs `task.initialize()` before processing data.
2. **Process**: Executes task actions.
3. **Finalize** ([src/python/txtai/workflow/base.py:176-184]()): Runs `task.finalize()` after all data is processed.

Sources: [src/python/txtai/workflow/base.py:115-184](), [src/python/txtai/workflow/task/base.py:21-75]()

## Advanced Features

### One-to-Many Transformations
Tasks can expand single inputs into multiple outputs. This is controlled by the `onetomany` parameter ([src/python/txtai/workflow/task/base.py:31]()) and the `OneToMany` wrapper class ([src/python/txtai/workflow/task/base.py:474-491]()).

### Column Extraction
The `column` parameter allows selecting specific elements from tuple inputs ([src/python/txtai/workflow/task/base.py:42]()). If the element is a tuple, the task can extract a single column for processing ([src/python/txtai/workflow/task/base.py:273-277]()).

Sources: [src/python/txtai/workflow/task/base.py:363-378](), [test/python/testworkflow.py:201-216]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



## Purpose and Scope

This document describes the Agent system in txtai, which provides autonomous problem-solving capabilities through iterative tool use and LLM-based reasoning. Agents automatically create workflows to answer complex, multi-faceted requests by selecting and executing tools until a goal is achieved.

The agent framework is built on top of [smolagents](https://github.com/huggingface/smolagents) and supports all LLM backends integrated into txtai, including Hugging Face Transformers, llama.cpp, and LiteLLM APIs.

**Sources:** [docs/agent/index.md:1-12](), [docs/usecases.md:39-45]()

## Agent Architecture

The architecture bridges the gap between high-level natural language instructions and low-level code execution. The `Agent` class in `txtai.agent.base` acts as the primary entry point, orchestrating the interaction between a `Process` (the reasoning engine) and a suite of `Tools`.

### Core Components and Class Mapping

```mermaid
graph TB
    Agent["Agent (txtai.agent.base.Agent)"]
    
    subgraph "Reasoning & Execution"
        Process["Process (smolagents.Agent)"]
        CodeAgent["CodeAgent (smolagents.CodeAgent)"]
        ToolCallingAgent["ToolCallingAgent (smolagents.ToolCallingAgent)"]
    end
    
    subgraph "Tool Integration"
        ToolFactory["ToolFactory (txtai.agent.tool.factory.ToolFactory)"]
        ToolList["List[smolagents.Tool]"]
        EmbeddingsTool["EmbeddingsTool (txtai.agent.tool.embeddings.EmbeddingsTool)"]
        FunctionTool["FunctionTool (txtai.agent.tool.function.FunctionTool)"]
    end
    
    subgraph "LLM Bridge"
        PipelineModel["PipelineModel (txtai.pipeline.llm.smolagents.PipelineModel)"]
        LLP["LLM (txtai.pipeline.text.llm.LLM)"]
    end
    
    Agent --> Process
    Process --> CodeAgent
    Process --> ToolCallingAgent
    Agent --> ToolFactory
    ToolFactory --> ToolList
    ToolList --> EmbeddingsTool
    ToolList --> FunctionTool
    Process --> PipelineModel
    PipelineModel --> LLP
```

**Sources:** [src/python/txtai/agent/base.py:14-46](), [src/python/txtai/agent/tool/factory.py:28-64](), [docs/agent/configuration.md:131-141]()

### Agent Implementation Details

The `Agent` class handles initialization of the underlying backend and manages conversation memory.

*   **Initialization**: The `__init__` method uses `ProcessFactory` to instantiate either a `CodeAgent` or `ToolCallingAgent` based on the `method` parameter [src/python/txtai/agent/base.py:24-43]().
*   **Memory Management**: It maintains a `deque` of previous interactions per `session`. This memory is injected into the prompt via a Jinja2 template [src/python/txtai/agent/base.py:49-65]().
*   **Execution Loop**: The `__call__` method triggers the agent loop, passing the formatted prompt (including memory) to the underlying process [src/python/txtai/agent/base.py:67-97]().

**Sources:** [src/python/txtai/agent/base.py:14-123]()

## Tool System

The `ToolFactory` in `txtai.agent.tool.factory` is responsible for transforming various Python objects and configurations into `smolagents.Tool` instances.

### Natural Language to Code Entity Space: Tools

```mermaid
graph LR
    subgraph "Input Definitions"
        DictInput["Dictionary Config"]
        FuncInput["Python Callable"]
        StrInput["Alias String"]
        MDInput["Markdown File (.md)"]
    end

    subgraph "ToolFactory.create()"
        TF["ToolFactory"]
    end

    subgraph "Concrete Tool Classes"
        FT["FunctionTool (txtai.agent.tool.function.FunctionTool)"]
        ET["EmbeddingsTool (txtai.agent.tool.embeddings.EmbeddingsTool)"]
        ST["SkillTool (txtai.agent.tool.skill.SkillTool)"]
        BT["Built-in Tools (e.g., BashTool, ReadTool)"]
    end

    DictInput --> TF
    FuncInput --> TF
    StrInput --> TF
    MDInput --> TF

    TF --> FT
    TF --> ET
    TF --> ST
    TF --> BT
```

**Sources:** [src/python/txtai/agent/tool/factory.py:51-104]()

### Tool Categories

| Category | Description | Implementation |
| :--- | :--- | :--- |
| **Functions** | Wraps standard Python functions. Uses docstrings to infer descriptions and parameters | `FunctionTool` [src/python/txtai/agent/tool/factory.py:126-165]() |
| **Embeddings** | Exposes `Embeddings.search` as a tool for RAG tasks | `EmbeddingsTool` [src/python/txtai/agent/tool/factory.py:77-80]() |
| **Skills** | Loads logic from `skill.md` files following the AgentSkills specification | `SkillTool` [src/python/txtai/agent/tool/skill.py:10-36]() |
| **MCP** | Integrates with Model Context Protocol servers via `mcpadapt` | `mcpadapt.core.MCPAdapt` [src/python/txtai/agent/tool/factory.py:91-94]() |
| **Built-in** | Standard OS and web tools: `bash`, `edit`, `glob`, `grep`, `python`, `read`, `websearch`, `write` | `ToolFactory.DEFAULTS` [src/python/txtai/agent/tool/factory.py:33-45]() |

**Sources:** [docs/agent/configuration.md:53-101](), [src/python/txtai/agent/tool/factory.py:28-104]()

## Agentic RAG and Teams

### Iterative Problem Solving
Standard RAG is a single-step process. **Agentic RAG** involves an agent using search tools (like `EmbeddingsTool` or `WebSearchTool`) iteratively to gather data points, reason about them, and potentially perform follow-up searches before answering [docs/agent/index.md:64-79]().

### Multi-Agent Orchestration (Teams)
Agents can be registered as tools for other agents. This allows for specialized "Agent Teams" where a manager agent delegates sub-tasks to specialist agents [docs/agent/index.md:81-132]().

```python
# Specialist agent as a tool
web_agent = Agent(tools=["websearch"], model=llm)
manager = Agent(
    tools=[{"name": "web_expert", "target": web_agent, "description": "Expert in web search"}],
    model=llm
)
```

**Sources:** [docs/agent/index.md:81-132](), [test/python/testagent.py:218-223]()

## Advanced Configuration

### Agent Prompting with agents.md
The `instructions` parameter supports loading an `agents.md` file. If a file path is provided, the agent reads the content and prepends it as a set of general instructions for the LLM [src/python/txtai/agent/base.py:124-142]().

### Execution Methods
*   **Code Agent (`method="code"`)**: The agent generates Python code that is executed by a restricted interpreter (`PythonInterpreterTool`). This is highly effective for data analysis and complex logic [docs/agent/configuration.md:131-141]().
*   **Tool Calling Agent (`method="tool"`)**: The agent generates structured blocks (JSON) to invoke tools. This is the default behavior [docs/agent/configuration.md:131-141]().

**Sources:** [docs/agent/configuration.md:102-141](), [src/python/txtai/agent/base.py:124-142]()

## Data Flow: Processing a Request

1.  **Call**: `Agent(text)` is invoked [src/python/txtai/agent/base.py:67]().
2.  **Memory Retrieval**: Relevant history is retrieved from the `memory` dict based on the `session` ID [src/python/txtai/agent/base.py:99-110]().
3.  **Prompt Generation**: The Jinja2 `template` renders the final prompt string [src/python/txtai/agent/base.py:122]().
4.  **Process Execution**: The `process.run()` method (smolagents) starts the loop [src/python/txtai/agent/base.py:91]().
5.  **LLM Reasoning**: The `PipelineModel` bridges the smolagents request to the txtai `LLM` pipeline [src/python/txtai/agent/base.py:84]().
6.  **Tool Invocation**: If the LLM requests a tool, the `ToolFactory` provided tools are executed.
7.  **Memory Update**: The final output is appended to the session's `deque` [src/python/txtai/agent/base.py:94-95]().

**Sources:** [src/python/txtai/agent/base.py:67-122](), [src/python/txtai/agent/tool/factory.py:51-64]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/generation.py](src/python/txtai/pipeline/llm/generation.py)
- [src/python/txtai/pipeline/llm/huggingface.py](src/python/txtai/pipeline/llm/huggingface.py)
- [src/python/txtai/pipeline/llm/litellm.py](src/python/txtai/pipeline/llm/litellm.py)
- [src/python/txtai/pipeline/llm/llama.py](src/python/txtai/pipeline/llm/llama.py)
- [src/python/txtai/pipeline/llm/llm.py](src/python/txtai/pipeline/llm/llm.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testllama.py](test/python/testpipeline/testllm/testllama.py)
- [test/python/testpipeline/testllm/testllm.py](test/python/testpipeline/testllm/testllm.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



This document describes how txtai integrates with Large Language Models (LLMs) through multiple backend frameworks. txtai provides a unified interface that automatically detects and delegates to the appropriate LLM framework based on the model path, supporting local models via Hugging Face Transformers and llama.cpp, hosted API models via LiteLLM, and local servers via OpenCode.

The core of this integration is the `LLM` pipeline class [src/python/txtai/pipeline/llm/llm.py:15-15](), which acts as a wrapper around a `Generation` instance [src/python/txtai/pipeline/llm/generation.py:10-10]() created by the `GenerationFactory` [src/python/txtai/pipeline/llm/factory.py:11-11]().

## Framework Detection Architecture

The LLM pipeline automatically determines which backend framework to use based on the model path pattern. This design allows users to seamlessly switch between local and hosted models without changing code.

### Natural Language to Code Entity Space: LLM Execution Flow

The following diagram maps the logical flow of a generation request to the specific code entities responsible for each stage.

```mermaid
graph TB
    subgraph "Public API"
        LLM["LLM Pipeline (txtai.pipeline.LLM)"]
    end
    
    subgraph "Factory Pattern (txtai.pipeline.llm.factory)"
        GenFactory["GenerationFactory.create(path, method, **kwargs)"]
    end
    
    subgraph "Backend Strategy (txtai.pipeline.llm.generation)"
        GenBase["Generation.__call__"]
        Format["Generation.format()"]
        Execute["Generation.execute()"]
        Clean["Generation.clean()"]
    end

    subgraph "Implementations"
        HF["HFGeneration (huggingface.py)"]
        Llama["LlamaCpp (llama.py)"]
        Lite["LiteLLM (litellm.py)"]
        Open["OpenCode (opencode.py)"]
    end
    
    LLM -- "1. Init" --> GenFactory
    GenFactory -- "2. Returns" --> HF
    GenFactory -- "2. Returns" --> Llama
    GenFactory -- "2. Returns" --> Lite
    GenFactory -- "2. Returns" --> Open
    
    LLM -- "3. __call__" --> GenBase
    GenBase -- "4. Prepare" --> Format
    Format -- "5. Run" --> Execute
    Execute -- "6. Backend Logic" --> HF & Llama & Lite & Open
    GenBase -- "7. Post-process" --> Clean
```

Sources: [src/python/txtai/pipeline/llm/llm.py:15-40](), [src/python/txtai/pipeline/llm/generation.py:10-68](), [src/python/txtai/pipeline/llm/factory.py:11-30]()

### Path-Based Detection

The `GenerationFactory` examines the model path string to determine the appropriate backend [src/python/txtai/pipeline/llm/factory.py:32-60]():

| Path Pattern | Backend | Implementation Class |
|--------------|---------|----------------------|
| `*.gguf` | llama.cpp | `LlamaCpp` [src/python/txtai/pipeline/llm/llama.py:20-20]() |
| `opencode/*` | OpenCode | `OpenCode` [src/python/txtai/pipeline/llm/opencode.py:19-19]() |
| Provider Prefix* | LiteLLM | `LiteLLM` [src/python/txtai/pipeline/llm/litellm.py:18-18]() |
| Default | Transformers | `HFGeneration` [src/python/txtai/pipeline/llm/huggingface.py:16-16]() |

*\*LiteLLM detection uses `api.get_llm_provider(path)` while ensuring the model is not also available on the Hugging Face Hub [src/python/txtai/pipeline/llm/litellm.py:24-48]().*

Sources: [src/python/txtai/pipeline/llm/factory.py:32-60](), [src/python/txtai/pipeline/llm/llama.py:25-37](), [src/python/txtai/pipeline/llm/litellm.py:24-48](), [src/python/txtai/pipeline/llm/opencode.py:25-36]()

## Supported Backends

### Hugging Face Transformers
The `HFGeneration` class [src/python/txtai/pipeline/llm/huggingface.py:16-16]() uses the `HFLLM` pipeline [src/python/txtai/pipeline/llm/huggingface.py:38-38](), which inherits from `HFPipeline`. It automatically detects if a model is for `text-generation` (Causal LM) or `text2text-generation` (Seq2Seq) [src/python/txtai/pipeline/llm/huggingface.py:174-195]().

**Key Features:**
- **Vision Support**: Detects `AutoModelForImageTextToText` for multimodal tasks [src/python/txtai/pipeline/llm/huggingface.py:99-107]().
- **Streaming**: Implements `StreamingResponse` using `TextIteratorStreamer` [src/python/txtai/pipeline/llm/huggingface.py:81-82]().
- **Device Control**: Inherits GPU/Quantization support from `HFPipeline` [src/python/txtai/pipeline/llm/huggingface.py:44-45]().

Sources: [src/python/txtai/pipeline/llm/huggingface.py:16-195]()

### llama.cpp (GGUF)
The `LlamaCpp` class [src/python/txtai/pipeline/llm/llama.py:20-20]() integrates the `llama-cpp-python` library. It supports downloading `.gguf` files directly from the Hugging Face Hub [src/python/txtai/pipeline/llm/llama.py:59-77]().

**Implementation Details:**
- **Context Management**: Automatically handles `n_ctx` settings, falling back to defaults if memory allocation fails [src/python/txtai/pipeline/llm/llama.py:79-110]().
- **GPU Acceleration**: Configures `n_gpu_layers` based on the `gpu` parameter or environment variables [src/python/txtai/pipeline/llm/llama.py:95-95]().

Sources: [src/python/txtai/pipeline/llm/llama.py:20-153]()

### LiteLLM (API)
The `LiteLLM` class [src/python/txtai/pipeline/llm/litellm.py:18-18]() provides a unified interface to hosted providers like OpenAI, Anthropic, and Cohere. It translates txtai generation calls into `litellm.completion` requests [src/python/txtai/pipeline/llm/litellm.py:77-91]().

Sources: [src/python/txtai/pipeline/llm/litellm.py:18-91]()

### OpenCode (Local Server)
The `OpenCode` class [src/python/txtai/pipeline/llm/opencode.py:19-19]() integrates with the `opencode serve` command. It communicates via HTTP POST requests to a local session endpoint [src/python/txtai/pipeline/llm/opencode.py:68-87]().

Sources: [src/python/txtai/pipeline/llm/opencode.py:19-87]()

## Prompt Processing and Formatting

The `Generation` base class provides a unified workflow for preparing inputs across all backends.

```mermaid
graph LR
    subgraph "Input Processing (txtai.pipeline.llm.generation)"
        Input["Text/Messages"] --> Template["Apply Template"]
        Template --> Format["Generation.format()"]
    end
    
    subgraph "Role Logic"
        Format --> DetectChat["Generation.ischat()"]
        DetectChat --> WrapUser["Wrap as 'user' role"]
        DetectChat --> RawPrompt["Pass as raw prompt"]
    end
    
    subgraph "Post-Processing"
        Clean["Generation.clean()"]
        Clean --> StripThink["Strip <think> tags"]
        Clean --> RemovePrompt["Remove input from output"]
    end
```

### Input Formats
Backends support:
1. **Strings**: Simple text inputs [src/python/txtai/pipeline/llm/generation.py:50-50]().
2. **Chat Messages**: Lists of dictionaries with `role` and `content` [src/python/txtai/pipeline/llm/generation.py:50-50]().
3. **Multimodal**: Lists containing text and image paths (Transformers/Vision) [test/python/testpipeline/testllm/testllm.py:180-183]().

### Formatting Rules
The `format` method [src/python/txtai/pipeline/llm/generation.py:90-120]() wraps string inputs into chat messages if:
- `defaultrole` is set to `"user"`.
- `defaultrole` is `"auto"` AND the model supports chat AND the text does not start with instruction tokens like `[INST]` or `<|im_start|>` [src/python/txtai/pipeline/llm/generation.py:105-115]().

### Post-Processing
The `clean` method [src/python/txtai/pipeline/llm/generation.py:144-165]() performs:
- **Prompt Removal**: Strips the original prompt from the generated result [src/python/txtai/pipeline/llm/generation.py:158-158]().
- **Thought Stripping**: If `stripthink` is enabled, it removes text within `<think>` tags or before final message markers [src/python/txtai/pipeline/llm/generation.py:187-202]().

Sources: [src/python/txtai/pipeline/llm/generation.py:49-202]()

## Technical Specifications

### LLM Pipeline Parameters
The `LLM.__call__` method accepts the following key arguments [src/python/txtai/pipeline/llm/llm.py:41-55]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str\|list` | Input prompt or chat messages |
| `maxlength` | `int` | Maximum sequence length (default: 512) |
| `stream` | `bool` | If True, yields tokens as they are generated |
| `stop` | `list` | List of strings that stop generation |
| `defaultrole` | `str` | `"auto"`, `"user"`, or `"prompt"` |
| `stripthink` | `bool` | Whether to remove reasoning/thinking tags |

Sources: [src/python/txtai/pipeline/llm/llm.py:41-68]()

### Dependency Management
LLM backends are modular and require specific "extras" for installation [setup.py:78-80]():
- `pipeline-llm`: Includes `litellm` and `llama-cpp-python`.
- `vectors`: Includes `litellm` and `llama-cpp-python` for LLM-based embeddings.
- `agent`: Includes `smolagents` for agentic workflows.

Sources: [setup.py:30-30](), [setup.py:78-80](), [setup.py:103-112]()

---

# Page: Embeddings Database Deep Dive

# Embeddings Database Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/configuration.md](docs/api/configuration.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/indexing.md](docs/embeddings/indexing.md)
- [docs/embeddings/query.md](docs/embeddings/query.md)
- [docs/workflow/index.md](docs/workflow/index.md)
- [examples/24_Whats_new_in_txtai_4_0.ipynb](examples/24_Whats_new_in_txtai_4_0.ipynb)
- [examples/workflow_quickstart.py](examples/workflow_quickstart.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/embeddings/index/configuration.py](src/python/txtai/embeddings/index/configuration.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)

</details>



The embeddings database is the foundational component of txtai, serving as a unified system that integrates vector indexes (both sparse and dense), content storage (relational database), and graph networks. This document provides a detailed technical explanation of how the embeddings database works, its architecture, components, operations, and capabilities.

The `Embeddings` class in [src/python/txtai/embeddings/base.py:22-702]() acts as the central orchestrator that manages all components and provides a consistent API for indexing, searching, and managing semantic data.

For information about specific capabilities, see:
- [Architecture and Components](#3.1) — Core components and how they work together
- [Vector Search](#3.2) — Dense, sparse, and hybrid vector search
- [Content Storage and SQL](#3.3) — Database integration and SQL queries
- [Graph Networks](#3.4) — Relationship modeling and graph analysis
- [Index Operations](#3.5) — Indexing, updating, deleting, and transforming data

## Embeddings Database Architecture

The embeddings database is composed of multiple specialized components that work together to provide semantic search, content storage, and relationship modeling. Each component is optional and can be enabled based on the requirements of the application.

### Embeddings Database Components Diagram

```mermaid
graph TB
    subgraph "Embeddings Database (Embeddings class)"
        Embeddings["Embeddings\nCentral Orchestrator"]
        
        subgraph "Vector Indexing"
            Model["model: Vectors\nTransforms data to vectors"]
            ANN["ann: ANN\nDense vector index"]
            Scoring["scoring: Scoring\nSparse vector/keyword index"]
            Reducer["reducer: Reducer\nDimensionality reduction (PCA)"]
        end
        
        subgraph "Content Storage"
            Database["database: Database\nSQLite/DuckDB content store"]
            Ids["ids: IndexIds\nID mapping (when content disabled)"]
            Functions["functions: Functions\nResolvable SQL functions"]
        end
        
        subgraph "Relationships"
            Graph["graph: Graph\nNetworkX-based relationships"]
        end
        
        subgraph "Advanced Features"
            Indexes["indexes: Indexes\nMultiple specialized subindexes"]
            Query["query: Query\nNatural language to SQL"]
        end
        
        Embeddings --> Model
        Embeddings --> ANN
        Embeddings --> Scoring
        Embeddings --> Database
        Embeddings --> Graph
        Embeddings --> Indexes
        Embeddings --> Reducer
        Embeddings --> Query
        Embeddings --> Ids
        Embeddings --> Functions
    end
    
    subgraph "Factory Classes"
        VectorsFactory["VectorsFactory\nCreates vector models"]
        ANNFactory["ANNFactory\nCreates ANN backends"]
        DatabaseFactory["DatabaseFactory\nCreates database backends"]
        GraphFactory["GraphFactory\nCreates graph instances"]
        ScoringFactory["ScoringFactory\nCreates scoring instances"]
    end
    
    VectorsFactory -.->|creates| Model
    ANNFactory -.->|creates| ANN
    DatabaseFactory -.->|creates| Database
    GraphFactory -.->|creates| Graph
    ScoringFactory -.->|creates| Scoring
```

Sources:
- [src/python/txtai/embeddings/base.py:22-83]()
- [src/python/txtai/embeddings/base.py:761-846]()

## Component Initialization and Configuration

The embeddings database is initialized through the `Embeddings` class constructor, which accepts a configuration dictionary. Components are created lazily based on the configuration settings.

### Key Configuration Parameters

| Parameter | Purpose | Creates Component |
|-----------|---------|-------------------|
| `path` | Model path for dense vectors | `model: Vectors` |
| `scoring` | Sparse/keyword index config | `scoring: Scoring` |
| `keyword` | Shortcut for keyword index | `scoring: Scoring` |
| `sparse` | Shortcut for sparse vectors | `scoring: Scoring` |
| `hybrid` | Enable both dense + sparse | `ann: ANN` + `scoring: Scoring` |
| `content` | Enable content storage | `database: Database` |
| `graph` | Enable graph network | `graph: Graph` |
| `indexes` | Define subindexes | `indexes: Indexes` |
| `pca` | PCA components for reduction | `reducer: Reducer` |
| `backend` | ANN backend selection | `ann: ANN` |

Sources:
- [src/python/txtai/embeddings/base.py:30-83]()
- [src/python/txtai/embeddings/base.py:823-875]()

### Embeddings Class Structure

```mermaid
classDiagram
    class Embeddings {
        +config: dict
        +model: Vectors
        +ann: ANN
        +database: Database
        +scoring: Scoring
        +graph: Graph
        +reducer: Reducer
        +query: Query
        +ids: IndexIds
        +indexes: Indexes
        +functions: Functions
        +archive: Archive
        +index(documents, reindex, checkpoint)
        +upsert(documents, checkpoint)
        +delete(ids)
        +reindex(config, function)
        +search(query, limit, weights, index, parameters, graph)
        +batchsearch(queries, limit, weights, index, parameters, graph)
        +transform(document, category, index)
        +batchtransform(documents, category, index)
        +similarity(query, data)
        +batchsimilarity(queries, data)
        +count()
        +save(path, cloud)
        +load(path, cloud, config)
        +close()
    }
    
    class Transform {
        +__call__(stream, buffer)
    }
    
    class Stream {
        +__call__(documents)
    }
    
    class Search {
        +__call__(queries, limit, weights, index, parameters)
    }
    
    Embeddings --> Transform : uses during indexing
    Embeddings --> Stream : uses during indexing
    Embeddings --> Search : uses during search
```

Sources:
- [src/python/txtai/embeddings/base.py:22-702]()
- [src/python/txtai/embeddings/index/index.py:17-396]()
- [src/python/txtai/embeddings/search/search.py:17-267]()

## Index Operations

The embeddings database supports several core operations for building and maintaining the index. These operations work across all enabled components (vectors, database, scoring, graph).

### Index Operation Methods

| Method | Description | Components Affected | Key Parameters |
|--------|-------------|---------------------|----------------|
| `index` | Build index from scratch | All components | documents, reindex, checkpoint |
| `upsert` | Add/update documents | All components | documents, checkpoint |
| `delete` | Remove documents by ID | All components | ids |
| `reindex` | Rebuild with new config | All components | config, function |
| `transform` | Convert text to vector | model only | document, category, index |
| `batchtransform` | Batch text to vectors | model only | documents, category, index |

Sources:
- [src/python/txtai/embeddings/base.py:103-335]()

### Index Operation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Stream
    participant Transform
    participant Vectors
    participant ANN
    participant Database
    participant Scoring
    participant Graph
    
    User->>Embeddings: index(documents)
    Embeddings->>Embeddings: initindex(reindex=False)
    Embeddings->>Stream: Stream(documents)
    Stream->>Transform: Transform(stream, buffer)
    
    loop For each document
        Transform->>Vectors: batchtransform(batch)
        Vectors->>Transform: embeddings vectors
        Transform->>Database: insert(id, data, tags)
        Transform->>Scoring: index document (if sparse)
    end
    
    Transform->>Embeddings: (ids, dimensions, embeddings)
    
    opt PCA enabled
        Embeddings->>Embeddings: Reducer(embeddings, pca)
    end
    
    Embeddings->>ANNFactory: createann()
    ANNFactory->>Embeddings: ann instance
    Embeddings->>ANN: index(embeddings)
    
    opt Sparse enabled
        Embeddings->>Scoring: index()
    end
    
    opt Graph enabled
        Embeddings->>Graph: index(Search, Ids, batchsimilarity)
    end
    
    Embeddings->>User: Index complete
```

Sources:
- [src/python/txtai/embeddings/base.py:103-156]()
- [src/python/txtai/embeddings/index/index.py:17-396]()

### Upsert Operation

The `upsert` operation allows incremental updates to an existing index. If the index doesn't exist, it performs a standard index operation. For existing indexes, it appends new embeddings and updates the database.

```mermaid
flowchart TD
    Start["upsert(documents)"] --> CheckExists{"Index exists?"}
    CheckExists -->|No| StandardIndex["Call index(documents)"]
    CheckExists -->|Yes| CreateTransform["Create Transform\n(Action.UPSERT)"]
    
    CreateTransform --> ProcessDocs["Process documents\nthrough Stream"]
    ProcessDocs --> Transform["Transform to vectors\nInsert/update in database"]
    
    Transform --> UpdateANN["ann.append(embeddings)"]
    UpdateANN --> UpdateScoring["scoring.upsert()\nif sparse enabled"]
    UpdateScoring --> UpdateIndexes["indexes.upsert()\nif subindexes enabled"]
    UpdateIndexes --> UpdateGraph["graph.upsert()\nif graph enabled"]
    
    StandardIndex --> End["Complete"]
    UpdateGraph --> End
```

Sources:
- [src/python/txtai/embeddings/base.py:155-202]()

### Delete Operation

The `delete` operation removes documents from all components of the embeddings database.

```mermaid
flowchart TD
    Start["delete(ids)"] --> GetIndices["Get internal indices\nfrom database or ids list"]
    GetIndices --> DeleteDB["database.delete(ids)"]
    DeleteDB --> DeleteANN["ann.delete(indices)\nif dense enabled"]
    DeleteANN --> DeleteScoring["scoring.delete(indices)\nif sparse enabled"]
    DeleteScoring --> DeleteIndexes["indexes.delete(indices)\nif subindexes enabled"]
    DeleteIndexes --> DeleteGraph["graph.delete(indices)\nif graph enabled"]
    DeleteGraph --> Return["Return deleted ids"]
```

Sources:
- [src/python/txtai/embeddings/base.py:203-258]()

## Vector Search

Vector search is the core capability of the embeddings database. It converts text into embeddings vectors where similar concepts produce similar vectors, enabling semantic matching beyond keyword matching.

### Vector Search Types

The embeddings database supports three types of vector search:

| Search Type | Configuration | Component | Use Case |
|-------------|---------------|-----------|----------|
| Dense | `path` parameter | `ann: ANN` | Semantic similarity using transformer models |
| Sparse | `sparse` or `keyword` parameter | `scoring: Scoring` | Keyword matching or learned sparse retrieval |
| Hybrid | `hybrid` parameter | Both `ann` + `scoring` | Combines dense and sparse for improved accuracy |

Sources:
- [src/python/txtai/embeddings/base.py:713-732]()
- [src/python/txtai/embeddings/base.py:848-875]()

### Search Methods

The `Embeddings` class provides several search methods:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `search` | Search for similar documents | query, limit, weights, index, parameters, graph | List of (id, score) or dicts or graph |
| `batchsearch` | Batch search multiple queries | queries, limit, weights, index, parameters, graph | List of results per query |
| `similarity` | Compute similarity to data | query, data | List of (id, score) |
| `batchsimilarity` | Batch similarity computation | queries, data | List of (id, score) per query |
| `explain` | Explain token importance | query, texts, limit | List of dicts with token scores |
| `terms` | Extract keyword terms | query | Query reduced to terms |
| `batchterms` | Batch keyword extraction | queries | List of term strings |

Sources:
- [src/python/txtai/embeddings/base.py:358-504]()

### Vector Search Process

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Search
    participant Vectors
    participant ANN
    participant Scoring
    participant Database
    
    User->>Embeddings: search(query, limit)
    Embeddings->>Search: Search(self)(query)
    Search->>Vectors: batchtransform([query])
    Vectors->>Search: query embedding
    
    alt Dense Search
        Search->>ANN: search(embedding, limit)
        ANN->>Search: (indices, scores)
    end
    
    alt Sparse Search
        Search->>Scoring: search(query, limit)
        Scoring->>Search: (indices, scores)
    end
    
    alt Hybrid Search
        Search->>ANN: search(embedding, limit*2)
        Search->>Scoring: search(query, limit*2)
        Search->>Search: Merge results with weights
    end
    
    opt Content enabled
        Search->>Database: get(indices)
        Database->>Search: document content
    end
    
    Search->>Embeddings: results
    Embeddings->>User: [(id, score)] or [dict]
```

Sources:
- [src/python/txtai/embeddings/base.py:358-406]()
- [src/python/txtai/embeddings/search/search.py:17-267]()

## Content Storage and SQL

When content storage is enabled via the `content` parameter, the embeddings database creates a relational database (SQLite or DuckDB) to store document content alongside vectors. This enables SQL queries that combine semantic search with structured filtering.

### Content Database Configuration

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `content` | Enable content storage | `False` |
| `backend` | Database backend | `"sqlite"` (or `"duckdb"`) |
| `objects` | Enable object/binary storage | `False` |
| `columns` | Custom column definitions | `{"text": "text"}` |

Sources:
- [src/python/txtai/embeddings/base.py:961-981]()

### SQL with SIMILAR() Function

The embeddings database extends SQL with a custom `similar()` function that performs vector search within SQL queries. The SQL parser extracts the `similar()` clause, executes it as a vector search, and injects the results into the main SQL query.

```mermaid
flowchart TD
    SQLQuery["SQL Query with similar()"] --> Parser["SQL Parser\nDatabase.parse()"]
    
    Parser --> ExtractSimilar["Extract similar() clause"]
    Parser --> ExtractFilters["Extract WHERE filters"]
    Parser --> ExtractColumns["Extract SELECT columns"]
    
    ExtractSimilar --> VectorSearch["Execute Vector Search\nEmbeddings.search()"]
    VectorSearch --> IndexIds["Get matching indices"]
    
    IndexIds --> InjectIds["Inject ids into SQL\nWHERE indexid IN (...)"]
    ExtractFilters --> InjectIds
    ExtractColumns --> InjectIds
    
    InjectIds --> ExecuteSQL["Execute SQL Query\nDatabase.execute()"]
    ExecuteSQL --> Results["Query Results"]
```

Sources:
- [src/python/txtai/embeddings/search/search.py:128-188]()

### SQL Query Examples

```sql
-- Basic semantic search with content
SELECT id, text, score FROM txtai WHERE similar('feel good story')

-- Semantic search with filters
SELECT text, date FROM txtai 
WHERE similar('machine learning') AND score >= 0.5 AND date >= '2023-01-01'

-- Aggregation with semantic search
SELECT count(*) FROM txtai WHERE similar('climate change') AND score >= 0.3

-- Using custom columns
SELECT title, author, score FROM txtai 
WHERE similar('natural language processing')
```

Sources:
- [src/python/txtai/embeddings/base.py:358-406]()
- [docs/embeddings/query.md:34-121]()

### Query Translation

The embeddings database can translate natural language queries into SQL statements using the `query` component. This allows users to express complex filtering requirements in natural language.

```mermaid
flowchart LR
    NLQuery["Natural Language Query\ne.g. 'feel good story since yesterday'"] --> Query["query: Query\nTranslation Model"]
    Query --> SQLQuery["SQL Query\nWHERE similar() AND date >= ..."]
    SQLQuery --> Search["search() execution"]
    Search --> Results["Filtered Results"]
```

Example:
- Input: "feel good story since yesterday"
- Output: `SELECT id, text, score FROM txtai WHERE similar('feel good story') AND entry >= date('now', '-1 day')`

The query translation model can be configured via the `query` parameter. Default model: `NeuML/t5-small-txtsql`.

Sources:
- [src/python/txtai/embeddings/base.py:856-867]()
- [docs/embeddings/query.md:8-17]()

## Graph Networks

The embeddings database supports graph networks through the `graph` component, which uses NetworkX to model relationships between documents. Graphs are built automatically during indexing based on similarity and can be queried using openCypher syntax.

### Graph Configuration

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `graph` | Enable graph network | `True` or `{"limit": 15}` |
| `graph.limit` | Max edges per node | `15` |
| `graph.topics` | Enable topic extraction | `True` |

Sources:
- [src/python/txtai/embeddings/base.py:838-840]()

### Graph Creation Process

```mermaid
flowchart TD
    IndexComplete["Index Complete\nVectors + Database ready"] --> GraphIndex["graph.index(Search, Ids, batchsimilarity)"]
    
    GraphIndex --> ForEachDoc["For each document"]
    ForEachDoc --> FindSimilar["Find similar documents\nusing batchsimilarity()"]
    FindSimilar --> CreateEdges["Create edges\nbased on similarity scores"]
    CreateEdges --> AddToGraph["Add nodes and edges\nto NetworkX graph"]
    
    AddToGraph --> MoreDocs{"More docs?"}
    MoreDocs -->|Yes| ForEachDoc
    MoreDocs -->|No| TopicAnalysis["Topic Analysis\n(if enabled)"]
    TopicAnalysis --> GraphComplete["Graph Complete"]
```

Sources:
- [src/python/txtai/embeddings/base.py:152-153]()

### Graph Queries

Graph queries use openCypher syntax to traverse relationships:

```cypher
-- Find path between nodes
MATCH P=({id: 0})-[*1..3]->({id: 5})
RETURN P

-- Find connected components
MATCH (n)-[r]->(m)
RETURN n, r, m
```

Standard search results can be returned as graph structures by setting `graph=True`:

```python
# Returns graph structure instead of list
results = embeddings.search("query", graph=True)
```

Sources:
- [src/python/txtai/embeddings/base.py:398-404]()

## Advanced Features

The embeddings database includes several advanced features for specialized use cases.

### Subindexes

Subindexes allow creating multiple specialized indexes within a single embeddings database. Each subindex can use a different vector model optimized for a specific domain.

```mermaid
graph TD
    Embeddings["Embeddings\nMain Index"] --> Indexes["indexes: Indexes"]
    
    Indexes --> Index1["Subindex 1\nmodel: ModelA"]
    Indexes --> Index2["Subindex 2\nmodel: ModelB"]
    Indexes --> Index3["Subindex 3\nmodel: ModelC"]
    
    Index1 --> ANN1["ann: ANN\nSpecialized vectors"]
    Index2 --> ANN2["ann: ANN\nSpecialized vectors"]
    Index3 --> ANN3["ann: ANN\nSpecialized vectors"]
    
    Query["Search Query"] --> Indexes
    Indexes --> Results["Merged Results"]
```

Configuration example:
```python
config = {
    "indexes": {
        "medical": {"path": "model/medical-embeddings"},
        "legal": {"path": "model/legal-embeddings"}
    }
}
```

Sources:
- [src/python/txtai/embeddings/base.py:74-74]()
- [test/python/testembeddings.py:525-573]()

### Dimensionality Reduction

PCA (Principal Component Analysis) can be applied to reduce vector dimensions, particularly useful for word vector models.

```mermaid
flowchart LR
    Embeddings["Raw Embeddings"] --> PCA["Reducer\nPCA transformation"]
    PCA --> Reduced["Reduced Embeddings"]
    Reduced --> ANN["Store in ANN"]
    
    Query["Query Vector"] --> PCA
```

Configuration:
```python
config = {"pca": 3}  # Reduce to 3 principal components
```

Sources:
- [src/python/txtai/embeddings/base.py:44-44]()
- [src/python/txtai/embeddings/base.py:125-127]()
- [src/python/txtai/embeddings/index/index.py:321-376]()

### Quantization

Scalar quantization reduces memory usage by storing vectors with lower precision (1-8 bit).

```python
config = {
    "path": "sentence-transformers/all-MiniLM-L6-v2",
    "quantize": 1  # 1-bit quantization
}
```

Sources:
- [test/python/testembeddings.py:358-371]()

## Persistence

The embeddings database supports saving and loading indexes to/from disk or cloud storage. All components are persisted together in a directory structure.

### Save/Load Operations

| Method | Description | Parameters |
|--------|-------------|------------|
| `save(path, cloud)` | Save index to path | path: local path or archive name; cloud: cloud config |
| `load(path, cloud, config)` | Load index from path | path: local path or archive name; cloud: cloud config; config: override config |
| `exists(path, cloud)` | Check if index exists | path: local path; cloud: cloud config |

Sources:
- [src/python/txtai/embeddings/base.py:506-662]()

### Index Directory Structure

```
index_directory/
├── config.json              # Index configuration
├── embeddings               # Dense vectors (ANN index)
├── documents                # Content database (SQLite/DuckDB)
├── scoring                  # Sparse vectors (if enabled)
├── graph                    # Graph network (if enabled)
├── indexes/                 # Subindexes (if enabled)
│   ├── index1/
│   └── index2/
├── lsa                      # PCA reducer (if enabled)
└── ids                      # ID mapping (if content disabled)
```

Sources:
- [src/python/txtai/embeddings/base.py:605-662]()

### Persistence Flow

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Config
    participant ANN
    participant Database
    participant Scoring
    participant Graph
    participant Cloud
    
    User->>Embeddings: save(path)
    Embeddings->>Config: save(config, path)
    
    opt ANN enabled
        Embeddings->>ANN: save(path/embeddings)
    end
    
    opt Database enabled
        Embeddings->>Database: save(path/documents)
    end
    
    opt Scoring enabled
        Embeddings->>Scoring: save(path/scoring)
    end
    
    opt Graph enabled
        Embeddings->>Graph: save(path/graph)
    end
    
    opt Cloud configured
        Embeddings->>Cloud: save(path)
    end
    
    Embeddings->>User: Complete
```

Sources:
- [src/python/txtai/embeddings/base.py:605-662]()

### Cloud Storage

The embeddings database supports cloud storage backends (S3, GCS, Azure) for saving and loading indexes:

```python
# Save to cloud
embeddings.save("myindex", cloud={"provider": "s3", "bucket": "mybucket"})

# Load from cloud
embeddings.load("myindex", cloud={"provider": "s3", "bucket": "mybucket"})
```

Sources:
- [src/python/txtai/embeddings/base.py:547-549]()
- [src/python/txtai/embeddings/base.py:659-661]()

## Complete Index Lifecycle

The following diagram shows the complete lifecycle of an embeddings database from creation to querying:

```mermaid
stateDiagram-v2
    [*] --> Created: Embeddings(config)
    Created --> Configured: configure(config)
    
    Configured --> Indexing: index(documents)
    Indexing --> Indexed: Index complete
    
    Indexed --> Searching: search(query)
    Searching --> Indexed: Results returned
    
    Indexed --> Updating: upsert(documents)
    Updating --> Indexed: Updates applied
    
    Indexed --> Deleting: delete(ids)
    Deleting --> Indexed: Deletions applied
    
    Indexed --> Reindexing: reindex(config)
    Reindexing --> Indexed: Reindex complete
    
    Indexed --> Saving: save(path)
    Saving --> Persisted: Saved to disk/cloud
    
    Persisted --> Loading: load(path)
    Loading --> Indexed: Loaded from disk/cloud
    
    Indexed --> Closing: close()
    Closing --> [*]
```

Sources:
- [src/python/txtai/embeddings/base.py:30-702]()

## Conclusion

txtai's search capabilities provide a flexible and powerful system for finding relevant information using semantic understanding, structured queries, and relationship analysis. The combination of vector search, SQL integration, and graph capabilities allows for a wide range of search use cases, from simple semantic matching to complex data exploration and analysis.

By supporting multiple search modalities and index types, txtai enables developers to build sophisticated search applications that understand the meaning behind user queries and deliver contextually relevant results.

Sources:
- [src/python/txtai/embeddings/base.py:1-1045]()
- [docs/embeddings/index.md:1-121]()
- [docs/embeddings/query.md:1-180]()

---

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/configuration.md](docs/api/configuration.md)
- [docs/embeddings/configuration/ann.md](docs/embeddings/configuration/ann.md)
- [docs/embeddings/configuration/vectors.md](docs/embeddings/configuration/vectors.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/indexing.md](docs/embeddings/indexing.md)
- [docs/embeddings/query.md](docs/embeddings/query.md)
- [docs/workflow/index.md](docs/workflow/index.md)
- [examples/24_Whats_new_in_txtai_4_0.ipynb](examples/24_Whats_new_in_txtai_4_0.ipynb)
- [examples/workflow_quickstart.py](examples/workflow_quickstart.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/embeddings/index/configuration.py](src/python/txtai/embeddings/index/configuration.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of the Embeddings Database architecture and its core components. The Embeddings Database is txtai's foundational component that integrates vector indexes, content storage, and graph networks into a unified semantic search system.

The `Embeddings` class [src/python/txtai/embeddings/base.py:22-27]() is the primary interface for building, managing, and searching these databases. It utilizes a modular design powered by the factory pattern to handle vectorization, approximate nearest neighbor (ANN) indexing, relational storage, and relationship modeling.

## Core Embeddings Class Structure

The `Embeddings` class [src/python/txtai/embeddings/base.py:22-1108]() serves as the central orchestrator that manages multiple specialized components. Each component is created through factory methods and can be independently enabled or disabled through configuration.

### System Architecture Diagram

The following diagram bridges the high-level functional components to their specific implementation classes and factory providers.

```mermaid
graph TB
    Embeddings["Embeddings<br/>(txtai.embeddings.base.Embeddings)"]
    
    subgraph "Component Instances"
        model["model: Vectors<br/>Dense vector generation"]
        ann["ann: ANN<br/>Approximate nearest neighbor"]
        scoring["scoring: Scoring<br/>Sparse vectors/BM25"]
        database["database: Database<br/>Content storage"]
        graph["graph: Graph<br/>Network relationships"]
        indexes["indexes: Indexes<br/>Subindexes"]
        reducer["reducer: Reducer<br/>Dimensionality reduction"]
        query["query: Query<br/>Query model"]
        ids["ids: IndexIds<br/>ID mapping (no database)"]
    end
    
    subgraph "Factory & Creation Logic"
        loadvectors["loadvectors()<br/>VectorsFactory.create()"]
        createann["createann()<br/>ANNFactory.create()"]
        createscoring["createscoring()<br/>ScoringFactory.create()"]
        createdatabase["createdatabase()<br/>DatabaseFactory.create()"]
        creategraph["creategraph()<br/>GraphFactory.create()"]
        createindexes["createindexes()<br/>Embeddings instances"]
    end
    
    Embeddings --> model
    Embeddings --> ann
    Embeddings --> scoring
    Embeddings --> database
    Embeddings --> graph
    Embeddings --> indexes
    Embeddings --> reducer
    Embeddings --> query
    Embeddings --> ids
    
    loadvectors -.->|creates| model
    createann -.->|creates| ann
    createscoring -.->|creates| scoring
    createdatabase -.->|creates| database
    creategraph -.->|creates| graph
    createindexes -.->|creates| indexes
```

**Sources:** [src/python/txtai/embeddings/base.py:22-83](), [src/python/txtai/embeddings/base.py:888-1075](), [src/python/txtai/embeddings/base.py:9-15]()

### Component Attributes

The `Embeddings` class initializes the following component attributes in its `__init__` method [src/python/txtai/embeddings/base.py:30-83]():

| Attribute | Type | Purpose | Optional |
|-----------|------|---------|----------|
| `config` | dict | Index configuration parameters [src/python/txtai/embeddings/base.py:41]() | No |
| `model` | Vectors | Dense vector model for transforming data to embeddings [src/python/txtai/embeddings/base.py:47]() | Yes |
| `ann` | ANN | Approximate nearest neighbor index for vector search [src/python/txtai/embeddings/base.py:50]() | Yes |
| `scoring` | Scoring | Sparse keyword/vector scoring index [src/python/txtai/embeddings/base.py:65]() | Yes |
| `database` | Database | Document content storage (SQLite/DuckDB) [src/python/txtai/embeddings/base.py:56]() | Yes |
| `graph` | Graph | Network for relationship modeling [src/python/txtai/embeddings/base.py:62]() | Yes |
| `indexes` | Indexes | Multiple specialized subindexes [src/python/txtai/embeddings/base.py:74]() | Yes |
| `reducer` | Reducer | PCA/LSA dimensionality reduction [src/python/txtai/embeddings/base.py:44]() | Yes |
| `query` | Query | Query transformation model [src/python/txtai/embeddings/base.py:68]() | Yes |
| `ids` | IndexIds | ID mapping when database disabled [src/python/txtai/embeddings/base.py:53]() | Yes |
| `functions` | Functions | Resolvable SQL functions [src/python/txtai/embeddings/base.py:59]() | Yes |
| `archive` | Archive | Archive file handler [src/python/txtai/embeddings/base.py:71]() | Yes |
| `models` | dict | Shared model cache across instances [src/python/txtai/embeddings/base.py:77]() | Yes |

**Sources:** [src/python/txtai/embeddings/base.py:40-77]()

## Vector Generation System

The vector generation system transforms text into numerical embeddings through the `Vectors` base class and its implementations.

```mermaid
graph LR
    subgraph "Vectors Base Class"
        Vectors["Vectors<br/>(txtai.vectors.base.Vectors)"]
        
        subgraph "Core Methods"
            loadmodel["loadmodel(path)<br/>Load vector model"]
            encode["encode(data, category)<br/>Transform to vectors"]
            batchtransform["batchtransform(documents)<br/>Batch processing"]
            vectorize["vectorize(data)<br/>Encode + normalize + quantize"]
        end
        
        subgraph "Vector Processing Pipeline"
            prepare["prepare(data, category)<br/>Add instructions"]
            tokens["tokens(data)<br/>Tokenization"]
            truncate["truncate(embeddings)<br/>Dimensionality reduction"]
            normalize["normalize(embeddings)<br/>L2 normalization"]
            quantize["quantize(embeddings)<br/>Scalar quantization"]
        end
    end
    
    Vectors --> loadmodel
    Vectors --> encode
    Vectors --> batchtransform
    Vectors --> vectorize
    
    batchtransform --> prepare
    prepare --> tokens
    vectorize --> encode
    encode --> truncate
    truncate --> normalize
    normalize --> quantize
```

**Sources:** [src/python/txtai/vectors/base.py:17-477](), [docs/embeddings/configuration/vectors.md:1-159]()

### Vector Transformation Process

The vectorization process is configuration-driven. The `path` parameter [docs/embeddings/configuration/vectors.md:5-11]() sets the model location, while the `method` [docs/embeddings/configuration/vectors.md:13-16]() defines the framework (e.g., `transformers`, `sentence-transformers`, `llama.cpp`, `litellm`).

1. **Preparation**: Documents are prepared with category-specific instructions (e.g., query vs. data prefixes) [docs/embeddings/configuration/vectors.md:111-121]().
2. **Batching**: The `batch` and `encodebatch` parameters control how data streams are chunked and processed [docs/embeddings/configuration/vectors.md:79-91]().
3. **Encoding**: The underlying model generates dense embeddings.
4. **Post-Processing**:
    - **Truncation**: For Matryoshka models [docs/embeddings/configuration/vectors.md:93-99]().
    - **Normalization**: L2 normalization for cosine similarity.
    - **Quantization**: Scalar quantization (1-8 bits) for memory optimization [docs/embeddings/configuration/vectors.md:100-110]().

**Sources:** [docs/embeddings/configuration/vectors.md:1-159](), [docs/embeddings/indexing.md:8-17]()

## ANN Index Layer

The Approximate Nearest Neighbor (ANN) layer provides dense vector search capabilities through the `ann` attribute [src/python/txtai/embeddings/base.py:50]().

```mermaid
graph TB
    subgraph "ANN Creation and Management"
        createann["createann()<br/>(base.py:958-970)"]
        ANNFactory["ANNFactory.create(config)<br/>Returns ANN instance"]
        
        backends["Backend Implementations"]
        
        faiss["Faiss<br/>Facebook's optimized library"]
        hnswlib["Hnswlib<br/>Hierarchical graphs"]
        numpy["NumPy<br/>Array-based baseline"]
        torch["PyTorch<br/>GPU acceleration"]
        annoy["Annoy<br/>Spotify's memory-efficient"]
        ggml["GGML<br/>Quantized inference"]
        pgvector["PGVector<br/>PostgreSQL extension"]
        sqlitevec["SQLite-vec<br/>SQLite extension"]
    end
    
    subgraph "ANN Operations"
        index_op["index(embeddings)<br/>Build index from vectors"]
        append_op["append(embeddings)<br/>Add new vectors"]
        delete_op["delete(indices)<br/>Remove vectors"]
        search_op["search(queries, limit)<br/>Find nearest neighbors"]
        count_op["count()<br/>Total vectors"]
    end
    
    createann --> ANNFactory
    ANNFactory --> backends
    backends --> faiss
    backends --> hnswlib
    backends --> numpy
    backends --> torch
    backends --> annoy
    backends --> ggml
    backends --> pgvector
    backends --> sqlitevec
```

**Sources:** [src/python/txtai/embeddings/base.py:958-970](), [docs/embeddings/configuration/ann.md:1-129](), [src/python/txtai/embeddings/base.py:9]()

### ANN Index Lifecycle

The ANN index is created through a lazy initialization pattern:

1. **Configuration**: `createann()` [src/python/txtai/embeddings/base.py:958-970]() is called when indexing begins. The default backend is `faiss` [docs/embeddings/configuration/ann.md:10]().
2. **Index Building**: After document transformation, `self.ann.index(embeddings)` [src/python/txtai/embeddings/base.py:133-136]() builds the index.
3. **Persistence**: Save/load operations write to the `embeddings` file within the index directory [src/python/txtai/embeddings/base.py:627-628](), [src/python/txtai/embeddings/base.py:563-565]().
4. **Cleanup**: The `close()` method [src/python/txtai/embeddings/base.py:672-675]() frees ANN resources.

**Sources:** [src/python/txtai/embeddings/base.py:103-154](), [src/python/txtai/embeddings/base.py:958-970]()

## Sparse Scoring Layer

The `scoring` attribute [src/python/txtai/embeddings/base.py:65]() provides sparse vector and keyword-based scoring through BM25, TF-IDF, or learned sparse encoders like SPLADE.

### Scoring Configuration Shortcuts

The `Embeddings` class provides configuration shortcuts [src/python/txtai/embeddings/base.py:834-875]() that expand into full scoring configurations:

| Shortcut | Expands To | Description |
|----------|------------|-------------|
| `keyword: True` | `scoring: {method: "bm25", ...}` | BM25 keyword search [docs/embeddings/indexing.md:115-122]() |
| `sparse: True` | `scoring: {method: "sparse", ...}` | Learned sparse vectors (e.g., SPLADE) [docs/embeddings/indexing.md:115-122]() |
| `hybrid: True` | `scoring: {method: "bm25"}, dense: True` | Dense + BM25 hybrid search [docs/embeddings/indexing.md:115-122]() |

**Sources:** [src/python/txtai/embeddings/base.py:834-875](), [docs/embeddings/indexing.md:115-122](), [src/python/txtai/embeddings/base.py:14]()

## Content Database System

The `database` attribute [src/python/txtai/embeddings/base.py:56]() stores document content and metadata, enabling SQL queries and result enrichment.

### Database Configuration

Database creation is controlled by the `content` configuration parameter [src/python/txtai/embeddings/base.py:972-992]():

- **Enabled** (`content: True`): Creates a SQLite database by default [docs/embeddings/indexing.md:22-26]().
- **DuckDB** (`content: "duckdb"`): Creates a DuckDB database for analytical workloads.
- **Objects** (`objects: True`): Enables binary object storage [docs/embeddings/query.md:123-148]().

### SQL Integration

When content storage is enabled, txtai translates SQL queries into a format understood by the underlying database engine [docs/embeddings/query.md:19-21](). It injects a custom `similar()` function [docs/embeddings/query.md:31-60]() to join vector search results with relational filters.

**Sources:** [src/python/txtai/embeddings/base.py:972-992](), [docs/embeddings/query.md:19-60](), [src/python/txtai/embeddings/base.py:12]()

## Graph Network Layer

The `graph` attribute [src/python/txtai/embeddings/base.py:62]() enables relationship modeling and topic analysis. Vector embeddings are used to automatically create relationships in the graph [docs/embeddings/indexing.md:83-86]().

- **Backend**: Primarily uses NetworkX for graph operations.
- **Indexing**: The graph is built after vectors are generated [src/python/txtai/embeddings/base.py:151-153]().
- **Topics**: Uses community detection algorithms on the semantic graph for topic modeling [docs/embeddings/indexing.md:97-105]().

**Sources:** [src/python/txtai/embeddings/base.py:994-1014](), [docs/embeddings/indexing.md:83-114](), [src/python/txtai/embeddings/base.py:13]()

## Subindexes System

The `indexes` attribute [src/python/txtai/embeddings/base.py:74]() allows an embeddings instance to have associated subindexes, which are themselves `Embeddings` instances [docs/embeddings/indexing.md:123-126]().

### Subindex Model Sharing

To optimize resource usage, subindexes can share a common model cache [src/python/txtai/embeddings/base.py:896-898]():

```python
# Create model cache if subindexes are enabled
if "indexes" in self.config and self.models is None:
    self.models = {}
```

This cache is passed to each subindex during creation [src/python/txtai/embeddings/base.py:1047](), preventing the same model from being loaded multiple times.

**Sources:** [src/python/txtai/embeddings/base.py:1030-1052](), [src/python/txtai/embeddings/base.py:74](), [src/python/txtai/embeddings/base.py:896-898]()

## Persistence and Cloud Integration

The `save` [src/python/txtai/embeddings/base.py:605-661]() and `load` [src/python/txtai/embeddings/base.py:532-603]() methods handle index persistence.

- **Archives**: Supports saving as compressed `.tar.gz` or `.zip` files [docs/embeddings/indexing.md:47-51]().
- **Cloud Storage**: Integrates with S3, GCS, and Azure Blob Storage via the `cloud` configuration [docs/embeddings/indexing.md:53-59]().
- **Configuration**: The `Configuration` class [src/python/txtai/embeddings/index/configuration.py:11]() handles saving/loading the `config.json` or pickle file.

**Sources:** [src/python/txtai/embeddings/base.py:532-661](), [docs/embeddings/indexing.md:39-66](), [src/python/txtai/embeddings/index/configuration.py:11-72]()

---

# Page: Vector Search

# Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/ann.md](docs/embeddings/configuration/ann.md)
- [docs/embeddings/configuration/vectors.md](docs/embeddings/configuration/vectors.md)
- [src/python/txtai/ann/sparse/ivfsparse.py](src/python/txtai/ann/sparse/ivfsparse.py)
- [src/python/txtai/ann/sparse/pgsparse.py](src/python/txtai/ann/sparse/pgsparse.py)
- [src/python/txtai/embeddings/index/indexids.py](src/python/txtai/embeddings/index/indexids.py)
- [src/python/txtai/embeddings/search/__init__.py](src/python/txtai/embeddings/search/__init__.py)
- [src/python/txtai/embeddings/search/base.py](src/python/txtai/embeddings/search/base.py)
- [src/python/txtai/embeddings/search/hybrid.py](src/python/txtai/embeddings/search/hybrid.py)
- [src/python/txtai/embeddings/search/ids.py](src/python/txtai/embeddings/search/ids.py)
- [src/python/txtai/models/pooling/base.py](src/python/txtai/models/pooling/base.py)
- [src/python/txtai/models/pooling/factory.py](src/python/txtai/models/pooling/factory.py)
- [src/python/txtai/models/pooling/late.py](src/python/txtai/models/pooling/late.py)
- [src/python/txtai/models/pooling/muvera.py](src/python/txtai/models/pooling/muvera.py)
- [src/python/txtai/pipeline/text/lateencoder.py](src/python/txtai/pipeline/text/lateencoder.py)
- [src/python/txtai/scoring/normalize.py](src/python/txtai/scoring/normalize.py)
- [src/python/txtai/scoring/sparse.py](src/python/txtai/scoring/sparse.py)
- [src/python/txtai/scoring/tfidf.py](src/python/txtai/scoring/tfidf.py)
- [src/python/txtai/vectors/dense/huggingface.py](src/python/txtai/vectors/dense/huggingface.py)
- [src/python/txtai/vectors/sparse/base.py](src/python/txtai/vectors/sparse/base.py)
- [src/python/txtai/vectors/sparse/sbert.py](src/python/txtai/vectors/sparse/sbert.py)
- [test/python/testann/testsparse.py](test/python/testann/testsparse.py)
- [test/python/testmodels/__init__.py](test/python/testmodels/__init__.py)
- [test/python/testmodels/testmodels.py](test/python/testmodels/testmodels.py)
- [test/python/testmodels/testpooling.py](test/python/testmodels/testpooling.py)
- [test/python/testpipeline/testtext/testlabels.py](test/python/testpipeline/testtext/testlabels.py)
- [test/python/testscoring/testkeyword.py](test/python/testscoring/testkeyword.py)
- [test/python/testscoring/testsparse.py](test/python/testscoring/testsparse.py)
- [test/python/testvectors/testsparse/testvectors.py](test/python/testvectors/testsparse/testvectors.py)

</details>



## Purpose and Scope

This page documents the vector search capabilities of txtai's embeddings database. Vector search enables finding documents most similar to a query by comparing their embeddings in vector space. This includes dense vector search (traditional semantic search), sparse vector search (keyword and learned sparse retrieval), hybrid search (combining both), and late interaction models with reranking.

For information about the overall embeddings database architecture, see [Architecture and Components](3.1). For content storage and SQL integration, see [Content Storage and SQL](3.3). For index building operations, see [Index Operations](3.5).

## Overview

Vector search in txtai operates through the `Embeddings` class and supports multiple search strategies that can be combined or used independently. All search operations ultimately flow through the `Search` class which coordinates between different index types (dense ANN, sparse scoring) and the content database.

**Search Flow Architecture**

```mermaid
graph TB
    Query["Query Input<br/>(text, SQL, or graph)"]
    Search["Search Class<br/>txtai.embeddings.search.Search"]
    
    subgraph "Query Processing"
        Transform["batchtransform()<br/>Convert to vectors"]
        Terms["Terms()<br/>Extract keywords"]
    end
    
    subgraph "Index Search"
        DenseANN["ANN Index<br/>self.ann.search()"]
        SparseScoring["Scoring Index<br/>self.scoring.search()"]
        HybridMerge["Hybrid Merge<br/>txtai.embeddings.search.Hybrid"]
    end
    
    subgraph "Content Retrieval"
        Database["Database<br/>self.database"]
        Resolve["Resolve IDs<br/>Map indexid to uid"]
    end
    
    Results["Search Results<br/>(id, score) or dict"]
    
    Query --> Search
    Search --> Transform
    Search --> Terms
    Transform --> DenseANN
    Terms --> SparseScoring
    DenseANN --> HybridMerge
    SparseScoring --> HybridMerge
    HybridMerge --> Resolve
    Resolve --> Database
    Database --> Results
```

Sources: [src/python/txtai/embeddings/search/base.py:15-83](), [src/python/txtai/embeddings/search/hybrid.py:8-32]()

## Dense Vector Search

Dense vector search converts queries and documents into continuous vector representations where semantic similarity is measured by distance in vector space. This is the traditional semantic search approach.

### Vector Generation and ANN Backends

The `Vectors` class (created via `VectorsFactory`) generates embeddings, while the `ANN` class (created via `ANNFactory`) stores and searches them. Multiple ANN backends are supported with different performance characteristics.

**Dense Search Components**

```mermaid
graph LR
    subgraph "Vector Generation"
        VectorsFactory["VectorsFactory"]
        Transformers["HuggingFaceVectors"]
        LiteLLM["LiteLLMVectors"]
        LlamaCpp["LlamaCppVectors"]
    end
    
    subgraph "ANN Storage"
        ANNFactory["ANNFactory"]
        Faiss["Faiss ANN"]
        Hnswlib["Hnswlib ANN"]
        NumPy["NumPy ANN"]
        Torch["Torch ANN"]
    end
    
    subgraph "Search Operations"
        ann_search["ann.search()<br/>K-nearest neighbors"]
    end
    
    VectorsFactory --> Transformers
    VectorsFactory --> LiteLLM
    VectorsFactory --> LlamaCpp
    
    ANNFactory --> Faiss
    ANNFactory --> Hnswlib
    ANNFactory --> NumPy
    ANNFactory --> Torch
    
    Faiss --> ann_search
    Hnswlib --> ann_search
```

Sources: [docs/embeddings/configuration/vectors.md:13-69](), [docs/embeddings/configuration/ann.md:5-129]()

### Pooling Methods

Pooling transforms hidden states from Transformer models into fixed-length vectors. The `PoolingFactory` determines the method based on model configuration.

| Method | Class | Description |
|--------|-------|-------------|
| `meanpooling` | `MeanPooling` | Average of all token embeddings (default) |
| `clspooling` | `ClsPooling` | Uses the `[CLS]` token embedding |
| `latepooling` | `LatePooling` | Retains token-level embeddings for late interaction |

Sources: [src/python/txtai/models/pooling/factory.py:17-60](), [src/python/txtai/models/pooling/factory.py:62-96]()

## Sparse Vector Search

Sparse vector search uses sparse representations where only a small fraction of dimensions are non-zero. This includes both keyword-based methods (BM25, TF-IDF) and learned sparse retrieval models (SPLADE).

### Keyword-Based Sparse Search

Keyword search uses the `Scoring` class with methods like BM25 or TF-IDF. These methods calculate term importance based on frequency statistics.

| Method | Class | Description |
|-----------|--------|-------------|
| `bm25` | `BM25` | Best Match 25 (standard keyword ranking) |
| `tfidf` | `TFIDF` | Term Frequency-Inverse Document Frequency |
| `pgtext` | `PGText` | PostgreSQL full-text search integration |

Sources: [src/python/txtai/scoring/tfidf.py:21-58](), [test/python/testscoring/testkeyword.py:81-119]()

### Learned Sparse Retrieval (SPLADE)

Learned sparse retrieval uses neural models (like SPLADE) that produce sparse vectors with learned importance weights. These are handled by the `Sparse` scoring class.

*   **Implementation**: `Sparse` scoring wraps a `SparseVectors` model and a `SparseANN` backend.
*   **Backends**: Supports `IVFSparse` (inverted file index) and `PGSparse` (Postgres-based sparse storage).
*   **Data Flow**: `Sparse.insert` streams documents to a background encoding thread which uses `SparseVectors.vectors` to generate sparse matrices.

Sources: [src/python/txtai/scoring/sparse.py:15-53](), [src/python/txtai/scoring/sparse.py:106-114](), [test/python/testscoring/testsparse.py:46-74]()

## Hybrid Search

Hybrid search combines dense and sparse search results using score fusion strategies.

### Fusion Strategies

The `Hybrid` class selects a fusion method based on the sparse scoring configuration:

1.  **Convex Combination**: Linear weighted sum of normalized scores. Used when sparse scores are normalized.
2.  **Reciprocal Rank Fusion (RRF)**: Combines results based on their rank positions. Used for unnormalized scores.
3.  **Log-Odds Conjunction**: Bayesian fusion for `BB25` normalized scores.

Sources: [src/python/txtai/embeddings/search/hybrid.py:8-32](), [src/python/txtai/embeddings/search/hybrid.py:63-83]()

### Bayesian Normalization (BB25)

The `Normalize` class implements Bayesian score calibration (BB25). It transforms raw scores into calibrated probabilities in the `[0, 1]` range using a sigmoid function with per-query adaptive parameters (`beta=median`, `alpha=1/std`).

Sources: [src/python/txtai/scoring/normalize.py:78-117](), [src/python/txtai/scoring/sparse.py:204-224]()

## Late Interaction and MUVERA

Late interaction models (e.g., ColBERT) retain token-level embeddings. During search, similarity is computed as the sum of maximum similarities between query tokens and document tokens.

### MUVERA Algorithm

To enable efficient retrieval for late interaction models, txtai uses the **MUVERA** (Multi-Vector Retrieval Algorithm). It projects multi-vector representations into a single high-dimensional fixed vector using random projections and hashing.

*   **Configuration**: Controlled via `muvera` parameters: `repetitions`, `hashes`, and `projection`.
*   **Dimensions**: Default dimensionality is $20 \times 2^5 \times 16 = 10,240$.

Sources: [docs/embeddings/configuration/vectors.md:143-151](), [test/python/testmodels/testpooling.py:74-90]()

## Reranker Pipeline

The `Reranker` pipeline performs two-stage retrieval. It first retrieves a set of candidates using a fast index (dense or sparse) and then reranks them using a more computationally expensive model, such as a Cross-Encoder or a Late Interaction model.

**Reranker Logic**:
1.  **Retrieval**: Calls `embeddings.search` to get top-K candidates.
2.  **Scoring**: Passes query and candidate text to a `Similarity` or `CrossEncoder` pipeline.
3.  **Sorting**: Re-sorts candidates based on the new scores.

Sources: [src/python/txtai/embeddings/search/base.py:102-120](), [test/python/testmodels/testpooling.py:74-90]()

## Configuration Reference

### Vector Settings
| Parameter | Description |
|-----------|-------------|
| `path` | Path to the model (HF Hub or local) |
| `method` | Embedding method (`transformers`, `litellm`, `llama.cpp`, etc.) |
| `dimensionality` | Truncates vectors for MRL models |
| `quantize` | Enables 1-8 bit scalar quantization |
| `instructions` | Query/Data prefixes for asymmetric search |

Sources: [docs/embeddings/configuration/vectors.md:5-121]()

### ANN Backend Settings
| Backend | Key Features |
|---------|--------------|
| `faiss` | Supports `IVF`, `Flat`, and scalar quantization |
| `hnsw` | Graph-based; supports `efconstruction` and `M` params |
| `torch` | GPU-enabled; supports `fp4`, `nf4`, and `int8` quantization |
| `sqlite` | Uses `sqlite-vec` for vector storage in SQLite |

Sources: [docs/embeddings/configuration/ann.md:14-128]()

---

# Page: Content Storage and SQL

# Content Storage and SQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/database.md](docs/embeddings/configuration/database.md)
- [docs/embeddings/configuration/general.md](docs/embeddings/configuration/general.md)
- [docs/embeddings/configuration/graph.md](docs/embeddings/configuration/graph.md)
- [docs/embeddings/configuration/scoring.md](docs/embeddings/configuration/scoring.md)
- [src/python/txtai/database/__init__.py](src/python/txtai/database/__init__.py)
- [src/python/txtai/database/base.py](src/python/txtai/database/base.py)
- [src/python/txtai/database/duckdb.py](src/python/txtai/database/duckdb.py)
- [src/python/txtai/database/factory.py](src/python/txtai/database/factory.py)
- [src/python/txtai/database/rdbms.py](src/python/txtai/database/rdbms.py)
- [src/python/txtai/database/schema/statement.py](src/python/txtai/database/schema/statement.py)
- [src/python/txtai/database/sql/__init__.py](src/python/txtai/database/sql/__init__.py)
- [src/python/txtai/database/sql/aggregate.py](src/python/txtai/database/sql/aggregate.py)
- [src/python/txtai/database/sql/base.py](src/python/txtai/database/sql/base.py)
- [src/python/txtai/database/sql/expression.py](src/python/txtai/database/sql/expression.py)
- [src/python/txtai/database/sql/token.py](src/python/txtai/database/sql/token.py)
- [src/python/txtai/database/sqlite.py](src/python/txtai/database/sqlite.py)
- [src/python/txtai/embeddings/index/indexes.py](src/python/txtai/embeddings/index/indexes.py)
- [src/python/txtai/scoring/__init__.py](src/python/txtai/scoring/__init__.py)
- [test/python/testdatabase/testclient.py](test/python/testdatabase/testclient.py)
- [test/python/testdatabase/testduckdb.py](test/python/testdatabase/testduckdb.py)
- [test/python/testdatabase/testrdbms.py](test/python/testdatabase/testrdbms.py)
- [test/python/testdatabase/testsql.py](test/python/testdatabase/testsql.py)
- [test/python/testdatabase/testsqlite.py](test/python/testdatabase/testsqlite.py)

</details>



The content database in txtai stores document metadata and content, enabling SQL-driven queries that combine vector similarity search with structured data operations. This page explains how txtai stores content, executes SQL queries, and integrates the `SIMILAR()` function to bridge semantic search with relational queries.

For vector search capabilities, see page 3.2. For graph analysis, see page 3.4.

## Database Architecture

The content database stores document content and enables SQL queries. txtai supports two primary embedded database backends: SQLite and DuckDB.

### Database Components

```mermaid
graph TB
    subgraph "txtai.embeddings.Embeddings"
        EmbeddingsDatabase["self.database"]
    end
    
    subgraph "txtai.database.DatabaseFactory"
        DatabaseFactory["create()"]
    end

    subgraph "txtai.database.RDBMS (Base)"
        RDBMSBase["RDBMS"]
    end
    
    subgraph "Implementations"
        SQLiteImpl["txtai.database.sqlite.SQLite"]
        DuckDBImpl["txtai.database.duckdb.DuckDB"]
    end
    
    subgraph "SQL Translation Engine"
        SQLParser["txtai.database.sql.SQL"]
        ExpressionParser["txtai.database.sql.Expression"]
        TokenParser["txtai.database.sql.Token"]
    end
    
    subgraph "Storage"
        SQLiteFile["SQLite (.sqlite)"]
        DuckDBFile["DuckDB (.duckdb)"]
        Encoder["EncoderFactory (Objects)"]
    end
    
    EmbeddingsDatabase --> DatabaseFactory
    DatabaseFactory --> SQLiteImpl
    DatabaseFactory --> DuckDBImpl
    SQLiteImpl -- "inherits" --> RDBMSBase
    DuckDBImpl -- "inherits" --> RDBMSBase
    
    RDBMSBase --> SQLParser
    SQLParser --> ExpressionParser
    ExpressionParser --> TokenParser
    
    SQLiteImpl --> SQLiteFile
    DuckDBImpl --> DuckDBFile
    RDBMSBase --> Encoder
```

Sources: [src/python/txtai/database/base.py:15-20]() , [src/python/txtai/database/sqlite.py:11-14]() , [src/python/txtai/database/duckdb.py:23-26]() , [src/python/txtai/database/sql/base.py:11-14]()

### Database Creation

The database is initialized when the `content` parameter is enabled in the configuration. The `DatabaseFactory` determines the specific implementation (SQLite by default, or DuckDB if specified).

[src/python/txtai/database/base.py:221-242]()

The `Database` base class initializes the SQL translation engine and the optional object encoder:
[src/python/txtai/database/base.py:232-237]()

## Content Storage Schema

Documents are stored in a relational structure. The primary tables are defined in `Statement`.

### Core Schema (RDBMS)

| Table | Column | Description |
|--------|------|-------------|
| `documents` | `id`, `data`, `tags`, `entry` | Metadata and JSON content |
| `sections` | `indexid`, `id`, `text`, `tags`, `entry` | Searchable text segments |
| `objects` | `id`, `object`, `tags`, `entry` | Binary objects (images/models) |

The `data` column in the `documents` table stores the original dictionary as a JSON string. Field access during SQL queries uses database-specific JSON functions (e.g., `json_extract` for SQLite).

### JSON Field Resolution

The `RDBMS.resolve()` method handles mapping logical names to physical database columns or JSON paths:

[src/python/txtai/database/rdbms.py:132-163]()

If a column is not a standard field (like `id` or `text`), it is treated as a JSON attribute and resolved via `jsoncolumn()`:
[src/python/txtai/database/rdbms.py:162-163]()

## SQL Translation Engine

txtai features a custom SQL translation engine that converts standard SQL into the specific dialect of the underlying backend (SQLite or DuckDB) while injecting similarity results.

### Translation Flow

```mermaid
sequenceDiagram
    participant U as User Query
    participant S as SQL.__call__
    participant E as Expression.__call__
    participant R as RDBMS.resolve
    
    U->>S: "SELECT text FROM txtai WHERE similar('ai')"
    S->>S: tokenize()
    S->>E: parse(tokens, "where")
    E->>R: resolve("text")
    R-->>E: "text" (or json_extract)
    E->>E: similar() -> extract query
    E-->>S: Transformed Clause
    S-->>U: { "select": "text", "similar": [["ai"]] }
```

Sources: [src/python/txtai/database/sql/base.py:31-70]() , [src/python/txtai/database/sql/expression.py:25-50]()

### The SIMILAR() Function Integration

The `SIMILAR()` function is a txtai-specific SQL extension. It is parsed by `Expression.similar()`:

[src/python/txtai/database/sql/expression.py:245-278]()

1.  **Detection**: The engine identifies the `similar` keyword.
2.  **Extraction**: It extracts the search term and optional parameters (limit, weights).
3.  **Placeholder**: It replaces the function in the SQL string with a placeholder (e.g., `__SIMILAR__0`).
4.  **Execution**: `Database.search()` executes the vector search, then calls `embed()` to replace the placeholder with an `indexid IN (...)` clause.

[src/python/txtai/database/base.py:150-164]()

### JSON Field Resolution (Bracket Notation)

The engine supports bracket notation `[field]` for complex JSON keys or fields with spaces:

[src/python/txtai/database/sql/expression.py:205-243]()

This is translated into `json_extract(data, '$.field')` for SQLite or `json_extract_string(data, '$.field')` for DuckDB.

## Database Implementations

### SQLite
The default backend. It uses the `sqlite3` standard library and supports custom Python functions via `create_function`.

[src/python/txtai/database/sqlite.py:32-39]()

### DuckDB
An OLAP-optimized backend. Since DuckDB does not support named parameters in the same way as SQLite, the `DuckDB` class implements `formatargs()` to translate `:name` placeholders to `?` and reorder arguments:

[src/python/txtai/database/duckdb.py:126-156]()

## Custom SQL Functions

Users can register Python functions to be callable within SQL queries.

### Registration Logic
Functions are registered in the configuration and applied to the connection during initialization:

[src/python/txtai/database/base.py:253-283]()

### Implementation Example (SQLite)
[src/python/txtai/database/sqlite.py:38-39]()

## Aggregation and Distributed Queries

For clustered environments, the `Aggregate` class handles merging SQL results from multiple shards.

### Aggregate Processing
[src/python/txtai/database/sql/aggregate.py:11-30]()

The engine identifies aggregate functions (SUM, AVG, COUNT) and merges them:
[src/python/txtai/database/sql/aggregate.py:76-113]()

## Key Classes and Functions

| Class/Function | Location | Description |
| :--- | :--- | :--- |
| `Database` | [src/python/txtai/database/base.py:15]() | Abstract base for content storage. |
| `RDBMS` | [src/python/txtai/database/rdbms.py:13]() | Base class for relational backends. |
| `SQL` | [src/python/txtai/database/sql/base.py:11]() | Main SQL translation entry point. |
| `Expression` | [src/python/txtai/database/sql/expression.py:8]() | Handles clause-level transformations. |
| `Token` | [src/python/txtai/database/sql/token.py:8]() | Utilities for SQL token identification. |
| `search()` | [src/python/txtai/database/base.py:116]() | Main method for executing SQL + Similarity. |

Sources: [src/python/txtai/database/base.py]() , [src/python/txtai/database/rdbms.py]() , [src/python/txtai/database/sql/base.py]() , [src/python/txtai/database/sql/expression.py]()

---

# Page: Graph Networks

# Graph Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/33_Query_translation.ipynb](examples/33_Query_translation.ipynb)
- [examples/42_Prompt_driven_search_with_LLMs.ipynb](examples/42_Prompt_driven_search_with_LLMs.ipynb)
- [examples/44_Prompt_templates_and_task_chains.ipynb](examples/44_Prompt_templates_and_task_chains.ipynb)
- [examples/46_Whats_new_in_txtai_6_0.ipynb](examples/46_Whats_new_in_txtai_6_0.ipynb)
- [examples/51_Custom_API_Endpoints.ipynb](examples/51_Custom_API_Endpoints.ipynb)
- [examples/53_Integrate_LLM_Frameworks.ipynb](examples/53_Integrate_LLM_Frameworks.ipynb)
- [examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb](examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb)
- [examples/62_RAG_with_llama_cpp_and_external_API_services.ipynb](examples/62_RAG_with_llama_cpp_and_external_API_services.ipynb)
- [src/python/txtai/graph/__init__.py](src/python/txtai/graph/__init__.py)
- [src/python/txtai/graph/base.py](src/python/txtai/graph/base.py)
- [src/python/txtai/graph/factory.py](src/python/txtai/graph/factory.py)
- [src/python/txtai/graph/networkx.py](src/python/txtai/graph/networkx.py)
- [src/python/txtai/graph/query.py](src/python/txtai/graph/query.py)
- [src/python/txtai/graph/topics.py](src/python/txtai/graph/topics.py)
- [test/python/testdatabase/testdatabase.py](test/python/testdatabase/testdatabase.py)
- [test/python/testgraph.py](test/python/testgraph.py)

</details>



Graph networks in txtai provide relationship modeling, topic analysis, and network-based retrieval to complement vector similarity search. By integrating a graph structure directly into the [Embeddings Database](2.1), txtai enables advanced patterns like **GraphRAG**, community detection, and path-based discovery.

## Overview

The graph component is an optional subsystem of the `Embeddings` class. It stores relationships between documents as a network, where nodes represent document chunks and edges represent semantic similarity or explicit relationships.

Key capabilities include:
*   **Topic Modeling**: Automatic discovery of themes using community detection algorithms.
*   **Network Analysis**: Calculating node importance via Centrality and PageRank.
*   **Graph Queries**: Using a specialized syntax to traverse relationships and find paths.
*   **Relational Storage**: Support for storing graph structures in RDBMS (SQLite/PostgreSQL) for persistence and scalability.

**Sources:** [src/python/txtai/graph/base.py:11-15](), [src/python/txtai/embeddings/base.py:61-62]()

## Architecture and Implementation

The graph system follows a factory pattern, allowing for different backends. The default implementation uses **NetworkX**.

### Graph Component Hierarchy

```mermaid
graph TD
    subgraph "Core Interface"
        BaseGraph["Graph (base.py)"]
    end

    subgraph "Implementations"
        NX["NetworkX (networkx.py)"]
        RDBMS["RDBMS (rdbms.py)"]
    end

    subgraph "Subsystems"
        Topics["Topics (topics.py)"]
        Query["Query (query.py)"]
    end

    GraphFactory["GraphFactory (factory.py)"] --> NX
    GraphFactory --> RDBMS
    NX -- inherits --> BaseGraph
    RDBMS -- inherits --> BaseGraph
    BaseGraph -- uses --> Topics
    NX -- uses --> Query
```

**Sources:** [src/python/txtai/graph/factory.py:11-43](), [src/python/txtai/graph/networkx.py:28-30](), [src/python/txtai/graph/rdbms.py:15-17]()

### Data Flow: Natural Language to Graph Entity

This diagram illustrates how text data is transformed into graph nodes and edges during the indexing process.

```mermaid
sequenceDiagram
    participant E as Embeddings (base.py)
    participant G as NetworkX (networkx.py)
    participant T as Topics (topics.py)
    participant NX as "networkx.Graph"

    E->>G: index(search_func, ids_func, sim_func)
    Note over G: Calculate semantic edges
    G->>NX: add_nodes_from(nodes)
    G->>NX: add_edges_from(edges)
    
    E->>G: addtopics()
    G->>T: __call__(self)
    T->>G: communities(config)
    G->>NX: louvain_partitions / greedy_modularity
    T-->>G: Topic Names & Node Memberships
    G->>NX: add_node(attr='topic')
```

**Sources:** [src/python/txtai/graph/networkx.py:153-164](), [src/python/txtai/graph/topics.py:30-54](), [src/python/txtai/embeddings/base.py:151-153]()

## Backends

### NetworkX Backend
The `NetworkX` class is the primary backend. It manages an in-memory `networkx.Graph` object and provides methods for persistence via serialization.

*   **Centrality**: Uses `networkx.degree_centrality` to identify influential nodes [src/python/txtai/graph/networkx.py:105-107]().
*   **PageRank**: Uses `networkx.pagerank` weighted by edge similarity [src/python/txtai/graph/networkx.py:109-111]().
*   **Shortest Path**: Uses `networkx.shortest_path` to find connection chains [src/python/txtai/graph/networkx.py:113-115]().

### RDBMS Backend
The `RDBMS` class allows the graph to be stored in a relational database. This is useful for very large graphs that exceed memory or require standard SQL access to the network structure. It maps graph operations to SQL `INSERT`, `SELECT`, and `DELETE` statements on `nodes` and `edges` tables.

**Sources:** [src/python/txtai/graph/rdbms.py:15-120](), [test/python/testgraph.py:113-148]()

## Topic Modeling

Topic modeling in txtai is performed through community detection on the semantic graph.

1.  **Community Detection**: The system runs algorithms like Louvain, Greedy Modularity, or Label Propagation (LPA) to find clusters of highly connected nodes [src/python/txtai/graph/networkx.py:153-164]().
2.  **Scoring**: For each community, the `Topics` class uses a `Scoring` instance (typically BM25) to find the most representative terms [src/python/txtai/graph/topics.py:56-94]().
3.  **Labeling**: These terms are joined to create a topic name (e.g., "virus_cases_confirmed") [src/python/txtai/graph/topics.py:136-166]().

| Algorithm | Configuration Key | Description |
| :--- | :--- | :--- |
| **Louvain** | `algorithm: "louvain"` | Default. Fast hierarchical clustering. |
| **Greedy** | `algorithm: "greedy"` | Modularity-based community detection. |
| **LPA** | `algorithm: "lpa"` | Asynchronous Label Propagation. |

**Sources:** [src/python/txtai/graph/topics.py:41-54](), [src/python/txtai/graph/networkx.py:157-162]()

## Graph Queries

The `Query` class implements a domain-specific language for searching the graph. This allows for complex relationship traversal that vector search alone cannot perform.

### Supported Query Patterns
*   **Node Search**: Find specific nodes by ID or attribute.
*   **Path Traversal**: Find the shortest path between two nodes.
*   **Filtering**: Create subgraphs based on search results.

When `embeddings.search(..., graph=True)` is called, the system executes the query and returns a `Graph` object representing the filtered results rather than a list of dictionaries [src/python/txtai/graph/networkx.py:123-151]().

**Sources:** [src/python/txtai/graph/query.py:11-15](), [src/python/txtai/embeddings/base.py:356-404]()

## Graph-based RAG (GraphRAG)

GraphRAG combines graph traversal with Retrieval Augmented Generation. Instead of just retrieving the top-N most similar documents, GraphRAG can:
1.  Find the most relevant node via vector search.
2.  Traverse edges to find "neighboring" context that might not be semantically similar to the query but is related to the retrieved document.
3.  Pass this expanded "knowledge web" to the LLM.

```python
# Example of GraphRAG logic
# 1. Search returns a graph
graph = embeddings.search("Large Language Models", limit=50, graph=True)

# 2. Graph is used to provide context to an LLM
# (This logic is often wrapped in a RAG pipeline or Agent)
```

**Sources:** [examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb:109](), [test/python/testgraph.py:200-203]()

---

# Page: Index Operations

# Index Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/configuration.md](docs/api/configuration.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/indexing.md](docs/embeddings/indexing.md)
- [docs/embeddings/query.md](docs/embeddings/query.md)
- [docs/workflow/index.md](docs/workflow/index.md)
- [examples/24_Whats_new_in_txtai_4_0.ipynb](examples/24_Whats_new_in_txtai_4_0.ipynb)
- [examples/workflow_quickstart.py](examples/workflow_quickstart.py)
- [src/python/txtai/embeddings/__init__.py](src/python/txtai/embeddings/__init__.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/embeddings/index/configuration.py](src/python/txtai/embeddings/index/configuration.py)
- [src/python/txtai/scoring/terms.py](src/python/txtai/scoring/terms.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)

</details>



This page provides detailed technical documentation for the core index operations in the txtai Embeddings database. These operations manage the lifecycle of the embeddings index, including building, updating, searching, and transforming documents into vector representations.

For information about the overall architecture and components of the Embeddings database, see [Architecture and Components](#3.1). For details on search functionality, see [Vector Search](#3.2).

---

## Overview

The `Embeddings` class provides primary index operations that manage document data and embeddings vectors. These operations coordinate between the vector model, ANN backend, content database, and secondary indexes like graphs or sparse scoring.

| Operation | Method | Purpose | Modifies Index |
|-----------|--------|---------|----------------|
| **Index** | `index()` | Build or rebuild complete index | Yes (overwrites) [base.py:103-111]() |
| **Upsert** | `upsert()` | Add new or update existing records | Yes (incremental) [base.py:155-164]() |
| **Delete** | `delete()` | Remove records by ID | Yes (marks deleted) [base.py:203-212]() |
| **Reindex** | `reindex()` | Rebuild index with new configuration | Yes (overwrites) [base.py:260-268]() |
| **Transform** | `transform()` | Convert documents to vectors | No (read-only) [base.py:292-303]() |
| **Explain** | `explain()` | Highlight token importance for a query | No (read-only) [base.py:534-544]() |

Sources: [src/python/txtai/embeddings/base.py:103-544]()

---

## Index Operation

### Purpose and Flow

The `index()` method builds a complete embeddings index from scratch, overwriting any existing index. This is the primary operation for creating a new index or completely rebuilding an existing one.

```mermaid
graph TB
    Start["Embeddings.index(documents, reindex, checkpoint)"]
    Init["Embeddings.initindex(reindex)"]
    CreateTransform["index.Transform(self, Action, checkpoint)"]
    CreateStream["index.Stream(self, Action)"]
    
    subgraph "Document Processing"
        StreamDocs["Stream.__call__(documents)"]
        TransformVecs["Transform.__call__() - Convert to vectors"]
        TempBuffer["tempfile.NamedTemporaryFile"]
    end
    
    subgraph "Dimensionality Reduction"
        CheckPCA{"config.get('pca')?"}
        CreateReducer["index.Reducer(embeddings, pca)"]
        ApplyReducer["Reducer.__call__(embeddings)"]
    end
    
    subgraph "Index Creation"
        CreateANN["Embeddings.createann()"]
        ANNIndex["ANNFactory.create().index(embeddings)"]
    end
    
    subgraph "Secondary Indexes"
        ScoringIndex["ScoringFactory.create().index()"]
        SubIndex["index.Indexes.index()"]
        GraphIndex["GraphFactory.create().index()"]
    end
    
    Start --> Init
    Init --> CreateTransform
    Init --> CreateStream
    CreateStream --> StreamDocs
    StreamDocs --> TransformVecs
    TransformVecs --> TempBuffer
    
    TempBuffer --> CheckPCA
    CheckPCA -->|Yes| CreateReducer
    CreateReducer --> ApplyReducer
    CheckPCA -->|No| CreateANN
    ApplyReducer --> CreateANN
    
    CreateANN --> ANNIndex
    ANNIndex --> ScoringIndex
    ScoringIndex --> SubIndex
    SubIndex --> GraphIndex
```

**Diagram: Index Operation Flow**

Sources: [src/python/txtai/embeddings/base.py:103-154](), [src/python/txtai/embeddings/index/__init__.py]()

### Document Input Format

Documents can be provided in three formats via the `documents` iterable:

1.  **`(id, data, tags)`**: Default processing format. `id` is a unique record ID, `data` is the content (text/dict/object), and `tags` is an optional label [index.md:66-72]().
2.  **`(id, data)`**: Same as above without tags [index.md:74-76]().
3.  **`data`**: Single element. Unique IDs are automatically generated based on the `autoid` configuration (sequential or `uuid4`) [index.md:78-80](), [testembeddings.py:51-68]().

Sources: [docs/embeddings/index.md:66-80](), [test/python/testembeddings.py:51-68]()

### Checkpoint Support

The `checkpoint` parameter enables resumable indexing for large datasets [base.py:110](). If indexing is interrupted, restarting with the same checkpoint path allows the `Transform` class to resume from the last completed batch rather than restarting from scratch [base.py:117]().

Sources: [src/python/txtai/embeddings/base.py:103-122]()

---

## Upsert Operation

### Purpose and Flow

The `upsert()` method performs incremental updates. New documents are added, and existing documents (matched by ID) are updated. If no index exists, it falls back to a standard `index()` call [base.py:167-169]().

```mermaid
graph TB
    Start["Embeddings.upsert(documents, checkpoint)"]
    CheckCount{"Embeddings.count() > 0?"}
    FallbackIndex["Embeddings.index(documents, checkpoint)"]
    CreateTransform["index.Transform(self, Action.UPSERT)"]
    
    subgraph "Incremental Update"
        StreamDocs["index.Stream.__call__(documents)"]
        TransformVecs["index.Transform.__call__()"]
        ANNAppend["ANNFactory.create().append(embeddings)"]
        UpdateIDs["Embeddings.ids = createids(ids)"]
    end
    
    subgraph "Secondary Updates"
        ScoringUpsert["ScoringFactory.create().upsert()"]
        SubUpsert["index.Indexes.upsert()"]
        GraphUpsert["GraphFactory.create().upsert()"]
    end
    
    Start --> CheckCount
    CheckCount -->|No| FallbackIndex
    CheckCount -->|Yes| CreateTransform
    CreateTransform --> StreamDocs
    StreamDocs --> TransformVecs
    TransformVecs --> ANNAppend
    
    ANNAppend --> UpdateIDs
    UpdateIDs --> ScoringUpsert
    ScoringUpsert --> SubUpsert
    SubUpsert --> GraphUpsert
```

**Diagram: Upsert Operation Flow**

Sources: [src/python/txtai/embeddings/base.py:155-202]()

---

## Delete Operation

The `delete()` method removes records by ID. It returns the list of IDs successfully deleted [base.py:211-212]().

1.  **With Database**: It queries the `database` to resolve IDs to internal `indexid` values [base.py:220-222](). It then calls `database.delete(deletes)` [base.py:228]().
2.  **Without Database**: It searches the in-memory `self.ids` list to find indices and marks them as `None` [base.py:230-238]().
3.  **Cascade**: The deletion cascades to all components: `ann.delete(indices)`, `scoring.delete(indices)`, `indexes.delete(indices)`, and `graph.delete(indices)` [base.py:241-256]().

Sources: [src/python/txtai/embeddings/base.py:203-258]()

---

## Dimensionality Reduction (PCA)

txtai supports dimensionality reduction using Principal Component Analysis (PCA) via the `Reducer` class [base.py:17]().

- **Initialization**: If `pca` is set in configuration, a `Reducer` is initialized with the target dimensions [base.py:125-126]().
- **Application**: The `reducer` is called to transform embeddings before they are added to the ANN index [base.py:127]().
- **Persistence**: The PCA model is saved/loaded as part of the embeddings index to ensure new vectors (during `upsert` or `search`) are reduced using the same principal components [base.py:180-181]().

Sources: [src/python/txtai/embeddings/base.py:124-127](), [src/python/txtai/embeddings/base.py:180-181]()

---

## Explain Operation

The `explain()` method provides "token importance" for a query, helping visualize why a specific result was returned.

```python
def explain(self, query, texts=None, limit=10, index=None):
    """
    Highlights the most important tokens in a query for a list of results.
    """
```

- **Implementation**: It uses the `Explain` class [base.py:18]().
- **Data Flow**: It takes a query and either a list of texts or a search limit. It calculates which tokens in the query contribute most to the similarity score for each document [base.py:534-554]().
- **Output**: Returns a list of dicts containing the text and the importance scores for query tokens.

Sources: [src/python/txtai/embeddings/base.py:534-554]()

---

## Streaming and Transformation

Indexing operations rely on the `Stream` and `Transform` classes to handle data flow efficiently.

### Stream Class
The `Stream` class [base.py:17]() handles document normalization. It ensures that regardless of input format (tuple, dict, or raw text), the internal processing receives a consistent `(id, data, tags)` structure. It also handles text extraction from dictionaries based on the `columns` configuration [indexing.md:26]().

### Transform Class
The `Transform` class [base.py:17]() manages the actual conversion of data into vectors.
- It batches documents to the vector model for efficiency [indexing.md:12]().
- It manages temporary storage (via `NamedTemporaryFile`) for large vector sets before they are loaded into the ANN backend [base.py:120-122]().
- It interacts with the `database` component to store content if `content: True` is configured [indexing.md:24]().

Sources: [src/python/txtai/embeddings/base.py:117-123](), [docs/embeddings/indexing.md:8-28]()

---

## Word Vectors Scoring

When using word-vector based models (as opposed to Transformers), a separate scoring step is required to build term weights (BM25/TF-IDF) before indexing.

```python
embeddings.score(documents)
embeddings.index(documents)
```

The `score()` method builds a term weighting index via `self.scoring.index()` [base.py:101](). This is only active if `isweighted()` returns true for the current configuration [base.py:100]().

Sources: [src/python/txtai/embeddings/base.py:91-101](), [docs/embeddings/indexing.md:127-137]()

---

# Page: LLM and RAG Pipelines

# LLM and RAG Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/api/routers/llm.py](src/python/txtai/api/routers/llm.py)
- [src/python/txtai/api/routers/rag.py](src/python/txtai/api/routers/rag.py)
- [src/python/txtai/pipeline/llm/generation.py](src/python/txtai/pipeline/llm/generation.py)
- [src/python/txtai/pipeline/llm/huggingface.py](src/python/txtai/pipeline/llm/huggingface.py)
- [src/python/txtai/pipeline/llm/litellm.py](src/python/txtai/pipeline/llm/litellm.py)
- [src/python/txtai/pipeline/llm/llama.py](src/python/txtai/pipeline/llm/llama.py)
- [src/python/txtai/pipeline/llm/llm.py](src/python/txtai/pipeline/llm/llm.py)
- [src/python/txtai/pipeline/llm/rag.py](src/python/txtai/pipeline/llm/rag.py)
- [test/python/testpipeline/testllm/testllama.py](test/python/testpipeline/testllm/testllama.py)
- [test/python/testpipeline/testllm/testllm.py](test/python/testpipeline/testllm/testllm.py)

</details>



## Purpose and Scope

This document covers the Large Language Model (LLM) and Retrieval Augmented Generation (RAG) pipeline implementations in txtai. These pipelines enable text generation with language models and knowledge-grounded question answering through vector search integration.

The LLM pipeline provides a unified interface for running inference across multiple frameworks (Hugging Face Transformers, llama.cpp, and LiteLLM API services). The RAG pipeline combines embeddings-based retrieval with LLM generation to reduce hallucinations and provide verifiable citations.

- For details on the unified LLM interface and framework detection, see [LLM Pipeline](#4.1).
- For details on the retrieval-generation loop and context building, see [RAG Pipeline](#4.2).
- For details on specific backend integrations (GGUF, APIs, etc.), see [Model Backends](#4.3).
- For details on prompt templates and chat formatting, see [Prompt Engineering](#4.4).

## LLM Pipeline Architecture

The `LLM` class [src/python/txtai/pipeline/llm/llm.py:15-89]() acts as a high-level wrapper that delegates generation tasks to a specific backend via the `GenerationFactory` [src/python/txtai/pipeline/llm/factory.py](). It supports string prompts, chat message lists, and streaming outputs.

### Framework Detection and Factory Pattern

The pipeline automatically detects the appropriate inference framework based on the model path or an explicit `method` parameter.

```mermaid
graph TB
    Input["Model Path / Method String"]
    Factory["GenerationFactory.create"]
    
    subgraph "Logic: GenerationFactory.method"
        CheckGGUF["LlamaCpp.ismodel?<br/>(ends with .gguf)"]
        CheckLite["LiteLLM.ismodel?<br/>(API provider prefix)"]
        CheckCustom["Is dotted path?<br/>(Custom Class)"]
        Default["Default: 'transformers'"]
    end
    
    subgraph "Code Entities: Backends"
        HFGen["HFGeneration<br/>(Hugging Face)"]
        LlamaCpp["LlamaCpp<br/>(llama.cpp/GGUF)"]
        LiteLLM["LiteLLM<br/>(External APIs)"]
    end
    
    Input --> Factory
    Factory --> CheckGGUF
    Factory --> CheckLite
    Factory --> CheckCustom
    Factory --> Default
    
    CheckGGUF -->|"True"| LlamaCpp
    CheckLite -->|"True"| LiteLLM
    CheckCustom -->|"True"| HFGen
    Default --> HFGen
```

**Sources:** [src/python/txtai/pipeline/llm/llm.py:15-40](), [src/python/txtai/pipeline/llm/llama.py:25-38](), [src/python/txtai/pipeline/llm/litellm.py:23-48]()

## RAG Pipeline Architecture

The `RAG` pipeline [src/python/txtai/pipeline/llm/rag.py:16-176]() implements the "Retrieval Augmented Generation" pattern. It joins a similarity instance (usually an `Embeddings` database) with a generative model.

### The RAG Lifecycle

The `RAG.__call__` method [src/python/txtai/pipeline/llm/rag.py:93-145]() orchestrates the flow from query to answer:

1.  **Retrieval**: Calls `self.query()` to find the top-N matches from the `similarity` instance.
2.  **Context Assembly**: Joins the retrieved text snippets using a `separator` [src/python/txtai/pipeline/llm/rag.py:132-132]().
3.  **Generation**: Formats the question and context into a prompt using a `template` and passes it to the underlying `LLM` or `Questions` model [src/python/txtai/pipeline/llm/rag.py:142-142]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'What is txtai?'"]
        FinalAnswer["'txtai is an AI... [1]'"]
    end

    subgraph "Code Entity Space"
        RAGCall["RAG.__call__"]
        SimSearch["Embeddings.search"]
        ContextBuild["RAG.query results"]
        GenCall["LLM.__call__"]
    end

    UserQuery --> RAGCall
    RAGCall --> SimSearch
    SimSearch --> ContextBuild
    ContextBuild --> GenCall
    GenCall --> FinalAnswer
```

**Sources:** [src/python/txtai/pipeline/llm/rag.py:93-145](), [src/python/txtai/pipeline/llm/rag.py:16-61]()

## Model Backend Implementations

txtai supports diverse backends through specialized `Generation` subclasses:

| Backend Class | Implementation | Key Capability |
| :--- | :--- | :--- |
| `HFGeneration` | `transformers` | Local execution of HF Hub models; supports Vision (Qwen2VL) [src/python/txtai/pipeline/llm/huggingface.py:16-36]() |
| `LlamaCpp` | `llama-cpp-python` | High-performance CPU/GPU inference for GGUF files [src/python/txtai/pipeline/llm/llama.py:20-50]() |
| `LiteLLM` | `litellm` | Integration with 100+ LLM APIs (OpenAI, Anthropic, etc.) [src/python/txtai/pipeline/llm/litellm.py:18-91]() |

**Sources:** [src/python/txtai/pipeline/llm/huggingface.py:16-36](), [src/python/txtai/pipeline/llm/llama.py:20-50](), [src/python/txtai/pipeline/llm/litellm.py:18-91]()

## Prompt Engineering and Formatting

The `Generation` base class [src/python/txtai/pipeline/llm/generation.py:10-203]() provides unified logic for prompt construction and response cleaning.

### Input Formats and Chat Templates
The pipeline handles conversion of raw strings into chat-formatted messages if the model supports it.
- **Auto-detection**: If `defaultrole="auto"`, the pipeline checks if the model `ischat()` and wraps the string in a `user` role dictionary [src/python/txtai/pipeline/llm/generation.py:90-120]().
- **Thinking Tags**: Supports stripping `` tags via the `stripthink` parameter [src/python/txtai/pipeline/llm/generation.py:187-201]().

### Template Substitution
The `TemplateFormatter` [src/python/txtai/pipeline/llm/generation.py:53-56]() is used to inject user text into pre-defined prompt templates before sending them to the model backend.

**Sources:** [src/python/txtai/pipeline/llm/generation.py:29-68](), [src/python/txtai/pipeline/llm/generation.py:90-120](), [src/python/txtai/pipeline/llm/generation.py:187-201]()

## API Integration

LLM and RAG capabilities are exposed via dedicated FastAPI routers:
- **LLM Router**: Endpoints at `/llm` and `/batchllm` [src/python/txtai/api/routers/llm.py:16-71]().
- **RAG Router**: Endpoints at `/rag` and `/batchrag` [src/python/txtai/api/routers/rag.py:16-71]().

Both routers support standard and `StreamingResponse` outputs depending on the `stream` parameter.

**Sources:** [src/python/txtai/api/routers/llm.py:1-71](), [src/python/txtai/api/routers/rag.py:1-71]()

---

# Page: LLM Pipeline

# LLM Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.md](docs/faq.md)
- [docs/models.md](docs/models.md)
- [docs/observability.md](docs/observability.md)
- [setup.py](setup.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/generation.py](src/python/txtai/pipeline/llm/generation.py)
- [src/python/txtai/pipeline/llm/huggingface.py](src/python/txtai/pipeline/llm/huggingface.py)
- [src/python/txtai/pipeline/llm/litellm.py](src/python/txtai/pipeline/llm/litellm.py)
- [src/python/txtai/pipeline/llm/llama.py](src/python/txtai/pipeline/llm/llama.py)
- [src/python/txtai/pipeline/llm/llm.py](src/python/txtai/pipeline/llm/llm.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testllama.py](test/python/testpipeline/testllm/testllama.py)
- [test/python/testpipeline/testllm/testllm.py](test/python/testpipeline/testllm/testllm.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



## Purpose and Scope

The LLM Pipeline is a unified interface for running text generation tasks through Large Language Models. It automatically detects and routes requests to the appropriate LLM framework (Hugging Face Transformers, llama.cpp, LiteLLM, or OpenCode) based on the model path provided. This pipeline handles prompt formatting, chat templates, streaming responses, and provides a consistent API regardless of the underlying model backend via the `GenerationFactory`.

For information about using LLMs with retrieval augmented generation, see [RAG Pipeline](#4.2). For detailed backend configurations, see [Model Backends](#4.3).

Sources: [src/python/txtai/pipeline/llm/llm.py:15-23](), [src/python/txtai/pipeline/llm/factory.py:10-15]()

---

## Architecture and Framework Detection

The LLM Pipeline serves as an abstraction layer. The `LLM` class initializes a specific `Generation` implementation using the `GenerationFactory`.

### Code Entity Space to Natural Language Space

The following diagram maps the internal code entities and their relationships to the supported model frameworks.

**LLM Pipeline Class Relationships**
```mermaid
graph TD
    subgraph "txtai.pipeline.llm"
        LLM["LLM (llm.py)"]
        GenFactory["GenerationFactory (factory.py)"]
        BaseGen["Generation (generation.py)"]
    end

    subgraph "Backend Implementations"
        HFGen["HFGeneration (huggingface.py)"]
        LlamaGen["LlamaCpp (llama.py)"]
        LiteGen["LiteLLM (litellm.py)"]
        OpenGen["OpenCode (opencode.py)"]
    end

    LLM -->|"calls create()"| GenFactory
    GenFactory -->|"instantiates"| HFGen
    GenFactory -->|"instantiates"| LlamaGen
    GenFactory -->|"instantiates"| LiteGen
    GenFactory -->|"instantiates"| OpenGen
    
    HFGen --|> BaseGen
    LlamaGen --|> BaseGen
    LiteGen --|> BaseGen
    OpenGen --|> BaseGen
```
Sources: [src/python/txtai/pipeline/llm/llm.py:39-39](), [src/python/txtai/pipeline/llm/factory.py:34-71](), [src/python/txtai/pipeline/llm/generation.py:10-10]()

### Framework Detection Logic

The `GenerationFactory` inspects the model `path` and `method` to determine the backend:

| Path Pattern / Method | Backend | Implementation Class |
|--------------|---------|----------------------|
| Contains `.gguf` | llama.cpp | `LlamaCpp` |
| LiteLLM provider match | LiteLLM | `LiteLLM` |
| `http://` or `https://` | OpenCode | `OpenCode` |
| Default / Transformers | Transformers | `HFGeneration` |

Sources: [src/python/txtai/pipeline/llm/factory.py:48-65](), [src/python/txtai/pipeline/llm/llama.py:26-37](), [src/python/txtai/pipeline/llm/litellm.py:24-48](), [src/python/txtai/pipeline/llm/opencode.py:24-35]()

---

## Data Flow and Input Processing

The `Generation` base class provides a unified `__call__` interface that processes inputs before sending them to the backend-specific `execute` or `stream` methods.

**Data Flow: Input to Generation**
```mermaid
sequenceDiagram
    participant U as User/Caller
    participant L as LLM (Pipeline)
    participant G as Generation (Base)
    participant B as Backend (HF/Llama/Lite)

    U->>L: __call__(text, maxlength, stream, ...)
    L->>G: __call__(text, maxlength, stream, ...)
    G->>G: format(texts, defaultrole)
    Note over G: Wraps strings in Chat JSON if needed
    G->>B: execute/stream(formatted_texts, ...)
    B-->>G: raw_results
    G->>G: clean(prompt, result, stripthink)
    Note over G: Removes `) which are common in reasoning models like DeepSeek-R1.
*   **Standard Mode**: `stripthink` defaults to `True`. [src/python/txtai/pipeline/llm/llm.py:65-65]()
*   **Streaming Mode**: Uses `cleanstream` to buffer and discard tokens until the thinking block is closed. [src/python/txtai/pipeline/llm/generation.py:167-186]()

### Model Loading Flexibility
Models can be loaded via path or as an externally initialized tuple of `(model, tokenizer)`.
```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from txtai.pipeline import LLM

model = AutoModelForCausalLM.from_pretrained("hf-internal-testing/tiny-random-gpt2")
tokenizer = AutoTokenizer.from_pretrained("hf-internal-testing/tiny-random-gpt2")

# Pass externally loaded model
llm = LLM((model, tokenizer))
```
Sources: [docs/faq.md:63-80](), [test/python/testpipeline/testllm/testllm.py:89-102]()

---

## Configuration and Setup

The LLM pipeline requires specific optional dependencies depending on the backend used.

| Backend | Extra Dependency |
|---------|------------------|
| Transformers | `pip install txtai` (core) |
| llama.cpp | `pip install "txtai[pipeline-llm]"` |
| LiteLLM | `pip install "txtai[pipeline-llm]"` |

Sources: [setup.py:78-79](), [src/python/txtai/pipeline/llm/llama.py:42-43](), [src/python/txtai/pipeline/llm/litellm.py:71-72]()

### YAML Example
```yaml
llm:
  path: google/gemma-2b
  device_map: auto
  torch_dtype: torch.bfloat16
```
Sources: [src/python/txtai/pipeline/llm/llm.py:25-39]()

---

# Page: RAG Pipeline

# RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.md](docs/faq.md)
- [docs/models.md](docs/models.md)
- [docs/observability.md](docs/observability.md)
- [examples/52_Build_RAG_pipelines_with_txtai.ipynb](examples/52_Build_RAG_pipelines_with_txtai.ipynb)
- [examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb](examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb)
- [examples/58_Advanced_RAG_with_graph_path_traversal.ipynb](examples/58_Advanced_RAG_with_graph_path_traversal.ipynb)
- [examples/59_Whats_new_in_txtai_7_0.ipynb](examples/59_Whats_new_in_txtai_7_0.ipynb)
- [examples/63_How_RAG_with_txtai_works.ipynb](examples/63_How_RAG_with_txtai_works.ipynb)
- [src/python/txtai/api/routers/llm.py](src/python/txtai/api/routers/llm.py)
- [src/python/txtai/api/routers/rag.py](src/python/txtai/api/routers/rag.py)
- [src/python/txtai/pipeline/llm/rag.py](src/python/txtai/pipeline/llm/rag.py)

</details>



The RAG (Retrieval Augmented Generation) pipeline implements a two-stage process that combines semantic search with text generation to answer questions using retrieved context. This pipeline reduces hallucinations by grounding LLM responses in specific retrieved documents.

**Scope**: This page covers the RAG pipeline implementation, configuration, and usage patterns. For details on the underlying LLM component, see [LLM Pipeline](4.1). For embeddings database retrieval capabilities, see [Embeddings Database Deep Dive](3).

---

## Architecture Overview

The RAG pipeline orchestrates retrieval and generation stages to produce contextually grounded answers. It is implemented in the `RAG` class which inherits from the base `Pipeline` class [[src/python/txtai/pipeline/llm/rag.py:16-16]]().

```mermaid
graph TB
    subgraph "RAG Pipeline Core [txtai.pipeline.llm.rag.RAG]"
        RAGPipeline["RAG Pipeline Class"]
        
        subgraph "Input Processing"
            Query["User Query / Queue"]
            Template["Prompt Template<br/>{question} + {context}"]
        end
        
        subgraph "Retrieval Stage"
            Similarity["Similarity Instance<br/>(Embeddings or Similarity)"]
            ContextBuilder["Context Builder<br/>(top-N results)"]
        end
        
        subgraph "Generation Stage"
            PromptFormat["Prompt Formatter"]
            LLMGen["LLM Pipeline<br/>(txtai.pipeline.llm.llm.LLM)"]
        end
        
        subgraph "Output Processing"
            OutputFormatter["Output Formatter<br/>(default, flatten, reference)"]
            Result["Answer + Metadata"]
        end
    end
    
    Query --> Similarity
    Similarity --> ContextBuilder
    ContextBuilder --> PromptFormat
    Template --> PromptFormat
    PromptFormat --> LLMGen
    LLMGen --> OutputFormatter
    OutputFormatter --> Result
```

**Diagram: RAG Pipeline Architecture**

The pipeline accepts a question, retrieves relevant context through a similarity instance (typically an `Embeddings` database), formats a prompt, and generates an answer via an `LLM` pipeline [[src/python/txtai/pipeline/llm/rag.py:18-21]]().

**Sources**: [src/python/txtai/pipeline/llm/rag.py:16-145](), [docs/observability.md:69-101]()

---

## Two-Stage Process

### Retrieval Stage

The retrieval stage finds the best matching segments to use as context for the generative model.

```mermaid
graph LR
    subgraph "Retrieval Flow [RAG.query]"
        Q["Query String"] --> Search["similarity.search() or similarity.batchsearch()"]
        Search --> Results["Ranked Results"]
        Results --> Filter["Min Score / Min Tokens Filter"]
        Filter --> TopN["Top-N Context Matches"]
        TopN --> Join["Context Separator<br/>(newline/space)"]
        Join --> ContextStr["Final Context String"]
    end
```

**Diagram: Retrieval Stage Data Flow**

The `RAG` pipeline uses a `similarity` instance provided during initialization [[src/python/txtai/pipeline/llm/rag.py:64-64]](). By default, it retrieves the top 3 matches [[src/python/txtai/pipeline/llm/rag.py:79-79]]().

| Parameter | Description | Default |
|--------------|-------------|---------|
| `context` | Number of documents to retrieve | 3 [[src/python/txtai/pipeline/llm/rag.py:79-79]]() |
| `minscore` | Minimum score to include context match | 0.0 [[src/python/txtai/pipeline/llm/rag.py:73-73]]() |
| `mintokens` | Minimum tokens to include context match | 0.0 [[src/python/txtai/pipeline/llm/rag.py:76-76]]() |
| `separator` | String used to join multiple context matches | " " [[src/python/txtai/pipeline/llm/rag.py:88-88]]() |

**Sources**: [src/python/txtai/pipeline/llm/rag.py:42-92](), [examples/63_How_RAG_with_txtai_works.ipynb:109-145]()

---

### Generation Stage

The generation stage combines the question and retrieved context into a prompt and generates an answer.

```mermaid
graph TB
    subgraph "Generation Stage [RAG.answers]"
        Context["Retrieved Context"] --> TemplateEngine["Template.format()"]
        Question["User Question"] --> TemplateEngine
        
        TemplateEngine --> PromptStr["Formatted Prompt"]
        
        SystemPrompt["System Prompt"] --> LLMCall["LLM Pipeline Call"]
        PromptStr --> LLMCall
        
        LLMCall --> RawOutput["LLM Response"]
    end
```

**Diagram: Generation Stage Flow**

The generative model can be a Large Language Model (LLM), an extractive question-answering model, or a custom pipeline [[src/python/txtai/pipeline/llm/rag.py:19-20]](). The `RAG` pipeline uses the `GenerationFactory` to detect the appropriate model task [[src/python/txtai/pipeline/llm/rag.py:168-168]]().

| Parameter | Description |
|-----------|-------------|
| `template` | Prompt template; must have `{question}` and `{context}` placeholders [[src/python/txtai/pipeline/llm/rag.py:57-58]]() |
| `system` | System prompt for instruction-following models [[src/python/txtai/pipeline/llm/rag.py:59-59]]() |
| `task` | Model task (language-generation, sequence-sequence, or question-answering) [[src/python/txtai/pipeline/llm/rag.py:55-55]]() |

**Sources**: [src/python/txtai/pipeline/llm/rag.py:147-178](), [examples/63_How_RAG_with_txtai_works.ipynb:80-107]()

---

## Output Formats and Citations

The `RAG` pipeline supports different output formats to include references or flatten results.

| Format | Description |
|--------|-------------|
| `default` | Returns a list of `(name, answer)` tuples [[src/python/txtai/pipeline/llm/rag.py:56-56]]() |
| `flatten` | Returns a list of answer strings [[src/python/txtai/pipeline/llm/rag.py:56-56]]() |
| `reference` | Returns a list of `(name, answer, reference)` tuples [[src/python/txtai/pipeline/llm/rag.py:56-56]]() |

When using `output="reference"`, the pipeline tracks the source segments used to build the context, allowing for verifiable generation [[src/python/txtai/pipeline/llm/rag.py:56-56]]().

**Sources**: [src/python/txtai/pipeline/llm/rag.py:56-56](), [src/python/txtai/pipeline/llm/rag.py:145-145]()

---

## Configuration and Usage

### Python Initialization

```python
from txtai import Embeddings, RAG

# Load context source
embeddings = Embeddings()
embeddings.load(provider="huggingface-hub", container="neuml/txtai-wikipedia")

# Create RAG pipeline
rag = RAG(
    embeddings,
    path="Qwen/Qwen3-4B-Instruct-2507",
    system="You are a friendly assistant.",
    template="Question: {question} Context: {context}",
    context=5
)

# Run query
answer = rag("How do you make beer?", maxlength=2048)
```

**Sources**: [examples/63_How_RAG_with_txtai_works.ipynb:61-107](), [docs/observability.md:74-98]()

---

### API Integration

The RAG pipeline is exposed via FastAPI routers in the `txtai.api` layer.

```mermaid
graph LR
    subgraph "API Layer [txtai.api.routers.rag]"
        GET["GET /rag"] --> PipelineCall["application.get().pipeline('rag', ...)"]
        POST["POST /batchrag"] --> PipelineCall
        PipelineCall --> StreamCheck["StreamingResponse?"]
    end
```

**Diagram: API Route Mapping**

The API supports both standard and streaming responses via the `stream` parameter [[src/python/txtai/api/routers/rag.py:17-39]]().

**Sources**: [src/python/txtai/api/routers/rag.py:16-70](), [src/python/txtai/api/routers/llm.py:16-70]()

---

## Advanced RAG Patterns

### Graph-based RAG
txtai 7.0 introduced Graph RAG, which uses semantic graphs to build context through path traversal rather than simple vector search [[examples/58_Advanced_RAG_with_graph_path_traversal.ipynb:9-16]](). This allows for complex multi-hop reasoning by walking the graph between related topics [[examples/58_Advanced_RAG_with_graph_path_traversal.ipynb:98-117]]().

### LLM-driven Entity Extraction
RAG can be used to build knowledge graphs by prompting an LLM to extract entity-relationship JSON from retrieved text [[examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb:82-118]]().

**Sources**: [examples/58_Advanced_RAG_with_graph_path_traversal.ipynb:9-117](), [examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb:9-118]()

---

## Observability

RAG pipelines integrate with MLflow for automatic tracing of the retrieval and generation steps [[docs/observability.md:7-7]]().

```python
import mlflow.txtai
mlflow.txtai.autolog()

with mlflow.start_run():
    rag = RAG(embeddings, "model-path")
    rag("Tell me about the Roman Empire")
```

**Sources**: [docs/observability.md:32-33](), [docs/observability.md:74-98]()

---

# Page: Model Backends

# Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/generation.py](src/python/txtai/pipeline/llm/generation.py)
- [src/python/txtai/pipeline/llm/huggingface.py](src/python/txtai/pipeline/llm/huggingface.py)
- [src/python/txtai/pipeline/llm/litellm.py](src/python/txtai/pipeline/llm/litellm.py)
- [src/python/txtai/pipeline/llm/llama.py](src/python/txtai/pipeline/llm/llama.py)
- [src/python/txtai/pipeline/llm/llm.py](src/python/txtai/pipeline/llm/llm.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testllama.py](test/python/testpipeline/testllm/testllama.py)
- [test/python/testpipeline/testllm/testllm.py](test/python/testpipeline/testllm/testllm.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



## Purpose and Scope

This document details the model backend systems that power the Large Language Model (LLM) capabilities in txtai. Model backends define how generative models are loaded, executed, and interfaced with during inference. txtai provides a unified interface for multiple backends: Hugging Face Transformers for local execution, llama.cpp for GGUF-quantized models, LiteLLM for remote API integration, and OpenCode for server-based code generation.

The system features automatic backend detection and a bridge to the `smolagents` framework via the `PipelineModel` class.

---

## Backend Detection and Routing

The `LLM` pipeline [src/python/txtai/pipeline/llm/llm.py:15-23]() acts as a high-level wrapper that delegates generation tasks to a specific backend instance created by the `GenerationFactory` [src/python/txtai/pipeline/llm/factory.py:10-14]().

### Framework Detection Flow

The `GenerationFactory` uses a series of heuristic checks to determine the appropriate backend based on the provided model path.

```mermaid
graph TD
    subgraph "GenerationFactory.create()"
        Start["Input: path, method"]
        Explicit{"'method' provided?"}
        CheckGGUF{"LlamaCpp.ismodel(path)?"}
        CheckOpenCode{"OpenCode.ismodel(path)?"}
        CheckLiteLLM{"LiteLLM.ismodel(path)?"}
        
        Resolve["txtai.util.Resolver"]
        LlamaCpp["LlamaCpp Backend"]
        OpenCode["OpenCode Backend"]
        LiteLLM["LiteLLM Backend"]
        HFGen["HFGeneration (Default)"]
    end
    
    Start --> Explicit
    Explicit -->|Yes| Resolve
    Explicit -->|No| CheckGGUF
    
    CheckGGUF -->|Yes| LlamaCpp
    CheckGGUF -->|No| CheckOpenCode
    
    CheckOpenCode -->|Yes| OpenCode
    CheckOpenCode -->|No| CheckLiteLLM
    
    CheckLiteLLM -->|Yes| LiteLLM
    CheckLiteLLM -->|No| HFGen
```

**Detection Logic:**
1. **LlamaCpp**: Checks if the path is a string ending in `.gguf` [src/python/txtai/pipeline/llm/llama.py:26-37]().
2. **OpenCode**: Checks if the path starts with `opencode/` and is not found on the Hugging Face Hub [src/python/txtai/pipeline/llm/opencode.py:25-36]().
3. **LiteLLM**: Uses `litellm.get_llm_provider(path)` to check if the path is a known API provider (e.g., `openai/`, `ollama/`) and verifies it is not a standard model on the Hugging Face Hub [src/python/txtai/pipeline/llm/litellm.py:24-48]().
4. **Default**: If no other backend matches, it defaults to `HFGeneration` (Transformers) [src/python/txtai/pipeline/llm/huggingface.py:16-26]().

Sources: [src/python/txtai/pipeline/llm/factory.py:10-53](), [src/python/txtai/pipeline/llm/llama.py:26-37](), [src/python/txtai/pipeline/llm/litellm.py:24-66](), [src/python/txtai/pipeline/llm/opencode.py:25-55]()

---

## Unified Generation Interface

All backends inherit from the `Generation` base class [src/python/txtai/pipeline/llm/generation.py:10-13](), which provides common logic for prompt formatting, streaming, and result cleaning.

### Class Hierarchy and Data Flow

```mermaid
classDiagram
    class Generation {
        +path string
        +template string
        +__call__(text, maxlength, stream, stop)
        +format(texts, defaultrole)
        +execute(texts, maxlength, stream, stop)
        +clean(prompt, result, stripthink)
    }
    class HFGeneration {
        +llm HFLLM
        +execute()
    }
    class LlamaCpp {
        +llm llama.Llama
        +execute()
    }
    class LiteLLM {
        +execute()
    }
    class OpenCode {
        +session dict
        +execute()
    }

    Generation <|-- HFGeneration
    Generation <|-- LlamaCpp
    Generation <|-- LiteLLM
    Generation <|-- OpenCode
```

**Key Functions:**
- `__call__`: Entry point that handles input formatting, template application, and result cleaning [src/python/txtai/pipeline/llm/generation.py:29-68]().
- `format`: Wraps raw strings into chat messages (e.g., `{"role": "user", "content": text}`) if the model supports chat and the input doesn't already contain instruction tokens [src/python/txtai/pipeline/llm/generation.py:90-120]().
- `cleanthink`: Removes `` tags from model outputs, commonly used with reasoning models [src/python/txtai/pipeline/llm/generation.py:187-202]().

Sources: [src/python/txtai/pipeline/llm/generation.py:10-217]()

---

## Hugging Face Transformers Backend

The `HFGeneration` backend [src/python/txtai/pipeline/llm/huggingface.py:16-26]() uses the `HFLLM` class to wrap Hugging Face `transformers` pipelines. It automatically detects whether a model is for `text-generation` (Causal LM), `text2text-generation` (Seq2Seq), or `image-text-to-text` (Vision) [src/python/txtai/pipeline/llm/huggingface.py:174-196]().

### Vision Support
If a model is an instance of `AutoModelForImageTextToText`, `isvision()` returns `True` [src/python/txtai/pipeline/llm/huggingface.py:99-107](). This allows the pipeline to process multimodal inputs containing image paths or PIL objects [test/python/testpipeline/testllm/testllm.py:175-186]().

Sources: [src/python/txtai/pipeline/llm/huggingface.py:38-196](), [test/python/testpipeline/testllm/testllm.py:175-186]()

---

## llama.cpp (GGUF) Backend

The `LlamaCpp` backend [src/python/txtai/pipeline/llm/llama.py:20-23]() provides high-performance inference for quantized models. 

### Implementation Details
- **Model Loading**: If the path is not local, it uses `hf_hub_download` to pull the GGUF file from the Hugging Face Hub [src/python/txtai/pipeline/llm/llama.py:59-77]().
- **Context Management**: It defaults `n_ctx` to 0 (infer from model) and `n_gpu_layers` to -1 (all layers to GPU) if a GPU is available [src/python/txtai/pipeline/llm/llama.py:79-110]().
- **Execution**: Supports both raw `prompt` and structured `create_chat_completion` calls [src/python/txtai/pipeline/llm/llama.py:112-153]().

Sources: [src/python/txtai/pipeline/llm/llama.py:20-153](), [test/python/testpipeline/testllm/testllama.py:12-77]()

---

## LiteLLM and OpenCode Backends

### LiteLLM API Integration
The `LiteLLM` backend [src/python/txtai/pipeline/llm/litellm.py:18-21]() routes generation requests to external providers (OpenAI, Anthropic, Ollama, etc.). It filters out local-only parameters like `quantize` or `gpu` and passes the remaining keyword arguments to `litellm.completion` [src/python/txtai/pipeline/llm/litellm.py:74-87]().

### OpenCode Server
The `OpenCode` backend [src/python/txtai/pipeline/llm/opencode.py:19-22]() interfaces with an `opencode serve` instance. It manages a session-based connection via `httpx` [src/python/txtai/pipeline/llm/opencode.py:56-69]().
- **Data Flow**: It converts input messages into a JSON request body containing "parts" and sends it to the `/session/{id}/message` endpoint [src/python/txtai/pipeline/llm/opencode.py:71-88]().

Sources: [src/python/txtai/pipeline/llm/litellm.py:18-91](), [src/python/txtai/pipeline/llm/opencode.py:19-88]()

---

## Agent Bridge: PipelineModel

The `PipelineModel` class (located in `txtai.agent.pipeline`) serves as a bridge between txtai's `LLM` pipeline and the `smolagents` framework. It allows any txtai model backend to be used as the reasoning engine for autonomous agents.

### Implementation Logic
- **Initialization**: It wraps an existing `LLM` instance and identifies the stop sequences required by the agent [src/python/txtai/agent/pipeline.py:11-28]().
- **Execution**: When called by an agent, it passes the prompt to the underlying `LLM` backend, ensuring `stream=True` is handled if requested and that the output is formatted as a `smolagents.ChatMessage` [src/python/txtai/agent/pipeline.py:30-66]().

Sources: [src/python/txtai/agent/pipeline.py:11-66]()

---

## Dependencies and Requirements

Model backends are modular and require specific "extras" to be installed.

| Backend | Extra | Key Dependency |
| :--- | :--- | :--- |
| Transformers | `(base)` | `transformers`, `torch` |
| llama.cpp | `pipeline-llm` | `llama-cpp-python` |
| LiteLLM | `pipeline-llm` | `litellm` |
| OpenCode | `pipeline-llm` | `httpx` |
| Agent Bridge | `agent` | `smolagents` |

Sources: [setup.py:9-12](), [setup.py:78-79](), [setup.py:30]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/faq.md](docs/faq.md)
- [docs/models.md](docs/models.md)
- [docs/observability.md](docs/observability.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)

</details>



This page covers prompt engineering in txtai, including prompt templates, instruction-based embeddings, chat message formatting, and system prompts. Prompt engineering is essential for effectively using Large Language Models (LLMs) in various contexts including direct inference, RAG pipelines, workflows, and agents.

For information about the LLM pipeline itself and model backends, see [LLM Pipeline](#4.1). For RAG-specific usage, see [RAG Pipeline](#4.2).

## Prompt Formats

txtai supports two primary prompt formats: string prompts and chat messages. The choice between them depends on the model type and use case.

### String Prompts

String prompts are raw text inputs passed directly to the model. They are suitable for base models or when you need to manually control the exact formatting including special tokens.

```python
from txtai import LLM
llm = LLM("openai/gpt-oss-20b")

# Simple string prompt
llm("Answer the following question...")

# String prompt with chat template tokens
llm("""
<|im_start|>system
You are a friendly assistant.<|im_end|>
<|im_start|>user
Answer the following question...<|im_end|>
<|im_start|>assistant
""")
```

For instruction-tuned models without a system prompt, the `defaultrole` parameter must be set to indicate the role of the string input:

```python
llm("Answer this question...", defaultrole="user")
```

Sources: [docs/pipeline/llm/llm.md:13-59]()

### Chat Messages

Chat messages provide structured role-based inputs that automatically handle chat template formatting. This is the preferred format for instruction-tuned models as it abstracts away model-specific special tokens.

```python
llm([
  {"role": "system", "content": "You are a friendly assistant."},
  {"role": "user", "content": "Answer the following question..."}
])
```

Chat messages automatically apply the model's chat template, eliminating the need to manually insert special tokens like `<|im_start|>` and `<|im_end|>`.

Sources: [docs/pipeline/llm/llm.md:44-49]()

### Format Selection Diagram

This diagram maps the natural language decision process to the parameters and classes used in the code.

```mermaid
graph TB
    Input["Prompt Input"]
    
    subgraph "Format Decision (txtai.pipeline.LLM)"
        IsString{"String or<br/>Messages?"}
        IsInstructionTuned{"Instruction-tuned<br/>Model?"}
        HasSystemPrompt{"Has System<br/>Prompt?"}
    end
    
    subgraph "Processing Logic"
        StringWithTemplate["String with<br/>Manual Template"]
        StringWithRole["String with<br/>defaultrole='user'"]
        ChatMessages["Chat Messages<br/>(List of Dicts)"]
    end
    
    subgraph "Model Backend (GenerationFactory)"
        RawString["Raw String"]
        TemplatedString["Templated String<br/>(via apply_chat_template)"]
    end
    
    Input --> IsString
    IsString -->|"String"| IsInstructionTuned
    IsString -->|"List of Dicts"| ChatMessages
    
    IsInstructionTuned -->|"Yes"| HasSystemPrompt
    IsInstructionTuned -->|"No"| RawString
    
    HasSystemPrompt -->|"Yes"| StringWithTemplate
    HasSystemPrompt -->|"No"| StringWithRole
    
    StringWithTemplate --> TemplatedString
    StringWithRole --> TemplatedString
    ChatMessages --> TemplatedString
```

Sources: [docs/pipeline/llm/llm.md:32-60]()

## Template Variables

Templates in txtai use curly brace syntax `{variable}` for variable substitution. Templates are commonly used in RAG pipelines and workflow tasks to dynamically construct prompts.

### Common Template Variables

| Variable | Context | Description |
|----------|---------|-------------|
| `{question}` | RAG | User's input question |
| `{context}` | RAG | Retrieved context from embeddings |
| `{text}` | Workflow | Input text element |
| `{topic}` | Agent/Custom | User-defined variable for research or tasks |

### Template Substitution Example

```python
template = """
Answer the following question using the provided context.

Question:
{question}

Context:
{context}
"""
```

Sources: [docs/pipeline/llm/rag.md:34-42](), [docs/agent/index.md:71-79]()

## Chat Templates and Special Tokens

Instruction-tuned models often require specific chat templates with special tokens to delineate roles and conversation structure. These tokens vary by model family.

### Manual Chat Template Example

```python
# ChatML format for Qwen models
prompt = """
<|im_start|>system
You are a friendly assistant.<|im_end|>
<|im_start|>user
Answer the following question using the provided context.

Question:
{question}

Context:
{context}
<|im_start|>assistant
"""
```

Sources: [docs/pipeline/llm/rag.md:49-63]()

## Role Handling

Role handling determines how different parts of a conversation are attributed to system instructions, user queries, and assistant responses.

### Role Types

#### System Role
The system role provides high-level instructions or context that guides the model's behavior. In the `RAG` pipeline, this can be passed via the `system` parameter.

```python
from txtai import RAG
rag = RAG(
  embeddings,
  "openai/gpt-oss-20b",
  system="You are a friendly assistant",
  template="..."
)
```

#### User Role
The user role represents the input from the person interacting with the model. By default, string inputs to `LLM` or `RAG` can be treated as user messages using `defaultrole="user"`.

#### Assistant Role
The assistant role represents the model's responses.

Sources: [docs/pipeline/llm/llm.md:44-59](), [docs/pipeline/llm/rag.md:67-80]()

## RAG Templates

RAG (Retrieval Augmented Generation) templates combine user questions with retrieved context to construct grounded prompts.

### RAG Template Processing

This diagram bridges the retrieval logic to the prompt construction entities.

```mermaid
graph TB
    subgraph "Retrieval (txtai.Embeddings)"
        Question["User Question"]
        Search["search() / batchsearch()"]
        Context["Context Documents"]
    end
    
    subgraph "Prompt Construction (txtai.pipeline.RAG)"
        Template["Template String<br/>{question} {context}"]
        Format["String.format()"]
        RoleCheck{"system parameter?"}
    end
    
    subgraph "Generation (txtai.pipeline.LLM)"
        SystemParam["System Prompt"]
        BuildMsg["Build Chat Messages"]
        LLMCall["__call__(prompt)"]
    end
    
    Question --> Search
    Search --> Context
    Context --> Format
    Question --> Format
    Template --> Format
    Format --> RoleCheck
    RoleCheck -->|"Yes"| BuildMsg
    SystemParam --> BuildMsg
    BuildMsg --> LLMCall
    RoleCheck -->|"No"| LLMCall
```

Sources: [docs/pipeline/llm/rag.md:34-87](), [examples/79_RAG_is_more_than_Vector_Search.ipynb:86-98]()

## Agent Prompting

Agents in txtai utilize sophisticated prompting to manage tool execution and reasoning loops. They support advanced specifications like `agents.md` and `skill.md`.

### Agent Researcher Template
Agents often use templates to define their persona and task requirements.

```python
researcher = """
You're an expert researcher looking to write a paper on {topic}.
Search for websites, scientific papers and Wikipedia related to the topic.
Write a report with summaries and references (with hyperlinks).
Write the text as Markdown.
"""
agent(researcher.format(topic="alien life"))
```

Sources: [docs/agent/index.md:71-79](), [docs/agent/index.md:8-12]()

## Advanced Prompt Features

### stripthink Parameter
The `stripthink` parameter removes chain-of-thought reasoning text (often enclosed in `<think>` tags) from LLM outputs to provide a cleaner final response.

```python
rag("What was won?", stream=True, defaultrole="user", stripThink=True)
```

Sources: [docs/pipeline/llm/rag.md:82-86]()

### Instruction-Based Embeddings
When using instruction-tuned embedding models, prompts can be used during the encoding phase to improve retrieval performance for specific tasks. This is often handled via the `path` and `vectors` configuration in `Embeddings`.

Sources: [examples/79_RAG_is_more_than_Vector_Search.ipynb:79-81]()

## Code Entity Mapping

| Concept | Code Location | Description |
|---------|---------------|-------------|
| LLM Pipeline | `txtai.LLM` | Main LLM inference class |
| RAG Pipeline | `txtai.RAG` | Retrieval Augmented Generation orchestration |
| Agent | `txtai.Agent` | Autonomous agent framework |
| Chat Templates | `docs/pipeline/llm/llm.md` | Logic for message formatting |
| `system` parameter | `RAG.__init__` | High-level system instruction |
| `defaultrole` | `LLM.__call__` | Role assignment for string inputs |
| `stripthink` | `LLM.__call__` | Reasoning text removal |

Sources: [docs/pipeline/llm/llm.md:13-19](), [docs/pipeline/llm/rag.md:15-16](), [docs/agent/index.md:19-19]()

---

# Page: Pipeline Framework

# Pipeline Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/data/tokenizer.md](docs/pipeline/data/tokenizer.md)
- [docs/pipeline/index.md](docs/pipeline/index.md)
- [mkdocs.yml](mkdocs.yml)
- [src/python/txtai/models/models.py](src/python/txtai/models/models.py)
- [src/python/txtai/pipeline/data/tokenizer.py](src/python/txtai/pipeline/data/tokenizer.py)
- [src/python/txtai/pipeline/factory.py](src/python/txtai/pipeline/factory.py)
- [src/python/txtai/pipeline/hfmodel.py](src/python/txtai/pipeline/hfmodel.py)
- [src/python/txtai/pipeline/hfpipeline.py](src/python/txtai/pipeline/hfpipeline.py)
- [src/python/txtai/pipeline/tensors.py](src/python/txtai/pipeline/tensors.py)
- [src/python/txtai/workflow/task/factory.py](src/python/txtai/workflow/task/factory.py)

</details>



## Purpose and Scope

The Pipeline Framework provides a modular, extensible system for executing specialized AI tasks in txtai. Pipelines wrap machine learning models, data processors, and transformation logic behind a simple, uniform interface. Each pipeline implements a `__call__` method [src/python/txtai/pipeline/factory.py:73](), enabling them to be composed into complex processing chains through [Workflow System](#6) or invoked directly via the Python API or [Application and API](#8).

This document covers the architecture, instantiation, and integration of the pipeline framework. For specific pipeline implementations, see:
- Text pipelines (LLM, RAG, Translation, etc.): [Text Pipelines](#5.2)
- Audio pipelines (Transcription, TextToSpeech, etc.): [Audio Pipelines](#5.3)
- Data and Image pipelines: [Data and Image Pipelines](#5.4)
- Training pipelines: [Training Pipelines](#5.5)

For details on the base architecture, see [Pipeline Architecture](#5.1).

---

## Core Architecture

### Base Pipeline Class and Factory Pattern

All pipelines inherit from the `Pipeline` base class [src/python/txtai/pipeline/factory.py:11]() and are instantiated through the `PipelineFactory` [src/python/txtai/pipeline/factory.py:14](). This design enables dynamic pipeline creation from configuration files and consistent integration across the txtai ecosystem.

```mermaid
graph TB
    subgraph "PipelineBaseClasses"
        ["Pipeline"]
        ["Tensors"]
        ["HFPipeline"]
        ["HFModel"]
    end
    
    subgraph "FactoryAndRegistration"
        ["PipelineFactory"]
        ["Resolver"]
    end
    
    subgraph "ConcreteImplementations"
        ["LLM"]
        ["RAG"]
        ["Transcription"]
        ["Translation"]
        ["Textractor"]
        ["Summary"]
        ["Labels"]
        ["Caption"]
        ["Trainer"]
    end
    
    ["Pipeline"] --> ["Tensors"]
    ["Tensors"] --> ["HFPipeline"]
    ["Tensors"] --> ["HFModel"]
    
    ["HFPipeline"] --> ["LLM"]
    ["HFPipeline"] --> ["Translation"]
    ["HFPipeline"] --> ["Transcription"]
    
    ["HFModel"] --> ["Caption"]
    
    ["Pipeline"] --> ["RAG"]
    ["Pipeline"] --> ["Textractor"]
    ["Pipeline"] --> ["Summary"]
    ["Pipeline"] --> ["Labels"]
    ["Pipeline"] --> ["Trainer"]
    
    ["PipelineFactory"] -- "uses" --> ["Resolver"]
    ["PipelineFactory"] -- "creates" --> ["LLM"]
    ["PipelineFactory"] -- "creates" --> ["RAG"]
    ["PipelineFactory"] -- "creates" --> ["Transcription"]
    ["PipelineFactory"] -- "creates" --> ["Translation"]
    ["PipelineFactory"] -- "creates" --> ["Textractor"]
    ["PipelineFactory"] -- "creates" --> ["Summary"]
    ["PipelineFactory"] -- "creates" --> ["Labels"]
    ["PipelineFactory"] -- "creates" --> ["Caption"]
    ["PipelineFactory"] -- "creates" --> ["Trainer"]
```

**Pipeline Base Class Interface**

The `Pipeline` class defines the core interface that all pipelines must implement. The `PipelineFactory.list()` method specifically looks for classes with a `__call__` method [src/python/txtai/pipeline/factory.py:72-73]().

| Method | Purpose |
|--------|---------|
| `__call__` | Primary execution method - accepts input data and returns results [src/python/txtai/pipeline/data/tokenizer.py:97]() |
| `__init__` | Constructor for setting up pipeline parameters and loading models [src/python/txtai/pipeline/hfpipeline.py:21]() |

Sources: [src/python/txtai/pipeline/factory.py:14-78](), [src/python/txtai/pipeline/tensors.py:10-13]()

**PipelineFactory Registration**

Pipelines are registered by name (typically the lowercase class name) and instantiated dynamically via the `create` method [src/python/txtai/pipeline/factory.py:39-55]().

```mermaid
sequenceDiagram
    participant Config as "YAML Configuration"
    participant App as "Application"
    participant Factory as "PipelineFactory"
    participant Resolver as "Resolver"
    participant Instance as "Pipeline Instance"
    
    Config->>App: llm: {path: "model-name"}
    App->>Factory: create("llm", config)
    Factory->>Factory: get("llm")
    Factory->>Resolver: __call__("llm")
    Resolver-->>Factory: LLM Class
    Factory->>Instance: LLM(**config)
    Instance-->>App: Pipeline instance
```

Sources: [src/python/txtai/pipeline/factory.py:19-55](), [docs/pipeline/index.md:8-9]()

---

## Pipeline Categories and Dependencies

txtai organizes pipelines into functional categories. The framework uses a modular dependency system where only required packages are installed.

### Dependency Groups

| Category | Key Pipelines | Purpose |
|----------|---------------|---------|
| Audio | `Transcription`, `TextToSpeech`, `AudioMixer` | Audio processing, speech recognition, TTS |
| Data | `Textractor`, `Segmentation`, `Tabular`, `Tokenizer` | Document parsing, text extraction, segmentation |
| Image | `Caption`, `Objects`, `ImageHash` | Image captioning, object detection, hashing |
| LLM | `LLM`, `RAG` | Large language model inference and retrieval-augmentation |
| Text | `Labels`, `Summary`, `Translation`, `Similarity` | NLP tasks including classification and translation |
| Training | `Trainer`, `HFOnnx`, `MLOnnx` | Model fine-tuning and ONNX export |

Sources: [docs/pipeline/index.md:16-46](), [mkdocs.yml:81-112]()

---

## Available Pipelines by Category

The framework provides 25+ specialized pipelines organized by function:

### Text Processing Pipelines

```mermaid
graph LR
    subgraph "TextPipelines"
        ["LLM"]
        ["RAG"]
        ["Summary"]
        ["Translation"]
        ["Labels"]
        ["Entity"]
        ["Reranker"]
        ["Similarity"]
    end
    
    ["InputText"] --> ["LLM"]
    ["InputText"] --> ["RAG"]
    ["InputText"] --> ["Summary"]
    ["InputText"] --> ["Translation"]
    ["InputText"] --> ["Labels"]
    ["InputText"] --> ["Entity"]
    ["InputText"] --> ["Reranker"]
    ["InputText"] --> ["Similarity"]
```

Sources: [docs/pipeline/index.md:34-42](), [mkdocs.yml:99-108]()

### Audio Processing Pipelines

| Pipeline | Function |
|----------|----------|
| `Transcription` | Speech to text using models like Whisper [docs/pipeline/index.md:22]() |
| `TextToSpeech` | Text to audio using models like ESPnet [docs/pipeline/index.md:21]() |
| `TextToAudio` | Generates audio from text descriptions [docs/pipeline/index.md:20]() |
| `AudioStream` | Real-time audio processing [docs/pipeline/index.md:18]() |
| `Microphone` | Hardware microphone integration [docs/pipeline/index.md:19]() |
| `AudioMixer` | Audio mixing and effects [docs/pipeline/index.md:17]() |

Sources: [docs/pipeline/index.md:16-22](), [mkdocs.yml:81-87]()

### Data Processing Pipelines

| Pipeline | Function |
|----------|----------|
| `Textractor` | Extract text from various file formats [docs/pipeline/index.md:28]() |
| `Segmentation` | Split text into semantic or structural chunks [docs/pipeline/index.md:26]() |
| `Tabular` | Process CSV, Excel, and SQL data [docs/pipeline/index.md:27]() |
| `Tokenizer` | Tokenizes text into terms for keyword indexing [src/python/txtai/pipeline/data/tokenizer.py:13-26]() |
| `FileToHTML` | Convert documents to HTML [docs/pipeline/index.md:24]() |
| `HTMLToMarkdown` | Convert HTML content to Markdown [docs/pipeline/index.md:25]() |

Sources: [docs/pipeline/index.md:23-29](), [mkdocs.yml:88-94]()

---

## Configuration and Instantiation

### YAML Configuration

Pipelines are instantiated in configuration using the lowercase name of the pipeline class [docs/pipeline/index.md:8]().

```yaml
# config.yml
llm:
  path: google/flan-t5-base
  
rag:
  path: google/flan-t5-base
  template: "Answer {question} using {context}"

tokenizer:
  whitespace: true
```

Sources: [docs/pipeline/index.md:8-9](), [docs/pipeline/data/tokenizer.md:44-54]()

### Python API

Pipelines can be used directly in Python. The `Tokenizer` example shows the standard `__init__` and `__call__` pattern [src/python/txtai/pipeline/data/tokenizer.py:58-138]().

```python
from txtai.pipeline import Tokenizer

# Create and run pipeline
tokenizer = Tokenizer(lowercase=True)
tokens = tokenizer("Text to tokenize")
```

Sources: [docs/pipeline/data/tokenizer.md:14-38](), [src/python/txtai/pipeline/data/tokenizer.py:13-56]()

---

## HuggingFace Model Support

Many pipelines leverage Hugging Face's transformers library through wrapper classes.

### HFPipeline and HFModel

The `HFPipeline` class provides a light wrapper around the Transformers `pipeline` component, adding support for quantization [src/python/txtai/pipeline/hfpipeline.py:15-19]().

- **Quantization**: Compresses models to int8 precision for CPU performance [src/python/txtai/pipeline/hfpipeline.py:58-61]().
- **Device Management**: Automatically handles GPU device IDs and accelerator detection [src/python/txtai/models/models.py:73-114]().
- **Tokenization**: The `HFModel` class provides `tokenize` methods that handle overflowing tokens by splitting them into chunks [src/python/txtai/pipeline/hfmodel.py:55-102]().

Sources: [src/python/txtai/pipeline/hfpipeline.py:15-61](), [src/python/txtai/pipeline/hfmodel.py:9-112](), [src/python/txtai/models/models.py:22-217]()

---

## Pipeline Execution Model

### Tensors and Hardware Acceleration

Pipelines that process tensors inherit from the `Tensors` class, which currently supports PyTorch [src/python/txtai/pipeline/tensors.py:10-13]().

- **Dynamic Quantization**: Supported for CPU devices using `torch.quantization.quantize_dynamic` [src/python/txtai/pipeline/tensors.py:15-27]().
- **Accelerator Detection**: The `Models` utility detects CUDA, MPS (Apple Silicon), and XPU devices [src/python/txtai/models/models.py:150-180]().

Sources: [src/python/txtai/pipeline/tensors.py:10-53](), [src/python/txtai/models/models.py:73-136]()

### Batch Processing

Pipelines like `HFModel` use a `batchsize` parameter to incrementally process content [src/python/txtai/pipeline/hfmodel.py:37]().

---

## Summary

The Pipeline Framework provides txtai's modular execution layer:

- **Base Classes**: `Pipeline`, `Tensors`, `HFPipeline`, and `HFModel` define the core abstractions.
- **Factory Pattern**: `PipelineFactory` enables dynamic instantiation and discovery of callable pipelines [src/python/txtai/pipeline/factory.py:65-77]().
- **Model Utilities**: The `Models` class provides centralized logic for loading models, tokenizers, and managing hardware devices [src/python/txtai/models/models.py:22-235]().
- **Uniform Interface**: Every pipeline is a callable object that can be integrated into Workflows or the REST API [docs/pipeline/index.md:6-9]().

For details on specific pipeline types, see the child pages for [Text Pipelines](#5.2), [Audio Pipelines](#5.3), [Data and Image Pipelines](#5.4), and [Training Pipelines](#5.5) pipelines.

---

# Page: Pipeline Architecture

# Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/data/tokenizer.md](docs/pipeline/data/tokenizer.md)
- [docs/pipeline/index.md](docs/pipeline/index.md)
- [mkdocs.yml](mkdocs.yml)
- [src/python/txtai/models/__init__.py](src/python/txtai/models/__init__.py)
- [src/python/txtai/models/models.py](src/python/txtai/models/models.py)
- [src/python/txtai/models/onnx.py](src/python/txtai/models/onnx.py)
- [src/python/txtai/models/registry.py](src/python/txtai/models/registry.py)
- [src/python/txtai/pipeline/data/tokenizer.py](src/python/txtai/pipeline/data/tokenizer.py)
- [src/python/txtai/pipeline/factory.py](src/python/txtai/pipeline/factory.py)
- [src/python/txtai/pipeline/hfmodel.py](src/python/txtai/pipeline/hfmodel.py)
- [src/python/txtai/pipeline/hfpipeline.py](src/python/txtai/pipeline/hfpipeline.py)
- [src/python/txtai/pipeline/tensors.py](src/python/txtai/pipeline/tensors.py)
- [src/python/txtai/workflow/task/factory.py](src/python/txtai/workflow/task/factory.py)

</details>



## Purpose and Scope

This document describes the pipeline framework architecture in txtai, including the base `Pipeline` class, the factory pattern for pipeline instantiation, and how pipelines integrate with the broader system. For specific pipeline implementations (LLM, RAG, transcription, etc.), see [Text Pipelines](5.2), [Audio Pipelines](5.3), [Data and Image Pipelines](5.4), and [Training Pipelines](5.5).

---

## Core Architecture

### Base Pipeline Class

The txtai pipeline framework is built on a minimal interface requirement: all pipelines must implement a `__call__` method. This design provides maximum flexibility while maintaining a consistent execution pattern across all pipeline types.

**Natural Language to Code Entity Space: Pipeline Definition**

```mermaid
graph TB
    subgraph "Pipeline Base Class [src/python/txtai/pipeline/base.py]"
        Pipeline["class Pipeline"]
        CallMethod["def __call__(self, *args, **kwargs)"]
        Pipeline --> CallMethod
    end
    
    subgraph "Concrete Pipeline Implementations"
        LLM["class LLM [src/python/txtai/pipeline/llm/llm.py]"]
        RAG["class RAG [src/python/txtai/pipeline/llm/rag.py]"]
        Transcription["class Transcription [src/python/txtai/pipeline/audio/transcription.py]"]
        Textractor["class Textractor [src/python/txtai/pipeline/data/textractor.py]"]
        Tokenizer["class Tokenizer [src/python/txtai/pipeline/data/tokenizer.py]"]
    end
    
    Pipeline --> LLM
    Pipeline --> RAG
    Pipeline --> Transcription
    Pipeline --> Textractor
    Pipeline --> Tokenizer
    
    subgraph "Execution Contexts"
        Direct["Direct Python: pipeline(input)"]
        Workflow["Workflow Task: action: pipeline_name"]
        API["API Endpoint: /pipeline_name"]
    end
    
    CallMethod --> Direct
    CallMethod --> Workflow
    CallMethod --> API
```

The base `Pipeline` class is the foundation for all task-specific logic. It allows pipelines to wrap machine learning models, data processing logic, or any callable operation. For instance, the `Tokenizer` pipeline implements this by defining its segmentation logic within the `__call__` method [src/python/txtai/pipeline/data/tokenizer.py:97-138]().

**Sources:** [src/python/txtai/pipeline/data/tokenizer.py:13-138](), [docs/pipeline/index.md:1-6]()

---

### Pipeline Factory Pattern

The `PipelineFactory` class provides a centralized mechanism for creating pipeline instances from configuration. This factory pattern enables configuration-driven instantiation and dynamic pipeline loading.

```mermaid
graph LR
    subgraph "Pipeline Creation Flow"
        Config["Configuration Dict"]
        Factory["PipelineFactory.create()"]
        Registry["PipelineFactory.list()"]
        Instance["Pipeline Instance"]
    end
    
    subgraph "Configuration Sources"
        YAML["YAML Config"]
        PythonDict["Python Dict"]
        APIRequest["API JSON"]
    end
    
    subgraph "Factory Resolution [src/python/txtai/pipeline/factory.py]"
        Get["def get(pipeline)"]
        Resolver["class Resolver"]
        Instantiate["pipeline(**config)"]
    end
    
    YAML --> Config
    PythonDict --> Config
    APIRequest --> Config
    
    Config --> Factory
    Factory --> Get
    Get --> Resolver
    Get --> Registry
    Registry --> Instantiate
    Instantiate --> Instance
```

**Pipeline Resolution**

The factory uses a `Resolver` to locate the appropriate class [src/python/txtai/pipeline/factory.py:36](). If the pipeline name does not contain a package dot, it looks up the short name in the internal registry [src/python/txtai/pipeline/factory.py:32-33](). The `list()` method dynamically identifies all subclasses of `Pipeline` within the module that implement `__call__` [src/python/txtai/pipeline/factory.py:58-77]().

| Pipeline Class | Configuration Name | Implementation |
|----------------|-------------------|----------------|
| `LLM` | `llm` | [src/python/txtai/pipeline/llm/llm.py]() |
| `Tokenizer` | `tokenizer` | [src/python/txtai/pipeline/data/tokenizer.py]() |
| `HFOnnx` | `hfonnx` | [src/python/txtai/pipeline/train/hfonnx.py]() |

**Sources:** [src/python/txtai/pipeline/factory.py:14-78](), [docs/pipeline/index.md:8-9]()

---

## Model Backends: HFModel and HFPipeline

Many pipelines are backed by Hugging Face Transformers. txtai provides two primary base classes for these:

### HFModel

The `HFModel` class [src/python/txtai/pipeline/hfmodel.py:9-112]() is a base class for pipelines that directly manage Hugging Face models. It handles:
*   **Device Management**: Translating `gpu` flags to torch devices via `Models.deviceid` [src/python/txtai/pipeline/hfmodel.py:33-34]().
*   **Quantization**: Applying dynamic quantization to models when running on CPU [src/python/txtai/pipeline/hfmodel.py:50-51]().
*   **Tokenization**: A robust `tokenize` method that handles overflowing tokens by splitting them into chunks [src/python/txtai/pipeline/hfmodel.py:55-112]().

### HFPipeline

The `HFPipeline` class [src/python/txtai/pipeline/hfpipeline.py:15-97]() is a wrapper around the Hugging Face `transformers.pipeline` object.
*   **Argument Parsing**: It uses `inspect` to split keyword arguments between model-specific arguments and pipeline-specific arguments [src/python/txtai/pipeline/hfpipeline.py:66-86]().
*   **Length Checking**: It ensures the tokenizer's `model_max_length` is correctly set based on the model configuration [src/python/txtai/pipeline/hfpipeline.py:64]().

**Natural Language to Code Entity Space: Model Utilities**

```mermaid
graph TB
    subgraph "Model Loading [src/python/txtai/models/models.py]"
        ModelsLoad["Models.load()"]
        ModelsTok["Models.tokenizer()"]
        ModelsDev["Models.deviceid()"]
    end

    subgraph "Pipeline Wrappers"
        HFModel["class HFModel [src/python/txtai/pipeline/hfmodel.py]"]
        HFPipeline["class HFPipeline [src/python/txtai/pipeline/hfpipeline.py]"]
        OnnxModel["class OnnxModel [src/python/txtai/models/onnx.py]"]
    end

    subgraph "Transformers Integration"
        AutoModel["AutoModel"]
        HF_Pipe["transformers.pipeline"]
    end

    ModelsLoad --> AutoModel
    ModelsLoad --> OnnxModel
    HFPipeline --> HF_Pipe
    HFModel --> ModelsDev
    HFModel --> ModelsTok
```

**Sources:** [src/python/txtai/pipeline/hfmodel.py:9-112](), [src/python/txtai/pipeline/hfpipeline.py:15-97](), [src/python/txtai/models/models.py:22-232]()

---

## Integration with Workflows and API

Pipelines are the primary "actions" executed within txtai Workflows and the REST API.

### Workflow Integration
In a workflow, a task's `action` can be the name of a pipeline. The `Application` class resolves these names to the instantiated pipeline objects. The `TaskFactory` facilitates the creation of these tasks [src/python/txtai/workflow/task/factory.py:10-60]().

### API Integration
The API layer exposes pipelines as POST endpoints. When a request is made to `/workflow` or a direct pipeline endpoint, the system retrieves the pipeline from the application's internal registry and executes its `__call__` method.

### ONNX Support
For optimized inference, txtai supports ONNX models via the `OnnxModel` class [src/python/txtai/models/onnx.py:25-128](). It provides a Transformers-compatible interface, allowing ONNX models to be swapped into pipelines that expect standard PyTorch models. The `Registry` class ensures these custom models are recognized by Hugging Face's `AutoModel` logic [src/python/txtai/models/registry.py:9-38]().

**Sources:** [src/python/txtai/models/onnx.py:25-128](), [src/python/txtai/models/registry.py:9-38](), [src/python/txtai/workflow/task/factory.py:10-60](), [docs/pipeline/data/tokenizer.md:40-75]()

---

# Page: Text Pipelines

# Text Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/25_Generate_image_captions_and_detect_objects.ipynb](examples/25_Generate_image_captions_and_detect_objects.ipynb)
- [src/python/txtai/api/routers/entity.py](src/python/txtai/api/routers/entity.py)
- [src/python/txtai/pipeline/image/objects.py](src/python/txtai/pipeline/image/objects.py)
- [src/python/txtai/pipeline/text/__init__.py](src/python/txtai/pipeline/text/__init__.py)
- [src/python/txtai/pipeline/text/crossencoder.py](src/python/txtai/pipeline/text/crossencoder.py)
- [src/python/txtai/pipeline/text/entity.py](src/python/txtai/pipeline/text/entity.py)
- [src/python/txtai/pipeline/text/labels.py](src/python/txtai/pipeline/text/labels.py)
- [src/python/txtai/pipeline/text/questions.py](src/python/txtai/pipeline/text/questions.py)
- [src/python/txtai/pipeline/text/similarity.py](src/python/txtai/pipeline/text/similarity.py)
- [src/python/txtai/pipeline/text/summary.py](src/python/txtai/pipeline/text/summary.py)
- [src/python/txtai/pipeline/text/translation.py](src/python/txtai/pipeline/text/translation.py)
- [src/python/txtai/util/__init__.py](src/python/txtai/util/__init__.py)
- [src/python/txtai/util/template.py](src/python/txtai/util/template.py)
- [test/python/testdatabase/testencoder.py](test/python/testdatabase/testencoder.py)
- [test/python/testpipeline/testtext/testentity.py](test/python/testpipeline/testtext/testentity.py)
- [test/python/testpipeline/testtext/testsimilarity.py](test/python/testpipeline/testtext/testsimilarity.py)
- [test/python/testpipeline/testtext/testtranslation.py](test/python/testpipeline/testtext/testtranslation.py)
- [test/python/testpipeline/testtrain/testonnx.py](test/python/testpipeline/testtrain/testonnx.py)

</details>



## Purpose and Scope

This page covers the text processing pipelines in txtai for natural language tasks. This includes LLM (text generation), RAG (retrieval augmented generation), Summary (text summarization), Translation (language translation), Labels (classification), and specialized retrieval pipelines like Similarity, CrossEncoder, LateEncoder, Reranker, and Entity.

These pipelines provide modular NLP capabilities that integrate with embeddings databases, workflows, and agents.

Sources: [src/python/txtai/pipeline/text/__init__.py:1-14](), [src/python/txtai/pipeline/text/translation.py:20-23]()

## Text Pipeline Architecture

The text pipeline framework is built on `HFPipeline` and `HFModel` abstractions, which wrap Hugging Face Transformers but extend support to other backends like `llama.cpp` and `LiteLLM` for generative tasks.

### Natural Language to Code Entity Mapping

This diagram maps common NLP tasks to the specific Python classes and files that implement them in the txtai codebase.

| NLP Task | Code Entity (Class) | Implementation File |
| :--- | :--- | :--- |
| **Translation** | `Translation` | [src/python/txtai/pipeline/text/translation.py:20]() |
| **Classification** | `Labels` | [src/python/txtai/pipeline/text/labels.py:8]() |
| **Summarization** | `Summary` | [src/python/txtai/pipeline/text/summary.py:10]() |
| **Entity Extraction** | `Entity` | [src/python/txtai/pipeline/text/entity.py:20]() |
| **Question Answering** | `Questions` | [src/python/txtai/pipeline/text/questions.py:8]() |
| **Reranking** | `Reranker` | [src/python/txtai/pipeline/text/reranker.py:10]() |

```mermaid
graph TB
    subgraph "Text Pipeline Implementation"
        Base["Pipeline<br/>(base.py)"] --> HF["HFPipeline / HFModel<br/>(hfpipeline.py / hfmodel.py)"]
        
        HF --> Translation["Translation<br/>(translation.py)"]
        HF --> Labels["Labels<br/>(labels.py)"]
        HF --> Summary["Summary<br/>(summary.py)"]
        HF --> Entity["Entity<br/>(entity.py)"]
        HF --> Questions["Questions<br/>(questions.py)"]
        
        Labels --> Similarity["Similarity<br/>(similarity.py)"]
        HF --> CrossEncoder["CrossEncoder<br/>(crossencoder.py)"]
        HF --> LateEncoder["LateEncoder<br/>(lateencoder.py)"]
    end

    subgraph "Data Flow"
        Input["Input Text / List"] --> Call["__call__ method"]
        Call --> Batch["batch() generator"]
        Batch --> Model["Model Inference"]
        Model --> Output["Processed Results"]
    end
```

Sources: [src/python/txtai/pipeline/text/__init__.py:5-13](), [src/python/txtai/pipeline/text/translation.py:20-44](), [src/python/txtai/pipeline/text/labels.py:8-14]()

## Classification and Similarity

The classification system supports both fixed-label models and zero-shot (dynamic) classification.

### Labels Pipeline
The `Labels` class supports `zero-shot-classification` and standard `text-classification` tasks [src/python/txtai/pipeline/text/labels.py:8-14]().
- **Dynamic Mode**: Uses a zero-shot model to classify text against arbitrary labels provided at runtime [src/python/txtai/pipeline/text/labels.py:41-43]().
- **Fixed Mode**: Uses a fine-tuned model with a static set of labels [src/python/txtai/pipeline/text/labels.py:48-49]().

### Similarity Pipeline
The `Similarity` class inherits from `Labels` [src/python/txtai/pipeline/text/similarity.py:12](). It computes scores between a query and a list of texts. It can wrap three different architectures:
1. **Bi-Encoder (Default)**: Uses the `Labels` logic where the query is treated as a candidate label [src/python/txtai/pipeline/text/similarity.py:58]().
2. **Cross-Encoder**: Uses a `CrossEncoder` instance for higher accuracy by processing (query, text) pairs together [src/python/txtai/pipeline/text/similarity.py:28]().
3. **Late-Interaction**: Uses a `LateEncoder` (e.g., ColBERT) for token-level interaction [src/python/txtai/pipeline/text/similarity.py:22]().

Sources: [src/python/txtai/pipeline/text/labels.py:19-57](), [src/python/txtai/pipeline/text/similarity.py:17-56]()

## Translation Pipeline

The `Translation` pipeline provides automated language detection and translation using `Seq2Seq` models [src/python/txtai/pipeline/text/translation.py:20-44]().

### Implementation Logic
1. **Language Detection**: If the source language isn't provided, it uses a `StaticVectors` model (default: `neuml/language-id-quantized`) to detect the language of each input string [src/python/txtai/pipeline/text/translation.py:128-160]().
2. **Model Selection**: It performs a `lookup` to find the best model for a source-target pair, preferring specific `Helsinki-NLP` models or falling back to multi-lingual models like `m2m100` [src/python/txtai/pipeline/text/translation.py:180-210]().
3. **Chunking**: For long texts exceeding model limits, the pipeline automatically splits text, translates chunks, and re-assembles them [src/python/txtai/pipeline/text/translation.py:203-220]().

Sources: [src/python/txtai/pipeline/text/translation.py:73-104](), [src/python/txtai/pipeline/text/translation.py:162-201]()

## Entity Extraction

The `Entity` pipeline extracts named entities using either standard Transformer token classification or the `GLiNER` (Generalist Model for Information Extraction) architecture [src/python/txtai/pipeline/text/entity.py:20-37]().

### GLiNER Integration
If the model path contains a `gliner_config.json`, the pipeline initializes as a `GLiNER` model [src/python/txtai/pipeline/text/entity.py:76-95](). This allows for zero-shot entity extraction where labels can be defined at query time rather than being restricted to the model's training set [src/python/txtai/pipeline/text/entity.py:111-123]().

Sources: [src/python/txtai/pipeline/text/entity.py:39-74](), [src/python/txtai/pipeline/text/entity.py:97-126]()

## Summarization and Question Answering

### Summary Pipeline
Uses `summarization` models to condense text. It includes a `clean` method to normalize whitespace and punctuation in the generated output [src/python/txtai/pipeline/text/summary.py:59-73](). It can enforce `min_length` and `max_length` constraints [src/python/txtai/pipeline/text/summary.py:75-98]().

### Questions Pipeline
Implements extractive question-answering. It iterates through (question, context) pairs and returns the best answer string if the model confidence score exceeds a 0.05 threshold [src/python/txtai/pipeline/text/questions.py:16-48]().

Sources: [src/python/txtai/pipeline/text/summary.py:18-57](), [src/python/txtai/pipeline/text/questions.py:8-14]()

## Reranking and Interaction

### Reranker Pipeline
The `Reranker` pipeline is used to re-score and re-order search results. It typically uses a `CrossEncoder` or `LateEncoder` to provide more granular similarity scores than an initial vector search.

### CrossEncoder vs LateEncoder
| Pipeline | Logic | Class |
| :--- | :--- | :--- |
| **CrossEncoder** | Processes `(query, text_pair)` through a classifier. Slower but most accurate [src/python/txtai/pipeline/text/crossencoder.py:40](). | `CrossEncoder` |
| **LateEncoder** | Encodes tokens into embeddings and performs MaxSim (late interaction). Faster than Cross-Encoders [src/python/txtai/pipeline/text/lateencoder.py:8](). | `LateEncoder` |

Sources: [src/python/txtai/pipeline/text/crossencoder.py:10-16](), [src/python/txtai/pipeline/text/similarity.py:5-9]()

## LLM and RAG Pipelines

The `LLM` and `RAG` pipelines are high-level orchestrators for generative AI.

### RAG Data Flow
The `RAG` pipeline (often referred to as `Extractor` in older documentation) follows a specific sequence:
1. **Retrieve**: Uses an `Embeddings` instance to find relevant documents.
2. **Context Build**: Combines the retrieved text into a prompt context.
3. **Generate**: Passes the context and question to an `LLM` pipeline or an extractive `Questions` pipeline.

Sources: [src/python/txtai/pipeline/text/questions.py:8-14](), [src/python/txtai/pipeline/text/similarity.py:12-29]()

---

# Page: Audio Pipelines

# Audio Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/audio/audiomixer.md](docs/pipeline/audio/audiomixer.md)
- [docs/pipeline/audio/audiostream.md](docs/pipeline/audio/audiostream.md)
- [docs/pipeline/audio/microphone.md](docs/pipeline/audio/microphone.md)
- [docs/pipeline/audio/texttoaudio.md](docs/pipeline/audio/texttoaudio.md)
- [docs/pipeline/audio/texttospeech.md](docs/pipeline/audio/texttospeech.md)
- [examples/08_API_Gallery.ipynb](examples/08_API_Gallery.ipynb)
- [examples/09_Building_abstractive_text_summaries.ipynb](examples/09_Building_abstractive_text_summaries.ipynb)
- [examples/10_Extract_text_from_documents.ipynb](examples/10_Extract_text_from_documents.ipynb)
- [examples/11_Transcribe_audio_to_text.ipynb](examples/11_Transcribe_audio_to_text.ipynb)
- [examples/12_Translate_text_between_languages.ipynb](examples/12_Translate_text_between_languages.ipynb)
- [examples/13_Similarity_search_with_images.ipynb](examples/13_Similarity_search_with_images.ipynb)
- [examples/40_Text_to_Speech_Generation.ipynb](examples/40_Text_to_Speech_Generation.ipynb)
- [src/python/txtai/pipeline/audio/__init__.py](src/python/txtai/pipeline/audio/__init__.py)
- [src/python/txtai/pipeline/audio/audiomixer.py](src/python/txtai/pipeline/audio/audiomixer.py)
- [src/python/txtai/pipeline/audio/audiostream.py](src/python/txtai/pipeline/audio/audiostream.py)
- [src/python/txtai/pipeline/audio/microphone.py](src/python/txtai/pipeline/audio/microphone.py)
- [src/python/txtai/pipeline/audio/signal.py](src/python/txtai/pipeline/audio/signal.py)
- [src/python/txtai/pipeline/audio/texttoaudio.py](src/python/txtai/pipeline/audio/texttoaudio.py)
- [src/python/txtai/pipeline/audio/texttospeech.py](src/python/txtai/pipeline/audio/texttospeech.py)
- [src/python/txtai/pipeline/audio/transcription.py](src/python/txtai/pipeline/audio/transcription.py)
- [src/python/txtai/pipeline/base.py](src/python/txtai/pipeline/base.py)

</details>



This document covers txtai's audio and speech processing capabilities, focusing on the Transcription pipeline for converting audio to text, the TextToSpeech pipeline for converting text to speech, and specialized utilities for audio manipulation and real-time interaction.

## Overview

txtai provides a comprehensive suite of audio processing pipelines that extend the core `Pipeline` architecture. These pipelines are designed for high performance on both CPU and GPU, minimal install footprints, and Apache 2.0 compatibility.

- **Transcription**: Converts spoken audio to text using automatic speech recognition (ASR) models like Whisper.
- **TextToSpeech**: Generates high-quality speech from text using backends like ESPnet JETS, Kokoro, or SpeechT5.
- **TextToAudio**: Specialized pipeline for generating non-speech audio (e.g., sound effects) from text.
- **AudioMixer**: Utility for mixing multiple audio channels or overlaying audio tracks.
- **AudioStream**: Threaded pipeline for streaming audio segments to local output devices.
- **Microphone**: Local utility for recording speech with integrated Voice Activity Detection (VAD).

```mermaid
graph TD
    subgraph "Pipeline Framework"
        BasePipeline["Pipeline (base.py)"] --> AudioPipelines["Audio Pipelines"]
        AudioPipelines --> Transcription["Transcription"]
        AudioPipelines --> TextToSpeech["TextToSpeech"]
        AudioPipelines --> TextToAudio["TextToAudio"]
        AudioPipelines --> AudioMixer["AudioMixer"]
        AudioPipelines --> AudioStream["AudioStream"]
        AudioPipelines --> Microphone["Microphone"]
    end
    
    subgraph "Audio Processing Core"
        Signal["Signal (signal.py)"] -.-> Transcription
        Signal -.-> TextToSpeech
        Signal -.-> Microphone
        Signal -.-> AudioStream
    end
    
    subgraph "Model Backends"
        Transcription --> HF_ASR["HF ASR Pipeline"]
        TextToSpeech --> ESPnet["ESPnet (ONNX)"]
        TextToSpeech --> Kokoro["Kokoro (ONNX)"]
        TextToSpeech --> SpeechT5["SpeechT5 (Transformers)"]
    end
```

Sources:
- [src/python/txtai/pipeline/audio/__init__.py:5-11]()
- [src/python/txtai/pipeline/audio/texttospeech.py:38-41]()
- [src/python/txtai/pipeline/audio/transcription.py:20-23]()
- [src/python/txtai/pipeline/audio/microphone.py:28-32]()

## Transcription Pipeline

The `Transcription` pipeline converts audio files or raw audio data to text. It abstracts the complexity of reading audio, resampling, and model inference into a single call.

### Implementation and Data Flow

The `Transcription` class extends `HFPipeline` [src/python/txtai/pipeline/audio/transcription.py:20](). It supports processing audio in fixed-duration segments (chunks) to handle long-form audio efficiently.

```mermaid
sequenceDiagram
    participant User
    participant T as Transcription
    participant S as Signal
    participant P as HF Pipeline
    
    User->>T: __call__(audio, chunk=10, join=True)
    T->>T: read(audio)
    Note right of T: Uses soundfile (sf.read)
    
    alt join is True
        T->>T: process(speech, chunk)
        T->>S: mono() & resample()
        T->>P: pipeline(chunk_length_s=chunk)
        P-->>T: {"text": "..."}
        T->>T: clean(text)
    else join is False
        T->>T: batchprocess(speech, chunk)
        Note right of T: Returns list of dicts with raw audio
    end
    
    T-->>User: transcribed text
```

### Key Functions
- `read(audio, rate)`: Reads audio from file paths, file-like objects, or NumPy arrays [src/python/txtai/pipeline/audio/transcription.py:79-105]().
- `convert(raw, rate)`: Ensures audio is mono and resampled to the model's required `sampling_rate` [src/python/txtai/pipeline/audio/transcription.py:177-195]().
- `clean(text)`: Normalizes text by trimming whitespace and fixing capitalization [src/python/txtai/pipeline/audio/transcription.py:197-213]().

Sources:
- [src/python/txtai/pipeline/audio/transcription.py:34-64]()
- [src/python/txtai/pipeline/audio/transcription.py:107-126]()
- [src/python/txtai/pipeline/audio/transcription.py:128-157]()

## TextToSpeech Pipeline

The `TextToSpeech` pipeline generates speech from text. It is a polymorphic pipeline that selects a backend based on the provided model files.

### Backend Selection Logic
The pipeline checks for specific files in the model path to determine the backend [src/python/txtai/pipeline/audio/texttospeech.py:63-69]():
1. **ESPnet**: If `model.onnx` and `config.yaml` exist.
2. **Kokoro**: If `model.onnx` and `voices.json` exist.
3. **SpeechT5**: Default if no specific ONNX configuration is found.

### Class Structure

```mermaid
classDiagram
    class Pipeline {
        <<Base>>
    }
    class TextToSpeech {
        +pipeline SpeechPipeline
        +__call__(text, stream, speaker)
        +execute(text, speaker, encoding)
    }
    class SpeechPipeline {
        <<Base>>
        +chunk(data, size, punctids)
    }
    class ESPnet {
        +__call__(text, speaker)
    }
    class Kokoro {
        +__call__(text, speaker, speed)
    }
    class SpeechT5 {
        +__call__(text, speaker)
    }

    Pipeline <|-- TextToSpeech
    Pipeline <|-- SpeechPipeline
    SpeechPipeline <|-- ESPnet
    SpeechPipeline <|-- Kokoro
    SpeechPipeline <|-- SpeechT5
    TextToSpeech o-- SpeechPipeline
```

### Streaming and Batching
For long texts, `TextToSpeech` supports a `stream` mode [src/python/txtai/pipeline/audio/texttospeech.py:140-164](). It splits text into segments (based on punctuation) and yields audio snippets incrementally, which is ideal for integration with streaming LLM outputs.

Sources:
- [src/python/txtai/pipeline/audio/texttospeech.py:38-70]()
- [src/python/txtai/pipeline/audio/texttospeech.py:166-195]()
- [src/python/txtai/pipeline/audio/texttospeech.py:197-232]()

## Local Interaction Pipelines

txtai includes pipelines specifically designed for local machine interaction, such as voice assistants or desktop tools.

### Microphone
The `Microphone` pipeline reads input from a hardware device. It uses an ensemble of Voice Activity Detection (VAD) methods to detect when a user starts and stops speaking [src/python/txtai/pipeline/audio/microphone.py:145-164]().

- **WebRTC VAD**: Detects speech frames [src/python/txtai/pipeline/audio/microphone.py:165-189]().
- **Bandpass Filter**: Filters audio through human voice frequency ranges (default 300Hz - 3400Hz) [src/python/txtai/pipeline/audio/microphone.py:191-218]().
- **FFT Energy Analysis**: Compares energy in the voice range vs. total range [src/python/txtai/pipeline/audio/microphone.py:220-239]().

### AudioStream
`AudioStream` provides a threaded non-blocking way to play audio segments. It uses a `Queue` and a background `Thread` to play audio through the system's default output device while the main application continues processing [src/python/txtai/pipeline/audio/audiostream.py:21-51]().

Sources:
- [src/python/txtai/pipeline/audio/microphone.py:34-47]()
- [src/python/txtai/pipeline/audio/microphone.py:90-143]()
- [src/python/txtai/pipeline/audio/audiostream.py:53-71]()
- [src/python/txtai/pipeline/audio/audiostream.py:80-95]()

## Utility Pipelines

### AudioMixer
The `AudioMixer` pipeline allows for combining multiple audio sources. This is useful for overlaying background music on speech or mixing multiple sound effects [src/python/txtai/pipeline/audio/audiomixer.py:21]().

### TextToAudio
Unlike `TextToSpeech`, `TextToAudio` is used for generating environmental sounds or music from text descriptions (e.g., using models like AudioLDM) [src/python/txtai/pipeline/audio/texttoaudio.py:20]().

### Signal Processing
The `Signal` class in `signal.py` provides the underlying mathematical operations for audio manipulation used across all audio pipelines:
- **Resampling**: Uses `scipy.signal.resample` or `librosa`.
- **Mono Conversion**: Averages channels to create a single-channel waveform.
- **Normalization**: Scales audio to float32 ranges.

Sources:
- [src/python/txtai/pipeline/audio/audiomixer.py:21-30]()
- [src/python/txtai/pipeline/audio/texttoaudio.py:20-32]()
- [src/python/txtai/pipeline/audio/signal.py:1-20]() (referenced via imports in other files)

## Configuration and Deployment

Audio pipelines are typically configured in YAML for use in Workflows or the API.

```yaml
# Example configuration
texttospeech:
  path: neuml/ljspeech-jets-onnx
  rate: 22050

transcription:
  path: openai/whisper-base
  chunk: 10
```

These pipelines require the `pipeline-audio` extra:
```bash
pip install txtai[pipeline-audio]
```

Sources:
- [docs/pipeline/audio/texttospeech.md:50-64]()
- [docs/pipeline/audio/microphone.md:28-42]()
- [examples/40_Text_to_Speech_Generation.ipynb:43-49]()

---

# Page: Data and Image Pipelines

# Data and Image Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/audio/transcription.md](docs/pipeline/audio/transcription.md)
- [docs/pipeline/data/segmentation.md](docs/pipeline/data/segmentation.md)
- [docs/pipeline/data/tabular.md](docs/pipeline/data/tabular.md)
- [docs/pipeline/data/textractor.md](docs/pipeline/data/textractor.md)
- [docs/pipeline/data/tokenizer.md](docs/pipeline/data/tokenizer.md)
- [docs/pipeline/image/caption.md](docs/pipeline/image/caption.md)
- [docs/pipeline/image/objects.md](docs/pipeline/image/objects.md)
- [docs/pipeline/index.md](docs/pipeline/index.md)
- [docs/pipeline/text/entity.md](docs/pipeline/text/entity.md)
- [docs/pipeline/text/labels.md](docs/pipeline/text/labels.md)
- [docs/pipeline/text/similarity.md](docs/pipeline/text/similarity.md)
- [docs/pipeline/text/summary.md](docs/pipeline/text/summary.md)
- [docs/pipeline/text/translation.md](docs/pipeline/text/translation.md)
- [mkdocs.yml](mkdocs.yml)
- [src/python/txtai/api/routers/__init__.py](src/python/txtai/api/routers/__init__.py)
- [src/python/txtai/api/routers/agent.py](src/python/txtai/api/routers/agent.py)
- [src/python/txtai/pipeline/data/segmentation.py](src/python/txtai/pipeline/data/segmentation.py)
- [src/python/txtai/pipeline/data/tabular.py](src/python/txtai/pipeline/data/tabular.py)
- [src/python/txtai/pipeline/data/textractor.py](src/python/txtai/pipeline/data/textractor.py)
- [src/python/txtai/pipeline/data/tokenizer.py](src/python/txtai/pipeline/data/tokenizer.py)
- [src/python/txtai/pipeline/image/__init__.py](src/python/txtai/pipeline/image/__init__.py)
- [src/python/txtai/pipeline/image/caption.py](src/python/txtai/pipeline/image/caption.py)
- [src/python/txtai/pipeline/image/imagehash.py](src/python/txtai/pipeline/image/imagehash.py)
- [test/python/testapi/testapiagent.py](test/python/testapi/testapiagent.py)
- [test/python/testpipeline/testdata/testtextractor.py](test/python/testpipeline/testdata/testtextractor.py)

</details>



Data and image pipelines provide specialized processing capabilities for document extraction, text segmentation, tabular data, and image analysis. These pipelines extend txtai's core functionality to handle diverse data formats and visual content, enabling comprehensive data processing workflows [docs/pipeline/index.md:1-33]().

For text generation and language tasks, see [Text Pipelines](5.2). For audio processing, see [Audio Pipelines](5.3). For model training and export, see [Training Pipelines](5.5).

## Overview

Data and image pipelines are part of txtai's modular pipeline framework, inheriting from the base `Pipeline` class [src/python/txtai/pipeline/base.py:12-14]() and following the factory pattern for instantiation. These pipelines can be used standalone in Python, configured via YAML for use in workflows, or exposed through the API service [docs/pipeline/index.md:6-9]().

**Pipeline Architecture Context**

```mermaid
graph TB
    subgraph "Pipeline Framework"
        Base["Pipeline<br/>(base class)"]
    end
    
    subgraph "Data Pipelines"
        Segmentation["Segmentation<br/>Split text into chunks"]
        Textractor["Textractor<br/>Extract text from files"]
        Tabular["Tabular<br/>Process structured data"]
        Tokenizer["Tokenizer<br/>Keyword tokenization"]
    end
    
    subgraph "Internal Components"
        FileToHTML["FileToHTML<br/>Convert files to HTML"]
        HTMLToMD["HTMLToMarkdown<br/>Convert HTML to Markdown"]
    end
    
    subgraph "Image Pipelines"
        HFPipeline["HFPipeline<br/>(HF base)"]
        Caption["Caption<br/>Image descriptions"]
        Objects["Objects<br/>Detect objects"]
        ImageHash["ImageHash<br/>Perceptual hashing"]
    end
    
    Base --> Segmentation
    Segmentation --> Textractor
    Base --> Tabular
    Base --> Tokenizer
    Base --> HFPipeline
    
    Textractor --> FileToHTML
    Textractor --> HTMLToMD
    
    HFPipeline --> Caption
    HFPipeline --> Objects
    Base --> ImageHash
```

Sources: [src/python/txtai/pipeline/data/textractor.py:17-17](), [src/python/txtai/pipeline/data/segmentation.py:26-26](), [src/python/txtai/pipeline/data/tokenizer.py:13-13](), [src/python/txtai/pipeline/image/caption.py:16-16](), [src/python/txtai/pipeline/image/imagehash.py:11-11]()

## Data Pipelines

Data pipelines handle document processing, text extraction, and structured data manipulation. These pipelines are essential for building embeddings indexes from diverse document formats and preparing text for semantic search.

### Textractor Pipeline

The `Textractor` pipeline extracts and splits text from documents. It extends the `Segmentation` pipeline [src/python/txtai/pipeline/data/textractor.py:17-17]().

**Data Flow in Textractor**

```mermaid
graph LR
    Input["Input (Path/URL/Text)"] --> Valid["valid() Check"]
    Valid --> |URL| Download["download() to Temp"]
    Valid --> |Local/Temp| HTML["FileToHTML Pipeline"]
    HTML --> |HTML Content| MD["HTMLToMarkdown Pipeline"]
    MD --> |Markdown| Seg["Segmentation.parse()"]
    Seg --> Output["List of Chunks"]
```

Key behaviors of `Textractor`:
- **Backends**: Supports `tika` and `docling` for document conversion [src/python/txtai/pipeline/data/textractor.py:34-43]().
- **Retrieval**: Automatically downloads remote content from HTTP/HTTPS URLs [src/python/txtai/pipeline/data/textractor.py:102-119]().
- **Formatting**: Converts binary formats (PDF, Office) to HTML and then to Markdown to preserve structure like tables and headers [test/python/testpipeline/testdata/testtextractor.py:91-131]().

Sources: [src/python/txtai/pipeline/data/textractor.py:23-80](), [docs/pipeline/data/textractor.md:1-15]()

### Segmentation Pipeline

The `Segmentation` class segments text into logical units like sentences, lines, or paragraphs [src/python/txtai/pipeline/data/segmentation.py:26-29]().

| Parameter | Logic | Implementation |
|-----------|-------|----------------|
| `sentences` | Splits into sentences | Uses `nltk.sent_tokenize` [src/python/txtai/pipeline/data/segmentation.py:142-142]() |
| `lines` | Splits on newlines | `re.split(r"\n{1,}", text)` [src/python/txtai/pipeline/data/segmentation.py:144-144]() |
| `paragraphs`| Splits on double newlines | `re.split(r"\n{2,}", text)` [src/python/txtai/pipeline/data/segmentation.py:146-146]() |
| `sections` | Splits on page breaks | `re.split(r"\f", text)` or `\n{3,}` [src/python/txtai/pipeline/data/segmentation.py:148-149]() |
| `chunker` | Third-party chunking | Integrates with `chonkie` library [src/python/txtai/pipeline/data/segmentation.py:184-199]() |

Sources: [src/python/txtai/pipeline/data/segmentation.py:31-58](), [src/python/txtai/pipeline/data/segmentation.py:125-161]()

### Tabular Pipeline

The `Tabular` pipeline splits structured data (CSV, lists of dicts, or DataFrames) into rows and columns [src/python/txtai/pipeline/data/tabular.py:18-21]().

- **ID Mapping**: Uses `idcolumn` to set the row identifier [src/python/txtai/pipeline/data/tabular.py:106-107]().
- **Text Concatenation**: Joins `textcolumns` into a single string per row [src/python/txtai/pipeline/data/tabular.py:122-140]().
- **Content Storage**: Can generate a dictionary of all fields per row if `content=True` [src/python/txtai/pipeline/data/tabular.py:112-118]().

Sources: [src/python/txtai/pipeline/data/tabular.py:23-50](), [src/python/txtai/pipeline/data/tabular.py:84-120]()

### Tokenizer Pipeline

The `Tokenizer` pipeline splits text into tokens, primarily for keyword indexing [docs/pipeline/data/tokenizer.md:1-8]().

- **Standard**: Follows Unicode Standard Annex #29 for word boundaries [src/python/txtai/pipeline/data/tokenizer.py:90-92]().
- **Alphanumeric**: Backwards compatible mode for Latin alphanumeric tokens [src/python/txtai/pipeline/data/tokenizer.py:77-82]().
- **N-grams**: Supports character n-grams with padding and edge-ngram options [src/python/txtai/pipeline/data/tokenizer.py:140-174]().

Sources: [src/python/txtai/pipeline/data/tokenizer.py:13-56](), [src/python/txtai/pipeline/data/tokenizer.py:97-138]()

## Image Pipelines

Image pipelines wrap Hugging Face Transformers vision models or specialized hashing libraries to process visual data.

### Caption Pipeline

The `Caption` pipeline constructs natural language descriptions for images using `image-to-text` models [src/python/txtai/pipeline/image/caption.py:16-26]().

- **Input**: Accepts file paths, URLs, or `PIL.Image` objects [src/python/txtai/pipeline/image/caption.py:43-46]().
- **Execution**: Passes images through the underlying Hugging Face pipeline and joins generated text fragments [src/python/txtai/pipeline/image/caption.py:49-52]().

Sources: [src/python/txtai/pipeline/image/caption.py:28-56]()

### Objects Pipeline

The `Objects` pipeline detects and localizes items within images.
- **Backend**: Uses Hugging Face `object-detection` task [docs/pipeline/image/objects.md:1-10]().
- **Output**: Returns labels, confidence scores, and bounding box coordinates [docs/pipeline/image/objects.md:15-25]().

Sources: [docs/pipeline/image/objects.md:1-40](), [src/python/txtai/api/routers/__init__.py:12-12]()

### ImageHash Pipeline

The `ImageHash` pipeline generates perceptual hashes for images to enable visual similarity search [docs/pipeline/image/imagehash.md:1-10]().

- **Algorithms**: Supports `average`, `perceptual`, `difference`, `wavelet`, and `color` hashing [src/python/txtai/pipeline/image/imagehash.py:11-30]().
- **Comparison**: Hashes are designed so that visually similar images result in similar or identical hash strings [docs/pipeline/image/imagehash.md:12-18]().

Sources: [src/python/txtai/pipeline/image/imagehash.py:1-50]()

## Code Entity Mapping

The following diagram maps high-level pipeline concepts to their specific implementation classes and API routes.

```mermaid
classDiagram
    class Pipeline {
        <<Base>>
        __call__(data)
    }
    class Segmentation {
        parse(text)
        clean(text)
    }
    class Textractor {
        text(text)
        valid(path)
        download(url)
    }
    class Tabular {
        process(df)
        concat(row, columns)
    }
    class HFPipeline {
        <<Base>>
        pipeline
    }
    class Caption {
        __call__(images)
    }

    Pipeline <|-- Segmentation
    Segmentation <|-- Textractor
    Pipeline <|-- Tabular
    Pipeline <|-- HFPipeline
    HFPipeline <|-- Caption

    style Textractor fill:none,stroke-width:2px
    style Caption fill:none,stroke-width:2px
```

Sources: [src/python/txtai/pipeline/data/textractor.py:17-17](), [src/python/txtai/pipeline/data/segmentation.py:26-26](), [src/python/txtai/pipeline/data/tabular.py:18-18](), [src/python/txtai/pipeline/image/caption.py:16-16]()

### API Endpoints

The `txtai.api` layer exposes these pipelines via dedicated routers [src/python/txtai/api/routers/__init__.py:1-26]().

| Component | Router | Endpoint Example |
|-----------|--------|------------------|
| Textractor | `textractor.py` | `POST /textractor` |
| Segmentation | `segmentation.py` | `POST /segmentation` |
| Tabular | `tabular.py` | `POST /tabular` |
| Caption | `caption.py` | `POST /caption` |
| Objects | `objects.py` | `POST /objects` |

Sources: [src/python/txtai/api/routers/__init__.py:6-23](), [docs/pipeline/data/textractor.md:66-73]()

---

# Page: Training Pipelines

# Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/install.md](docs/install.md)
- [docs/pipeline/train/trainer.md](docs/pipeline/train/trainer.md)
- [examples/16_Train_a_text_labeler.ipynb](examples/16_Train_a_text_labeler.ipynb)
- [examples/17_Train_without_labels.ipynb](examples/17_Train_without_labels.ipynb)
- [examples/19_Train_a_QA_model.ipynb](examples/19_Train_a_QA_model.ipynb)
- [examples/20_Extractive_QA_to_build_structured_data.ipynb](examples/20_Extractive_QA_to_build_structured_data.ipynb)
- [examples/21_Export_and_run_other_machine_learning_models.ipynb](examples/21_Export_and_run_other_machine_learning_models.ipynb)
- [examples/22_Transform_tabular_data_with_composable_workflows.ipynb](examples/22_Transform_tabular_data_with_composable_workflows.ipynb)
- [examples/23_Tensor_workflows.ipynb](examples/23_Tensor_workflows.ipynb)
- [examples/41_Train_a_language_model_from_scratch.ipynb](examples/41_Train_a_language_model_from_scratch.ipynb)
- [src/python/txtai/data/texts.py](src/python/txtai/data/texts.py)
- [src/python/txtai/models/tokendetection.py](src/python/txtai/models/tokendetection.py)
- [src/python/txtai/pipeline/train/hftrainer.py](src/python/txtai/pipeline/train/hftrainer.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [test/python/testpipeline/testtrain/testtrainer.py](test/python/testpipeline/testtrain/testtrainer.py)

</details>



Training pipelines provide functionality for model fine-tuning, Hugging Face model export to ONNX, and scikit-learn model export to ONNX within the txtai framework. These pipelines facilitate the transition from raw data to optimized, production-ready models.

## Overview

Training pipelines consist of specialized components for model optimization and training:

```mermaid
graph TB
    subgraph "Training Pipeline Components"
        HFTrainer["HFTrainer<br/>Model Fine-tuning"]
        HFOnnx["HFOnnx<br/>Hugging Face → ONNX Export"]
        MLOnnx["MLOnnx<br/>Scikit-learn → ONNX"]
    end
    
    subgraph "Input Sources"
        HFModel["Hugging Face Model<br/>Transformers models"]
        SKLearn["Scikit-learn Model<br/>ML classifiers/regressors"]
        TrainData["Training Data<br/>List, HF Dataset, or DataFrame"]
    end
    
    subgraph "Export Targets"
        OnnxFile["ONNX File<br/>.onnx format"]
        OnnxBytes["ONNX Bytes<br/>BytesIO output"]
        TrainedModel["Trained Model<br/>(model, tokenizer) tuple"]
    end
    
    subgraph "Training Operations"
        LoRA["LoRA/PEFT<br/>Parameter-efficient"]
        QuantTrain["Quantized Training<br/>bitsandbytes"]
        FullFineTune["Full Fine-tuning<br/>Standard training"]
    end
    
    HFModel --> HFTrainer
    TrainData --> HFTrainer
    
    HFModel --> HFOnnx
    SKLearn --> MLOnnx
    
    HFOnnx --> OnnxFile
    HFOnnx --> OnnxBytes
    MLOnnx --> OnnxFile
    
    HFTrainer --> LoRA
    HFTrainer --> QuantTrain
    HFTrainer --> FullFineTune
    HFTrainer --> TrainedModel
```

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:39-42](), [src/python/txtai/pipeline/train/mlonnx.py:18-21](), [docs/pipeline/train/trainer.md:1-7]()

## HFTrainer

The `HFTrainer` class wraps the Hugging Face Transformers `Trainer` framework to provide a unified interface for fine-tuning models across various tasks.

### Architecture and Data Flow

The `HFTrainer` handles the end-to-end lifecycle of training, from data preparation to model evaluation.

```mermaid
graph TD
    subgraph "HFTrainer.__call__"
        Input["Base Model + Data"] --> Parse["parse()<br/>Merge TrainingArguments"]
        Parse --> Load["load()<br/>Config & Tokenizer"]
        Load --> Prepare["prepare()<br/>Data Collators & Processors"]
        Prepare --> Tokenize["Tokenize Data<br/>Multiprocessing support"]
        Tokenize --> ModelInit["model()<br/>Initialize Model for Task"]
        ModelInit --> PEFTInit["peft()<br/>Apply LoRA/Quantization"]
        PEFTInit --> TrainExec["Trainer.train()<br/>Run Training Loop"]
        TrainExec --> Eval["Trainer.evaluate()<br/>Run Validation"]
        Eval --> Save["Trainer.save_model()<br/>Persist Weights"]
    end

    subgraph "txtai.data Space"
        Prepare --> Labels["Labels Processor"]
        Prepare --> Questions["Questions Processor"]
        Prepare --> Sequences["Sequences Processor"]
    end

    subgraph "Hugging Face Space"
        TrainExec --> HFTrainerObj["transformers.Trainer"]
        PEFTInit --> PEFTLib["peft.get_peft_model"]
    end
```

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:45-146](), [src/python/txtai/pipeline/train/hftrainer.py:167-196]()

### Supported Training Tasks

The pipeline supports several model categories, automatically selecting the appropriate `AutoModelFor...` class and data collator.

| Task | Model Class | Purpose |
| :--- | :--- | :--- |
| `text-classification` | `AutoModelForSequenceClassification` | Labeling text sequences |
| `language-modeling` | `AutoModelForMaskedLM` | Training BERT-style models |
| `language-generation` | `AutoModelForCausalLM` | Training GPT-style models |
| `question-answering` | `AutoModelForQuestionAnswering` | Extractive QA (SQuAD style) |
| `sequence-sequence` | `AutoModelForSeq2SeqLM` | Translation or Summarization |
| `token-detection` | `AutoModelForPreTraining` | ELECTRA-style pre-training |

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:10-20](), [docs/pipeline/train/trainer.md:51-61]()

### Parameter-Efficient Fine-Tuning (PEFT)

`HFTrainer` integrates with the `peft` library to support LoRA (Low-Rank Adaptation) and quantization via `bitsandbytes`.

- **Quantization**: Enabled via the `quantize` parameter. It accepts a boolean for defaults or a `BitsAndBytesConfig` for custom settings [src/python/txtai/pipeline/train/hftrainer.py:58]().
- **LoRA**: Enabled via the `lora` parameter. It accepts a boolean or a `LoraConfig` [src/python/txtai/pipeline/train/hftrainer.py:59]().
- **Implementation**: If `PEFT` is available, `prepare_model_for_kbit_training` and `get_peft_model` are called during initialization [src/python/txtai/pipeline/train/hftrainer.py:24-32]().

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:87-89](), [docs/pipeline/train/trainer.md:62-73]()

## ONNX Export Pipelines

txtai provides two primary pipelines for exporting models to the Open Neural Network Exchange (ONNX) format for optimized inference.

### HFOnnx: Hugging Face Export

The `HFOnnx` pipeline (not shown in full but referenced) converts Transformers models to ONNX. It supports dynamic quantization to reduce model size and improve CPU performance.

### MLOnnx: Scikit-learn Export

The `MLOnnx` class uses `onnxmltools` and `skl2onnx` to convert traditional machine learning models into ONNX format.

```mermaid
graph LR
    subgraph "MLOnnx Implementation"
        InputModel["SKLearn Model"] --> Convert["convert_sklearn()<br/>StringTensorType Input"]
        Convert --> Prune["select_model_inputs_outputs()<br/>Keep 'probabilities'"]
        Prune --> Rename["Rename Output<br/>'probabilities' → 'logits'"]
        Rename --> Save["save_onnx_model()"]
    end
```

**Sources:** [src/python/txtai/pipeline/train/mlonnx.py:18-63]()

## Data Handling and Processing

Training pipelines support multiple input formats, including lists of dictionaries, Pandas DataFrames, and Hugging Face Datasets.

- **Data Processors**: Uses `txtai.data` components like `Labels`, `Questions`, and `Sequences` to format raw inputs into features [src/python/txtai/pipeline/train/hftrainer.py:34]().
- **Merging Strategies**: For language modeling, the `merge` parameter controls how text is packed:
    - `concat`: Splits text into chunks up to `maxlength`, potentially splitting records [docs/pipeline/train/trainer.md:107]().
    - `pack`: Combines records but preserves boundaries within chunks [docs/pipeline/train/trainer.md:108]().
    - `None`: Disables merging entirely [docs/pipeline/train/trainer.md:109]().

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:60](), [test/python/testpipeline/testtrain/testtrainer.py:84-135]()

## Installation and Requirements

Training pipelines require specific optional dependencies to be installed.

| Extra | Purpose | Key Packages |
| :--- | :--- | :--- |
| `pipeline-train` | General training | `accelerate`, `onnx`, `onnxruntime` |
| `pipeline` | PEFT/Quantization | `peft`, `bitsandbytes` |
| `pipeline-train` | ML ONNX Export | `onnxmltools`, `skl2onnx` |

**Sources:** [docs/install.md:93](), [src/python/txtai/pipeline/train/mlonnx.py:7-15](), [src/python/txtai/pipeline/train/hftrainer.py:23-32]()

## Implementation Detail: Tensors Base Class

`HFTrainer` inherits from `Tensors` [src/python/txtai/pipeline/train/hftrainer.py:39](), which provides utility functions for tensor manipulation and device management (CPU/GPU) during the training process.

**Sources:** [src/python/txtai/pipeline/train/hftrainer.py:160]()

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



The Workflow System provides a generator-based, streaming architecture for orchestrating batch data processing tasks. Workflows chain together callable actions (such as pipelines) to transform data efficiently, processing large volumes in configurable batches with support for sequential, multi-threaded, or multi-process execution.

For information about individual pipeline components used within workflows, see [Pipeline Framework](#5). For autonomous task orchestration with planning capabilities, see [Agent System](#7).

---

## Overview

The Workflow System enables deterministic data processing pipelines through a task-oriented architecture. Workflows are callable objects that accept an iterable of input elements and yield transformed output elements through a generator pattern.

Key characteristics:

| Feature | Description |
|---------|-------------|
| **Streaming execution** | Generator-based processing handles datasets larger than memory |
| **Batch processing** | Configurable batch sizes optimize throughput |
| **Concurrency support** | Thread-based (I/O-bound) and process-based (CPU-bound) execution |
| **Task composition** | Chain multiple actions with flexible merge strategies |
| **Scheduling** | Cron-based execution for periodic workflows |
| **YAML configuration** | Define workflows declaratively |

Sources: [src/python/txtai/workflow/base.py:25-77](), [src/python/txtai/workflow/task/base.py:16-33]()

---

## Workflow Engine Architecture

The Workflow Engine manages the lifecycle of data transformation. It coordinates how data is sliced into batches, how tasks are initialized, and how concurrent execution is handled via the `Execute` manager.

For details, see [Workflow Engine](#6.1).

### Engine Components and Code Entities

```mermaid
graph TB
    subgraph "Workflow Engine [base.py]"
        WF["Workflow Class"]
        WF_Init["__init__(tasks, batch, workers)"]
        WF_Call["__call__(elements)"]
        WF_Process["process(batch, executor)"]
        WF_Chunk["chunk(elements)"]
        
        WF --> WF_Init
        WF --> WF_Call
        WF_Call --> WF_Chunk
        WF_Call --> WF_Process
    end
    
    subgraph "Concurrency Manager [execute.py]"
        EX["Execute Class"]
        EX_Run["run(method, function, args)"]
        TP["ThreadPool"]
        PP["Pool (multiprocessing)"]
        
        EX --> EX_Run
        EX_Run --> TP
        EX_Run --> PP
    end
    
    subgraph "Task Entities [task/base.py]"
        T["Task Class"]
        T_Call["__call__(elements, executor)"]
        T_Exec["execute(elements, executor)"]
        
        T --> T_Call
        T_Call --> T_Exec
    end
    
    WF_Process --> T_Call
    T_Exec -- "if concurrency set" --> EX_Run
```

**Workflow Engine: Generator-based streaming with batch processing and concurrent execution**

The `Workflow` class [src/python/txtai/workflow/base.py:25-77]() orchestrates task execution. It uses a `chunk` method [src/python/txtai/workflow/base.py:125-154]() to handle both fixed-size collections and dynamically-generated iterators. Concurrent execution is delegated to the `Execute` class [src/python/txtai/workflow/base.py:64-64](), which provides thread-based and process-based pools [src/python/txtai/workflow/execute.py:10-39]().

Sources: [src/python/txtai/workflow/base.py:25-185](), [src/python/txtai/workflow/execute.py:1-100]()

---

## Task System

The Task System defines the individual units of work within a workflow. Each task wraps one or more actions and provides logic for filtering, unpacking data from tuples, and merging results from multiple actions.

For details, see [Task Types](#6.2).

### Task Hierarchy and Code Entities

```mermaid
graph LR
    subgraph "Base Logic [task/base.py]"
        BT["Task"]
    end

    subgraph "Content & Files"
        FT["FileTask [file.py]"]
        IT["ImageTask [image.py]"]
        RT["RetrieveTask [retrieve.py]"]
        UT["UrlTask [url.py]"]
    end

    subgraph "Logic & Templates"
        TT["TemplateTask [template.py]"]
        RAGT["RagTask [template.py]"]
        WT["WorkflowTask [workflow.py]"]
    end

    subgraph "Integration"
        ST["ServiceTask [service.py]"]
        ET["ExportTask [export.py]"]
    end

    BT --> FT
    BT --> UT
    BT --> TT
    BT --> ST
    BT --> ET
    BT --> WT
    
    FT --> IT
    UT --> RT
    TT --> RAGT
```

**Task Architecture: Specialized tasks extending the base Task class**

The `Task` base class [src/python/txtai/workflow/task/base.py:16-491]() handles the core `__call__` logic. Specialized implementations like `FileTask` [src/python/txtai/workflow/task/file.py:1-37]() and `TemplateTask` [src/python/txtai/workflow/task/template.py:11-97]() override `prepare` or `accept` to handle specific data types. `ServiceTask` [src/python/txtai/workflow/task/service.py:17-103]() enables external integration via HTTP.

Sources: [src/python/txtai/workflow/task/__init__.py:1-19](), [src/python/txtai/workflow/task/base.py:16-74]()

---

## Execution and Scheduling

Workflows support complex execution patterns, including result merging (hstack, vstack, concat) and one-to-many data expansions (e.g., segmenting a document into multiple sentences). Additionally, workflows can be scheduled for periodic execution using cron expressions.

For details, see [Execution and Scheduling](#6.3).

### Key Execution Concepts

| Concept | Implementation | Description |
|-----------|------|-------------|
| **Merge Strategies** | `hstack`, `vstack`, `concat` | Controls how outputs from multiple actions are joined [src/python/txtai/workflow/task/base.py:336-472]() |
| **One-to-Many** | `OneToMany` class | Allows a single input to expand into multiple outputs (e.g. segmentation) [src/python/txtai/workflow/task/base.py:474-491]() |
| **Scheduling** | `schedule()` method | Uses `croniter` to run workflows at specific intervals [src/python/txtai/workflow/base.py:78-113]() |
| **Concurrency** | `thread`, `process` | Managed by the `Execute` instance passed to tasks [src/python/txtai/workflow/base.py:64-73]() |

**Scheduling Implementation**:
The `schedule` method [src/python/txtai/workflow/base.py:78-113]() runs a loop that calculates the next execution time using `croniter` [src/python/txtai/workflow/base.py:97-99](), sleeps until that time, and then executes the workflow generator [src/python/txtai/workflow/base.py:104-105]().

Sources: [src/python/txtai/workflow/base.py:78-113](), [src/python/txtai/workflow/task/base.py:336-491](), [test/python/testworkflow.py:142-159]()

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/factory.py](src/python/txtai/workflow/factory.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/stream.py](src/python/txtai/workflow/task/stream.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testapp.py](test/python/testapp.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



The Workflow Engine is txtai's generator-based batch processing system that orchestrates sequences of tasks to transform data streams. It provides a unified framework for building data pipelines that can process documents, execute AI models, and chain multiple operations together with configurable batching and concurrency. The engine serves as the execution layer for complex data transformations, sitting between raw data inputs and processed outputs.

For detailed information about specific task types (FileTask, TemplateTask, ServiceTask, etc.), see [Task Types](6.2). For execution modes, result merging, and scheduling capabilities, see [Execution and Scheduling](6.3).

## Architecture Overview

The workflow engine consists of three primary components that work together to enable flexible, scalable data processing:

**Workflow Engine Component Map**

```mermaid
graph TB
    subgraph "Workflow Engine Core"
        Workflow["Workflow<br/>[src/python/txtai/workflow/base.py]"]
        Execute["Execute<br/>[src/python/txtai/workflow/execute.py]"]
        Task["Task<br/>[src/python/txtai/workflow/task/base.py]"]
    end
    
    subgraph "Data Flow"
        Input["Input Elements<br/>Iterable/Generator"]
        Batches["Chunked Batches<br/>batch size"]
        Processed["Processed Elements<br/>Generator output"]
    end
    
    subgraph "Task Processing"
        Initialize["initialize()<br/>Pre-processing hooks"]
        Actions["execute()<br/>Task actions"]
        Finalize["finalize()<br/>Post-processing hooks"]
    end
    
    subgraph "Concurrency"
        Sequential["Sequential<br/>Single-threaded"]
        ThreadPool["ThreadPool<br/>I/O-bound"]
        ProcessPool["ProcessPool<br/>CPU-bound"]
    end
    
    Input --> Workflow
    Workflow --> Batches
    Batches --> Task
    
    Task --> Initialize
    Initialize --> Actions
    Actions --> Finalize
    Finalize --> Processed
    
    Workflow --> Execute
    Execute --> Sequential
    Execute --> ThreadPool
    Execute --> ProcessPool
    
    Actions --> Execute
```

**Sources:** [src/python/txtai/workflow/base.py:1-185](), [src/python/txtai/workflow/task/base.py:1-491]()

## Workflow Class

The `Workflow` class ([src/python/txtai/workflow/base.py:25-185]()) is the core orchestrator that manages task execution. It implements a generator-based streaming model where data flows through a series of tasks in batches, yielding results incrementally rather than loading entire datasets into memory.

### Constructor and Configuration

```python
# Constructor signature from base.py:30-46
Workflow(tasks, batch=100, workers=None, name=None, stream=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tasks` | `list` | Ordered list of Task instances to execute |
| `batch` | `int` | Number of elements to process per batch (default: 100) |
| `workers` | `int` | Number of concurrent workers for Execute pool |
| `name` | `str` | Workflow identifier for logging and scheduling |
| `stream` | `callable` | Optional pre-processor for input elements |

The workflow automatically calculates the default number of workers based on the maximum number of actions across all tasks ([src/python/txtai/workflow/base.py:49]()):

```python
self.workers = max(len(task.action) for task in self.tasks) if not self.workers else self.workers
```

**Sources:** [src/python/txtai/workflow/base.py:30-50]()

### Generator-Based Execution

The workflow's `__call__` method ([src/python/txtai/workflow/base.py:51-77]()) implements a generator pattern that enables memory-efficient streaming of large datasets:

**Workflow Execution Sequence**

```mermaid
graph LR
    subgraph "Workflow Execution Flow"
        Call["__call__(elements)"]
        CreateExecutor["Create Execute<br/>context manager"]
        InitTasks["initialize()<br/>Run task.initialize()"]
        StreamProc["stream(elements)<br/>Pre-process if defined"]
        ChunkLoop["chunk(elements)<br/>Split into batches"]
        ProcessBatch["process(batch, executor)<br/>Run through tasks"]
        YieldResults["yield from results<br/>Stream output"]
        FinalizeTasks["finalize()<br/>Run task.finalize()"]
    end
    
    Call --> CreateExecutor
    CreateExecutor --> InitTasks
    InitTasks --> StreamProc
    StreamProc --> ChunkLoop
    ChunkLoop --> ProcessBatch
    ProcessBatch --> YieldResults
    YieldResults --> ChunkLoop
    ChunkLoop --> FinalizeTasks
```

The execution model ensures:
- **Memory efficiency**: Only one batch is in memory at a time ([src/python/txtai/workflow/base.py:72-73]()).
- **Early streaming**: Results yield before all input is processed ([src/python/txtai/workflow/base.py:73]()).
- **Resource cleanup**: Context manager ensures Execute pools are closed ([src/python/txtai/workflow/base.py:64]()).
- **Task lifecycle**: Initialize/finalize hooks bracket processing ([src/python/txtai/workflow/base.py:66-176]()).

**Sources:** [src/python/txtai/workflow/base.py:51-77](), [src/python/txtai/workflow/base.py:115-124](), [src/python/txtai/workflow/base.py:176-184]()

## Batch Processing

Batch processing is the fundamental mechanism by which the workflow engine manages memory and enables efficient throughput. The `chunk` method ([src/python/txtai/workflow/base.py:125-154]()) implements adaptive batching that handles both fixed-size collections and dynamic generators.

### Chunking Strategy

The workflow uses two distinct chunking strategies based on input type:

**Batching Decision Logic**

```mermaid
graph TB
    Input["Input Elements"]
    CheckType{"Has __len__<br/>and __getitem__?"}
    
    subgraph "Fixed-Size Strategy"
        Slice["Slice elements<br/>elements[x:x+batch]"]
        SliceLoop["Iterate by batch size<br/>range(0, len, batch)"]
    end
    
    subgraph "Generator Strategy"
        Accumulate["Accumulate elements<br/>in batch list"]
        CountCheck{"len(batch)<br/>== batch size?"}
        Yield["Yield batch"]
        Reset["Reset batch = []"]
    end
    
    FinalBatch["Yield final batch<br/>if not empty"]
    
    Input --> CheckType
    CheckType -->|Yes| SliceLoop
    CheckType -->|No| Accumulate
    
    SliceLoop --> Slice
    Slice --> SliceLoop
    
    Accumulate --> CountCheck
    CountCheck -->|Yes| Yield
    Yield --> Reset
    Reset --> Accumulate
    CountCheck -->|No| Accumulate
    
    SliceLoop --> FinalBatch
    Accumulate --> FinalBatch
```

**Fixed-size inputs** (lists, arrays) use slicing for efficiency ([src/python/txtai/workflow/base.py:138-140]()):
```python
if hasattr(elements, "__len__") and hasattr(elements, "__getitem__"):
    for x in range(0, len(elements), self.batch):
        yield elements[x : x + self.batch]
```

**Dynamic inputs** (generators, iterators) accumulate elements until batch size is reached ([src/python/txtai/workflow/base.py:143-154]()):
```python
batch = []
for x in elements:
    batch.append(x)
    if len(batch) == self.batch:
        yield batch
        batch = []
```

**Sources:** [src/python/txtai/workflow/base.py:125-154]()

## Task Execution Pipeline

The task execution pipeline processes each batch through a sequence of tasks, where each task's output becomes the next task's input. The `process` method ([src/python/txtai/workflow/base.py:156-174]()) implements this sequential chaining.

### Sequential Task Chaining

Each task receives:
- `elements`: The batch data (or transformed data from previous task)
- `executor`: The Execute instance for concurrent action processing

The pipeline implementation ([src/python/txtai/workflow/base.py:168-174]()):
```python
# Run elements through each task
for x, task in enumerate(self.tasks):
    logger.debug("Running Task #%d", x)
    elements = task(elements, executor)

# Yield results processed by all tasks
yield from elements
```

### Data Format Preservation

Tasks operate on standardized data tuples `(id, data, tag)` throughout the pipeline ([src/python/txtai/workflow/task/base.py:213-242]()). The Task base class automatically:
- **Unpacks** tuples to extract data for processing ([src/python/txtai/workflow/task/base.py:201-212]()).
- **Transforms** data through task actions ([src/python/txtai/workflow/task/base.py:116]()).
- **Repacks** results back into tuple format ([src/python/txtai/workflow/task/base.py:244-255]()).
- **Preserves** id and tag fields across transformations ([src/python/txtai/workflow/task/base.py:254]()).

**Sources:** [src/python/txtai/workflow/base.py:156-174](), [src/python/txtai/workflow/task/base.py:76-92](), [src/python/txtai/workflow/task/base.py:201-255]()

## Integration with Execute

The workflow integrates with the `Execute` class ([src/python/txtai/workflow/execute.py:1-100]()) to enable concurrent task action execution.

### Execute Context Management

The workflow creates an Execute instance as a context manager ([src/python/txtai/workflow/base.py:64-77]()):

```python
with Execute(self.workers) as executor:
    # Process elements in batches
    for batch in self.chunk(elements):
        yield from self.process(batch, executor)
```

This ensures thread and process pools are properly cleaned up even if exceptions occur.

### Task-Level Concurrency

Individual tasks control their concurrency model through the `concurrency` parameter ([src/python/txtai/workflow/task/base.py:30]()). When a task has multiple actions, the Execute instance parallelizes their execution:

**Concurrency Flow**

```mermaid
graph TB
    subgraph "Task Action Concurrency"
        TaskCall["Task.__call__(elements, executor)"]
        CheckExecutor{"executor<br/>available?"}
        
        subgraph "With Executor"
            ExecutorRun["Execute.run(actions, inputs, concurrency)"]
            ThreadPool["ThreadPool.starmap<br/>for 'thread'"]
            ProcessPool["Pool.starmap<br/>for 'process'"]
        end
        
        subgraph "Without Executor"
            Sequential["Sequential<br/>Task.process(action, inputs)"]
        end
        
        Merge["Task.postprocess()<br/>Merge outputs"]
    end
    
    TaskCall --> CheckExecutor
    CheckExecutor -->|Yes| ExecutorRun
    ExecutorRun --> ThreadPool
    ExecutorRun --> ProcessPool
    ExecutorRun --> Merge
    
    CheckExecutor -->|No| Sequential
    Sequential --> Merge
```

**Sources:** [src/python/txtai/workflow/base.py:64-77](), [src/python/txtai/workflow/task/base.py:257-287]()

## Usage Patterns

The workflow engine supports multiple configuration approaches, from programmatic Python to declarative YAML.

### Programmatic Construction

Direct instantiation with Python code ([test/python/testworkflow.py:81-88]()):

```python
from txtai.workflow import Workflow, Task
from txtai.pipeline import Translation

translate = Translation()
workflow = Workflow([Task(lambda x: translate(x, "es"))])

results = list(workflow(["The sky is blue", "Forest through the trees"]))
```

### YAML Configuration

Workflows can be defined in YAML and loaded through the Application/API layer ([test/python/testworkflow.py:50-74]()):

```yaml
workflow:
    index:
        tasks:
            - action: segmentation
            - action: index
    search:
        tasks:
            - search
```

**Sources:** [test/python/testworkflow.py:76-99](), [test/python/testworkflow.py:50-74](), [src/python/txtai/workflow/factory.py:9-43]()

## Memory and Performance Characteristics

| Characteristic | Implementation | Benefit |
|----------------|----------------|---------|
| **Generator-based** | `yield from` results per batch | Constant memory usage regardless of dataset size |
| **Batch processing** | Configurable `batch` size | Balance between memory and throughput |
| **Lazy evaluation** | Process-on-demand streaming | Enables infinite data streams |
| **Shared executor** | Single Execute instance per workflow | Reuse thread/process pools across batches |
| **Adaptive chunking** | Strategies for lists vs generators | Optimal performance for each input type |

**Sources:** [src/python/txtai/workflow/base.py:30-77](), [src/python/txtai/workflow/base.py:125-154]()

---

# Page: Task Types

# Task Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/cluster.md](docs/api/cluster.md)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/file.py](src/python/txtai/workflow/task/file.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [src/python/txtai/workflow/task/url.py](src/python/txtai/workflow/task/url.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



This page provides a comprehensive reference for the different task types available in txtai's workflow system. Tasks are the fundamental building blocks of workflows, encapsulating specific data processing operations that can be chained together. For information about the workflow engine architecture and execution, see [Workflow Engine](#6.1). For details on execution modes and scheduling, see [Execution and Scheduling](#6.3).

## Purpose and Scope

Task types in txtai provide specialized functionality for common workflow operations such as file processing, template rendering, HTTP requests, and more. All task types inherit from the base `Task` class and share common parameters while adding type-specific capabilities. This page covers:

- The base `Task` class architecture and parameters
- Specialized task types for different data processing needs
- Multi-action task execution and result merging strategies
- Data flow patterns including one-to-one and one-to-many transformations

## Task Type Hierarchy

```mermaid
graph TB
    Task["Task<br/>(Base Class)"]
    FileTask["FileTask<br/>(File Filtering)"]
    ImageTask["ImageTask<br/>(Image Processing)"]
    TemplateTask["TemplateTask<br/>(Template Rendering)"]
    RagTask["RagTask<br/>(RAG Preparation)"]
    ServiceTask["ServiceTask<br/>(HTTP Requests)"]
    RetrieveTask["RetrieveTask<br/>(URL Download)"]
    UrlTask["UrlTask<br/>(URL Validation)"]
    ConsoleTask["ConsoleTask<br/>(Console Output)"]
    ExportTask["ExportTask<br/>(File Export)"]
    StorageTask["StorageTask<br/>(Storage URLs)"]
    WorkflowTask["WorkflowTask<br/>(Nested Workflows)"]
    
    Task --> FileTask
    Task --> TemplateTask
    Task --> ServiceTask
    Task --> ConsoleTask
    Task --> ExportTask
    Task --> StorageTask
    Task --> WorkflowTask
    FileTask --> ImageTask
    FileTask --> UrlTask
    TemplateTask --> RagTask
    UrlTask --> RetrieveTask
    
    classDef base fill:#f9f9f9,stroke:#333
    classDef specialized fill:#f0f0f0,stroke:#666
    
    class Task base
    class FileTask,TemplateTask,UrlTask specialized
```

**Task Inheritance Structure**

Sources: [src/python/txtai/workflow/task/__init__.py:1-18](), [src/python/txtai/workflow/task/base.py:16-19]()

## Base Task Class

The `Task` class provides the foundational implementation for all workflow tasks. It wraps callable functions and manages data flow through the workflow pipeline.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `action` | callable or list | `None` | Action(s) to execute on each data element |
| `select` | str (regex) | `None` | Filter to select data elements for processing |
| `unpack` | bool | `True` | Whether to unwrap `(id, data, tag)` tuples |
| `column` | int or dict | `None` | Column index to select from tuple elements |
| `merge` | str | `"hstack"` | Merge mode for multi-action outputs: `"hstack"`, `"vstack"`, `"concat"`, or `None` |
| `initialize` | callable | `None` | Function to execute before processing |
| `finalize` | callable | `None` | Function to execute after processing |
| `concurrency` | str | `None` | Concurrency method: `"thread"` or `"process"` |
| `onetomany` | bool | `True` | Enable one-to-many transformations |

Sources: [src/python/txtai/workflow/task/base.py:21-50]()

### Core Methods

```mermaid
graph LR
    Input["Input Elements"] --> Accept["accept()<br/>Filter Check"]
    Accept --> Upack["upack()<br/>Unwrap Tuples"]
    Upack --> Prepare["prepare()<br/>Pre-process"]
    Prepare --> Execute["execute()<br/>Run Actions"]
    Execute --> Postprocess["postprocess()<br/>Merge Results"]
    Postprocess --> Pack["pack()<br/>Wrap Tuples"]
    Pack --> Output["Output Elements"]
```

**Task Processing Pipeline**

Sources: [src/python/txtai/workflow/task/base.py:76-187]()

#### Key Method Descriptions

- **`accept(element)`** - Determines if the task can handle an input element. Uses regex matching on the `select` parameter for string elements [src/python/txtai/workflow/task/base.py:188-199]()

- **`upack(element, force=False)`** - Extracts data from `(id, data, tag)` tuples when `unpack=True` [src/python/txtai/workflow/task/base.py:201-217]()

- **`prepare(element)`** - Preprocessing hook for subclasses to transform elements before action execution [src/python/txtai/workflow/task/base.py:244-255]()

- **`execute(elements, executor)`** - Executes action(s) on elements, optionally using concurrent execution [src/python/txtai/workflow/task/base.py:257-287]()

- **`pack(element, data)`** - Wraps processed data back into `(id, data, tag)` tuples when `unpack=True` [src/python/txtai/workflow/task/base.py:219-242]()

### One-to-Many Transformations

Tasks support one-to-many transformations where a single input element produces multiple output elements. This is implemented using the `OneToMany` wrapper class:

```mermaid
graph TB
    Input["Input: ['text1', 'text2']"]
    Action["Action: Segmentation<br/>(splits sentences)"]
    OneToMany["OneToMany Wrapper"]
    Output["Output: ['sent1', 'sent2', 'sent3', 'sent4']"]
    
    Input --> Action
    Action --> OneToMany
    OneToMany --> Output
```

**One-to-Many Transformation Flow**

Sources: [src/python/txtai/workflow/task/base.py:363-378](), [src/python/txtai/workflow/task/base.py:474-491]()

## Task Types

### Task (Generic Callable Wrapper)

The base `Task` class can wrap any callable function or list of functions for execution in a workflow.

**Basic Usage Example:**

```python
from txtai.workflow import Workflow, Task

# Single action task
workflow = Workflow([Task(lambda x: [y * 2 for y in x])])

# Multi-action task with merge
task = Task([lambda x: [y ** 2 for y in x], 
             lambda x: [y ** 3 for y in x]], 
            merge="hstack")
workflow = Workflow([task])
```

**Python Module Function References:**

Tasks can reference functions from Python modules in YAML configuration:

```yaml
workflow:
  run:
    tasks:
      - mymodule.myfunction
```

Sources: [test/python/testworkflow.py:76-99](), [test/python/testworkflow.py:498-517]()

### FileTask

`FileTask` processes file URLs, applying regex-based filtering to select specific file types. It handles both local file:// URLs and remote URLs.

```mermaid
graph LR
    Input["'file:///path/doc.pdf'"] --> Regex["Regex Match<br/>(select parameter)"]
    Regex --> Accept{Matches?}
    Accept -->|Yes| Process["Process File"]
    Accept -->|No| Skip["Skip (Pass Through)"]
    Process --> Action["Execute Action"]
    Action --> Output["Processed Result"]
    Skip --> Output
```

**FileTask Filtering Logic**

**Key Features:**
- Regex-based file type filtering via `select` parameter
- Automatic file URL handling (removes `file://` prefix) [src/python/txtai/workflow/task/file.py:17-28]()
- Only accepts file paths that exist on disk [src/python/txtai/workflow/task/file.py:24-24]()
- Passes non-matching elements through unchanged

**Example:**

```python
# Process only PDF files
from txtai.workflow import Workflow, FileTask
from txtai.pipeline import Textractor

textractor = Textractor()
workflow = Workflow([
    FileTask(textractor, select=r"\.pdf$")
])
```

Sources: [test/python/testworkflow.py:101-141](), [src/python/txtai/workflow/task/file.py:11-28]()

### TemplateTask

`TemplateTask` generates text from templates, primarily used for creating LLM prompts. It supports variable substitution using Python string formatting.

```mermaid
graph TB
    Input["Input Element"]
    Check{Element Type?}
    Dict["dict:<br/>Named Parameters"]
    Tuple["tuple:<br/>arg0...argN"]
    String["string:<br/>{text} parameter"]
    Rules["Check Rules"]
    Template["Format Template"]
    Output["Formatted Text"]
    
    Input --> Check
    Check --> Dict
    Check --> Tuple
    Check --> String
    Dict --> Rules
    Tuple --> Rules
    String --> Rules
    Rules --> Template
    Template --> Output
```

**TemplateTask Processing Flow**

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `template` | str | `None` | Template string with `{variable}` placeholders |
| `rules` | dict | `{}` | Parameter rules for conditional processing |
| `strict` | bool | `True` | Requires all input parameters to be consumed |

**Input Formats:**

1. **Dictionary inputs**: Variables passed as named parameters [src/python/txtai/workflow/task/template.py:46-47]()
   ```python
   {"text": "prompt", "param": "value"}
   # Template: "This is {text} with {param}"
   ```

2. **Tuple inputs**: Variables named `arg0`, `arg1`, etc. [src/python/txtai/workflow/task/template.py:50-51]()
   ```python
   ("prompt", "value")
   # Template: "This is {arg0} with {arg1}"
   ```

3. **String inputs**: Treated as `{text}` parameter [src/python/txtai/workflow/task/template.py:54]()
   ```python
   "prompt"
   # Template: "This is {text}"
   ```

**Example:**

```python
from txtai.workflow import Workflow, TemplateTask

workflow = Workflow([
    TemplateTask(template="Translate to Spanish: {text}")
])

results = list(workflow(["Hello world"]))
# Output: ["Translate to Spanish: Hello world"]
```

Sources: [src/python/txtai/workflow/task/template.py:11-97](), [test/python/testworkflow.py:394-436]()

### RagTask

`RagTask` is a specialized `TemplateTask` that prepares input for RAG (Retrieval-Augmented Generation) pipelines. It structures data into `{"query": ..., "question": ...}` format.

```mermaid
graph TB
    Input["Input Element"]
    Type{Input Type?}
    Dict["dict with<br/>query/question"]
    String["string"]
    
    DictProcess["Extract params<br/>excluding 'query'"]
    Template["Apply Template<br/>to create question"]
    DictOutput["{'query': query,<br/>'question': formatted}"]
    
    StringProcess["Use string as<br/>query and question"]
    StringOutput["{'query': text,<br/>'question': formatted}"]
    
    Input --> Type
    Type --> Dict
    Type --> String
    Dict --> DictProcess
    DictProcess --> Template
    Template --> DictOutput
    String --> StringProcess
    StringProcess --> StringOutput
```

**RagTask Processing Logic**

**Behavior:**

1. **Dict inputs**: Uses `query` as-is, applies template to other parameters (converting `question` to `text` for formatting) to create the final `question` [src/python/txtai/workflow/task/template.py:106-113]()
2. **String inputs**: Uses string for both `query` and `question` (after template application) [src/python/txtai/workflow/task/template.py:116-116]()

**Example:**

```python
from txtai.workflow import Workflow, RagTask

workflow = Workflow([
    RagTask(template="Answer this: {text}")
])

results = list(workflow(["What is txtai?"]))
# Output: [{"query": "What is txtai?", 
#           "question": "Answer this: What is txtai?"}]
```

Sources: [src/python/txtai/workflow/task/template.py:99-116](), [test/python/testworkflow.py:438-456]()

### ServiceTask

`ServiceTask` executes HTTP requests against remote service endpoints. It supports both GET and POST methods, batch and individual requests, and response parsing for JSON and XML.

```mermaid
graph TB
    Elements["Input Elements"]
    Batch{Batch Mode?}
    SingleReq["Single Request<br/>(all elements)"]
    MultiReq["Multiple Requests<br/>(one per element)"]
    
    Request["HTTP Request<br/>(GET or POST)"]
    Response["Parse Response"]
    Type{Content-Type?}
    XML["Parse XML<br/>(xmltodict)"]
    JSON["Parse JSON"]
    Extract["Extract Sections"]
    Output["Processed Data"]
    
    Elements --> Batch
    Batch -->|True| SingleReq
    Batch -->|False| MultiReq
    SingleReq --> Request
    MultiReq --> Request
    Request --> Response
    Response --> Type
    Type --> XML
    Type --> JSON
    XML --> Extract
    JSON --> Extract
    Extract --> Output
```

**ServiceTask Request Flow**

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | required | Service endpoint URL |
| `method` | str | `"POST"` | HTTP method: `"GET"` or `"POST"` |
| `params` | dict | `None` | Static query parameters |
| `batch` | bool | `True` | Send all elements in one request vs. individual requests |
| `extract` | str or list | `None` | Response sections to extract |

**Example:**

```python
from txtai.workflow import Workflow, ServiceTask

# POST request with extraction
workflow = Workflow([
    ServiceTask(
        url="https://api.service.com/process",
        method="POST",
        extract=["results", "data"]
    )
])
```

Sources: [src/python/txtai/workflow/task/service.py:17-102]()

### RetrieveTask

`RetrieveTask` downloads URLs (both local `file://` and remote `http://`) to a local directory. It handles directory structure preservation and automatic cleanup.

```mermaid
graph TB
    URL["Input URL"]
    Parse["Parse URL<br/>(urlparse)"]
    Path["Extract Path"]
    Flatten{Flatten Mode?}
    
    FlatPath["Directory + Basename<br/>(flat structure)"]
    FullPath["Directory + Full Path<br/>(preserve structure)"]
    
    CreateDir["Create Directories<br/>(if needed)"]
    Download["Download File<br/>(urlretrieve)"]
    Output["Return Local Path"]
    
    URL --> Parse
    Parse --> Path
    Path --> Flatten
    Flatten -->|True| FlatPath
    Flatten -->|False| FullPath
    FlatPath --> Download
    FullPath --> CreateDir
    CreateDir --> Download
    Download --> Output
```

**RetrieveTask Download Flow**

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `directory` | str | temp dir | Local directory for downloaded files |
| `flatten` | bool | `True` | Flatten directory structure (use basename only) |

**Directory Handling:**

- **Flatten mode** (`flatten=True`): Stores all files in root directory using only basename [src/python/txtai/workflow/task/retrieve.py:46-48]()
- **Preserve mode** (`flatten=False`): Maintains original directory structure from URL path [src/python/txtai/workflow/task/retrieve.py:50-55]()

**Example:**

```python
from txtai.workflow import Workflow, RetrieveTask

# Download with preserved structure
workflow = Workflow([
    RetrieveTask(directory="/tmp/downloads", flatten=False)
])

paths = list(workflow(["file:///docs/article.pdf"]))
# Returns: ["/tmp/downloads/docs/article.pdf"]
```

Sources: [src/python/txtai/workflow/task/retrieve.py:14-61](), [test/python/testworkflow.py:315-333]()

### ImageTask

`ImageTask` extends `FileTask` to specifically process image files. It uses PIL/Pillow to load images and filters by image file extensions.

**Supported Image Formats:**
- `.gif`, `.bmp`, `.jpg`, `.jpeg`, `.png`, `.webp` [src/python/txtai/workflow/task/image.py:33-33]()

**Example:**

```python
from txtai.workflow import Workflow, ImageTask

workflow = Workflow([ImageTask()])

images = list(workflow(["file:///path/image.jpg"]))
# Returns PIL.Image objects
```

Sources: [src/python/txtai/workflow/task/image.py:18-36](), [test/python/testworkflow.py:217-226]()

### Additional Task Types

#### ConsoleTask

Prints workflow elements to console output using `sys.stdout`. Useful for debugging and monitoring workflows.

```python
from txtai.workflow import Workflow, ConsoleTask

workflow = Workflow([ConsoleTask()])
```

Sources: [test/python/testworkflow.py:161-173](), [src/python/txtai/workflow/task/console.py:1-20]()

#### ExportTask

Exports workflow elements to files in various formats (CSV, Excel, JSON, etc.). Supports automatic timestamping in the filename.

**Parameters:**
- `output`: Output file path (extension determines format)
- `timestamp`: Add timestamp to filename (default: `False`)

```python
from txtai.workflow import Workflow, ExportTask

workflow = Workflow([
    ExportTask(output="/tmp/results.csv", timestamp=True)
])
```

Sources: [test/python/testworkflow.py:175-199](), [src/python/txtai/workflow/task/export.py:1-40]()

#### StorageTask

Processes storage URLs (local and cloud storage paths), listing and reading files. It interacts with the txtai storage abstraction.

```python
from txtai.workflow import Workflow, StorageTask

workflow = Workflow([StorageTask()])
results = list(workflow(["local:///path/to/dir"]))
```

Sources: [test/python/testworkflow.py:383-392](), [src/python/txtai/workflow/task/storage.py:1-25]()

#### WorkflowTask

Embeds one workflow inside another, enabling workflow composition and reuse. It can optionally filter which elements are passed to the inner workflow using a regex.

**Example:**

```python
from txtai.workflow import Workflow, Task, WorkflowTask

# Inner workflow
articles = Workflow([FileTask(textractor)])

# Outer workflow using inner workflow
workflow = Workflow([
    WorkflowTask(articles, r"\.pdf$"),
    Task(process_articles)
])
```

Sources: [test/python/testworkflow.py:101-141](), [src/python/txtai/workflow/task/workflow.py:1-35]()

## Multi-Action Tasks and Result Merging

Tasks can execute multiple actions on the same input data. The `merge` parameter controls how outputs from different actions are combined.

```mermaid
graph TB
    Input["Input: [2, 4]"]
    
    Action1["Action 1:<br/>square (x²)"]
    Action2["Action 2:<br/>cube (x³)"]
    
    Results["Results:<br/>[[4, 16], [8, 64]]"]
    
    Merge{Merge Mode}
    
    HStack["hstack (column-wise)<br/>[(4,8), (16,64)]"]
    VStack["vstack (row-wise)<br/>[4, 8, 16, 64]"]
    Concat["concat (string join)<br/>['4. 8', '16. 64']"]
    NoMerge["None<br/>[[4, 16], [8, 64]]"]
    
    Input --> Action1
    Input --> Action2
    Action1 --> Results
    Action2 --> Results
    Results --> Merge
    Merge --> HStack
    Merge --> VStack
    Merge --> Concat
    Merge --> NoMerge
```

**Multi-Action Merge Strategies**

### Merge Modes

#### hstack (Column-wise Merge)

Default merge mode. Combines outputs as tuples, creating column-wise data structure. [src/python/txtai/workflow/task/base.py:422-450]()

```python
task = Task([lambda x: [y ** 2 for y in x], 
             lambda x: [y ** 3 for y in x]], 
            merge="hstack")

workflow = Workflow([task])
results = list(workflow([2, 4]))
# Output: [(4, 8), (16, 64)]
```

**Special Handling:**
- NumPy arrays: Uses `np.stack(outputs, axis=1)`
- PyTorch tensors: Uses `torch.stack(outputs, axis=1)`
- Lists: Uses `zip(*outputs)`

Sources: [src/python/txtai/workflow/task/base.py:422-450](), [test/python/testworkflow.py:236-246]()

#### vstack (Row-wise Merge)

Combines outputs by flattening them into a single list. Triggers one-to-many transformation behavior. [src/python/txtai/workflow/task/base.py:380-420]()

```python
task = Task([lambda x: [y ** 2 for y in x], 
             lambda x: [y ** 3 for y in x]], 
            merge="vstack")

workflow = Workflow([task])
results = list(workflow([2, 4]))
# Output: [4, 8, 16, 64]
```

Sources: [src/python/txtai/workflow/task/base.py:380-420](), [test/python/testworkflow.py:248-251]()

#### concat (String Concatenation)

Performs column-wise merge then joins values into strings with ". " separator. [src/python/txtai/workflow/task/base.py:452-471]()

```python
task = Task([lambda x: [y ** 2 for y in x], 
             lambda x: [y ** 3 for y in x]], 
            merge="concat")

workflow = Workflow([task])
results = list(workflow([2, 4]))
# Output: ["4. 8", "16. 64"]
```

Sources: [src/python/txtai/workflow/task/base.py:452-471](), [test/python/testworkflow.py:253-256]()

#### None (No Merge)

Returns raw list of outputs from each action. Useful for inspecting individual action results.

```python
task = Task([lambda x: [y ** 2 for y in x], 
             lambda x: [y ** 3 for y in x]], 
            merge=None)

workflow = Workflow([task])
results = list(workflow([2, 4, 6]))
# Output: [[4, 16, 36], [8, 64, 216]]
```

Sources: [test/python/testworkflow.py:259-261]()

## Column Extraction

The `column` parameter enables selective processing of tuple elements. This is useful when working with structured `(id, data, tag)` elements or custom tuples.

```mermaid
graph TB
    Input["Input: (id, (data1, data2), tag)"]
    
    Column{Column Mode}
    
    SingleInt["column=0<br/>Extract column 0"]
    DictMap["column={0:0, 1:1}<br/>Map action to column"]
    
    Action1["Action 1<br/>processes column 0"]
    Action2["Action 2<br/>processes column 1"]
    
    Output["Output:<br/>(id, result, tag)"]
    
    Input --> Column
    Column --> SingleInt
    Column --> DictMap
    SingleInt --> Action1
    DictMap --> Action1
    DictMap --> Action2
    Action1 --> Output
    Action2 --> Output
```

**Column Extraction Logic**

**Usage Examples:**

```python
# Extract single column for all actions
workflow = Workflow([
    Task(lambda x: x, unpack=False, column=0)
])

results = list(workflow([(0, 1)]))
# Output: [0]

# Map actions to different columns
task = Task([action1, action2], column={0: 0, 1: 1})
```

Sources: [src/python/txtai/workflow/task/base.py:273-275](), [src/python/txtai/workflow/task/base.py:289-307](), [test/python/testworkflow.py:201-215]()

## Concurrent Execution

Multi-action tasks can execute actions concurrently using thread or process pools. This is controlled by the `concurrency` parameter and managed by the `Execute` class. [src/python/txtai/workflow/execute.py:1-58]()

```mermaid
graph LR
    Elements["Input Elements"]
    
    Sequential["Sequential<br/>(concurrency=None)"]
    Thread["Thread Pool<br/>(concurrency='thread')"]
    Process["Process Pool<br/>(concurrency='process')"]
    
    Execute["Execute Actions"]
    Merge["Merge Results"]
    Output["Output Elements"]
    
    Elements --> Sequential
    Elements --> Thread
    Elements --> Process
    
    Sequential --> Execute
    Thread --> Execute
    Process --> Execute
    
    Execute --> Merge
    Merge --> Output
```

**Concurrency Execution Modes**

**Concurrency Options:**

- **`concurrency=None`**: Sequential execution (default)
- **`concurrency="thread"`**: Thread-based concurrency (good for I/O-bound tasks) [src/python/txtai/workflow/execute.py:44-46]()
- **`concurrency="process"`**: Process-based concurrency (good for CPU-bound tasks) [src/python/txtai/workflow/execute.py:48-50]()

**Example:**

```python
from txtai.workflow import Workflow, Task
from txtai.pipeline import Nop

nop = Nop()

# Thread-based concurrent execution
workflow = Workflow([
    Task([nop, nop], concurrency="thread")
])

results = list(workflow([1, 2, 3]))
```

Sources: [src/python/txtai/workflow/task/base.py:46-47](), [src/python/txtai/workflow/execute.py:40-58](), [test/python/testworkflow.py:142-159]()

## Initialize and Finalize Hooks

Tasks support lifecycle hooks for setup and teardown operations.

```mermaid
graph TB
    Start["Workflow Start"]
    
    Init["Initialize Hook<br/>(task.initialize())"]
    Process["Process Elements<br/>(batches)"]
    Final["Finalize Hook<br/>(task.finalize())"]
    
    End["Workflow End"]
    
    Start --> Init
    Init --> Process
    Process --> Final
    Final --> End
```

**Task Lifecycle Hooks**

**Usage:**

```python
def setup():
    print("Task starting")

def cleanup():
    print("Task complete")

task = Task(action=process_data, 
            initialize=setup,
            finalize=cleanup)
```

The workflow engine calls:
1. `initialize()` once before processing any elements [src/python/txtai/workflow/base.py:115-124]()
2. `finalize()` once after all elements processed [src/python/txtai/workflow/base.py:176-184]()

Sources: [src/python/txtai/workflow/task/base.py:28-29](), [src/python/txtai/workflow/base.py:115-124](), [src/python/txtai/workflow/base.py:176-184]()

## Summary

Task types in txtai provide a modular, composable framework for building data processing workflows. Key points:

- **Base Task** provides generic callable wrapping with flexible parameters
- **Specialized tasks** handle common operations: file processing, templates, HTTP requests, downloads
- **Multi-action support** enables parallel processing with configurable merge strategies
- **One-to-many transformations** allow tasks to produce multiple outputs per input
- **Column extraction** supports structured tuple processing
- **Lifecycle hooks** enable setup and teardown operations
- **Concurrent execution** optimizes multi-action performance

All tasks share a consistent API while providing specialized functionality through the `register()` method for type-specific parameters. This design allows workflows to chain heterogeneous operations seamlessly.

Sources: [src/python/txtai/workflow/task/base.py:16-491](), [src/python/txtai/workflow/task/__init__.py:1-18]()

---

# Page: Execution and Scheduling

# Execution and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/schedule-dark.png](docs/images/schedule-dark.png)
- [docs/images/schedule.excalidraw](docs/images/schedule.excalidraw)
- [docs/images/schedule.png](docs/images/schedule.png)
- [docs/workflow/schedule.md](docs/workflow/schedule.md)
- [docs/workflow/task/file.md](docs/workflow/task/file.md)
- [docs/workflow/task/image.md](docs/workflow/task/image.md)
- [docs/workflow/task/index.md](docs/workflow/task/index.md)
- [docs/workflow/task/retrieve.md](docs/workflow/task/retrieve.md)
- [docs/workflow/task/service.md](docs/workflow/task/service.md)
- [src/python/txtai/database/client.py](src/python/txtai/database/client.py)
- [src/python/txtai/graph/rdbms.py](src/python/txtai/graph/rdbms.py)
- [src/python/txtai/scoring/pgtext.py](src/python/txtai/scoring/pgtext.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/execute.py](src/python/txtai/workflow/execute.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



This page covers the execution modes and scheduling capabilities of the txtai workflow engine. It details how data flows through tasks, how concurrency is managed via the `Execute` class, result merging strategies, and cron-based scheduling for periodic automation.

## Execution Architecture

The workflow engine is designed around a generator-based streaming model. Workflows consist of a list of `Task` objects. When a `Workflow` is called, it initializes an `Execute` instance to manage concurrency and processes input elements in chunks defined by the `batch` parameter.

Sources: [src/python/txtai/workflow/base.py:25-50](), [src/python/txtai/workflow/base.py:63-74]()

### Data Flow and Transformation
Each task in a workflow can perform one-to-one or one-to-many transformations.
1.  **Unpacking**: The `Task` can automatically unpack `(id, data, tag)` tuples commonly used in txtai to process only the `data` component. [src/python/txtai/workflow/task/base.py:201-216]()
2.  **Filtering**: Tasks use the `select` parameter (a regular expression) to determine which input elements they should process. [src/python/txtai/workflow/task/base.py:188-199]()
3.  **Execution**: Actions are executed. If multiple actions are provided, they can run concurrently. [src/python/txtai/workflow/task/base.py:106-124]()

**Natural Language to Code Entity Space: Execution Flow**

```mermaid
graph TD
    subgraph "Workflow Engine (txtai.workflow.base)"
        WF["Workflow.__call__(elements)"] --> EXEC_INIT["Execute(workers) Context"]
        EXEC_INIT --> CHUNK["Workflow.chunk(elements)"]
        CHUNK --> PROC["Workflow.process(batch, executor)"]
    end

    subgraph "Task Processing (txtai.workflow.task.base)"
        PROC --> TASK_CALL["Task.__call__(elements, executor)"]
        TASK_CALL --> FILTER["Task.filteredrun()"]
        FILTER --> ACCEPT["Task.accept(element)"]
        ACCEPT --> PREP["Task.prepare(element)"]
        PREP --> EXEC["Task.execute(elements, executor)"]
    end

    subgraph "Concurrency Manager (txtai.workflow.execute)"
        EXEC --> EX_RUN["Execute.run(action, elements, concurrency)"]
        EX_RUN --> THREAD["ThreadPool.starmap"]
        EX_RUN --> PROCESS["Pool.starmap"]
    end

    subgraph "Post-Processing"
        EXEC --> MPACK["Task.filteredpack()"]
        MPACK --> OTM{"Is OneToMany?"}
        OTM -- Yes --> EXTEND["elements.extend()"]
        OTM -- No --> APPEND["elements.append()"]
    end
```
Sources: [src/python/txtai/workflow/base.py:63-74](), [src/python/txtai/workflow/task/base.py:76-124](), [src/python/txtai/workflow/task/base.py:139-156]()

## Execution Modes and Concurrency

txtai supports three primary execution modes for task actions, configured via the `concurrency` parameter in a `Task`.

| Mode | Configuration | Implementation | Use Case |
| :--- | :--- | :--- | :--- |
| **Sequential** | `concurrency: None` | Standard loop | Default; low overhead for simple functions. |
| **Thread** | `concurrency: "thread"` | `multiprocessing.pool.ThreadPool` | I/O bound tasks (API calls, file reads). |
| **Process** | `concurrency: "process"` | `multiprocessing.Pool` | CPU bound tasks (Heavy computation, ML inference). |

Sources: [src/python/txtai/workflow/task/base.py:30-33](), [src/python/txtai/workflow/task/base.py:142-160]()

## Result Merging Strategies

When a task has multiple actions (e.g., sending text to both a translation and a summary pipeline), the results must be merged. This is controlled by the `merge` parameter in `Task`.

*   **hstack**: (Horizontal Stack) Merges results into a tuple. For input `X`, actions `[A, B]` produce `(A(X), B(X))`. [src/python/txtai/workflow/task/base.py:381-398]()
*   **vstack**: (Vertical Stack) Flattens results into a list. For input `X`, actions `[A, B]` produce `[A(X), B(X)]`. [src/python/txtai/workflow/task/base.py:400-415]()
*   **concat**: Merges string results with a separator (default `". "`). [src/python/txtai/workflow/task/base.py:417-434]()

Sources: [src/python/txtai/workflow/task/base.py:27](), [src/python/txtai/workflow/task/base.py:380-434]()

## Specialized Execution Tasks

### One-to-Many Transformations
The `OneToMany` class (referenced in `Task.filteredpack`) allows a single input to expand into multiple outputs. This is used by tasks like `Segmentation` where one document becomes multiple sentences. [src/python/txtai/workflow/task/base.py:139-156]()

### Template and RAG Execution
`TemplateTask` uses Python's `string.Formatter` to inject data into prompts. `RagTask` extends this to specifically prepare inputs for RAG pipelines by separating the "query" (for retrieval) and the "question" (for the LLM).
Sources: [src/python/txtai/workflow/task/template.py:11-57](), [src/python/txtai/workflow/task/template.py:99-116]()

### Service and Retrieval
*   **ServiceTask**: Executes HTTP requests. It can run in `batch` mode (one request for all elements) or per-element. [src/python/txtai/workflow/task/service.py:17-57]()
*   **RetrieveTask**: Downloads remote URLs to a local directory, optionally flattening the folder structure. [src/python/txtai/workflow/task/retrieve.py:14-61]()

## Scheduling

Workflows can be scheduled to run on a repeating basis using cron expressions. This requires the `croniter` library.

### Implementation
The `Workflow.schedule` method calculates the next run time based on the local timezone, sleeps until that time, and then executes the workflow with the provided `elements`.
Sources: [src/python/txtai/workflow/base.py:78-113]()

### Configuration
Scheduling can be defined in YAML and managed via the `Application` class:
```yaml
workflow:
  index:
    schedule:
      cron: "0/5 * * * *"
      elements: ["/data/incoming"]
    tasks:
      - action: textractor
      - action: index
```
Sources: [docs/workflow/schedule.md:44-51]()

**Scheduling Component Mapping**

| Feature | Code Entity | File Path |
| :--- | :--- | :--- |
| **Cron Logic** | `croniter` | [src/python/txtai/workflow/base.py:13-17]() |
| **Schedule Loop** | `Workflow.schedule` | [src/python/txtai/workflow/base.py:78-113]() |
| **Wait Mechanism** | `Application.wait` | [docs/workflow/schedule.md:61]() |
| **Log Output** | `logger.info` | [src/python/txtai/workflow/base.py:92-98]() |

Sources: [src/python/txtai/workflow/base.py:78-113](), [docs/workflow/schedule.md:41-62]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



The Agent System provides an autonomous framework for solving complex, multi-faceted problems by iteratively selecting and executing tools to work towards a goal. Unlike deterministic workflows or single-step RAG pipelines, agents use large language models to analyze problems, formulate strategies, and dynamically decide which tools to use at each step until reaching a solution.

For information about deterministic task orchestration, see [Workflow System](#6). For single-step retrieval augmented generation, see [RAG Pipeline](#4.2).

## Overview

txtai agents are built on the [smolagents](https://github.com/huggingface/smolagents) framework and integrate seamlessly with txtai components. An agent consists of two primary elements: an LLM for reasoning and planning, and a set of tools the agent can invoke to gather information or perform actions.

```mermaid
graph TB
    User["User Request"]
    Agent["Agent<br/>txtai.agent.Agent"]
    LLM["LLM Backend<br/>Planning & Reasoning"]
    
    subgraph Tools["Tools"]
        EmbTool["EmbeddingsTool<br/>Vector search"]
        PipeTool["PipelineTool<br/>AI tasks"]
        WFTool["WorkflowTool<br/>Complex processes"]
        AgentTool["AgentTool<br/>Sub-agents"]
        BuiltIn["Built-in Tools<br/>websearch, python, webview"]
        Custom["Custom Functions<br/>User-defined callables"]
    end
    
    User --> Agent
    Agent --> LLM
    LLM --> Agent
    
    Agent --> EmbTool
    Agent --> PipeTool
    Agent --> WFTool
    Agent --> AgentTool
    Agent --> BuiltIn
    Agent --> Custom
    
    EmbTool --> Agent
    PipeTool --> Agent
    WFTool --> Agent
    AgentTool --> Agent
    BuiltIn --> Agent
    Custom --> Agent
    
    Agent --> Solution["Final Solution"]
```

**Agent Architecture Overview**

Sources: [docs/agent/index.md:1-13](), [README.md:47-47](), [src/python/txtai/agent/base.py:14-22]()

## Core Components

The agent system consists of several interconnected components that work together to provide autonomous problem-solving capabilities.

### Agent Class

The `Agent` class is the primary interface for creating and running agents. It accepts an LLM model and a list of tools, then orchestrates the iterative execution loop via a process runner created by the `ProcessFactory`.

```mermaid
graph LR
    Agent["Agent<br/>txtai.agent.base.Agent"]
    Init["__init__<br/>(model, tools, method)"]
    Call["__call__<br/>(text, session, reset)"]
    Factory["ProcessFactory<br/>txtai.agent.factory.ProcessFactory"]
    
    Agent --> Init
    Agent --> Call
    Init --> Factory
    
    Factory --> Process["process<br/>(smolagents.CodeAgent or ToolCallingAgent)"]
    
    Call --> Task["User task/question"]
    Call --> Result["Final answer"]
```

**Agent Class Structure**

Sources: [src/python/txtai/agent/base.py:14-65](), [docs/agent/configuration.md:1-40](), [src/python/txtai/agent/base.py:43-43]()

### Agent Execution Loop and Memory

Agents follow an iterative reasoning loop. At each iteration, the agent analyzes the state, decides on an action, and observes results. The `Agent` class maintains a rolling window of memory, which can be partitioned by `session` to enable multi-turn conversations.

```mermaid
graph TB
    Start["User Task"]
    Prompt["prompt()<br/>Injects session memory"]
    Run["process.run()<br/>Iterative Loop"]
    Select["Tool Selection<br/>Choose appropriate tool"]
    Execute["Tool Execution<br/>Invoke selected tool"]
    Decide{"Goal<br/>Achieved?"}
    Store["Memory Storage<br/>deque(maxlen=window)"]
    Solution["Return Final Answer"]
    
    Start --> Prompt
    Prompt --> Run
    Run --> Select
    Select --> Execute
    Execute --> Run
    Run --> Decide
    Decide -->|No| Run
    Decide -->|Yes| Store
    Store --> Solution
```

**Iterative Agent Execution Loop**

Sources: [src/python/txtai/agent/base.py:67-97](), [src/python/txtai/agent/base.py:99-122](), [docs/agent/configuration.md:121-130]()

### LLM Integration

The agent's reasoning capabilities are powered by an LLM instance. The `model` parameter accepts either a model path string or an LLM pipeline instance. The system supports multiple backends including Transformers, llama.cpp, LiteLLM, and OpenCode.

```python
# Using a model path
agent = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=[...],
)

# Using a shared LLM instance
from txtai import LLM
llm = LLM("openai/gpt-oss-20b")
agent = Agent(model=llm, tools=[...])
```

Sources: [docs/agent/configuration.md:42-50](), [docs/pipeline/llm/llm.md:61-100]()

## Tool System

Tools are the mechanism agents use to interact with external systems. The `ToolFactory` handles the creation of these tools from various input formats.

### Tool Types

| Tool Category | Description | Code Entity |
|:---|:---|:---|
| **Embeddings** | Vector search across txtai indexes | `txtai.agent.tool.EmbeddingsTool` |
| **Function** | Custom Python callables or dicts | `txtai.agent.tool.FunctionTool` |
| **Skill** | Logic loaded from `skill.md` files | `txtai.agent.tool.SkillTool` |
| **Built-in** | OS and web utilities (bash, read, write) | `ToolFactory.DEFAULTS` |
| **MCP** | Model Context Protocol servers | `mcpadapt.smolagents_adapter` |

Sources: [src/python/txtai/agent/tool/factory.py:28-104](), [docs/agent/configuration.md:52-101](), [src/python/txtai/agent/tool/skill.py:10-13]()

### Embeddings Tools

Embeddings indexes have built-in support. Providing a configuration dictionary with `path` or `container` fields allows the agent to load and search vector databases autonomously.

```python
wikipedia = {
    "name": "wikipedia",
    "description": "Searches a Wikipedia database",
    "provider": "huggingface-hub",
    "container": "neuml/txtai-wikipedia"
}

agent = Agent(model="...", tools=[wikipedia])
```

Sources: [docs/agent/index.md:21-26](), [src/python/txtai/agent/tool/factory.py:77-80]()

### Skill and Instruction Files

Agents support specialized markdown formats for defining behavior and capabilities:
- **agents.md**: General instructions provided via the `instructions` parameter.
- **skill.md**: Reusable skills loaded as tools, containing frontmatter metadata and markdown logic.

Sources: [src/python/txtai/agent/base.py:124-142](), [src/python/txtai/agent/tool/skill.py:54-78](), [docs/agent/configuration.md:102-110]()

## Agent Teams

Agents can be used as tools for other agents, enabling hierarchical orchestration. This allows for specialized "worker" agents (e.g., a web searcher, a researcher) to be coordinated by a "manager" agent.

```python
# Coordinator agent using specialized agents as tools
agent = Agent(
    model=llm,
    tools=[{
        "name": "websearcher",
        "description": "I run web searches",
        "target": websearcher # Another Agent instance
    }, {
        "name": "researcher",
        "description": "I search arXiv",
        "target": researcher # Another Agent instance
    }]
)
```

Sources: [docs/agent/index.md:81-132](), [docs/usecases.md:39-43]()

## Detailed Architecture

For more in-depth technical details on the agent system, see the following child pages:

- [Agent Architecture](#7.1) — Detailed look at the `ProcessFactory`, the bridge between txtai and `smolagents`, execution loops, and session-based memory management.
- [Tools and Integration](#7.2) — Comprehensive guide to the tool ecosystem, including `EmbeddingsTool`, `SkillTool`, and the built-in OS toolkit.
- [Agent Teams and Collaboration](#7.3) — Patterns for multi-agent orchestration, agentic RAG, and hierarchical problem-solving.

Sources: [docs/agent/index.md:1-152](), [docs/agent/configuration.md:1-142]()

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent/configuration.md](docs/agent/configuration.md)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/model.py](src/python/txtai/agent/model.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



This document explains the internal architecture of the txtai Agent system, including its execution loop, the `PipelineModel` bridge, integration with the `smolagents` framework, and how agents interact with txtai components via the `ProcessFactory`.

## Overview

The Agent system provides autonomous problem-solving capabilities by iteratively executing tools and reasoning about results until a goal is achieved. Built on top of the [smolagents](https://github.com/huggingface/smolagents) library, txtai extends this framework with seamless integration for embeddings databases, pipelines, workflows, and memory management.

Sources: [src/python/txtai/agent/base.py:15-22](), [docs/agent/configuration.md:1-6]()

## Core Architecture

The architecture is centered around the `Agent` class, which acts as a high-level orchestrator. It uses a `ProcessFactory` to instantiate the underlying execution engine (either a `CodeAgent` or `ToolCallingAgent`) and a `PipelineModel` to bridge txtai's LLM pipelines with the agent framework.

```mermaid
graph TB
    subgraph "txtai Agent Layer"
        Agent["Agent<br/>(txtai.agent.base.Agent)"]
        ProcessFactory["ProcessFactory<br/>(txtai.agent.factory.ProcessFactory)"]
        PipelineModel["PipelineModel<br/>(txtai.agent.model.PipelineModel)"]
        
        subgraph "Tool System"
            ToolFactory["ToolFactory<br/>(txtai.agent.tool.factory.ToolFactory)"]
            EmbeddingsTool["EmbeddingsTool"]
            FunctionTool["FunctionTool"]
            SkillTool["SkillTool"]
        end
    end
    
    subgraph "smolagents Framework"
        SmolAgent["CodeAgent OR<br/>ToolCallingAgent"]
        SmolModel["Model (base class)"]
        SmolTool["Tool (base class)"]
    end
    
    subgraph "txtai Core"
        LLM["LLM Pipeline<br/>(txtai.pipeline.LLM)"]
        Embeddings["Embeddings Index"]
    end

    Agent --> ProcessFactory
    ProcessFactory --> PipelineModel
    ProcessFactory --> ToolFactory
    
    PipelineModel -- "inherits" --> SmolModel
    PipelineModel -- "wraps" --> LLM
    
    ToolFactory --> EmbeddingsTool
    ToolFactory --> FunctionTool
    ToolFactory --> SkillTool
    
    EmbeddingsTool -- "inherits" --> SmolTool
    EmbeddingsTool -- "wraps" --> Embeddings
    
    ProcessFactory -- "returns" --> SmolAgent
    SmolAgent -- "uses" --> PipelineModel
    SmolAgent -- "uses" --> SmolTool
```

**txtai Agent Component Bridge**

Sources: [src/python/txtai/agent/base.py:43-46](), [src/python/txtai/agent/factory.py:11-39](), [src/python/txtai/agent/model.py:15-34](), [src/python/txtai/agent/tool/factory.py:28-45]()

### The ProcessFactory

The `ProcessFactory` is responsible for determining the agent's execution method and initializing the backend. It maps the `method` configuration parameter to specific `smolagents` classes:

| Method | Class | Description |
| :--- | :--- | :--- |
| `tool` (default) | `smolagents.ToolCallingAgent` | Generates JSON blocks to call tools. |
| `code` | `smolagents.CodeAgent` | Generates and executes Python code to solve tasks. |

Sources: [src/python/txtai/agent/factory.py:29-32](), [docs/agent/configuration.md:131-141]()

### PipelineModel Bridge

The `PipelineModel` class inherits from `smolagents.Model` and wraps a txtai `LLM` pipeline. This allows any model supported by txtai (Transformers, llama.cpp, LiteLLM) to power the agent's reasoning.

Key functions of `PipelineModel`:
- **`generate`**: Adapts the agent's chat messages into a format the `LLM` pipeline understands, executes inference, and parses tool calls from the text response using regex. [src/python/txtai/agent/model.py:37-73]()
- **`clean`**: Sanitizes message lists, converting roles from Enums to strings to ensure compatibility across different LLM backends. [src/python/txtai/agent/model.py:85-104]()

Sources: [src/python/txtai/agent/model.py:15-34]()

## Execution Loop and Memory

When an agent is called via `__call__`, it enters an execution loop managed by the underlying `smolagents` implementation. txtai adds a custom memory and session management layer on top of this.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent (txtai)
    participant P as Process (smolagents)
    participant M as PipelineModel
    participant L as LLM Pipeline

    U->>A: __call__(text, session="id")
    A->>A: prompt(text, session)
    Note over A: Retrieves history from self.memory[session]
    A->>P: run(formatted_prompt)
    P->>M: generate(messages)
    M->>L: __call__(messages)
    L-->>M: text response
    M-->>P: ChatMessage (with tool_calls)
    Note over P: Iterative Tool Execution...
    P-->>A: final output
    A->>A: Store (text, output) in deque
    A-->>U: return output
```

**Agent Call and Memory Flow**

### Memory and Session Management
The `Agent` class maintains a `memory` dictionary where keys are session IDs and values are `collections.deque` objects. 
- **Windowed Memory**: The `memory` parameter in the constructor defines the `maxlen` of the deque, keeping only the most recent N interactions. [src/python/txtai/agent/base.py:49-50](), [src/python/txtai/agent/base.py:87-88]()
- **Session Isolation**: Users can provide a `session` ID during the call to maintain separate conversation threads. If no session is provided, memory is shared globally. [src/python/txtai/agent/base.py:67-75]()
- **Context Injection**: The `prompt` method uses a Jinja2 template to inject the conversation history into the current request before passing it to the agent process. [src/python/txtai/agent/base.py:99-122]()

Sources: [src/python/txtai/agent/base.py:48-65](), [src/python/txtai/agent/base.py:86-97]()

## Tool Integration via ToolFactory

The `ToolFactory` dynamically creates tool instances from various configurations. It supports:

1.  **Embeddings**: Automatically creates an `EmbeddingsTool` if the target is an `Embeddings` instance or a dictionary with index paths. [src/python/txtai/agent/tool/factory.py:71-80]()
2.  **Functions**: Uses `inspect` and `chat_template_utils` to parse docstrings (Google format) and function signatures to create a `FunctionTool` without requiring manual schema definition. [src/python/txtai/agent/tool/factory.py:126-165]()
3.  **Skills**: Loads `.md` files as `SkillTool` instances, which include metadata (frontmatter) and instructions for the agent. [src/python/txtai/agent/tool/factory.py:97-98](), [src/python/txtai/agent/tool/skill.py:10-35]()
4.  **MCP**: Integrates with the Model Context Protocol (MCP) by detecting `http` strings and using `mcpadapt` to load tool collections. [src/python/txtai/agent/tool/factory.py:92-94]()
5.  **Defaults**: A set of built-in OS and utility tools (bash, edit, glob, grep, read, write, etc.) can be loaded via the `"defaults"` shortcut. [src/python/txtai/agent/tool/factory.py:34-45]()

Sources: [src/python/txtai/agent/tool/factory.py:51-104](), [docs/agent/configuration.md:53-101]()

## Custom Instructions and Planning

Agents support custom instructions via `agents.md` files or strings. The `instructions` method reads these files and prepends them to the agent's internal logic, providing a way to define persona, constraints, or complex planning strategies.

```python
# Loading instructions from a file
agent = Agent(
    model="hf-internal-testing/tiny-random-LlamaForCausalLM",
    instructions="path/to/agents.md"
)
```

Sources: [src/python/txtai/agent/base.py:124-142](), [docs/agent/configuration.md:102-110]()

### Key Classes Summary

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `Agent` | [src/python/txtai/agent/base.py]() | Main entry point; manages sessions, memory, and templating. |
| `ProcessFactory` | [src/python/txtai/agent/factory.py]() | Creates the `smolagents` runner and `PipelineModel`. |
| `PipelineModel` | [src/python/txtai/agent/model.py]() | Bridges `txtai.pipeline.LLM` to the `smolagents.Model` interface. |
| `ToolFactory` | [src/python/txtai/agent/tool/factory.py]() | Converts various inputs (functions, dicts, strings) into executable tools. |
| `EmbeddingsTool` | [src/python/txtai/agent/tool/embeddings.py]() | Wraps an `Embeddings` index search as a tool. |
| `SkillTool` | [src/python/txtai/agent/tool/skill.py]() | Parses and executes markdown-based agent skills. |

Sources: [src/python/txtai/agent/__init__.py:7-10]()

---

# Page: Tools and Integration

# Tools and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



This page documents the tools available to agents in txtai and how to integrate custom tools, embeddings indexes, pipelines, workflows, and other agents. Tools enable agents to interact with external systems, execute code, search knowledge bases, and delegate tasks. For information about the agent execution loop and architecture, see [Agent Architecture](). For information about agent teams and collaboration, see [Agent Teams and Collaboration]().

## Overview

Agents solve problems by selecting and using tools. The `ToolFactory` [src/python/txtai/agent/tool/factory.py:28-104]() is the central mechanism for creating these tools from various configurations. txtai supports several categories of tools:

1.  **Function Tools**: Custom Python callables converted via `FunctionTool` [src/python/txtai/agent/tool/function.py:1-15]().
2.  **Embeddings Tools**: Vector search over knowledge bases using `EmbeddingsTool` [src/python/txtai/agent/tool/embeddings.py:1-15]().
3.  **Pipeline Tools**: txtai pipelines (LLM, RAG, Translation, etc.) adapted as tools.
4.  **Workflow Tools**: Complex multi-step processes defined as `Workflow` instances.
5.  **Built-in OS/Utility Tools**: Pre-packaged tools like `bash`, `edit`, `glob`, `grep`, `read`, `write`, and `websearch` [src/python/txtai/agent/tool/factory.py:34-45]().
6.  **Agent Tools**: Other agents used as sub-agents for hierarchical problem-solving.

### Tool System Architecture

The following diagram bridges the natural language request space to the underlying code entities that handle tool execution.

**Diagram: Agent Tool System Architecture**

```mermaid
graph TB
    subgraph "Agent Core"
        Agent["Agent Class<br/>txtai.agent.Agent"]
        Process["ProcessFactory<br/>txtai.agent.factory.ProcessFactory"]
    end

    subgraph "Tool Creation"
        Factory["ToolFactory<br/>txtai.agent.tool.factory.ToolFactory"]
        CreateTool["smolagents.tool<br/>Decorator/Function"]
    end

    subgraph "Specialized Wrappers"
        FT["FunctionTool<br/>txtai.agent.tool.function.FunctionTool"]
        ET["EmbeddingsTool<br/>txtai.agent.tool.embeddings.EmbeddingsTool"]
        ST["SkillTool<br/>txtai.agent.tool.skill.SkillTool"]
    end

    subgraph "Built-in Registry"
        Bash["BashTool"]
        Edit["EditTool"]
        Read["ReadTool"]
        Write["WriteTool"]
        Web["WebSearchTool"]
    end

    Agent --> Process
    Process --> Factory
    Factory --> FT
    Factory --> ET
    Factory --> ST
    Factory --> Bash
    Factory --> Edit
    Factory --> Read
    Factory --> Write
    Factory --> Web
    FT -.-> CreateTool
```

Sources: [src/python/txtai/agent/base.py:14-65](), [src/python/txtai/agent/tool/factory.py:28-104](), [docs/agent/configuration.md:52-102]()

## Function Tools

Function tools wrap custom Python callables. The `ToolFactory` uses `inspect` to extract documentation and signatures to define the tool's interface for the LLM [src/python/txtai/agent/tool/factory.py:126-165]().

### Registration Methods
*   **Direct Registration**: Passing a function or method directly to the `tools` list [src/python/txtai/agent/tool/factory.py:67-68]().
*   **Dictionary Configuration**: Providing a dictionary with `name`, `description`, and `target` [src/python/txtai/agent/tool/factory.py:71-81]().

```python
def calculate_area(width: float, height: float) -> float:
    """
    Calculates the area of a rectangle.
    Args:
        width: rectangle width
        height: rectangle height
    Returns:
        area of the rectangle
    """
    return width * height

agent = Agent(tools=[calculate_area])
```

Sources: [src/python/txtai/agent/tool/factory.py:143-155](), [docs/agent/configuration.md:60-71]()

## Embeddings Tools

Embeddings tools provide vector search capabilities. When a tool configuration contains a `path`, `container`, or an `Embeddings` instance as a `target`, the `ToolFactory` instantiates an `EmbeddingsTool` [src/python/txtai/agent/tool/factory.py:77-80]().

### Configuration Parameters
Embeddings tools support parameters passed to `Embeddings.load()` [docs/agent/configuration.md:72-81]():
*   `path`: Local path to index.
*   `provider`: Cloud provider (e.g., `huggingface-hub`).
*   `container`: Repository or bucket name.

**Diagram: Embeddings Tool Flow**

```mermaid
graph LR
    Agent["Agent<br/>txtai.agent.Agent"]
    ETool["EmbeddingsTool<br/>txtai.agent.tool.embeddings.EmbeddingsTool"]
    Embed["Embeddings Class<br/>txtai.embeddings.Embeddings"]
    Search["search / batchsearch<br/>Methods"]

    Agent -->|"Calls tool"| ETool
    ETool -->|"Loads/Wraps"| Embed
    ETool -->|"Executes"| Search
```

Sources: [src/python/txtai/agent/tool/factory.py:77-80](), [docs/agent/configuration.md:72-81](), [test/python/testagent.py:186-210]()

## Built-in OS and Utility Tools

txtai includes a suite of built-in tools for interacting with the local system and the web. These are managed in the `ToolFactory.DEFAULTS` registry [src/python/txtai/agent/tool/factory.py:34-45]().

| Tool Alias | Class / Implementation | Purpose |
| :--- | :--- | :--- |
| `bash` | `BashTool` | Runs shell commands via subprocess |
| `edit` | `EditTool` | Edits files and returns a diff |
| `glob` | `GlobTool` | Finds file patterns in a directory |
| `grep` | `GrepTool` | Finds matching content in files |
| `read` | `ReadTool` | Reads file/URL content (supports extraction) |
| `write` | `WriteTool` | Writes content to a file |
| `todowrite`| `TodoWriteTool` | Generates task lists for organization |
| `websearch`| `WebSearchTool` | Runs web searches |
| `python` | `PythonInterpreterTool` | Executes Python code |

Sources: [src/python/txtai/agent/tool/factory.py:34-45](), [docs/agent/configuration.md:82-101](), [test/python/testagent.py:163-185]()

## Skill and Instruction Integration

Agents can be extended using standardized markdown formats for skills and instructions.

### skill.md Files
A `SkillTool` loads a `.md` file containing frontmatter metadata (name, description) and markdown content [src/python/txtai/agent/tool/skill.py:10-33](). It prompts the agent to find the best answer within the provided markdown content [src/python/txtai/agent/tool/skill.py:38-52]().

### agents.md Files
The `instructions` parameter in the `Agent` constructor supports loading `agents.md` files. If a file path is provided, the agent reads the content and appends it as a set of general instructions to follow [src/python/txtai/agent/base.py:124-142]().

Sources: [src/python/txtai/agent/tool/skill.py:1-79](), [src/python/txtai/agent/base.py:124-142](), [docs/agent/configuration.md:102-111]()

## Integration with Pipelines and Workflows

### Pipeline Tools
Any txtai pipeline (e.g., `LLM`, `RAG`, `Translation`) can be passed as a tool. The `ToolFactory` handles them as callables, extracting metadata from their `__call__` methods [src/python/txtai/agent/tool/factory.py:138-141]().

### Workflow Tools
Workflows can be registered as tools similarly to pipelines. This allows agents to trigger complex, predefined logic chains as a single atomic action.

### Model Context Protocol (MCP)
txtai supports importing MCP tool collections via HTTP. If a tool string starts with `http`, the `ToolFactory` uses `mcpadapt` to connect to the MCP server and register its tools [src/python/txtai/agent/tool/factory.py:92-94]().

Sources: [src/python/txtai/agent/tool/factory.py:92-94](), [docs/agent/configuration.md:82-101](), [docs/pipeline/llm/rag.md:126-144]()

## Agent Teams

Agents can serve as tools for other agents. This is achieved by passing an `Agent` instance into the `tools` list of another `Agent`. Each sub-agent maintains its own reasoning engine and toolset [docs/agent/index.md:81-135]().

```python
websearcher = Agent(tools=["websearch"])
manager = Agent(tools=[{"name": "web_expert", "target": websearcher}])
```

Sources: [docs/agent/index.md:81-135](), [test/python/testagent.py:98-105]()

---

# Page: Agent Teams and Collaboration

# Agent Teams and Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent/configuration.md](docs/agent/configuration.md)
- [examples/66_Generative_Audio.ipynb](examples/66_Generative_Audio.ipynb)
- [examples/67_Whats_new_in_txtai_8_0.ipynb](examples/67_Whats_new_in_txtai_8_0.ipynb)
- [examples/68_Analyzing_Hugging_Face_Posts_with_Graphs_and_Agents.ipynb](examples/68_Analyzing_Hugging_Face_Posts_with_Graphs_and_Agents.ipynb)
- [examples/69_Granting_autonomy_to_agents.ipynb](examples/69_Granting_autonomy_to_agents.ipynb)
- [examples/71_Analyzing_LinkedIn_Company_Posts_with_Graphs_and_Agents.ipynb](examples/71_Analyzing_LinkedIn_Company_Posts_with_Graphs_and_Agents.ipynb)
- [examples/72_Parsing_the_stars_with_txtai.ipynb](examples/72_Parsing_the_stars_with_txtai.ipynb)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



This page explains how agents can use other agents as tools to solve complex problems through hierarchical delegation and specialization. This enables creating sophisticated agent teams where each agent focuses on a specific domain or capability.

For general agent concepts and architecture, see [Agent Architecture](#7.1). For information about individual agent tools and integrations, see [Tools and Integration](#7.2).

## Overview

Agent teams allow multiple agents to work together on complex tasks by designating some agents as tools for other agents. This creates a hierarchical structure where a coordinator agent delegates specialized subtasks to expert agents, each with their own reasoning capabilities and tool sets [src/python/txtai/agent/base.py:14-22]().

Unlike simple tool calling where an agent invokes static functions, agent teams provide each sub-agent with its own planning and reasoning engine. This enables sophisticated multi-step problem solving where different expertise domains collaborate autonomously [src/python/txtai/agent/tool/factory.py:64-104]().

## Agent-as-Tool Architecture

The following diagram bridges the natural language request space to the code entities that manage multi-agent orchestration.

**Multi-Agent Orchestration Flow**

```mermaid
graph TB
    subgraph "Coordinator [Agent]"
        CoordProcess["process: [CodeAgent] or [ToolCallingAgent]"]
        CoordRegistry["tools: dict of [Tool]"]
        CoordMem["memory: dict of [deque]"]
    end
    
    subgraph "Specialized Agent Tools"
        subgraph "Wiki Specialist [Agent]"
            WS_Tool["[EmbeddingsTool]"]
            WS_LLM["[LLM] Pipeline"]
        end
        
        subgraph "Web Specialist [Agent]"
            Web_Tool["[WebSearchTool]"]
            Web_LLM["[LLM] Pipeline"]
        end
    end
    
    User["__call__(text)"]
    
    User --> CoordProcess
    CoordProcess -->|Decide| CoordRegistry
    CoordRegistry -->|Invoke| WS_Tool
    WS_Tool -->|run loop| WS_LLM
    
    CoordRegistry -->|Invoke| Web_Tool
    Web_Tool -->|run loop| Web_LLM
    
    WS_LLM -->|Observation| CoordProcess
    Web_LLM -->|Observation| CoordProcess
    
    CoordProcess -->|Final Answer| User
```

Sources: [src/python/txtai/agent/base.py:14-65](), [src/python/txtai/agent/tool/factory.py:28-45](), [src/python/txtai/agent/tool/embeddings.py:1-40]()

## Registering Agents as Tools

Agents are registered as tools by providing a tool configuration dictionary. The `ToolFactory` handles the conversion of these configurations into executable `Tool` instances [src/python/txtai/agent/tool/factory.py:51-104]().

```python
from txtai import Agent

# Create specialized agent
websearcher = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=["websearch"],
)

# Create coordinator agent that uses websearcher as a tool
coordinator = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=[{
        "name": "websearcher",
        "description": "I run web searches for latest info",
        "target": websearcher
    }],
    max_steps=10
)
```

### Tool Configuration Fields

When an agent is used as a tool, it is wrapped in a `FunctionTool` or `Tool` instance. The following fields are used by the `ToolFactory` [src/python/txtai/agent/tool/factory.py:126-165]():

| Field | Description |
|:---|:---|
| `name` | The name the coordinator LLM uses to call the agent [src/python/txtai/agent/tool/function.py:23](). |
| `description` | Natural language instructions telling the coordinator when to use this specialist [src/python/txtai/agent/tool/function.py:24](). |
| `target` | The `Agent` instance or callable method to execute [src/python/txtai/agent/tool/function.py:27](). |

Sources: [src/python/txtai/agent/tool/factory.py:107-165](), [src/python/txtai/agent/tool/function.py:8-49](), [docs/agent/configuration.md:60-69]()

## Agentic RAG Patterns

Agentic RAG goes beyond standard retrieval by allowing the agent to iteratively search multiple databases, verify information, and synthesize complex answers [examples/67_Whats_new_in_txtai_8_0.ipynb:156-161]().

**Data Flow in Agentic RAG**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Compare populations of Boston and NY'"]
    end

    subgraph "Code Entity Space"
        A["[Agent] instance"]
        T1["[EmbeddingsTool] (Wikipedia)"]
        T2["[WebSearchTool] (Search Engine)"]
        L["[LLM] Pipeline"]
    end

    Req --> A
    A -->|Step 1: Planning| L
    L -->|Action: wikipedia| T1
    T1 -->|Observation| A
    A -->|Step 2: Verification| L
    L -->|Action: web_search| T2
    T2 -->|Observation| A
    A -->|Final Answer| Req
```

In this pattern, the `EmbeddingsTool` allows agents to interact with a `txtai` index as if it were a searchable knowledge base [src/python/txtai/agent/tool/embeddings.py:1-40]().

Sources: [src/python/txtai/agent/tool/factory.py:76-80](), [examples/67_Whats_new_in_txtai_8_0.ipynb:100-149](), [examples/69_Granting_autonomy_to_agents.ipynb:48-66]()

## Collaboration via Skills

Agents can also use "Skills" defined in Markdown files (`skill.md`). A `SkillTool` parses these files and provides them as a resource for the agent to answer specific domain questions [src/python/txtai/agent/tool/skill.py:10-32]().

```python
# Load a skill.md file as a tool
agent = Agent(
    tools=["path/to/skill.md"],
    llm="Qwen/Qwen3-4B-Instruct-2507"
)
```

The `SkillTool.load` method splits the file by `---` delimiters to extract YAML metadata and the Markdown content [src/python/txtai/agent/tool/skill.py:54-78]().

Sources: [src/python/txtai/agent/tool/skill.py:1-79](), [test/python/testagent.py:106-118]()

## Multi-Agent Communication Flow

When an agent calls another agent, the following sequence occurs:

1.  **Coordinator Planning**: The coordinator LLM selects the specialist agent tool based on its description [src/python/txtai/agent/tool/factory.py:142-144]().
2.  **Delegation**: The coordinator calls the specialist's `__call__` method [src/python/txtai/agent/base.py:67-81]().
3.  **Specialist Execution**: The specialist runs its own internal `ProcessFactory` loop (either `CodeAgent` or `ToolCallingAgent`) [src/python/txtai/agent/base.py:43-46]().
4.  **Observation**: The result of the specialist's final answer is returned to the coordinator as an "observation" [src/python/txtai/agent/base.py:91-97]().

Sources: [src/python/txtai/agent/base.py:43-97](), [src/python/txtai/agent/tool/factory.py:138-144]()

## Best Practices for Agent Teams

*   **Shared LLM Instances**: To save memory, pass the same LLM pipeline instance to multiple agents [docs/agent/configuration.md:42-50]().
*   **Memory Management**: Use the `session` parameter in `Agent.__call__` to maintain separate conversation threads across the team [src/python/txtai/agent/base.py:67-97]().
*   **Custom Instructions**: Use the `instructions` parameter to load an `agents.md` file that defines the persona and collaboration rules for the entire team [src/python/txtai/agent/base.py:124-142]().
*   **Max Steps**: Always set `max_steps` (or `max_iterations`) to prevent infinite loops in agent-to-agent delegation [src/python/txtai/agent/base.py:35-36]().

Sources: [src/python/txtai/agent/base.py:24-65](), [docs/agent/configuration.md:121-130](), [test/python/testagent.py:69-97]()

---

# Page: Application and API

# Application and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/customization.md](docs/api/customization.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/security.md](docs/api/security.md)
- [examples/54_API_Authorization_and_Authentication.ipynb](examples/54_API_Authorization_and_Authentication.ipynb)
- [examples/56_External_vectorization.ipynb](examples/56_External_vectorization.ipynb)
- [examples/74_OpenAI_Compatible_API.ipynb](examples/74_OpenAI_Compatible_API.ipynb)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)

</details>



This page provides a high-level overview of the Application and API layers in txtai. These layers provide a unified interface to the core components—Embeddings, Pipelines, Workflows, and Agents—through both Python and HTTP.

## Application Layer

The `Application` class is the primary entry point for using txtai in Python with a configuration-first approach. It encapsulates the lifecycle of all components, from initialization to execution.

*   **YAML Configuration**: Applications are typically defined using YAML, which specifies models, pipeline settings, and workflow definitions [src/python/txtai/app/base.py:20-25]().
*   **Component Initialization**: The class handles the complex order of operations required to resolve dependencies between pipelines (e.g., ensuring a `similarity` pipeline is available for a `rag` pipeline) [src/python/txtai/app/base.py:93-142]().
*   **Writable Index**: It manages write locks to ensure thread-safe updates to the underlying embeddings index [src/python/txtai/app/base.py:66-67]().

For details, see [Application Layer](#8.1).

## REST API

The txtai API is built on [FastAPI](https://github.com/tiangolo/fastapi) and extends the `Application` class to expose functionality over HTTP.

*   **FastAPI Implementation**: The API uses a lifespan mechanism to initialize the global `INSTANCE` of the application based on the `CONFIG` environment variable [src/python/txtai/api/application.py:75-91]().
*   **Endpoint Categories**: Functionality is modularized into routers, including `embeddings`, `pipelines`, `workflows`, and `agents` [src/python/txtai/api/application.py:93-108]().
*   **Uvicorn Deployment**: The API is designed to run with production-ready ASGI servers like Uvicorn [docs/api/index.md:70-76]().

For details, see [REST API](#8.2).

### API Component Relationship

The following diagram illustrates how the API layer bridges the web interface to the internal code entities.

```mermaid
graph TD
    subgraph "Web/Network Space"
        HTTPRequest["HTTP Request"]
        FastAPIApp["fastapi.FastAPI<br>(src/python/txtai/api/application.py)"]
    end

    subgraph "Code Entity Space"
        APIInstance["txtai.api.base.API<br>(Global INSTANCE)"]
        AppInstance["txtai.app.base.Application"]
        
        subgraph "Routers"
            EmbedRouter["txtai.api.routers.embeddings.router"]
            WorkRouter["txtai.api.routers.workflow.router"]
        end
        
        subgraph "Core Engines"
            EmbedEngine["txtai.embeddings.Embeddings"]
            WorkflowEngine["txtai.workflow.Workflow"]
        end
    end

    HTTPRequest --> FastAPIApp
    FastAPIApp --> EmbedRouter
    FastAPIApp --> WorkRouter
    
    EmbedRouter --> APIInstance
    WorkRouter --> APIInstance
    
    APIInstance --"extends"--> AppInstance
    AppInstance --> EmbedEngine
    AppInstance --> WorkflowEngine
```
Sources: [src/python/txtai/api/application.py:134](), [src/python/txtai/api/base.py:12](), [src/python/txtai/api/routers/embeddings.py:20](), [src/python/txtai/app/base.py:19]()

## OpenAI Compatibility and MCP

To ensure interoperability with the broader AI ecosystem, txtai supports industry-standard protocols.

*   **OpenAI Compatibility**: By setting `openai: True` in the configuration, txtai exposes endpoints that mimic the OpenAI API, such as `/v1/chat/completions` and `/v1/embeddings` [examples/74_OpenAI_Compatible_API.ipynb:28-29]().
*   **Model Context Protocol (MCP)**: txtai integrates with the Model Context Protocol via `FastApiMCP`, allowing txtai tools to be used by MCP-compliant agents and IDEs [src/python/txtai/api/application.py:118-120]().

For details, see [OpenAI Compatibility and MCP](#8.3).

## Clustering and Sharding

For large-scale deployments, the `Cluster` class allows distributing an embeddings index across multiple physical nodes (shards).

*   **Sharding Strategy**: Documents are distributed across shards using `zlib.adler32` hashing of the document ID to ensure consistent placement [src/python/txtai/api/cluster.py:185-208]().
*   **Async Aggregation**: The cluster manager performs asynchronous HTTP requests to all shards and aggregates results using the `Aggregate` utility to merge scores and metadata [src/python/txtai/api/cluster.py:38-40, 210-221]().

For details, see [Clustering and Sharding](#8.4).

## Security and Authentication

The API layer provides several hooks for securing production deployments.

*   **Token Authorization**: A built-in `Authorization` dependency can be enabled via the `TOKEN` environment variable to enforce Bearer token checks [src/python/txtai/api/application.py:39-42]().
*   **Extensions and Dependencies**: Custom logic can be injected into the FastAPI app using the `EXTENSIONS` and `DEPENDENCIES` environment variables, allowing for custom OIDC or OAuth2 integrations [src/python/txtai/api/application.py:44-50, 109-116]().

For details, see [Security and Authentication](#8.5).

## Language Bindings

While the REST API uses standard JSON, txtai provides official client libraries to make integration seamless across different stacks.

| Language | Client Repository |
| :--- | :--- |
| **Python** | [neuml/txtai.py](https://github.com/neuml/txtai.py) |
| **JavaScript** | [neuml/txtai.js](https://github.com/neuml/txtai.js) |
| **Java** | [neuml/txtai.java](https://github.com/neuml/txtai.java) |
| **Rust** | [neuml/txtai.rs](https://github.com/neuml/txtai.rs) |
| **Go** | [neuml/txtai.go](https://github.com/neuml/txtai.go) |

Sources: [docs/api/index.md:113-122]()

### API Invocation Flow

The following diagram shows the sequence of a search request from a language binding through the API to the cluster.

```mermaid
sequenceDiagram
    participant Client as "txtai.js / txtai.rs Client"
    participant API as "txtai.api.base.API"
    participant Cluster as "txtai.api.cluster.Cluster"
    participant Shard as "Shard Node (API Instance)"

    Client->>API: GET /search?query=...
    API->>Cluster: search(query, limit, ...)
    Note over Cluster: shard() calculates adler32(id)
    Cluster->>Shard: GET [shard_url]/search
    Shard-->>Cluster: JSON Results
    Cluster->>Cluster: aggregate(results)
    Cluster-->>API: Combined List
    API-->>Client: HTTP 200 (JSON)
```
Sources: [src/python/txtai/api/base.py:28-43](), [src/python/txtai/api/cluster.py:41-80](), [src/python/txtai/api/cluster.py:185-208]()

For details, see [Language Bindings](#8.6).

---

# Page: Application Layer

# Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/configuration.md](docs/api/configuration.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/indexing.md](docs/embeddings/indexing.md)
- [docs/embeddings/query.md](docs/embeddings/query.md)
- [docs/workflow/index.md](docs/workflow/index.md)
- [examples/24_Whats_new_in_txtai_4_0.ipynb](examples/24_Whats_new_in_txtai_4_0.ipynb)
- [examples/workflow_quickstart.py](examples/workflow_quickstart.py)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [src/python/txtai/embeddings/index/configuration.py](src/python/txtai/embeddings/index/configuration.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)

</details>



The Application layer is the high-level orchestration engine of txtai. It provides a unified interface to define, configure, and execute complex AI systems comprising embeddings databases, pipelines, workflows, and agents through a single YAML configuration or Python object.

## The Application Class

The `Application` class is the central entity that manages the lifecycle of all txtai components. It handles configuration parsing, component initialization in the correct dependency order, and provides a simplified API for interacting with the underlying subsystems.

### Component Initialization Order
When an `Application` is instantiated, it follows a strict internal sequence to ensure that dependencies (like a pipeline required by a workflow) are available before the dependent component is created.

1.  **Configuration Loading**: Reads YAML from a file path or string via `Application.read` [src/python/txtai/app/base.py:25-52]().
2.  **Pipeline Creation**: Initializes all defined pipelines. It uses a dependency resolution sort to ensure base pipelines are created before aggregate ones (e.g., `similarity` before `rag`) [src/python/txtai/app/base.py:93-142]().
3.  **Workflow Creation**: Initializes workflows and resolves task actions to the previously created pipelines or internal methods [src/python/txtai/app/base.py:144-178]().
4.  **Agent Creation**: Initializes autonomous agents, resolving their LLM and tool dependencies [src/python/txtai/app/base.py:179-202]().
5.  **Embeddings Initialization**: Loads or creates the embeddings index, applying any configuration overrides [src/python/txtai/app/base.py:204-239]().

**Sources:** [src/python/txtai/app/base.py:19-83](), [src/python/txtai/app/base.py:93-112]()

### System Orchestration Diagram
This diagram shows how the `Application` class bridges the "Natural Language Space" (YAML/Queries) to the "Code Entity Space" (Class Instances).

```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        YAML["YAML Configuration"]
        Query["Search Query"]
    end

    subgraph "Application Layer (Code Entity Space)"
        App["Application [src/python/txtai/app/base.py]"]
        Config["self.config [dict]"]
        Lock["self.lock [RLock]"]
    end

    subgraph "Component Space"
        Pipe["PipelineFactory [src/python/txtai/pipeline/factory.py]"]
        Work["WorkflowFactory [src/python/txtai/workflow/factory.py]"]
        Embed["Embeddings [src/python/txtai/embeddings/base.py]"]
        Agent["Agent [src/python/txtai/agent/base.py]"]
    end

    YAML -->|Parsed by Application.read| App
    App -->|Initializes| Pipe
    App -->|Initializes| Work
    App -->|Initializes| Embed
    App -->|Initializes| Agent
    Query -->|App.search| Embed
```
**Sources:** [src/python/txtai/app/base.py:19-83](), [src/python/txtai/api/base.py:12-25]()

## YAML Configuration

The Application layer uses a "YAML-first" approach. The configuration structure maps directly to the initialization parameters of the underlying classes.

| Key | Description | Implementation Detail |
| :--- | :--- | :--- |
| `embeddings` | Configuration for the vector database | Passed to `Embeddings(**config)` [src/python/txtai/app/base.py:213-239]() |
| `workflow` | Task orchestration definitions | Created via `WorkflowFactory` [src/python/txtai/app/base.py:144-178]() |
| `agent` | Autonomous agent definitions | Created via `Agent(**config)` [src/python/txtai/app/base.py:179-202]() |
| `writable` | Boolean flag for index access | If False, prevents `add/index/upsert` [src/python/txtai/app/base.py:241-252]() |
| `path` | Local or cloud path for the index | Used in `Embeddings.exists` check [src/python/txtai/app/base.py:219-239]() |

**Sources:** [docs/api/configuration.md:1-115](), [src/python/txtai/app/base.py:105-142]()

## Pipeline Dependency Resolution

The `Application` class implements logic to resolve references between pipelines. For instance, if a `rag` pipeline is defined, it often needs a `similarity` (Embeddings) instance or an `extractor` pipeline.

*   **Automatic Sorting**: Pipelines are sorted so that `similarity`, `extractor`, `rag`, and `reranker` are initialized after their potential dependencies [src/python/txtai/app/base.py:110-111]().
*   **Placeholder Injection**: If a pipeline config contains the key `application`, the `Application` instance injects a reference to itself into the pipeline [src/python/txtai/app/base.py:119-120]().
*   **Reference Resolution**: The `createpipelines` method looks up strings in the config that match other pipeline keys and replaces them with the actual initialized pipeline objects [src/python/txtai/app/base.py:128-137]().

**Sources:** [src/python/txtai/app/base.py:93-142]()

## Writable Index Concept

The Application layer enforces a "Writable" vs "Read-Only" state. This is critical for production deployments where search nodes should not be allowed to modify the index.

*   **ReadOnlyError**: If `writable` is set to `False` in the configuration, any call to `add`, `index`, `upsert`, `delete`, or `reindex` will raise a `ReadOnlyError` [src/python/txtai/app/base.py:241-252]().
*   **Concurrency**: The `Application` class maintains an `RLock` (`self.lock`) to ensure that only a single thread can perform update operations on the embeddings index at any given time [src/python/txtai/app/base.py:67](), [src/python/txtai/app/base.py:285-288]().

**Sources:** [src/python/txtai/app/base.py:67](), [src/python/txtai/app/base.py:241-252](), [docs/api/configuration.md:31-36]()

## API Integration

The `API` class (defined in `txtai.api.base`) extends the `Application` class to add web-service capabilities, specifically clustering and request-based parameter parsing.

### Data Flow: API to Application
The following diagram traces a search request from the REST entry point through the API layer down to the core Application logic.

```mermaid
sequenceDiagram
    participant C as Client (HTTP)
    participant R as router [src/python/txtai/api/routers/embeddings.py]
    participant API as API [src/python/txtai/api/base.py]
    participant APP as Application [src/python/txtai/app/base.py]
    participant E as Embeddings [src/python/txtai/embeddings/base.py]

    C->>R: GET /search?query=...
    R->>API: search(query, request)
    Note over API: Parses 'limit' and 'weights' from request.query_params
    API->>APP: super().search(query, limit, ...)
    APP->>E: self.embeddings.search(query, limit, ...)
    E-->>C: Returns Results
```
**Sources:** [src/python/txtai/api/routers/embeddings.py:23-48](), [src/python/txtai/api/base.py:12-43](), [src/python/txtai/app/base.py:382-404]()

### Clustering and Sharding
The `API` class can wrap a `Cluster` object. If `cluster` is defined in the configuration, the `API` overrides methods like `search`, `add`, and `index` to distribute operations across multiple shards instead of executing them locally [src/python/txtai/api/base.py:22-25](), [src/python/txtai/api/base.py:40-43]().

**Sources:** [src/python/txtai/api/base.py:12-25](), [src/python/txtai/api/cluster.py:16-40]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/factory.py](src/python/txtai/api/factory.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/api/routers/extractor.py](src/python/txtai/api/routers/extractor.py)
- [src/python/txtai/api/routers/labels.py](src/python/txtai/api/routers/labels.py)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/api/routers/segmentation.py](src/python/txtai/api/routers/segmentation.py)
- [src/python/txtai/api/routers/similarity.py](src/python/txtai/api/routers/similarity.py)
- [src/python/txtai/api/routers/summary.py](src/python/txtai/api/routers/summary.py)
- [src/python/txtai/api/routers/textractor.py](src/python/txtai/api/routers/textractor.py)
- [src/python/txtai/api/routers/transcription.py](src/python/txtai/api/routers/transcription.py)
- [src/python/txtai/api/routers/translation.py](src/python/txtai/api/routers/translation.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)

</details>



The REST API provides HTTP access to txtai functionality through a FastAPI-based web service. This page covers the FastAPI implementation, router architecture, endpoint organization, and the lifespan startup mechanism.

## Architecture Overview

The REST API is built on FastAPI and extends the `Application` class via the `API` class to add web service capabilities. The architecture supports dynamic router registration, custom dependencies, and extensibility through plugins.

```mermaid
graph TB
    subgraph "API Service Startup"
        ENV["Environment Variables<br/>CONFIG, API_CLASS<br/>TOKEN, DEPENDENCIES<br/>EXTENSIONS"]
        create["create()<br/>FastAPI instantiation"]
        lifespan["lifespan()<br/>Application initialization"]
    end
    
    subgraph "Application Instance"
        APIClass["API class<br/>txtai.api.base.API"]
        AppClass["Application class<br/>txtai.app.base.Application"]
    end
    
    subgraph "Router Registration"
        apirouters["apirouters()<br/>Router discovery"]
        EmbeddingsRouter["embeddings.router<br/>APIRouter"]
        WorkflowRouter["workflow.router<br/>APIRouter"]
        PipelineRouter["pipeline.router<br/>APIRouter"]
    end
    
    subgraph "Request Processing"
        Dependencies["Dependencies<br/>Authorization, Custom"]
        EncodingRoute["EncodingAPIRoute<br/>Custom serialization"]
        ResponseFactory["ResponseFactory<br/>Content negotiation"]
    end
    
    subgraph "Endpoints"
        SearchEndpoint["/search<br/>GET"]
        BatchSearchEndpoint["/batchsearch<br/>POST"]
        AddEndpoint["/add<br/>POST"]
        IndexEndpoint["/index<br/>GET"]
    end
    
    ENV --> create
    create --> lifespan
    lifespan --> APIClass
    APIClass --> AppClass
    
    lifespan --> apirouters
    apirouters --> EmbeddingsRouter
    apirouters --> WorkflowRouter
    apirouters --> PipelineRouter
    
    EmbeddingsRouter --> SearchEndpoint
    EmbeddingsRouter --> BatchSearchEndpoint
    EmbeddingsRouter --> AddEndpoint
    EmbeddingsRouter --> IndexEndpoint
    
    create --> Dependencies
    EmbeddingsRouter --> EncodingRoute
    EncodingRoute --> ResponseFactory
    
    Dependencies --> SearchEndpoint
```

**Diagram: FastAPI Service Architecture**

The API service initializes through a multi-stage process: environment configuration, FastAPI application creation, lifespan handler execution, and dynamic router registration based on the YAML configuration.

Sources: [src/python/txtai/api/application.py:1-135](), [src/python/txtai/api/base.py:1-160]()

## FastAPI Application Creation

The FastAPI application is created through the `create()` function [src/python/txtai/api/application.py:31-53](), which instantiates FastAPI with global dependencies and a lifespan handler.

### Application Factory

The `create()` function sets up the FastAPI instance with dependencies based on environment variables:

| Component | Environment Variable | Purpose |
|-----------|---------------------|---------|
| Token Authorization | `TOKEN` | Enables `Authorization` dependency [src/python/txtai/api/application.py:40-42]() |
| Custom Dependencies | `DEPENDENCIES` | List of class paths loaded via `APIFactory.get()` [src/python/txtai/api/application.py:45-50]() |
| Application Config | `CONFIG` | Path to YAML configuration file [src/python/txtai/api/application.py:87]() |
| API Class | `API_CLASS` | Custom API class (defaults to `API`) [src/python/txtai/api/application.py:90-91]() |
| Extensions | `EXTENSIONS` | Custom FastAPI router modifiers [src/python/txtai/api/application.py:110-115]() |

### Lifespan Handler

The `lifespan()` function [src/python/txtai/api/application.py:75-123]() manages the application lifecycle. It executes during FastAPI startup and handles:

1.  **Configuration Loading**: Reads YAML from `CONFIG` via `Application.read()` [src/python/txtai/api/application.py:87]().
2.  **API Instance Creation**: Instantiates the global `INSTANCE` using `APIFactory.create()` or the default `API` class [src/python/txtai/api/application.py:91]().
3.  **Router Discovery**: Calls `apirouters()` to find all available routers in the `txtai.api` module [src/python/txtai/api/application.py:94]().
4.  **Conditional Registration**: Includes routers only if corresponding config sections exist in the YAML [src/python/txtai/api/application.py:97-99]().
5.  **Special Cases**: Automatically includes the embeddings router for clusters [src/python/txtai/api/application.py:102-103]() and similarity routers for embeddings [src/python/txtai/api/application.py:106-107]().
6.  **MCP Integration**: Mounts `FastApiMCP` if `mcp` is enabled in the configuration [src/python/txtai/api/application.py:118-120]().

Sources: [src/python/txtai/api/application.py:75-123]()

## API Class and Clustering

The `API` class [src/python/txtai/api/base.py:12-160]() extends the core `Application` to add web service capabilities, particularly clustering support and request parameter handling.

### Class Hierarchy

```mermaid
classDiagram
    class Application {
        +config: dict
        +embeddings: Embeddings
        +pipelines: dict
        +workflows: dict
        +agents: dict
        +search(query, limit, ...)
        +batchsearch(queries, ...)
        +add(documents)
    }
    
    class API {
        +cluster: Cluster
        +search(query, ..., request)
        +batchsearch(queries, ...)
        +add(documents)
        +limit(limit)
        +weights(weights)
    }
    
    class Cluster {
        +shards: list
        +search(query, ...)
        +batchsearch(queries, ...)
        +add(documents)
        +shard(documents)
    }
    
    Application <|-- API
    API --> Cluster : uses if config.cluster
```

**Diagram: API Class Hierarchy**

Sources: [src/python/txtai/api/base.py:12-25](), [src/python/txtai/api/cluster.py:16-40]()

### Clustering Logic

If `cluster` is defined in the configuration, the `API` class instantiates a `Cluster` [src/python/txtai/api/base.py:24-25](). Operations like `search`, `add`, and `delete` are then delegated to the cluster, which aggregates results from multiple shards:

*   **Search**: Aggregates results from shards and applies `Aggregate` functions [src/python/txtai/api/cluster.py:72-80]().
*   **Add**: Shards documents using `zlib.adler32` on the document ID to determine target shards [src/python/txtai/api/cluster.py:197-205]().
*   **Batch Search**: Executes searches across shards asynchronously and merges results per query [src/python/txtai/api/cluster.py:113-125]().

Sources: [src/python/txtai/api/base.py:40-43](), [src/python/txtai/api/cluster.py:41-208]()

## Router System

Routers organize endpoints by category. Each router is an `APIRouter` instance using `EncodingAPIRoute` [src/python/txtai/api/routers/embeddings.py:20]() for specialized serialization.

### Embeddings Router

The embeddings router [src/python/txtai/api/routers/embeddings.py]() provides the primary interface for vector database operations.

| Endpoint | Method | Key Function Called | Purpose |
| :--- | :--- | :--- | :--- |
| `/search` | GET | `application.get().search()` | Semantic search with SQL support [src/python/txtai/api/routers/embeddings.py:23-47]() |
| `/batchsearch` | POST | `application.get().batchsearch()` | Multiple queries in one request [src/python/txtai/api/routers/embeddings.py:51-87]() |
| `/add` | POST | `application.get().add()` | Batch document indexing [src/python/txtai/api/routers/embeddings.py:90-103]() |
| `/addimage` | POST | `application.get().addobject()` | Image indexing via `PIL.Image.open` [src/python/txtai/api/routers/embeddings.py:126-144]() |
| `/index` | GET | `application.get().index()` | Finalize index building [src/python/txtai/api/routers/embeddings.py:147-157]() |
| `/explain` | POST | `application.get().explain()` | Token importance scores [src/python/txtai/api/routers/embeddings.py:217-230]() |

### Pipeline and Workflow Routers

*   **Pipelines**: Each configured pipeline (e.g., `segmentation`, `translation`) has its own router. For example, the segmentation router calls `application.get().pipeline("segmentation", ...)` [src/python/txtai/api/routers/segmentation.py:27]().
*   **Workflows**: The workflow router executes named workflows by calling the `workflow()` method on the global API instance.

## Request and Response Handling

### Custom Serialization

The API uses `jsonable_encoder` with a `custom_encoder` [src/python/txtai/api/routers/embeddings.py:41-43]() to handle complex types:
*   **Bytes/BytesIO**: Passed through for binary responses.
*   **PIL.Image**: Handled for image processing.
*   **Graph**: Converted via `savedict()` [src/python/txtai/api/routers/embeddings.py:42]().

The `ResponseFactory` [src/python/txtai/api/responses.py]() creates the final response based on the request's `Accept` header, supporting JSON and MessagePack.

### Error Handling

The API translates internal errors into standard HTTP status codes. For instance, attempting to modify a read-only index triggers a `ReadOnlyError`, which the router catches to raise a `HTTPException` with status `403` [src/python/txtai/api/routers/embeddings.py:101-102]().

Sources: [src/python/txtai/api/routers/embeddings.py:38-47](), [src/python/txtai/api/routers/embeddings.py:99-102]()

---

# Page: OpenAI Compatibility and MCP

# OpenAI Compatibility and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/customization.md](docs/api/customization.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/security.md](docs/api/security.md)
- [examples/54_API_Authorization_and_Authentication.ipynb](examples/54_API_Authorization_and_Authentication.ipynb)
- [examples/56_External_vectorization.ipynb](examples/56_External_vectorization.ipynb)
- [examples/74_OpenAI_Compatible_API.ipynb](examples/74_OpenAI_Compatible_API.ipynb)
- [test/python/testapi/testencoding.py](test/python/testapi/testencoding.py)
- [test/python/testapi/testopenai.py](test/python/testapi/testopenai.py)

</details>



This page explains txtai's integration with the OpenAI API specification and the Model Context Protocol (MCP). These features allow standard AI clients and tool-based ecosystems to interface directly with txtai services, leveraging its capabilities for local inference, RAG pipelines, and autonomous agents.

## Purpose and Scope

The API layer in txtai is built on **FastAPI** and provides a translation interface between external specifications and txtai's native components [docs/api/index.md:1-6](). 

- **OpenAI Compatibility**: Maps standard endpoints like `/v1/chat/completions` and `/v1/embeddings` to txtai's `LLM`, `RAG`, and `Embeddings` components [examples/74_OpenAI_Compatible_API.ipynb:7-13]().
- **Model Context Protocol (MCP)**: Provides a standardized way for LLMs to interact with txtai as a tool provider, enabling seamless integration with MCP-compatible clients [docs/api/index.md:123-124]().

Sources: [docs/api/index.md:1-6](), [docs/api/index.md:123-124](), [examples/74_OpenAI_Compatible_API.ipynb:7-13]()

## Configuration

To enable these features, the `openai` and `mcp` flags must be set to `True` in the application YAML configuration [examples/74_OpenAI_Compatible_API.ipynb:27-30]().

```yaml
# Enable OpenAI and MCP compatibility
openai: True
mcp: True

# Component configuration
embeddings:
  path: sentence-transformers/nli-mpnet-base-v2
  content: True

rag:
  path: Qwen/Qwen2.5-7B-Instruct
  output: flatten
  system: You are a helpful assistant.
```

The service is typically started using `uvicorn` pointing to the `txtai.api:app` entry point [docs/api/index.md:70-74]().

Sources: [docs/api/index.md:70-74](), [examples/74_OpenAI_Compatible_API.ipynb:27-30]()

## OpenAI Compatibility Architecture

The compatibility layer routes requests based on the `model` parameter provided in the client request. This allows a single endpoint to serve multiple txtai components [examples/74_OpenAI_Compatible_API.ipynb:84-86]().

```mermaid
graph TD
    subgraph "Client Space"
        OAI_Client["OpenAI SDK Client"]
    end

    subgraph "txtai.api:app (FastAPI)"
        V1_Chat["/v1/chat/completions"]
        V1_Embed["/v1/embeddings"]
        V1_Audio["/v1/audio/speech"]
    end

    subgraph "Routing Logic (Model Param)"
        direction TB
        R_RAG["model='rag'"]
        R_LLM["model='llm'"]
        R_Embed["model='embeddings'"]
        R_Agent["model='agent-name'"]
    end

    subgraph "txtai.app.Application"
        RAG_Pipe["txtai.pipeline.RAG"]
        LLM_Pipe["txtai.pipeline.LLM"]
        Embed_DB["txtai.embeddings.Embeddings"]
        Agent_Sys["txtai.agent.Agent"]
    end

    OAI_Client --> V1_Chat
    OAI_Client --> V1_Embed
    
    V1_Chat --> R_RAG --> RAG_Pipe
    V1_Chat --> R_LLM --> LLM_Pipe
    V1_Chat --> R_Agent --> Agent_Sys
    
    V1_Embed --> R_Embed --> Embed_DB
```

**Diagram: OpenAI Request Routing to Code Entities**

Sources: [docs/api/index.md:73](), [examples/74_OpenAI_Compatible_API.ipynb:107-121](), [examples/74_OpenAI_Compatible_API.ipynb:149-155]()

### Chat Completions Endpoint

The `/v1/chat/completions` endpoint supports text and vision models, as well as complex RAG logic [examples/74_OpenAI_Compatible_API.ipynb:82-88]().

| Model Parameter | txtai Component | Logic |
| :--- | :--- | :--- |
| `rag` | `RAG` Pipeline | Performs search, builds context, and generates answer [examples/74_OpenAI_Compatible_API.ipynb:114-119](). |
| `llm` | `LLM` Pipeline | Direct model inference (supports vision/multimodal) [examples/74_OpenAI_Compatible_API.ipynb:183-194](). |
| `embeddings` | `Embeddings` | Returns search results directly as a chat response [examples/74_OpenAI_Compatible_API.ipynb:149-155](). |
| `<agent>` | `Agent` | Runs an autonomous agent loop and returns the final answer [test/python/testapi/testopenai.py:107-112](). |
| `<workflow>` | `Workflow` | Executes a named workflow with the user message as input [test/python/testapi/testopenai.py:154-159](). |

Sources: [examples/74_OpenAI_Compatible_API.ipynb:114-119](), [examples/74_OpenAI_Compatible_API.ipynb:149-155](), [examples/74_OpenAI_Compatible_API.ipynb:183-194](), [test/python/testapi/testopenai.py:107-112](), [test/python/testapi/testopenai.py:154-159]()

### Embeddings Endpoint

The `/v1/embeddings` endpoint interfaces with the `Vectors` model configured within the `Embeddings` database [test/python/testapi/testopenai.py:163-170](). It returns high-dimensional vectors in the standard OpenAI response format.

Sources: [test/python/testapi/testopenai.py:163-170]()

## Model Context Protocol (MCP) Integration

The Model Context Protocol (MCP) allows txtai to act as a tool server for LLMs. This enables external models to call txtai functions like `search`, `workflow`, or `agent` execution as if they were local tools.

### MCP Data Flow

```mermaid
sequenceDiagram
    participant Host as MCP Host (e.g. Claude Desktop)
    participant API as txtai.api.API
    participant App as txtai.app.Application
    participant Tool as txtai.agent.Agent / Pipeline

    Host->>API: List Tools
    API-->>Host: [search, workflow, agent, etc.]
    
    Host->>API: Call Tool (name="search", args={"query": "..."})
    API->>App: app.search(query)
    App->>Tool: Execute logic
    Tool-->>App: Results
    App-->>API: Data
    API-->>Host: ToolResponse (JSON)
```

**Diagram: MCP Tool Interaction Flow**

Sources: [docs/api/index.md:123-124](), [test/python/testapi/testopenai.py:27-30]()

## Security and Authorization

Both OpenAI and MCP endpoints respect the txtai API security model. If a `TOKEN` is configured, clients must provide it in the `Authorization` header [docs/api/security.md:13-16]().

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="your-txtai-token", # Maps to Bearer token
)
```

The API also supports:
- **TLS/HTTPS**: Recommended via a proxy like NGINX or direct Uvicorn SSL config [docs/api/security.md:5-11]().
- **Custom Dependencies**: Logic can be injected via the `dependencies` configuration to handle custom authentication or request logging [docs/api/customization.md:17-21]().

Sources: [docs/api/customization.md:17-21](), [docs/api/security.md:5-11](), [docs/api/security.md:13-16](), [examples/74_OpenAI_Compatible_API.ipynb:107-112]()

## Implementation Details

The API utilizes `TestClient` and `FastAPI` to manage the request lifecycle. Key classes involved in the response generation include:

- `txtai.api.application`: The module responsible for creating the FastAPI `app` instance and managing the lifespan [test/python/testapi/testopenai.py:13-14]().
- `txtai.api.responses.JSONEncoder`: Handles the serialization of complex objects (like NumPy arrays or PIL Images) into JSON-compatible formats for the API [test/python/testapi/testencoding.py:20-21]().
- `txtai.api.API`: The base class that can be extended to provide custom endpoints via the `API_CLASS` environment variable [test/python/testapi/testopenai.py:64]().

Sources: [test/python/testapi/testencoding.py:20-21](), [test/python/testapi/testopenai.py:13-14](), [test/python/testapi/testopenai.py:64]()

---

# Page: Clustering and Sharding

# Clustering and Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)

</details>



This page details the cluster architecture in txtai, which enables distributing embeddings across multiple shards for horizontal scaling. It covers the `Cluster` class implementation, document sharding logic, and asynchronous result aggregation.

## Cluster Architecture

The cluster architecture allows a single logical `Embeddings` instance to be backed by multiple remote API instances (shards). A coordinator node (the `API` instance with a cluster configuration) receives requests and delegates them to these shards.

### System Component Mapping

The following diagram bridges the natural language concepts of a distributed system to the specific code entities in the `txtai` codebase.

```mermaid
graph TD
    subgraph "Coordinator Node (Code Entity Space)"
        A["API (txtai.api.base)"] -- "owns" --> B["Cluster (txtai.api.cluster)"]
        B -- "uses" --> C["Aggregate (txtai.database.sql)"]
    end

    subgraph "Network Layer"
        B -- "aiohttp calls" --> D["HTTP Endpoints"]
    end

    subgraph "Shard Nodes (Code Entity Space)"
        D --> E["Embeddings Router (txtai.api.routers.embeddings)"]
        E --> F["Application (txtai.app.base)"]
        F --> G["Embeddings (txtai.embeddings.base)"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
```
Sources: [src/python/txtai/api/base.py:12-25](), [src/python/txtai/api/cluster.py:16-40](), [src/python/txtai/api/routers/embeddings.py:23-48]()

## The Cluster Class

The `Cluster` class is the core engine for distributed operations. It mimics the `Embeddings` interface but translates calls into asynchronous HTTP requests across the defined shard URLs.

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `__init__` | Initialization | Loads shard URLs from config and initializes `Aggregate` [src/python/txtai/api/cluster.py:22-40]() |
| `search` | Distributed Search | Queries all shards, flattens results, and applies SQL aggregation [src/python/txtai/api/cluster.py:41-80]() |
| `add` | Sharded Indexing | Distributes documents to specific shards based on ID hashing [src/python/txtai/api/cluster.py:127-135]() |
| `execute` | Async Transport | Manages the `asyncio` event loop and `aiohttp` sessions [src/python/txtai/api/cluster.py:210-233]() |

Sources: [src/python/txtai/api/cluster.py:16-295]()

## Document Sharding Logic

To ensure data consistency (e.g., an update to document `X` always hits the shard containing document `X`), txtai uses a deterministic sharding algorithm in `Cluster.shard`.

### Sharding Flow

```mermaid
flowchart TD
    DOC["Input Document"] --> ID_CHECK{"Does it have an 'id'?"}
    ID_CHECK -- "No" --> RANDOM["Generate random integer"]
    ID_CHECK -- "Yes" --> TYPE_CHECK{"Is ID a string?"}
    
    TYPE_CHECK -- "Yes" --> ADLER["zlib.adler32(uid.encode('utf-8'))"]
    TYPE_CHECK -- "No" --> DIRECT["Use numeric ID"]
    
    RANDOM --> MODULO["Value % len(shards)"]
    ADLER --> MODULO
    DIRECT --> MODULO
    
    MODULO --> ASSIGN["Assign to Shard Index"]
```

The use of `zlib.adler32` provides a fast, checksum-based hash to convert string identifiers into integers suitable for modulo operations [src/python/txtai/api/cluster.py:197-201](). If no ID is provided, a random shard is selected to maintain balance [src/python/txtai/api/cluster.py:202-204]().

Sources: [src/python/txtai/api/cluster.py:185-208]()

## Async Result Aggregation

Search operations in a cluster are inherently parallel. The `Cluster` class utilizes `asyncio` to query all shards simultaneously, minimizing the latency impact of distributed architecture.

### Search Data Flow

1.  **Request Construction**: The coordinator builds the query URL, including parameters like `limit`, `weights`, and `index` [src/python/txtai/api/cluster.py:59-70]().
2.  **Parallel Execution**: `Cluster.execute` triggers concurrent GET/POST requests [src/python/txtai/api/cluster.py:73]().
3.  **Result Merging**: Individual lists from shards are extended into a single master list [src/python/txtai/api/cluster.py:74]().
4.  **SQL Aggregation**: The `Aggregate` class processes the combined results. This is critical for SQL functions like `count(*)`, `min()`, or `avg()` which must be recalculated across the global dataset [src/python/txtai/api/cluster.py:77]().
5.  **Final Sorting/Limiting**: Results are sorted by score (or SQL order) and sliced to the requested `limit` [src/python/txtai/api/cluster.py:80]().

Sources: [src/python/txtai/api/cluster.py:41-80](), [src/python/txtai/api/cluster.py:235-295]()

## Cluster Configuration

Clustering is enabled via the `cluster` key in the YAML configuration. The `API` class checks for this key during initialization.

```yaml
# Coordinator Configuration
cluster:
  shards:
    - http://127.0.0.1:8002
    - http://127.0.0.1:8003
```

When `cluster` is present, the `API` instance (defined in `txtai.api.base`) wraps its standard methods (search, add, index, etc.) to call the `Cluster` instance instead of its own local `Application` methods [src/python/txtai/api/base.py:22-25](), [src/python/txtai/api/base.py:40-41]().

Sources: [src/python/txtai/api/base.py:19-120](), [test/python/testapi/testcluster.py:20-25]()

## Aggregation of SQL Functions

When performing SQL queries across a cluster, the coordinator must merge partial aggregates. For example, a `count(*)` from two shards (12 and 16) must return `28`.

The `Cluster` uses the `Aggregate` class from `txtai.database.sql` to handle this logic:
-   **Summation**: Used for `count(*)` [test/python/testapi/testcluster.py:229-231]().
-   **Min/Max**: Evaluated across all shard responses [test/python/testapi/testcluster.py:49-51]().
-   **Averages**: Recalculated based on partial sums and counts [test/python/testapi/testcluster.py:230]().

Sources: [src/python/txtai/api/cluster.py:39](), [src/python/txtai/api/cluster.py:77](), [test/python/testapi/testcluster.py:33-55]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/customization.md](docs/api/customization.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/security.md](docs/api/security.md)
- [examples/54_API_Authorization_and_Authentication.ipynb](examples/54_API_Authorization_and_Authentication.ipynb)
- [examples/56_External_vectorization.ipynb](examples/56_External_vectorization.ipynb)
- [examples/74_OpenAI_Compatible_API.ipynb](examples/74_OpenAI_Compatible_API.ipynb)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)

</details>



This page documents the security and authentication features available in the txtai API service. It covers token-based authorization, custom dependencies for authentication/middleware, TLS configuration, and the extension system for injecting custom FastAPI routers.

Sources: [docs/api/security.md:1-34](), [docs/api/index.md:1-135]()

## Security Architecture

The txtai API is built on FastAPI and extends the core `Application` class. Security is implemented through FastAPI's dependency injection system and a lifespan initialization process that can dynamically inject routers and extensions.

### Data Flow and Code Entities

The following diagram bridges the natural language concepts of security to the specific code entities in the `txtai.api` package.

**Security and Route Injection Flow**
```mermaid
graph TD
    subgraph "FastAPI Entry"
        APP["application.app (FastAPI)"]
        CREATE["application.create()"]
    end

    subgraph "Security Logic"
        AUTH_DEP["authorization.Authorization"]
        CUSTOM_DEP["APIFactory.get(dep)"]
    end

    subgraph "Route Management"
        LIFESPAN["application.lifespan"]
        ROUTERS["application.apirouters()"]
        EXT["APIFactory.get(extension)"]
    end

    CREATE -->|"Injects TOKEN"| AUTH_DEP
    CREATE -->|"Injects DEPENDENCIES"| CUSTOM_DEP
    APP -->|"Uses"| LIFESPAN
    LIFESPAN -->|"Loads"| ROUTERS
    LIFESPAN -->|"Executes"| EXT
    
    subgraph "Routers"
        EMB_R["routers.embeddings.router"]
        PIPE_R["routers.pipelines.router"]
    end
    
    ROUTERS --> EMB_R
    ROUTERS --> PIPE_R
```
Sources: [src/python/txtai/api/application.py:31-54](), [src/python/txtai/api/application.py:75-122](), [src/python/txtai/api/authorization.py:1-20]()

## Token-Based Authorization

The primary security mechanism is a built-in token-based authorization. It is enabled by setting the `TOKEN` environment variable.

### Implementation Details
When the FastAPI app is created in `application.create()`, it checks for the `TOKEN` environment variable [src/python/txtai/api/application.py:40-42](). If present, it appends an instance of the `Authorization` class as a global dependency [src/python/txtai/api/application.py:42]().

The `Authorization` dependency performs the following:
1.  Extracts the token from the `Authorization: Bearer <token>` header.
2.  Computes a SHA256 hash of the incoming token.
3.  Compares it against the pre-hashed `TOKEN` value stored in the environment.

### Configuration
To use token authorization, provide the SHA256 hash of your desired token to the server:

```bash
# Generate hash
TOKEN=$(echo -n 'my-secret-token' | sha256sum | head -c 64)

# Start API
CONFIG=config.yml TOKEN=$TOKEN uvicorn "txtai.api:app"
```

Clients then connect using the raw token:
```bash
curl -H "Authorization: Bearer my-secret-token" http://localhost:8000/search?query=test
```
Sources: [examples/54_API_Authorization_and_Authentication.ipynb:146-156](), [src/python/txtai/api/application.py:40-42]()

## Custom Dependencies

Beyond the built-in token check, txtai allows injecting arbitrary FastAPI dependencies via the `DEPENDENCIES` environment variable [src/python/txtai/api/application.py:45-50]().

### Dependency Injection Logic
The `application.create()` function parses a comma-separated list of class paths from the `DEPENDENCIES` environment variable [src/python/txtai/api/application.py:47](). It uses the `APIFactory` to instantiate these classes and adds them to the FastAPI `dependencies` list [src/python/txtai/api/application.py:49-50]().

**Example: Custom Basic Auth**
A developer can create a class that implements the `__call__` method to validate credentials.

```python
class CustomAuth:
    def __call__(self, credentials: HTTPBasicCredentials = Depends(security)):
        # logic to validate credentials
        ...
```
Sources: [src/python/txtai/api/application.py:45-51](), [examples/54_API_Authorization_and_Authentication.ipynb:292-320]()

## Extension System

The extension system allows developers to inject custom FastAPI routers or modify the `FastAPI` application object during the `lifespan` startup event.

### Extension Lifecycle
1.  The `EXTENSIONS` environment variable is checked during the `lifespan` event [src/python/txtai/api/application.py:110-111]().
2.  Each extension string is resolved via `APIFactory.get()` [src/python/txtai/api/application.py:114]().
3.  The extension (which must be a callable or inherit from `txtai.api.Extension`) is called with the `FastAPI` application instance as its only argument [src/python/txtai/api/application.py:115]().

### Extension Interface
The base `Extension` class is a simple template [src/python/txtai/api/extension.py:1-15](). Subclasses should override the `__call__` method.

**Example Extension Implementation:**
```python
from txtai.api import Extension
from fastapi import APIRouter

class MyExtension(Extension):
    def __call__(self, app):
        router = APIRouter()
        @router.get("/custom")
        def custom():
            return {"message": "hello"}
        app.include_router(router)
```
Sources: [src/python/txtai/api/application.py:110-115](), [test/python/testapi/testextension.py:46-52]()

## TLS and HTTPS

txtai does not implement TLS natively within the Python code; it relies on the ASGI server (typically Uvicorn) or a reverse proxy.

### Recommended Deployment
1.  **Direct Uvicorn TLS**: Pass `--ssl-keyfile` and `--ssl-certfile` to the uvicorn command [docs/api/security.md:11-12]().
2.  **Reverse Proxy**: Use NGINX or Apache to terminate TLS and forward requests to the txtai API over a local loopback [docs/api/security.md:6-11]().

Sources: [docs/api/security.md:1-12](), [docs/api/index.md:73-76]()

## Summary of Security Components

| Component | Code Entity | Configuration |
| :--- | :--- | :--- |
| **Token Auth** | `txtai.api.authorization.Authorization` | `TOKEN` env var |
| **Custom Middleware** | `APIFactory.get()` | `DEPENDENCIES` env var |
| **Custom Routers** | `txtai.api.extension.Extension` | `EXTENSIONS` env var |
| **API Class Override** | `txtai.api.factory.APIFactory` | `API_CLASS` env var |
| **OpenAI Security** | `txtai.api.routers.openai` | Standard Bearer Token |

### API Initialization Flow
The following diagram illustrates how the `API` instance and its security layers are initialized within the `lifespan` handler.

**Lifespan Initialization**
```mermaid
sequenceDiagram
    participant OS as OS Environment
    participant LIFE as application.lifespan
    participant FACT as APIFactory
    participant INST as API Instance (INSTANCE)
    participant FAST as FastAPI App

    OS->>LIFE: CONFIG, API_CLASS, EXTENSIONS
    LIFE->>FACT: create(config, api_class)
    FACT->>INST: __init__(config)
    INST-->>LIFE: return API
    LIFE->>LIFE: apirouters() (detects embeddings, pipelines, etc)
    LIFE->>FAST: include_router(router)
    LIFE->>FACT: get(extension)
    FACT->>LIFE: return ExtensionObj
    LIFE->>FAST: ExtensionObj(application)
```
Sources: [src/python/txtai/api/application.py:75-122](), [src/python/txtai/api/base.py:12-25]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps.jpg](apps.jpg)
- [docs/api/customization.md](docs/api/customization.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/security.md](docs/api/security.md)
- [docs/images/architecture-dark.png](docs/images/architecture-dark.png)
- [docs/images/architecture.excalidraw](docs/images/architecture.excalidraw)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/llm.excalidraw](docs/images/llm.excalidraw)
- [docs/images/llm.png](docs/images/llm.png)
- [docs/poweredby.md](docs/poweredby.md)
- [examples/54_API_Authorization_and_Authentication.ipynb](examples/54_API_Authorization_and_Authentication.ipynb)
- [examples/56_External_vectorization.ipynb](examples/56_External_vectorization.ipynb)
- [examples/74_OpenAI_Compatible_API.ipynb](examples/74_OpenAI_Compatible_API.ipynb)
- [logo.png](logo.png)

</details>



This page provides an overview of the official client libraries available for Python, JavaScript, Java, Rust, and Go. These bindings interface with the txtai REST API, allowing developers to integrate semantic search, LLM orchestration, and workflow automation into applications using language-native syntax.

## Overview

txtai provides a full-featured API backed by [FastAPI](https://github.com/tiangolo/fastapi) [docs/api/index.md:6-6](). While any HTTP client can communicate with the API, these official bindings abstract the underlying REST calls into idiomatic classes and methods.

The following diagram illustrates how various client applications utilize language bindings to communicate with the txtai API layer and its core components.

**Language Binding Architecture**
```mermaid
flowchart TD
    subgraph "Client_Space" ["Client Applications"]
        PythonApp["Python App"]
        JSApp["JavaScript App"]
        JavaApp["Java App"]
        RustApp["Rust App"]
        GoApp["Go App"]
    end

    subgraph "Binding_Space" ["Language Bindings"]
        PythonB["txtai.py"]
        JSB["txtai.js"]
        JavaB["txtai.java"]
        RustB["txtai.rs"]
        GoB["txtai.go"]
    end

    subgraph "API_Space" ["txtai API Layer (FastAPI)"]
        Router["txtai.api.app"]
        OpenAI["OpenAI Compatible /v1"]
        MCP["MCP /mcp"]
    end

    subgraph "Core_Space" ["txtai Core (Python)"]
        App["txtai.app.Application"]
        Embed["txtai.embeddings.Embeddings"]
        WF["txtai.workflow.Workflow"]
    end

    PythonApp --> PythonB
    JSApp --> JSB
    JavaApp --> JavaB
    RustApp --> RustB
    GoApp --> GoB

    PythonB & JSB & JavaB & RustB & GoB --> Router
    Router --> OpenAI & MCP
    Router --> App
    App --> Embed & WF
```
Sources: [docs/api/index.md:115-121](), [docs/api/index.md:73-73](), [docs/api/index.md:123-123]()

## Available Bindings

The following programming languages have official bindings maintained by the neuml team:

| Language | Repository | Purpose |
| :--- | :--- | :--- |
| **Python** | [txtai.py](https://github.com/neuml/txtai.py) | Native client for distributed Python environments. |
| **JavaScript** | [txtai.js](https://github.com/neuml/txtai.js) | For Node.js or browser-based integrations. |
| **Java** | [txtai.java](https://github.com/neuml/txtai.java) | For JVM-based enterprise applications. |
| **Rust** | [txtai.rs](https://github.com/neuml/txtai.rs) | For performance-critical or memory-safe applications. |
| **Go** | [txtai.go](https://github.com/neuml/txtai.go) | For cloud-native and microservice architectures. |

Sources: [docs/api/index.md:117-121](), [examples/74_OpenAI_Compatible_API.ipynb:9-9]()

## API Interface Mapping

The language bindings provide a consistent interface that maps to the internal `txtai.Application` methods. When a binding calls a method like `search`, it triggers a request to the corresponding FastAPI endpoint, which then executes the logic within the local txtai instance.

**Data Flow: Client to Core**
```mermaid
sequenceDiagram
    participant Client as Client App (Go/Rust/JS)
    participant Binding as Language Binding
    participant FastAPI as txtai.api:app
    participant App as txtai.app:Application
    participant Engine as txtai.embeddings:Embeddings

    Client->>Binding: search("query")
    Binding->>FastAPI: POST /search {query: "query"}
    FastAPI->>App: app.search("query")
    App->>Engine: embeddings.search("query")
    Engine-->>App: List of Results
    App-->>FastAPI: JSON Response
    FastAPI-->>Binding: HTTP 200 OK
    Binding-->>Client: Language-native objects
```
Sources: [docs/api/index.md:82-89](), [docs/api/index.md:101-103]()

### Key Methods
The following table describes the primary methods exposed by the bindings:

| Method | Description | API Endpoint |
| :--- | :--- | :--- |
| `add` | Loads documents into the temporary indexing buffer. | `POST /add` |
| `index` | Commits the buffer and builds the vector index. | `POST /index` |
| `search` | Executes a similarity search or SQL query. | `GET /search` |
| `workflow` | Executes a named workflow with provided inputs. | `POST /workflow` |
| `similarity` | Computes scores between a query and a list of texts. | `POST /similarity` |
| `transform` | Converts text into vector embeddings. | `POST /transform` |

Sources: [docs/api/index.md:85-89](), [docs/api/index.md:101-103](), [examples/56_External_vectorization.ipynb:148-148]()

## Usage Patterns

### Connection and Authentication
All bindings support connecting to a remote txtai instance. If the server is started with a `TOKEN` environment variable, the client must provide this token for authorization [docs/api/security.md:13-20]().

**Python Client Example:**
```python
from txtai.api import API
# Connect with optional token-based auth
api = API("http://localhost:8000", token="your-api-token")
```
Sources: [docs/api/security.md:15-20](), [docs/api/index.md:98-101]()

### Workflow Execution
Workflows are defined in the server-side YAML configuration and can be triggered via the bindings [docs/api/index.md:52-68]().

**cURL Interface (Underlying Bindings):**
```bash
curl -X POST "http://localhost:8000/workflow" \
     -H "Content-Type: application/json" \
     -d '{"name":"sumfrench", "elements": ["https://github.com/neuml/txtai"]}'
```
Sources: [docs/api/index.md:85-89]()

## OpenAI and MCP Compatibility

In addition to the proprietary REST API, txtai supports two industry-standard protocols that allow using existing ecosystem clients:

1.  **OpenAI-Compatible API**: By setting `openai: True` in the configuration, txtai exposes endpoints like `/v1/chat/completions` and `/v1/embeddings` [examples/74_OpenAI_Compatible_API.ipynb:29-29](). This allows standard OpenAI Python/JS clients to interact with txtai models, RAG pipelines, and embeddings [examples/74_OpenAI_Compatible_API.ipynb:109-121]().
2.  **Model Context Protocol (MCP)**: txtai supports the MCP standard, enabling it to act as a tool provider for AI agents and LLM orchestration frameworks [docs/api/index.md:123-123]().

**OpenAI Client Usage Example:**
```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="api-key")
response = client.chat.completions.create(
    messages=[{"role": "user", "content": "Tell me about the iPhone"}],
    model="rag" # Maps to txtai RAG pipeline
)
```
Sources: [examples/74_OpenAI_Compatible_API.ipynb:107-121]()

## Security and Deployment

When using language bindings in production, the following security measures are recommended:

*   **HTTPS**: The default API runs on HTTP. It is recommended to use a TLS Proxy (like NGINX) or configure Uvicorn with an SSL certificate to encrypt traffic [docs/api/security.md:5-11]().
*   **Authorization**: Use the `TOKEN` environment variable to enforce Bearer token authentication for all incoming requests from the language bindings [docs/api/security.md:13-20]().
*   **Custom Dependencies**: Developers can inject custom FastAPI dependencies to implement advanced authentication (e.g., OAuth2, LDAP) [docs/api/customization.md:17-25]().

Sources: [docs/api/security.md:1-33](), [docs/api/customization.md:1-5]()

---

# Page: Storage and Indexing

# Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/ann/__init__.py](src/python/txtai/ann/__init__.py)
- [src/python/txtai/ann/base.py](src/python/txtai/ann/base.py)
- [src/python/txtai/embeddings/index/transform.py](src/python/txtai/embeddings/index/transform.py)
- [src/python/txtai/vectors/base.py](src/python/txtai/vectors/base.py)
- [src/python/txtai/vectors/recovery.py](src/python/txtai/vectors/recovery.py)

</details>



This document covers the storage and indexing infrastructure that powers txtai's vector search capabilities. It explains how the `Vectors` and `ANN` (Approximate Nearest Neighbor) components work together to transform documents into searchable embeddings and build efficient indexes for similarity search.

The storage and indexing layer sits beneath the Embeddings Database (see [Embeddings Database Deep Dive](#3)) and provides the foundational mechanisms for vector generation, index construction, and similarity search. For information about database backends that store document content alongside vectors, see [Database Backends](#9.3). For details about specific ANN implementations like Faiss and Hnswlib, see [ANN Backends](#9.2).

## Architecture Overview

The storage and indexing system consists of two primary components that work in tandem:

```mermaid
graph TB
    Documents["Documents<br/>(id, data, tags)"]
    
    subgraph VectorsComponent["Vectors Component"]
        VectorsBase["Vectors<br/>src/python/txtai/vectors/base.py"]
        ModelCache["Model Cache<br/>Shared instances"]
        VectorModel["Vector Model<br/>Transformers/LiteLLM/etc"]
    end
    
    subgraph IndexBuilding["Index Building Pipeline"]
        Prepare["prepare()<br/>Tokenization + Instructions"]
        Encode["encode()<br/>Model inference"]
        Truncate["truncate()<br/>Dimensionality reduction"]
        Normalize["normalize()<br/>L2 normalization"]
        Quantize["quantize()<br/>Scalar quantization"]
        Spool["spool()<br/>Streaming to disk"]
    end
    
    subgraph ANNComponent["ANN Component"]
        ANNBase["ANN<br/>src/python/txtai/ann/base.py"]
        Backend["Backend Index<br/>Faiss/Hnswlib/NumPy/etc"]
    end
    
    subgraph Persistence["Persistence Layer"]
        SaveLoad["save()/load()<br/>Index serialization"]
        Recovery["Recovery<br/>src/python/txtai/vectors/recovery.py"]
        Metadata["metadata()<br/>Build tracking"]
    end
    
    Documents --> VectorsBase
    VectorsBase --> ModelCache
    ModelCache --> VectorModel
    
    VectorsBase --> Prepare
    Prepare --> Encode
    Encode --> Truncate
    Truncate --> Normalize
    Normalize --> Quantize
    Quantize --> Spool
    
    Spool --> ANNBase
    ANNBase --> Backend
    
    Backend --> SaveLoad
    ANNBase --> Recovery
    ANNBase --> Metadata
    
    SaveLoad --> DiskCloud["Local/Cloud Storage"]
```

**Sources:** [src/python/txtai/vectors/base.py:17-477](), [src/python/txtai/ann/base.py:11-154](), [src/python/txtai/vectors/recovery.py:9-58]()

The `Vectors` class handles document-to-vector transformation, while the `ANN` class manages index construction and search. Documents flow through the vectors pipeline (preparation, encoding, normalization, quantization) before being stored in an ANN index for efficient similarity search.

## Vectors Base Class

The `Vectors` class is the foundation for all vector model implementations. It transforms input content (text, tokens, or pre-computed arrays) into numeric embeddings that can be indexed and searched.

### Core Responsibilities

| Method | Purpose | Key Parameters |
|--------|---------|---------------|
| `loadmodel(path)` | Loads the underlying vector model | `path`: model identifier or file path |
| `encode(data, category)` | Transforms data into embeddings | `category`: instruction type (query/data) |
| `index(documents, batchsize, checkpoint)` | Bulk processes documents to embeddings | `checkpoint`: enables recovery |
| `vectors(documents, batchsize, checkpoint, buffer, dtype)` | Returns memory-mapped embeddings array | `buffer`: memmap file path |
| `transform(document)` | Converts single document to embedding | - |
| `batchtransform(documents, category)` | Converts batch to embeddings | `category`: instruction type |

**Sources:** [src/python/txtai/vectors/base.py:17-108](), [src/python/txtai/vectors/base.py:109-150](), [src/python/txtai/vectors/base.py:152-186]()

### Configuration Parameters

The `Vectors` class accepts a configuration dictionary with the following key parameters:

```python
{
    "path": "model path or identifier",           # Model to load
    "dimensions": 768,                             # Embedding dimensions (set after init)
    "tokenize": True,                              # Enable string tokenization
    "encodebatch": 32,                             # Batch size for encoding
    "instructions": {                              # Instruction-based embeddings
        "query": "search_query: ",
        "data": "search_document: "
    },
    "dimensionality": 512,                         # Truncate to this dimensionality
    "quantize": 1                                  # 1-8 bit quantization (or False)
}
```

**Sources:** [src/python/txtai/vectors/base.py:22-59]()

### Model Caching

The `load()` method implements model caching to prevent loading the same model multiple times:

```mermaid
graph LR
    LoadRequest["load(path)"]
    CheckCache{"path in<br/>models cache?"}
    ReturnCached["Return cached model"]
    LoadNew["loadmodel(path)"]
    StoreCache["Store in cache"]
    ReturnNew["Return model"]
    
    LoadRequest --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| LoadNew
    LoadNew --> StoreCache
    StoreCache --> ReturnNew
```

**Sources:** [src/python/txtai/vectors/base.py:87-107]()

This ensures that multiple `Embeddings` instances using the same model path share a single model instance, reducing memory usage.

## Index Building Pipeline

The index building process transforms a stream of documents into vectors and writes them to disk in a memory-efficient manner. This is the core operation when calling `embeddings.index()`.

### Index Workflow

The `Transform` class coordinates the flow of documents into various data stores during indexing.

```mermaid
graph TB
    Start["Transform.__call__(documents, buffer)"]
    
    subgraph VectorsFlow["Vectors Flow"]
        CallVectors["Transform.vectors()"]
        ModelVectors["Vectors.vectors()"]
        ModelIndex["Vectors.index()"]
    end
    
    subgraph DataStoreFlow["Data Store Flow"]
        Stream["Transform.stream()"]
        LoadBatch["Transform.load()"]
        DBInsert["Database.insert()"]
        ScoringInsert["Scoring.insert()"]
    end
    
    Start --> CallVectors
    CallVectors --> ModelVectors
    ModelVectors --> ModelIndex
    ModelIndex --> Stream
    Stream --> LoadBatch
    LoadBatch --> DBInsert
    LoadBatch --> ScoringInsert
```

**Sources:** [src/python/txtai/embeddings/index/transform.py:57-79](), [src/python/txtai/embeddings/index/transform.py:120-165](), [src/python/txtai/embeddings/index/transform.py:167-206]()

### Streaming to Disk (Spooling)

The `spool()` method creates a temporary file to write embeddings as they are generated, preventing memory exhaustion when processing large datasets:

```python
# When checkpoint is disabled, creates a temporary file
tempfile.NamedTemporaryFile(mode="wb", suffix=".npy", delete=False)

# When checkpoint is enabled, writes to checkpoint directory
f"{checkpoint}/{vectorsid}"
```

**Sources:** [src/python/txtai/vectors/base.py:261-279]()

### Memory-Mapped Arrays

The `vectors()` method consumes the spooled embeddings and returns them as a memory-mapped array, allowing txtai to handle embedding sets larger than available RAM.

**Sources:** [src/python/txtai/vectors/base.py:152-186]()

## Vector Transformations

Before embeddings reach the ANN index, they undergo a series of transformations in the `vectorize()` method:

```mermaid
graph TB
    Input["Input data<br/>(text, tokens, or arrays)"]
    Encode["encode(data, category)<br/>Model inference"]
    CheckTruncate{"dimensionality < <br/>embedding.shape[1]?"}
    Truncate["truncate(embeddings)<br/>embeddings[:, :dimensionality]"]
    Normalize["normalize(embeddings)<br/>L2 normalization"]
    CheckQuantize{"qbits<br/>configured?"}
    Quantize["quantize(embeddings)<br/>Scalar quantization"]
    Output["Output embeddings"]
    
    Input --> Encode
    Encode --> CheckTruncate
    CheckTruncate -->|Yes| Truncate
    CheckTruncate -->|No| Normalize
    Truncate --> Normalize
    Normalize --> CheckQuantize
    CheckQuantize -->|Yes| Quantize
    CheckQuantize -->|No| Output
    Quantize --> Output
```

**Sources:** [src/python/txtai/vectors/base.py:354-389]()

### Truncation and Quantization

- **Truncation**: Reduces dimensionality by keeping only the first N dimensions, leveraging Matryoshka Representation Learning (MRL). [src/python/txtai/vectors/base.py:415-429]()
- **Normalization**: Applies L2 normalization so that dot product similarity equals cosine similarity. [src/python/txtai/vectors/base.py:431-448]()
- **Quantization**: Supports 1-8 bit scalar quantization to reduce memory footprint by up to 32x. [src/python/txtai/vectors/base.py:450-476]()

## ANN Base Class

The `ANN` class provides an interface for Approximate Nearest Neighbor indexes that enable fast similarity search over large vector collections.

### Core Interface

| Method | Purpose |
|--------|---------|
| `load(path)` | Loads a saved index from disk |
| `index(embeddings)` | Builds a new index |
| `append(embeddings)` | Adds vectors to existing index |
| `delete(ids)` | Removes vectors by ID |
| `search(queries, limit)` | Finds nearest neighbors |
| `save(path)` | Persists index to disk |

**Sources:** [src/python/txtai/ann/base.py:11-103]()

## Recovery and Checkpointing

The recovery system enables resuming interrupted index builds, which is critical for large datasets.

### Vectors ID and Recovery

Each vectors configuration gets a deterministic UUID based on configuration parameters. The `Recovery` class handles streaming existing embeddings from a vector checkpoint file if a build is resumed.

```python
# src/python/txtai/vectors/recovery.py
class Recovery:
    def __init__(self, checkpoint, vectorsid, load):
        # Copies current checkpoint to recovery and opens for reading
        shutil.copyfile(path, self.path)
        self.spool = open(self.path, "rb")
```

**Sources:** [src/python/txtai/vectors/base.py:245-259](), [src/python/txtai/vectors/recovery.py:9-38]()

## Summary

The storage and indexing infrastructure provides:

| Component | Responsibility | Key Classes |
|-----------|---------------|-------------|
| **Vectors** | Document-to-vector transformation | `Vectors` [src/python/txtai/vectors/base.py:17]() |
| **ANN** | Index construction and search | `ANN` [src/python/txtai/ann/base.py:11]() |
| **Transform** | Orchestrating index actions | `Transform` [src/python/txtai/embeddings/index/transform.py:10]() |
| **Recovery** | Checkpoint and resume | `Recovery` [src/python/txtai/vectors/recovery.py:9]() |

For details on specific ANN backend implementations (Faiss, Hnswlib, etc.), see [ANN Backends](#9.2). For database backends that store document content, see [Database Backends](#9.3).

---

# Page: Vector Models

# Vector Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/embeddings/index/transform.py](src/python/txtai/embeddings/index/transform.py)
- [src/python/txtai/vectors/__init__.py](src/python/txtai/vectors/__init__.py)
- [src/python/txtai/vectors/base.py](src/python/txtai/vectors/base.py)
- [src/python/txtai/vectors/recovery.py](src/python/txtai/vectors/recovery.py)

</details>



## Purpose and Scope

This document explains the vector model system in txtai, specifically the `Vectors` base class and its role in transforming text and other input data into numerical embeddings. Vector models are the foundational component that converts semantic content into dense or sparse vectors suitable for similarity search.

This page covers model loading, encoding, transformations (truncation, normalization, quantization), batch processing, and recovery mechanisms. For information about the ANN index backends that perform similarity search on these vectors, see [ANN Backends](9.2). For higher-level vector search operations, see [Vector Search](3.2). For LLM-specific model backends, see [Model Backends](4.3).

---

## Architecture Overview

The vector model system is built around the `Vectors` base class, which provides a standardized interface for converting input data into embeddings regardless of the underlying model framework.

**Diagram: Vector Model Architecture**

```mermaid
graph TB
    subgraph "Vector Model System"
        Vectors["Vectors Base Class<br/>(vectors/base.py)"]
        
        subgraph "Core Components"
            ModelLoader["Model Loading<br/>load() / loadmodel()"]
            ModelCache["Model Cache<br/>shared instances"]
            Encoder["Encoding Engine<br/>encode()"]
            Config["Configuration<br/>config dict"]
        end
        
        subgraph "Transformation Pipeline"
            Prepare["prepare()<br/>format input data"]
            Tokenize["tokens()<br/>optional tokenization"]
            Instructions["Instruction Prepending<br/>category-based"]
            VectorizeMethod["vectorize()<br/>orchestrate pipeline"]
            EncodeStep["encode()<br/>model inference"]
            Truncate["truncate()<br/>dimensionality reduction"]
            Normalize["normalize()<br/>L2 normalization"]
            Quantize["quantize()<br/>scalar quantization"]
        end
        
        subgraph "Batch Processing"
            BatchTransform["batchtransform()<br/>multiple documents"]
            Index["index()<br/>stream to disk"]
            VectorsMethod["vectors()<br/>memmap output"]
            Spool["spool()<br/>temp file handling"]
        end
        
        subgraph "Recovery System"
            Recovery["Recovery<br/>(vectors/recovery.py)"]
            VectorsID["vectorsid()<br/>deterministic UUID"]
            Checkpoint["checkpoint directory<br/>resume indexing"]
        end
    end
    
    Vectors --> ModelLoader
    Vectors --> Encoder
    Vectors --> Config
    ModelLoader --> ModelCache
    
    Vectors --> Prepare
    Prepare --> Tokenize
    Prepare --> Instructions
    
    Vectors --> VectorizeMethod
    VectorizeMethod --> EncodeStep
    EncodeStep --> Truncate
    Truncate --> Normalize
    Normalize --> Quantize
    
    Vectors --> BatchTransform
    BatchTransform --> VectorizeMethod
    
    Vectors --> Index
    Index --> Spool
    Index --> Recovery
    
    Vectors --> VectorsMethod
    VectorsMethod --> Index
    
    Recovery --> VectorsID
    Recovery --> Checkpoint
```

Sources: [src/python/txtai/vectors/base.py:1-477](), [src/python/txtai/vectors/recovery.py:9-58]()

---

## Vectors Base Class

The `Vectors` class at [src/python/txtai/vectors/base.py:17-477]() is an abstract base class that defines the interface for all vector models. Concrete implementations override `loadmodel()` and `encode()` to integrate specific model frameworks.

**Key Responsibilities:**

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| **Model Management** | `load()`, `loadmodel()`, `close()` | Load and cache vector models |
| **Single Transform** | `transform()`, `prepare()`, `tokens()` | Convert individual documents to vectors |
| **Batch Transform** | `batchtransform()`, `vectorize()` | Convert multiple documents efficiently |
| **Streaming Index** | `index()`, `vectors()`, `batch()` | Build large indexes without loading all embeddings into memory |
| **Vector Operations** | `truncate()`, `normalize()`, `quantize()` | Apply transformations to embeddings |
| **Similarity** | `dot()` | Calculate dot product scores |
| **Persistence** | `loadembeddings()`, `saveembeddings()` | Serialize embeddings to disk |

Sources: [src/python/txtai/vectors/base.py:17-477]()

---

## Initialization and Configuration

The `Vectors` constructor at [src/python/txtai/vectors/base.py:22-59]() accepts three parameters:

```python
def __init__(self, config, scoring, models):
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `dict` | Vector configuration containing path, dimensions, instructions, etc. |
| `scoring` | `Scoring` | Optional scoring instance for term weighting (used by sparse vectors) |
| `models` | `dict` | Shared model cache for reusing loaded models across instances |

**Configuration Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `path` | `str` | Model path or name (file path, Hugging Face model ID, etc.) |
| `dimensions` | `int` | Expected embedding dimensions (set after initialization) |
| `tokenize` | `bool` | Enable string tokenization before encoding |
| `encodebatch` | `int` | Batch size for encoding operations (default: 32) |
| `instructions` | `dict` | Category-to-instruction mapping for instruction-based embeddings |
| `dimensionality` | `int` | Truncate embeddings to this dimensionality |
| `quantize` | `int` | Scalar quantization bit depth (1-8 bits) |

The `initialized` flag at [src/python/txtai/vectors/base.py:39]() indicates whether the configuration contains `dimensions`, distinguishing between pre-configured and newly created instances.

Sources: [src/python/txtai/vectors/base.py:22-59]()

---

## Model Loading and Caching

**Diagram: Model Loading Flow**

```mermaid
graph LR
    LoadCall["load(path)"] --> CheckCache{"path in<br/>models cache?"}
    CheckCache -->|"Yes"| ReturnCached["Return cached model"]
    CheckCache -->|"No"| LoadModel["loadmodel(path)<br/>(implemented by subclass)"]
    LoadModel --> StoreCache["Store in models[path]"]
    StoreCache --> ReturnNew["Return new model"]
```

The `load()` method at [src/python/txtai/vectors/base.py:87-107]() implements a caching layer:

1. **Check Cache**: If `models` dict is provided and `path` exists as a key, return cached model [src/python/txtai/vectors/base.py:97-98]().
2. **Load Model**: Call abstract `loadmodel(path)` method [src/python/txtai/vectors/base.py:101]().
3. **Store in Cache**: If `models` dict exists and `path` is not None, cache the model [src/python/txtai/vectors/base.py:104-105]().
4. **Return Model**: Return the loaded or cached model [src/python/txtai/vectors/base.py:107]().

This caching mechanism allows multiple `Vectors` instances to share the same underlying model, reducing memory usage when the same model is used for different purposes (e.g., indexing and querying).

The `close()` method at [src/python/txtai/vectors/base.py:188-193]() sets `self.model = None`, allowing garbage collection.

Sources: [src/python/txtai/vectors/base.py:87-107](), [src/python/txtai/vectors/base.py:188-193]()

---

## Encoding Pipeline

The transformation from raw data to embeddings follows a multi-stage pipeline:

**Diagram: Data to Embeddings Pipeline**

```mermaid
graph TB
    InputData["Input Data<br/>(text, tokens, arrays)"]
    
    subgraph "prepare() Stage"
        Tokens["tokens()<br/>tokenize if configured"]
        InstructionCheck{"instructions<br/>configured?"}
        PrependInst["Prepend instruction<br/>based on category"]
        FormattedData["Formatted Data"]
    end
    
    subgraph "vectorize() Stage"
        EncodeCall["encode(data, category)<br/>(subclass implementation)"]
        RawEmbeds["Raw Embeddings"]
        
        TruncCheck{"dimensionality<br/>configured?"}
        TruncateCall["truncate()<br/>keep first N dims"]
        
        NormalizeCall["normalize()<br/>L2 normalization"]
        
        QuantCheck{"quantize<br/>configured?"}
        QuantizeCall["quantize()<br/>scalar quantization"]
    end
    
    OutputEmbeds["Final Embeddings<br/>(normalized float32 or quantized)"]
    
    InputData --> Tokens
    Tokens --> InstructionCheck
    InstructionCheck -->|"Yes"| PrependInst
    InstructionCheck -->|"No"| FormattedData
    PrependInst --> FormattedData
    
    FormattedData --> EncodeCall
    EncodeCall --> RawEmbeds
    RawEmbeds --> TruncCheck
    
    TruncCheck -->|"Yes"| TruncateCall
    TruncCheck -->|"No"| NormalizeCall
    TruncateCall --> NormalizeCall
    
    NormalizeCall --> QuantCheck
    QuantCheck -->|"Yes"| QuantizeCall
    QuantCheck -->|"No"| OutputEmbeds
    QuantizeCall --> OutputEmbeds
```

Sources: [src/python/txtai/vectors/base.py:308-389]()

### Preparation Stage

The `prepare()` method at [src/python/txtai/vectors/base.py:308-331]() formats input data:

1. **Tokenization**: If `tokenize=True`, applies `Tokenizer.tokenize()` to strings [src/python/txtai/vectors/base.py:339-341]().
2. **Token Joining**: Converts token lists to space-separated strings [src/python/txtai/vectors/base.py:343-345]().
3. **Instruction Prepending**: If `instructions` dict contains the category, prepends the instruction [src/python/txtai/vectors/base.py:326-329]().

The `tokens()` method at [src/python/txtai/vectors/base.py:333-352]() handles token formatting:
- Tokenizes strings if `self.tokenize` is enabled.
- Joins lists of tokens into space-separated strings.

Sources: [src/python/txtai/vectors/base.py:308-352]()

### Vectorization Stage

The `vectorize()` method at [src/python/txtai/vectors/base.py:354-389]() orchestrates the encoding and transformation:

1. **Encode**: Calls abstract `encode()` method (implemented by subclasses) [src/python/txtai/vectors/base.py:356]().
2. **Truncate**: If `dimensionality < embeddings.shape[1]`, keeps only first N dimensions [src/python/txtai/vectors/base.py:371-372]().
3. **Normalize**: Applies L2 normalization using `normalize()` [src/python/txtai/vectors/base.py:375]().
4. **Quantize**: If `qbits` is set, applies scalar quantization [src/python/txtai/vectors/base.py:378-379]().

Sources: [src/python/txtai/vectors/base.py:354-389]()

---

## Instruction-Based Embeddings

The `instructions` configuration at [src/python/txtai/vectors/base.py:51]() enables instruction-based embeddings where different prefixes are prepended based on the usage category.

**Common Categories:**

| Category | Usage | Example Instruction |
|----------|-------|---------------------|
| `query` | Search queries | `"Represent this sentence for searching relevant passages: "` |
| `data` | Documents being indexed | `"Represent this sentence for retrieval: "` |

The `prepare()` method at [src/python/txtai/vectors/base.py:326-329]() prepends the instruction:

```python
if self.instructions and category in self.instructions and isinstance(data, str):
    # Prepend category instruction
    data = f"{self.instructions[category]}{data}"
```

This allows models like E5, BGE, and instructor to produce task-optimized embeddings. The category defaults to `"query"` for search operations and `"data"` for indexing operations.

Sources: [src/python/txtai/vectors/base.py:51](), [src/python/txtai/vectors/base.py:308-331]()

---

## Vector Transformations

### Dimensionality Truncation

The `truncate()` method at [src/python/txtai/vectors/base.py:415-429]() reduces embedding dimensions:

```python
def truncate(self, embeddings):
    return embeddings[:, : self.dimensionality]
```

This is useful for models trained with **Matryoshka Representation Learning (MRL)**, which store more important information in earlier dimensions. Truncating from 768 to 256 dimensions can reduce storage by ~67% with minimal accuracy loss.

Sources: [src/python/txtai/vectors/base.py:415-429]()

### L2 Normalization

The `normalize()` method at [src/python/txtai/vectors/base.py:431-448]() applies L2 normalization:

```python
def normalize(self, embeddings):
    if len(embeddings.shape) > 1:
        embeddings /= np.linalg.norm(embeddings, axis=1)[:, np.newaxis]
    else:
        embeddings /= np.linalg.norm(embeddings)
    return embeddings
```

Normalization is applied **in-place**, modifying the input array directly. This ensures that dot product similarity is equivalent to cosine similarity, simplifying similarity calculations.

Sources: [src/python/txtai/vectors/base.py:431-448]()

### Scalar Quantization

The `quantize()` method at [src/python/txtai/vectors/base.py:450-476]() implements scalar quantization:

**Algorithm:**

1. **Scale**: Multiply embeddings by `2^(qbits-1)` to utilize full range [src/python/txtai/vectors/base.py:459]().
2. **Clip**: Constrain values to `[-2^(qbits-1), 2^(qbits-1)-1]` [src/python/txtai/vectors/base.py:462-463]().
3. **Shift**: Add `2^(qbits-1)` to make all values non-negative [src/python/txtai/vectors/base.py:466]().
4. **Cast**: Convert to `uint8` [src/python/txtai/vectors/base.py:466]().
5. **Unpack**: Convert to individual bits [src/python/txtai/vectors/base.py:469]().
6. **Trim**: Keep only the `qbits` least significant bits [src/python/txtai/vectors/base.py:472]().
7. **Pack**: Compress bits back into `uint8` array [src/python/txtai/vectors/base.py:475]().

**Storage Reduction:**

| qbits | Storage | Relative to float32 |
|-------|---------|---------------------|
| 8 | 1 byte/dim | 25% |
| 4 | 0.5 bytes/dim | 12.5% |
| 2 | 0.25 bytes/dim | 6.25% |
| 1 | 0.125 bytes/dim | 3.125% |

The quantized embeddings are stored as packed bit arrays, achieving significant memory savings at the cost of some accuracy loss.

Sources: [src/python/txtai/vectors/base.py:450-476]()

---

## Batch Processing and Streaming

### Batch Transformation

The `batchtransform()` method at [src/python/txtai/vectors/base.py:209-228]() processes multiple documents efficiently:

```python
def batchtransform(self, documents, category=None):
    # Prepare input documents for vectors model
    documents = [self.prepare(data, category) for _, data, _ in documents]
    
    # Skip encoding data if it's already an array
    if documents and isinstance(documents[0], np.ndarray):
        return np.array(documents, dtype=np.float32)
    
    return self.vectorize(documents, category)
```

If documents are already embeddings (numpy arrays), they are returned as-is [src/python/txtai/vectors/base.py:225-226](). Otherwise, they are prepared and vectorized in batch.

Sources: [src/python/txtai/vectors/base.py:209-228]()

### Streaming Index

The `index()` method at [src/python/txtai/vectors/base.py:109-150]() builds large indexes without loading all embeddings into memory:

**Diagram: Streaming Index Process**

```mermaid
graph TB
    Documents["Input Documents<br/>(id, data, tags)"]
    
    subgraph "Streaming Loop"
        AccumBatch["Accumulate documents<br/>until batchsize reached"]
        EncodeBatch["batch()<br/>encode to embeddings"]
        WriteTemp["Write to spool file<br/>(temp or checkpoint)"]
        CollectIDs["Collect document IDs"]
    end
    
    FinalBatch["Process remaining<br/>documents"]
    
    ReturnTuple["Return:<br/>(ids, dimensions, batches, stream)"]
    
    Documents --> AccumBatch
    AccumBatch --> EncodeBatch
    EncodeBatch --> WriteTemp
    WriteTemp --> CollectIDs
    CollectIDs --> AccumBatch
    AccumBatch --> FinalBatch
    FinalBatch --> ReturnTuple
```

**Process:**

1. **Accumulate**: Collect documents until `batchsize` (default: 500) is reached [src/python/txtai/vectors/base.py:133-136]().
2. **Encode**: Call `batch()` to transform documents to embeddings [src/python/txtai/vectors/base.py:138]().
3. **Spool**: Write embeddings to temporary file using `saveembeddings()` via the `spool` context manager [src/python/txtai/vectors/base.py:130-131]().
4. **Repeat**: Continue until all documents are processed [src/python/txtai/vectors/base.py:143-148]().
5. **Return**: Return tuple of `(ids, dimensions, batches, stream_path)` [src/python/txtai/vectors/base.py:150]().

The `stream_path` points to the temporary file containing serialized embeddings. This allows building indexes larger than available RAM.

Sources: [src/python/txtai/vectors/base.py:109-150]()

### Memory-Mapped Vectors

The `vectors()` method at [src/python/txtai/vectors/base.py:152-186]() loads the streamed embeddings into a memory-mapped array:

```python
def vectors(self, documents, batchsize=500, checkpoint=None, buffer=None, dtype=None):
    # Consume stream and transform documents to vectors
    ids, dimensions, batches, stream = self.index(documents, batchsize, checkpoint)
    
    # Create memmap buffer
    embeddings = np.memmap(buffer, dtype=dtype, shape=(len(ids), dimensions), mode="w+")
    
    # Load from stream in batches
    with open(stream, "rb") as queue:
        x = 0
        for _ in range(batches):
            batch = self.loadembeddings(queue)
            embeddings[x : x + batch.shape[0]] = batch
            x += batch.shape[0]
```

The method creates a memory-mapped numpy array at `buffer` path [src/python/txtai/vectors/base.py:174](), then loads embeddings batch-by-batch from the stream [src/python/txtai/vectors/base.py:175-180](). This enables working with datasets larger than RAM by leveraging the operating system's virtual memory.

Sources: [src/python/txtai/vectors/base.py:152-186]()

---

## Recovery and Checkpointing

The recovery system at [src/python/txtai/vectors/recovery.py]() enables resuming interrupted indexing operations:

**Diagram: Recovery System**

```mermaid
graph TB
    IndexCall["index(documents, checkpoint=path)"]
    
    subgraph "Checkpoint Setup"
        VectorsIDCall["vectorsid()<br/>deterministic UUID"]
        RecoveryInit["Recovery(checkpoint, vectorsid)"]
        SpoolFile["Open checkpoint/{vectorsid}<br/>for writing"]
    end
    
    subgraph "Batch Processing"
        ProcessBatch["Process batch of documents"]
        TryRecover{"Recovery file<br/>exists?"}
        LoadRecovery["Load from recovery file"]
        EncodeNew["Encode new embeddings"]
        SaveBatch["Save to spool file"]
    end
    
    Resume["If indexing interrupted,<br/>resume from checkpoint"]
    
    IndexCall --> VectorsIDCall
    VectorsIDCall --> RecoveryInit
    RecoveryInit --> SpoolFile
    
    SpoolFile --> ProcessBatch
    ProcessBatch --> TryRecover
    TryRecover -->|"Yes"| LoadRecovery
    TryRecover -->|"No"| EncodeNew
    LoadRecovery --> SaveBatch
    EncodeNew --> SaveBatch
    SaveBatch --> ProcessBatch
    
    SaveBatch --> Resume
```

### Vectors ID Generation

The `vectorsid()` method at [src/python/txtai/vectors/base.py:245-259]() generates a deterministic UUID based on configuration:

```python
def vectorsid(self):
    # Select config options that determine uniqueness
    select = ["path", "method", "tokenizer", "maxlength", "tokenize", 
              "instructions", "dimensionality", "quantize"]
    config = {k: v for k, v in self.config.items() if k in select}
    config.update(self.config.get("vectors", {}))
    
    # Generate a deterministic UUID
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, json.dumps(config, sort_keys=True)))
```

This UUID is based on configuration parameters that affect embedding generation. If configuration changes, a new checkpoint is created.

Sources: [src/python/txtai/vectors/base.py:245-259]()

### Spool File Management

The `spool()` method at [src/python/txtai/vectors/base.py:261-279]() opens the appropriate spool file:

- **With Checkpoint**: Creates `{checkpoint}/{vectorsid}` file for persistence [src/python/txtai/vectors/base.py:269-270]().
- **Without Checkpoint**: Creates temporary file that is deleted after indexing [src/python/txtai/vectors/base.py:277-279]().

The `batch()` method at [src/python/txtai/vectors/base.py:281-306]() attempts recovery before encoding:

```python
# Attempt to read embeddings from a recovery file
embeddings = recovery() if recovery else None
embeddings = self.vectorize(documents, "data") if embeddings is None else embeddings
```

If recovery returns embeddings [src/python/txtai/vectors/base.py:293](), they are used directly. Otherwise, new embeddings are encoded [src/python/txtai/vectors/base.py:294]().

Sources: [src/python/txtai/vectors/base.py:261-306](), [src/python/txtai/vectors/recovery.py:9-58]()

---

## Dot Product Similarity

The `dot()` method at [src/python/txtai/vectors/base.py:230-243]() calculates similarity scores:

```python
def dot(self, queries, data):
    return np.dot(queries, data.T).tolist()
```

This assumes both `queries` and `data` are L2-normalized. Because of normalization, the dot product is equivalent to cosine similarity with values in `[-1, 1]`.

**Batch Computation:**

- `queries`: shape `(N, D)` - N query vectors with D dimensions
- `data`: shape `(M, D)` - M document vectors with D dimensions
- Result: shape `(N, M)` - similarity scores for all query-document pairs

The `.tolist()` conversion returns a standard Python list for easier handling in higher-level code.

Sources: [src/python/txtai/vectors/base.py:230-243]()

---

## Embedding Serialization

### Saving Embeddings

The `saveembeddings()` method at [src/python/txtai/vectors/base.py:404-413]() serializes embeddings:

```python
def saveembeddings(self, f, embeddings):
    np.save(f, embeddings, allow_pickle=False)
```

Uses numpy's binary format with `allow_pickle=False` for security [src/python/txtai/vectors/base.py:413](). The binary format is efficient for large arrays.

### Loading Embeddings

The `loadembeddings()` method at [src/python/txtai/vectors/base.py:391-402]() deserializes embeddings:

```python
def loadembeddings(self, f):
    return np.load(f, allow_pickle=False)
```

This method is used during recovery and when loading from spool files.

Sources: [src/python/txtai/vectors/base.py:391-413]()

---

## Configuration Summary

**Complete Configuration Options:**

```yaml
# Model configuration
path: sentence-transformers/all-MiniLM-L6-v2  # Model path or name
dimensions: 384                                # Output dimensions (set after init)

# Encoding options
encodebatch: 32                                # Batch size for model inference
tokenize: false                                # Enable string tokenization

# Instruction-based embeddings
instructions:
  query: "Represent this sentence for searching: "
  data: "Represent this sentence for retrieval: "

# Transformations
dimensionality: 256                            # Truncate to N dimensions (MRL)
quantize: 4                                    # Scalar quantization (1-8 bits)

# Advanced options (subclass-specific)
vectors:
  # Additional configuration passed to vector implementation
```

Sources: [src/python/txtai/vectors/base.py:22-59]()

---

## Implementation Examples

### Dense Vector Models

Dense vector implementations extend the `Vectors` base class and are located in `src/python/txtai/vectors/dense/`:

- **HuggingFace**: Uses `sentence-transformers` library.
- **LiteLLM**: Uses external API providers (OpenAI, Cohere, etc.).
- **llama.cpp**: Uses local GGUF models.
- **External**: Loads pre-computed vectors from files.

### Sparse Vector Models

Sparse vector implementations are located in `src/python/txtai/vectors/sparse/`:

- **WordVectors**: Uses term frequency and IDF weighting.
- **BM25**: Uses BM25 scoring algorithm.

Each implementation overrides `loadmodel()` to load the appropriate model and `encode()` to generate embeddings.

Sources: [src/python/txtai/vectors/__init__.py:1-9]()

---

## Integration with Embeddings Database

The `Vectors` instance is created and managed by the `Embeddings` database, often through the `Transform` module during indexing [src/python/txtai/embeddings/index/transform.py:15-55]().

1. **Creation**: `Embeddings` instantiates `Vectors` with configuration, scoring, and model cache.
2. **Indexing**: The `Transform` class calls `vectors()` [src/python/txtai/embeddings/index/transform.py:97]() to build the ANN index.
3. **Querying**: `Embeddings` calls `batchtransform()` to encode search queries.
4. **Transformation**: `Embeddings` calls `transform()` for single document operations.

The `Vectors` class is agnostic to the ANN backend. It only generates embeddings; the ANN index (Faiss, Hnswlib, etc.) handles similarity search.

Sources: [src/python/txtai/vectors/base.py:1-477](), [src/python/txtai/embeddings/index/transform.py:74-97]()

---

# Page: ANN Backends

# ANN Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/ann.md](docs/embeddings/configuration/ann.md)
- [docs/embeddings/configuration/vectors.md](docs/embeddings/configuration/vectors.md)
- [src/python/txtai/ann/__init__.py](src/python/txtai/ann/__init__.py)
- [src/python/txtai/ann/base.py](src/python/txtai/ann/base.py)
- [src/python/txtai/ann/dense/__init__.py](src/python/txtai/ann/dense/__init__.py)
- [src/python/txtai/ann/dense/annoy.py](src/python/txtai/ann/dense/annoy.py)
- [src/python/txtai/ann/dense/factory.py](src/python/txtai/ann/dense/factory.py)
- [src/python/txtai/ann/dense/faiss.py](src/python/txtai/ann/dense/faiss.py)
- [src/python/txtai/ann/dense/ggml.py](src/python/txtai/ann/dense/ggml.py)
- [src/python/txtai/ann/dense/hnsw.py](src/python/txtai/ann/dense/hnsw.py)
- [src/python/txtai/ann/dense/numpy.py](src/python/txtai/ann/dense/numpy.py)
- [src/python/txtai/ann/dense/pgvector.py](src/python/txtai/ann/dense/pgvector.py)
- [src/python/txtai/ann/dense/sqlite.py](src/python/txtai/ann/dense/sqlite.py)
- [src/python/txtai/ann/dense/torch.py](src/python/txtai/ann/dense/torch.py)
- [src/python/txtai/ann/sparse/ivfsparse.py](src/python/txtai/ann/sparse/ivfsparse.py)
- [src/python/txtai/ann/sparse/pgsparse.py](src/python/txtai/ann/sparse/pgsparse.py)
- [src/python/txtai/pipeline/train/hfonnx.py](src/python/txtai/pipeline/train/hfonnx.py)
- [src/python/txtai/scoring/sparse.py](src/python/txtai/scoring/sparse.py)
- [src/python/txtai/vectors/sparse/base.py](src/python/txtai/vectors/sparse/base.py)
- [src/python/txtai/vectors/sparse/sbert.py](src/python/txtai/vectors/sparse/sbert.py)
- [test/python/testann/testdense.py](test/python/testann/testdense.py)
- [test/python/testann/testsparse.py](test/python/testann/testsparse.py)
- [test/python/testscoring/testsparse.py](test/python/testscoring/testsparse.py)
- [test/python/testvectors/testsparse/testvectors.py](test/python/testvectors/testsparse/testvectors.py)

</details>



This page provides a technical deep dive into the Approximate Nearest Neighbor (ANN) system in txtai. The ANN module is responsible for indexing and searching vector embeddings, supporting both dense and sparse retrieval methods. It serves as the high-performance similarity search layer for the [Embeddings Database](3.1).

## Overview

The ANN system is designed around a provider-agnostic interface, allowing txtai to support a wide range of search libraries and database engines. It is divided into two primary categories: **Dense Backends** (for standard vector embeddings) and **Sparse Backends** (for term-based or learned sparse embeddings like SPLADE).

### System Architecture: Natural Language to Code Entity Space

The following diagram bridges the gap between the conceptual search process and the specific code entities responsible for execution.

**Figure 1: Vector Search Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Search for AI news'"]
    end

    subgraph "Code Entity Space: Vectorization"
        Vectors["txtai.vectors.Vectors"] --> |"encode()"| QueryVector["Dense/Sparse Vector"]
    end

    subgraph "Code Entity Space: ANN Layer"
        ANNFactory["txtai.ann.ANNFactory"] --> |"create()"| Backend["ANN Implementation"]
        
        subgraph "Dense Implementations"
            Faiss["txtai.ann.Faiss"]
            Hnswlib["txtai.ann.Hnswlib"]
            NumPy["txtai.ann.NumPy"]
            Torch["txtai.ann.Torch"]
            PGVector["txtai.ann.PGVector"]
        end

        subgraph "Sparse Implementations"
            IVFSparse["txtai.ann.IVFSparse"]
            PGSparse["txtai.ann.PGSparse"]
        end
    end

    UserQuery --> Vectors
    QueryVector --> Backend
    Backend --> |"search()"| Results["Top-N (ID, Score)"]
```
Sources: [src/python/txtai/ann/base.py:11-15]() | [src/python/txtai/ann/dense/factory.py:11-20]() | [src/python/txtai/scoring/sparse.py:34-49]()

## Base Architecture

All ANN backends inherit from the `ANN` base class, which defines the standard lifecycle for a vector index.

### The ANN Interface
The `ANN` class [src/python/txtai/ann/base.py:11-154]() defines the following key methods:

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `index(embeddings)` | Initial Build | Constructs the index from a full set of vectors. [src/python/txtai/ann/base.py:41-49]() |
| `append(embeddings)` | Incremental Add | Adds new vectors to an existing index. [src/python/txtai/ann/base.py:51-59]() |
| `delete(ids)` | Removal | Removes specific IDs from the index. [src/python/txtai/ann/base.py:61-69]() |
| `search(queries, limit)` | Retrieval | Returns `[(id, score)]` for query vectors. [src/python/txtai/ann/base.py:71-84]() |
| `save(path)` / `load(path)` | Persistence | Handles serialization to disk. [src/python/txtai/ann/base.py:31-39]() |

Sources: [src/python/txtai/ann/base.py:11-154]()

## Dense ANN Backends

Dense backends process standard floating-point or quantized vectors (e.g., from BERT or RoBERTa models).

### Faiss Backend
`Faiss` [src/python/txtai/ann/dense/faiss.py:25-171]() is the default backend. It uses the `index_factory` [src/python/txtai/ann/dense/faiss.py:170-170]() to dynamically build index strings based on data size.

- **Automatic Configuration**: For indices > 5000 rows, it calculates the number of IVF cells using $min(4 \times \sqrt{N}, N/39)$ [src/python/txtai/ann/dense/faiss.py:183-185]().
- **Quantization**: Supports 1-bit to 8-bit scalar quantization via `IndexBinaryIDMap` or `SQ8` components [src/python/txtai/ann/dense/faiss.py:132-145]().
- **Memory Mapping**: Supports `mmap` to keep the index on disk [src/python/txtai/ann/dense/faiss.py:42-42]().

### NumPy and Torch Backends
These are k-nearest neighbor (kNN) backends that perform exact search.
- **NumPy**: Uses `np.dot` for similarity [src/python/txtai/ann/dense/numpy.py:73-73]().
- **Torch**: Extends NumPy to support GPU-accelerated search using `torch.mm` [src/python/txtai/ann/dense/torch.py:32-32]().

### GGML Backend
The `GGML` backend [src/python/txtai/ann/dense/ggml.py:22-89]() stores tensors using the GGUF format. It is optimized for quantized similarity search and can leverage GPU acceleration through the GGML framework [src/python/txtai/ann/dense/ggml.py:106-117]().

### Database-Integrated Backends
- **PGVector**: Stores vectors in PostgreSQL using the `vector` extension [docs/embeddings/configuration/ann.md:102-115]().
- **SQLite-vec**: Uses the `sqlite-vec` extension for SQLite-based vector storage [docs/embeddings/configuration/ann.md:117-129]().

Sources: [src/python/txtai/ann/dense/faiss.py:1-233]() | [src/python/txtai/ann/dense/ggml.py:1-200]() | [docs/embeddings/configuration/ann.md:1-129]()

## Sparse ANN Backends

Sparse backends are optimized for high-dimensional vectors where most values are zero (e.g., BM25 or SPLADE).

### IVFSparse Implementation
`IVFSparse` [src/python/txtai/ann/sparse/ivfsparse.py:29-193]() is a custom implementation that brings IVF-style clustering to sparse matrices.

**Figure 2: IVFSparse Indexing Logic**
```mermaid
sequenceDiagram
    participant E as Embeddings (CSR Matrix)
    participant C as MiniBatchKMeans
    participant B as Blocks (Dict)
    participant S as Storage (Msgpack/SparseArray)

    E->>C: Train on sample (nlist clusters)
    C-->>E: Return Centroids
    E->>B: aggregate() - Group vectors by nearest centroid
    B->>B: prune() - Remove clusters < minpoints
    B->>S: save() - Serialize centroids and data blocks
```
- **Clustering**: Uses `MiniBatchKMeans` to group sparse vectors [src/python/txtai/ann/sparse/ivfsparse.py:206-210]().
- **Search**: Uses `safe_sparse_dot` for efficient matrix multiplication within clusters [src/python/txtai/ann/sparse/ivfsparse.py:133-134]().
- **Persistence**: Custom format using `msgpack` for metadata and `SparseArray` for the matrix data [src/python/txtai/ann/sparse/ivfsparse.py:165-192]().

### PGSparse
`PGSparse` provides sparse vector support within PostgreSQL, allowing hybrid structured and sparse search [test/python/testann/testsparse.py:109-148]().

Sources: [src/python/txtai/ann/sparse/ivfsparse.py:1-220]() | [test/python/testann/testsparse.py:17-166]()

## Configuration and Quantization

Backends are configured via the `ann` section of the embeddings configuration [docs/embeddings/configuration/ann.md:1-12]().

### Scalar Quantization
Quantization reduces the memory footprint by converting 32-bit floats to lower precision.
- **Global Setting**: Set via `quantize` in the `vectors` configuration [docs/embeddings/configuration/vectors.md:100-110]().
- **Backend Support**: Faiss, PGVector, NumPy, and Torch support storing quantized vectors [docs/embeddings/configuration/vectors.md:105-106]().

### Example Configuration
```yaml
embeddings:
  path: sentence-transformers/all-MiniLM-L6-v2
  ann:
    backend: faiss
    faiss:
      components: IVF,Flat
      nprobe: 16
      quantize: 8
```
Sources: [docs/embeddings/configuration/ann.md:14-31]() | [docs/embeddings/configuration/vectors.md:100-110]()

## Performance Tuning

Search performance is primarily controlled by the following parameters:

| Parameter | Backend | Impact |
| :--- | :--- | :--- |
| `nprobe` | Faiss | Number of IVF cells to search. Higher = higher recall, slower. [src/python/txtai/ann/dense/faiss.py:208-220]() |
| `efsearch` | Hnswlib | Size of the dynamic list for the nearest neighbors. [docs/embeddings/configuration/ann.md:51-51]() |
| `searchk` | Annoy | Number of nodes to inspect during search. [docs/embeddings/configuration/ann.md:60-60]() |
| `querysize` | GGML | Buffer size for query processing. [docs/embeddings/configuration/ann.md:70-70]() |

Sources: [src/python/txtai/ann/dense/faiss.py:208-220]() | [docs/embeddings/configuration/ann.md:45-76]()

---

# Page: Database Backends

# Database Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/general.md](docs/embeddings/configuration/general.md)
- [src/python/txtai/database/base.py](src/python/txtai/database/base.py)
- [src/python/txtai/database/duckdb.py](src/python/txtai/database/duckdb.py)
- [src/python/txtai/database/encoder/__init__.py](src/python/txtai/database/encoder/__init__.py)
- [src/python/txtai/database/encoder/base.py](src/python/txtai/database/encoder/base.py)
- [src/python/txtai/database/encoder/factory.py](src/python/txtai/database/encoder/factory.py)
- [src/python/txtai/database/encoder/image.py](src/python/txtai/database/encoder/image.py)
- [src/python/txtai/database/encoder/serialize.py](src/python/txtai/database/encoder/serialize.py)
- [src/python/txtai/database/rdbms.py](src/python/txtai/database/rdbms.py)
- [src/python/txtai/database/schema/statement.py](src/python/txtai/database/schema/statement.py)
- [src/python/txtai/database/sql/__init__.py](src/python/txtai/database/sql/__init__.py)
- [src/python/txtai/database/sql/aggregate.py](src/python/txtai/database/sql/aggregate.py)
- [src/python/txtai/database/sql/base.py](src/python/txtai/database/sql/base.py)
- [src/python/txtai/database/sql/expression.py](src/python/txtai/database/sql/expression.py)
- [src/python/txtai/database/sql/token.py](src/python/txtai/database/sql/token.py)
- [src/python/txtai/database/sqlite.py](src/python/txtai/database/sqlite.py)
- [src/python/txtai/embeddings/index/documents.py](src/python/txtai/embeddings/index/documents.py)
- [src/python/txtai/embeddings/index/indexes.py](src/python/txtai/embeddings/index/indexes.py)
- [test/python/testdatabase/testduckdb.py](test/python/testdatabase/testduckdb.py)
- [test/python/testdatabase/testrdbms.py](test/python/testdatabase/testrdbms.py)
- [test/python/testdatabase/testsql.py](test/python/testdatabase/testsql.py)
- [test/python/testdatabase/testsqlite.py](test/python/testdatabase/testsqlite.py)

</details>



## Purpose and Scope

Database backends in txtai provide content storage for the embeddings database. They store document text, metadata, and objects in a relational format, enabling SQL queries that can be combined with vector similarity search. This page covers the database implementations (SQLite and DuckDB), the `RDBMS` base class, the custom SQL parser that extends standard SQL with txtai-specific features, and the database encoder system for binary objects.

For information about vector storage and ANN indexes, see [ANN Backends](9.2). For persistence and recovery mechanisms, see [Persistence and Recovery](9.4).

## Database Architecture

The database layer uses an abstract base class with concrete implementations for different database engines. The `Database` base class defines the interface, `RDBMS` provides relational-specific logic, while `SQLite` and `DuckDB` provide the engine-specific implementations.

```mermaid
graph TB
    subgraph "Database Layer"
        DatabaseFactory["DatabaseFactory<br/>create()"]
        Database["Database<br/>(Abstract Base)"]
        RDBMS["RDBMS<br/>Relational Base"]
        SQLite["SQLite<br/>Embedded database"]
        DuckDB["DuckDB<br/>Analytics database"]
    end
    
    subgraph "SQL Processing"
        SQL["SQL<br/>Parser & resolver"]
        Expression["Expression<br/>Token processing"]
        Token["Token<br/>Type checking"]
        Aggregate["Aggregate<br/>Result merging"]
    end
    
    subgraph "Object Handling"
        EncoderFactory["EncoderFactory"]
        Encoder["Encoder (Base)"]
        ImageEncoder["ImageEncoder"]
    end
    
    DatabaseFactory --> Database
    Database --> RDBMS
    RDBMS --> SQLite
    RDBMS --> DuckDB
    
    Database --> SQL
    SQL --> Expression
    Expression --> Token
    
    Database --> EncoderFactory
    EncoderFactory --> Encoder
    Encoder --> ImageEncoder
```

**Database Class Hierarchy**

Sources: [src/python/txtai/database/base.py:15-20](); [src/python/txtai/database/rdbms.py:13-17](); [src/python/txtai/database/sqlite.py:11-14](); [src/python/txtai/database/duckdb.py:23-26]()

### Base Database and RDBMS Classes

The `Database` base class encapsulates content storage functionality. It works in conjunction with vector indexes to execute SQL-driven similarity search [src/python/txtai/database/base.py:15-20](). The `RDBMS` class extends this to handle relational operations like `insert`, `delete`, and `reindex` using SQL statements [src/python/txtai/database/rdbms.py:13-17]().

Key responsibilities:
- **Document storage**: Insert, update, and delete document content via `insert()` and `delete()` [src/python/txtai/database/rdbms.py:37-76]().
- **Query parsing**: Transform txtai SQL into database-native queries using the `SQL` class [src/python/txtai/database/base.py:233-233]().
- **Object Encoding**: Support for storing binary objects (like images) using an `encoder` [src/python/txtai/database/base.py:236-237]().

Sources: [src/python/txtai/database/base.py:15-238](); [src/python/txtai/database/rdbms.py:13-110]()

## Implementations: SQLite and DuckDB

### SQLite Implementation

The `SQLite` class provides a backend using the standard library `sqlite3` module. It is the default content storage for txtai.

- **Connection**: Creates connections with `check_same_thread=False` and supports Write-Ahead Logging (WAL) mode [src/python/txtai/database/sqlite.py:16-24]().
- **Functions**: Registers custom Python functions as SQLite UDFs [src/python/txtai/database/sqlite.py:32-39]().
- **Backup**: Implements an efficient `copy()` method using the SQLite Backup API [src/python/txtai/database/sqlite.py:41-58]().

Sources: [src/python/txtai/database/sqlite.py:11-58]()

### DuckDB Implementation

The `DuckDB` class provides a backend optimized for analytical queries and large-scale data processing.

- **Parquet Integration**: Uses Parquet for efficient data export and import during database `copy()` operations [src/python/txtai/database/duckdb.py:86-124]().
- **JSON Extraction**: Uses `json_extract_string` for querying metadata stored in JSON fields [src/python/txtai/database/duckdb.py:67-73]().
- **Parameter Formatting**: Since DuckDB does not support named parameters (e.g., `:param`), the `formatargs()` method converts them to positional `?` markers [src/python/txtai/database/duckdb.py:126-156]().

Sources: [src/python/txtai/database/duckdb.py:23-178]()

## SQL Parser and Query Execution

The SQL parser translates txtai SQL statements into database-native queries. It supports a flexible schema where document metadata is stored in a JSON `data` column.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'select text from txtai where similar(:query)'"]
    end

    subgraph "Code Entity Space"
        SQLClass["SQL.__call__"]
        ExpressionClass["Expression.__call__"]
        Resolver["RDBMS.resolve"]
        JSONCol["json_extract(data, '$.field')"]
    end

    UserQuery --> SQLClass
    SQLClass --> ExpressionClass
    ExpressionClass --> Resolver
    Resolver --> JSONCol
```

**Query Translation Flow**

Sources: [src/python/txtai/database/sql/base.py:31-70](); [src/python/txtai/database/sql/expression.py:25-51](); [src/python/txtai/database/rdbms.py:132-164]()

### SQL Dialect Features

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Bracket Notation** | Access nested JSON fields: `[field.subfield]` | [src/python/txtai/database/sql/expression.py:228-243]() |
| **SIMILAR()** | Integrates vector similarity search into SQL | [src/python/txtai/database/sql/expression.py:245-278]() |
| **Column Resolution** | Maps `id`, `text`, `tags` to internal tables | [src/python/txtai/database/rdbms.py:132-164]() |
| **JSON Mapping** | Unmapped columns default to `json_extract` | [src/python/txtai/database/rdbms.py:162-164]() |

### SIMILAR() and Search Flow

The `SIMILAR()` function is the bridge between vector search and SQL. When a query contains `similar()`, the following occurs:
1. The `SQL` parser extracts similarity parameters and replaces them with a placeholder (e.g., `__SIMILAR__0`) [src/python/txtai/database/sql/expression.py:245-278]().
2. The `Database.search()` method executes the vector search to get a list of `(indexid, score)` [src/python/txtai/database/base.py:116-141]().
3. The `Database.embed()` method replaces the placeholder with a SQL `IN` clause containing the matching internal IDs [src/python/txtai/database/base.py:150-155]().

Sources: [src/python/txtai/database/base.py:116-164](); [src/python/txtai/database/sql/expression.py:245-278]()

## Database Encoder System

The database can store non-text objects (images, audio, etc.) in a binary `object` column. The `Encoder` system handles the serialization and deserialization of these objects.

### ImageEncoder
The `ImageEncoder` uses the PIL (Pillow) library to compress images into byte streams while preserving the original format [src/python/txtai/database/encoder/image.py:18-43]().

- **encode(obj)**: Saves a PIL Image object to a `BytesIO` stream and returns the raw bytes [src/python/txtai/database/encoder/image.py:31-39]().
- **decode(data)**: Reconstructs a PIL Image from raw bytes [src/python/txtai/database/encoder/image.py:41-43]().

Sources: [src/python/txtai/database/encoder/image.py:18-43](); [src/python/txtai/database/encoder/factory.py:1-25]()

## Database Schema

The `RDBMS` backends utilize a standard schema defined in `Statement`:
- **documents**: Stores document-level metadata in a JSON `data` column [src/python/txtai/database/schema/statement.py:1-20]().
- **sections**: Stores the searchable text content and maps it to an `indexid` [src/python/txtai/database/schema/statement.py:1-20]().
- **objects**: Stores binary data for documents that include non-text objects [src/python/txtai/database/schema/statement.py:1-20]().

Sources: [src/python/txtai/database/schema/statement.py:1-40](); [src/python/txtai/database/rdbms.py:37-63]()

---

# Page: Persistence and Recovery

# Persistence and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/cloud.md](docs/embeddings/configuration/cloud.md)
- [docs/embeddings/configuration/index.md](docs/embeddings/configuration/index.md)
- [src/python/txtai/archive/__init__.py](src/python/txtai/archive/__init__.py)
- [src/python/txtai/archive/base.py](src/python/txtai/archive/base.py)
- [src/python/txtai/archive/compress.py](src/python/txtai/archive/compress.py)
- [src/python/txtai/archive/factory.py](src/python/txtai/archive/factory.py)
- [src/python/txtai/archive/tar.py](src/python/txtai/archive/tar.py)
- [src/python/txtai/archive/zip.py](src/python/txtai/archive/zip.py)
- [src/python/txtai/cloud/__init__.py](src/python/txtai/cloud/__init__.py)
- [src/python/txtai/cloud/base.py](src/python/txtai/cloud/base.py)
- [src/python/txtai/cloud/factory.py](src/python/txtai/cloud/factory.py)
- [src/python/txtai/cloud/hub.py](src/python/txtai/cloud/hub.py)
- [src/python/txtai/cloud/storage.py](src/python/txtai/cloud/storage.py)
- [src/python/txtai/serialize/__init__.py](src/python/txtai/serialize/__init__.py)
- [src/python/txtai/serialize/base.py](src/python/txtai/serialize/base.py)
- [src/python/txtai/serialize/errors.py](src/python/txtai/serialize/errors.py)
- [src/python/txtai/serialize/factory.py](src/python/txtai/serialize/factory.py)
- [src/python/txtai/serialize/messagepack.py](src/python/txtai/serialize/messagepack.py)
- [src/python/txtai/serialize/pickle.py](src/python/txtai/serialize/pickle.py)
- [src/python/txtai/serialize/serializer.py](src/python/txtai/serialize/serializer.py)
- [src/python/txtai/workflow/task/storage.py](src/python/txtai/workflow/task/storage.py)
- [test/python/testarchive.py](test/python/testarchive.py)
- [test/python/testcloud.py](test/python/testcloud.py)
- [test/python/testserialize.py](test/python/testserialize.py)

</details>



This document explains how txtai persists embeddings indexes to storage and recovers from interrupted indexing operations. Persistence enables saving and loading complete embeddings databases to local directories, compressed archives, or cloud storage. Recovery enables resuming indexing operations that were interrupted before completion.

## Overview

The persistence system in txtai handles the serialization and deserialization of all embeddings database components. The recovery system enables checkpointing during long-running indexing operations to prevent data loss.

```mermaid
graph TB
    subgraph "Persistence Flow"
        Save["Embeddings.save()"]
        
        subgraph "Components to Save"
            Config["Configuration<br/>config.json"]
            ANN["ANN Index<br/>embeddings/"]
            DB["Database<br/>documents/"]
            Scoring["Scoring Index<br/>scoring/"]
            Graph["Graph Network<br/>graph/"]
            LSA["Reducer Model<br/>lsa/"]
            IDs["Index IDs<br/>ids"]
            Indexes["Subindexes<br/>indexes/"]
        end
        
        subgraph "Storage Targets"
            LocalDir["Local Directory"]
            Archive["Archive File<br/>.tar.gz, .zip, etc"]
            Cloud["Cloud Storage<br/>S3/GCS/Azure"]
        end
    end
    
    subgraph "Load Flow"
        Load["Embeddings.load()"]
        CloudDownload["CloudFactory.load()"]
        ArchiveExtract["ArchiveFactory.load()"]
        ConfigLoad["Configuration.load()"]
        
        ComponentLoad["Load Individual<br/>Components"]
    end
    
    Save --> Config
    Save --> ANN
    Save --> DB
    Save --> Scoring
    Save --> Graph
    Save --> LSA
    Save --> IDs
    Save --> Indexes
    
    Config --> LocalDir
    ANN --> LocalDir
    DB --> LocalDir
    Scoring --> LocalDir
    Graph --> LocalDir
    LSA --> LocalDir
    IDs --> LocalDir
    Indexes --> LocalDir
    
    LocalDir --> Archive
    Archive --> Cloud
    LocalDir --> Cloud
    
    Cloud --> CloudDownload
    CloudDownload --> ArchiveExtract
    ArchiveExtract --> ConfigLoad
    ConfigLoad --> ComponentLoad
    ComponentLoad --> Load
```

**Sources:** [src/python/txtai/embeddings/base.py:605-662](), [src/python/txtai/embeddings/base.py:532-603]()

## Save and Load Operations

The `Embeddings` class provides `save()` and `load()` methods for persisting and restoring complete embeddings databases.

### Save Method

The `save()` method serializes all active components to a target location:

```mermaid
graph LR
    Input["path parameter"]
    CheckArchive["checkarchive()<br/>Check if archive format"]
    
    subgraph "Save Operations"
        direction TB
        MakeDir["Create output directory"]
        SaveConfig["Configuration.save()"]
        SaveANN["ann.save()"]
        SaveReducer["reducer.save()"]
        SaveIDs["ids.save()"]
        SaveDB["database.save()"]
        SaveScoring["scoring.save()"]
        SaveIndexes["indexes.save()"]
        SaveGraph["graph.save()"]
    end
    
    CreateArchive["archive.save()<br/>Compress to archive"]
    UploadCloud["cloud.save()<br/>Upload to cloud"]
    
    Input --> CheckArchive
    CheckArchive --> MakeDir
    MakeDir --> SaveConfig
    SaveConfig --> SaveANN
    SaveANN --> SaveReducer
    SaveReducer --> SaveIDs
    SaveIDs --> SaveDB
    SaveDB --> SaveScoring
    SaveScoring --> SaveIndexes
    SaveIndexes --> SaveGraph
    SaveGraph --> CreateArchive
    CreateArchive --> UploadCloud
```

**Key Implementation Details:**

| Component | Path | Required |
|-----------|------|----------|
| Configuration | `{path}/config.json` | Always |
| ANN Index | `{path}/embeddings` | If `ann` exists |
| Reducer (LSA) | `{path}/lsa` | If `reducer` exists |
| Index IDs | `{path}/ids` | If `ids` exists |
| Database | `{path}/documents` | If `database` exists |
| Scoring | `{path}/scoring` | If `scoring` exists |
| Subindexes | `{path}/indexes` | If `indexes` exists |
| Graph | `{path}/graph` | If `graph` exists |

**Sources:** [src/python/txtai/embeddings/base.py:605-662]()

### Load Method

The `load()` method restores an embeddings database from storage:

```mermaid
graph TB
    Input["path + cloud config"]
    
    subgraph "Pre-Load Processing"
        CloudCheck{"Cloud storage?"}
        CloudDownload["CloudFactory.load()<br/>Download from cloud"]
        ArchiveCheck{"Archive file?"}
        ArchiveExtract["ArchiveFactory.load()<br/>Extract archive"]
    end
    
    subgraph "Component Loading"
        LoadConfig["Configuration.load()<br/>Load config.json"]
        ApplyOverrides["Apply config overrides"]
        
        CreateANN["createann()"]
        LoadANN["ann.load()"]
        
        CreateReducer["Create Reducer"]
        LoadReducer["reducer.load()"]
        
        CreateIDs["createids()"]
        LoadIDs["ids.load()"]
        
        CreateDB["createdatabase()"]
        LoadDB["database.load()"]
        
        CreateScoring["createscoring()"]
        LoadScoring["scoring.load()"]
        
        CreateIndexes["createindexes()"]
        LoadIndexes["indexes.load()"]
        
        CreateGraph["creategraph()"]
        LoadGraph["graph.load()"]
        
        LoadVectors["loadvectors()<br/>Load vector model"]
        LoadQuery["loadquery()<br/>Load query model"]
    end
    
    Input --> CloudCheck
    CloudCheck -->|Yes| CloudDownload
    CloudCheck -->|No| ArchiveCheck
    CloudDownload --> ArchiveCheck
    
    ArchiveCheck -->|Yes| ArchiveExtract
    ArchiveCheck -->|No| LoadConfig
    ArchiveExtract --> LoadConfig
    
    LoadConfig --> ApplyOverrides
    ApplyOverrides --> CreateANN
    CreateANN --> LoadANN
    LoadANN --> CreateReducer
    CreateReducer --> LoadReducer
    LoadReducer --> CreateIDs
    CreateIDs --> LoadIDs
    LoadIDs --> CreateDB
    CreateDB --> LoadDB
    LoadDB --> CreateScoring
    CreateScoring --> LoadScoring
    LoadScoring --> CreateIndexes
    CreateIndexes --> LoadIndexes
    LoadIndexes --> CreateGraph
    CreateGraph --> LoadGraph
    LoadGraph --> LoadVectors
    LoadVectors --> LoadQuery
```

**Sources:** [src/python/txtai/embeddings/base.py:532-603]()

### Exists Method

The `exists()` method checks if an index exists at a given path without loading it:

```python
# Check local path
if embeddings.exists("/path/to/index"):
    embeddings.load("/path/to/index")

# Check cloud storage
if embeddings.exists("index-name", cloud={"provider": "s3", "bucket": "mybucket"}):
    embeddings.load("index-name", cloud={"provider": "s3", "bucket": "mybucket"})
```

The method returns `True` if:
- A `config.json` or `config` file exists at the path
- The configuration contains an `offset` parameter (indicating a valid index)

**Sources:** [src/python/txtai/embeddings/base.py:506-530]()

## Archive Formats

txtai supports automatic compression when saving to archive formats via `ArchiveFactory`. The archive type is detected from the file extension.

### Supported Archive Formats

| Extension | Compression | Class | Notes |
|-----------|-------------|-------|-------|
| `.tar.gz` | gzip | `Tar` | Most common format |
| `.tar.bz2` | bzip2 | `Tar` | Higher compression ratio |
| `.tar.xz` | xz/lzma | `Tar` | Best compression, slower |
| `.zip` | deflate | `Zip` | Windows-friendly |

**Sources:** [src/python/txtai/archive/tar.py:11-12](), [src/python/txtai/archive/zip.py:12-13](), [src/python/txtai/archive/tar.py:40-54]()

### Archive Workflow

```mermaid
graph LR
    SaveCall["embeddings.save('index.tar.gz')"]
    
    subgraph "Archive Detection"
        CheckExt["checkarchive()<br/>Detect archive extension"]
        CreateTemp["archive.path()<br/>Create temp directory"]
    end
    
    subgraph "Component Saving"
        SaveComponents["Save all components<br/>to temp directory"]
    end
    
    subgraph "Archive Creation"
        Compress["archive.save()<br/>Create archive file"]
    end
    
    SaveCall --> CheckExt
    CheckExt --> CreateTemp
    CreateTemp --> SaveComponents
    SaveComponents --> Compress
```

**Implementation:**

The `checkarchive()` method detects archive formats by extension. During load operations, archives are automatically extracted using the `unpack` method of the respective `Compress` subclass.

```python
# From src/python/txtai/archive/tar.py
def unpack(self, path, output):
    compression = self.compression(path)
    with tarfile.open(path, f"r:{compression}" if compression else "r") as tar:
        # Security validation to prevent path traversal
        for member in tar.getmembers():
            fullpath = os.path.join(path, member.name)
            if not self.validate(path, fullpath) or member.issym() or member.islnk():
                raise IOError(f"Invalid tar entry: {member.name}")
        tar.extractall(output)
```

**Sources:** [src/python/txtai/embeddings/base.py:921-940](), [src/python/txtai/archive/tar.py:23-38](), [src/python/txtai/archive/zip.py:27-36](), [test/python/testarchive.py:23-51]()

## Cloud Storage Integration

txtai integrates with cloud storage providers through the `CloudFactory` class and specific provider implementations like `ObjectStorage` (backed by `apache-libcloud`) and `HuggingFaceHub`.

### Cloud Providers

| Provider | Implementation Class | Notes |
|----------|----------------------|-------|
| `huggingface-hub` | `HuggingFaceHub` | Integration with HF Model Hub [src/python/txtai/cloud/hub.py:15]() |
| `s3`, `azure`, `gs`, etc. | `ObjectStorage` | Uses Apache Libcloud [src/python/txtai/cloud/storage.py:20]() |
| Custom | User Defined | Full class path specified in `provider` [docs/embeddings/configuration/cloud.md:18]() |

### Cloud Storage Workflow

```mermaid
sequenceDiagram
    participant App as Application
    participant Emb as Embeddings
    participant Cloud as CloudFactory
    participant Storage as Cloud Provider
    
    Note over App,Storage: Save Operation
    App->>Emb: save(path, cloud=config)
    Emb->>Emb: Save to local temp directory
    Emb->>Cloud: createcloud(config)
    Cloud-->>Emb: Cloud instance
    Emb->>Cloud: cloud.save(path)
    Cloud->>Storage: Upload files
    Storage-->>Cloud: Success
    Cloud-->>Emb: Complete
    Emb->>Emb: Cleanup temp directory
```

**Sources:** [src/python/txtai/cloud/storage.py:94-104](), [src/python/txtai/cloud/hub.py:52-69](), [docs/embeddings/configuration/cloud.md:1-25]()

## Serialization Module

The `serialize` module provides a unified interface for data serialization using different formats, primarily `MessagePack` and `Pickle`.

### MessagePack
`MessagePack` is the default serializer for many internal operations, supporting both standard and streaming modes.

- **Class**: `MessagePack` [src/python/txtai/serialize/messagepack.py:13]()
- **Methods**: `loadbytes`, `savebytes`, `loadstream`, `savestream` [src/python/txtai/serialize/messagepack.py:28-42]()

### Pickle
`Pickle` is supported but restricted for security. It requires explicit enablement via the `ALLOW_PICKLE` environment variable or the `allowpickle` constructor parameter.

- **Class**: `Pickle` [src/python/txtai/serialize/pickle.py:16]()
- **Security**: The `allow()` method checks for `ALLOW_PICKLE=True` before proceeding with any operation [src/python/txtai/serialize/pickle.py:69-98]().

**Sources:** [src/python/txtai/serialize/messagepack.py:13-43](), [src/python/txtai/serialize/pickle.py:16-98](), [test/python/testserialize.py:30-63]()

## Checkpoint and Recovery System

The checkpoint system enables resuming interrupted indexing operations by persisting intermediate states.

### Recovery Architecture

```mermaid
graph TB
    subgraph "Indexing with Checkpoints"
        IndexCall["embeddings.index(documents,<br/>checkpoint='/path/to/checkpoint')"]
        
        subgraph "Checkpoint Generation"
            VectorsID["vectorsid()<br/>Deterministic ID"]
            SpoolFile["spool()<br/>checkpoint/vectorsid"]
            SaveBatch["Save embeddings to file"]
        end
        
        subgraph "Recovery on Restart"
            RecoveryCheck["Recovery(checkpoint, vectorsid)"]
            LoadPrevious["Load saved batches"]
            Resume["Resume from last checkpoint"]
        end
    end
    
    IndexCall --> VectorsID
    VectorsID --> SpoolFile
    SpoolFile --> SaveBatch
    SaveBatch --> RecoveryCheck
    RecoveryCheck --> LoadPrevious
    LoadPrevious --> Resume
```

### Vectors ID and Spooling
The `vectorsid` is a deterministic UUID generated from the vector configuration [src/python/txtai/vectors/base.py:245-259](). The `spool` method handles file creation in the checkpoint directory [src/python/txtai/vectors/base.py:261-279]().

**Sources:** [src/python/txtai/vectors/base.py:245-279](), [src/python/txtai/vectors/base.py:125-127]()

## Storage Task
The `StorageTask` in the workflow system allows processing objects directly from cloud storage buckets using `libcloud`.

- **Class**: `StorageTask` [src/python/txtai/workflow/task/storage.py:19]()
- **Functionality**: Lists objects in a container and processes them as part of a workflow [src/python/txtai/workflow/task/storage.py:78-110]().

**Sources:** [src/python/txtai/workflow/task/storage.py:19-111]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/ann/dense/__init__.py](src/python/txtai/ann/dense/__init__.py)
- [src/python/txtai/ann/dense/annoy.py](src/python/txtai/ann/dense/annoy.py)
- [src/python/txtai/ann/dense/factory.py](src/python/txtai/ann/dense/factory.py)
- [src/python/txtai/ann/dense/faiss.py](src/python/txtai/ann/dense/faiss.py)
- [src/python/txtai/ann/dense/ggml.py](src/python/txtai/ann/dense/ggml.py)
- [src/python/txtai/ann/dense/hnsw.py](src/python/txtai/ann/dense/hnsw.py)
- [src/python/txtai/ann/dense/numpy.py](src/python/txtai/ann/dense/numpy.py)
- [src/python/txtai/ann/dense/pgvector.py](src/python/txtai/ann/dense/pgvector.py)
- [src/python/txtai/ann/dense/sqlite.py](src/python/txtai/ann/dense/sqlite.py)
- [src/python/txtai/ann/dense/torch.py](src/python/txtai/ann/dense/torch.py)
- [src/python/txtai/models/__init__.py](src/python/txtai/models/__init__.py)
- [src/python/txtai/models/onnx.py](src/python/txtai/models/onnx.py)
- [src/python/txtai/models/registry.py](src/python/txtai/models/registry.py)
- [src/python/txtai/pipeline/train/hfonnx.py](src/python/txtai/pipeline/train/hfonnx.py)
- [test/python/testann/testdense.py](test/python/testann/testdense.py)

</details>



This page describes quantization implementations in txtai for memory optimization. Quantization reduces memory usage by representing floating-point embeddings with lower precision (1-8 bits) at the cost of some accuracy.

For information about vector models and encoding, see [Vector Models](9.1). For ANN backend implementations, see [ANN Backends](9.2).

## Overview

txtai implements multiple quantization strategies across different components:

1.  **Scalar quantization** for embeddings vectors in the `Vectors` base class.
2.  **PyTorch tensor quantization** using `bitsandbytes` for GPU acceleration in the `Torch` ANN backend [src/python/txtai/ann/dense/torch.py:39-56]().
3.  **GGML quantization** for ANN indexes using the GGUF format [src/python/txtai/ann/dense/ggml.py:35-42]().
4.  **Faiss binary indexes** for 1-bit quantized vectors using binary factories [src/python/txtai/ann/dense/faiss.py:160-167]().
5.  **ONNX model quantization** for transformer inference optimization [src/python/txtai/pipeline/train/hfonnx.py:76-80]().

### Quantization Data Flow

The following diagram associates system quantization entry points with their respective code entities and storage formats.

Title: Quantization Implementations and Data Flow
```mermaid
graph TB
    subgraph "Quantization Entry Points"
        VectorsConfig["Vectors config<br/>quantize: 1-8"]
        ANNConfig["ANN config<br/>backend-specific"]
        HFOnnxCall["HFOnnx()(..., quantize=True)"]
    end
    
    subgraph "Code Entity Space"
        VectorsQuantize["Vectors.quantize()"]
        TorchQuantize["txtai.ann.dense.torch.Torch.quantize()"]
        GGMLTensors["txtai.ann.dense.ggml.GGMLTensors"]
        FaissBinary["txtai.ann.dense.faiss.Faiss.create()"]
        OnnxQuantize["txtai.pipeline.train.hfonnx.HFOnnx.quantization()"]
    end
    
    subgraph "Storage / Library"
        PackedBits["np.packbits()"]
        BitsandBytes["bitsandbytes library"]
        GGUFFormat["GGUF format via GGML"]
        FaissIndex["Faiss Binary Index"]
        OnnxModel["quantized .onnx"]
    end
    
    VectorsConfig --> VectorsQuantize
    ANNConfig --> TorchQuantize
    ANNConfig --> GGMLTensors
    ANNConfig --> FaissBinary
    HFOnnxCall --> OnnxQuantize
    
    VectorsQuantize --> PackedBits
    TorchQuantize --> BitsandBytes
    GGMLTensors --> GGUFFormat
    FaissBinary --> FaissIndex
    OnnxQuantize --> OnnxModel
```
Sources: [src/python/txtai/ann/dense/torch.py:39-56](), [src/python/txtai/ann/dense/ggml.py:106-117](), [src/python/txtai/ann/dense/faiss.py:160-167](), [src/python/txtai/pipeline/train/hfonnx.py:89-118]()

## Scalar Quantization for Embeddings

The `Vectors` base class implements scalar quantization to compress embeddings from 32-bit floats to 1-8 bit integers. This is the most general quantization mechanism.

### Configuration
Scalar quantization is enabled via the `quantize` parameter. In the `Faiss` and `NumPy` backends, this is parsed during initialization [src/python/txtai/ann/dense/faiss.py:34-35](), [src/python/txtai/ann/dense/numpy.py:28-29]().

### Implementation Details
For `NumPy` and `Faiss` backends, if `qbits` is set, specific binary operations are triggered. For example, `Faiss` switches to `read_index_binary` and `write_index_binary` [src/python/txtai/ann/dense/faiss.py:39-42](), [src/python/txtai/ann/dense/faiss.py:107-110]().

The `NumPy` backend implements a `hammingscore` method to calculate similarity for quantized vectors [src/python/txtai/ann/dense/numpy.py:175-202]():

| Step | Operation | Purpose |
| :--- | :--- | :--- |
| 1 | `1 << np.arange(8)` | Build bit lookup table |
| 2 | `self.xor(...)` | Find differing bits between query and backend |
| 3 | `table[delta].sum(...)` | Count total bit differences |
| 4 | `1.0 - (diff / total)` | Calculate similarity score |

Sources: [src/python/txtai/ann/dense/numpy.py:175-202](), [src/python/txtai/ann/dense/faiss.py:30-42]()

## ANN Backend Quantization

### PyTorch Backend with bitsandbytes
The `Torch` backend (inheriting from `NumPy`) uses the `bitsandbytes` library for GPU-accelerated quantization [src/python/txtai/ann/dense/torch.py:9-22]().

It supports `int8` and `4bit` (including `nf4` and `fp4`) quantization types [src/python/txtai/ann/dense/torch.py:48-53](). 

Title: PyTorch Quantization Logic
```mermaid
graph TD
    subgraph "txtai.ann.dense.torch.Torch"
        Index["index(embeddings)"]
        Append["append(embeddings)"]
        Search["search(queries)"]
    end

    subgraph "QuantizeContext"
        Enter["__enter__: dequantize()"]
        Exit["__exit__: quantize()"]
    end

    subgraph "bitsandbytes"
        Q4["quantize_4bit"]
        Q8["int8_vectorwise_quant"]
        M4["matmul_4bit"]
        M8["int8_linear_matmul"]
    end

    Index --> Enter
    Append --> Enter
    Enter --> Exit
    Exit --> Q4
    Exit --> Q8
    Search --> M4
    Search --> M8
```
Sources: [src/python/txtai/ann/dense/torch.py:58-68](), [src/python/txtai/ann/dense/torch.py:133-152](), [src/python/txtai/ann/dense/torch.py:211-223]()

When indexing or appending, the `QuantizeContext` temporarily dequantizes the existing backend tensor to allow concatenation or modification before re-quantizing the entire set [src/python/txtai/ann/dense/torch.py:211-223]().

### GGML Backend
The `GGML` backend provides an interface to `ggml` tensors and `GGUF` files [src/python/txtai/ann/dense/ggml.py:22-25](). It supports various quantization formats (e.g., `Q4_0`) via the `quantize` setting [test/python/testann/testdense.py:124-129]().

Key operations in `GGMLTensors`:
*   **Indexing**: Creates tensors and computes a graph for matrix multiplication [src/python/txtai/ann/dense/ggml.py:164-182]().
*   **Search**: Uses `ggml_backend_graph_compute` to perform high-speed similarity search on quantized data [src/python/txtai/ann/dense/ggml.py:224-247]().

Sources: [src/python/txtai/ann/dense/ggml.py:101-257](), [test/python/testann/testdense.py:124-157]()

### Faiss Backend
`Faiss` handles quantization by selecting specific index components. If `quantize` is an integer, it derives storage settings like `SQ` (Scalar Quantizer) or binary components [src/python/txtai/ann/dense/faiss.py:131-145]().

*   **Binary Indexing**: If `qbits` is active, it uses `index_binary_factory` and `IndexBinaryIDMap` [src/python/txtai/ann/dense/faiss.py:160-167]().
*   **Component Strings**: Automatically formats strings like `BIVF` for binary inverted file indexes or `IVF...,SQ8` for scalar quantized indexes [src/python/txtai/ann/dense/faiss.py:143-145]().

Sources: [src/python/txtai/ann/dense/faiss.py:112-145](), [src/python/txtai/ann/dense/faiss.py:159-171]()

## ONNX Model Quantization

The `HFOnnx` pipeline exports Hugging Face models to ONNX with an optional quantization step [src/python/txtai/pipeline/train/hfonnx.py:27-32]().

### Implementation
The `quantization` method in `HFOnnx` uses `onnxruntime.quantization.quantize_dynamic` [src/python/txtai/pipeline/train/hfonnx.py:89-118]().

1.  **Export**: The model is first exported using `torch.onnx.export` [src/python/txtai/pipeline/train/hfonnx.py:63-73]().
2.  **Quantize**: If `quantize=True`, it calls `quantize_dynamic` with `MatMulConstBOnly: False` [src/python/txtai/pipeline/train/hfonnx.py:111]().
3.  **Inference**: The resulting `.onnx` model can be loaded via `OnnxModel`, which creates an `onnxruntime.InferenceSession` [src/python/txtai/models/onnx.py:25-46]().

Sources: [src/python/txtai/pipeline/train/hfonnx.py:89-118](), [src/python/txtai/models/onnx.py:40-46]()

## Summary of Quantization Support

| Backend | Bit Depth | Implementation | Library |
| :--- | :--- | :--- | :--- |
| **NumPy** | 1-8 bit | Scalar Quantization + Hamming | `numpy` |
| **Faiss** | 1-8 bit | SQ8, BFlat, BIVF | `faiss` |
| **Torch** | 4, 8 bit | int8, nf4, fp4 | `bitsandbytes` |
| **GGML** | 4, 5, 8 bit | Q4_0, Q4_1, Q8_0, etc. | `ggml-python` |
| **PGVector** | 1, 16 bit | BIT, HALFVEC | `pgvector` |

Sources: [src/python/txtai/ann/dense/numpy.py:27-29](), [src/python/txtai/ann/dense/faiss.py:131-136](), [src/python/txtai/ann/dense/torch.py:48-53](), [src/python/txtai/ann/dense/pgvector.py:233-240]()

---

# Page: Scoring Methods

# Scoring Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/embeddings/configuration/database.md](docs/embeddings/configuration/database.md)
- [docs/embeddings/configuration/graph.md](docs/embeddings/configuration/graph.md)
- [docs/embeddings/configuration/scoring.md](docs/embeddings/configuration/scoring.md)
- [src/python/txtai/database/__init__.py](src/python/txtai/database/__init__.py)
- [src/python/txtai/database/client.py](src/python/txtai/database/client.py)
- [src/python/txtai/database/factory.py](src/python/txtai/database/factory.py)
- [src/python/txtai/embeddings/index/indexids.py](src/python/txtai/embeddings/index/indexids.py)
- [src/python/txtai/embeddings/search/__init__.py](src/python/txtai/embeddings/search/__init__.py)
- [src/python/txtai/embeddings/search/base.py](src/python/txtai/embeddings/search/base.py)
- [src/python/txtai/embeddings/search/hybrid.py](src/python/txtai/embeddings/search/hybrid.py)
- [src/python/txtai/embeddings/search/ids.py](src/python/txtai/embeddings/search/ids.py)
- [src/python/txtai/graph/rdbms.py](src/python/txtai/graph/rdbms.py)
- [src/python/txtai/scoring/__init__.py](src/python/txtai/scoring/__init__.py)
- [src/python/txtai/scoring/base.py](src/python/txtai/scoring/base.py)
- [src/python/txtai/scoring/bm25.py](src/python/txtai/scoring/bm25.py)
- [src/python/txtai/scoring/factory.py](src/python/txtai/scoring/factory.py)
- [src/python/txtai/scoring/normalize.py](src/python/txtai/scoring/normalize.py)
- [src/python/txtai/scoring/pgtext.py](src/python/txtai/scoring/pgtext.py)
- [src/python/txtai/scoring/sif.py](src/python/txtai/scoring/sif.py)
- [src/python/txtai/scoring/tfidf.py](src/python/txtai/scoring/tfidf.py)
- [src/python/txtai/workflow/execute.py](src/python/txtai/workflow/execute.py)
- [test/python/testdatabase/testclient.py](test/python/testdatabase/testclient.py)
- [test/python/testscoring/testkeyword.py](test/python/testscoring/testkeyword.py)

</details>



This page documents the scoring methods available in txtai for weighting text relevance. Scoring methods form a key component of txtai's searching capabilities, especially for keyword-based search, hybrid search combining sparse and dense vectors, and term weighting for word embeddings.

## Overview of Scoring in txtai

Scoring methods in txtai provide algorithms for determining the relevance of documents to a query based on lexical matching. These methods are particularly important for:

1.  **Sparse/Keyword Indexing**: Building inverted indexes when the `terms` parameter is enabled [docs/embeddings/configuration/scoring.md:7-8]().
2.  **Word Vector Term Weighting**: Weighting tokens for word-vector-based document embeddings [docs/embeddings/configuration/scoring.md:9-10]().
3.  **Hybrid Search**: Combining dense vector similarity with sparse keyword matching [src/python/txtai/embeddings/search/base.py:107-119]().
4.  **PostgreSQL Full-Text Search**: Offloading keyword search to a Postgres backend via `pgtext` [src/python/txtai/scoring/pgtext.py:23-26]().

### Natural Language to Code Entity Mapping

The following diagram bridges high-level search concepts to the specific classes and methods implemented in the scoring module.

**Scoring System Architecture**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NQ["Natural Language Query"]
        ND["Document Collection"]
    end

    subgraph "Code Entity Space: txtai.scoring"
        SF["ScoringFactory.create()"] --> |"Instantiates"| SI["Scoring (Base Class)"]
        SI -.-> |"Inherited by"| BM["BM25"]
        SI -.-> |"Inherited by"| TF["TFIDF"]
        SI -.-> |"Inherited by"| SIF["SIF"]
        SI -.-> |"Inherited by"| PG["PGText"]
        SI -.-> |"Inherited by"| SP["Sparse"]
        
        SI --> |"weights()"| TW["Term Weighting"]
        SI --> |"search()"| SS["Sparse Search"]
        SI --> |"index()"| IX["Indexing"]
    end

    subgraph "Storage & Normalization"
        TR["Terms (Class)"]
        NR["Normalize (Class)"]
    end

    NQ --> SS
    ND --> IX
    IX --> TR
    SS --> NR
```
Sources: [src/python/txtai/scoring/base.py:6-9](), [src/python/txtai/scoring/factory.py:14-17](), [src/python/txtai/scoring/normalize.py:8-9](), [src/python/txtai/scoring/terms.py:11-12]()

## Scoring Architecture

The scoring system follows a factory pattern. The `ScoringFactory` resolves the requested method and returns a specialized implementation.

### Class Hierarchy and Key Functions

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `Scoring` | Base interface for all scoring logic | `insert`, `index`, `search`, `weights` |
| `TFIDF` | Standard Term Frequency-Inverse Document Frequency | `computeidf`, `score`, `addstats` |
| `BM25` | Best Matching 25 (improves on TF-IDF) | `computeidf`, `score` |
| `SIF` | Smooth Inverse Frequency for sentence embeddings | `score` |
| `PGText` | PostgreSQL Full-Text Search integration | `initialize`, `search`, `insert` |
| `Sparse` | Sparse vector model integration (e.g., SPLADE) | `search`, `index` |

Sources: [src/python/txtai/scoring/base.py:6-9](), [src/python/txtai/scoring/tfidf.py:21-24](), [src/python/txtai/scoring/pgtext.py:23-26](), [src/python/txtai/scoring/factory.py:14-17]()

## Scoring Methods

### BM25 and TF-IDF
BM25 is the default scoring method [src/python/txtai/scoring/factory.py:40-43](). It builds upon `TFIDF` by adding parameters for term frequency saturation (`k1`) and document length normalization (`b`) [src/python/txtai/scoring/bm25.py:10-29]().

### SIF (Smooth Inverse Frequency)
SIF weights tokens based on their probability in the corpus, specifically using the formula `a / (a + p(w))` where `a` is a smoothing parameter [src/python/txtai/scoring/sif.py:10-32]().

### PGText (PostgreSQL Search)
`PGText` uses SQLAlchemy to interface with a Postgres database [src/python/txtai/scoring/pgtext.py:31-35](). It creates a `TSVECTOR` column using `to_tsvector` and searches using `ts_rank` and `plainto_tsquery` [src/python/txtai/scoring/pgtext.py:150-168](), [src/python/txtai/scoring/pgtext.py:74-86]().

### Sparse Vectors
The `sparse` method combines a sparse vector model with a sparse ANN index (backends like `ivfsparse` or `pgsparse`) [docs/embeddings/configuration/scoring.md:28-42]().

## Score Normalization

txtai provides two primary ways to normalize scores to a `[0, 1]` range.

### Default Normalization
Uses index statistics (average score) to scale results. The max score is calculated as `min(top_score + avg_score, 6 * avg_score)` [src/python/txtai/scoring/normalize.py:60-76]().

### Bayesian (BB25) Normalization
Enabled via `normalize: "bayes"`. It uses dynamic candidate score statistics to map scores to probabilities [docs/embeddings/configuration/scoring.md:89-97]().
- **Beta**: Dynamically derived as the `median` of candidate scores [src/python/txtai/scoring/normalize.py:102-103]().
- **Alpha**: Scaled by the standard deviation of scores [src/python/txtai/scoring/normalize.py:105-107]().
- **Transform**: Applies a sigmoid likelihood transform [src/python/txtai/scoring/normalize.py:112-113]().

Sources: [src/python/txtai/scoring/normalize.py:8-16](), [docs/embeddings/configuration/scoring.md:84-98]()

## Hybrid Search Integration

Hybrid search combines dense (ANN) and sparse (Scoring) results. The `Hybrid` class selects a fusion strategy based on the scoring configuration [src/python/txtai/embeddings/search/hybrid.py:8-16]().

**Hybrid Search Data Flow**
```mermaid
flowchart LR
    subgraph "Input"
        Q["Query"]
    end

    subgraph "Search Execution"
        direction TB
        AS["Search.dense()"]
        SS["Search.sparse()"]
    end

    subgraph "Fusion Logic: Hybrid Class"
        HF["Hybrid.__call__"]
        LO["LogOdds (Bayesian)"]
        CX["Convex (Normalized)"]
        RRF["RRF (Unnormalized)"]
    end

    Q --> AS
    Q --> SS
    AS --> |"Dense Results"| HF
    SS --> |"Sparse Results"| HF
    
    HF --> |"If isbayes()"| LO
    HF --> |"If isnormalized()"| CX
    HF --> |"Else"| RRF
    
    LO --> Results
    CX --> Results
    RRF --> Results
```
Sources: [src/python/txtai/embeddings/search/base.py:107-119](), [src/python/txtai/embeddings/search/hybrid.py:12-31]()

### Fusion Strategies
1.  **Log-Odds Conjunction**: Used for Bayesian (BB25) normalized scores. Calibrates dense scores via dynamic sigmoid and fuses via weighted mean log-odds [src/python/txtai/embeddings/search/hybrid.py:108-118]().
2.  **Convex Combination**: A simple weighted sum of scores for standard normalized results [src/python/txtai/embeddings/search/hybrid.py:63-83]().
3.  **Reciprocal Rank Fusion (RRF)**: Used when scores are unnormalized, relying on the rank position of results [src/python/txtai/embeddings/search/hybrid.py:85-105]().

## Configuration Summary

Scoring is enabled via the `scoring` parameter in the `Embeddings` configuration.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `method` | `str` | `bm25`, `tfidf`, `sif`, `pgtext`, `sparse`, or custom class [docs/embeddings/configuration/scoring.md:13-18]() |
| `terms` | `bool/dict` | Enables sparse array indexing for keyword search [docs/embeddings/configuration/scoring.md:69-74]() |
| `normalize` | `bool/str` | Enables score normalization (supports `True`, `bayes`, `bb25`) [docs/embeddings/configuration/scoring.md:84-93]() |
| `tokenizer` | `dict` | Rules for the tokenization pipeline [docs/embeddings/configuration/scoring.md:104-109]() |

Sources: [docs/embeddings/configuration/scoring.md:1-110]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [.gitignore](.gitignore)
- [docker/api/Dockerfile](docker/api/Dockerfile)
- [docker/aws/Dockerfile](docker/aws/Dockerfile)
- [docker/aws/api.py](docker/aws/api.py)
- [docker/aws/workflow.py](docker/aws/workflow.py)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/schedule/Dockerfile](docker/schedule/Dockerfile)
- [docker/workflow/Dockerfile](docker/workflow/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/images/cloud.excalidraw](docs/images/cloud.excalidraw)
- [docs/install.md](docs/install.md)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)

</details>



This page provides a comprehensive guide for deploying txtai across various environments, ranging from local development setups to scalable cloud and containerized infrastructures. txtai follows a "build once, run anywhere" philosophy, where the same YAML configuration can power a local script, a REST API, or a serverless function.

## Overview

txtai is designed for flexibility, supporting multiple deployment modes depending on your scale requirements and infrastructure preferences.

### Deployment Architecture

The following diagram illustrates how configuration flows into different deployment runtimes and how clients interface with the resulting services.

**Title: txtai Deployment Runtimes and Interfaces**

```mermaid
flowchart TD
    subgraph "Configuration_Layer"
        [YAML_Config] -- "defines" --> [Application_Class]
        [Env_Vars] -- "configures" --> [API_Instance]
    end

    subgraph "Deployment_Runtimes"
        direction TB
        [Local_Python] --> [Embeddings_Class]
        [Docker_Container] --> [API_Router]
        [Serverless_Lambda] --> [Mangum_Adapter]
        [K8s_Knative] --> [Cluster_Service]
    end

    subgraph "Service_Endpoints"
        [API_Router] --> [REST_Endpoints]
        [API_Router] --> [OpenAI_Compatibility]
        [API_Router] --> [MCP_Protocol]
    end

    subgraph "Client_Access"
        [Language_Bindings] -- "HTTP" --> [REST_Endpoints]
        [OpenAI_SDK] -- "HTTP" --> [OpenAI_Compatibility]
        [Cursor_IDE] -- "JSON-RPC" --> [MCP_Protocol]
    end

    [Application_Class] --> [Local_Python]
    [Application_Class] --> [API_Instance]
    [API_Instance] --> [Docker_Container]
    [API_Instance] --> [Serverless_Lambda]
    [API_Instance] --> [K8s_Knative]
```
Sources: [docs/cloud.md:6-11](), [docs/cloud.md:113-115](), [docker/aws/api.py:7-27]()

---

## Installation and Setup

Before deploying, ensure the environment meets the Python 3.10+ requirement. txtai uses a modular "extras" system to keep the base installation lightweight.

*   **Standard Install**: `pip install txtai` [docs/install.md:9-12]()
*   **Full Install**: `pip install txtai[all]` [docs/install.md:26-27]()
*   **Platform Specifics**: 
    *   **Linux**: Requires `libportaudio2` and `libsndfile1` for audio pipelines [.github/workflows/build.yml:32-32]().
    *   **macOS**: May require `brew install libomp` for older Faiss versions and `portaudio` [docs/install.md:137-139]().
    *   **Windows**: Requires C++ Build Tools for certain optional dependencies [docs/install.md:143-143]().

For detailed environment-specific instructions and a full list of optional extras, see **[Installation and Setup](#10.1)**.

---

## Docker Deployment

txtai provides official Docker images for both CPU and GPU-bound workloads. These images are built to be extensible, allowing users to bake in models or configurations.

### Docker Image Variants
*   **CPU**: `neuml/txtai-cpu` - Uses a CPU-optimized version of PyTorch to reduce image size [docs/install.md:156-156]().
*   **GPU**: `neuml/txtai-gpu` - Includes CUDA support for hardware acceleration [docs/cloud.md:13-13]().

**Title: Docker Build and Caching Pipeline**

```mermaid
graph LR
    subgraph "Build_Stage"
        [Dockerfile_Base] --> [pip_install_txtai]
        [pip_install_txtai] --> [Download_NLTK_Data]
    end

    subgraph "Optimization_Stage"
        [Download_NLTK_Data] --> [Model_Caching_Run]
        [Model_Caching_Run] --> [Final_Image]
    end

    [Model_Caching_Run] -- "invokes" --> [API_init_False]
```
Sources: [docker/base/Dockerfile:21-35](), [docker/api/Dockerfile:15-15](), [docs/cloud.md:15-18]()

For details on building custom images, model caching strategies, and running scheduled workflow containers, see **[Docker Deployment](#10.2)**.

---

## Cloud Deployment

txtai applications can be deployed to major cloud providers using serverless architectures or cloud storage integrations.

### Serverless Providers
*   **AWS Lambda**: Uses the AWS SAM template and a specialized `api.py` handler [docs/cloud.md:119-151]().
*   **Google Cloud / Azure**: Supported via container-based function runtimes [docs/cloud.md:115-115]().

### Cloud Storage
txtai integrates with `apache-libcloud` and the Hugging Face Hub for persisting and recovering indexes in the cloud.

For details on SAM templates, Lambda handlers, and cloud-native storage, see **[Cloud Deployment](#10.3)**.

---

## Kubernetes and Scaling

For large-scale production workloads, txtai supports horizontal scaling through container orchestration and distributed embedding clusters.

### Scaling Strategies
*   **Knative**: Enables "scale-to-zero" and request-based scaling on Kubernetes [docs/cloud.md:174-178]().
*   **Clustering**: The `Cluster` class allows sharding a single large index across multiple physical nodes [docs/cloud.md:8-8]().

**Title: Distributed Cluster Scaling**

```mermaid
flowchart TD
    subgraph "Coordinator_Node"
        [Cluster_Class] --> [Shard_Registry]
    end

    subgraph "Worker_Shards"
        [Shard_Registry] -- "Parallel_Search" --> [Shard_0_API]
        [Shard_Registry] -- "Parallel_Search" --> [Shard_1_API]
        [Shard_Registry] -- "Parallel_Search" --> [Shard_N_API]
    end

    [Shard_0_API] -- "Results" --> [Cluster_Class]
    [Shard_1_API] -- "Results" --> [Cluster_Class]
    [Shard_N_API] -- "Results" --> [Cluster_Class]
```
Sources: [docs/cloud.md:115-116](), [docs/cloud.md:8-8]()

For details on Knative manifests, horizontal pod autoscaling, and shard configuration, see **[Kubernetes and Scaling](#10.4)**.

---

## Summary of Deployment Options

| Environment | Method | Best For |
| :--- | :--- | :--- |
| **Development** | `pip install` | Local testing, prototyping |
| **On-Premise** | `Docker` | Consistent environments, GPU usage |
| **Serverless** | `AWS Lambda` | Variable traffic, cost-efficiency |
| **Enterprise** | `Kubernetes` | High availability, massive datasets |

Sources: [docs/cloud.md:6-11](), [docs/install.md:147-156]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/faq.md](docs/faq.md)
- [docs/install.md](docs/install.md)
- [docs/models.md](docs/models.md)
- [docs/observability.md](docs/observability.md)
- [setup.py](setup.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



This page provides detailed instructions for installing txtai and configuring the development environment. It covers installation methods, dependency management, platform-specific requirements, and verification procedures.

For deployment options and running txtai in production environments, see [Docker Deployment]() and [Cloud Deployment](). For building from source and contributing, see [Build System]().

---

## Prerequisites

### Python Version

txtai requires **Python 3.10 or higher** [setup.py:158](). The project is tested on Python 3.10 across all major platforms (Linux, macOS, Windows) via GitHub Actions [build.yml:11, 21]().

**Recommendation**: Use a Python virtual environment to isolate txtai dependencies from system packages:

```bash
# Using venv
python -m venv txtai-env
source txtai-env/activate  # On Windows: txtai-env\Scripts\activate

# Using conda
conda create -n txtai python=3.10
conda activate txtai
```

Sources: [setup.py:158](), [docs/install.md:12](), [.github/workflows/build.yml:11-21]()

---

## Basic Installation

### Standard Installation

The simplest installation method is via pip from PyPI:

```bash
pip install txtai
```

This installs the core txtai library with the following **required dependencies**:

| Package | Purpose |
|---------|---------|
| `faiss-cpu>=1.7.1.post2` | Vector similarity search (CPU version) |
| `msgpack>=1.0.7` | Efficient binary serialization |
| `torch>=2.4` | PyTorch deep learning framework |
| `transformers>=4.46.3` | Hugging Face transformers library |
| `huggingface-hub>=0.34.0` | Model downloading and management |
| `numpy>=1.18.4` | Numerical computing |
| `pyyaml>=5.3` | YAML configuration parsing |
| `regex>=2022.8.17` | Regular expression support |
| `safetensors>=0.4.5` | Safe tensor serialization |

Sources: [setup.py:9-13](), [docs/install.md:9]()

### All-in-One Installation

To install all optional features (excluding development tools):

```bash
pip install txtai[all]
```

Sources: [setup.py:127-139](), [docs/install.md:26]()

---

## Optional Dependencies (Extras)

txtai uses an extras-based dependency system where optional features are installed on demand. This keeps the base installation lightweight while allowing users to enable specific functionality.

### Extras Architecture

```mermaid
graph TB
    subgraph "Core_Installation"
        Core["txtai core<br/>(faiss-cpu, torch, transformers)"]
    end
    
    subgraph "Feature_Extras"
        Agent["[agent]<br/>mcpadapt, smolagents"]
        ANN["[ann]<br/>annoy, hnswlib, pgvector<br/>sqlite-vec, ggml-py"]
        API["[api]<br/>fastapi, uvicorn<br/>fastapi-mcp"]
        Cloud["[cloud]<br/>apache-libcloud, fasteners"]
        Console["[console]<br/>rich"]
        Database["[database]<br/>duckdb, pillow, sqlalchemy"]
        Graph["[graph]<br/>networkx, grand-cypher<br/>grand-graph"]
        Model["[model]<br/>onnx, onnxruntime"]
    end
    
    subgraph "Pipeline_Extras"
        PipelineAll["[pipeline]<br/>All pipeline dependencies"]
        PipelineAudio["[pipeline-audio]<br/>sounddevice, soundfile<br/>ttstokenizer"]
        PipelineData["[pipeline-data]<br/>beautifulsoup4, chonkie<br/>docling, tika, pandas"]
        PipelineImage["[pipeline-image]<br/>imagehash, timm"]
        PipelineLLM["[pipeline-llm]<br/>litellm, llama-cpp-python"]
        PipelineText["[pipeline-text]<br/>gliner, sentencepiece<br/>staticvectors"]
        PipelineTrain["[pipeline-train]<br/>accelerate, peft<br/>bitsandbytes"]
    end
    
    subgraph "Additional_Extras"
        Scoring["[scoring]<br/>sqlalchemy"]
        Vectors["[vectors]<br/>sentence-transformers<br/>model2vec, skops"]
        Workflow["[workflow]<br/>croniter, requests<br/>pandas, pillow"]
    end
    
    Core --> Agent
    Core --> ANN
    Core --> API
    Core --> Cloud
    Core --> Console
    Core --> Database
    Core --> Graph
    Core --> Model
    Core --> PipelineAll
    Core --> Scoring
    Core --> Vectors
    Core --> Workflow
    
    PipelineAll --> PipelineAudio
    PipelineAll --> PipelineData
    PipelineAll --> PipelineImage
    PipelineAll --> PipelineLLM
    PipelineAll --> PipelineText
    PipelineAll --> PipelineTrain
```

Sources: [setup.py:15-139]()

### Extras Reference

#### Agent System
Enables the autonomous agent framework built on `smolagents`.
- **Includes**: `jinja2>=3.1.6`, `mcpadapt>=0.1.0`, `smolagents>=1.23` [setup.py:30]()

#### ANN Backends
Adds alternative vector similarity search backends beyond the default Faiss.
- **Includes**: `annoy`, `hnswlib`, `pgvector`, `sqlite-vec`, `ggml-py`, `scikit-learn`, `scipy`, `sqlalchemy`, `bitsandbytes` [setup.py:32-42]()

#### API Service
Enables REST API and web service capabilities.
- **Includes**: `fastapi`, `uvicorn`, `fastapi-mcp`, `aiohttp`, `httpx`, `pillow`, `python-multipart` [setup.py:44-52]()

#### Pipeline Categories
- **Pipeline-Audio**: `sounddevice`, `soundfile`, `ttstokenizer`, `webrtcvad-wheels`, `scipy`, `onnx`, `onnxruntime` [setup.py:64-72]()
- **Pipeline-Data**: `beautifulsoup4`, `chonkie`, `docling`, `nltk`, `pandas`, `tika` [setup.py:74]()
- **Pipeline-LLM**: `litellm`, `llama-cpp-python`, `httpx` [setup.py:78]()
- **Pipeline-Train**: `accelerate`, `peft`, `bitsandbytes`, `onnx`, `onnxmltools`, `onnxruntime`, `skl2onnx` [setup.py:82-90]()

Sources: [setup.py:30-122]()

---

## Environment-Specific Prerequisites

### Linux
The `AudioStream` and `Microphone` pipelines require the **PortAudio** system library. The `Transcription` pipeline requires the **SoundFile** system library [docs/install.md:131-133]().

```bash
sudo apt-get update
sudo apt-get install libportaudio2 libsndfile1
```

### macOS
Older versions of Faiss may require `libomp`. For audio pipelines, install `portaudio` [docs/install.md:136-139]().

```bash
brew install libomp portaudio
```

**Environment Variables** (Common fixes for segmentation faults/Metal issues):
- `export PYTORCH_MPS_DISABLE=1`
- `export LLAMA_NO_METAL=1`
- `export OMP_NUM_THREADS=1`
- `export KMP_DUPLICATE_LIB_OK=TRUE`

Sources: [docs/install.md:131-141](), [docs/faq.md:102-113](), [build.yml:31-44]()

### Windows
Optional dependencies require **C++ Build Tools** [docs/install.md:143]().

```powershell
# Set encoding for PowerShell
$env:PYTHONIOENCODING = "utf-8"
```

Sources: [docs/install.md:141-143](), [build.yml:48-50]()

---

## Installation Flow

The following diagram shows how `setup.py` configurations map to runtime components and the "Lazy Import" mechanism.

```mermaid
graph LR
    subgraph "Setup_Configuration"
        InstallReqs["install_requires<br/>(Core Dependencies)"]
        ExtrasReq["extras_require<br/>(Feature-specific)"]
    end
    
    subgraph "Pip_Actions"
        PipCore["pip install txtai"]
        PipAll["pip install txtai[all]"]
    end
    
    subgraph "Code_Entity_Space"
        Embeddings["txtai.embeddings.Embeddings"]
        Pipeline["txtai.pipeline.base.Pipeline"]
        Workflow["txtai.workflow.base.Workflow"]
        Agent["txtai.agent.base.Agent"]
    end
    
    subgraph "Lazy_Import_System"
        Resolver["txtai.util.Resolver"]
        ImpError["ImportError<br/>'install extra to enable'"]
    end
    
    InstallReqs --> PipCore
    ExtrasReq --> PipAll
    
    PipCore --> Embeddings
    PipCore --> Pipeline
    
    PipAll --> Workflow
    PipAll --> Agent
    
    Pipeline -.-> Resolver
    Resolver -.-> ImpError
```

**Implementation Detail**: Components like `MLOnnx` check for optional dependencies during initialization and raise an `ImportError` with instructions if missing [src/python/txtai/pipeline/train/mlonnx.py:28-29]().

Sources: [setup.py:159-160](), [src/python/txtai/pipeline/train/mlonnx.py:7-29]()

---

## Alternative Installation Methods

### Install from Source
To access the latest features from the master branch:

```bash
pip install git+https://github.com/neuml/txtai
```

### CPU-Only Installation
The default install includes GPU-enabled PyTorch. For CPU-only environments (like the `txtai-cpu` Docker image), use the following:

```bash
pip install txtai torch==2.4.1+cpu -f https://download.pytorch.org/whl/torch
```

Sources: [docs/install.md:147-166](), [docker/base/Dockerfile:30]()

---

## Verification

### Basic Verification Script
```python
import txtai
from txtai.version import __version__

print(f"txtai version: {__version__}")

# Test core functionality
from txtai.embeddings import Embeddings
embeddings = Embeddings()
print("Embeddings core initialized successfully.")
```

### CI/CD Setup Reference
The `build.yml` workflow provides the definitive environment setup for testing:
1. **Python 3.10** [build.yml:21]()
2. **Java 21** (for Tika/Docling components) [build.yml:27]()
3. **NLTK Data**: `punkt`, `punkt_tab`, `averaged_perceptron_tagger_eng` [build.yml:57]()

Sources: [src/python/txtai/version.py:6](), [build.yml:18-59]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [.gitignore](.gitignore)
- [docker/api/Dockerfile](docker/api/Dockerfile)
- [docker/aws/Dockerfile](docker/aws/Dockerfile)
- [docker/aws/api.py](docker/aws/api.py)
- [docker/aws/workflow.py](docker/aws/workflow.py)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/schedule/Dockerfile](docker/schedule/Dockerfile)
- [docker/workflow/Dockerfile](docker/workflow/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/images/cloud.excalidraw](docs/images/cloud.excalidraw)
- [docs/install.md](docs/install.md)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)

</details>



This page covers Docker-based deployment of txtai, including pre-built images, custom image building, model caching strategies, and container configuration. For general installation instructions, see [Installation and Setup](#10.1). For Kubernetes deployment, see [Kubernetes and Scaling](#10.4). For cloud storage integration, see [Cloud Deployment](#10.3).

## Overview

txtai provides Docker images for containerized deployment, available in CPU and GPU variants. The base images have no pre-installed models; models are downloaded at runtime unless cached. This page explains the Docker image structure, build process, model caching approaches, and runtime configuration.

**Key Docker artifacts:**
- `neuml/txtai-cpu` - CPU-only base image on Docker Hub [docs/cloud.md:13-13]()
- `neuml/txtai-gpu` - GPU-enabled base image on Docker Hub [docs/cloud.md:13-13]()
- `docker/base/Dockerfile` - Base image build configuration [docker/base/Dockerfile:1-39]()
- `docker/api/Dockerfile`, `docker/schedule/Dockerfile`, `docker/workflow/Dockerfile` - Specialized container types [docs/cloud.md:47-109]()

Sources: [docs/cloud.md:1-22](), [docker/base/Dockerfile:1-39]()

## Docker Image Architecture

The following diagram shows the structure of txtai Docker images and their components, mapping build arguments to the resulting container layers:

```mermaid
graph TB
    subgraph "Base Image Options"
        BaseArg["BASE_IMAGE<br/>(default: python:3.10-slim)"]
        GPUArg["GPU ARG<br/>(enables GPU support)"]
        TargetArch["TARGETARCH<br/>(amd64, arm64, etc)"]
        PythonVer["PYTHON_VERSION<br/>(default: 3)"]
        Components["COMPONENTS<br/>(default: [all])"]
    end
    
    subgraph "docker/base/Dockerfile"
        BaseImage["FROM python:3.10-slim"]
        SysDeps["System Dependencies<br/>libgomp1, libportaudio2<br/>libsndfile1, git, gcc, g++"]
        TorchInstall["PyTorch Installation<br/>(CPU or GPU variant)"]
        TxtaiInstall["pip install txtai[COMPONENTS]"]
        NLTKData["NLTK Data Download<br/>(punkt, punkt_tab, etc)"]
        Workdir["WORKDIR /app"]
    end
    
    subgraph "Pre-built Images"
        CPUImage["neuml/txtai-cpu<br/>(Docker Hub)"]
        GPUImage["neuml/txtai-gpu<br/>(Docker Hub)"]
    end
    
    subgraph "Specialized Containers"
        APIContainer["docker/api/Dockerfile<br/>(FastAPI service)"]
        ServiceContainer["docker/schedule/Dockerfile<br/>(scheduled workflow)"]
        WorkflowContainer["docker/workflow/Dockerfile<br/>(single-run workflow)"]
    end
    
    BaseArg --> BaseImage
    GPUArg --> TorchInstall
    TargetArch --> TorchInstall
    PythonVer --> TxtaiInstall
    Components --> TxtaiInstall
    
    BaseImage --> SysDeps
    SysDeps --> TorchInstall
    TorchInstall --> TxtaiInstall
    TxtaiInstall --> NLTKData
    NLTKData --> Workdir
    
    Workdir --> CPUImage
    Workdir --> GPUImage
    
    CPUImage --> APIContainer
    CPUImage --> ServiceContainer
    CPUImage --> WorkflowContainer
    GPUImage --> APIContainer
    GPUImage --> ServiceContainer
    GPUImage --> WorkflowContainer
```

**Base Image Build Arguments**

The base Dockerfile accepts the following build arguments for customization:

| Argument | Default | Purpose |
|----------|---------|---------|
| `BASE_IMAGE` | `python:3.10-slim` | Base operating system image [docker/base/Dockerfile:2-3]() |
| `GPU` | (unset) | Enable GPU support when set [docker/base/Dockerfile:6-6]() |
| `TARGETARCH` | (auto-detected) | Target CPU architecture (amd64, arm64) [docker/base/Dockerfile:9-9]() |
| `PYTHON_VERSION` | `3` | Python version for binary path [docker/base/Dockerfile:12-12]() |
| `COMPONENTS` | `[all]` | txtai extras to install (e.g., `[api]`, `[pipeline]`) [docker/base/Dockerfile:15-15]() |

Sources: [docker/base/Dockerfile:1-15]()

## System Dependencies

The base image installs required system libraries before Python packages to support various pipelines:

**Runtime libraries:**
- `libgomp1` - OpenMP runtime for parallel processing [docker/base/Dockerfile:24-24]()
- `libportaudio2` - Audio I/O library for AudioStream/Microphone [docker/base/Dockerfile:24-24]()
- `libsndfile1` - Audio file I/O for Transcription [docker/base/Dockerfile:24-24]()

**Build-time dependencies (removed after installation):**
- `git` - Clone repositories during pip install [docker/base/Dockerfile:24-24]()
- `gcc`, `g++` - Compile native extensions [docker/base/Dockerfile:24-24]()
- `python${PYTHON_VERSION}-dev` - Python headers for native modules [docker/base/Dockerfile:24-24]()

The build process removes build dependencies to minimize image size [docker/base/Dockerfile:35-35]():

```dockerfile
# Cleanup build packages
apt-get -y purge git gcc g++ python${PYTHON_VERSION}-dev && apt-get -y autoremove
```

Sources: [docker/base/Dockerfile:22-35](), [docs/install.md:131-141]()

## PyTorch Installation Strategy

The Dockerfile implements conditional PyTorch installation based on GPU availability and target architecture [docker/base/Dockerfile:30-30]():

```mermaid
graph LR
    Check{"Check Conditions"}
    CPUInstall["Install PyTorch CPU:<br/>torch==2.10.0+cpu<br/>torchvision==0.25.0+cpu"]
    GPUInstall["Install PyTorch GPU:<br/>(from requirements)"]
    Skip["Skip (use default<br/>from requirements)"]
    
    Check -->|GPU unset AND<br/>amd64 arch| CPUInstall
    Check -->|GPU set| GPUInstall
    Check -->|non-amd64 arch| Skip
```

The CPU-only installation reduces image size significantly by avoiding CUDA libraries [docs/cloud.md:13-14]():

```bash
if [ -z ${GPU} ] && { [ -z ${TARGETARCH} ] || [ ${TARGETARCH} = "amd64" ] ;}; then 
  pip install --no-cache-dir torch==2.10.0+cpu torchvision==0.25.0+cpu \
    -f https://download.pytorch.org/whl/torch -f https://download.pytorch.org/whl/torchvision
fi
```

Sources: [docker/base/Dockerfile:30-30](), [docs/install.md:147-156]()

## Building Custom Images

The following examples demonstrate building txtai images with various configurations:

**Basic CPU image:**
```bash
wget https://raw.githubusercontent.com/neuml/txtai/master/docker/base/Dockerfile
docker build -t txtai .
```

**GPU-enabled image:**
```bash
docker build -t txtai --build-arg GPU=1 .
```

**Specific base OS:**
```bash
docker build -t txtai \
  --build-arg BASE_IMAGE=ubuntu:22.04 \
  --build-arg PYTHON_VERSION=3.10 .
```

**Minimal installation (base components only):**
```bash
docker build -t txtai --build-arg COMPONENTS= .
```

**Custom component selection:**
```bash
docker build -t txtai --build-arg COMPONENTS=[api,pipeline] .
```

The `COMPONENTS` argument maps directly to pip extras syntax [docs/install.md:14-118](), allowing fine-grained control over dependencies.

Sources: [docs/cloud.md:23-41](), [docker/base/Dockerfile:15-31]()

## Model Caching Strategies

Model caching is critical for reducing container startup times. Without caching, models download on every container start [docs/cloud.md:15-15](). Two primary strategies exist:

### Strategy 1: Volume Mount with TRANSFORMERS_CACHE

Mount a local directory containing cached models [docs/cloud.md:18-21]():

```bash
docker run \
  -v /local/model/cache:/models \
  -e TRANSFORMERS_CACHE=/models \
  --rm -it neuml/txtai-cpu
```

This approach:
- Persists models across container restarts.
- Requires pre-downloading models to the local directory.
- Supports multiple containers sharing the same cache.

### Strategy 2: Pre-built Image with Cached Models

Build a new image that downloads and caches models during the build process using the `txtai.api.API` class to trigger downloads [docker/api/Dockerfile:9-9]().

The following diagram illustrates the model caching build flow using the `API` class:

```mermaid
graph TB
    subgraph "Build Process"
        Config["config.yml<br/>(defines model paths)"]
        BaseImage["FROM neuml/txtai-cpu"]
        CopyConfig["COPY config.yml /app/"]
        WarmupCmd["RUN python -c<br/>'from txtai.api import API; API(config, False)'"]
        CachedImage["Image with<br/>cached models"]
    end
    
    subgraph "Runtime"
        StartFast["Fast container start<br/>(no downloads)"]
    end
    
    Config --> CopyConfig
    BaseImage --> CopyConfig
    CopyConfig --> WarmupCmd
    WarmupCmd --> CachedImage
    CachedImage --> StartFast
```

**Example: API container with cached embeddings model**

Create `config.yml` [docs/cloud.md:52-59]():
```yaml
writable: true
embeddings:
  path: sentence-transformers/nli-mpnet-base-v2
  content: true
```

The API Dockerfile triggers model download during build by instantiating `txtai.api.API` with the second argument `False` (meaning don't start the server, just initialize) [docker/api/Dockerfile:9-9]():
```dockerfile
FROM neuml/txtai-cpu
COPY config.yml .
RUN python -c "from txtai.api import API; API('config.yml', False)"
```

Sources: [docs/cloud.md:14-22](), [docs/cloud.md:43-75](), [docker/api/Dockerfile:1-9]()

## Container Types

txtai provides specialized container types, each extending the base image:

### API Container

Runs a FastAPI service exposing txtai functionality via HTTP endpoints [docs/cloud.md:47-75]().

**Build and Run:**
```bash
docker build -t txtai-api .
docker run -p 8000:8000 --rm -it txtai-api
```

### Schedule Container

Runs scheduled workflows. It uses the `wait()` method of the `API` class to run indefinitely [docker/schedule/Dockerfile:12-12]().

**Build and Run:**
```bash
docker build -t txtai-service .
docker run --rm -it txtai-service
```

### Workflow Container

Executes a single workflow run and exits. It takes the workflow name and input elements as arguments [docker/workflow/Dockerfile:12-13]().

**Build and Run:**
```bash
docker build -t txtai-workflow .
docker run --rm -it txtai-workflow <workflow-name> <parameters>
```

### AWS Lambda Container

Designed for serverless deployment using `awslambdaric` and `mangum` [docker/aws/Dockerfile:1-23](). It uses a specialized handler in `docker/aws/api.py` or `docker/aws/workflow.py` [docker/aws/api.py:1-21](), [docker/aws/workflow.py:1-34]().

Sources: [docs/cloud.md:77-109](), [docker/schedule/Dockerfile:1-12](), [docker/workflow/Dockerfile:1-14](), [docker/aws/Dockerfile:1-24]()

## Environment Variables

The following environment variables configure txtai containers and build processes:

| Variable | Purpose | Default |
|----------|---------|---------|
| `CONFIG` | Path to config.yml | `config.yml` [docker/aws/Dockerfile:21-21]() |
| `TRANSFORMERS_CACHE` | Hugging Face model cache directory | (unset) [docs/cloud.md:20-20]() |
| `HF_HUB_ETAG_TIMEOUT` | Hugging Face Hub timeout | 100 [.github/workflows/build.yml:61-61]() |
| `HF_HUB_DOWNLOAD_TIMEOUT` | Model download timeout | 100 [.github/workflows/build.yml:62-62]() |
| `PYTHONIOENCODING` | Python I/O encoding | `utf-8` [.github/workflows/build.yml:48-48]() |

Sources: [docs/cloud.md:18-21](), [.github/workflows/build.yml:48-63]()

## Serverless and Cloud Deployment

### AWS Lambda
Deployment on AWS Lambda is supported via Docker images using the AWS SAM template [docs/cloud.md:117-151]().

**Lambda Build Flow:**
1. Use `neuml/txtai-cpu` as base [docker/aws/Dockerfile:2-3]().
2. Install `awslambdaric` and `mangum` [docker/aws/Dockerfile:9-9]().
3. Copy `config.yml` and pre-cache models [docker/aws/Dockerfile:12-15]().
4. Set entrypoint to `awslambdaric` [docker/aws/Dockerfile:22-22]().

### Kubernetes and Knative
txtai scales with container orchestration systems. For serverless vector search on Kubernetes, Knative is used to scale containers based on request volume [docs/cloud.md:174-178]().

Sources: [docs/cloud.md:111-178](), [docker/aws/Dockerfile:1-24]()

## Build Workflow Integration

The GitHub Actions workflow demonstrates automated testing across multiple OS environments [ .github/workflows/build.yml:1-11]():

```mermaid
graph LR
    Trigger["push or<br/>pull_request"]
    Matrix["Build Matrix<br/>(ubuntu, macos, windows)"]
    Setup["Setup<br/>(Python, Java, deps)"]
    Build["pip install .[all,dev]"]
    Test["make data coverage"]
    
    Trigger --> Trigger
    Trigger --> Matrix
    Matrix --> Setup
    Setup --> Build
    Build --> Test
```

**Key workflow steps:**

1. **Install system dependencies** (Linux):
   ```bash
   sudo apt-get install libportaudio2 libsndfile1
   ```
   [.github/workflows/build.yml:32-32]()

2. **Install txtai with all extras**:
   ```bash
   pip install .[all,dev]
   ```
   [.github/workflows/build.yml:55-55]()

3. **Download NLTK data**:
   ```python
   import nltk; nltk.download(['punkt', 'punkt_tab', 'averaged_perceptron_tagger_eng'])
   ```
   [.github/workflows/build.yml:57-57]()

Sources: [.github/workflows/build.yml:1-75](), [.github/workflows/minimal.yml:1-18]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/embeddings/configuration/cloud.md](docs/embeddings/configuration/cloud.md)
- [docs/embeddings/configuration/index.md](docs/embeddings/configuration/index.md)
- [docs/install.md](docs/install.md)
- [src/python/txtai/cloud/__init__.py](src/python/txtai/cloud/__init__.py)
- [src/python/txtai/cloud/base.py](src/python/txtai/cloud/base.py)
- [src/python/txtai/cloud/factory.py](src/python/txtai/cloud/factory.py)
- [src/python/txtai/cloud/hub.py](src/python/txtai/cloud/hub.py)
- [src/python/txtai/cloud/storage.py](src/python/txtai/cloud/storage.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/workflow/task/storage.py](src/python/txtai/workflow/task/storage.py)
- [test/python/testcloud.py](test/python/testcloud.py)

</details>



This page provides a guide for deploying txtai to cloud environments. It covers cloud storage integration for index persistence, container-based deployments, and serverless options.

## Deployment Options Overview

txtai supports several cloud deployment options to accommodate different use cases, scalability requirements, and infrastructure preferences:

1.  **Cloud Storage Integration**: Syncing embeddings indexes with S3, Azure, GCS, or Hugging Face Hub.
2.  **Container-based deployments** using Docker for local or orchestrated (Kubernetes) environments.
3.  **Serverless functions** on AWS Lambda, Google Cloud Functions, or Azure Functions.
4.  **Managed txtai.cloud** service (planned for future).

```mermaid
flowchart TD
    subgraph "Cloud Deployment Options"
        Docker["Docker Containers"]
        K8s["Kubernetes"]
        Serverless["Serverless Functions"]
        ManagedService["txtai.cloud (Future)"]
    end

    subgraph "Core Components"
        Embeddings["Embeddings Engine"]
        Pipeline["Pipeline Framework"]
        Workflow["Workflow System"]
        API["API Layer"]
    end

    Docker --> CoreContainers
    K8s --> CoreContainers
    Serverless --> CoreContainers
    ManagedService --> CoreContainers

    subgraph "CoreContainers"
        BaseImage["Base Image"]
        APIService["API Service"]
        WorkflowService["Workflow Service"]
        CustomService["Custom Service"]
    end

    CoreContainers --> Core
    
    subgraph "Core"
        Core --> Embeddings
        Core --> Pipeline
        Core --> Workflow
        Core --> API
    end
```

Sources: [docs/cloud.md:1-11](), [docs/cloud.md:12-22]()

## Cloud Storage Integration

txtai can automatically sync embeddings databases with cloud storage providers. This is handled by the `txtai.cloud` module, which supports Apache libcloud and the Hugging Face Hub.

### Supported Providers
The `CloudFactory` [src/python/txtai/cloud/factory.py:1-26]() creates the appropriate implementation based on the `provider` string:
*   **Object Storage**: Any provider supported by Apache libcloud (S3, Azure Blobs, GCS, etc.) [src/python/txtai/cloud/storage.py:20-23]().
*   **Hugging Face Hub**: Using the `huggingface-hub` provider [docs/embeddings/configuration/cloud.md:16-16]().

### Configuration Parameters
Cloud sync is configured during `embeddings.save` or `embeddings.load` [docs/embeddings/configuration/cloud.md:5-6]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `provider` | string | Cloud provider constant (e.g., `s3`, `azure_blobs`, `huggingface-hub`) [docs/embeddings/configuration/cloud.md:8-18]() |
| `container` | string | Bucket or repository name [docs/embeddings/configuration/cloud.md:20-25]() |
| `key` | string | Access key (or `ACCESS_KEY` env var) [src/python/txtai/cloud/storage.py:50-50]() |
| `secret` | string | Access secret (or `ACCESS_SECRET` env var) [src/python/txtai/cloud/storage.py:51-51]() |
| `prefix` | string | Optional object prefix for organizing data [src/python/txtai/cloud/storage.py:122-125]() |

### Implementation Flow
The `ObjectStorage` class [src/python/txtai/cloud/storage.py:20-23]() manages the interaction with libcloud drivers.

```mermaid
sequenceDiagram
    participant E as Embeddings
    participant F as CloudFactory
    participant S as ObjectStorage
    participant L as Libcloud Driver

    E->>F: create(config)
    F->>S: __init__(config)
    S->>L: get_driver(provider)
    E->>S: save(path)
    S->>L: create_container(container)
    S->>L: upload_object_via_stream(iterator, container, name)
```
Sources: [src/python/txtai/cloud/storage.py:20-104](), [src/python/txtai/cloud/factory.py:7-26]()

## Docker Container Deployment

txtai provides a base Dockerfile [docker/base/Dockerfile:1-39]() that can be customized.

### Build Arguments
*   `BASE_IMAGE`: Defaults to `python:3.10-slim` [docker/base/Dockerfile:2-3]().
*   `COMPONENTS`: List of extras to install (e.g., `[all]`, `[api,cloud]`) [docker/base/Dockerfile:15-15]().
*   `GPU`: If set, installs GPU-enabled PyTorch [docker/base/Dockerfile:6-30]().

### Model Caching
To reduce startup time, it is recommended to cache models. This can be done by mounting a volume to the container's model cache directory [docs/cloud.md:15-22]().

```bash
docker run -v <local dir>:/models -e TRANSFORMERS_CACHE=/models --rm -it <docker image>
```

Sources: [docker/base/Dockerfile:1-39](), [docs/cloud.md:13-22]()

## Serverless Deployment

Serverless deployments allow for "build once, run anywhere" scaling. txtai is compatible with major serverless runtimes.

### AWS Lambda (SAM Template)
AWS Lambda deployments typically use a container image to handle the dependency size of AI models.

**Key Components:**
*   **Dockerfile**: Based on `docker/aws/Dockerfile` [docs/cloud.md:160-160]().
*   **Application**: A thin wrapper like `docker/aws/api.py` [docs/cloud.md:159-159]().
*   **SAM Template**: Defines the `AWS::Serverless::Function` with `PackageType: Image` [docs/cloud.md:134-151]().

```yaml
# template.yml snippet
Resources:
  txtai:
    Type: AWS::Serverless::Function
    Properties:
      PackageType: Image
      MemorySize: 3000
      Timeout: 20
```
Sources: [docs/cloud.md:117-173]()

### Storage Tasks in Workflows
For data processing in the cloud, the `StorageTask` [src/python/txtai/workflow/task/storage.py:19-22]() allows workflows to interact directly with object storage buckets. It uses `libcloud` to list and retrieve objects from providers [src/python/txtai/workflow/task/storage.py:104-110]().

```mermaid
flowchart LR
    subgraph "Workflow Engine Space"
        ST["StorageTask"]
        ST_Call["__call__"]
        ST_List["list()"]
    end

    subgraph "Cloud Provider Space"
        S3["S3 / GCS / Azure"]
        Objects["Object List"]
    end

    ST_Call --> ST_List
    ST_List -->|"get_driver()"| S3
    S3 -->|"list_container_objects()"| Objects
    Objects -->|"get_object_cdn_url()"| ST_List
```
Sources: [src/python/txtai/workflow/task/storage.py:52-110]()

## Kubernetes and Knative

For high-scale deployments, txtai scales within container orchestration systems like EKS, GKE, or AKS. Using **Knative** allows for scale-to-zero capabilities, where the vector search service only consumes resources when processing requests [docs/cloud.md:175-179]().

## Planned Future: txtai.cloud

`txtai.cloud` is a planned managed service designed to offer a hosted environment for running txtai applications without managing the underlying infrastructure [docs/cloud.md:180-183]().

---

# Page: Kubernetes and Scaling

# Kubernetes and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker/api/Dockerfile](docker/api/Dockerfile)
- [docker/aws/Dockerfile](docker/aws/Dockerfile)
- [docker/aws/api.py](docker/aws/api.py)
- [docker/aws/workflow.py](docker/aws/workflow.py)
- [docker/schedule/Dockerfile](docker/schedule/Dockerfile)
- [docker/workflow/Dockerfile](docker/workflow/Dockerfile)
- [docs/images/cloud.excalidraw](docs/images/cloud.excalidraw)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)

</details>



This page covers horizontal scaling strategies for txtai using cluster sharding and container orchestration with Kubernetes. It explains the `Cluster` configuration for distributing embeddings across multiple shards, Kubernetes deployment with Knative for serverless scaling, and Docker image options for production deployments.

For building Docker images with model caching, see [Docker Deployment](#10.2). For serverless deployment with AWS Lambda, see [Cloud Deployment](#10.3). For general API configuration and security, see [REST API](#8.2) and [Security and Authentication](#8.5).

---

## Cluster Sharding Architecture

txtai supports horizontal scaling through an embeddings cluster that distributes data across multiple shards. Each shard is an independent txtai API instance, and the cluster coordinator aggregates results from all shards.

### Cluster Configuration

The cluster is configured via YAML with HTTP URLs pointing to each shard. When the `cluster` key is present in the configuration, the `API` class initializes a `Cluster` instance [src/python/txtai/api/base.py:24-25]().

```yaml
cluster:
  shards:
    - http://127.0.0.1:8002
    - http://127.0.0.1:8003
    - http://127.0.0.1:8004
```

**Cluster Request Flow**

The `API` class overrides standard methods like `search`, `add`, and `index` to route them through the `Cluster` instance if clustering is enabled [src/python/txtai/api/base.py:40-41]().

```mermaid
graph TB
    Client["Client Request"]
    APIInstance["txtai.api.base.API"]
    ClusterObject["txtai.api.cluster.Cluster"]
    
    subgraph "Shard Distribution"
        Shard1["Shard 1<br/>http://host:8002"]
        Shard2["Shard 2<br/>http://host:8003"]
        Shard3["Shard 3<br/>http://host:8004"]
    end
    
    Aggregator["txtai.database.sql.Aggregate"]
    Response["Response"]
    
    Client --> APIInstance
    APIInstance -- "if self.cluster" --> ClusterObject
    ClusterObject -- "execute()" --> Shard1
    ClusterObject -- "execute()" --> Shard2
    ClusterObject -- "execute()" --> Shard3
    
    Shard1 --> Aggregator
    Shard2 --> Aggregator
    Shard3 --> Aggregator
    
    Aggregator --> Response
```

Sources: [src/python/txtai/api/base.py:12-43](), [src/python/txtai/api/cluster.py:16-40]()

### Shard Request Routing

The cluster routes requests based on document IDs using the `shard` method [src/python/txtai/api/cluster.py:185-208](). When indexing data, documents are distributed across shards using `zlib.adler32` hashing of the ID [src/python/txtai/api/cluster.py:201](). If no ID is provided, a random shard is selected [src/python/txtai/api/cluster.py:204]().

```mermaid
graph LR
    subgraph "Index Operation"
        Doc1["Document {id: 'A'}"]
        Doc2["Document {id: 'B'}"]
    end
    
    ShardMethod["txtai.api.cluster.Cluster.shard()"]
    Adler["zlib.adler32(id) % len(shards)"]
    
    subgraph "Shard Assignment"
        S1["Shard 0"]
        S2["Shard 1"]
        S3["Shard 2"]
    end
    
    Doc1 --> ShardMethod
    Doc2 --> ShardMethod
    ShardMethod --> Adler
    
    Adler --> S1
    Adler --> S2
    Adler --> S3
```

Sources: [src/python/txtai/api/cluster.py:185-208]()

### Result Aggregation

The `Cluster` class uses an `Aggregate` instance to combine results from all shards [src/python/txtai/api/cluster.py:39]().

| Operation | Implementation Detail |
|-----------|---------------------|
| `search` | Executes GET on shards, extends results, and calls `self.aggregate` [src/python/txtai/api/cluster.py:72-77]() |
| `batchsearch` | Executes POST on shards and aggregates per query index [src/python/txtai/api/cluster.py:113-123]() |
| `count` | Sums the results of GET `/count` from all shards [src/python/txtai/api/cluster.py:175-183]() |
| `delete` | Collects deleted IDs from all shards via POST `/delete` [src/python/txtai/api/cluster.py:151-162]() |

Sources: [src/python/txtai/api/cluster.py:41-183]()

---

## Kubernetes Deployment

txtai is designed to run within containerized environments like Kubernetes. The `API` instance is typically wrapped by a FastAPI application created in `txtai.api.application` [src/python/txtai/api/application.py:31-53]().

### Deployment Architecture

In a Kubernetes environment, the `lifespan` handler initializes the `API` instance using configuration defined in the `CONFIG` environment variable [src/python/txtai/api/application.py:87-91]().

```mermaid
graph TB
    subgraph "Kubernetes Pod"
        FastAPI["fastapi.FastAPI"]
        Lifespan["txtai.api.application.lifespan"]
        API_Class["txtai.api.base.API"]
        Config["config.yml"]
    end
    
    subgraph "Container Image"
        Base["neuml/txtai-cpu"]
        App["app.py"]
    end
    
    FastAPI -- "triggers" --> Lifespan
    Lifespan -- "reads" --> Config
    Lifespan -- "creates" --> API_Class
```

Sources: [src/python/txtai/api/application.py:75-122](), [docker/api/Dockerfile:1-12]()

### Container Images

The codebase provides several Dockerfile templates for different scaling needs:

| Dockerfile | Purpose |
|------------|---------|
| `docker/api/Dockerfile` | Standard REST API deployment |
| `docker/workflow/Dockerfile` | One-off workflow execution [docker/workflow/Dockerfile:12]() |
| `docker/schedule/Dockerfile` | Long-running scheduled tasks using `API.wait()` [docker/schedule/Dockerfile:12]() |
| `docker/aws/Dockerfile` | Lambda-compatible images using `awslambdaric` [docker/aws/Dockerfile:22]() |

Sources: [docker/api/Dockerfile](), [docker/workflow/Dockerfile](), [docker/schedule/Dockerfile](), [docker/aws/Dockerfile]()

### Model Caching Strategy

To avoid downloading models on every Pod scale-up, the Dockerfiles include a build step that runs a local API instance with `loaddata=False` to trigger model downloads during image creation [docker/api/Dockerfile:9](), [docker/workflow/Dockerfile:9](), [docker/aws/Dockerfile:15]().

---

## Environment Configuration

The API and Application layers support environment-based configuration, which is essential for Kubernetes `ConfigMaps` and `Secrets`:

| Environment Variable | Usage in Code |
|---------------------|---------------|
| `CONFIG` | Path to YAML configuration [src/python/txtai/api/application.py:87]() |
| `API_CLASS` | Custom API implementation class [src/python/txtai/api/application.py:90]() |
| `TOKEN` | Enables `Authorization` dependency [src/python/txtai/api/application.py:40-42]() |
| `EXTENSIONS` | List of `Extension` classes to load [src/python/txtai/api/application.py:110-115]() |
| `DEPENDENCIES` | Custom FastAPI dependencies [src/python/txtai/api/application.py:45-50]() |

Sources: [src/python/txtai/api/application.py:31-122]()

---

## Serverless Scaling with Knative and AWS

txtai supports serverless patterns where instances scale to zero when idle.

### Knative Scaling
Knative manages Pod scaling based on request concurrency. The `FastAPI` instance in `txtai.api.application` handles the `lifespan` events to ensure the `API` (and its underlying models) are ready before traffic is routed [src/python/txtai/api/application.py:75-122]().

### AWS Lambda Integration
For AWS Lambda deployments, the `handler` function in `docker/aws/workflow.py` or `docker/aws/api.py` manages a global `APP` instance to reuse models across warm invocations [docker/aws/workflow.py:26-27]().

```python
# docker/aws/workflow.py
def handler(event, context):
    global APP
    APP = APP if APP else API("config.yml")
    # ... execution logic ...
```

Sources: [docker/aws/workflow.py:13-33](), [docker/aws/api.py:1-30]()

---

## Horizontal Scaling Strategies

### 1. Stateless API Scaling
Deploy multiple identical Pods behind a Kubernetes Service. This works best for `Pipelines` or `Workflows` that do not require a shared writable index.

### 2. Distributed Cluster Scaling
Deploy a set of "Shard" Pods and one or more "Coordinator" Pods. The Coordinator's `config.yml` points to the Shard Services.

**Coordinator Config:**
```yaml
cluster:
  shards:
    - http://shard-0.txtai.svc.cluster.local:8000
    - http://shard-1.txtai.svc.cluster.local:8000
```

The Coordinator uses `asyncio` and `aiohttp` to query shards in parallel [src/python/txtai/api/cluster.py:228-245]().

Sources: [src/python/txtai/api/cluster.py:210-245](), [src/python/txtai/api/base.py:23-25]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [Makefile](Makefile)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/install.md](docs/install.md)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)

</details>



This page provides a comprehensive guide for developers contributing to or extending txtai. It covers the build system, testing framework, CI/CD workflows, optional dependency management, and development environment setup. 

For information about deploying txtai applications, see [Deployment](#10). For installation instructions for end users, see [Installation and Setup](#10.1).

---

## Build System

txtai uses a Makefile-based build system that provides targets for testing, coverage analysis, and data preparation. The build system is designed to work across Linux, macOS, and Windows environments with minimal configuration.

### Makefile Targets

The following diagram shows the primary Makefile targets and their relationships:

```mermaid
graph TB
    subgraph "Makefile_Targets"
        data["make data<br/>Download test data"]
        test["make test<br/>Run all unit tests"]
        coverage["make coverage<br/>Run tests with coverage"]
    end
    
    subgraph "Environment_Setup"
        SRC_DIR["SRC_DIR=./src/python"]
        TEST_DIR["TEST_DIR=./test/python"]
        PYTHONPATH["PYTHONPATH includes src and test"]
        TOKENIZERS["TOKENIZERS_PARALLELISM=false"]
    end
    
    subgraph "Test_Execution"
        unittest["unittest discover"]
        coveragerun["coverage run"]
        coveragecombine["coverage combine"]
    end
    
    data --> test
    data --> coverage
    
    SRC_DIR --> PYTHONPATH
    TEST_DIR --> PYTHONPATH
    PYTHONPATH --> unittest
    TOKENIZERS --> unittest
    
    test --> unittest
    coverage --> coveragerun
    coveragerun --> coveragecombine
```

**Key Targets**

| Target | Command | Purpose |
|--------|---------|---------|
| `data` | `make data` | Downloads test data from GitHub releases to `/tmp/txtai` |
| `test` | `make test` | Runs all unit tests using Python's `unittest` framework |
| `coverage` | `make coverage` | Runs tests with coverage tracking across all modules |

**Environment Variables**

The Makefile sets up the following environment for test execution:

- `SRC_DIR`: Path to source code (`./src/python`) [Makefile:5]()
- `TEST_DIR`: Path to test code (`./test/python`) [Makefile:6]()
- `PYTHONPATH`: Extended to include both source and test directories [Makefile:7]()
- `PYTHONWARNINGS`: Set to `ignore` to suppress warnings during tests [Makefile:9]()
- `TOKENIZERS_PARALLELISM`: Set to `false` to disable tokenizer threading in tests [Makefile:12]()

Sources: [Makefile:1-58]()

For more details on build targets and CI/CD workflows, see [Build System](#11.1).

---

## Testing Framework

txtai uses Python's built-in `unittest` framework with a modular test structure organized by component. The test suite includes unit tests, integration tests, and API tests with mock HTTP servers.

### Test Organization

```mermaid
graph LR
    subgraph "Test_Directory_Structure"
        testpython["test/python/"]
        
        testpython --> testagent["testagent/"]
        testpython --> testann["testann/"]
        testpython --> testapi["testapi/"]
        testpython --> testapp["testapp/"]
        testpython --> testembeddings["testembeddings/"]
        testpython --> testpipeline["testpipeline/"]
        testpython --> testworkflow["testworkflow/"]
        
        testpipeline --> testaudio["testaudio/"]
        testpipeline --> testdata["testdata/"]
        testpipeline --> testimage["testimage/"]
        testpipeline --> testllm["testllm/"]
        testpipeline --> testtext["testtext/"]
        testpipeline --> testtrain["testtrain/"]
        
        testapi --> testcluster["testcluster.py"]
        testapi --> testapiworkflow["testapiworkflow.py"]
        
        testllm --> testlitellm["testlitellm.py"]
    end
```

**Coverage Execution**

The `make coverage` target runs tests for each module separately using the `-k` filter and combines the results with `coverage combine`.

Sources: [Makefile:34-57]()

### Mock HTTP Servers

Many API and integration tests use mock HTTP servers to simulate external services without network dependencies. This pattern is used extensively in API testing and LLM integration testing.

**Mock Server Architecture**

```mermaid
graph TB
    subgraph "Test_Case"
        setUpClass["setUpClass()<br/>Create HTTPServer"]
        test["test methods"]
        tearDownClass["tearDownClass()<br/>Shutdown HTTPServer"]
    end
    
    subgraph "Mock_Server"
        httpd["HTTPServer<br/>127.0.0.1:8000-8003"]
        handler["RequestHandler<br/>BaseHTTPRequestHandler"]
        
        do_GET["do_GET()<br/>Handle GET requests"]
        do_POST["do_POST()<br/>Handle POST requests"]
    end
    
    subgraph "Thread_Management"
        thread["Thread<br/>target=serve_forever<br/>daemon=True"]
    end
    
    setUpClass --> httpd
    httpd --> handler
    handler --> do_GET
    handler --> do_POST
    
    httpd --> thread
    thread --> test
    test --> tearDownClass
```

**Example: Cluster API Testing**

The `TestCluster` class in `test/python/testapi/testcluster.py` demonstrates the mock server pattern for testing distributed embeddings. It starts two `HTTPServer` instances on ports 8002 and 8003 to simulate shards.

Sources: [test/python/testapi/testcluster.py:28-149]()

**Example: LiteLLM Testing**

`TestLiteLLM` mocks OpenAI-compatible API responses to test the `LLM` pipeline's integration with the LiteLLM backend.

Sources: [test/python/testpipeline/testllm/testlitellm.py:19-97]()

For details on test structure and coverage requirements, see [Testing Framework](#11.2).

---

## CI/CD Workflows

txtai uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline runs tests across multiple operating systems.

### Build Workflow

The `build.yml` workflow runs on every push and pull request. It executes a matrix build across `ubuntu-latest`, `macos-latest`, and `windows-latest`.

**Platform-Specific Dependencies**

The workflow installs platform-specific system libraries:

| Platform | Dependencies | Purpose |
|----------|--------------|---------|
| Linux | `libportaudio2`, `libsndfile1` | Audio pipeline support [build.yml:32]() |
| macOS | `portaudio` | Audio pipeline support [build.yml:42]() |
| Windows | `wget` | Data download support [build.yml:49]() |

**Environment Variables**

macOS builds set specific environment variables to handle platform-specific issues, such as disabling Metal Performance Shaders via `PYTORCH_MPS_DISABLE=1`.

Sources: [.github/workflows/build.yml:1-75]()

### Documentation Workflow

The `docs.yml` workflow automatically publishes documentation using MkDocs when changes are pushed to the `master` branch.

Sources: [.github/workflows/docs.yml:1-18]()

---

## Optional Dependencies

txtai uses a modular optional dependency system. Components handle missing packages via `ImportError` and provide clear installation instructions.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Setup_Extras"
        all["[all]<br/>All dependencies"]
        api["[api]<br/>FastAPI/Uvicorn"]
        ann["[ann]<br/>Additional ANN backends"]
        pipeline["[pipeline]<br/>All pipelines"]
        vectors["[vectors]<br/>Alternative vectors"]
    end
    
    subgraph "Conditional_Imports"
        try_import["try:<br/>    import library<br/>except ImportError:<br/>    AVAILABLE = False"]
        check["if not AVAILABLE:<br/>    raise ImportError()"]
    end
    
    subgraph "Code_Entities"
        LiteLLM["txtai.vectors.dense.litellm.LiteLLM"]
        MLOnnx["txtai.pipeline.train.mlonnx.MLOnnx"]
    end
    
    vectors --> LiteLLM
    pipeline --> MLOnnx
    
    LiteLLM --> try_import
    MLOnnx --> try_import
    try_import --> check
```

**Implementation Pattern**

The `MLOnnx` pipeline demonstrates the standard pattern of checking an `ONNX_MLTOOLS` flag in the `__init__` method.

Sources: [src/python/txtai/pipeline/train/mlonnx.py:7-29]()

**Example: LiteLLM Vectors**

The `LiteLLM` vector backend checks for the `litellm` package and raises an `ImportError` if it's missing, suggesting the `vectors` extra.

Sources: [src/python/txtai/vectors/dense/litellm.py:10-25]()

For the full list of optional integrations and the Resolver pattern, see [Optional Dependencies](#11.3).

---

## Docker Development

txtai provides Docker images for both CPU and GPU environments. The base image build process in `docker/base/Dockerfile` supports flexible configuration via build arguments.

**Base Image Build Arguments**

| Argument | Default | Purpose |
|----------|---------|---------|
| `BASE_IMAGE` | `python:3.10-slim` | Base Python image [Dockerfile:2]() |
| `GPU` | (empty) | If set, installs GPU PyTorch [Dockerfile:6]() |
| `COMPONENTS` | `[all]` | txtai extras to install [Dockerfile:15]() |

Sources: [docker/base/Dockerfile:1-39](), [docs/cloud.md:23-41]()

### Model Caching Strategy

The base images download models on each container start. To reduce start times, developers can create custom images that cache models during the build process.

Sources: [docs/cloud.md:14-22](), [docs/cloud.md:43-110]()

---

## Development Environment Setup

1. **Install Development Dependencies**:
   ```bash
   pip install .[all,dev]
   ```
   Sources: [.github/workflows/build.yml:55]()

2. **Download Test Data**:
   ```bash
   make data
   ```
   Sources: [Makefile:24-27]()

3. **Run Tests**:
   ```bash
   make test
   ```
   Sources: [Makefile:30-31]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/install.md](docs/install.md)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [examples/baseball.py](examples/baseball.py)
- [pyproject.toml](pyproject.toml)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/embeddings/index/__init__.py](src/python/txtai/embeddings/index/__init__.py)
- [src/python/txtai/models/pooling/__init__.py](src/python/txtai/models/pooling/__init__.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)

</details>



This page documents the build system used for developing and testing txtai. It covers the `Makefile` targets, GitHub Actions CI/CD workflows, Docker image builds, and documentation generation. For information about installing txtai as an end user, see [Installation and Setup](#10.1). For information about the testing framework itself, see [Testing Framework](#11.2).

## Overview

txtai uses a combination of Make, GitHub Actions, and Docker to automate builds, testing, and deployment. The build system supports local development, continuous integration across multiple operating systems, and containerized deployments.

```mermaid
graph TB
    subgraph "Local Development"
        Makefile["Makefile<br/>Build Targets"]
        Python["Python Environment<br/>PYTHONPATH Setup"]
    end
    
    subgraph "CI/CD Pipeline"
        BuildWorkflow[".github/workflows/build.yml<br/>Multi-OS Testing"]
        MinimalWorkflow[".github/workflows/minimal.yml<br/>Basic Install Test"]
        DocsWorkflow[".github/workflows/docs.yml<br/>Documentation Deploy"]
    end
    
    subgraph "Docker Build System"
        BaseDockerfile["docker/base/Dockerfile<br/>Base Image"]
        APIDockerfile["docker/api/Dockerfile<br/>API Service Image"]
        ServiceDockerfile["docker/service/Dockerfile<br/>Scheduled Service"]
    end
    
    subgraph "Build Artifacts"
        TestData["Test Data<br/>tests.tar.gz"]
        Coverage["Coverage Reports<br/>Coveralls"]
        DocsSite["Documentation Site<br/>GitHub Pages"]
        DockerImages["Docker Images<br/>Docker Hub"]
    end
    
    Makefile --> TestData
    Makefile --> Coverage
    Python --> Makefile
    
    BuildWorkflow --> Makefile
    BuildWorkflow --> Coverage
    BuildWorkflow --> TestData
    
    MinimalWorkflow --> Python
    
    DocsWorkflow --> DocsSite
    
    BaseDockerfile --> DockerImages
    APIDockerfile --> DockerImages
    ServiceDockerfile --> DockerImages
```

**Sources:** [Makefile:1-58](), [.github/workflows/build.yml:1-73](), [.github/workflows/docs.yml:1-18](), [.github/workflows/minimal.yml:1-18](), [docker/base/Dockerfile:1-39]()

## Makefile Targets

The `Makefile` serves as the primary interface for development tasks. It configures the Python environment and provides targets for testing and data management.

### Environment Configuration

The Makefile sets critical environment variables that define project structure and runtime behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `SRC_DIR` | `./src/python` | Location of txtai source code [Makefile:5-5]() |
| `TEST_DIR` | `./test/python` | Location of test suites [Makefile:6-6]() |
| `PYTHONPATH` | `${SRC_DIR}:${TEST_DIR}:${PYTHONPATH}` | Python module search path [Makefile:7-7]() |
| `PATH` | `${TEST_DIR}:${PATH}` | Executable search path [Makefile:8-8]() |
| `PYTHONWARNINGS` | `ignore` | Suppress Python warnings during tests [Makefile:9-9]() |
| `TOKENIZERS_PARALLELISM` | `false` | Disable tokenizer parallelism for tests [Makefile:12-12]() |

**Sources:** [Makefile:4-12]()

### Make Targets

```mermaid
graph LR
    data["make data<br/>Download Test Data"]
    test["make test<br/>Run Unit Tests"]
    coverage["make coverage<br/>Run Coverage Tests"]
    
    wget["wget tests.tar.gz<br/>GitHub Releases"]
    tar["tar -xvzf<br/>Extract to /tmp"]
    unittest["python -m unittest<br/>Test Discovery"]
    coveragerun["coverage run<br/>Individual Test Modules"]
    coveragecombine["coverage combine<br/>Merge Coverage Data"]
    
    data --> wget
    wget --> tar
    
    test --> unittest
    
    coverage --> coveragerun
    coveragerun --> coveragecombine
```

**Sources:** [Makefile:23-58]()

#### `make data`

Downloads and extracts test data from GitHub releases:

```makefile
data:
	mkdir -p /tmp/txtai
	wget -N https://github.com/neuml/txtai/releases/download/v6.2.0/tests.tar.gz -P /tmp
	tar -xvzf /tmp/tests.tar.gz -C /tmp
```

The test data archive contains pre-built models and fixtures used across test suites. The `-N` flag for `wget` enables timestamping, downloading only when the remote file is newer [Makefile:24-27]().

**Sources:** [Makefile:24-27]()

#### `make test`

Runs all unit tests using Python's `unittest` discovery:

```makefile
test:
	${PYTHON} -m unittest discover -v -s ${TEST_DIR}
```

The `PYTHON` variable defaults to `python` [Makefile:15-15](). The `-v` flag enables verbose output, and `-s ${TEST_DIR}` specifies the start directory for test discovery [Makefile:30-31]().

**Sources:** [Makefile:15-15](), [Makefile:30-31]()

#### `make coverage`

Executes comprehensive coverage testing by running individual test modules sequentially:

```bash
coverage run -m unittest discover -v -k testagent -s ${TEST_DIR}
coverage run -m unittest discover -v -k testann -s ${TEST_DIR}
# ... (many more test categories)
coverage combine
```

Each `coverage run` command accumulates coverage data for a specific test category (identified by `-k` filter) [Makefile:35-56](). The final `coverage combine` merges all coverage files into a single report [Makefile:57-57]().

**Sources:** [Makefile:34-58]()

## GitHub Actions CI/CD Pipeline

The CI/CD pipeline uses GitHub Actions to automate testing across multiple platforms.

### Build Workflow Architecture

```mermaid
graph TB
    trigger["Trigger<br/>push or pull_request"]
    
    subgraph "Matrix Strategy"
        ubuntu["ubuntu-latest<br/>Linux Build"]
        macos["macos-latest<br/>macOS Build"]
        windows["windows-latest<br/>Windows Build"]
    end
    
    subgraph "Setup Phase"
        checkout["actions/checkout@v6<br/>Clone Repository"]
        setuppy["actions/setup-python@v6<br/>Python 3.10"]
        setupjava["actions/setup-java@v5<br/>Java 21 Zulu"]
    end
    
    subgraph "Dependencies Phase"
        linuxdeps["apt-get install<br/>libportaudio2 libsndfile1"]
        macosdeps["brew install portaudio<br/>Env Vars (MPS, METAL)"]
        windowsdeps["choco install wget<br/>PYTHONIOENCODING=utf-8"]
    end
    
    subgraph "Build Phase"
        pipinstall["pip install wheel<br/>pip install .[all,dev]"]
        nltk["nltk.download<br/>punkt, tagger"]
        makedata["make data<br/>Download Test Data"]
        makecoverage["make coverage<br/>Run Tests"]
    end
    
    subgraph "Quality Checks"
        precommit["pre-commit/action@v3.0.1<br/>Linting (Ubuntu only)"]
        coveralls["coveralls --service=github<br/>Upload Coverage (Ubuntu only)"]
    end
    
    trigger --> ubuntu
    trigger --> macos
    trigger --> windows
    
    ubuntu --> checkout
    macos --> checkout
    windows --> checkout
    
    checkout --> setuppy
    setuppy --> setupjava
    
    setupjava --> linuxdeps
    setupjava --> macosdeps
    setupjava --> windowsdeps
    
    linuxdeps --> pipinstall
    macosdeps --> pipinstall
    windowsdeps --> pipinstall
    
    pipinstall --> nltk
    nltk --> makedata
    makedata --> makecoverage
    
    makecoverage --> precommit
    makecoverage --> coveralls
```

**Sources:** [.github/workflows/build.yml:1-73]()

### Platform-Specific Configuration

The build workflow adapts to each operating system's requirements:

#### Linux (Ubuntu)
Installs system libraries for audio pipelines (`libportaudio2`, `libsndfile1`) and cleans up the runner environment to free space [.github/workflows/build.yml:29-34]().

#### macOS
Disables GPU acceleration (`PYTORCH_MPS_DISABLE`, `LLAMA_NO_METAL`) to ensure stable CI testing and increases timeouts for Apache Tika [.github/workflows/build.yml:36-44]().

#### Windows
Sets `PYTHONIOENCODING=utf-8` to handle character encoding in the terminal and installs `wget` via Chocolatey for test data retrieval [.github/workflows/build.yml:46-50]().

**Sources:** [.github/workflows/build.yml:29-50]()

## Pre-commit Configuration

txtai uses `pre-commit` to enforce code quality and formatting.

| Tool | Version | Purpose |
|----------|---------|---------|
| `pylint` | `v3.3.1` | Static code analysis, disabling specific errors like `import-error` [.pre-commit-config.yaml:2-9]() |
| `black` | `24.10.0` | Opinionated code formatting [.pre-commit-config.yaml:10-15]() |

**Sources:** [.pre-commit-config.yaml:1-15]()

## Docker Build System

txtai provides Dockerfiles for building containerized deployments. The base image supports both CPU and GPU configurations.

### Base Image Build Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `BASE_IMAGE` | `python:3.10-slim` | Base container image [docker/base/Dockerfile:2-2]() |
| `GPU` | unset | If set, skips CPU-specific PyTorch install [docker/base/Dockerfile:6-6]() |
| `TARGETARCH` | auto | Target architecture [docker/base/Dockerfile:9-9]() |
| `PYTHON_VERSION` | `3` | Python version for linking [docker/base/Dockerfile:12-12]() |
| `COMPONENTS` | `[all]` | txtai extras to install [docker/base/Dockerfile:15-15]() |

**Sources:** [docker/base/Dockerfile:1-15]()

### Conditional PyTorch Installation

The `Dockerfile` performs a conditional install of CPU-only PyTorch for x86_64 architectures when GPU support is not requested, significantly reducing image size [docker/base/Dockerfile:30-30](). It also programmatically downloads required NLTK data during the build phase [docker/base/Dockerfile:32-32]().

**Sources:** [docker/base/Dockerfile:21-35]()

## Mock Server Testing

Several test suites use mock HTTP servers to test API clients and service integrations without external dependencies.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'feel good story'"]
        LLMQuery["'The sky is'"]
    end

    subgraph "Code Entity Space"
        Handler["RequestHandler<br/>BaseHTTPRequestHandler"]
        Server["HTTPServer<br/>127.0.0.1:8000"]
        LLM["LLM Pipeline<br/>txtai.pipeline.LLM"]
        Cluster["Cluster API<br/>testapi.testcluster"]
    end

    UserQuery --> Cluster
    Cluster --> Server
    Server --> Handler
    LLMQuery --> LLM
    LLM --> Server
```

### Example: LiteLLM Mock Server
The `TestLiteLLM` suite starts an `HTTPServer` on `127.0.0.1:8000` to simulate an OpenAI-compatible API [test/python/testpipeline/testllm/testlitellm.py:80-88](). The `RequestHandler` mocks both standard JSON responses and streaming `application/octet-stream` responses [test/python/testpipeline/testllm/testlitellm.py:33-71]().

**Sources:** [test/python/testpipeline/testllm/testlitellm.py:19-96](), [test/python/testapi/testcluster.py:28-93]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [Makefile](Makefile)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [setup.py](setup.py)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/console/__init__.py](src/python/txtai/console/__init__.py)
- [src/python/txtai/console/__main__.py](src/python/txtai/console/__main__.py)
- [src/python/txtai/console/base.py](src/python/txtai/console/base.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testconsole.py](test/python/testconsole.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



The txtai testing framework provides comprehensive test coverage for all components using Python's `unittest` framework, mock HTTP servers for testing distributed systems, and automated coverage tracking. This page describes the test structure, execution methods, mock server patterns, and coverage requirements.

For information about the build system and CI/CD workflows, see [Build System](#11.1). For details on how components handle optional dependencies during testing, see [Optional Dependencies](#11.3).

## Test Structure and Organization

The test suite is organized under the `test/python/` directory, mirroring the structure of the source code in `src/python/`. Each major component has its own test module or package:

| Test Module | Purpose | Test Files / Categories |
|------------|---------|------------|
| `testapi/` | API and application layer tests | `testcluster.py`, `testapiworkflow.py`, `testapipipeline.py`, `testapiembeddings.py` |
| `testpipeline/` | Pipeline tests by category | `testaudio`, `testdata`, `testimage`, `testllm`, `testtext`, `testtrain` |
| `testembeddings/` | Embeddings database tests | Index, search, SQL, graph operations |
| `testann/` | ANN backend tests | Faiss, Hnswlib, NumPy, PyTorch, Annoy, GGML, pgvector, sqlite-vec |
| `testdatabase/` | Database backend tests | SQLite, DuckDB implementations |
| `testvectors/` | Vector model tests | Dense, sparse, transformers, LiteLLM, Llama.cpp |
| `testworkflow/` | Workflow engine tests | Task types, execution modes |
| `testagent/` | Agent system tests | Tool usage, planning loop, smolagents integration |
| `testmodels/` | Model loading tests | Framework detection, ONNX, framework caching |
| `testscoring/` | Scoring method tests | BM25, TF-IDF, term weighting |
| `testgraph/` | Graph network tests | Topic modeling, NetworkX, RDBMS backends |
| `testoptional/` | Optional dependency tests | Simulates missing packages to test `ImportError` handling |

Tests follow standard Python `unittest` conventions with test classes inheriting from `unittest.TestCase` and test methods prefixed with `test`.

**Sources:** [Makefile:35-56](), [test/python/testoptional.py:13-16](), [test/python/testapi/testcluster.py:95-98]()

## Test Execution Flow

```mermaid
graph TB
    subgraph "Makefile_Targets"
        Make["make test / make coverage"]
    end
    
    subgraph "Environment_Setup"
        Env["Environment Variables"]
        SrcDir["SRC_DIR=./src/python"]
        TestDir["TEST_DIR=./test/python"]
        PyPath["PYTHONPATH"]
        TokenOff["TOKENIZERS_PARALLELISM=false"]
    end
    
    subgraph "Test_Data_Management"
        DataTarget["make data"]
        Download["wget tests.tar.gz"]
        Extract["tar -xvzf"]
        TmpDir["/tmp/txtai/"]
    end
    
    subgraph "Test_Execution_Engine"
        Discovery["unittest discover"]
        ModuleTests["Individual test modules"]
        CoverageRun["coverage run"]
        CoverageCombine["coverage combine"]
    end
    
    subgraph "Natural_Language_Space_to_Code_Entity_Space"
        APITests["testapi/"]
        PipeTests["testpipeline/"]
        EmbedTests["testembeddings/"]
        ANNTests["testann/"]
        WorkflowTests["testworkflow/"]
        AgentTests["testagent/"]
        ConsoleTests["testconsole.py"]
    end
    
    Make --> Env
    Env --> SrcDir
    Env --> TestDir
    Env --> PyPath
    Env --> TokenOff
    
    Make --> DataTarget
    DataTarget --> Download
    Download --> Extract
    Extract --> TmpDir
    
    Make --> Discovery
    Discovery --> ModuleTests
    
    ModuleTests --> APITests
    ModuleTests --> PipeTests
    ModuleTests --> EmbedTests
    ModuleTests --> ANNTests
    ModuleTests --> WorkflowTests
    ModuleTests --> AgentTests
    ModuleTests --> ConsoleTests
    
    CoverageRun --> ModuleTests
    ModuleTests --> CoverageCombine
```

**Test Execution Flow and Component Mapping**

The `Makefile` provides two primary test targets:
1. **`make test`**: Runs all tests using `unittest` discovery [Makefile:30-31]().
2. **`make coverage`**: Runs tests with coverage tracking for each module separately to ensure granular reporting [Makefile:34-58]().

The environment is configured with specific variables to ensure consistent behavior:
- `PYTHONPATH` includes both source and test directories [Makefile:7]().
- `TOKENIZERS_PARALLELISM=false` prevents deadlocks in multi-process tests [Makefile:12]().
- `PYTHONWARNINGS=ignore` suppresses noise during test execution [Makefile:9]().

**Sources:** [Makefile:1-58]()

## Running Tests

### Basic Test Execution
Run all tests:
```bash
make test
```
This executes `python -m unittest discover -v -s ${TEST_DIR}`, which discovers and runs all test files matching the pattern `test*.py` [Makefile:31]().

### Coverage Testing
Generate coverage reports:
```bash
make coverage
```
The coverage target runs tests for each module separately using the `-k` flag to filter by test name pattern, then combines the results using `coverage combine` [Makefile:34-57](). Configuration for coverage is defined in `.coveragerc` [/.coveragerc:1-9]().

### Test Data Management
Some tests require external data files. Download test data with:
```bash
make data
```
This downloads a test archive from GitHub releases and extracts it to `/tmp/txtai/` [Makefile:24-27]().

**Sources:** [Makefile:24-57](), [/.coveragerc:1-9]()

## Mock Server Framework

```mermaid
graph TB
    subgraph "Test_Class_Context"
        TestCase["unittest.TestCase"]
        SetupClass["setUpClass"]
        TearDownClass["tearDownClass"]
    end
    
    subgraph "Mock_HTTP_Infrastructure"
        HTTPServer["http.server.HTTPServer('127.0.0.1', port)"]
        Handler["RequestHandler(BaseHTTPRequestHandler)"]
        DoGet["do_GET()"]
        DoPost["do_POST()"]
    end
    
    subgraph "Execution_Threads"
        Thread["threading.Thread(target=serve_forever)"]
        ServeLoop["serve_forever()"]
    end
    
    subgraph "Code_Entity_Interactions"
        LLM["txtai.pipeline.LLM"]
        Cluster["txtai.api.application"]
        TestClient["fastapi.testclient.TestClient"]
    end
    
    TestCase --> SetupClass
    SetupClass --> HTTPServer
    HTTPServer --> Handler
    Handler --> DoGet
    Handler --> DoPost
    
    HTTPServer --> Thread
    Thread --> ServeLoop
    
    LLM -- "HTTP Request" --> ServeLoop
    Cluster -- "Shard Request" --> ServeLoop
    TestClient -- "API Request" --> Cluster
    
    TearDownClass --> Shutdown["httpd.shutdown()"]
```

**Mock Server Architecture for Distributed Component Testing**

The testing framework uses mock HTTP servers to simulate external services (shards, LLM providers, etc.) without requiring actual network connectivity.

### Cluster API Testing
The cluster API tests (`TestCluster`) use mock servers to simulate multiple embeddings shards.
- **Handler**: `RequestHandler` implements logic for `/count`, `/search`, and `/batchsearch` endpoints [test/python/testapi/testcluster.py:28-92]().
- **Server Setup**: Two `HTTPServer` instances are started on ports 8002 and 8003 in `setUpClass` [test/python/testapi/testcluster.py:127-135]().
- **Cleanup**: Servers are shut down in `tearDownClass` [test/python/testapi/testcluster.py:147-148]().

### LiteLLM and OpenCode Testing
Generative pipelines like `LiteLLM` and `OpenCode` are tested against mock servers to verify request formatting and response parsing.
- **LiteLLM**: Mocks both standard JSON responses and streaming `chat.completion.chunk` responses [test/python/testpipeline/testllm/testlitellm.py:33-60]().
- **OpenCode**: Tests the `OpenCode` session management and message formatting [src/python/txtai/pipeline/llm/opencode.py:68-87]().

**Sources:** [test/python/testapi/testcluster.py:28-148](), [test/python/testpipeline/testllm/testlitellm.py:19-96](), [src/python/txtai/pipeline/llm/opencode.py:56-87]()

## Optional Dependency Testing

The `testoptional.py` module is a critical part of the framework that ensures txtai behaves correctly when optional dependencies are missing.

### Simulation Mechanism
The `TestOptional` class simulates a clean environment by:
1. Identifying all optional modules (e.g., `annoy`, `fastapi`, `onnxruntime`) [test/python/testoptional.py:24-67]().
2. Backing up currently loaded modules in `sys.modules` [test/python/testoptional.py:73-76]().
3. Setting optional module entries in `sys.modules` to `None` and deleting `txtai` modules to force re-imports [test/python/testoptional.py:78-83]().
4. Restoring the original state in `tearDownClass` [test/python/testoptional.py:91-96]().

### Verification
Tests verify that components raise `ImportError` with descriptive messages when their required extras are not installed:
- **API**: `import txtai.api` should fail [test/python/testoptional.py:141-147]().
- **ANN**: `ANNFactory.create({"backend": "annoy"})` should fail [test/python/testoptional.py:116-117]().
- **Console**: `Console()` should fail [test/python/testoptional.py:149-157]().

**Sources:** [test/python/testoptional.py:1-263]()

## Console and CLI Testing

The `TestConsole` class tests the `txtai.console.Console` utility, which provides a REPL interface for interacting with embeddings and applications.

### Testing Strategy
- **Application Loading**: Verifies that `.load` correctly handles both YAML application files and raw embeddings indexes [test/python/testconsole.py:65-73](), [src/python/txtai/console/base.py:126-143]().
- **Search & Explain**: Tests the `.highlight` command, which uses `app.explain` to show token importance [test/python/testconsole.py:116-124](), [src/python/txtai/console/base.py:152-155]().
- **Workflow Execution**: Tests the `.workflow` command for triggering defined workflow tasks [test/python/testconsole.py:132-139](), [src/python/txtai/console/base.py:181-191]().

**Sources:** [test/python/testconsole.py:24-176](), [src/python/txtai/console/base.py:24-265]()

## Coverage Requirements

The framework enforces high coverage through the `make coverage` target. The `.coveragerc` file configures the run:
- **Source**: `src/python` [/.coveragerc:2]().
- **Concurrency**: Supports `multiprocessing` and `thread` to handle parallel test execution [/.coveragerc:3]().
- **Omissions**: Excludes `__main__.py` files from coverage metrics [/.coveragerc:5]().

The `Makefile` explicitly lists 22 separate `coverage run` commands covering every major subsystem from `testagent` to `testworkflow` [Makefile:35-56]().

**Sources:** [Makefile:34-58](), [/.coveragerc:1-9]()

---

# Page: Optional Dependencies

# Optional Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/python/txtai/models/models.py](src/python/txtai/models/models.py)
- [src/python/txtai/pipeline/factory.py](src/python/txtai/pipeline/factory.py)
- [src/python/txtai/pipeline/hfmodel.py](src/python/txtai/pipeline/hfmodel.py)
- [src/python/txtai/pipeline/hfpipeline.py](src/python/txtai/pipeline/hfpipeline.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/tensors.py](src/python/txtai/pipeline/tensors.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [src/python/txtai/workflow/task/factory.py](src/python/txtai/workflow/task/factory.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)

</details>



This page documents txtai's optional dependency system, which allows users to install only the packages they need for their specific use case. The system reduces installation size and prevents conflicts by making most dependencies optional while maintaining functionality through graceful error handling.

For information about the build system and development dependencies, see [Build System](#11.1). For the testing framework that validates optional dependency handling, see [Testing Framework](#11.2).

## Overview

txtai has a minimal set of required dependencies and organizes additional functionality into optional extras. When a component requires an optional dependency that isn't installed, it raises an `ImportError` with a clear message indicating which extra to install. This design allows the base package to remain lightweight while supporting advanced features when needed.

**Sources:** [setup.py:8-13](), [test/python/testoptional.py:1-96]()

## Optional Dependency Groups

The following diagram shows the relationship between optional dependency groups defined in `setup.py`:

```mermaid
graph TB
    install["Required Dependencies<br/>faiss-cpu, msgpack, torch<br/>transformers, numpy, pyyaml"]
    
    subgraph "Optional Extras"
        agent["agent<br/>mcpadapt, smolagents"]
        ann["ann<br/>annoy, bitsandbytes, ggml-py<br/>hnswlib, pgvector, scikit-learn<br/>scipy, sqlalchemy, sqlite-vec"]
        api["api<br/>aiohttp, fastapi, fastapi-mcp<br/>httpx, pillow, uvicorn"]
        cloud["cloud<br/>apache-libcloud, fasteners"]
        console["console<br/>rich"]
        database["database<br/>duckdb, pillow, sqlalchemy"]
        graph["graph<br/>grand-cypher, grand-graph<br/>networkx, sqlalchemy"]
        model["model<br/>onnx, onnxruntime"]
        scoring["scoring<br/>sqlalchemy"]
        vectors["vectors<br/>litellm, llama-cpp-python<br/>model2vec, scikit-learn<br/>sentence-transformers, staticvectors"]
        workflow["workflow<br/>apache-libcloud, croniter<br/>openpyxl, pandas, requests"]
    end
    
    subgraph "Pipeline Extras"
        paudio["pipeline-audio<br/>onnx, onnxruntime, scipy<br/>sounddevice, soundfile<br/>ttstokenizer, webrtcvad-wheels"]
        pdata["pipeline-data<br/>beautifulsoup4, chonkie<br/>docling, nltk, pandas, tika"]
        pimage["pipeline-image<br/>imagehash, pillow, timm"]
        pllm["pipeline-llm<br/>litellm, llama-cpp-python"]
        ptext["pipeline-text<br/>gliner, sentencepiece<br/>staticvectors"]
        ptrain["pipeline-train<br/>accelerate, bitsandbytes<br/>onnx, onnxmltools, peft"]
        pipeline["pipeline<br/>(combines all pipeline-*)"]
    end
    
    subgraph "Combined Extras"
        similarity["similarity<br/>(ann + vectors)"]
        all["all<br/>(all optional extras<br/>except dev)"]
        dev["dev<br/>black, coverage, pylint<br/>mkdocs-material, pre-commit"]
    end
    
    paudio --> pipeline
    pdata --> pipeline
    pimage --> pipeline
    pllm --> pipeline
    ptext --> pipeline
    ptrain --> pipeline
    
    ann --> similarity
    vectors --> similarity
    
    agent --> all
    api --> all
    cloud --> all
    console --> all
    database --> all
    graph --> all
    model --> all
    pipeline --> all
    scoring --> all
    similarity --> all
    workflow --> all
    
    style install fill:#f9f9f9
    style all fill:#e8e8e8
    style pipeline fill:#e8e8e8
    style similarity fill:#e8e8e8
```

**Sources:** [setup.py:14-139]()

### Dependency Group Reference

| Extra | Purpose | Key Packages |
|-------|---------|--------------|
| `agent` | Autonomous agent system with tool support | `smolagents`, `mcpadapt` |
| `ann` | Alternative ANN index backends | `annoy`, `hnswlib`, `pgvector`, `sqlite-vec`, `ggml-py` |
| `api` | REST API service with FastAPI | `fastapi`, `uvicorn`, `httpx`, `fastapi-mcp` |
| `cloud` | Cloud storage integration (S3, GCS, Azure) | `apache-libcloud`, `fasteners` |
| `console` | Rich terminal output formatting | `rich` |
| `database` | Alternative database backends | `duckdb`, `sqlalchemy` |
| `graph` | Graph network functionality | `networkx`, `grand-cypher`, `grand-graph` |
| `model` | ONNX model export and inference | `onnx`, `onnxruntime` |
| `pipeline-audio` | Audio processing pipelines | `soundfile`, `sounddevice`, `ttstokenizer` |
| `pipeline-data` | Data extraction and segmentation | `beautifulsoup4`, `chonkie`, `docling`, `nltk`, `pandas`, `tika` |
| `pipeline-image` | Image processing pipelines | `pillow`, `imagehash`, `timm` |
| `pipeline-llm` | LLM integration via llama.cpp and LiteLLM | `llama-cpp-python`, `litellm` |
| `pipeline-text` | Text processing pipelines | `gliner`, `sentencepiece`, `staticvectors` |
| `pipeline-train` | Model training and fine-tuning | `accelerate`, `peft`, `onnxmltools` |
| `pipeline` | All pipeline extras combined | (combines all `pipeline-*`) |
| `scoring` | Alternative scoring methods | `sqlalchemy` |
| `vectors` | Alternative vector model backends | `sentence-transformers`, `litellm`, `llama-cpp-python`, `model2vec` |
| `workflow` | Task orchestration and scheduling | `croniter`, `pandas`, `requests` |
| `similarity` | Combined ANN and vector extras | (combines `ann` + `vectors`) |
| `all` | All functional extras except dev | (all except `dev`) |
| `dev` | Development tools (linting, docs, testing) | `black`, `pylint`, `mkdocs-material` |

**Sources:** [setup.py:14-139]()

## Dependency Detection Pattern

The following diagram illustrates how txtai components check for optional dependencies and handle missing packages:

```mermaid
graph LR
    Import["Component Import"]
    TryBlock["try:<br/>from package import Class"]
    Success["Set FLAG = True<br/>Store reference"]
    Failure["except ImportError:<br/>Set FLAG = False"]
    
    Usage["Component Usage"]
    Check{"Check FLAG"}
    Execute["Execute Function<br/>with Dependency"]
    Error["raise ImportError<br/>install 'extra' to enable"]
    
    Import --> TryBlock
    TryBlock --> Success
    TryBlock --> Failure
    
    Usage --> Check
    Check -->|"FLAG = True"| Execute
    Check -->|"FLAG = False"| Error
    
    style Error fill:#f9f9f9
```

**Sources:** [src/python/txtai/pipeline/llm/opencode.py:8-13](), [src/python/txtai/pipeline/tensors.py:5-7]()

### Implementation Examples

Components use a consistent pattern to handle optional dependencies:

#### Pattern 1: Try-Except at Module Level

```python
# Conditional import with flag in OpenCode pipeline
try:
    import httpx
    HTTPX = True
except ImportError:
    HTTPX = False
```

Later in the code during initialization:

```python
if not HTTPX:
    raise ImportError('OpenCode is not available - install "pipeline" extra to enable')
```

**Sources:** [src/python/txtai/pipeline/llm/opencode.py:8-13](), [src/python/txtai/pipeline/llm/opencode.py:59-60]()

#### Pattern 2: Resolver Pattern

The `Resolver` class is used to dynamically load classes or functions based on string paths. This is used extensively in factories to load optional components without hardcoding imports.

```python
# In PipelineFactory.get()
return Resolver()(pipeline)
```

**Sources:** [src/python/txtai/pipeline/factory.py:36](), [src/python/txtai/workflow/task/factory.py:33]()

#### Pattern 3: Factory Method Checks

Factory classes like `GenerationFactory` check for specific frameworks and delegate to the appropriate class. If the backend is unknown or custom, it uses the `Resolver` to find the implementation.

```python
# In GenerationFactory.create()
if method == "litellm":
    return LiteLLM(path, **kwargs)
if method == "llama.cpp":
    return LlamaCpp(path, **kwargs)
```

**Sources:** [src/python/txtai/pipeline/llm/factory.py:33-39]()

## Testing Optional Dependencies

txtai includes comprehensive tests that simulate missing optional dependencies to ensure graceful error handling. The test suite uses a mock environment that prevents imports of optional packages.

```mermaid
graph TB
    Setup["TestOptional.setUpClass"]
    SaveModules["Save Current sys.modules"]
    ClearModules["Clear txtai.* modules"]
    StubOptional["Set optional packages to None"]
    
    TestMethod["Individual Test Method"]
    ImportComponent["Import Component"]
    CreateInstance["Create Instance"]
    AssertError["Assert ImportError Raised"]
    
    TearDown["TestOptional.tearDownClass"]
    RestoreModules["Restore Original sys.modules"]
    
    Setup --> SaveModules
    SaveModules --> ClearModules
    ClearModules --> StubOptional
    
    StubOptional --> TestMethod
    TestMethod --> ImportComponent
    ImportComponent --> CreateInstance
    CreateInstance --> AssertError
    
    AssertError --> TearDown
    TearDown --> RestoreModules
    
    style AssertError fill:#f9f9f9
```

**Sources:** [test/python/testoptional.py:18-96]()

### Test Implementation

The test class simulates missing dependencies by manipulating `sys.modules`:

```python
@classmethod
def setUpClass(cls):
    """
    Simulate optional packages not being installed
    """
    modules = [
        "annoy", "bitsandbytes", "bs4", "chonkie",
        "croniter", "docling.document_converter", "duckdb",
        # ... full list of optional packages
    ]
    
    # Get handle to all currently loaded txtai modules
    modules = modules + [key for key in sys.modules if key.startswith("txtai")]
    cls.modules = {module: None for module in modules}
    
    # Replace loaded modules with stubs
    for module in cls.modules:
        if module in sys.modules:
            cls.modules[module] = sys.modules[module]
        
        # Remove txtai modules. Set optional dependencies to None.
        if "txtai" in module:
            if module in sys.modules:
                del sys.modules[module]
        else:
            sys.modules[module] = None
```

**Sources:** [test/python/testoptional.py:18-82]()

### Test Categories

The test suite validates error handling for each component category:

| Test Method | Component Category | Validated Packages |
|-------------|-------------------|-------------------|
| `testAgent` | Agent system | `smolagents` |
| `testANN` | ANN backends | `annoy`, `ggml`, `hnswlib`, `pgvector`, `sqlite_vec`, `bitsandbytes`, `scipy` |
| `testApi` | API service | `fastapi` |
| `testConsole` | Console output | `rich` |
| `testCloud` | Cloud storage | `libcloud` |
| `testDatabase` | Database backends | `duckdb`, `sqlalchemy`, `PIL` |
| `testGraph` | Graph networks | `networkx`, `grandcypher`, `sqlalchemy` |
| `testModel` | ONNX models | `onnxruntime`, `scipy` |
| `testPipeline` | Pipeline components | Multiple pipeline-specific packages |
| `testScoring` | Scoring methods | `sqlalchemy` |
| `testVectors` | Vector models | `litellm`, `llama_cpp`, `model2vec`, `sentence_transformers`, `scipy`, `staticvectors` |
| `testWorkflow` | Workflow tasks | `pandas`, `PIL`, `croniter`, `libcloud` |

**Sources:** [test/python/testoptional.py:97-376]()

## Component-Specific Dependency Handling

### LLM Backend Resolution

The `GenerationFactory` handles the detection and loading of different LLM backends. If a specific backend like `llama.cpp` or `litellm` is requested but the underlying library is missing, an `ImportError` is raised.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Configures LLM Backend"]
    end

    subgraph "Code Entity Space"
        GF["GenerationFactory.create()"]
        Method["GenerationFactory.method()"]
        Resolver["Resolver"]
        
        HF["HFGeneration"]
        Lite["LiteLLM"]
        Llama["LlamaCpp"]
        Open["OpenCode"]
    end

    User --> GF
    GF --> Method
    Method -->|"transformers"| HF
    Method -->|"litellm"| Lite
    Method -->|"llama.cpp"| Llama
    Method -->|"opencode"| Open
    GF -->|"custom"| Resolver
```

**Sources:** [src/python/txtai/pipeline/llm/factory.py:13-74](), [src/python/txtai/pipeline/llm/__init__.py:5-12]()

### Pipeline Factory Architecture

The `PipelineFactory` uses `inspect` to discover available pipelines within the `txtai.pipeline` package. It maps short names to classes, allowing for flexible configuration-driven pipeline creation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Config["YAML Configuration: 'pipeline: transcription'"]
    end

    subgraph "Code Entity Space"
        PF["PipelineFactory.create()"]
        PList["PipelineFactory.list()"]
        PGet["PipelineFactory.get()"]
        Module["sys.modules['txtai.pipeline']"]
        
        Base["Pipeline (base class)"]
        Transcription["Transcription (class)"]
    end

    Config --> PF
    PF --> PGet
    PGet --> PList
    PList --> Module
    Module --"inspect.isclass"--> Transcription
    Transcription --"issubclass"--> Base
```

**Sources:** [src/python/txtai/pipeline/factory.py:14-77]()

### Task Factory Pattern

Similar to pipelines, workflows use the `TaskFactory` to resolve task implementations. It supports both built-in tasks and custom tasks via the `Resolver`.

**Sources:** [src/python/txtai/workflow/task/factory.py:10-60]()

## Installing Optional Dependencies

### Installation Syntax

Install txtai with optional dependencies using pip's extras syntax:

```bash
# Single extra
pip install txtai[api]

# Multiple extras
pip install txtai[api,vectors]

# All functional extras
pip install txtai[all]
```

**Sources:** [setup.py:141-170]()

### Common Installation Patterns

| Use Case | Installation Command |
|----------|---------------------|
| Semantic search only | `pip install txtai` (base installation) |
| API service | `pip install txtai[api]` |
| RAG with custom vectors | `pip install txtai[vectors,pipeline-llm]` |
| Complete AI platform | `pip install txtai[all]` |
| Agent with tools | `pip install txtai[agent,api,workflow]` |

**Sources:** [setup.py:127-139]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [LICENSE](LICENSE)
- [examples/baseball.py](examples/baseball.py)
- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)
- [pyproject.toml](pyproject.toml)
- [src/python/txtai/embeddings/index/__init__.py](src/python/txtai/embeddings/index/__init__.py)
- [src/python/txtai/models/pooling/__init__.py](src/python/txtai/models/pooling/__init__.py)

</details>



This page provides practical examples and implementation patterns for common txtai use cases. It demonstrates how to combine the core components (Embeddings, Pipelines, Workflows, and Agents) to build real-world AI applications. Each section includes code patterns with references to working examples in the repository.

For detailed configuration of individual components, see:
- [Embeddings Database Deep Dive](#3) for vector search configuration
- [LLM and RAG Pipelines](#4) for text generation details
- [Workflow System](#6) for task orchestration patterns
- [Agent System](#7) for autonomous problem solving

Over 70 [example notebooks](https://github.com/neuml/txtai/tree/master/examples) demonstrate these patterns in depth. This page highlights the most common patterns and their implementations.

---

## Use Case Architecture

The following diagram bridges the high-level use cases to the specific code entities that implement them.

### System Mapping Diagram
```mermaid
graph TB
    subgraph "Use Cases"
        UC1["Semantic Search<br/>Find similar content"]
        UC2["Question Answering<br/>Extract information"]
        UC3["RAG Applications<br/>Grounded generation"]
        UC4["Data Processing<br/>Transform & extract"]
        UC5["Autonomous Agents<br/>Multi-step reasoning"]
    end
    
    subgraph "Code Entity Space"
        Embeddings["txtai.embeddings.Embeddings"]
        LLM["txtai.pipeline.LLM"]
        RAG["txtai.pipeline.RAG"]
        Workflow["txtai.workflow.Workflow"]
        Agent["txtai.agent.Agent"]
        
        subgraph "Supporting Logic"
            Pipelines["txtai.pipeline.base.Pipeline"]
            Tasks["txtai.workflow.task.base.Task"]
            Tools["txtai.agent.tool.base.Tool"]
        end
    end
    
    UC1 --> Embeddings
    UC2 --> Embeddings
    UC2 --> Pipelines
    UC3 --> RAG
    UC3 --> Embeddings
    UC3 --> LLM
    UC4 --> Workflow
    UC4 --> Pipelines
    UC4 --> Tasks
    UC5 --> Agent
    UC5 --> Tools
    Agent --> Embeddings
    Agent --> Workflow
    Agent --> Pipelines
    RAG --> Embeddings
    RAG --> LLM
    Workflow --> Pipelines
```
**Sources:** [src/python/txtai/embeddings/base.py:25-50](), [src/python/txtai/pipeline/llm/llm.py:12-30](), [src/python/txtai/workflow/base.py:15-35](), [src/python/txtai/agent/base.py:18-40]()

---

## Semantic Search Examples

Semantic search finds similar content using vector embeddings rather than keyword matching. The `Embeddings` class provides the core functionality for indexing and querying.

### Implementation Pattern: Similarity vs. Search
The framework provides two primary ways to find similarity: immediate comparison via `similarity()` or persistent indexing via `index()`.

[examples/similarity.py:20-54]() demonstrates a basic similarity search:
```python
from txtai.embeddings import Embeddings

# Create embeddings model
embeddings = Embeddings({"path": "sentence-transformers/nli-mpnet-base-v2"})

# Get index of best section that matches query without persistent indexing
uid = embeddings.similarity(query, data)[0][0]
```

For large datasets, the persistent indexing pattern is used. [examples/baseball.py:114-130]() shows how to index structured statistics:
```python
def index(self):
    # Build data dictionary and transform to vectors
    vectors = {f'{row["yearID"]}{row["playerID"]}': self.transform(row) for _, row in self.stats.iterrows()}
    
    # Initialize and index
    embeddings = Embeddings({"transform": Stats.transform})
    embeddings.index((uid, vectors[uid], None) for uid in vectors)
    return embeddings
```

For details, see [Semantic Search](#12.1).

**Sources:** [examples/similarity.py:20-54](), [examples/baseball.py:114-130](), [src/python/txtai/embeddings/base.py:465-515]()

---

## RAG Application Patterns

Retrieval Augmented Generation (RAG) constrains LLM outputs using a knowledge base as context. The `RAG` pipeline combines embeddings search with LLM generation.

### RAG Component Interaction
```mermaid
graph LR
    User["User Query"] --> RAG_Pipe["txtai.pipeline.RAG"]
    RAG_Pipe --> Search["Embeddings.search()"]
    Search --> Context["Context Builder"]
    Context --> LLM_Gen["LLM Pipeline"]
    LLM_Gen --> Answer["Grounded Answer"]
```

The built-in `RAG` pipeline class automates the retrieval, prompting, and generation stages. It can be configured with various LLM backends including Hugging Face, llama.cpp, and LiteLLM.

For details, see [RAG Applications](#12.2).

**Sources:** [src/python/txtai/pipeline/llm/rag.py:14-45](), [src/python/txtai/pipeline/llm/llm.py:12-50]()

---

## Workflow Examples

Workflows chain pipelines together for deterministic data processing. The `Workflow` class executes a sequence of `Task` objects, supporting streaming and batch processing.

### Workflow Orchestration
[examples/workflows.py:104-144]() shows how a workflow is integrated into a Streamlit application:
```python
def build(self, name, config):
    # Create application from YAML config
    self.application = txtai.app.Application(config)

def run(self, data):
    # Process workflow results via streaming generator
    for result in self.application.workflow(self.name, data):
        st.write(result)
```

Common patterns include:
- **Transcription Workflows:** Combining `Transcription` and `Summary` pipelines. [examples/wiki.py:25-50]() shows a similar pattern using the `Summary` pipeline to process Wikipedia extracts.
- **Data Transformation:** Using `Textractor` to convert documents to text before indexing.

For details, see [Workflow Automation](#12.3).

**Sources:** [examples/workflows.py:104-144](), [examples/wiki.py:25-50](), [src/python/txtai/workflow/base.py:75-120]()

---

## Agent Examples

Agents autonomously solve problems by selecting and executing tools. The `Agent` class iteratively plans, executes, and evaluates until the goal is achieved.

### Agent-Tool Relationship
```mermaid
graph TD
    Agent["txtai.agent.Agent"] --> Plan["Execution Loop"]
    Plan --> ToolChoice["Tool Selection"]
    ToolChoice --> ETool["EmbeddingsTool"]
    ToolChoice --> PTool["PipelineTool"]
    ToolChoice --> WTool["WorkflowTool"]
    ETool --> Embeddings["txtai.Embeddings"]
    PTool --> Pipeline["txtai.Pipeline"]
    WTool --> Workflow["txtai.Workflow"]
```

Agents bridge the gap between deterministic workflows and flexible reasoning. They use a `ProcessFactory` to manage sub-processes and a `PipelineModel` to interface with the underlying LLM.

For details, see [Agent Applications](#12.4).

**Sources:** [src/python/txtai/agent/base.py:18-60](), [src/python/txtai/agent/factory.py:5-20]()

---

## Quick Reference

For specific use case details, see the following sub-pages:

- **[Semantic Search](#12.1)** — Examples of building semantic search applications with embeddings, including hybrid search, SQL filtering, and multimodal search (e.g., [examples/images.py]()).
- **[RAG Applications](#12.2)** — Examples of building RAG pipelines for question answering, graph-based RAG, and citation extraction.
- **[Workflow Automation](#12.3)** — Examples of data processing workflows, task automation, and scheduled execution.
- **[Agent Applications](#12.4)** — Examples of building autonomous agents for complex tasks, multi-agent collaboration, and tool integration.

**Sources:** [examples/images.py:19-52](), [examples/workflows.py:63-144](), [examples/similarity.py:15-54]()

---

# Page: Semantic Search

# Semantic Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb](examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb)
- [examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb](examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb)
- [examples/04_Add_semantic_search_to_Elasticsearch.ipynb](examples/04_Add_semantic_search_to_Elasticsearch.ipynb)
- [examples/05_Extractive_QA_with_txtai.ipynb](examples/05_Extractive_QA_with_txtai.ipynb)
- [examples/06_Extractive_QA_with_Elasticsearch.ipynb](examples/06_Extractive_QA_with_Elasticsearch.ipynb)
- [examples/07_Apply_labels_with_zero_shot_classification.ipynb](examples/07_Apply_labels_with_zero_shot_classification.ipynb)
- [src/python/txtai/console/__init__.py](src/python/txtai/console/__init__.py)
- [src/python/txtai/console/__main__.py](src/python/txtai/console/__main__.py)
- [src/python/txtai/console/base.py](src/python/txtai/console/base.py)
- [test/python/testconsole.py](test/python/testconsole.py)

</details>



This page covers building semantic search applications with txtai's Embeddings database. Semantic search finds results based on meaning rather than keyword matching, enabling natural language queries to discover conceptually similar documents.

For information about the broader Embeddings database architecture including storage backends and indexing operations, see [Embeddings Database Deep Dive](3.1). For RAG applications that combine semantic search with language model generation, see [RAG Applications](12.2).

## What is Semantic Search

Semantic search transforms text into vector representations (embeddings) where similar concepts produce similar vectors. Unlike traditional keyword-based search, semantic search understands natural language and returns results with similar meaning even when different words are used.

Traditional search: `"lottery ticket"` → only matches documents containing those exact words  
Semantic search: `"feel good story"` → matches `"Maine man wins $1M from $25 lottery ticket"` [test/python/testconsole.py:36-42]()

The key insight is that documents are indexed as embeddings vectors in a high-dimensional space where distance corresponds to semantic similarity.

Sources: [test/python/testconsole.py:36-42](), [examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb:111-122]()

## Core Architecture

### Embeddings Class Structure

The `Embeddings` class orchestrates semantic search by combining vector models, ANN indexes, and optional content storage.

**Embeddings Architecture Diagram**
```mermaid
graph TB
    subgraph "txtai.embeddings.Embeddings"
        Embeddings["Embeddings<br/>Central orchestrator"]
        
        subgraph "Core Components"
            Model["self.model<br/>Vectors instance"]
            ANN["self.ann<br/>ANN instance"]
            Database["self.database<br/>Database instance"]
            Scoring["self.scoring<br/>Scoring instance"]
            Graph["self.graph<br/>Graph instance"]
        end
        
        subgraph "Primary Operations"
            Index["index(documents)<br/>Build index"]
            Search["search(query, limit)<br/>Find similar"]
            BatchSearch["batchsearch(queries)<br/>Batch queries"]
            Transform["transform(document)<br/>Text to vector"]
            Similarity["similarity(query, data)<br/>Compare similarity"]
        end
    end
    
    Embeddings --> Model
    Embeddings --> ANN
    Embeddings --> Database
    Embeddings --> Scoring
    Embeddings --> Graph
```

Sources: [examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb:103-137](), [examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb:78-102]()

### Indexing and Search Flow

**Data Flow: Natural Language to Vector Space**
```mermaid
graph LR
    subgraph "Indexing Pipeline"
        Docs["Documents<br/>[(id, text, tags)]"]
        StreamFunc["stream()<br/>Generator"]
        EmbeddingsClass["txtai.embeddings.Embeddings"]
        VectorModel["self.model<br/>encode()"]
        ANNIndex["self.ann<br/>index()"]
        DBStore["self.database<br/>insert()"]
    end
    
    subgraph "Search Pipeline"
        Query["Query Text"]
        QueryEmbed["self.model<br/>encode([query])"]
        ANNSearch["self.ann<br/>search()"]
        DBRetrieve["self.database<br/>search()"]
        Results["Results<br/>list(dict)"]
    end
    
    Docs --> StreamFunc
    StreamFunc --> EmbeddingsClass
    EmbeddingsClass --> VectorModel
    VectorModel --> ANNIndex
    Docs --> DBStore
    
    Query --> QueryEmbed
    QueryEmbed --> ANNSearch
    ANNSearch --> DBRetrieve
    DBRetrieve --> Results
```

Sources: [examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb:105-137](), [examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb:81-102]()

## Basic Usage

### Creating and Indexing

The simplest semantic search requires creating an `Embeddings` instance and calling `index()` with a data source. Data is often streamed from external databases like SQLite.

```python
import sqlite3
from txtai import Embeddings

def stream():
    db = sqlite3.connect("articles.sqlite")
    cur = db.cursor()
    cur.execute("SELECT Id, Text FROM sections")
    for row in cur:
        yield (row[0], row[1], None)

# Create embeddings instance
embeddings = Embeddings(path="neuml/pubmedbert-base-embeddings")

# Build embeddings index
embeddings.index(stream())
```

Sources: [examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb:99-137]()

### Searching

The `search()` method finds the most similar documents to a query. If content storage is enabled, it returns full document metadata.

```python
# Returns top 5 matches
results = embeddings.search("risk factors", limit=5)

# With content storage, results are dictionaries
# [{'id': '123', 'text': '...', 'score': 0.98}, ...]
```

Sources: [examples/03_Build_an_Embeddings_index_from_a_data_source.ipynb:146-160](), [test/python/testconsole.py:45-48]()

## Search Modes

### Hybrid Search

Hybrid search combines dense vector similarity with sparse keyword-based scoring (like BM25) to provide better precision for specific terms while maintaining semantic context.

```python
# Hybrid: dense + sparse
embeddings = Embeddings({
    "path": "sentence-transformers/nli-mpnet-base-v2",
    "content": True,
    "hybrid": True
})
```

Sources: [test/python/testconsole.py:45](), [examples/04_Add_semantic_search_to_Elasticsearch.ipynb:154-156]()

### Re-ranking with Similarity

A common pattern is to use a fast retrieval method (like a standard `Embeddings` search or Elasticsearch) followed by a high-accuracy `Similarity` pipeline for re-ranking.

```python
from txtai.pipeline import Similarity

# 1. Initial retrieval
results = [text for _, text in search(query)]

# 2. Re-rank results
similarity = Similarity("valhalla/distilbart-mnli-12-3")
ranked = [(score, results[x]) for x, score in similarity(query, results)]
```

Sources: [examples/02_Build_an_Embeddings_index_with_Hugging_Face_Datasets.ipynb:90-105]()

## Console Interface

The `txtai.console` module provides a Command Line Interface (CLI) for interacting with embeddings indexes and applications. It is built on top of the `cmd.Cmd` class and uses the `rich` library for formatted output.

### Console Architecture

**Console Implementation Bridge**
```mermaid
graph TD
    subgraph "txtai.console.base.Console"
        CLI["Console(Cmd)<br/>src/python/txtai/console/base.py"]
        Loop["default(line)<br/>Event loop"]
        SearchCmd["search(query)<br/>Default action"]
        LoadCmd[".load path<br/>Load index/app"]
        WorkflowCmd[".workflow name<br/>Run workflow"]
    end
    
    subgraph "Core Engine"
        App["txtai.app.Application"]
        Embed["txtai.embeddings.Embeddings"]
    end
    
    CLI --> App
    CLI --> Embed
    Loop --> SearchCmd
    Loop --> LoadCmd
    Loop --> WorkflowCmd
    SearchCmd --> Embed
```

Sources: [src/python/txtai/console/base.py:24-91](), [src/python/txtai/console/__main__.py:10-22]()

### Console Commands

The console supports several built-in commands:
- `.load <path>`: Loads a YAML configuration or an embeddings index [src/python/txtai/console/base.py:126-142]()
- `.limit <n>`: Sets the maximum number of results to return [src/python/txtai/console/base.py:114-124]()
- `.highlight`: Enables result highlighting using the `explain` feature [src/python/txtai/console/base.py:102-112]()
- `.workflow <name> <data>`: Executes a named workflow from the application [src/python/txtai/console/base.py:181-191]()

Sources: [src/python/txtai/console/base.py:75-91](), [test/python/testconsole.py:65-139]()

## Extractive Question Answering

Semantic search can be extended into an extractive QA system by combining an `Embeddings` index with an `Extractor` pipeline. The search identifies relevant context, and the extractor finds the specific answer within that context.

```python
from txtai.embeddings import Embeddings
from txtai.pipeline import Extractor

# Initialize components
embeddings = Embeddings({"path": "sentence-transformers/nli-mpnet-base-v2"})
extractor = Extractor(embeddings, "distilbert-base-cased-distilled-squad")

# Run QA
question = "What team won the game?"
results = extractor([(question, question, question, False)], data)
```

Sources: [examples/05_Extractive_QA_with_txtai.ipynb:71-78](), [examples/05_Extractive_QA_with_txtai.ipynb:108-120]()

## External Datastores

txtai is datastore-agnostic. While it has built-in support for SQLite and DuckDB, it can also provide semantic ranking and QA on top of external systems like Elasticsearch.

### Integration with Elasticsearch

1. Index data into Elasticsearch using standard clients.
2. Use Elasticsearch for initial keyword retrieval.
3. Pass retrieved text to txtai `Similarity` or `Extractor` for semantic processing.

Sources: [examples/06_Extractive_QA_with_Elasticsearch.ipynb:135-177](), [examples/04_Add_semantic_search_to_Elasticsearch.ipynb:107-141]()

---

# Page: RAG Applications

# RAG Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/33_Query_translation.ipynb](examples/33_Query_translation.ipynb)
- [examples/42_Prompt_driven_search_with_LLMs.ipynb](examples/42_Prompt_driven_search_with_LLMs.ipynb)
- [examples/44_Prompt_templates_and_task_chains.ipynb](examples/44_Prompt_templates_and_task_chains.ipynb)
- [examples/46_Whats_new_in_txtai_6_0.ipynb](examples/46_Whats_new_in_txtai_6_0.ipynb)
- [examples/51_Custom_API_Endpoints.ipynb](examples/51_Custom_API_Endpoints.ipynb)
- [examples/52_Build_RAG_pipelines_with_txtai.ipynb](examples/52_Build_RAG_pipelines_with_txtai.ipynb)
- [examples/53_Integrate_LLM_Frameworks.ipynb](examples/53_Integrate_LLM_Frameworks.ipynb)
- [examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb](examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb)
- [examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb](examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb)
- [examples/58_Advanced_RAG_with_graph_path_traversal.ipynb](examples/58_Advanced_RAG_with_graph_path_traversal.ipynb)
- [examples/59_Whats_new_in_txtai_7_0.ipynb](examples/59_Whats_new_in_txtai_7_0.ipynb)
- [examples/62_RAG_with_llama_cpp_and_external_API_services.ipynb](examples/62_RAG_with_llama_cpp_and_external_API_services.ipynb)
- [examples/63_How_RAG_with_txtai_works.ipynb](examples/63_How_RAG_with_txtai_works.ipynb)
- [examples/73_Chunking_your_data_for_RAG.ipynb](examples/73_Chunking_your_data_for_RAG.ipynb)

</details>



This page demonstrates practical patterns and examples for building Retrieval Augmented Generation (RAG) applications with txtai. RAG applications combine vector search with large language models to generate answers grounded in specific knowledge bases, reducing hallucinations and improving answer quality.

For the core RAG pipeline implementation details, see [RAG Pipeline](4.2). For LLM configuration and model backends, see [LLM Pipeline](4.1). For semantic search fundamentals, see [Semantic Search](12.1).

## Purpose and Scope

This page covers:
- Common RAG application architectures and patterns.
- Document question-answering systems with citations.
- Advanced context management including graph-based RAG and path traversal.
- Data chunking strategies for optimized retrieval.
- Integration with external API services and local frameworks like `llama.cpp`.

**Sources:** [examples/52_Build_RAG_pipelines_with_txtai.ipynb:9-19](), [examples/63_How_RAG_with_txtai_works.ipynb:9-23]()

## Basic RAG Architecture

A RAG application follows a two-stage process: retrieval of relevant context from a knowledge base, followed by generation of an answer using that context. The `RAG` pipeline class in txtai automates this flow by wrapping an `Embeddings` instance (for retrieval) and an `LLM` pipeline (for generation).

### Natural Language to Code Entity Mapping

The following diagram bridges high-level RAG concepts to the specific code entities in the txtai framework.

**Title: RAG Architecture Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["User Question"]
        KnowledgeBase["Knowledge Base"]
        Prompt["Instruction Prompt"]
        Response["Final Answer"]
    end
    
    subgraph "Code Entity Space"
        Embeddings["txtai.Embeddings<br/>(search)"]
        LLMPipeline["txtai.pipeline.LLM<br/>(generator)"]
        RAGPipeline["txtai.pipeline.RAG<br/>(orchestrator)"]
        Template["txtai.pipeline.text.rag.RAG(template=...)"]
    end
    
    UserQuery -.->|"input"| RAGPipeline
    KnowledgeBase -.->|"source"| Embeddings
    Prompt -.->|"config"| Template
    Response -.->|"output"| RAGPipeline
    
    RAGPipeline -->|"calls"| Embeddings
    RAGPipeline -->|"calls"| LLMPipeline
    Embeddings -->|"provides"| Context["Context String"]
    Context --> LLMPipeline
    Template -->|"formats"| LLMPipeline
```
**Sources:** [examples/52_Build_RAG_pipelines_with_txtai.ipynb:393-427](), [examples/63_How_RAG_with_txtai_works.ipynb:55-77](), [src/python/txtai/pipeline/text/rag.py:12-25]()

## Document Question-Answering System

### Indexing and Chunking Strategies
Effective RAG requires breaking documents into manageable "chunks". The `Textractor` pipeline supports extracting text and chunking data. A common pattern is "late chunking" where chunks are contextually aware.

```python
from txtai import Embeddings
from txtai.pipeline import Textractor

# Text extraction pipeline with late chunking via Chonkie
textractor = Textractor(chunker="late")
embeddings = Embeddings(content=True)

# Stream chunks into index
def stream():
    urls = ["https://github.com/neuml/txtai"]
    for x, url in enumerate(urls):
        chunks = textractor(url)
        for chunk in chunks:
            yield x, chunk

embeddings.index(stream())
```
**Sources:** [examples/73_Chunking_your_data_for_RAG.ipynb:37-82](), [examples/52_Build_RAG_pipelines_with_txtai.ipynb:154-158]()

### LLM Backends: Local vs. API
txtai supports multiple backends for the generation stage, including Hugging Face Transformers, `llama.cpp` (GGUF), and external APIs via `LiteLLM`.

| Backend | Implementation | Usage |
| :--- | :--- | :--- |
| **Transformers** | `txtai.pipeline.LLM` | Default for local models |
| **llama.cpp** | `txtai.pipeline.LLM` | For GGUF files (CPU/GPU optimized) |
| **LiteLLM** | `txtai.pipeline.LLM` | For OpenAI, Anthropic, etc. |

**Sources:** [examples/53_Integrate_LLM_Frameworks.ipynb:62-67](), [examples/62_RAG_with_llama_cpp_and_external_API_services.ipynb:9-13]()

## Advanced Retrieval Patterns

### Graph-Based RAG
Semantic graphs allow for multi-hop retrieval and relationship-based context building. Instead of a simple vector search, the system can traverse paths between entities.

**Title: Graph RAG Data Flow**
```mermaid
graph LR
    subgraph "Retrieval Stage"
        Q[Query] --> VS[Vector Search]
        VS --> G[Graph Network]
        G --> Path[Graph Path Traversal]
        Path --> Context[Aggregated Context]
    end
    
    subgraph "Generation Stage"
        Context --> LLM[LLM Pipeline]
        LLM --> Answer[Final Answer]
    end

    subgraph "Entities"
        EmbeddingsDB["txtai.Embeddings(graph=...)"]
        GraphSearch["embeddings.graph.search()"]
    end

    VS -.-> EmbeddingsDB
    Path -.-> GraphSearch
```
**Sources:** [examples/58_Advanced_RAG_with_graph_path_traversal.ipynb:9-15](), [examples/55_Generate_knowledge_with_Semantic_Graphs_and_RAG.ipynb:9-13]()

### LLM-Driven Entity Extraction
You can build a knowledge graph by using an LLM to extract entities and relationships from text, then indexing those relationships into the `Embeddings` graph component.

```python
# Extract relationships via LLM
prompt = "Extract an entity relationship graph from the following text. Output as JSON."
# Index nodes and edges
embeddings = Embeddings(content=True, graph={"topics": {}})
embeddings.index(extracted_data)
```
**Sources:** [examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb:82-119](), [examples/57_Build_knowledge_graphs_with_LLM_driven_entity_extraction.ipynb:162-181]()

## Citation and Reference Generation

The `RAG` pipeline can provide references to the source material used to generate an answer by setting `output="reference"`.

```python
from txtai import RAG
rag = RAG(embeddings, llm, output="reference")
result = rag("Tell me about someone lucky")

print("ANSWER:", result["answer"])
print("REFERENCE:", result["reference"])
```
The system identifies the best matching document ID from the context used in the prompt.

**Sources:** [examples/53_Integrate_LLM_Frameworks.ipynb:111-116](), [examples/52_Build_RAG_pipelines_with_txtai.ipynb:519-530]()

## Workflow Integration

RAG processes can be chained using `Workflows` and `TemplateTask` to create complex multi-step pipelines.

```python
from txtai import LLM, Workflow
from txtai.workflow import TemplateTask

# Chain tasks together
workflow = Workflow([
    TemplateTask(
        template="Summarize this: {text}",
        action=llm
    ),
    TemplateTask(
        template="Translate to French: {text}",
        action=llm
    )
])
```
**Sources:** [examples/44_Prompt_templates_and_task_chains.ipynb:76-92](), [examples/44_Prompt_templates_and_task_chains.ipynb:148-161]()

## Summary of Key Classes

| Class | Role in RAG | Source |
| :--- | :--- | :--- |
| `txtai.pipeline.RAG` | Orchestrates retrieval and generation. | [src/python/txtai/pipeline/text/rag.py:12]() |
| `txtai.pipeline.LLM` | Unified interface for local/API text generation. | [src/python/txtai/pipeline/text/llm.py:12]() |
| `txtai.Embeddings` | Provides vector/graph/SQL search capabilities. | [src/python/txtai/embeddings/base.py:22]() |
| `txtai.pipeline.Textractor` | Extracts and chunks document text. | [src/python/txtai/pipeline/data/textractor.py:14]() |

**Sources:** [examples/52_Build_RAG_pipelines_with_txtai.ipynb:17-19](), [examples/63_How_RAG_with_txtai_works.ipynb:17-23]()

---

# Page: Workflow Automation

# Workflow Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/16_Train_a_text_labeler.ipynb](examples/16_Train_a_text_labeler.ipynb)
- [examples/17_Train_without_labels.ipynb](examples/17_Train_without_labels.ipynb)
- [examples/19_Train_a_QA_model.ipynb](examples/19_Train_a_QA_model.ipynb)
- [examples/20_Extractive_QA_to_build_structured_data.ipynb](examples/20_Extractive_QA_to_build_structured_data.ipynb)
- [examples/21_Export_and_run_other_machine_learning_models.ipynb](examples/21_Export_and_run_other_machine_learning_models.ipynb)
- [examples/22_Transform_tabular_data_with_composable_workflows.ipynb](examples/22_Transform_tabular_data_with_composable_workflows.ipynb)
- [examples/23_Tensor_workflows.ipynb](examples/23_Tensor_workflows.ipynb)
- [examples/26_Entity_extraction_workflows.ipynb](examples/26_Entity_extraction_workflows.ipynb)
- [examples/27_Workflow_scheduling.ipynb](examples/27_Workflow_scheduling.ipynb)
- [examples/28_Push_notifications_with_workflows.ipynb](examples/28_Push_notifications_with_workflows.ipynb)
- [examples/41_Train_a_language_model_from_scratch.ipynb](examples/41_Train_a_language_model_from_scratch.ipynb)
- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)

</details>



This page demonstrates how to use txtai workflows for automation of data processing tasks. Workflows enable scheduled execution, batch processing, concurrent task execution, and integration with external services. The examples focus on practical automation patterns for production systems including tabular data transformation, tensor workflows, and push notifications.

## Introduction to Workflow Automation

Workflows in txtai are generator-based streaming pipelines that process data in batches, making them efficient for large-scale automation tasks. The `Workflow` class orchestrates execution of multiple `Task` instances.

Key automation capabilities include:
- **Scheduled execution** using cron expressions.
- **Batch processing** with configurable batch sizes to manage memory.
- **Concurrent execution** using thread or process pools via the `Execute` class.
- **Tabular Transformation** mapping structured data (CSV, JSON) to embeddings.
- **Service integration** through specialized task types like `ServiceTask` and `RetrieveTask`.

```mermaid
graph TD
    subgraph "Workflow.Workflow Class"
        WorkflowInit["Workflow.__init__<br/>tasks, batch, workers"]
        WorkflowCall["Workflow.__call__<br/>Generator execution"]
        WorkflowSchedule["Workflow.schedule<br/>Cron-based scheduling"]
    end
    
    subgraph "Task.Task Class"
        TaskInit["Task.__init__<br/>action, concurrency, merge"]
        TaskCall["Task.__call__<br/>Process elements"]
        TaskExecute["Task.execute<br/>Run actions"]
    end
    
    subgraph "Execute.Execute Class"
        ExecuteRun["Execute.run<br/>thread/process pools"]
        ThreadPool["ThreadPool<br/>I/O-bound tasks"]
        ProcessPool["Pool<br/>CPU-bound tasks"]
    end
    
    WorkflowCall --> TaskCall
    TaskCall --> TaskExecute
    TaskExecute --> ExecuteRun
    ExecuteRun --> ThreadPool
    ExecuteRun --> ProcessPool
    WorkflowSchedule --> WorkflowCall
```
Sources: [examples/workflows.py:63-145](), [examples/22_Transform_tabular_data_with_composable_workflows.ipynb:102-113](), [examples/23_Tensor_workflows.ipynb:200-220]()

## Tabular Data Transformation

txtai supports processing structured data grouped into rows and columns (CSV, JSON, XML). The `Tabular` pipeline is frequently used within workflows to transform these formats into `(id, text, tag)` tuples suitable for indexing.

### CSV to Embeddings Workflow
A common automation pattern involves reading a CSV, extracting specific columns, and building a semantic index.

```python
from txtai.pipeline import Tabular
from txtai.workflow import Task, Workflow

# Map 'url' column to ID and 'title' column to text
tabular = Tabular(idcolumn="url", textcolumns=["title"])

# Create workflow to process CSV
workflow = Workflow([Task(tabular)])

# Elements can be file paths or raw data
for result in workflow(["metadata.csv"]):
    print(result) # (id, text, None)
```

Sources: [examples/22_Transform_tabular_data_with_composable_workflows.ipynb:102-113](), [examples/22_Transform_tabular_data_with_composable_workflows.ipynb:161-172]()

## Tensor Workflow Automation

Workflows can efficiently process large tensors by utilizing NumPy/PyTorch slicing and memory mapping. This prevents "Out of Memory" (OOM) errors when performing operations like `tanh` transforms on multi-gigabyte arrays.

### Batch Tensor Processing
Instead of loading a massive array into GPU memory at once, a workflow can slice a `np.memmap` array into batches.

```python
import numpy as np
import torch
from txtai.workflow import Workflow, Task

# Large memory-mapped array (e.g., 8GB)
data = np.memmap("data.npy", dtype=np.float32, shape=(2000000, 1024))

def process(x):
    # Convert slice to GPU tensor, transform, and return to CPU
    return torch.tanh(torch.from_numpy(x).to("cuda:0")).cpu().numpy()

# Workflow with batch size of 250,000 rows
workflow = Workflow([Task(process)], batch=250000)

for result in workflow(data):
    # Process results in batches
    pass
```

Sources: [examples/23_Tensor_workflows.ipynb:75-91](), [examples/23_Tensor_workflows.ipynb:153-164](), [examples/23_Tensor_workflows.ipynb:210-225]()

## Scheduled Workflows and Push Notifications

Workflows can be scheduled to run at specific intervals using cron syntax. A powerful use case is monitoring an external service and pushing notifications when specific semantic criteria are met.

### Semantic Notification Pattern
The following example monitors Hacker News and sends a Slack alert if an article matches a query.

```yaml
# workflow.yml
writable: true
embeddings:
  path: sentence-transformers/nli-mpnet-base-v2
  content: true

tabular:
  idcolumn: url
  textcolumns: [title]

# Custom Slack class defined in Python
__main__.Slack:

workflow:
  index:
    schedule:
      cron: "0/5 * * * * *" # Every 5 seconds
    tasks:
      - task: service
        url: https://hn.algolia.com/api/v1/search?hitsPerPage=50
        method: get
        extract: [hits]
      - action: tabular
      - action: upsert
  alert:
    schedule:
      cron: "0/1 * * * *" # Every minute
    elements:
      - "select id, text, score from txtai where similar('software library') and score >= 0.4"
    tasks:
      - action: search
      - action: __main__.Slack
```

Sources: [examples/28_Push_notifications_with_workflows.ipynb:141-187](), [examples/28_Push_notifications_with_workflows.ipynb:92-122]()

## Implementation Detail: Threaded API Service

For automation that requires a listening endpoint, txtai workflows can be wrapped in a threaded `uvicorn` server. This allows a background process to handle workflow execution while exposing an API.

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Process
    participant Application
    participant Workflow

    User->>Streamlit: Upload workflow.yml
    Streamlit->>Process: build(name, config)
    Process->>Application: new Application(config)
    User->>Streamlit: Input data/query
    Streamlit->>Process: run(data)
    Process->>Application: workflow(name, data)
    Application->>Workflow: execute tasks
    Workflow-->>User: Stream results
```

Sources: [examples/workflows.py:26-61](), [examples/workflows.py:63-145](), [examples/workflows.py:225-259]()

## Automation Task Summary

| Task/Pipeline | Input Type | Output Type | Automation Purpose |
| :--- | :--- | :--- | :--- |
| `Tabular` | CSV/JSON/Dict | `(id, text, tag)` | Structured data ingestion |
| `ServiceTask` | URL/Params | API Response | External data fetching |
| `RetrieveTask` | URL | Local Path | Automated file downloads |
| `index` / `upsert` | Elements | None | Automatic index updates |
| `search` | Query | Results | Automated monitoring/alerts |

Sources: [examples/22_Transform_tabular_data_with_composable_workflows.ipynb:102-113](), [examples/28_Push_notifications_with_workflows.ipynb:158-174](), [examples/workflows.py:129-145]()

---

# Page: Agent Applications

# Agent Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/66_Generative_Audio.ipynb](examples/66_Generative_Audio.ipynb)
- [examples/67_Whats_new_in_txtai_8_0.ipynb](examples/67_Whats_new_in_txtai_8_0.ipynb)
- [examples/68_Analyzing_Hugging_Face_Posts_with_Graphs_and_Agents.ipynb](examples/68_Analyzing_Hugging_Face_Posts_with_Graphs_and_Agents.ipynb)
- [examples/69_Granting_autonomy_to_agents.ipynb](examples/69_Granting_autonomy_to_agents.ipynb)
- [examples/71_Analyzing_LinkedIn_Company_Posts_with_Graphs_and_Agents.ipynb](examples/71_Analyzing_LinkedIn_Company_Posts_with_Graphs_and_Agents.ipynb)
- [examples/72_Parsing_the_stars_with_txtai.ipynb](examples/72_Parsing_the_stars_with_txtai.ipynb)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)

</details>



This document provides practical examples of building autonomous agent applications with txtai. Agents are designed to solve complex, multi-faceted problems by autonomously selecting and executing tools to accomplish user goals.

For information about the core agent architecture and API reference, see [Agent System](). For deterministic multi-step processing, see [Workflow Automation](). For question-answering with context retrieval, see [RAG Applications]().

Sources: [docs/agent/index.md:1-10](), [README.md:39-47]()

## Agent Fundamentals

An agent application consists of three core components: an LLM for reasoning, a collection of tools, and an execution loop that iteratively works toward solving the user's request.

### Basic Agent Structure

The `Agent` class in `txtai` (defined in `txtai.agent.base.Agent`) acts as the central orchestrator, bridging the "Natural Language Space" of user queries to the "Code Entity Space" of tools and model backends.

**Agent Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Agent Components [Code Entity Space]"
        AgentClass["Agent class<br/>(txtai.agent.Agent)"]
        LLMModel["LLM pipeline<br/>(txtai.pipeline.llm.LLM)"]
        ToolsList["tools parameter<br/>(list of callables/configs)"]
    end
    
    subgraph "Tool Types [Code Entity Space]"
        FunctionTool["Function tool<br/>(Python callable)"]
        EmbeddingsTool["Embeddings tool<br/>(txtai.embeddings.Embeddings)"]
        BuiltinTool["Built-in tool<br/>(e.g., websearch)"]
    end
    
    subgraph "Execution Loop [Logic Flow]"
        UserRequest["User request [NL Space]"]
        AnalyzeStep["Analyze problem"]
        PlanStep["Generate strategy"]
        SelectTool["Select tool"]
        ExecuteTool["Execute tool"]
        ObserveStep["Observe results"]
        CheckGoal{"Goal achieved?"}
        FinalAnswer["Return answer [NL Space]"]
    end
    
    AgentClass --> LLMModel
    AgentClass --> ToolsList
    
    ToolsList --> FunctionTool
    ToolsList --> EmbeddingsTool
    ToolsList --> BuiltinTool
    
    UserRequest --> AnalyzeStep
    AnalyzeStep --> PlanStep
    PlanStep --> SelectTool
    SelectTool --> ExecuteTool
    ExecuteTool --> ObserveStep
    ObserveStep --> CheckGoal
    CheckGoal -->|No| PlanStep
    CheckGoal -->|Yes| FinalAnswer
```

Sources: [docs/agent/index.md:14-50](), [README.md:47-47](), [examples/67_Whats_new_in_txtai_8_0.ipynb:65-97]()

### Agent Invocation Pattern

Agents are instantiated with the `Agent` class and called directly with a text prompt. They leverage the `smolagents` framework for the underlying execution logic.

| Component | Configuration | Example |
|-----------|---------------|---------|
| LLM | `model` parameter | `"Qwen/Qwen3-4B-Instruct-2507"` |
| Tools | `tools` parameter | `[today, wikipedia, arxiv, "websearch"]` |
| Execution | `max_steps` parameter | `10` |

The agent is invoked by calling it as a function. It internally manages the loop until it reaches a conclusion or exhausts the `max_steps`.

Sources: [docs/agent/index.md:45-50](), [examples/67_Whats_new_in_txtai_8_0.ipynb:93-97]()

## Multi-Step Reasoning Applications

Agents excel at problems requiring multiple data lookups. Unlike single-query RAG systems, agents can perform iterative searches to resolve dependencies.

### Comparative Analysis Example

In this scenario, an agent determines which of two cities has a higher population. This requires two distinct data retrieval steps followed by a comparison.

**Iterative Reasoning Flow**

```mermaid
graph LR
    subgraph "Agent Execution Flow"
        Query["Query: Which city has<br/>higher population,<br/>Boston or New York?"]
        
        Step1["Step 1: Search for<br/>Boston population"]
        Tool1["Tool: web_search / wikipedia"]
        Result1["Result: ~675,647"]
        
        Step2["Step 2: Search for<br/>New York population"]
        Tool2["Tool: wikipedia"]
        Result2["Result: ~8,804,190"]
        
        Step3["Step 3: Compare<br/>and conclude"]
        Answer["Answer: New York City"]
    end
    
    Query --> Step1
    Step1 --> Tool1
    Tool1 --> Result1
    Result1 --> Step2
    Step2 --> Tool2
    Tool2 --> Result2
    Result2 --> Step3
    Step3 --> Answer
```

Sources: [docs/agent/index.md:54-62](), [examples/67_Whats_new_in_txtai_8_0.ipynb:101-125]()

## Agentic RAG Applications

Agentic RAG extends traditional RAG by enabling multi-source information gathering and iterative refinement. Instead of a single vector search, the agent orchestrates multiple queries across different data stores like Wikipedia, ArXiv, and the live web.

### Research Report Generation

The following pattern demonstrates using an agent to build comprehensive reports with citations:

```python
researcher = """
You're an expert researcher looking to write a paper on {topic}.
Search for websites, scientific papers and Wikipedia related to the topic.
Write a report with summaries and references (with hyperlinks).
Write the text as Markdown.
"""

agent(researcher.format(topic="alien life"))
```

Sources: [docs/agent/index.md:64-79](), [examples/67_Whats_new_in_txtai_8_0.ipynb:156-163]()

## Agent Team Applications

Agents can be passed as tools to other agents, enabling the creation of "Agent Teams". This allows for specialized reasoning engines where a coordinator delegates tasks to domain experts.

### Multi-Agent Architecture

```mermaid
graph TB
    subgraph "Coordinator Agent [Natural Language Space]"
        CoordAgent["Agent:<br/>coordinator<br/>(txtai.Agent)"]
        CoordTools["Tools list:<br/>websearcher<br/>wikiman<br/>researcher"]
    end
    
    subgraph "Specialist Agents [Code Entity Space]"
        WebAgent["Agent:<br/>websearcher<br/>tools: ['websearch']"]
        
        WikiAgent["Agent:<br/>wikiman<br/>tools: [wikipedia_config]"]
        
        ResearchAgent["Agent:<br/>researcher<br/>tools: [arxiv_config]"]
    end
    
    Request["User request:<br/>Research Signal Processing"]
    
    CoordAgent --> CoordTools
    CoordTools --> WebAgent
    CoordTools --> WikiAgent
    CoordTools --> ResearchAgent
    
    Request --> CoordAgent
```

Sources: [docs/agent/index.md:81-132]()

### Agent Team Configuration Pattern

Specialist agents are defined as dictionaries within the `tools` list of the coordinator agent:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Tool identifier for the LLM | `"wikiman"` |
| `description` | Instruction for when to use this agent | `"I search Wikipedia and answer questions"` |
| `target` | The actual agent instance | `wikiman` (Agent object) |

Sources: [docs/agent/index.md:95-132]()

## Agent Tooling and Autonomy

txtai provides a set of default tools to connect agents with the operating system and external data.

### Default OS Toolkit

When `tools=["defaults"]` is specified, the agent gains access to the following system capabilities:

| Tool | Code Entity / Action | Description |
|:-----|:---------------------|:------------|
| `bash` | `subprocess.run` | Runs shell commands |
| `edit` | File manipulation | Edits a file in place and returns a diff |
| `glob` | `glob.glob` | Finds matching file patterns |
| `read` | `txtai.pipeline.Textractor` | Reads file/URL content with text extraction |
| `write` | File I/O | Writes content to a local file |

Sources: [examples/84_Agent_Tools.ipynb:53-70]()

### Granting Autonomy

Agents can be given open-ended tasks that require them to generate their own research topics and verify them against databases.

```python
agent("I'm bored. Think about 2-3 disparate topics and use those to search wikipedia to generate something fascinating.")
```

In this mode, the agent uses its internal reasoning to select search terms (e.g., "Great Barrier Reef", "Dark Matter", "Voynich Manuscript") and iteratively builds a report.

Sources: [examples/69_Granting_autonomy_to_agents.ipynb:41-94]()

## Analyzing Data with Graphs and Agents

Agents can be integrated with `txtai`'s graph capabilities to explore relationships in complex datasets.

### Knowledge Graph Exploration

Applications like "Parsing the Stars" demonstrate building a knowledge graph from Wikipedia and then using an agent to traverse it.

1. **Extraction**: Use `txtai.pipeline.Entity` (e.g., GLiNER) to extract entities from text.
2. **Indexing**: Store entities and their relationships in a `txtai.embeddings.Embeddings` index with `graph` enabled.
3. **Agent Analysis**: Use the agent to run graph queries or path traversals to answer astronomical questions.

Sources: [examples/72_Parsing_the_stars_with_txtai.ipynb:7-64](), [docs/usecases.md:54-54]()

### Social Media Engagement Analysis

Agents can analyze structured data (like LinkedIn or Hugging Face posts) by combining SQL queries with vector search to identify trends and suggest engagement improvements.

Sources: [docs/agent/index.md:150-152](), [docs/usecases.md:54-54]()

## Summary of Agent Applications

| Use Case | Implementation Strategy |
|:---------|:------------------------|
| **Comparative Search** | Single agent with multiple search tools (Wikipedia, ArXiv). |
| **Agentic RAG** | Iterative retrieval loop with Markdown report generation. |
| **Agent Teams** | Hierarchical agents where a coordinator delegates to specialists. |
| **OS Automation** | Agents using the `defaults` toolkit for file and shell operations. |
| **Graph Analysis** | Agents combined with Semantic Graphs for relationship discovery. |

Sources: [docs/agent/index.md:1-155](), [examples/84_Agent_Tools.ipynb:8-16](), [examples/69_Granting_autonomy_to_agents.ipynb:7-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [setup.py](setup.py)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [src/python/txtai/ann/__init__.py](src/python/txtai/ann/__init__.py)
- [src/python/txtai/ann/base.py](src/python/txtai/ann/base.py)
- [src/python/txtai/database/base.py](src/python/txtai/database/base.py)
- [src/python/txtai/database/sql/__init__.py](src/python/txtai/database/sql/__init__.py)
- [src/python/txtai/database/sql/aggregate.py](src/python/txtai/database/sql/aggregate.py)
- [src/python/txtai/database/sql/base.py](src/python/txtai/database/sql/base.py)
- [src/python/txtai/database/sql/expression.py](src/python/txtai/database/sql/expression.py)
- [src/python/txtai/database/sql/token.py](src/python/txtai/database/sql/token.py)
- [src/python/txtai/database/sqlite.py](src/python/txtai/database/sqlite.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/models/pooling/base.py](src/python/txtai/models/pooling/base.py)
- [src/python/txtai/models/pooling/factory.py](src/python/txtai/models/pooling/factory.py)
- [src/python/txtai/models/pooling/late.py](src/python/txtai/models/pooling/late.py)
- [src/python/txtai/models/pooling/muvera.py](src/python/txtai/models/pooling/muvera.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/text/lateencoder.py](src/python/txtai/pipeline/text/lateencoder.py)
- [src/python/txtai/scoring/base.py](src/python/txtai/scoring/base.py)
- [src/python/txtai/scoring/bm25.py](src/python/txtai/scoring/bm25.py)
- [src/python/txtai/scoring/factory.py](src/python/txtai/scoring/factory.py)
- [src/python/txtai/scoring/sif.py](src/python/txtai/scoring/sif.py)
- [src/python/txtai/vectors/dense/huggingface.py](src/python/txtai/vectors/dense/huggingface.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testagent.py](test/python/testagent.py)
- [test/python/testdatabase/testsql.py](test/python/testdatabase/testsql.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)
- [test/python/testmodels/__init__.py](test/python/testmodels/__init__.py)
- [test/python/testmodels/testmodels.py](test/python/testmodels/testmodels.py)
- [test/python/testmodels/testpooling.py](test/python/testmodels/testpooling.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)
- [test/python/testpipeline/testtext/testlabels.py](test/python/testpipeline/testtext/testlabels.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



This page provides a technical reference for codebase-specific terms, abbreviations, and domain concepts used throughout the txtai framework. It is designed to help onboarding engineers navigate the relationships between natural language concepts and their implementations in the code.

## Core Concepts

### Embeddings Database
The foundational component of txtai. Unlike a simple vector store, an embeddings database in txtai is a union of vector indexes, a relational database (content storage), and a graph network.
*   **Implementation**: Defined in the `Embeddings` class in [src/python/txtai/embeddings/base.py:22-27]().
*   **Data Flow**: The `index` method [src/python/txtai/embeddings/base.py:103-154]() coordinates the transformation of raw data into vectors via a `Transform` object, storage in the `database`, and the building of the `ann` (Approximate Nearest Neighbor) index.

### Pipeline
A modular unit of work that wraps a specific AI model or task (e.g., translation, transcription, LLM generation).
*   **Implementation**: Base logic is often derived from `HFPipeline` or `Pipeline`.
*   **Key Classes**: `LLM` [src/python/txtai/pipeline/llm/__init__.py](), `RAG` [docs/pipeline/llm/rag.md](), and `Transcription`.
*   **Factory**: Pipelines are typically instantiated via a factory pattern to handle different backends (e.g., `GenerationFactory` in [src/python/txtai/pipeline/llm/factory.py]()).

### Workflow
A system for chaining multiple pipelines and tasks into a processing graph. Workflows are generator-based to support streaming large datasets without memory exhaustion.
*   **Implementation**: `Workflow` class in [src/python/txtai/workflow/base.py:19-20]().
*   **Execution**: Tasks within a workflow are executed via the `__call__` method, which iterates through `Task` objects [src/python/txtai/workflow/base.py:76-100]().

### Agent
An autonomous system built on top of `smolagents` that uses LLMs to plan and execute tasks by calling tools (embeddings, pipelines, or workflows).
*   **Implementation**: `Agent` class in [src/python/txtai/agent/base.py:15-20]().
*   **Bridge**: Uses `PipelineModel` to allow txtai pipelines to act as LLM backends for the agent.

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ANN** | Approximate Nearest Neighbor. The backend used to search high-dimensional vectors. | [src/python/txtai/ann/base.py:1-10]() |
| **Content Storage** | The relational database (SQLite or DuckDB) that stores the actual document text and metadata. | [src/python/txtai/database/base.py:15-20]() |
| **Hybrid Search** | A search method combining dense vector similarity with sparse keyword scoring (e.g., BM25). | [test/python/testembeddings.py:206-215]() |
| **Subindex** | A nested embeddings index within a main index, used for sharding or multi-stage retrieval. | [src/python/txtai/embeddings/base.py:73-74]() |
| **Transform** | The process of converting input data (text, images, audio) into numerical vector representations. | [src/python/txtai/embeddings/base.py:117-123]() |
| **WAL Mode** | Write-Ahead Logging. A SQLite configuration used to improve concurrency for read/write operations. | [src/python/txtai/database/sqlite.py:21-22]() |

---

## Architecture Diagrams

### From Natural Language to Code Entities: The Embeddings Database
The following diagram bridges the conceptual "Search" request to the specific code classes that handle the data flow.

**Title: Search Execution Flow**
```mermaid
graph TD
    User["User Query (Natural Language)"] --> Embeddings["Embeddings.search()"]
    
    subgraph "src/python/txtai/embeddings/"
        Embeddings --> Query["search.Query"]
        Query --> Model["vectors.Vectors (Encoder)"]
    end
    
    subgraph "Vector Space Search"
        Model --> ANN["ann.ANN (Faiss/Hnswlib)"]
    end
    
    subgraph "Relational Content Space"
        ANN --> SQL["database.sql.SQL (Parser)"]
        SQL --> DB["database.sqlite.SQLite"]
    end
    
    DB --> Result["Final Result Set (Text + Score)"]
```
**Sources:** [src/python/txtai/embeddings/base.py:22-75](), [src/python/txtai/database/base.py:116-164](), [src/python/txtai/database/sqlite.py:11-24]().

---

### Agentic Orchestration
This diagram shows how the `Agent` entity interacts with the rest of the txtai ecosystem using the `smolagents` framework.

**Title: Agent Tool Integration**
```mermaid
graph LR
    subgraph "LLM Controller"
        Agent["agent.Agent"]
        PM["agent.PipelineModel"]
    end

    subgraph "Tools (src/python/txtai/agent/tool/)"
        Skill["tool.skill.Skill"]
        Func["tool.function.Function"]
        TFactory["tool.factory.ToolFactory"]
    end

    subgraph "Execution Layer"
        WF["workflow.Workflow"]
        EP["embeddings.Embeddings"]
    end

    Agent --> TFactory
    TFactory --> Skill
    TFactory --> Func
    Agent --> PM
    Skill --> WF
    Func --> EP
```
**Sources:** [src/python/txtai/agent/base.py:15-40](), [src/python/txtai/agent/tool/factory.py:1-15](), [src/python/txtai/agent/tool/skill.py:1-10]().

---

## Domain Concepts

### Scoring
Scoring refers to the calculation of relevance for documents. txtai supports traditional algorithms like BM25 and TF-IDF, which are implemented as `Scoring` instances.
*   **Implementation**: `Scoring` base class [src/python/txtai/scoring/base.py:6-9]().
*   **BM25**: Specifically handled in `BM25` class [src/python/txtai/scoring/bm25.py]().
*   **Integration**: Used during the `Embeddings.index` process if `issparse()` is true [src/python/txtai/embeddings/base.py:144-145]().

### SQL Translation
txtai allows querying the embeddings database using SQL. This involves a custom translation layer that maps standard SQL to the underlying storage and injects a `SIMILAR()` function for vector search.
*   **Implementation**: `SQL` parser in [src/python/txtai/database/sql/base.py]().
*   **SIMILAR() Function**: The `embed` method in the database layer handles injecting similarity results into the SQL `WHERE` clause [src/python/txtai/database/base.py:194-203]().

### Task Unpacking
In workflows, tasks can receive data in various formats (e.g., `(id, data, tags)` tuples). "Unpacking" refers to the logic that extracts the specific data field needed for a pipeline.
*   **Implementation**: Controlled by the `unpack` attribute in `Task` [src/python/txtai/workflow/task/base.py]().
*   **Usage**: See `testExtractWorkflow` in [test/python/testworkflow.py:201-216]().

---
**Sources:**
- [README.md:30-52]()
- [setup.py:30-125]()
- [src/python/txtai/embeddings/base.py:22-203]()
- [src/python/txtai/database/base.py:15-220]()
- [src/python/txtai/scoring/base.py:6-180]()
- [src/python/txtai/workflow/base.py:19-100]()
- [src/python/txtai/agent/base.py:15-40]()