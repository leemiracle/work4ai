<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/preset.rs](src/cli/preset.rs)
- [src/llm/http.rs](src/llm/http.rs)
- [src/llm/mod.rs](src/llm/mod.rs)
- [src/rename/collision.rs](src/rename/collision.rs)
- [src/rename/mod.rs](src/rename/mod.rs)
- [src/rename/walker.rs](src/rename/walker.rs)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within Humanify. It covers the interaction between the Rust-based transformation engine and the Large Language Model (LLM) provider layer.

## Core Concepts

### Symbol
In the context of the [oxc](https://github.com/oxc-project/oxc) ecosystem, a **Symbol** represents a unique binding in the source code (e.g., a specific variable declaration or function name). Unlike a raw string identifier, a `SymbolId` is unique across the entire program, even if multiple variables share the same name in different scopes [src/rename/walker.rs:58-67]().

### Scope Chain
The hierarchical structure of JavaScript blocks (functions, modules, blocks) that determine variable visibility. Humanify uses this to ensure that renaming a variable does not "capture" a variable from an outer scope or "shadow" a variable in a nested scope [src/rename/collision.rs:47-69]().

### Euler-tour Interval Indexing
A technique used by the `CollisionResolver` to perform fast range queries on the scope tree. Each scope is assigned an `enter` and `exit` index during a depth-first search (DFS). A scope $D$ is a descendant of scope $A$ if and only if $enter[A] < enter[D] < exit[A]$ [src/rename/collision.rs:71-75](). This allows $O(\log n)$ collision detection for nested scopes [src/rename/collision.rs:78-79]().

## System Components

### Renamer Trait
The primary interface for identifier transformation. It defines a synchronous `rename` method that takes the original name and surrounding code, returning a suggested new name [src/rename/mod.rs:9-12]().

### LlmRenamer
The bridge between the synchronous `Renamer` trait and the asynchronous LLM provider layer. It uses a `tokio::runtime::Handle` to block on the async `Ladder` execution within the synchronous walker [src/llm/renamer.rs:18-24]().

### Ladder
An orchestration layer that implements a fallback mechanism for LLM requests. It attempts multiple `JsonStrategy` implementations in sequence (e.g., trying Native JSON Schema first, then falling back to Tool Calling) to ensure a structured response is received [src/llm/ladder.rs:10-18]().

### CollisionResolver
A scope-aware engine that prevents naming conflicts. It checks three types of collisions:
1.  **Ancestors**: Prevents shadowing an existing outer binding [src/rename/collision.rs:53-55]().
2.  **Descendants**: Prevents an outer rename from capturing references inside a nested scope [src/rename/collision.rs:56-63]().
3.  **Unresolved References**: Prevents clashing with global variables (like `window` or `process`) that aren't explicitly declared in the file [src/rename/collision.rs:64-66]().

## LLM Strategy Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JsonStrategy** | A trait for sending prompts to an LLM and enforcing a JSON response schema. | [src/llm/mod.rs:19-26]() |
| **OpenAIJsonSchema** | Uses OpenAI's `strict: true` JSON schema enforcement. | [src/llm/openai_compat.rs:11-13]() |
| **AnthropicNative** | Uses Anthropic's native `output_format: json_schema` (Beta). | [src/llm/anthropic.rs:12-14]() |
| **ForcedToolCall** | Forces the LLM to call a specific "function" to return structured data. | [src/llm/openai_compat.rs:117-122]() |
| **PromptToJson** | The "dumbest" strategy; asks for JSON in the prompt and parses the raw text. | [src/llm/openai_compat.rs:211-216]() |

## Data Flow: Natural Language to Code Entity

The following diagrams illustrate how the system maps abstract LLM suggestions back into concrete AST modifications and how it manages scope-safe naming.

### Rename Lifecycle
This diagram shows how a suggested name from the LLM space is processed into a safe, non-colliding identifier in the Code Entity space.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["LLM Suggestion"] -- "e.g., 'user_index'" --> B["LlmRenamer"]
    end

    subgraph "Code Entity Space (Rust/oxc)"
        B --> C["safe_name::to_identifier"]
        C -- "camelCase" --> D["base: 'userIndex'"]
        D --> E["collision::dedupe"]
        E -- "Check Scoping::find_binding" --> F["CollisionResolver"]
        F -- "If taken, append suffix" --> G["safe: 'userIndex2'"]
        G --> H["Scoping::rename_symbol"]
        H --> I["oxc_codegen"]
    end
```
**Sources:** [src/rename/walker.rs:135-154](), [src/rename/collision.rs:32-45]()

### Scope Collision Logic
This diagram bridges the concept of "Variable Visibility" (Natural Language/Logic) to the internal `CollisionResolver` data structures.

```mermaid
graph DT
    subgraph "Logical Concept"
        V["Variable Visibility"]
        S["Shadowing Prevention"]
        C["Capture Prevention"]
    end

    subgraph "Implementation Entities"
        V --> R["CollisionResolver"]
        R --> ET["Euler-tour: enter/exit indices"]
        R --> NS["name_scopes: BTreeSet<u32>"]
        R --> UR["unresolved_name_scopes"]
        
        S -- "Check Ancestors" --> SA["Scoping::find_binding"]
        C -- "Check Descendants" --> CD["Range Query: [enter, exit]"]
    end
```
**Sources:** [src/rename/collision.rs:70-84](), [src/rename/collision.rs:158-180]()

## Abbreviations

*   **AST**: Abstract Syntax Tree.
*   **oxc**: The Rust-based JavaScript tooling suite used for parsing and codegen.
*   **DFS**: Depth-First Search (used for Euler-tour indexing).
*   **JSON Schema**: The structure used to force LLMs to return a `{"name": "..."}` object instead of conversational text.

**Sources:** [README.md:1-9](), [src/rename/walker.rs:32-55](), [src/llm/mod.rs:19-26]()