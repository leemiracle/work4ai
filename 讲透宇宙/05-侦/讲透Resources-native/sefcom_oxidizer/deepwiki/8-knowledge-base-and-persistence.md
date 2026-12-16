<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 8 Knowledge Base and Persistence · fetched 2026-11-16 -->

# Knowledge Base and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/decompilation_cache.py](angr/analyses/decompiler/decompilation_cache.py)
- [angr/analyses/decompiler/structured_codegen/base.py](angr/analyses/decompiler/structured_codegen/base.py)
- [angr/analyses/decompiler/structured_codegen/dwarf_import.py](angr/analyses/decompiler/structured_codegen/dwarf_import.py)
- [angr/angrdb/models.py](angr/angrdb/models.py)
- [angr/angrdb/serializers/kb.py](angr/angrdb/serializers/kb.py)
- [angr/angrdb/serializers/structured_code.py](angr/angrdb/serializers/structured_code.py)
- [angr/knowledge_base.py](angr/knowledge_base.py)
- [angr/knowledge_plugins/__init__.py](angr/knowledge_plugins/__init__.py)
- [angr/knowledge_plugins/functions/__init__.py](angr/knowledge_plugins/functions/__init__.py)
- [angr/knowledge_plugins/structured_code.py](angr/knowledge_plugins/structured_code.py)
- [angr/knowledge_plugins/variables/__init__.py](angr/knowledge_plugins/variables/__init__.py)

</details>



The `KnowledgeBase` (KB) serves as the central repository for all artifacts discovered or generated during the analysis of a binary. It acts as a long-lived container that decouples analysis results from the `Project` or specific `SimState` instances. This system is highly modular, utilizing a plugin architecture to store everything from Control Flow Graphs (CFGs) and function definitions to decompilation caches and Rust-specific type information.

### KnowledgeBase Architecture

The `KnowledgeBase` class manages a collection of `KnowledgeBasePlugin` instances [angr/knowledge_base.py:33-50](). It provides a unified interface for analyses to "request" specific knowledge containers, ensuring that data is shared across different analysis passes without redundant computation.

#### Code Entity to Knowledge Mapping

The following diagram illustrates how high-level analysis concepts map to specific Python classes and storage plugins within the `KnowledgeBase`.

**Knowledge Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Analysis Results"]
        B["Binary Functions"]
        C["Variables & Types"]
        D["Decompiled Code"]
    end

    subgraph "Code Entity Space"
        KB["KnowledgeBase (angr/knowledge_base.py)"]
        FM["FunctionManager (angr/knowledge_plugins/functions/)"]
        VM["VariableManager (angr/knowledge_plugins/variables/)"]
        SCM["StructuredCodeManager (angr/knowledge_plugins/structured_code.py)"]
        TS["TypesStore (angr/knowledge_plugins/types.py)"]
    end

    A --> KB
    B --> FM
    C --> VM
    C --> TS
    D --> SCM

    KB -- "contains" --> FM
    KB -- "contains" --> VM
    KB -- "contains" --> SCM
    KB -- "contains" --> TS
```
Sources: [angr/knowledge_base.py:33-50](), [angr/knowledge_plugins/__init__.py:3-21]()

---

## Knowledge Plugins

The `KnowledgeBase` is extended via `KnowledgeBasePlugin` subclasses. These plugins are lazily instantiated when accessed via the `KnowledgeBase` object [angr/knowledge_base.py:111-116](). 

Key built-in plugins include:
*   **FunctionManager**: Manages `Function` objects, boundaries, and the callgraph [angr/knowledge_plugins/functions/function_manager.py]().
*   **CFGManager**: Stores various CFG models (e.g., `CFGFast`, `CFGEmulated`) [angr/knowledge_plugins/cfg.py]().
*   **VariableManager**: Tracks stack, register, and memory variables for functions [angr/knowledge_plugins/variables/variable_manager.py]().
*   **StructuredCodeManager**: Caches decompilation results, mapped by `(function_address, flavor)` [angr/knowledge_plugins/structured_code.py:13-18]().
*   **DecompilationCache**: A specialized container within the structured code manager that holds `Clinic` graphs, type constraints, and codegen objects for a specific function [angr/analyses/decompiler/decompilation_cache.py:12-32]().

For a full list of available plugins and their internal structures, see [Knowledge Plugins](#8.1).

Sources: [angr/knowledge_base.py:144-151](), [angr/knowledge_plugins/__init__.py:23-44](), [angr/knowledge_plugins/structured_code.py:13-18]()

---

## AngrDB: Project Serialization

`AngrDB` provides the persistence layer for the `KnowledgeBase`. It uses SQLAlchemy to map knowledge plugins to a SQLite database, allowing users to save the entire state of a project—including recovered functions, CFGs, and decompilation—to a single `.adb` file.

### Serialization Pipeline

The serialization process is handled by a suite of specialized serializers that translate Python objects into database models or Protobuf blobs.

**Serialization Data Flow**
```mermaid
graph LR
    subgraph "Memory (KnowledgeBase)"
        KB["KnowledgeBase"]
        FUNCS["FunctionManager"]
        CFG["CFGModel"]
        CODE["StructuredCodeManager"]
    end

    subgraph "AngrDB Serializers"
        KBS["KnowledgeBaseSerializer"]
        FMS["FunctionManagerSerializer"]
        CMS["CFGModelSerializer"]
        SCS["StructuredCodeManagerSerializer"]
    end

    subgraph "Persistence (SQLite)"
        DB_KB["DbKnowledgeBase"]
        DB_FUNC["DbFunction (BLOB)"]
        DB_CFG["DbCFGModel (BLOB)"]
        DB_CODE["DbStructuredCode"]
    end

    KB --> KBS
    FUNCS --> FMS
    CFG --> CMS
    CODE --> SCS

    KBS --> DB_KB
    FMS --> DB_FUNC
    CMS --> DB_CFG
    SCS --> DB_CODE
```
Sources: [angr/angrdb/serializers/kb.py:13-43](), [angr/angrdb/serializers/structured_code.py:58-91](), [angr/angrdb/models.py:35-52]()

#### Persistence Features
*   **Database Models**: Defined in `angr/angrdb/models.py`, these include `DbKnowledgeBase`, `DbFunction`, `DbCFGModel`, and `DbStructuredCode` [angr/angrdb/models.py:35-131]().
*   **Protobuf Storage**: Complex structures like CFGs and Functions are often serialized into Protobuf messages before being stored as `BLOB` fields in the database [angr/angrdb/models.py:69,87]().
*   **Decompilation Persistence**: The `StructuredCodeManagerSerializer` specifically handles comments, constant formats, and errors encountered during decompilation [angr/angrdb/serializers/structured_code.py:81-106]().

For details on the database schema and the serialization of specific analysis results, see [AngrDB: Project Serialization](#8.2).

Sources: [angr/angrdb/serializers/kb.py:13-43](), [angr/angrdb/serializers/structured_code.py:58-106](), [angr/angrdb/models.py:35-131]()

---

