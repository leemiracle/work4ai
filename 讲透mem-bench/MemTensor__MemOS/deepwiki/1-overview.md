<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



**MemOS** is a Memory Operating System for Large Language Models (LLMs) and AI agents that provides unified **store**, **retrieve**, and **manage** operations for long-term memory. It enables context-aware and personalized interactions through a structured, inspectable memory system built on graph and vector databases [README.md:41-44]().

This page provides an introduction to MemOS architecture, core concepts, and deployment models. For detailed information on specific subsystems:
- **Project Structure**: Repository organization and module hierarchy. See [Project Structure](#1.1).
- **Key Features**: Multi-modal memory, memory cubes, and async scheduling. See [Key Features](#1.2).
- **Installation and Configuration**: Setup guides for Docker, CLI, and local environments. See [Getting Started](#2).
- **API Reference**: REST endpoints and request/response models. See [API Reference](#5).
- **Storage Backends**: Graph database and vector store implementations. See [Storage Backends](#8).

**Sources:** [README.md:41-51](), [src/memos/__init__.py:1-20]()

---

## The Memory Operating System Concept

MemOS applies the **operating system metaphor** to memory management for AI systems. Just as traditional operating systems manage computational resources (CPU, memory, I/O), MemOS orchestrates memory resources across multiple dimensions [src/memos/mem_os/core.py:38-43]():

| OS Function | MemOS Equivalent | Implementation |
|-------------|------------------|----------------|
| Process Management | Multi-user/Multi-tenant Orchestration | `MOSCore`, `UserManager` |
| Memory Management | Memory Cube Allocation & Lifecycle | `GeneralMemCube`, `MOSCore` |
| File System | Graph-based Memory Storage | `TreeTextMemory`, `BaseGraphDB` |
| Scheduler | Asynchronous Memory Processing | `GeneralScheduler`, `SchedulerFactory` |
| I/O System | Memory Read/Write Operations | `MemReaderFactory`, `Searcher` |
| API Layer | User Interface | FastAPI routers and handlers |

The system is structured as a **layered architecture** with clear separation of concerns, enabling modular backend selection and scalable multi-user deployment [src/memos/mem_os/core.py:38-55]().

**Sources:** [src/memos/mem_os/core.py:38-55](), [README.md:41-44]()

---

## Overall Architecture

The following diagram illustrates the request flow from client interfaces through the orchestration layers to the specialized processing and storage backends.

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Dashboard"]
        APIClient["API Clients"]
        OpenClawPlugin["OpenClaw Plugins"]
        CLIInterface["CLI memos"]
    end
    
    subgraph "API Layer - FastAPI"
        ProductRouter["ProductRouter<br/>/product/*"]
        ServerRouter["ServerRouter<br/>/server/*"]
    end
    
    subgraph "MOS Orchestration Layer"
        MOSCore["MOSCore<br/>Base operations"]
        MOS["MOS<br/>CoT enhancement"]
        UserManager["UserManager<br/>MySQL/SQLAlchemy"]
    end
    
    subgraph "Memory Cube Layer"
        GeneralMemCube["GeneralMemCube"]
        TextMem["TreeTextMemory"]
        ActMem["ActivationMemory"]
        PrefMem["PreferenceMemory"]
    end
    
    subgraph "Processing & Scheduling"
        MemReader["MemReaderFactory"]
        GeneralScheduler["GeneralScheduler<br/>Async tasks"]
        LLMs["LLMFactory"]
    end
    
    subgraph "Storage Backends"
        GraphDB["BaseGraphDB<br/>Neo4j/PolarDB/Postgres"]
        VectorDB["Vector Store<br/>Qdrant/Milvus"]
        Redis["Redis Streams<br/>Task queues"]
    end
    
    WebClient --> ProductRouter
    APIClient --> ProductRouter
    OpenClawPlugin --> ProductRouter
    CLIInterface --> MOS
    
    ProductRouter --> MOSCore
    MOSCore --> MOS
    MOSCore --> UserManager
    
    MOSCore --> GeneralMemCube
    GeneralMemCube --> TextMem
    GeneralMemCube --> ActMem
    GeneralMemCube --> PrefMem
    
    MOSCore --> GeneralScheduler
    GeneralScheduler --> Redis
    
    TextMem --> GraphDB
    TextMem --> VectorDB
    
    MOSCore --> MemReader
    MemReader --> LLMs
```

**Sources:** [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-56](), [src/memos/mem_os/core.py:111-139]()

---

## Core Components and Class Hierarchy

### MOS Class Hierarchy

The system uses a layered inheritance structure to manage shared resources while providing specialized behavior for complex reasoning and multi-tenant environments.

```mermaid
graph TD
    MOSCore["MOSCore<br/>src/memos/mem_os/core.py<br/>Base memory operations"]
    MOS["MOS<br/>src/memos/mem_os/main.py<br/>CoT enhancement"]
    MOSForTestScheduler["MOSForTestScheduler<br/>src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py"]
    
    MOSCore -->|"inherits"| MOS
    MOS -->|"inherits"| MOSForTestScheduler
    
    MOSCore -.->|"manages"| MemCubes["mem_cubes: OptimizedThreadSafeDict"]
    MOSCore -.->|"uses"| UserManagerCore["user_manager: UserManager"]
    MOSCore -.->|"uses"| ChatLLM["chat_llm: BaseLLM"]
    MOSCore -.->|"uses"| MemReader["mem_reader: BaseMemReader"]
    
    MOS -.->|"adds"| COTEnhancement["enable_cot: bool<br/>CoT decomposition"]
```

**Component Responsibilities:**

| Class | File | Primary Role |
|-------|------|--------------|
| `MOSCore` | [src/memos/mem_os/core.py:38-43]() | Base memory operations, cube management, and user validation. |
| `MOS` | [src/memos/mem_os/main.py:24-28]() | Advanced chat capabilities including Chain-of-Thought (CoT) decomposition [src/memos/mem_os/main.py:108-129](). |
| `GeneralMemCube` | [src/memos/mem_cube/general.py:6-6]() | Logical container for a user's memory across text, activation, and preference types. |
| `GeneralScheduler` | [src/memos/mem_scheduler/general_scheduler.py:8-8]() | Asynchronous task processing engine for background memory ingestion [src/memos/mem_os/core.py:111-139](). |
| `UserManager` | [src/memos/mem_user/user_manager.py:26-26]() | Manages user identities, roles, and cube access permissions. |

**Sources:** [src/memos/mem_os/core.py:38-139](), [src/memos/mem_os/main.py:24-129](), [src/memos/mem_user/user_manager.py:26-26]()

---

## Memory Cube Architecture

**Memory Cubes** are isolated containers that encapsulate different memory types for a user or project. Each cube composition is defined by its configuration [src/memos/configs/mem_cube.py:6-6]().

- **TreeTextMemory**: Graph-based persistent storage for long-term and working memory [src/memos/mem_os/main.py:13-13]().
- **ActivationMemory**: Short-term context and activation traces [src/memos/mem_os/core.py:27-27]().
- **PreferenceMemory**: Specialized storage for user preferences and personas [pyproject.toml:100-104]().

For details on how these cubes are isolated and composed, see [Memory Cubes](#3.2).

**Sources:** [src/memos/mem_cube/general.py:6-6](), [src/memos/mem_os/core.py:53-55]()

---

## Configuration and Deployment

MemOS is designed for flexibility, supporting both lightweight local use and enterprise-grade multi-tenant deployments.

### Backend Support
The system uses factory patterns to support multiple backends [src/memos/llms/factory.py:9-9](), [src/memos/mem_reader/factory.py:15-15]():
- **Graph Databases**: Neo4j, PolarDB, and PostgreSQL (via optional dependencies) [pyproject.toml:74-78]().
- **LLM Providers**: OpenAI, Ollama, and HuggingFace [pyproject.toml:39-41](), [tests/mem_os/test_memos_core.py:23-40]().
- **Vector Stores**: Milvus, Qdrant, and native DB vector support [pyproject.toml:101-105](), [pyproject.toml:137-137]().

### Deployment Models
- **Cloud Service**: Hosted memory service with multi-agent sharing [README.md:113-116]().
- **Self-hosted**: 100% local deployment with zero cloud dependency [README.md:154-181]().
- **Local Plugin**: Lightweight integration for OpenClaw and Hermes Agents [README.md:62-70]().

For installation instructions, see [Installation](#2.1).

**Sources:** [pyproject.toml:38-145](), [README.md:41-114](), [src/memos/configs/mem_os.py:4-4]()

---

## Version and Package Information

**Current Version:** `2.0.31` [pyproject.toml:7-7](), [src/memos/__init__.py:1-1]()

**Package Name:** `MemoryOS` [pyproject.toml:6-6]()

**Python Support:** >= 3.10 [pyproject.toml:11-11]()

**Key Dependencies:**
- `openai` (>=1.77.0) — Core LLM interaction [pyproject.toml:39-39]()
- `fastapi[all]` — Web API framework [pyproject.toml:43-43]()
- `sqlalchemy` — SQL toolkit for user management [pyproject.toml:44-44]()
- `redis` — Stream processing for `mem-scheduler` [pyproject.toml:82-82]()

**Sources:** [pyproject.toml:1-51](), [src/memos/__init__.py:1-1]()

---

