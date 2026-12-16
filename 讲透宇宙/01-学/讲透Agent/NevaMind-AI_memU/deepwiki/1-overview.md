<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [assets/memorize.png](assets/memorize.png)
- [assets/retrieve.png](assets/retrieve.png)
- [assets/structure.png](assets/structure.png)
- [pyproject.toml](pyproject.toml)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to memU, a proactive memory framework designed for **24/7 AI agents**. It covers the system's purpose, core capabilities, architectural components, and how to get started.

For detailed architectural internals, see [System Architecture](#8). For step-by-step setup instructions, see [Getting Started](#3). For complete API documentation, see [Python SDK Reference](#4).

---

## What is memU?

memU is a Python-based memory framework built for long-running AI agents. It enables agents to continuously capture and understand user intent, extract discrete memory items, and organize them into a hierarchical structure that serves both reactive queries and proactive context loading [README.md:23-25]().

**Core Design Philosophy:** "Memory as File System" — memU treats memory like a structured, hierarchical file system where Categories are folders (🏷️ auto-organized topics), Memory Items are files (🧠 extracted facts/preferences), Cross-references are symlinks (🔄 related memories linked), and Resources are mount points (📥 original conversations/documents) [README.md:43-58]().

**Deployment Options:**
- **Cloud**: Hosted service at [memu.bot](https://memu.bot) with continuous sync and visual dashboard [README.md:33-39]().
- **Self-Hosted**: Direct SDK integration with pluggable storage backends (PostgreSQL+pgvector for production, SQLite for local development, in-memory for testing) [pyproject.toml:70-72]().

**Sources:** [README.md:1-58](), [pyproject.toml:1-72]()

---

## Core Capabilities

| Capability | Description |
|------------|-------------|
| 🤖 **24/7 Proactive Agent** | Always-on memory agent that works continuously in the background—never sleeps, never forgets [README.md:90-92](). |
| 🎯 **User Intention Capture** | Automatically understands and remembers user goals, preferences, and context across sessions [README.md:91-91](). |
| 💰 **Cost Efficient** | Reduces long-running token costs by caching insights and avoiding redundant LLM calls [README.md:92-92](). |
| 🗃️ **Hierarchical Storage** | Resource → Item → Category architecture for structured, searchable intelligence [README.md:74-76](). |
| 🔄 **Dual Retrieval** | Supports both RAG-based (fast) and LLM-based (deep reasoning) retrieval methods [tests/test_inmemory.py:53-71](). |

**Sources:** [README.md:88-92](), [tests/test_inmemory.py:53-71]()

---

## System Architecture Overview

### High-Level Component Interaction

This diagram bridges the Natural Language concepts (User, Agent) with specific Code Entities (MemoryService, LLMClient, Repositories).

**Diagram 1: System Component Map**
```mermaid
graph TB
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        USER["User Interaction"]
        INTENT["User Intent & Goals"]
    end
    
    subgraph "Code_Entity_Space" ["Code Entity Space"]
        MS["MemoryService<br/>(memu.app.MemoryService)"]
        
        subgraph "Logic_Pipelines" ["Logic Pipelines"]
            MEMO_WF["memorize workflow"]
            RETR_WF["retrieve workflow"]
        end
        
        subgraph "LLM_Infra" ["LLM Infrastructure"]
            LLM_WRAPPER["LLMClientWrapper"]
            BACKEND["LLM Backends<br/>(OpenAI, Grok, OpenRouter)"]
        end
        
        subgraph "Storage_Layer" ["Storage Layer"]
            REPO["Repository Interfaces"]
            DB["Database Backend<br/>(PostgreSQL, SQLite, InMemory)"]
        end
    end
    
    USER --> MS
    MS --> MEMO_WF
    MS --> RETR_WF
    
    MEMO_WF --> LLM_WRAPPER
    RETR_WF --> LLM_WRAPPER
    LLM_WRAPPER --> BACKEND
    
    MEMO_WF --> REPO
    RETR_WF --> REPO
    REPO --> DB
    
    INTENT -. captured_by .-> MS
```

**MemoryService Orchestration:** The `MemoryService` class acts as the central orchestrator [tests/test_inmemory.py:17-36](). It manages the ingestion of data via `memorize()` and the retrieval of context via `retrieve()` [tests/test_inmemory.py:40-56]().

**LLM Client Abstraction:** All LLM calls are routed through an abstraction layer that supports multiple providers, including OpenAI, Grok (xAI), and OpenRouter [CHANGELOG.md:67-68]().

**Storage Flexibility:** memU supports multiple database providers defined in `DatabaseConfig`, allowing developers to switch between `inmemory`, `sqlite`, and `postgres` based on environment needs [tests/test_inmemory.py:32-34]().

**Sources:** [tests/test_inmemory.py:17-56](), [CHANGELOG.md:67-68](), [pyproject.toml:70-72]()

---

## Proactive Memory Lifecycle

The proactive lifecycle describes how memU continuously evolves memory in the background while the main agent interacts with the user.

**Diagram 2: Proactive Memory Lifecycle**
```mermaid
sequenceDiagram
    participant User
    participant Agent as "Main Agent"
    participant MemU as "memU (MemoryService)"
    participant DB as "Storage (Postgres/SQLite)"
    
    User->>Agent: "User Input/Query"
    Agent->>MemU: "monitor() / memorize()"
    
    rect rgb(240, 240, 240)
        Note over MemU: "1. MONITOR & EXTRACT"
        MemU->>MemU: "Extract facts, skills, preferences"
        MemU->>DB: "Store MemoryItems"
    end
    
    rect rgb(240, 240, 240)
        Note over MemU: "2. PREDICT INTENT"
        MemU->>MemU: "Analyze conversation flow"
        MemU->>MemU: "Anticipate next steps"
    end
    
    rect rgb(240, 240, 240)
        Note over MemU: "3. PROACTIVE TASKS"
        MemU->>DB: "Pre-fetch relevant context"
        MemU->>Agent: "Inject proactive suggestions"
    end
    
    Agent->>User: "Response with memory context"
```

**Phase 1 - Monitor & Memorize:** The system continuously captures interactions. Even without a direct command, `memorize()` extracts insights from resources like conversation logs [README.md:25-25]().

**Phase 2 - Predict Intent:** By analyzing the flow, memU anticipates upcoming needs [README.md:135-139]().

**Phase 3 - Run Proactive Tasks:** The system pre-fetches context or updates autonomous lists (like a todo list) to assist the user proactively [README.md:141-145]().

**Sources:** [README.md:108-147](), [tests/test_inmemory.py:40-42]()

---

## Three-Layer Memory Architecture

memU organizes data into a hierarchical structure to balance speed and reasoning depth.

| Layer | Code Entity | Description |
|-------|-------------|-------------|
| **Resources** | `Resource` | Original data sources (conversations, documents, media) [README.md:52-52](). |
| **Items** | `MemoryItem` | Extracted discrete facts, preferences, or skills [README.md:50-50](). |
| **Categories** | `MemoryCategory` | Auto-organized topics that group related items [README.md:49-49](). |

**Salience-Aware Ranking:** Memory items are not just stored; they are ranked by salience, which considers reinforcement tracking (how often a fact is mentioned) and recency [CHANGELOG.md:37-37]().

**Sources:** [README.md:43-58](), [CHANGELOG.md:37-37]()

---

## Quick Start Reference

### Installation
memU requires **Python 3.13+** [pyproject.toml:10-10]().

```bash
pip install memu-py
```

### Basic Initialization
```python
from memu.app import MemoryService

service = MemoryService(
    llm_profiles={"default": {"api_key": "your-key"}},
    database_config={"metadata_store": {"provider": "inmemory"}},
    retrieve_config={"method": "rag"}
)
```

### Core Operations
1. **Memorize**: Extract memory from a file or conversation [tests/test_inmemory.py:40-40]().
2. **Retrieve**: Search for context using RAG or LLM reasoning [tests/test_inmemory.py:56-71]().

**Sources:** [pyproject.toml:1-31](), [tests/test_inmemory.py:17-71]()

---

## Next Steps

- **[Core Concepts](#2)**: Deep dive into the three-layer architecture and proactive lifecycle.
- **[Getting Started](#3)**: Detailed installation and configuration guides.
- **[Python SDK Reference](#4)**: Full documentation for the `MemoryService` API.
- **[Advanced Topics](#7)**: Information on embedding, vector search, and custom pipelines.

---

