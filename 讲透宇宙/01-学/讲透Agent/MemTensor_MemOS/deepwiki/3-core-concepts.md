<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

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



This document explains the fundamental concepts and building blocks of MemOS. Understanding these concepts is essential for working with the system, whether you are using it as an end-user, integrating it into an application, or extending its functionality.

This page covers the conceptual framework and high-level architecture. For specific implementation details:
- [Memory Types and Taxonomy](#3.1) — Document memory type hierarchy: WorkingMemory, LongTermMemory, UserMemory, ToolMemory, SkillMemory, PreferenceMemory, etc.
- [Memory Cubes](#3.2) — Explain GeneralMemCube architecture, composition, isolation, and multi-cube access patterns.
- [MOS Architecture](#3.3) — Describe MOS, MOSCore, and MOSProduct classes, their relationships, and the orchestration layer.
- [Multi-Tenancy and User Management](#3.4) — Explain user isolation, cube access control, UserManager, and LRU instance caching.

---

## Memory as a First-Class Concept

MemOS treats memory as a first-class abstraction, similar to how an operating system treats files and processes [README.md:41-43](). The system provides multiple memory types, each optimized for different use cases and access patterns. All memories are strongly typed, versioned, and managed through a unified interface.

### Memory Type Hierarchy

```mermaid
graph TB
    BaseMemory["BaseMemory<br/>(Abstract Base)"]
    
    subgraph "Textual Memories"
        TextMem["TextualMemory<br/>(BaseTextMemory)"]
        TreeText["TreeTextMemory<br/>(tree_text_memory/)"]
        PrefText["PreferenceTextMemory<br/>(prefer_text_memory/)"]
    end
    
    subgraph "Activation Memories"
        ActMem["ActivationMemory<br/>(KV Cache)"]
        KVCache["ActivationMemoryItem<br/>(activation/item.py)"]
    end
    
    subgraph "Parametric Memories"
        ParaMem["ParametricMemory<br/>(LoRA Adapters)"]
        LoRAMem["ParametricMemoryItem<br/>(parametric/item.py)"]
    end
    
    BaseMemory --> TextMem
    BaseMemory --> ActMem
    BaseMemory --> ParaMem
    
    TextMem --> TreeText
    TextMem --> PrefText
    
    ActMem --> KVCache
    ParaMem --> LoRAMem
    
    classDef abstract fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef concrete fill:#fff,stroke:#333,stroke-width:1px
    
    class BaseMemory,TextMem,ActMem,ParaMem abstract
    class TreeText,PrefText,KVCache,LoRAMem concrete
```
**Sources:** [src/memos/memories/textual/item.py:94-161](), [src/memos/memories/textual/item.py:27-29](), [src/memos/mem_os/core.py:27-29]()

---

## Memory Types

MemOS provides several primary memory types, each serving distinct purposes in the memory lifecycle. For details, see [Memory Types and Taxonomy](#3.1).

### Textual Memory
Stores explicit, human-readable knowledge. Memories are captured in `TextualMemoryItem` objects, which include comprehensive metadata like `user_id`, `session_id`, and `source` [src/memos/memories/textual/item.py:94-152](). It supports tracking memory provenance via `SourceMessage` [src/memos/memories/textual/item.py:16-46]().

### Preference Memory
A specialized textual memory for user inclinations. It is implemented in the `prefer_text_memory` module and is often extracted from conversation history to capture user-specific nuances [src/memos/mem_os/core.py:23](), [pyproject.toml:100-104]().

### Memory Evolution and Archiving
Memories in MemOS are not static. When a memory is updated due to conflict or duplication, the previous version is preserved in an `ArchivedTextualMemory` object within the node's history [src/memos/memories/textual/item.py:49-92](). The system supports feedback-driven retrieval and refinement over time [README.md:51]().

---

## Memory Cubes

A **MemCube** is an isolated container that groups related memories together. It is the unit of storage and portability in MemOS. For details, see [Memory Cubes](#3.2).

### GeneralMemCube Architecture
The `GeneralMemCube` acts as a composite object managing different memory instances [src/memos/mem_cube/general.py](). It provides isolation between users and topics and is configured via `GeneralMemCubeConfig` [src/memos/__init__.py:3-6]().

```mermaid
graph TB
    subgraph "GeneralMemCube [GeneralMemCube]"
        CubeConfig["GeneralMemCubeConfig<br/>(configs/mem_cube.py)"]
        
        TextMem["text_mem: BaseTextMemory"]
        ActMem["act_mem: ActivationMemory"]
        ParaMem["para_mem: ParametricMemory"]
    end
    
    CubeConfig --> TextMem
    CubeConfig --> ActMem
    CubeConfig --> ParaMem
```
**Sources:** [src/memos/mem_cube/general.py](), [src/memos/__init__.py:3-6](), [src/memos/mem_os/main.py:13]()

---

## MOS: Memory Operating System

The **Memory Operating System (MOS)** is the central orchestration layer that unifies memory storage, retrieval, and management [README.md:41-43](). For details, see [MOS Architecture](#3.3).

### Class Hierarchy and Roles
- **MOSCore**: The base engine managing multiple `MemCube` objects and their operations [src/memos/mem_os/core.py:38-43]().
- **MOS**: Inherits from `MOSCore`, providing high-level features like Chain-of-Thought (CoT) enhancement and automatic configuration [src/memos/mem_os/main.py:24-30]().
- **GeneralScheduler**: Manages asynchronous ingestion of memories via task labels like `ADD_TASK_LABEL` and `MEM_READ_TASK_LABEL` [src/memos/mem_os/core.py:16-25](), [pyproject.toml:80-84]().

```mermaid
graph TD
    subgraph "Orchestration Layer"
        MOSCore["MOSCore [memos.mem_os.core.MOSCore]"]
        MOS["MOS [memos.mem_os.main.MOS]"]
    end

    subgraph "Components"
        Scheduler["GeneralScheduler [memos.mem_scheduler.general_scheduler.GeneralScheduler]"]
        Cube["GeneralMemCube [memos.mem_cube.general.GeneralMemCube]"]
        Reader["MemReader [memos.mem_reader.factory.MemReaderFactory]"]
    end

    MOS -- "Inherits" --> MOSCore
    MOSCore --> Scheduler
    MOSCore --> Cube
    MOSCore --> Reader
```
**Sources:** [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-48](), [src/memos/__init__.py:7-9]()

---

## Multi-Tenancy and User Management

MemOS is designed for multi-user environments where users and their knowledge bases are isolated. For details, see [Multi-Tenancy and User Management](#3.4).

### User Isolation and Sharing
MemOS supports multi-agent memory sharing and management via `user_id` and `session_id` [src/memos/mem_os/core.py:46-48](). The `UserManager` class handles user validation and access control for cubes [src/memos/mem_os/core.py:59-68](), [tests/mem_os/test_memos_core.py:71-90]().

### Memory Consolidation (Dream System)
The system includes a consolidation mechanism referred to as the "Dream" system, which handles long-term memory maintenance and optimization. It is registered as a plugin `CommunityDreamPlugin` [pyproject.toml:66-67]().

### Search and Retrieval
The retrieval system supports multiple modes, including `fast` and `fine` paths [tests/memories/textual/test_tree_searcher.py:41-128](). The `Searcher` class coordinates between `task_goal_parser`, `graph_retriever`, and `reasoner` to provide context-aware results [tests/memories/textual/test_tree_searcher.py:17-24]().

**Sources:** [src/memos/mem_os/core.py:45-68](), [pyproject.toml:66-67](), [tests/memories/textual/test_tree_searcher.py:6-24]()

---

