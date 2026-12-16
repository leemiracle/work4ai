<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 3 Core Concepts · fetched 2026-11-22 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/types.ts](src/resolution/types.ts)
- [src/types.ts](src/types.ts)

</details>



This page explains the fundamental principles underlying CodeGraph's knowledge graph approach. It introduces the core abstractions—nodes, edges, and the graph model—and describes how source code is transformed into a queryable graph structure.

For detailed graph model semantics, see [Knowledge Graph Model](#3.1). For specific language support details, see [Supported Languages](#3.2). For database schema and storage implementation, see [Project Structure and Database](#3.3).

---

## Code Represented as a Knowledge Graph

CodeGraph transforms source code into a **directed graph** where code symbols are nodes and relationships between them are edges. This representation enables structural queries that would be difficult with text-based tools.

### Natural Language to Code Entity Mapping

To bridge high-level intent with concrete implementation, CodeGraph translates natural language queries into traversals over specific code entities defined in the codebase, such as `ExtractionOrchestrator` [src/extraction/index.ts:37-45]() and `CodeGraph` [src/index.ts:140-149]().

Title: "CodeGraph Knowledge Graph Bridging Natural Language to Code Entities"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["What functions does sync call?"]
        NL2["How is indexing orchestrated?"]
    end
    
    subgraph "Code Entity Space"
        N1["Node: ExtractionOrchestrator<br/>kind: class<br/>filePath: src/extraction/index.ts"]
        N2["Node: sync<br/>kind: method"]
        N3["Node: IndexOptions<br/>kind: interface"]
        
        N1 -->|"contains"| N2
        N2 -->|"references"| N3
    end
    
    NL1 -.->|"resolves target"| N2
    NL2 -.->|"resolves root"| N1
```

Sources: [src/extraction/index.ts:37-45](), [src/index.ts:140-149]()

This graph structure provides instant answers to questions that would require scanning multiple files with traditional text search:
- **Call graphs**: "What functions does `sync()` call?" [src/extraction/index.ts:133-158]()
- **Dependency analysis**: "What code depends on `QueryBuilder`?" [src/db/queries.ts:29-35]()
- **Impact analysis**: "If I change `NodeKind`, what breaks?" [src/types.ts:10-35]()

The graph is stored in SQLite and queried using algorithms implemented in the core engine [src/index.ts:33-36]().

Sources: [src/db/queries.ts:29-35](), [src/extraction/index.ts:133-158](), [src/index.ts:33-36]()

---

## Nodes: Code Symbols

A **node** represents a discrete code symbol—a function, class, method, variable, or other named entity extracted from source code. Each node has a unique ID, type classification, location information, and metadata.

### Node Structure

The `Node` interface defines the structure stored in the database [src/types.ts:10-35]():

Title: "Node Data Structure and Enumeration"
```mermaid
classDiagram
    class Node {
        +string id
        +NodeKind kind
        +string name
        +string qualifiedName
        +string filePath
        +Language language
        +number startLine
        +number endLine
        +string docstring
        +string signature
        +string visibility
        +boolean isExported
        +boolean isAsync
        +boolean isStatic
        +string returnType
    }
    
    class NodeKind {
        <<enumeration>>
        file
        module
        class
        struct
        interface
        function
        method
        property
        variable
        constant
        enum
        type_alias
        namespace
        parameter
        component
        route
    }
    
    Node --> NodeKind
```

Sources: [src/types.ts:10-45]()

### Node Kinds

CodeGraph supports modern architectural patterns including UI components and HTTP routes across various symbol types [src/types.ts:10-45]().

| Kind | Description | Example Languages |
|------|-------------|-------------------|
| `function` | Top-level function | TypeScript, Python, Go, Rust |
| `method` | Class/struct method | Java, C#, Ruby, Swift |
| `class` | Class definition | TypeScript, Python, Java, C# |
| `struct` | Struct type | Go, Rust, C, Pascal |
| `interface` | Interface/trait/protocol | TypeScript, Java, Go, Rust |
| `property` | Class property/field | TypeScript, C#, Kotlin |
| `variable` | Module-level variable | All languages |
| `constant` | Const/final/immutable | Java `static final`, C# `const` |
| `enum` | Enumeration type | TypeScript, Rust, Java, C# |
| `type_alias` | Type alias/typedef | TypeScript, Rust, Kotlin |
| `namespace` | Namespace/package | C#, PHP, Pascal |
| `component` | UI component | React, Svelte, Vue |
| `route` | HTTP route handler | Express, Laravel, Django |

Sources: [src/types.ts:10-45]()

### Node Identity and Qualified Names

Each node has a deterministic `id` generated by hashing its `qualifiedName` and file path [__tests__/extraction.test.ts:72-82](). The `qualifiedName` provides a hierarchical path to the symbol, such as `src/extraction/index.ts::ExtractionOrchestrator.sync`.

Sources: [__tests__/extraction.test.ts:72-82]()

---

## Edges: Relationships Between Symbols

An **edge** represents a directed relationship between two nodes. Edges capture how code symbols interact: function calls, inheritance, imports, containment, and type references.

### Edge Structure

The `Edge` interface defines relationships between nodes [src/types.ts:10-50]():

Title: "Edge Data Structure and Enumeration"
```mermaid
classDiagram
    class Edge {
        +string source
        +string target
        +EdgeKind kind
        +number line
        +number column
        +Record metadata
        +string provenance
    }
    
    class EdgeKind {
        <<enumeration>>
        contains
        calls
        imports
        exports
        extends
        implements
        references
        type_of
        returns
        instantiates
        overrides
        decorates
    }
    
    Edge --> EdgeKind
```

Sources: [src/types.ts:10-50]()

### Edge Kinds

The edge types capture the semantic connections throughout the codebase [src/types.ts:10-50]():

| Kind | Direction | Meaning | Example |
|------|-----------|---------|---------|
| `contains` | Parent → Child | Symbol contains another | File contains class, class contains method |
| `calls` | Caller → Callee | Function invocation | `sync()` calls `hashContent()` |
| `imports` | Importer → Imported | Module import | `index.ts` imports `detectLanguage` |
| `exports` | File → Symbol | Symbol exported | `index.ts` exports `ExtractionOrchestrator` |
| `extends` | Child → Parent | Class inheritance | `DatabaseError` extends `CodeGraphError` |
| `implements` | Class → Interface | Interface implementation | `SqliteDatabase` implements `DatabaseConnection` |
| `references` | User → Target | Generic reference | `index.ts` references `MAX_FILE_SIZE` |
| `type_of` | Value → Type | Type annotation | Parameter `options` has type `IndexOptions` |
| `returns` | Function → Type | Return type | `sync()` returns `SyncResult` |
| `instantiates` | Caller → Class | Object creation | `new Mutex()` |
| `overrides` | Child → Parent | Method override | Subclass overrides parent method |
| `decorates` | Decorator → Target | Decorator application | `@Injectable` on class |

Sources: [src/types.ts:10-50]()

---

## The Data Transformation Pipeline

CodeGraph processes source code through a multi-phase pipeline involving discovery, parsing, and reference resolution.

### Task-Specific Context Bridging

When agents request task context or impact analysis, natural language intents are mapped to exact code entities using the following data flow:

Title: "Task-Specific Query Resolution from Natural Language Space to Code Entity Space"
```mermaid
graph TB
    subgraph "Natural Language Space"
        NLTask["What breaks if I change IndexOptions?"]
    end

    subgraph Phase1["Phase 1: Discovery"]
        Scanner["isSourceFile()"]
        LangDetect["detectLanguage()"]
    end
    
    subgraph Phase2["Phase 2: Parsing"]
        Grammar["initGrammars()"]
        Parse["web-tree-sitter"]
    end
    
    subgraph Phase3["Phase 3: Extraction"]
        Ext["EXTRACTORS Map"]
        CreateNodes["Node Extraction: IndexOptions"]
        CreateEdges["Edge Creation: type_of"]
    end
    
    subgraph Phase4["Phase 4: Storage"]
        Batch["StoreWriter / SQLite"]
        DB[("codegraph.db")]
    end
    
    subgraph Phase5["Phase 5: Resolution"]
        ImportRes["ReferenceResolver"]
        ResolveEdges["Create resolved edges"]
    end
    
    NLTask -.->|"targets symbol"| CreateNodes
    Scanner --> LangDetect
    LangDetect --> Grammar
    Grammar --> Parse
    Parse --> Ext
    Ext --> CreateNodes
    Ext --> CreateEdges
    CreateNodes --> Batch
    CreateEdges --> Batch
    Batch --> DB
    DB --> ImportRes
    ImportRes --> ResolveEdges
    ResolveEdges --> DB
```

Sources: [src/extraction/index.ts:22-30](), [src/extraction/tree-sitter.ts:18-24](), [src/resolution/index.ts:45-50]()

### File Discovery and Parsing

The system identifies source files based on supported language definitions [src/index.ts:45-47](). Each file is parsed using `web-tree-sitter` and the appropriate language grammar [src/extraction/tree-sitter.ts:7-19]().

Sources: [src/index.ts:45-47](), [src/extraction/tree-sitter.ts:7-19]()

### Node and Edge Extraction

The extraction system applies language-specific extractors to visit the AST and extract `Node` and `Edge` objects [src/extraction/tree-sitter.ts:22-25](). References that cannot be resolved immediately are captured as unresolved references for the resolution phase [src/extraction/tree-sitter.ts:10-18]().

Sources: [src/extraction/tree-sitter.ts:10-25]()

### Storage and Resolution

Data is persisted to a SQLite database via `QueryBuilder` [src/db/queries.ts:1-10](). CodeGraph tracks file records to support incremental updates via `ExtractionOrchestrator.sync()` [src/extraction/index.ts:133-158](). The `ReferenceResolver` processes unresolved references to link symbols across the entire project [src/resolution/index.ts:45-50]().

Sources: [src/db/queries.ts:1-10](), [src/extraction/index.ts:133-158](), [src/resolution/index.ts:45-50]()

---

## Summary

CodeGraph's core concepts focus on transforming static code into a queryable semantic model:

1. **Graph Model**: Nodes represent symbols; Edges represent relationships [src/types.ts:10-50]().
2. **Deterministic Extraction**: AST-based parsing via Tree-sitter ensures accuracy [src/extraction/tree-sitter.ts:7-19]().
3. **Reference Resolution**: Linking symbols across files to build a global graph [src/resolution/index.ts:45-50]().
4. **Local-First**: All data stays in the `.codegraph/` directory in a SQLite database [src/index.ts:33-43]().

For detailed exploration of child topics, see:
- [Knowledge Graph Model](#3.1) — Deep dive into nodes, edges, provenance, and structure.
- [Supported Languages](#3.2) — Documenting language detection, Tree-sitter grammars, and extractors.
- [Project Structure and Database](#3.3) — SQLite schema, migrations, file tracking, and sync mechanisms.

Sources: [src/types.ts:10-50](), [src/index.ts:33-50](), [src/extraction/tree-sitter.ts:7-25](), [src/resolution/index.ts:45-50]()

---

