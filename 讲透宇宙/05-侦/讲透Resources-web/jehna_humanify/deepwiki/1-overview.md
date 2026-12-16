<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [fixtures/example.min.js](fixtures/example.min.js)
- [src/lib.rs](src/lib.rs)

</details>



Humanify is a high-performance JavaScript de-minification tool written in Rust. It leverages Large Language Models (LLMs) to transform minified, obfuscated JavaScript code into human-readable form by intelligently renaming variables and functions. The core philosophy of Humanify is to use "AI" only for naming suggestions, while the actual code transformation is handled by a robust, static analysis engine to ensure the output remains structurally identical to the input.

For installation instructions, including pre-built binaries and building from source, see [Installation](#1.1).
For basic usage examples and CLI flag references, see [Basic Usage](#1.2).

## Purpose and Core Functionality

Humanify addresses the challenge of reverse-engineering minified JavaScript by:

1.  **Intelligent Renaming**: Using LLMs (OpenAI, Anthropic, Gemini, or local Ollama models) to suggest descriptive names for identifiers based on their usage context. [README.md:5-9](), [src/rename/llm_renamer.rs:1-15]()
2.  **Structural Integrity**: Utilizing the [oxc](https://github.com/oxc-project/oxc) ecosystem for AST parsing and code generation, ensuring that no logic is altered during the process. [README.md:7-9](), [Cargo.toml:9-15]()
3.  **Unix-style Workflow**: Supporting stdin/stdout piping, allowing it to be easily integrated with other tools like `webcrack`. [README.md:17-18](), [src/pipe.rs:1-10]()
4.  **Cost and Privacy Flexibility**: Providing presets for hosted APIs (fast, high quality) and local inference via Ollama (free, private). [README.md:73-82](), [README.md:200-205]()

Sources: [README.md:1-27](), [src/lib.rs:1-10]()

## System Architecture

Humanify v3 is built in Rust, moving away from the Node.js/Babel architecture of previous versions. It is organized into a modular pipeline where the CLI orchestrates the flow between the `oxc` parser, the `Renamer` engine, and the `llm` provider layer.

### Code Entity Flow

The following diagram bridges the natural language concept of "unminification" to the specific Rust modules and traits used in the codebase.

Code Entity Mapping:
- `cli`: Handles command-line arguments and provider presets. [src/cli/mod.rs:1-10]()
- `Renamer`: The central engine coordinating symbol collection and renaming. [src/rename/mod.rs:25-35]()
- `LlmRenamer`: A bridge that converts AST symbol context into LLM prompts. [src/rename/llm_renamer.rs:20-30]()
- `Ladder`: A resilience mechanism that tries multiple JSON strategies if one fails. [src/llm/ladder.rs:10-20]()

```mermaid
graph TB
    subgraph "CLI Layer (src/cli/)"
        CLI["main()"] --> SubArgs["SubArgs Struct"]
        SubArgs --> Provider["ProviderKind Enum"]
    end
    
    subgraph "Transformation Engine (src/rename/)"
        Renamer["Renamer Trait"] --> SymTable["oxc_semantic::SymbolTable"]
        Renamer --> LlmRenamer["LlmRenamer Struct"]
        LlmRenamer --> Resolver["CollisionResolver"]
    end
    
    subgraph "LLM Layer (src/llm/)"
        LlmRenamer --> Ladder["Ladder Resilience"]
        Ladder --> Strategy["JsonStrategy Trait"]
        Strategy --> HttpClient["HttpClient (reqwest)"]
    end
    
    subgraph "External Entities"
        HttpClient --> API["LLM API (OpenAI/Anthropic/etc)"]
        API --> JSON["JSON Response"]
        JSON --> Strategy
    end
```

Sources: [src/lib.rs:1-10](), [src/cli/mod.rs:1-20](), [src/rename/mod.rs:1-20]()

## Operation Modes

Humanify supports various providers via subcommands. Each provider is configured with a default model and specific JSON enforcement strategy.

| Command | Provider | Default Model | Key Env Var | Default Strategy |
| :--- | :--- | :--- | :--- | :--- |
| `openai` | OpenAI | `gpt-5-mini` | `OPENAI_API_KEY` | `OpenAIJsonSchema` |
| `anthropic` | Anthropic | `claude-sonnet-4-6` | `ANTHROPIC_API_KEY` | `AnthropicToolCallAndPrompt` |
| `gemini` | Google | `gemini-3.1-flash-lite` | `GEMINI_API_KEY` | `OpenAIJsonSchema` |
| `ollama` | Local | `qwen3.5:4b` | N/A | `OpenAIJsonSchema` |

Sources: [src/cli/openai.rs:8-15](), [src/cli/anthropic.rs:8-15](), [src/cli/ollama.rs:8-15](), [README.md:155-220]()

## Transformation Pipeline

The pipeline ensures that identifiers are processed in a scope-aware manner. It uses an Euler-tour-based interval tree to detect variable shadowing and prevent naming collisions.

```mermaid
flowchart TD
    Start["JS Input"] --> Parse["oxc_parser"]
    Parse --> Semantic["oxc_semantic (Symbol Table)"]
    Semantic --> RenameAll["rename_all_identifiers()"]
    
    subgraph "Renaming Loop"
        direction TB
        GetSym["Get Next Symbol (Largest Scope First)"] --> Context["Extract 500ch Context"]
        Context --> LLM["LlmRenamer::rename()"]
        LLM --> Resolve["CollisionResolver::resolve_name()"]
    end
    
    RenameAll --> GetSym
    Resolve --> CodeGen["oxc_codegen"]
    CodeGen --> End["Readable JS Output"]
```

Sources: [src/rename/mod.rs:48-65](), [src/rename/collision_resolver.rs:10-30](), [src/rename/llm_renamer.rs:40-60]()

## Example Transformation

Humanify transforms cryptic identifiers into meaningful names while preserving the exact logic:

**Input:**
```javascript
function a(e,t){var n=[];var r=e.length;var i=0;for(;i<r;i+=t){if(i+t<r){n.push(e.substring(i,i+t))}else{n.push(e.substring(i,r))}}return n}
```

**Output:**
```javascript
function splitString(inputString, chunkSize) {
  var chunks = [];
  var stringLength = inputString.length;
  var startIndex = 0;
  for (; startIndex < stringLength; startIndex += chunkSize) {
    if (startIndex + chunkSize < stringLength) {
      chunks.push(inputString.substring(startIndex, startIndex + chunkSize));
    } else {
      chunks.push(inputString.substring(startIndex, stringLength));
    }
  }
  return chunks;
}
```

Sources: [README.md:31-59](), [fixtures/example.min.js:1]()

## Key Technical Components

- **`oxc`**: A collection of high-performance JavaScript tools written in Rust. Humanify uses its parser, semantic analyzer, and code generator. [Cargo.toml:9-15]()
- **`JsonStrategy`**: A trait that abstracts how different LLMs are forced to return structured JSON. [src/llm/mod.rs:24-35]()
- **`CollisionResolver`**: A specialized utility that ensures new names don't conflict with existing variables in the same or parent scopes. [src/rename/collision_resolver.rs:1-15]()
- **`Ladder`**: A resilience wrapper that attempts high-fidelity JSON modes (like `openai-json-schema`) and falls back to more basic ones (like `prompt`) on failure. [src/llm/ladder.rs:1-25]()

Sources: [src/lib.rs:1-10](), [Cargo.toml:1-24]()

---

