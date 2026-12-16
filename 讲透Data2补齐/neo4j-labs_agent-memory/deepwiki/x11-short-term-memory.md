<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Short-Term Memory · fetched 2026-11-22 -->

# Short-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/reference/api/short-term.adoc](docs/modules/ROOT/pages/reference/api/short-term.adoc)
- [examples/full-stack-chat-agent/backend/src/api/routes/chat.py](examples/full-stack-chat-agent/backend/src/api/routes/chat.py)
- [src/neo4j_agent_memory/graph/schema.py](src/neo4j_agent_memory/graph/schema.py)
- [src/neo4j_agent_memory/integrations/strands/tools.py](src/neo4j_agent_memory/integrations/strands/tools.py)
- [src/neo4j_agent_memory/llm/adapters/sentence_transformers.py](src/neo4j_agent_memory/llm/adapters/sentence_transformers.py)
- [src/neo4j_agent_memory/llm/factory.py](src/neo4j_agent_memory/llm/factory.py)
- [src/neo4j_agent_memory/memory/short_term.py](src/neo4j_agent_memory/memory/short_term.py)
- [tests/integration/test_short_term_memory.py](tests/integration/test_short_term_memory.py)
- [tests/unit/integrations/test_strands.py](tests/unit/integrations/test_strands.py)
- [tests/unit/llm/test_foundations.py](tests/unit/llm/test_foundations.py)
- [tests/unit/test_index_validate.py](tests/unit/test_index_validate.py)

</details>



**Purpose**: This document covers the Short-Term Memory subsystem, which manages conversation history and message storage in Neo4j Agent Memory. Short-term memory provides thread-based organization of messages, sequential linking, semantic search via embeddings, and session management.

