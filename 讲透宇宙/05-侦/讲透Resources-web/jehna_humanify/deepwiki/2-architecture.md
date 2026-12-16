<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [fixtures/example.min.js](fixtures/example.min.js)
- [src/lib.rs](src/lib.rs)

</details>



This document provides a high-level overview of Humanify's Rust-based architecture and its de-obfuscation pipeline. Humanify transforms minified JavaScript into human-readable code by combining precise AST transformations with LLM-powered semantic analysis.

For deep dives into specific subsystems, see the child pages:
- [Unminification Pipeline](#2.1) — Details the `oxc` transformation lifecycle.
- [LLM Integration](#2.2) — Explains the `Ladder` fallback mechanism and structured JSON strategies.

## System Overview

Humanify is built in Rust and leverages the `oxc` ecosystem for high-performance JavaScript parsing and manipulation. Unlike previous versions, it operates as a single static binary that performs one-to-one file transformations.

### Core Data Flow

The system bridges the **Code Entity Space** (AST nodes, symbols, scopes) with the **Natural Language Space** (LLM prompts and semantic names).

```mermaid
graph TD
    subgraph "Code Entity Space (oxc)"
        Input["JS Input"] --> Parser["oxc_parser"]
        Parser --> Semantic["oxc_semantic"]
        Semantic --> SymbolTable["Symbol Table"]
    end

    subgraph "Transformation Engine"
        SymbolTable --> Renamer["Renamer Trait"]
        Renamer --> Collision["CollisionResolver"]
    end

    subgraph "Natural Language Space (LLM)"
        Renamer --> LlmRenamer["LlmRenamer"]
        LlmRenamer --> Prompt["System/User Prompt"]
        Prompt --> Ladder["Ladder (Provider Fallback)"]
        Ladder --> Provider["LLM Provider (OpenAI/Anthropic/etc)"]
        Provider --> JsonStrategy["JsonStrategy (JSON Schema)"]
    end

    JsonStrategy --> Renamer
    Collision --> Codegen["oxc_codegen"]
    Codegen --> Output["Humanified JS"]
```

Sources: [src/lib.rs:1-11](), [src/rename/mod.rs:1-40](), [src/llm/mod.rs:1-20]()

## Key Components

Humanify's architecture is divided into the CLI interface, the transformation engine, and the LLM abstraction layer.

| Component | Role | Implementation |
|-----------|------|----------------|
| **CLI Interface** | Resolves configuration and presets | `cli::Cli` and `cli::SubArgs` [src/cli/mod.rs:17-45]() |
| **Pipeline Orchestrator** | Manages parsing, renaming, and codegen | `pipe::pipe` [src/pipe.rs:25-60]() |
| **Rename Engine** | Traverses symbols and manages context | `Renamer` trait and `rename_all_identifiers` [src/rename/mod.rs:40-100]() |
| **Collision Resolver** | Ensures unique names within JS scopes | `CollisionResolver` [src/rename/collision_resolver.rs:10-30]() |
| **LLM Bridge** | Connects AST symbols to LLM requests | `LlmRenamer` [src/rename/llm_renamer.rs:20-50]() |
| **LLM Strategy** | Handles JSON schema and provider quirks | `JsonStrategy` trait [src/llm/mod.rs:10-30]() |

Sources: [src/lib.rs:6-10](), [src/cli/mod.rs:17-45](), [src/pipe.rs:25-60]()

## The Unminification Pipeline

The pipeline is a linear transformation process. It ensures that while identifier names change, the underlying logic remains structurally identical to the input.

1.  **Parsing**: The `oxc_parser` generates an Abstract Syntax Tree (AST).
2.  **Semantic Analysis**: `oxc_semantic` builds a symbol table and scope tree.
3.  **Symbol Collection**: Humanify identifies all candidates for renaming, typically filtering out globals or reserved keywords.
4.  **LLM Renaming**: For each symbol, the `LlmRenamer` extracts a code snippet (context) and asks the LLM for a descriptive name.
5.  **Collision Resolution**: The `CollisionResolver` checks the suggested name against the scope tree to prevent shadowing or duplication.
6.  **Code Generation**: `oxc_codegen` prints the modified AST back to JavaScript text.

For details, see [Unminification Pipeline](#2.1).

Sources: [src/pipe.rs:25-60](), [src/rename/mod.rs:40-80]()

## LLM Subsystem

Humanify supports a wide range of providers (OpenAI, Anthropic, Gemini, Ollama, etc.) through a unified interface.

### Provider Interaction

The system uses a `Ladder` mechanism to handle transient errors or API limitations by falling back between different `JsonStrategy` implementations. This ensures that even if a provider's native JSON mode fails, the system can try alternative methods like "Prompt to JSON" or "Tool Calls".

```mermaid
sequenceDiagram
    participant R as Renamer
    participant L as Ladder
    participant S as JsonStrategy
    participant API as LLM API

    R->>L: rename(symbol, context)
    L->>S: execute(prompt)
    S->>API: Request (JSON Mode/Tool Call)
    API-->>S: Response
    S-->>L: Parsed Name
    L-->>R: Final Identifier
```

For details, see [LLM Integration](#2.2).

Sources: [src/llm/mod.rs:1-30](), [src/llm/http.rs:20-60]()

## Scope and Collision Management

A critical part of the architecture is the `CollisionResolver`. It uses an Euler-tour interval indexing strategy to efficiently query the `oxc` scope tree. This prevents the LLM from suggesting a name that is already in use in a parent, child, or the same scope, which would otherwise break the code's functionality.

Sources: [src/rename/collision_resolver.rs:10-100]()

---

