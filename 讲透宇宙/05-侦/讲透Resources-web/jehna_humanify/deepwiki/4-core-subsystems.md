<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 4 Core Subsystems · fetched 2026-11-16 -->

# Core Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixtures/example.min.js](fixtures/example.min.js)
- [src/lib.rs](src/lib.rs)
- [src/llm/mod.rs](src/llm/mod.rs)
- [src/rename/mod.rs](src/rename/mod.rs)
- [src/rename/walker.rs](src/rename/walker.rs)

</details>



This page provides a high-level overview of the internal Rust modules that power Humanify's transformations. The system is divided into two primary pillars: the **Rename Engine**, which manages the AST traversal and symbol resolution, and the **LLM Provider Layer**, which handles structured communication with various AI models.

For detailed information about specific components, see [Rename Engine](#4.1), [Identifier Renaming System](#4.2), and [LLM Provider Layer](#4.3).

## System Interaction Overview

Humanify operates by parsing JavaScript into a semantic model and then iteratively querying an LLM to provide meaningful names for minified symbols.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        JS["Minified JS"] -- "Parser::new" --> AST["oxc_ast::Program"]
        AST -- "SemanticBuilder::build" --> SEM["oxc_semantic::Semantic"]
        SEM -- "rename_all_identifiers" --> RW["walker.rs"]
    end

    subgraph "Natural Language Space"
        RW -- "Renamer::rename" --> LLM["LlmRenamer"]
        LLM -- "JsonStrategy::call" --> STRAT["LLM Strategy (OpenAI/Anthropic)"]
        STRAT -- "HTTP Request" --> API["LLM API"]
        API -- "JSON Response" --> STRAT
        STRAT -- "Parsed Name" --> LLM
    end

    LLM -- "Suggested Name" --> RW
    RW -- "CollisionResolver::commit" --> SEM
    SEM -- "Codegen::build" --> OUT["Humanified JS"]
```

Sources: [src/rename/walker.rs:13-55](), [src/llm/renamer.rs:35-50](), [src/llm/mod.rs:19-26]()

## The Rename Engine

The rename engine is responsible for the orchestration of the de-minification process. It utilizes the `oxc` suite of tools to perform semantic analysis on the input code.

The entry point for this subsystem is `rename_all_identifiers` [src/rename/walker.rs:13-19](). It follows a strict execution order:
1. **Parsing & Analysis**: The source is parsed into an AST and a semantic model is built to track symbol scopes and references [src/rename/walker.rs:32-55]().
2. **Symbol Sorting**: Symbols are collected and sorted by the size of their binding scope (largest first) to ensure that global or high-level variables are renamed before local ones [src/rename/walker.rs:58-84]().
3. **Context Extraction**: For each symbol, the engine extracts a "window" of surrounding code to provide the LLM with enough information to infer the variable's purpose [src/rename/walker.rs:109-124]().
4. **Observation**: The `RenameObserver` trait allows the CLI to track progress in real-time [src/rename/mod.rs:14-21]().

For details, see [Rename Engine](#4.1).

Sources: [src/rename/walker.rs:13-86](), [src/rename/mod.rs:14-21]()

## Identifier Renaming & Collision Resolution

Once the LLM suggests a name, the system must ensure the name is valid and does not break the code's logic. This is handled by a pipeline that bridges the LLM's natural language output back into the code entity space.

```mermaid
flowchart LR
    Raw["'Suggested Name'"] -- "to_identifier" --> Safe["safe_identifier"]
    Safe -- "CollisionResolver" --> Final["safe_identifier_2"]
    
    subgraph "Validation Logic"
        direction TB
        S1["Remove invalid chars"]
        S2["Check Scope Shadows"]
        S3["Dedupe via Numeric Suffix"]
    end
    
    Safe -.-> S1
    Final -.-> S2
    Final -.-> S3
```

- **Safe Normalization**: The `to_identifier` utility ensures the LLM's suggestion follows JavaScript identifier rules [src/rename/walker.rs:135]().
- **Collision Resolver**: The `CollisionResolver` uses the semantic scope tree to detect if a suggested name conflicts with existing variables in the same or parent scopes [src/rename/walker.rs:143-146]().
- **Deduplication**: If a collision occurs, the `dedupe` function appends or increments a numeric suffix (e.g., `handler` becomes `handler2`) [src/rename/walker.rs:144-146]().

For details, see [Identifier Renaming System](#4.2).

Sources: [src/rename/walker.rs:134-156](), [src/rename/collision.rs:1-20]()

## LLM Provider Layer

The LLM Provider Layer abstracts the differences between various AI APIs (OpenAI, Anthropic, Gemini, Ollama) behind the `JsonStrategy` trait.

| Component | Role |
|-----------|------|
| `JsonStrategy` | Defines a common interface for sending prompts and receiving structured JSON [src/llm/mod.rs:19-26](). |
| `Ladder` | A fallback mechanism that tries multiple strategies (e.g., Tool Calling → JSON Mode → Prompting) to ensure a valid response [src/llm/ladder.rs:11-20](). |
| `HttpClient` | A wrapper around `reqwest` that classifies errors into retriable vs. fatal categories [src/llm/http.rs:24-40](). |
| `LlmRenamer` | The bridge that implements the `Renamer` trait, converting the synchronous walker calls into asynchronous LLM requests [src/llm/renamer.rs:16-25](). |

For details, see [LLM Provider Layer](#4.3).

Sources: [src/llm/mod.rs:19-26](), [src/llm/renamer.rs:16-25](), [src/llm/ladder.rs:11-20]()

---