**Scope**: This page focuses on conversation and message management. For knowledge graph storage (entities, preferences, facts), see [Long-Term Memory](#3.1.2). For reasoning traces and tool usage patterns, see [Reasoning Memory](#3.1.3). For the unified client interface that orchestrates all memory types, see [MemoryClient Interface](#3.2).

---

## Overview

Short-term memory implements ephemeral conversational context storage, inspired by working memory in human cognition. Messages are organized into conversations identified by `session_id`, with automatic sequential linking via `NEXT_MESSAGE` relationships to preserve temporal ordering. Each message can be enriched with vector embeddings for semantic search and linked to extracted entities for knowledge graph construction.

**Key capabilities:**
- **Session-based conversations**: Group messages by `session_id` for multi-turn dialogue [src/neo4j_agent_memory/memory/short_term.py:259-268]().
- **Sequential message linking**: `NEXT_MESSAGE` chain preserves ordering without relying solely on timestamps [src/neo4j_agent_memory/memory/short_term.py:741-762]().
- **Semantic search**: Vector similarity search across message content using managed indexes [src/neo4j_agent_memory/memory/short_term.py:623-698]().
- **Entity extraction**: Optional extraction and linking to long-term memory entities via `MENTIONS` relationships [src/neo4j_agent_memory/memory/short_term.py:848-963]().
- **Batch operations**: Optimized bulk loading for transcript/document ingestion [src/neo4j_agent_memory/memory/short_term.py:285-422]().
- **Conversation Summarization**: LLM-backed summarization to compress history [src/neo4j_agent_memory/memory/short_term.py:17-62]().

Sources: [src/neo4j_agent_memory/memory/short_term.py:1-16](), [src/neo4j_agent_memory/memory/short_term.py:259-278]()

---

## Data Models

### Message

The `Message` class represents a single message in a conversation thread. It is a Pydantic model used for both data transfer and internal logic.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique message identifier [src/neo4j_agent_memory/memory/short_term.py:202]() |
| `role` | `MessageRole` | Message role (user, assistant, system, tool) [src/neo4j_agent_memory/memory/short_term.py:204]() |
| `content` | `str` | Message text content [src/neo4j_agent_memory/memory/short_term.py:205]() |
| `embedding` | `list[float] \| None` | Vector embedding for semantic search [src/neo4j_agent_memory/memory/short_term.py:208]() |
| `metadata` | `dict[str, Any]` | Custom metadata (speaker, turn_index, etc.) [src/neo4j_agent_memory/memory/short_term.py:207]() |
| `created_at` | `datetime` | Message creation timestamp [src/neo4j_agent_memory/memory/short_term.py:206]() |

Sources: [src/neo4j_agent_memory/memory/short_term.py:201-209]()

### MessageRole

Enumeration of valid message roles:

```python
class MessageRole(str, Enum):
    USER = "user"          # User input
    ASSISTANT = "assistant" # Agent/LLM response
    SYSTEM = "system"       # System instructions
    TOOL = "tool"          # Tool execution results
```

Sources: [src/neo4j_agent_memory/memory/short_term.py:193-199]()

---

## Neo4j Graph Structure

### Graph Schema

The short-term memory layer relies on specific node labels and relationship types to maintain conversation integrity.

```mermaid
graph TB
    subgraph "Short-Term Memory Nodes"
        Conv["(Conversation)<br/>{id, session_id, title}"]
        Msg1["(Message)<br/>{id, role, content, embedding}"]
        Msg2["(Message)<br/>{id, role, content, embedding}"]
        Msg3["(Message)<br/>{id, role, content, embedding}"]
    end
    
    subgraph "Long-Term Memory Nodes"
        Entity["(Entity)<br/>{id, name, type}"]
    end
    
    Conv -->|"HAS_MESSAGE"| Msg1
    Conv -->|"HAS_MESSAGE"| Msg2
    Conv -->|"HAS_MESSAGE"| Msg3
    Conv -.->|"FIRST_MESSAGE"| Msg1
    Msg1 -->|"NEXT_MESSAGE"| Msg2
    Msg2 -->|"NEXT_MESSAGE"| Msg3
    Msg2 -.->|"MENTIONS"| Entity
```

**Relationship Types:**
- `HAS_MESSAGE`: Links a `Conversation` to all its constituent `Message` nodes [src/neo4j_agent_memory/graph/schema.py:86]().
- `FIRST_MESSAGE`: Points from `Conversation` to the chronologically first `Message` [docs/modules/ROOT/pages/reference/api/short-term.adoc:272]().
- `NEXT_MESSAGE`: Sequential chain linking `Message` nodes [src/neo4j_agent_memory/memory/short_term.py:741]().
- `MENTIONS`: Links `Message` nodes to `Entity` nodes in the Knowledge Graph [src/neo4j_agent_memory/memory/short_term.py:1031]().

Sources: [src/neo4j_agent_memory/graph/schema.py:84-112](), [docs/modules/ROOT/pages/reference/api/short-term.adoc:266-276]()

---

## Core Operations

### Adding Messages

#### Single Message: `add_message()`

```python
async def add_message(
    self,
    session_id: str,
    role: MessageRole | str,
    content: str,
    *,
    metadata: dict[str, Any] | None = None,
    extract_entities: bool = True,
    generate_embedding: bool = True,
    # ... other params
) -> Message:
```

This method creates a `Message` node, associates it with a `Conversation` (creating it if necessary), and handles optional enrichment like entity extraction and embedding generation [src/neo4j_agent_memory/memory/short_term.py:483-550]().

#### Batch Messages: `add_messages_batch()`

Optimized for high-throughput ingestion (e.g., loading historical transcripts).

```python
async def add_messages_batch(
    self,
    session_id: str,
    messages: list[dict[str, Any]],
    *,
    batch_size: int = 100,
    generate_embeddings: bool = True,
    extract_entities: bool = False,
) -> list[Message]:
```

This method groups messages into transactions and utilizes batch embedding generation if the provider supports it (e.g., `SentenceTransformersProvider` via `embed_batch`) [src/neo4j_agent_memory/memory/short_term.py:285-422](), [src/neo4j_agent_memory/llm/adapters/sentence_transformers.py:127-132]().

### Semantic Search

Semantic search is performed via `search_messages()`, which uses the Neo4j vector index `message_embedding_idx` [src/neo4j_agent_memory/graph/schema.py:136]().

```python
async def search_messages(
    self,
    query: str,
    *,
    session_id: str | None = None,
    limit: int = 10,
    threshold: float = 0.7,
    metadata_filters: dict[str, Any] | None = None,
) -> list[Message]:
```

The system supports MongoDB-style metadata filtering. Since metadata is stored as JSON strings in Neo4j, filters are converted into Cypher `CONTAINS` clauses or pre-parsed map comparisons depending on available Neo4j procedures [src/neo4j_agent_memory/memory/short_term.py:95-184]().

### Conversation Summarization

The `ShortTermMemory` class provides a `get_conversation_summary()` method that uses an LLM to condense history.

```python
def _llm_summarizer(
    provider: "LLMProvider",
    *,
    max_tokens: int = 500,
    temperature: float = 0.0,
) -> Callable[[str], Awaitable[str]]:
```

This internal helper constructs a summarization prompt and calls the `LLMProvider.complete()` method to generate a concise summary of the transcript [src/neo4j_agent_memory/memory/short_term.py:17-62]().

---

## Integration and Flow

### Message Storage Flow

This diagram bridges the Natural Language space (User Input) to the Code Entity space (Classes and Methods).

```mermaid
sequenceDiagram
    participant U as "User / Agent"
    participant MC as "MemoryClient"
    participant STM as "ShortTermMemory"
    participant EP as "EmbeddingProvider"
    participant NC as "Neo4jClient"

    U->>MC: add_message(session_id, role, content)
    MC->>STM: add_message(...)
    
    alt generate_embedding=True
        STM->>EP: embed_one(content)
        EP-->>STM: vector[float]
    end
    
    STM->>NC: execute_write(CREATE_MESSAGE_QUERY)
    Note over NC: Creates :Message node<br/>Links to :Conversation<br/>Sets NEXT_MESSAGE
    NC-->>STM: Result Record
    STM-->>MC: Message Object
    MC-->>U: Message Object
```

Sources: [src/neo4j_agent_memory/memory/short_term.py:483-550](), [src/neo4j_agent_memory/llm/factory.py:100-140]()

### Multi-Framework Tooling

Short-term memory capabilities are exposed to agents via various framework integrations, such as AWS Strands.

```mermaid
graph LR
    subgraph "Strands Integration Space"
        ST["strands.tool: search_context"]
        FC["_get_or_create_client"]
    end

    subgraph "Library Space"
        MC["MemoryClient"]
        STM["ShortTermMemory"]
        SM["search_messages"]
    end

    ST --> FC
    FC --> MC
    MC --> STM
    STM --> SM
```

In the Strands integration, `search_context` acts as a wrapper that invokes `client.short_term.search_messages()` to provide relevant conversational context to the agent [src/neo4j_agent_memory/integrations/strands/tools.py:157-203]().

---

## Performance Considerations

### Vector Index Validation
To prevent runtime failures during semantic search, the `SchemaManager` validates that existing Neo4j vector indexes match the dimensions of the configured `EmbeddingProvider` [src/neo4j_agent_memory/graph/schema.py:149-181]().

### Managed Indexes
| Index Name | Label | Property | Type |
|------------|-------|----------|------|
| `message_id` | `Message` | `id` | Constraint [src/neo4j_agent_memory/graph/schema.py:86]() |
| `message_timestamp_idx` | `Message` | `timestamp` | Range Index [src/neo4j_agent_memory/graph/schema.py:111]() |
| `message_embedding_idx` | `Message` | `embedding` | Vector Index [src/neo4j_agent_memory/graph/schema.py:136]() |

Sources: [src/neo4j_agent_memory/graph/schema.py:81-142](), [tests/unit/test_index_validate.py:80-95]()

---

