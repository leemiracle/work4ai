<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 1 Overview · fetched 2026-11-18 -->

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

