<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/parser.py](code_review_graph/parser.py)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page explains the fundamental concepts behind `code-review-graph`: how it represents code as a structural knowledge graph, achieves significant token reduction through targeted impact analysis, and parses 30+ languages into a unified schema.

For detailed information about the graph schema and qualified names, see [Knowledge Graph Architecture](#3.1). For benchmark data and optimization techniques, see [Token Optimization Strategy](#3.2). For language-specific parsing details and Tree-sitter integration, see [Multi-Language Support](#3.3).

---

## Knowledge Graph Fundamentals

`code-review-graph` transforms source code into a directed graph where nodes represent code entities and edges represent relationships. This structure enables querying specific subsets of a codebase rather than reading entire files.

### Node Types

The system extracts primary types of nodes, defined in the `NodeInfo` dataclass [code_review_graph/parser.py:21-21]():

| Node Type | Description | Example `qualified_name` |
|-----------|-------------|--------------------------|
| `File` | Source file container | `src/auth/login.py` |
| `Class` | Class, interface, or struct | `src/auth/login.py::AuthService` |
| `Function` | Function, method, or procedure | `src/auth/login.py::AuthService.authenticate` |
| `Type` | Type alias or interface | `src/types.ts::UserCredentials` |
| `Test` | Test function or test class | `tests/test_auth.py::test_login_success` |

Each node is identified by a unique `qualified_name` that combines the file path with the entity's hierarchy. Stored identities always use forward slashes for cross-platform consistency [code_review_graph/graph.py:57-67]().

**Sources:** [code_review_graph/parser.py:21-21](), [code_review_graph/graph.py:75-92](), [code_review_graph/graph.py:57-67]()

### Edge Types

Relationships between nodes are captured as edges, defined in the `EdgeInfo` dataclass:

| Edge Type | Description | Example |
|-----------|-------------|---------|
| `CALLS` | Function or method invocation | `login()` → `validate_password()` |
| `IMPORTS_FROM` | Module or file import | `auth.py` → `crypto.py` |
| `INHERITS` | Class inheritance or implementation | `AdminUser` → `BaseUser` |
| `IMPLEMENTS` | Interface implementation | `InMemoryRepo` → `UserRepository` |
| `CONTAINS` | Parent-child containment | `AuthService` → `authenticate()` |
| `TESTED_BY` | Test coverage relationship | `login()` → `test_login()` |
| `REFERENCES` | Bare identifier reference | `executor.submit(callback)` |

**Sources:** [code_review_graph/graph.py:3-5](), [code_review_graph/graph.py:94-105](), [tests/test_multilang.py:34-45](), [tests/test_multilang.py:65-84]()

### Graph Storage Schema

The storage layer uses SQLite in WAL mode for performance [code_review_graph/graph.py:196-196]().

Title: SQLite Knowledge Graph Schema
```mermaid
erDiagram
    "nodes" {
        integer id PK
        text kind "File, Class, Function, Type, Test"
        text name
        text qualified_name UK "Unique identifier"
        text file_path
        integer line_start
        integer line_end
        text language
        text parent_name
        text params
        text return_type
        text modifiers
        integer is_test
        text file_hash "SHA-256 for incremental updates"
        text extra "JSON metadata"
    }
    
    "edges" {
        integer id PK
        text kind "CALLS, IMPORTS_FROM, etc."
        text source_qualified FK "References nodes.qualified_name"
        text target_qualified FK "References nodes.qualified_name"
        text file_path
        integer line
        text extra "JSON metadata"
    }
    
    "metadata" {
        text key PK
        text value
    }
    
    "nodes" ||--o{ "edges" : "source_qualified"
    "nodes" ||--o{ "edges" : "target_qualified"
```

**Sources:** [code_review_graph/graph.py:74-121](), [code_review_graph/graph.py:196-196]()

---

## Token Optimization Through Graph Queries

The core value proposition is replacing "read all files" with "query the graph for the blast radius."

### The Blast Radius Concept

When a file changes, the graph traces every caller, dependent, and test that could be affected. This is the "blast radius". The system uses a Breadth-First Search (BFS) traversal via `NetworkX` to compute this radius [code_review_graph/graph.py:21-36]().

Title: Natural Language to Graph Traversal Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UQ["User: Review recent changes to sample_go.go"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        F1["Node: File(sample_go.go)"]
        F1 -- "CONTAINS" --> FN1["Node: Function(CreateUser)"]
        FN1 -- "CALLS" --> FN2["Node: Function(NewInMemoryRepo)"]
        T1["Node: Test(test_finds_functions)"] -- "CALLS" --> FN1
    end

    UQ --> F1
    F1 -.-> FN1
    FN1 -.-> T1
    FN1 -- "Include in Context" --> LLM["LLM Prompt"]
    T1 -- "Include in Context" --> LLM
```

**Sources:** [code_review_graph/graph.py:21-36](), [tests/test_multilang.py:15-32](), [docs/USAGE.md:60-63]()

### Structural Summaries

Instead of sending full source code for every related file, the system generates a compact structural summary. This summary includes entity signatures and dependency chains, achieving significant context reduction.

**Benchmark Data (Reduction):**
*   **Median:** 65x fewer tokens per question [docs/USAGE.md:63-63]()
*   **Range:** 6.8x–49x reduction reported for large frameworks like FastAPI and Next.js [README.md:49-52]()

**Sources:** [README.md:49-52](), [docs/USAGE.md:63-63](), [docs/ROADMAP.md:80-81]()

---

## Parsing Architecture and Language Support

The system uses `Tree-sitter` to extract code entities from 30+ programming languages and specialized formats [docs/USAGE.md:142-147]().

### Tree-sitter Integration

The `CodeParser` class handles multi-language detection and AST traversal [code_review_graph/parser.py:1-5](). It maps file extensions to languages and handles complex scenarios like shebang detection for extension-less scripts [tests/test_parser.py:26-39]().

Title: Parsing Pipeline from Source to Graph
```mermaid
graph TD
    subgraph "Input_Source_Files"
        S1["sample_rust.rs"]
        S2["sample_go.go"]
        S3["SampleJava.java"]
    end

    subgraph "code_review_graph/parser.py"
        direction TB
        DET["CodeParser.detect_language()"]
        EXT["CodeParser.parse_file()"]
    end

    subgraph "Unified_Graph_Nodes"
        N1["NodeInfo(kind='File')"]
        N2["NodeInfo(kind='Class')"]
        N3["NodeInfo(kind='Function')"]
    end

    S1 --> DET
    S2 --> DET
    S3 --> DET
    DET --> EXT
    EXT --> N1
    EXT --> N2
    EXT --> N3
```

**Sources:** [code_review_graph/parser.py:1-5](), [tests/test_parser.py:17-25](), [tests/test_multilang.py:86-107]()

### Supported Languages and Formats

*   **30+ Languages:** Python, JS/TS/JSX/TSX, Go, Rust, Java, C/C++, C#, VB.NET, Ruby, Kotlin, Swift, PHP, Scala, Solidity, Vue, Dart, R, Perl, Lua, Luau, Zig, PowerShell, Julia, Svelte, Elixir, GDScript, Nix, Verilog, SQL, Terraform, Ansible [docs/USAGE.md:142-144]().
*   **Notebooks:** Support for `.ipynb` (Jupyter) and Databricks notebooks, including cell indexing [code_review_graph/parser.py:46-50]().
*   **Specialized:** Extension-less scripts are detected via shebang analysis for common interpreters like bash, Node, and Python [tests/test_parser.py:34-71]().

**Sources:** [docs/USAGE.md:142-147](), [code_review_graph/parser.py:46-50](), [tests/test_parser.py:34-71]()

---

