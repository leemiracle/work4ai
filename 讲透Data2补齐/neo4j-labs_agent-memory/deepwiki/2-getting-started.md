<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/modules/ROOT/nav.adoc](docs/modules/ROOT/nav.adoc)
- [docs/modules/ROOT/pages/faq.adoc](docs/modules/ROOT/pages/faq.adoc)
- [docs/modules/ROOT/pages/getting-started.adoc](docs/modules/ROOT/pages/getting-started.adoc)
- [docs/modules/ROOT/pages/how-to/index.adoc](docs/modules/ROOT/pages/how-to/index.adoc)
- [docs/modules/ROOT/pages/how-to/running-without-an-llm.adoc](docs/modules/ROOT/pages/how-to/running-without-an-llm.adoc)
- [docs/modules/ROOT/pages/reference/configuration.adoc](docs/modules/ROOT/pages/reference/configuration.adoc)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [examples/no_llm/README.md](examples/no_llm/README.md)
- [examples/no_llm/main.py](examples/no_llm/main.py)
- [src/neo4j_agent_memory/config/settings.py](src/neo4j_agent_memory/config/settings.py)
- [tests/examples/test_no_llm_example.py](tests/examples/test_no_llm_example.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)
- [tests/integration/test_memory_client_no_llm.py](tests/integration/test_memory_client_no_llm.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



**Purpose and Scope**: This page guides you through installing the `neo4j-agent-memory` library, configuring your environment, and running the Lenny's Memory demo application. It details the setup process for both the core library and the full-stack showcase.

---

## Prerequisites

Before installing, ensure you have the following:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| **Python** | 3.10+ | Core library runtime [docs/modules/ROOT/pages/getting-started.adoc:21]() |
| **Neo4j** | 5.20+ | Backend graph database [docs/modules/ROOT/pages/getting-started.adoc:22]() |
| **uv** | Latest | Fast Python package manager (recommended) [.github/workflows/ci.yml:15-16]() |
| **Node.js** | 18+ | Demo frontend only |
| **OpenAI API Key** | - | Embeddings and LLM extraction (optional but recommended) [docs/modules/ROOT/pages/getting-started.adoc:23]() |

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:17-23](), [.github/workflows/ci.yml:15-22]()

---

## Installation Options

### Option 1: Library Only (For Integration)

Install the core package using `pip` or `uv`. The library is modular; you can install only what you need using "extras".

```bash
# Basic installation
pip install neo4j-agent-memory

# With OpenAI embeddings and entity extraction
pip install neo4j-agent-memory[openai]

# Full extraction pipeline (spaCy + GLiNER)
pip install neo4j-agent-memory[extraction]
python -m spacy download en_core_web_sm

# AWS support (Bedrock + Strands)
pip install neo4j-agent-memory[aws,strands]
```

**Available Package Extras:**

| Extra | Purpose |
|-------|---------|
| `openai` | OpenAI embeddings and LLM extraction [docs/modules/ROOT/pages/getting-started.adoc:44-46]() |
| `spacy` | Local statistical NER extraction [docs/modules/ROOT/pages/getting-started.adoc:48-50]() |
| `gliner` | Zero-shot NER extraction [docs/modules/ROOT/pages/getting-started.adoc:52-54]() |
| `sentence-transformers` | Local embeddings [docs/modules/ROOT/pages/getting-started.adoc:60-62]() |
| `vertex-ai` | Google Cloud embeddings [docs/modules/ROOT/pages/getting-started.adoc:76-78]() |
| `bedrock` | Amazon Bedrock embeddings [docs/modules/ROOT/pages/getting-started.adoc:80-82]() |
| `all` | All features including local models [docs/modules/ROOT/pages/getting-started.adoc:92-94]() |

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:27-104]()

---

## Environment Configuration

### Library Configuration Space

The library uses `MemorySettings` (built on Pydantic `BaseSettings`) to manage configuration. It supports environment variables with the `NAM_` prefix.

**Configuration Diagram: From NL Space to Code Entities**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["Environment Variables / .env"]
        UserDict["Python Dictionary Config"]
    end

    subgraph "Code Entity Space: Configuration Models"
        Settings["MemorySettings [src/neo4j_agent_memory/config/settings.py]"]
        Neo4jCfg["Neo4jConfig [src/neo4j_agent_memory/config/settings.py]"]
        EmbedCfg["EmbeddingConfig [src/neo4j_agent_memory/config/settings.py]"]
        ExtractCfg["ExtractionConfig [src/neo4j_agent_memory/config/settings.py]"]
    end

    UserEnv -->|"NAM_NEO4J__*"| Neo4jCfg
    UserEnv -->|"NAM_EMBEDDING__*"| EmbedCfg
    UserDict -->|"MemorySettings.from_dict()"| Settings
    
    Neo4jCfg --> Settings
    EmbedCfg --> Settings
    ExtractCfg --> Settings
    
    Settings --> Client["MemoryClient [src/neo4j_agent_memory/client.py]"]
