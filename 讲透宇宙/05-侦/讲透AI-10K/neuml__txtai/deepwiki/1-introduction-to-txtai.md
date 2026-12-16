<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 1 Introduction to txtai · fetched 2026-11-19 -->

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

