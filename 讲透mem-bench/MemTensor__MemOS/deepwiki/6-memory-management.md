<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 6 Memory Management · fetched 2026-11-18 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/configs/mem_reader.py](src/memos/configs/mem_reader.py)
- [src/memos/mem_reader/factory.py](src/memos/mem_reader/factory.py)
- [src/memos/mem_reader/multi_modal_struct.py](src/memos/mem_reader/multi_modal_struct.py)
- [src/memos/mem_reader/read_multi_modal/__init__.py](src/memos/mem_reader/read_multi_modal/__init__.py)
- [src/memos/mem_reader/read_multi_modal/base.py](src/memos/mem_reader/read_multi_modal/base.py)
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py](src/memos/mem_reader/read_multi_modal/file_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/utils.py](src/memos/mem_reader/read_multi_modal/utils.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



This document provides a comprehensive guide to memory operations in MemOS, covering the complete lifecycle from extraction and multi-modal processing to storage, quality control, and retrieval. Memory management in MemOS is centered around the **Memory Operating System (MOS)** metaphor, where different memory types are managed as system resources to augment AI agent interactions.

For detailed information on specific components, see the child pages:
- [Memory Extraction and Reading](#6.1) — Explain `MemReader` architecture, fast vs fine modes, multi-modal parsing, and LLM integration.
- [Multi-Modal Content Processing](#6.2) — Detail handling of text, files, images, and documents including chunking and specialized parsers.
- [Memory Search and Retrieval](#6.3) — Document search modes, hybrid retrieval strategies, graph/vector/BM25/fulltext search, and reranking.
- [Memory Quality and Deduplication](#6.4) — Explain MMR deduplication, hallucination filtering, memory rewriting, and merge strategies.
- [Tree Text Memory](#6.5) — Detail `TreeTextMemory` implementation, graph structure, memory types, and searcher integration.

---

## Memory Lifecycle and Component Architecture

Memory in MemOS follows a pipeline where raw input (conversations, files, images) is transformed into structured `TextualMemoryItem` objects, stored in a graph-based hierarchy, and maintained through background reorganization. The `MemReaderFactory` provides the entry point for creating specialized readers like `MultiModalStructMemReader` [src/memos/mem_reader/factory.py:16-23]().

### System-to-Code Mapping: Processing Pipeline

The following diagram bridges the high-level memory pipeline with the specific classes and files responsible for each stage.

```mermaid
graph TD
    subgraph "Input Layer"
        Raw["Raw Input<br/>(Messages/Files)"]
    end

    subgraph "Extraction & Processing [src/memos/mem_reader/]"
        Factory["MemReaderFactory<br/>[factory.py:16]"]
        SimpleReader["SimpleStructMemReader<br/>[simple_struct.py:167]"]
        MultiModal["MultiModalStructMemReader<br/>[multi_modal_struct.py:34]"]
        Prompt["MemReaderPrompts<br/>[mem_reader_prompts.py:1]"]
    end

    subgraph "Parsing & Chunking [src/memos/mem_reader/read_multi_modal/]"
        MMParser["MultiModalParser<br/>[multi_modal_struct.py:82]"]
        FileParser["FileContentParser<br/>[file_content_parser.py:50]"]
        Chunker["ChunkerFactory<br/>[simple_struct.py:203]"]
    end

    subgraph "Data Entities [src/memos/memories/textual/]"
        Item["TextualMemoryItem<br/>[simple_struct.py:144]"]
        Metadata["TreeNodeMetadata<br/>[simple_struct.py:146]"]
    end

    Raw --> Factory
    Factory --> SimpleReader
    Factory --> MultiModal
    MultiModal --> MMParser
    MMParser --> FileParser
    SimpleReader --> Prompt
    SimpleReader --> Chunker
    SimpleReader --> Item
    Item --> Metadata

    classDef codeNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Factory,SimpleReader,MultiModal,Prompt,MMParser,FileParser,Chunker,Item,Metadata codeNode
```

**Sources:**
- [src/memos/mem_reader/factory.py:16-23]()
- [src/memos/mem_reader/simple_struct.py:167-207]()
- [src/memos/mem_reader/multi_modal_struct.py:34-89]()
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-98]()

---

## Memory Types and Scopes

MemOS categorizes textual memory into primary scopes defined by their persistence and purpose. The extraction process uses specific prompts to categorize memories into `LongTermMemory` or `UserMemory` [src/memos/templates/mem_reader_prompts.py:29-30]().

| Scope | Purpose | Extraction Strategy |
| :--- | :--- | :--- |
| **LongTermMemory** | Persistent facts and shared experiences. | Extracted from both user and assistant (if acknowledged) [src/memos/templates/mem_reader_prompts.py:58-61](). |
| **UserMemory** | Profiles, preferences, and habits. | Focused on user's decisions, plans, and reactions [src/memos/templates/mem_reader_prompts.py:64-67](). |
| **SkillMemory** | Agentic capabilities and patterns. | Processed via specialized logic [src/memos/mem_scheduler/schemas/task_schemas.py:35](). |
| **PreferenceMemory** | User-specific style and interaction preferences. | Handled via `process_preference_fine` [src/memos/mem_reader/multi_modal_struct.py:14](). |

**Sources:**
- [src/memos/templates/mem_reader_prompts.py:1-111]()
- [src/memos/mem_scheduler/schemas/task_schemas.py:31-41]()
- [src/memos/mem_reader/multi_modal_struct.py:14-15]()

---

## Core Memory Operations

### 1. Memory Extraction and Reading
The `MemReader` component, specifically `SimpleStructMemReader`, transforms raw conversation data into `TextualMemoryItem` objects [src/memos/mem_reader/simple_struct.py:167](). It utilizes `SIMPLE_STRUCT_MEM_READER_PROMPT` to ensure third-person perspective, temporal resolution, and pronoun disambiguation [src/memos/templates/mem_reader_prompts.py:1-15](). The `MultiModalStructMemReader` extends this to handle complex message types [src/memos/mem_reader/multi_modal_struct.py:34]().
For details, see [Memory Extraction and Reading](#6.1).

**Sources:**
- [src/memos/mem_reader/simple_struct.py:167-207]()
- [src/memos/mem_reader/multi_modal_struct.py:34-62]()
- [src/memos/templates/mem_reader_prompts.py:1-111]()

### 2. Multi-Modal Content Processing
Processing involves parsing files and images using specialized components. `FileContentParser` handles various extensions including PDF, DOCX, and Markdown [src/memos/mem_reader/read_multi_modal/utils.py:42-45](). It can download content from URLs or process local paths, utilizing dedicated vision LLMs for images [src/memos/mem_reader/read_multi_modal/file_content_parser.py:100-135]().
For details, see [Multi-Modal Content Processing](#6.2).

**Sources:**
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-98]()
- [src/memos/mem_reader/read_multi_modal/utils.py:42-45]()
- [src/memos/mem_reader/multi_modal_struct.py:67-89]()

### 3. Memory Search and Retrieval
The system manages tasks like `QUERY_TASK_LABEL` and `MEM_UPDATE_TASK_LABEL` through a scheduler [src/memos/mem_scheduler/schemas/task_schemas.py:31-37](). Retrieval is triggered during chat turns to find relevant historical context, often delegating to specialized handlers [examples/mem_scheduler/memos_w_scheduler.py:93-101]().
For details, see [Memory Search and Retrieval](#6.3).

**Sources:**
- [src/memos/mem_scheduler/schemas/task_schemas.py:31-41]()
- [examples/mem_scheduler/memos_w_scheduler.py:168-173]()

### 4. Memory Quality and Deduplication
Memory quality is maintained through LLM-based filtering and rewriting. The `MultiModalStructMemReader` includes logic for splitting large memory items that exceed token limits into smaller, manageable chunks [src/memos/mem_reader/multi_modal_struct.py:115-144](). It also supports merging related memories using specialized prompts [src/memos/mem_reader/multi_modal_struct.py:21]().
For details, see [Memory Quality and Deduplication](#6.4).

**Sources:**
- [src/memos/mem_reader/multi_modal_struct.py:115-144]()
- [src/memos/mem_reader/multi_modal_struct.py:21]()
- [src/memos/mem_reader/simple_struct.py:27-33]()

### 5. Tree Text Memory
The memory is structured hierarchically to allow for efficient retrieval and reasoning. The `SimpleStructMemReader` creates `TextualMemoryItem` nodes with metadata like `tags`, `key`, and `embedding` [src/memos/mem_reader/simple_struct.py:144-161](). These nodes are designed to be compatible with a graph structure where relationships can be inferred.
For details, see [Tree Text Memory](#6.5).

**Sources:**
- [src/memos/mem_reader/simple_struct.py:144-161]()
- [src/memos/mem_reader/read_multi_modal/base.py:185-202]()

---

## Memory Management Data Flow

The following diagram illustrates the flow from a raw message to a stored memory item, showing the interaction between the reader, parser, and scheduler.

```mermaid
sequenceDiagram
    participant C as Client/SDK [examples/mem_scheduler/memos_w_scheduler.py]
    participant S as OptimizedScheduler [src/memos/mem_scheduler/optimized_scheduler.py]
    participant R as MultiModalReader [src/memos/mem_reader/multi_modal_struct.py]
    participant P as MultiModalParser [src/memos/mem_reader/read_multi_modal/file_content_parser.py]
    participant L as LLM/Embedder [src/memos/llms/factory.py]

    C->>S: submit_messages(messages, label="add")
    S->>R: process_chat_data(messages)
    R->>P: parse_message(message)
    P->>L: generate(prompt) / embed(text)
    L-->>P: structured_json / vector
    P-->>R: list[TextualMemoryItem]
    R->>R: _split_large_memory_item()
    R-->>S: final_memory_items
    S->>C: TaskStatus: completed
```

**Sources:**
- [examples/mem_scheduler/memos_w_scheduler.py:93-101]()
- [src/memos/mem_reader/multi_modal_struct.py:34-89]()
- [src/memos/mem_reader/multi_modal_struct.py:115-144]()
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-98]()

---

