<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 6 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/test_embeddings.py](tests/test_embeddings.py)
- [tests/test_incremental.py](tests/test_incremental.py)

</details>



This section covers advanced features and internal mechanisms designed for power users and contributors who need deeper understanding of code-review-graph's optimization strategies, execution flow detection, and extensibility points.

**Scope**: This page provides architectural context for advanced subsystems including incremental updates ([Incremental Update System](#6.1)), semantic search ([Semantic Search and Embeddings](#6.2)), auto-update hooks ([Auto-Update Hooks](#6.3)), performance optimizations ([Performance Optimization](#6.4)), execution flows and communities ([Execution Flows and Communities](#6.5)), and special format support ([Notebook and Special Format Support](#6.6)).

**Audience**: Users implementing custom workflows, contributors adding features, or teams optimizing graph build performance for large codebases.

---

## Overview of Advanced Subsystems

The advanced features in code-review-graph are designed around a single principle: **minimize parse time while maximizing graph intelligence**. The system achieves this through interconnected mechanisms:

| Subsystem | Primary Function | Performance Target | Key Technology |
|-----------|------------------|-------------------|----------------|
| **Incremental Updates** | Detect and re-parse only changed files + dependents | <2 seconds for typical updates | SHA-256 hash comparison, dependency cascade |
| **Semantic Search** | Enable natural language queries over graph nodes | ~100ms per query | RRF merging, FTS5, and vector embeddings |
| **Execution Flows** | Trace logic paths from entry points (APIs, CLI) | O(V+E) BFS traversal | `detect_entry_points` + `trace_flows` |
| **Communities** | Cluster related code into logical modules | High cohesion (0.0-1.0) | Leiden algorithm (igraph) or file-grouping |
| **Performance** | Cache structures and batch database operations | Millisecond-level queries | NetworkX DiGraph cache, SQLite WAL mode |

These subsystems combine to transform a static code graph into a dynamic, searchable, and structurally aware knowledge base.

**Sources**: [code_review_graph/incremental.py:1-5](), [code_review_graph/embeddings.py:1-10]()

---

## Subsystem Interaction Architecture

The following diagram shows how the advanced subsystems coordinate during typical development and analysis workflows:

```mermaid
graph TB
    subgraph "DeveloperActions"
        [FileEdit] --> "File Edit in IDE"
        [GitCommit] --> "Git Commit"
        [CodeReview] --> "Code Review Request"
    end
    
    subgraph "TriggerLayer"
        [PostEditHook] --> "PostEdit Hook"
        [WatchdogFS] --> "start_watch_thread()"
        [CLIUpdate] --> "code-review-graph update"
    end
    
    subgraph "IncrementalUpdateEngine"
        [GitDiff] --> "get_changed_files()"
        [HashCompare] --> "file_hash comparison"
        [FindDeps] --> "find_dependents()"
        [ParseChanged] --> "CodeParser.parse_file()"
    end
    
    subgraph "StructuralAnalysis"
        [FlowTracer] --> "trace_flows()"
        [CommunityDetector] --> "detect_communities()"
        [EntryPoints] --> "detect_entry_points()"
    end
    
    subgraph "PerformanceLayer"
        [NXCache] --> "NetworkX DiGraph Cache"
        [WALMode] --> "SQLite WAL Mode"
        [ExecutorSelection] --> "_select_executor_kind()"
    end
    
    subgraph "StorageLayer"
        [GraphDB] --> "GraphStore(graph.db)"
        [EmbedStore] --> "EmbeddingStore"
    end
    
    [FileEdit] --> [PostEditHook]
    [FileEdit] --> [WatchdogFS]
    [GitCommit] --> [CLIUpdate]
    
    [PostEditHook] --> [FindDeps]
    [WatchdogFS] --> [HashCompare]
    [CLIUpdate] --> [GitDiff]
    
    [GitDiff] --> [FindDeps]
    [FindDeps] --> [HashCompare]
    [HashCompare] --> [ParseChanged]
    
    [ParseChanged] --> [GraphDB]
    [ParseChanged] --> [NXCache]
    
    [GraphDB] --> [EntryPoints]
    [EntryPoints] --> [FlowTracer]
    [GraphDB] --> [CommunityDetector]
    
    [FlowTracer] --> [GraphDB]
    [CommunityDetector] --> [GraphDB]
    
    [CodeReview] --> [FlowTracer]
    [CodeReview] --> [EmbedStore]
```

**Key Interactions**:
1. **Edit Triggers → Incremental Updates**: Edits trigger `incremental_update` [code_review_graph/incremental.py:30-30]() which calls `get_changed_files` [code_review_graph/incremental.py:27-27]() and `find_dependents` [code_review_graph/incremental.py:22-22]() to cascade updates to impacted files.
2. **Analysis Cascade**: Post-processing triggers flow tracing and community detection to update structural metadata.
3. **Safety Selection**: The system uses `_select_executor_kind` [code_review_graph/incremental.py:40-64]() to choose between processes and threads, ensuring that the MCP stdio transport does not deadlock during parallel builds.
4. **Storage**: `get_db_path` [code_review_graph/incremental.py:28-28]() ensures the graph is stored in a hidden `.code-review-graph` directory within the repository.

**Sources**: [code_review_graph/incremental.py:1-71](), [tests/test_incremental.py:36-64]()

---

## Code Entity Mapping

This diagram maps high-level advanced subsystems to specific Python modules and functions:

```mermaid
graph LR
    subgraph "IncrementalSystem"
        [IncMod] --> "incremental.py"
        [IncUpdate] --> "incremental_update()"
        [FindRepo] --> "find_repo_root()"
        [FindProj] --> "find_project_root()"
        [SelectExec] --> "_select_executor_kind()"
    end
    
    subgraph "SpecialResolvers"
        [PythonRes] --> "resolve_python_imports()"
        [SpringRes] --> "resolve_spring_di_calls()"
        [TemporalRes] --> "resolve_temporal_calls()"
        [HCLRes] --> "resolve_hcl_module_references()"
    end
    
    subgraph "SemanticInterface"
        [EmbMod] --> "embeddings.py"
        [EmbTool] --> "embed_graph()"
        [EmbStoreClass] --> "EmbeddingStore"
        [ProviderFactory] --> "get_provider()"
    end
    
    subgraph "Infrastructure"
        [GraphStoreClass] --> "GraphStore"
        [DbPath] --> "get_db_path()"
    end
    
    [IncUpdate] --> [PythonRes]
    [IncUpdate] --> [SpringRes]
    [IncUpdate] --> [TemporalRes]
    [EmbTool] --> [EmbStoreClass]
    [EmbStoreClass] --> [ProviderFactory]
    [IncUpdate] --> [DbPath]
    [IncUpdate] --> [SelectExec]
```

**Module Responsibilities**:
- **`incremental.py`**: Orchestrates hash-based updates and repository root detection via `find_repo_root` [code_review_graph/incremental.py:24-24]() and `find_project_root` [code_review_graph/incremental.py:23-23](). It manages parallel parsing execution strategy [code_review_graph/incremental.py:40-71]().
- **`embeddings.py`**: Manages vector embedding lifecycle via `EmbeddingStore` [code_review_graph/embeddings.py:113-113]() and multiple providers like `LocalEmbeddingProvider` [code_review_graph/embeddings.py:113-113]() or `GoogleEmbeddingProvider` [code_review_graph/embeddings.py:182-182]().
- **`tools/docs.py`**: Exposes the `embed_graph` [code_review_graph/tools/docs.py:20-55]() tool to MCP clients, facilitating semantic search activation.
- **`incremental.py` (Resolvers)**: Contains best-effort post-passes for specific ecosystems like `resolve_spring_di_calls` [code_review_graph/incremental.py:101-110]() and `resolve_temporal_calls` [code_review_graph/incremental.py:123-132]().

**Sources**: [code_review_graph/incremental.py:40-142](), [code_review_graph/embeddings.py:47-200](), [code_review_graph/tools/docs.py:20-98]()

---

## Incremental Update System

The incremental system ensures <2s update performance for typical changes. It uses hash-based change detection to skip re-parsing unchanged files. The system automatically finds the project root and manages the `.code-review-graph` data directory [code_review_graph/incremental.py:22-28](). It uses a configurable parallel-parse executor that switches between processes and threads to avoid deadlocks when the MCP stdio transport is active [code_review_graph/incremental.py:40-71]().

For details, see [Incremental Update System](#6.1).

**Sources**: [code_review_graph/incremental.py:22-71](), [tests/test_incremental.py:36-121]()

---

## Semantic Search and Embeddings

The system supports semantic code search by generating vector embeddings for graph nodes. The `embed_graph` tool [code_review_graph/tools/docs.py:20-55]() allows users to specify embedding providers and models. The integration supports local models (defaulting to `all-MiniLM-L6-v2` [code_review_graph/embeddings.py:68-68]()) as well as cloud providers like OpenAI, Google Gemini, and Voyage AI [code_review_graph/embeddings.py:3-10]().

For details, see [Semantic Search and Embeddings](#6.2).

**Sources**: [code_review_graph/embeddings.py:1-182](), [code_review_graph/tools/docs.py:20-98]()

---

## Auto-Update Hooks

The hooks system allows `code-review-graph` to integrate with IDE and Git lifecycle events. This is supported by `incremental.py` logic which detects repository roots [code_review_graph/incremental.py:24-24]() and handles project root resolution to ensure hooks target the correct database. The `start_watch_thread` function [tests/test_incremental.py:31-31]() enables continuous monitoring of filesystem changes.

For details, see [Auto-Update Hooks](#6.3).

**Sources**: [code_review_graph/incremental.py:23-25](), [tests/test_incremental.py:13-33]()

---

## Performance Optimization

Key optimizations include:
- **Parallel Parsing**: Uses `ProcessPoolExecutor` by default for speed, falling back to `ThreadPoolExecutor` when standard I/O pipes might be blocked [code_review_graph/incremental.py:69-71]().
- **Thread-Local State**: Uses `threading.local()` to avoid rebuilding `CodeParser` state for every file in a parallel build [code_review_graph/incremental.py:37-37]().
- **Ignore Patterns**: Uses a comprehensive list of `DEFAULT_IGNORE_PATTERNS` [code_review_graph/incremental.py:161-196]() to skip node_modules, build artifacts, and virtual environments.

For details, see [Performance Optimization](#6.4).

**Sources**: [code_review_graph/incremental.py:37-71](), [code_review_graph/incremental.py:161-196]()

---

## Execution Flows and Communities

The system traces logic from entry points and clusters code into communities. This analysis is powered by graph traversals and clustering algorithms. The system identifies execution flows starting from detected entry points like API handlers or CLI commands.

For details, see [Execution Flows and Communities](#6.5).

**Sources**: [code_review_graph/incremental.py:1-5]()

---

## Notebook and Special Format Support

Beyond standard source files, the system handles complex formats via specialized resolvers. These resolvers handle cross-module logic and dependency injection for specific frameworks:
- **Python Imports**: `resolve_python_imports` [code_review_graph/incremental.py:79-86]().
- **Spring Framework**: `resolve_spring_di_calls` [code_review_graph/incremental.py:101-110]() and `resolve_spring_events` [code_review_graph/incremental.py:113-121]().
- **Temporal**: `resolve_temporal_calls` [code_review_graph/incremental.py:123-132]().
- **Terraform/HCL**: `resolve_hcl_module_references` [code_review_graph/incremental.py:135-143]().

For details, see [Notebook and Special Format Support](#6.6).

**Sources**: [code_review_graph/incremental.py:79-143]()

---