```
**Sources:** [src/neo4j_agent_memory/config/settings.py:9-10](), [src/neo4j_agent_memory/config/settings.py:161-166](), [docs/modules/ROOT/pages/reference/configuration.adoc:13-38]()

### Key Settings

| Variable | Code Equivalent | Default |
|----------|-----------------|---------|
| `NAM_NEO4J__URI` | `Neo4jConfig.uri` | `bolt://localhost:7687` [src/neo4j_agent_memory/config/settings.py:79]() |
| `NAM_EMBEDDING__PROVIDER` | `EmbeddingConfig.provider` | `openai` [src/neo4j_agent_memory/config/settings.py:116]() |
| `NAM_EXTRACTION__EXTRACTOR_TYPE` | `ExtractionConfig.extractor_type` | `pipeline` [tests/unit/test_config.py:80]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:74-110](), [tests/unit/test_config.py:24-32]()

---

## Starting Neo4j

The system requires Neo4j 5.x (5.11+ recommended for vector indexes).

**Using Docker:**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  -e NEO4J_PLUGINS='["apoc"]' \
  neo4j:5.26-community
```
**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:108-118](), [docs/modules/ROOT/pages/faq.adoc:57]()

---

## Running the Demo (Lenny's Memory)

The demo application consists of a FastAPI backend and a Next.js frontend, pre-loaded with podcast transcripts.

### Data Ingestion
Use the provided script to load transcripts into the knowledge graph. This script handles multi-stage extraction and resume logic.

```bash
# From examples/lennys-memory/
uv run python scripts/load_transcripts.py --limit 5
```
**Key Script Features:**
- **Concurrency**: Parallel processing of transcripts [examples/lennys-memory/scripts/load_transcripts.py:6]()
- **Extraction**: Supports `GLiNEREntityExtractor` for domain-specific NER [examples/lennys-memory/scripts/load_transcripts.py:61-64]()
- **Schema Management**: Uses `SchemaManager` to initialize indexes [examples/lennys-memory/scripts/load_transcripts.py:55]()

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:1-68]()

### Application Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend["Next.js Frontend"]
    participant Backend["FastAPI [src/api/routes/threads.py]"]
    participant Memory["MemoryClient [src/neo4j_agent_memory/client.py]"]
    participant Neo4j[("Neo4j DB")]

    User->>Frontend: Send Message
    Frontend->>Backend: POST /threads/{thread_id}
    Backend->>Memory: short_term.add_message()
    Memory->>Neo4j: Cypher: MERGE (m:Message)
    Note over Memory: Entity Extraction Pipeline
    Memory->>Neo4j: MERGE (e:Entity)
    Backend-->>Frontend: SSE Stream (Response + Tools)
```
**Sources:** [examples/lennys-memory/backend/src/api/routes/threads.py:102-159](), [docs/modules/ROOT/pages/getting-started.adoc:159-185]()

---

## Basic Usage in Code

To use the library in your own application, initialize the `MemoryClient` using an async context manager.

```python
import asyncio
from neo4j_agent_memory import MemoryClient, MemorySettings
from pydantic import SecretStr

async def main():
    settings = MemorySettings(
        neo4j={"uri": "bolt://localhost:7687", "password": SecretStr("password")}
    )

    async with MemoryClient(settings) as memory:
        # 1. Short-Term Memory
        await memory.short_term.add_message(
            session_id="session-1", role="user", content="I love pizza"
        )

        # 2. Long-Term Memory (Automatic extraction)
        entities = await memory.long_term.search_entities(query="food")
        
        # 3. Context Retrieval
        context = await memory.get_context(query="recommendations", session_id="session-1")
        print(context)

asyncio.run(main())
```

**Key API Classes:**
- `MemoryClient`: Orchestrates all memory types [src/neo4j_agent_memory/client.py]().
- `ShortTermMemory`: Manages `Message` nodes and `SESSION` relationships [docs/modules/ROOT/pages/getting-started.adoc:159]().
- `LongTermMemory`: Manages `Entity`, `Preference`, and `Fact` nodes [docs/modules/ROOT/pages/getting-started.adoc:187]().

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:130-249](), [examples/basic_usage.py:116-160]()

---

