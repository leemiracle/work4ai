<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/modules/ROOT/nav.adoc](docs/modules/ROOT/nav.adoc)
- [docs/modules/ROOT/pages/explanation/graph-architecture.adoc](docs/modules/ROOT/pages/explanation/graph-architecture.adoc)
- [docs/modules/ROOT/pages/explanation/memory-types.adoc](docs/modules/ROOT/pages/explanation/memory-types.adoc)
- [docs/modules/ROOT/pages/faq.adoc](docs/modules/ROOT/pages/faq.adoc)
- [docs/modules/ROOT/pages/getting-started.adoc](docs/modules/ROOT/pages/getting-started.adoc)
- [docs/modules/ROOT/pages/how-to/index.adoc](docs/modules/ROOT/pages/how-to/index.adoc)
- [docs/modules/ROOT/pages/index.adoc](docs/modules/ROOT/pages/index.adoc)
- [docs/modules/ROOT/pages/reference/configuration.adoc](docs/modules/ROOT/pages/reference/configuration.adoc)
- [docs/modules/ROOT/pages/reference/schemas.adoc](docs/modules/ROOT/pages/reference/schemas.adoc)
- [docs/modules/ROOT/pages/tutorials/conversation-memory.adoc](docs/modules/ROOT/pages/tutorials/conversation-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc](docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/index.adoc](docs/modules/ROOT/pages/tutorials/index.adoc)
- [docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc](docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/google_cloud_integration/mcp_server_demo.py](examples/google_cloud_integration/mcp_server_demo.py)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)
- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [src/neo4j_agent_memory/config/settings.py](src/neo4j_agent_memory/config/settings.py)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)
- [src/neo4j_agent_memory/mcp/__init__.py](src/neo4j_agent_memory/mcp/__init__.py)
- [src/neo4j_agent_memory/mcp/server.py](src/neo4j_agent_memory/mcp/server.py)
- [tests/examples/test_google_cloud_integration.py](tests/examples/test_google_cloud_integration.py)
- [tests/unit/mcp/test_mcp_server.py](tests/unit/mcp/test_mcp_server.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for the core terminology, architectural concepts, and domain-specific jargon used within the `neo4j-agent-memory` codebase.

## Core Concepts

### Memory Types
The library implements a three-layer memory architecture to mimic human-like recall for AI agents [src/neo4j_agent_memory/__init__.py:7-9]().

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Short-Term Memory** | Handles conversation history, message ordering, and session-specific context [src/neo4j_agent_memory/memory/short_term.py:187-188](). | `ShortTermMemory` |
| **Long-Term Memory** | A persistent knowledge graph containing entities, facts, and user preferences [src/neo4j_agent_memory/memory/long_term.py:166-167](). | `LongTermMemory` |
| **Reasoning Memory** | Stores reasoning traces and tool usage patterns to help agents learn from past decisions [src/neo4j_agent_memory/memory/reasoning.py:172-173](). | `ReasoningMemory` |

### POLE+O Model
The conceptual data model for Long-Term Memory, defining the primary entity categories [CLAUDE.md:15-22]().

*   **P**erson: Individuals, aliases, or personas.
*   **O**bject: Physical or digital items (e.g., vehicles, documents).
*   **L**ocation: Geographic areas or specific addresses.
*   **E**vent: Incidents, meetings, or transactions.
*   **O**rganization: Companies, agencies, or non-profits.

**Sources:** [CLAUDE.md:15-22](), [src/neo4j_agent_memory/config/settings.py:59-59]()

---

## Technical Terms & Abbreviations

### Extraction Pipeline
A multi-stage process that identifies entities and relationships from unstructured text [src/neo4j_agent_memory/config/settings.py:182-182]().

*   **GLiNER**: Generalist Model for Information Extraction. Used for zero-shot Named Entity Recognition (NER) [src/neo4j_agent_memory/config/settings.py:41-41]().
*   **spaCy**: A library for advanced Natural Language Processing used for fast, rule-based NER [src/neo4j_agent_memory/config/settings.py:42-42]().
*   **LLM Extractor**: Uses Large Language Models (e.g., GPT-4o) to extract complex entities and relationships with high accuracy [src/neo4j_agent_memory/config/settings.py:40-40]().

### Entity Resolution
The process of determining if two extracted entities refer to the same real-world object to prevent graph duplication [src/neo4j_agent_memory/config/settings.py:64-71]().

*   **Composite Strategy**: A chained approach using exact matching, fuzzy string matching (via RapidFuzz), and semantic embedding similarity [src/neo4j_agent_memory/config/settings.py:70-70](), [tests/unit/test_config.py:107-110]().
*   **SAME_AS**: A relationship type used to link resolved entities before they are merged [src/neo4j_agent_memory/__init__.py:94-94]().

### MCP (Model Context Protocol)
An open standard that enables AI models to interact with external data sources and tools [src/neo4j_agent_memory/mcp/server.py:149-150]().
*   **Tool Profiles**: Sets of capabilities (e.g., `core` vs `extended`) exposed to the LLM [examples/lennys-memory/README.md:121-121]().

**Sources:** [src/neo4j_agent_memory/config/settings.py:40-71](), [src/neo4j_agent_memory/mcp/server.py:149-150](), [tests/unit/test_config.py:107-110]()

---

## Code Entity Space Mapping

The following diagrams map conceptual requirements to specific implementation classes and file locations.

### Memory System Architecture
This diagram bridges the conceptual "Memory Layers" to the `MemoryClient` implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'What did we talk about?'"] --> STM_C["Conversation History"]
        B["'Who is John Doe?'"] --> LTM_C["Knowledge Graph"]
        C["'How did you solve this?'"] --> RM_C["Reasoning Trace"]
    end

    subgraph "Code Entity Space (src/neo4j_agent_memory/)"
        MC["MemoryClient"] -- "manages" --> ST["ShortTermMemory"]
        MC -- "manages" --> LT["LongTermMemory"]
        MC -- "manages" --> RM["ReasoningMemory"]

        ST -- "stores" --> MSG["Message Class"]
        LT -- "stores" --> ENT["Entity Class"]
        RM -- "stores" --> RT["ReasoningTrace Class"]
    end

    STM_C -.-> ST
    LTM_C -.-> LT
    RM_C -.-> RM
```
**Sources:** [src/neo4j_agent_memory/__init__.py:192-235](), [src/neo4j_agent_memory/core/memory.py:79-80]()

### Entity Extraction Flow
This diagram maps the extraction pipeline from raw text to the configuration and extractor classes.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TEXT["Raw Transcript Text"]
    end

    subgraph "Code Entity Space (src/neo4j_agent_memory/extraction/)"
        EC["ExtractionConfig"] --> PIPE["PipelineExtractor"]
        PIPE --> SPACY["SpacyExtractor"]
        PIPE --> GLINER["GlinerExtractor"]
        PIPE --> LLM["LLMEntityExtractor"]
        
        PIPE -- "outputs" --> EX_ENT["ExtractedEntity"]
    end

    TEXT --> PIPE
```
**Sources:** [src/neo4j_agent_memory/config/settings.py:175-185](), [CLAUDE.md:79-86]()

---

## Database Schema Terms

| Term | Description | Cypher Label/Type |
| :--- | :--- | :--- |
| **Conversation** | The root node for a chat session [src/neo4j_agent_memory/graph/queries.py:30-31](). | `:Conversation` |
| **Message** | An individual turn in a conversation [src/neo4j_agent_memory/graph/queries.py:64-64](). | `:Message` |
| **Entity** | A POLE+O object extracted from text [src/neo4j_agent_memory/graph/queries.py:217-217](). | `:Entity` |
| **Preference** | A learned user likes/dislikes [src/neo4j_agent_memory/memory/long_term.py:167-167](). | `:Preference` |
| **Next Message** | Temporal link between messages [src/neo4j_agent_memory/graph/queries.py:74-74](). | `NEXT_MESSAGE` |
| **Mentions** | Link from a Message to an Entity [src/neo4j_agent_memory/graph/queries.py:168-168](). | `MENTIONS` |
| **Touched** | Link from a ReasoningStep to an Entity it accessed [docs/product-improvements.adoc:95-98](). | `TOUCHED` |

**Sources:** [src/neo4j_agent_memory/graph/queries.py:30-217](), [docs/product-improvements.adoc:95-98]()