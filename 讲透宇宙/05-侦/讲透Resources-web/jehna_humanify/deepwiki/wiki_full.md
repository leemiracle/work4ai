# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This document provides technical instructions for installing and setting up Humanify. Since version 3, Humanify has transitioned to a **Rust-based architecture**, moving away from Node.js dependencies to provide a single static binary for improved performance and easier distribution.

## Prerequisites

Humanify is built using the Rust toolchain and the [oxc](https://github.com/oxc-project/oxc) AST framework.

- **Operating System**: Windows, macOS (Intel/Apple Silicon), or Linux.
- **Rust Toolchain**: Required only if building from source (includes `cargo`).
- **LLM Access**: 
  - For cloud providers: An API key for OpenAI, Anthropic, Google AI Studio (Gemini), or OpenRouter.
  - For local inference: [Ollama](https://ollama.com/) installed and running.

Sources: [README.md:15-19](), [README.md:202-209](), [Cargo.toml:1-4]()

## Installation Methods

### 1. Pre-built Binaries (Recommended)

Humanify is distributed as a single static binary. You can download the latest release for your architecture:

```shell
# macOS (Apple Silicon)
curl -L https://github.com/jehna/humanify/releases/latest/download/humanify-aarch64-apple-darwin.tar.gz | tar xz
sudo mv humanify /usr/local/bin/

# Linux (x86_64)
curl -L https://github.com/jehna/humanify/releases/latest/download/humanify-x86_64-unknown-linux-gnu.tar.gz | tar xz
sudo mv humanify /usr/local/bin/
```

Sources: [README.md:98-119]()

### 2. Building from Source

If you have the Rust toolchain installed, you can install directly via `cargo`:

```shell
cargo install --git https://github.com/jehna/humanify
```

This compiles the `humanify` binary using the dependencies defined in `Cargo.toml`, including the `oxc` suite for JavaScript parsing and `tokio` for async LLM communication.

Sources: [README.md:121-125](), [Cargo.toml:7-23]()

## Environment Configuration

Humanify uses environment variables to manage API credentials for different LLM providers. These can also be passed via the `-k` or `--key` flag.

| Provider | Environment Variable | Default Model |
| :--- | :--- | :--- |
| **OpenAI** | `OPENAI_API_KEY` | `gpt-5-mini` |
| **Anthropic** | `ANTHROPIC_API_KEY` | `claude-sonnet-4-6` |
| **Gemini** | `GEMINI_API_KEY` | `gemini-3.1-flash-lite` |
| **OpenRouter** | `OPENROUTER_API_KEY` | `google/gemini-2.0-flash-lite-preview-02-05:free` |
| **Requesty** | `REQUESTY_API_KEY` | `router` |
| **Ollama** | N/A (Local) | `qwen3.5:4b` |

Sources: [README.md:164-194](), [README.md:217-220]()

## System Setup Diagram

The following diagram illustrates the relationship between the CLI entry point, the provider configurations, and the external LLM services.

### Installation and Provider Data Flow
```mermaid
flowchart TD
    subgraph "Local Environment"
        BIN["humanify binary"]
        ENV["Environment Variables (.env / export)"]
        OLLAMA["Ollama Service (localhost:11434)"]
    end

    subgraph "Cloud Providers"
        OAI["OpenAI API"]
        ANT["Anthropic API"]
        GEM["Gemini API"]
        OR["OpenRouter API"]
    end

    BIN -- "Reads Key" --> ENV
    BIN -- "Local Inference" --> OLLAMA
    BIN -- "HTTPS (reqwest)" --> OAI
    BIN -- "HTTPS (reqwest)" --> ANT
    BIN -- "HTTPS (reqwest)" --> GEM
    BIN -- "HTTPS (reqwest)" --> OR
```
Sources: [README.md:164-220](), [Cargo.toml:19]()

## LLM Provider Architecture

Humanify's internal architecture maps CLI subcommands to specific `ProviderKind` variants and `JsonStrategy` implementations. When you install and run a specific subcommand (e.g., `humanify openai`), the system initializes the corresponding provider logic.

### CLI to Code Entity Mapping
```mermaid
flowchart LR
    subgraph "CLI Commands"
        C_OAI["humanify openai"]
        C_ANT["humanify anthropic"]
        C_OLL["humanify ollama"]
    end

    subgraph "Code Entities (src/)"
        PK["ProviderKind (Enum)"]
        JS["JsonStrategy (Trait)"]
        LADDER["Ladder (Fallback Logic)"]
    end

    C_OAI --> PK
    C_ANT --> PK
    C_OLL --> PK
    
    PK --> JS
    JS --> LADDER
```
Sources: [README.md:130-141](), [Cargo.toml:23]()

## Verification

To verify the installation, run the help command. This ensures the binary is in your path and all linked libraries (like `rustls`) are functional.

```shell
humanify --help
```

You can also run a smoke test by piping a simple minified string:

```shell
echo "function a(b){return b+1}" | humanify ollama -
```

Sources: [README.md:61-65](), [README.md:145]()

## Troubleshooting

- **Missing API Key**: If a cloud provider is used without a key, `reqwest` will return a 401/403 error. Ensure `export OPENAI_API_KEY=...` is set in your current shell session.
- **Ollama Connection**: If `humanify ollama` fails, ensure the Ollama server is running (usually `localhost:11434`) and you have pulled the model via `ollama pull qwen3.5:4b`.
- **Context Size**: If you encounter "token limit" errors from LLM providers, reduce the context window using `--context-size <N>` (default is 500).

Sources: [README.md:138-143](), [README.md:202-215]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/llm/test_dsl.rs](src/llm/test_dsl.rs)
- [src/main.rs](src/main.rs)
- [src/pipe.rs](src/pipe.rs)

</details>



This document provides a detailed guide on how to use Humanify for deobfuscating and improving the readability of JavaScript code. Version 3 of Humanify is a single static binary written in Rust [README.md:11-16](), offering Unix-style I/O and support for multiple LLM providers.

## Overview of Basic Usage

Humanify transforms minified JavaScript code by using LLMs to suggest descriptive identifier names while maintaining the original AST structure via the `oxc` parser [README.md:5-9]().

The tool supports several provider subcommands:
- `openai`: Uses OpenAI-compatible APIs [src/main.rs:20]().
- `anthropic`: Uses Anthropic's native or tool-call APIs [src/main.rs:22]().
- `gemini`: Uses Google's Gemini API [src/main.rs:21]().
- `ollama`: Uses locally-hosted models via Ollama [src/main.rs:23]().
- `openrouter` / `requesty`: Aggregator services for various models [src/main.rs:24-25]().

## Command Structure

Humanify uses a subcommand-based CLI where each provider shares a common set of arguments defined in `SubArgs` [src/main.rs:28-69]().

```mermaid
flowchart TD
    subgraph "CLI Entrypoint (src/main.rs)"
        A["Cli Struct"] --> B{"Commands Enum"}
    end

    B --> C["Openai"]
    B --> D["Anthropic"]
    B --> E["Gemini"]
    B --> F["Ollama"]

    subgraph "Common Arguments (SubArgs)"
        C & D & E & F --> G["input (file or -)"]
        C & D & E & F --> H["--output (-o)"]
        C & D & E & F --> I["--context-size"]
        C & D & E & F --> J["--verbose (-v)"]
    end

    G --> K["read_input()"]
    H --> L["write_output()"]
```
Sources: [src/main.rs:13-69](), [src/pipe.rs:4-24]()

## Input and Output Handling

Humanify follows Unix philosophy by supporting standard streams and file paths.

### Reading from Stdin and Files
The `read_input` function determines the source based on the input string [src/pipe.rs:4-14]().
- **File**: Provide the path (e.g., `humanify openai script.js`).
- **Stdin**: Use `-` (e.g., `cat script.js | humanify openai -`).

### Writing to Stdout and Files
The `write_output` function handles the result [src/pipe.rs:16-24]().
- **Stdout**: Default behavior if no output flag is provided.
- **File**: Use the `-o` or `--output` flag.

### Piping with Webcrack
For bundled code (like Webpack), it is recommended to pipe through `webcrack` before humanifying [README.md:67-71]():
```shell
npx webcrack < bundle.min.js | humanify openai - -o bundle.js
```
Sources: [src/pipe.rs:4-24](), [README.md:61-71]()

## Key Configuration Flags

All subcommands support the following technical flags to control the de-minification process:

| Flag | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `--context-size` | `usize` | Chars of surrounding code sent to LLM for each identifier [src/main.rs:49-51](). | `500` |
| `--json-mode` | `string` | The `JsonStrategy` to use (e.g., `ladder`, `openai-json-schema`) [src/main.rs:53-55](). | `ladder` |
| `--verbose` / `-v` | `bool` | Prints resolved config and rename steps to stderr [src/main.rs:62-64](). | `false` |
| `--progress` | `bool` | Enables a progress bar on stderr during processing [src/main.rs:66-68](). | `false` |
| `--timeout-seconds`| `u64` | HTTP request timeout [src/main.rs:57-60](). | `60` (hosted) / `1800` (Ollama) |

Sources: [src/main.rs:28-69](), [README.md:138-143]()

## Provider Examples

### OpenAI Mode
Requires `OPENAI_API_KEY`. Uses `gpt-5-mini` by default [README.md:171]().
```shell
export OPENAI_API_KEY=sk-...
humanify openai input.js -o output.js --verbose
```

### Anthropic Mode
Requires `ANTHROPIC_API_KEY`. Uses `claude-sonnet-4-6` [README.md:194]().
```shell
humanify anthropic input.js -k your-key --json-mode tool-call-and-prompt
```

### Ollama (Local) Mode
Runs against `localhost:11434`. No API key required. Uses `qwen3.5:4b` by default [README.md:217]().
```shell
ollama pull qwen3.5:4b
humanify ollama input.js --progress
```
Sources: [README.md:155-219]()

## Execution Flow

The internal data flow moves from CLI parsing to the `run` function of the specific provider preset.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        M["main()"]
        IP["into_openai_args()"]
        OR["openai::run()"]
        RI["read_input()"]
        WO["write_output()"]
    end

    subgraph "Natural Language Space"
        CLI["Command Line Input"]
        FS["File System / Pipe"]
    end

    CLI -- "Parses SubArgs" --> M
    M -- "Maps SubArgs" --> IP
    IP -- "Args Struct" --> OR
    OR -- "input_arg" --> RI
    RI -- "String Content" --> FS
    OR -- "Humanified Code" --> WO
    WO -- "Write" --> FS
```
Sources: [src/main.rs:161-187](), [src/pipe.rs:4-24](), [src/cli/mod.rs:1-14]()

## Performance and Cost Considerations

- **Token Usage**: Humanify makes one LLM call per identifier [README.md:77]().
- **Context**: The `--context-size` determines how much code the LLM sees to make a decision. Increasing this improves accuracy but increases cost and latency [README.md:78-82]().
- **Local Inference**: Using `humanify ollama` is free but speed depends on local hardware (CPU/GPU) [README.md:90-92]().

Sources: [README.md:73-92]()

---

# Page: Architecture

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

# Page: Unminification Pipeline

# Unminification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rename/collision.rs](src/rename/collision.rs)
- [src/rename/mod.rs](src/rename/mod.rs)
- [src/rename/safe_name.rs](src/rename/safe_name.rs)
- [src/rename/walker.rs](src/rename/walker.rs)

</details>



The Unminification Pipeline is the core transformation sequence that converts minified JavaScript code into human-readable code. It transitions from raw source text to a structured Abstract Syntax Tree (AST), performs semantic analysis, leverages Large Language Models (LLMs) for contextual renaming, and finally generates formatted source code.

## Overview

The pipeline is implemented in Rust and centered around the `rename_all_identifiers_with_observer` function. It leverages the `oxc` (Oxidized Compiler) ecosystem for high-performance parsing and semantic analysis.

```mermaid
flowchart TD
    Input["Raw JS String"] --> Parser["oxc_parser::Parser"]
    Parser --> AST["AST (Program)"]
    AST --> Semantic["oxc_semantic::SemanticBuilder"]
    Semantic --> Symbols["Symbol Collection & Sorting"]
    Symbols --> RenameLoop["Rename Loop (per Symbol)"]
    
    subgraph "Rename Loop"
        direction TB
        Context["Extract surrounding_code context"] --> LLM["Renamer::rename (LLM Call)"]
        LLM --> SafeName["safe_name::to_identifier"]
        SafeName --> Collision["CollisionResolver::dedupe"]
        Collision --> Commit["semantic.rename_symbol"]
    end
    
    RenameLoop --> Codegen["oxc_codegen::Codegen"]
    Codegen --> Output["Humanified JS String"]
```
Sources: [src/rename/walker.rs:21-165](), [src/rename/mod.rs:9-12]()

## 1. Parsing and Semantic Analysis

The pipeline begins by initializing an `oxc_allocator::Allocator` and parsing the source string into an AST using `oxc_parser::Parser`. If parsing succeeds, `oxc_semantic::SemanticBuilder` is used to build a semantic model, which includes the scope tree and symbol table.

*   **Parser**: Converts raw text into a `Program` AST [src/rename/walker.rs:33-43]().
*   **SemanticBuilder**: Analyzes the AST to resolve scopes and identify symbols (variables, functions, classes) [src/rename/walker.rs:45-55]().

Sources: [src/rename/walker.rs:32-55]()

## 2. Symbol Collection and Sorting

To ensure consistent and logical renaming, the pipeline collects all `SymbolId`s and sorts them. The sorting strategy prioritizes symbols with the **largest scope first**. This ensures that global or top-level variables are named before local variables, providing better context for subsequent LLM calls.

*   **Scope Size Calculation**: The size of a symbol's binding scope is calculated using `find_binding_ancestor_span` [src/rename/walker.rs:69-77]().
*   **Sort Order**: Largest scope first; ties are broken by the symbol's appearance in the source code (ascending) [src/rename/walker.rs:83-84]().

Sources: [src/rename/walker.rs:58-85]()

## 3. The Renaming Loop

The core of the pipeline iterates through the sorted symbols. For each symbol, the following sub-steps occur:

### A. Context Extraction
The system extracts a "surrounding code" window around the symbol's declaration. This context is critical for the LLM to understand the symbol's purpose.
*   **Function**: `compute_context_window` uses the `context_size` parameter to slice the source code around the `ctx_span` [src/rename/walker.rs:109-124]().

### B. LLM Renaming
The `Renamer` trait (implemented by `LlmRenamer`) is invoked with the `original_name` and the `surrounding_code` [src/rename/walker.rs:126](). The LLM suggests a descriptive name based on the logic observed in the context.

### C. Safe Name Normalization
Names returned by LLMs may contain spaces, dots, or dashes (e.g., "user account manager"). The `to_identifier` function normalizes these into valid JavaScript identifiers:
*   Collapses separators (space, dot, dash) and camel-cases the result [src/rename/safe_name.rs:19-33]().
*   Ensures the name does not start with a digit [src/rename/safe_name.rs:43-45]().
*   Prepends an underscore if the name is a `is_reserved_word` [src/rename/safe_name.rs:48-50]().

### D. Collision Resolution
The `CollisionResolver` ensures the new name does not clash with existing identifiers in the same scope chain.

```mermaid
graph TD
    subgraph "CollisionResolver Logic"
        Check["collides?"] --> Ancestor["1. Check Ancestors / Same Scope"]
        Ancestor --> Descendant["2. Check Descendant Scopes (Euler Tour)"]
        Descendant --> Unresolved["3. Check Unresolved Globals"]
    end
    
    Check -- "Yes" --> Dedupe["dedupe(): Increment Numeric Suffix"]
    Dedupe --> Check
    Check -- "No" --> Commit["Commit Name to Symbol Table"]
```
Sources: [src/rename/collision.rs:47-84](), [src/rename/walker.rs:143-155]()

*   **Deduplication**: If a collision is detected, `dedupe` appends or increments a numeric suffix (e.g., `data` -> `data2`, `index3` -> `index4`) [src/rename/collision.rs:32-45]().
*   **Euler Tour**: Uses `enter` and `exit` indices to determine if a name is bound in any descendant scope, preventing accidental shadowing [src/rename/collision.rs:71-75]().

## 4. Code Generation

Once all symbols are processed and the semantic symbol table is updated, the pipeline uses `oxc_codegen::Codegen` to print the AST back to a string. The codegen is configured with the updated `Scoping` information to ensure the new names are reflected in the output [src/rename/walker.rs:158-162]().

Sources: [src/rename/walker.rs:158-164]()

## Pipeline Entities and Data Flow

The following diagram bridges the internal Rust symbols to the conceptual pipeline stages.

```mermaid
classDiagram
    class rename_all_identifiers {
        <<Entry Point>>
        +source: &str
        +renamer: Renamer
        +context_size: usize
    }
    
    class CollisionResolver {
        -name_scopes: HashMap
        -enter: HashMap
        -exit: HashMap
        +collides(scoping, scope_id, sym_id, candidate) bool
    }
    
    class Renamer {
        <<Interface>>
        +rename(original, surrounding) String
    }
    
    class safe_name {
        <<Module>>
        +to_identifier(raw) String
        +is_reserved_word(name) bool
    }

    rename_all_identifiers ..> Renamer : calls
    rename_all_identifiers ..> CollisionResolver : manages
    rename_all_identifiers ..> safe_name : normalizes
```
Sources: [src/rename/walker.rs:13-19](), [src/rename/collision.rs:70-84](), [src/rename/safe_name.rs:10-53]()

## Summary of Key Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `rename_all_identifiers` | `walker.rs` | Orchestrates the full parsing -> renaming -> codegen flow. |
| `to_identifier` | `safe_name.rs` | Sanitizes LLM output into valid JS identifier strings. |
| `dedupe` | `collision.rs` | Handles name clashes by incrementing numeric suffixes. |
| `find_binding_ancestor_span` | `walker.rs` | Determines the scope boundaries for sorting and context extraction. |

Sources: [src/rename/walker.rs:13-19](), [src/rename/safe_name.rs:10-13](), [src/rename/collision.rs:32-35](), [src/rename/walker.rs:174-181]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llm/http.rs](src/llm/http.rs)
- [src/llm/ladder.rs](src/llm/ladder.rs)
- [src/llm/mod.rs](src/llm/mod.rs)
- [src/llm/renamer.rs](src/llm/renamer.rs)

</details>



## Purpose and Scope

Humanify integrates with Large Language Models (LLMs) to perform semantic de-minification of JavaScript. Unlike rule-based de-obfuscators, Humanify uses LLMs to understand the intent of code and suggest descriptive identifier names. This integration is managed through a robust Rust-based architecture that enforces structured JSON output, provides fallback mechanisms for different provider capabilities, and bridges synchronous AST traversal with asynchronous API calls.

## Architecture Overview

The LLM integration is built around the `JsonStrategy` trait, which abstracts the specifics of different LLM providers (OpenAI, Anthropic, Gemini, etc.). These strategies are managed by a `Ladder`, which handles fallbacks and strategy selection. The `LlmRenamer` serves as the final bridge, allowing the synchronous code renamer to request names from the asynchronous LLM layer.

### Bridging Code Space to Natural Language Space

The following diagram illustrates how internal code entities like `LlmRenamer` interact with the LLM providers to transform minified symbols into descriptive names.

```mermaid
flowchart TD
    subgraph "Code Entity Space (Rust)"
        Renamer["Renamer Trait"]
        LlmRenamer["LlmRenamer (src/llm/renamer.rs)"]
        Ladder["Ladder (src/llm/ladder.rs)"]
    end

    subgraph "Natural Language Space (LLM)"
        SystemPrompt["SYSTEM_PROMPT"]
        UserPrompt["User Prompt (Code Context)"]
        JsonSchema["JSON Schema (name field)"]
    end

    Renamer -- "calls" --> LlmRenamer
    LlmRenamer -- "block_on" --> Ladder
    Ladder -- "executes" --> JsonStrategy["JsonStrategy Implementation"]
    
    JsonStrategy -- "sends" --> SystemPrompt
    JsonStrategy -- "sends" --> UserPrompt
    JsonStrategy -- "enforces" --> JsonSchema
    
    JsonSchema -- "returns" --> Result["Descriptive Name"]
    Result -- "flows back" --> LlmRenamer
```
Sources: [src/llm/renamer.rs:9-22](), [src/llm/ladder.rs:11-15](), [src/llm/mod.rs:19-26]()

## The JsonStrategy Trait

The `JsonStrategy` trait is the core interface for LLM interaction. It requires two main components: a `call` method that returns a `serde_json::Value` and a `name` method for identification.

```rust
#[async_trait]
pub trait JsonStrategy: Send + Sync {
    async fn call(&self, system: &str, user: &str, schema: &Value) -> Result<Value, StrategyError>;
    fn name(&self) -> &'static str;
}
```
Sources: [src/llm/mod.rs:18-26]()

### Concrete Strategies
Humanify implements several strategies to handle varying levels of JSON support across providers:
*   **`OpenAIJsonSchema`**: Uses native OpenAI JSON Schema support [src/llm/openai_compat.rs:44-46]().
*   **`AnthropicToolCallAndPrompt`**: Uses Anthropic's tool-calling mechanism to force JSON output, as their native JSON mode is less reliable for specific schemas [src/llm/anthropic.rs:114-116]().
*   **`ForcedToolCall`**: Forces the model to use a specific tool, ensuring the response is structured [src/llm/openai_compat.rs:136-138]().
*   **`PromptToJson`**: A fallback strategy that appends "Return JSON only" to the prompt for models without native structured output support [src/llm/openai_compat.rs:252-254]().

## The Ladder Fallback Mechanism

The `Ladder` manages a prioritized list of `JsonStrategy` objects. It is designed to handle "Not Supported" errors (e.g., a model not supporting a specific JSON mode) by falling back to the next available strategy.

### Logic Flow
1.  **Locking**: Once a strategy succeeds, the `Ladder` "locks" to it using an `AtomicUsize` to avoid re-probing on every call [src/llm/ladder.rs:51-55]().
2.  **Probing**: If no strategy is locked, it iterates through the list, skipping "dead" strategies that previously failed with a `NotSupported` error [src/llm/ladder.rs:92-97]().
3.  **Error Classification**: Errors are categorized as `Transient` (retryable, like rate limits) or `NotSupported` (permanent for that model/strategy combo) [src/llm/http.rs:78-83]().

```mermaid
flowchart TD
    Start["Ladder::call"] --> CheckLock{"Is Strategy Locked?"}
    CheckLock -- "Yes" --> ExecLocked["Execute Locked Strategy"]
    CheckLock -- "No" --> Probe["Probe Strategies in Order"]
    
    ExecLocked --> Success{"Success?"}
    Success -- "Yes" --> Return["Return Result"]
    Success -- "No (Transient)" --> Error["Propagate Error"]
    Success -- "No (NotSupported)" --> Unlock["Unlock & Mark Dead"]
    Unlock --> Probe
    
    Probe --> Next{"Next Strategy Available?"}
    Next -- "Yes" --> TryNext["Call Strategy"]
    TryNext -- "Ok" --> Lock["Lock Strategy"]
    Lock --> Return
    TryNext -- "NotSupported" --> MarkDead["Mark Dead"]
    MarkDead --> Next
    Next -- "No" --> FailAll["Fail: All Strategies Exhausted"]
```
Sources: [src/llm/ladder.rs:45-121](), [src/llm/http.rs:155-168]()

## LlmRenamer Bridge

The `LlmRenamer` implements the `Renamer` trait. Because the AST walker is synchronous but LLM requests are asynchronous, `LlmRenamer` uses `tokio::runtime::Handle::block_on` to bridge the two worlds [src/llm/renamer.rs:54-56]().

### Prompt Construction
*   **System Prompt**: Defines the persona ("senior software engineer") and the requirement for JSON output [src/llm/renamer.rs:9-9]().
*   **User Prompt**: Provides the `surrounding_code` and the `original` identifier name, requesting a single descriptive replacement [src/llm/renamer.rs:36-38]().
*   **JSON Schema**: Enforces a response object containing a single `name` string property [src/llm/renamer.rs:40-52]().

## HTTP Client and Error Handling

The `HttpClient` wraps `reqwest` and provides a unified `post_json` method [src/llm/http.rs:23-29](). It includes a `classify_error` function that inspects HTTP status codes and response bodies to distinguish between transient network issues and permanent API incompatibilities.

### Error Classification Rules
| Status | Classification | Reason |
| :--- | :--- | :--- |
| `5xx` | `Transient` | Server-side error, likely temporary [src/llm/http.rs:157-159](). |
| `429` | `Transient` | Rate limited [src/llm/http.rs:160-162](). |
| `400/403` | `NotSupported` | If body contains "unsupported parameter" or "response_format" errors [src/llm/http.rs:171-215](). |

Sources: [src/llm/http.rs:155-220]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/preset.rs](src/cli/preset.rs)
- [src/main.rs](src/main.rs)

</details>



This page provides an overview of the Humanify command-line interface. The CLI is built using `clap` and provides a set of subcommands for different LLM providers, all sharing a unified argument structure and configuration resolution logic.

## Command Overview

Humanify is structured as a single binary with multiple subcommands. Each subcommand corresponds to a specific LLM provider or aggregator.

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        Main["main.rs"]
    end

    subgraph "Provider Subcommands"
        OpenAI["openai"]
        Anthropic["anthropic"]
        Gemini["gemini"]
        Ollama["ollama"]
        OpenRouter["openrouter"]
        Requesty["requesty"]
    end

    Main --> OpenAI
    Main --> Anthropic
    Main --> Gemini
    Main --> Ollama
    Main --> OpenRouter
    Main --> Requesty

    subgraph "Shared Execution Logic"
        Preset["run_preset (src/cli/preset.rs)"]
    end

    OpenAI & Anthropic & Gemini & Ollama & OpenRouter & Requesty --> Preset
```
Sources: [src/main.rs:18-26](), [src/cli/preset.rs:76-76]()

## Shared Argument Structure

All provider subcommands utilize the `SubArgs` struct, ensuring a consistent user experience regardless of the backend used.

| Argument | Flag | Description | Default |
| :--- | :--- | :--- | :--- |
| `input` | (Positional) | Filename to process, or `-` for stdin | Required |
| `output` | `-o`, `--output` | Path to write the humanified code | stdout |
| `model` | `-m`, `--model` | Override the preset's default model | Preset-specific |
| `api_key` | `-k`, `--api_key` | Override the environment variable API key | Env-specific |
| `base_url` | `--base_url` | Override the provider's default API endpoint | Preset-specific |
| `context_size`| `--context-size` | Surrounding code characters per identifier | 500 |
| `json_mode` | `--json-mode` | Strategy for enforcing JSON output | `ladder` |
| `timeout_seconds`| `--timeout-seconds`| Per-request HTTP timeout | 60s (1800s for Ollama) |
| `verbose` | `-v`, `--verbose` | Print configuration and renaming steps | `false` |
| `progress` | `--progress` | Show an identifier progress bar | `false` |

Sources: [src/main.rs:29-69](), [src/cli/preset.rs:13-14](), [src/cli/preset.rs:45-56]()

## Configuration Resolution

Humanify follows a strict hierarchy when resolving configuration values. This logic is centralized in `run_preset`.

1.  **Command Line Arguments**: Explicit flags (e.g., `--model`) always take highest priority.
2.  **Environment Variables**: If no CLI flag is provided, the system checks for provider-specific environment variables (e.g., `OPENAI_API_KEY`).
3.  **Preset Defaults**: If neither is provided, the hardcoded defaults for that specific subcommand are used.

```mermaid
flowchart TD
    subgraph "Configuration Resolution (PresetConfig)"
        CLI["CLI SubArgs"]
        Env["Environment Variables"]
        Defaults["PresetDefaults"]
        
        Final["PresetConfig Struct"]
        
        CLI -- "if Some" --> Final
        CLI -- "if None" --> Env
        Env -- "if Some" --> Final
        Env -- "if None" --> Defaults
        Defaults --> Final
    end
    
    Final --> Ladder["build_ladder()"]
    Final --> Renamer["LlmRenamer"]
```
Sources: [src/cli/preset.rs:16-23](), [src/cli/preset.rs:76-112]()

## Provider Subcommands

Details for each provider, including their default models and unique behaviors, are covered in the following child pages:

### [OpenAI Command](#3.1)
The `openai` command targets OpenAI-compatible APIs. It defaults to `gpt-4o-mini` and requires `OPENAI_API_KEY`. It supports all standard `json_mode` strategies.
For details, see [OpenAI Command](#3.1).

### [Anthropic Command](#3.2)
The `anthropic` command uses the Anthropic Messages API. It defaults to `claude-3-5-sonnet-latest`. Due to Anthropic's specific JSON requirements, it defaults to a specialized `AnthropicToolCallAndPrompt` strategy.
For details, see [Anthropic Command](#3.2).

### [Gemini Command](#3.3)
The `gemini` command utilizes Google AI Studio's OpenAI-compatible endpoint. It defaults to `gemini-1.5-flash-latest` and uses the `GEMINI_API_KEY`.
For details, see [Gemini Command](#3.3).

### [Ollama Command](#3.4)
The `ollama` command is designed for local inference. It defaults to `qwen2.5:4b`, uses a local base URL (`localhost:11434`), and features a significantly extended timeout (1800s) to accommodate CPU-bound processing.
For details, see [Ollama Command](#3.4).

### [OpenRouter and Requesty Commands](#3.5)
These commands target aggregator services that provide OpenAI-compatible interfaces for a wide variety of models. They define their own default models and environment variable keys (e.g., `OPENROUTER_API_KEY`).
For details, see [OpenRouter and Requesty Commands](#3.5).

## The Preset Pattern

Every subcommand in `src/main.rs` maps to a specific implementation in `src/cli/`. These implementations are thin wrappers that define a `PresetDefaults` struct and pass it to `run_preset`.

```rust
// Example of the preset pattern used in provider modules
pub fn run(args: Args) -> i32 {
    let defaults = PresetDefaults {
        name: "openai",
        base_url: "https://api.openai.com/v1",
        model: "gpt-4o-mini",
        api_key_env: "OPENAI_API_KEY",
        provider_kind: ProviderKind::OpenAICompat,
        timeout_seconds: 60,
    };
    run_preset(args, defaults)
}
```
Sources: [src/cli/preset.rs:32-42](), [src/cli/openai.rs:13-23]()

## Exit Codes

The CLI returns the following exit codes:
*   `0`: Success.
*   `1`: Internal error or IO failure (e.g., failed to read input or write output).
*   `2`: JavaScript parse error (the input code is not valid JS).
*   `64`: Command-line usage error (invalid arguments or invalid `json_mode` for the provider).

Sources: [src/cli/preset.rs:89-95](), [src/cli/preset.rs:168-173](), [src/main.rs:5-5]()

---

# Page: OpenAI Command

# OpenAI Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/openai.rs](src/cli/openai.rs)
- [src/cli/preset.rs](src/cli/preset.rs)

</details>



The `openai` subcommand leverages OpenAI's language models (or OpenAI-compatible APIs) to intelligently rename variables and functions in minified JavaScript code. It is implemented as a preset within the Rust-based Humanify CLI.

## Command Overview

The `openai` command is defined as a `PresetDefaults` structure that configures the underlying transformation pipeline. It defaults to using `gpt-5-mini` and expects an `OPENAI_API_KEY` environment variable.

### Default Configuration

| Property | Value | Source |
| :--- | :--- | :--- |
| **Name** | `openai` | [src/cli/openai.rs:6-6]() |
| **Default Model** | `gpt-5-mini` | [src/cli/openai.rs:8-8]() |
| **Base URL** | `https://api.openai.com/v1` | [src/cli/openai.rs:7-7]() |
| **Env API Key** | `OPENAI_API_KEY` | [src/cli/openai.rs:9-9]() |
| **Provider Kind** | `ProviderKind::OpenAICompat` | [src/cli/openai.rs:10-10]() |
| **Timeout** | 60 seconds | [src/cli/openai.rs:11-11]() |

Sources: [src/cli/openai.rs:5-12]()

## Implementation and Data Flow

The `openai` command acts as a wrapper around the `run_preset` function. It maps CLI-specific `Args` into `PresetArgs` to drive the `LlmRenamer` and `Ladder` subsystems.

### System-to-Code Mapping: CLI to Renamer
This diagram bridges the CLI command space to the internal Rust entities that handle the renaming logic.

```mermaid
graph TD
    subgraph "CLI Space (openai.rs)"
        OpenAIArgs["Args (struct)"]
        RunFunc["run() (fn)"]
    end

    subgraph "Core Logic (preset.rs)"
        RunPreset["run_preset() (fn)"]
        PresetCfg["PresetConfig (struct)"]
        BuildLadder["build_ladder() (fn)"]
    end

    subgraph "Transformation Engine"
        LlmRenamer["LlmRenamer (struct)"]
        Ladder["Ladder (struct)"]
        RenameAll["rename_all_identifiers_with_observer() (fn)"]
    end

    RunFunc -->|converts to PresetArgs| RunPreset
    RunPreset -->|initializes| PresetCfg
    RunPreset -->|calls| BuildLadder
    BuildLadder -->|creates| Ladder
    RunPreset -->|instantiates| LlmRenamer
    RunPreset -->|invokes| RenameAll
```

Sources: [src/cli/openai.rs:28-48](), [src/cli/preset.rs:76-182]()

## JSON Mode Strategies

The `openai` command supports several `--json-mode` strategies. Because it uses `ProviderKind::OpenAICompat`, it is restricted from using Anthropic-specific modes.

### Supported Strategies
- **`openai-json-schema`**: Uses the native OpenAI JSON schema response format.
- **`forced-tool-call`**: Forces the model to respond via a tool call/function call.
- **`tool-call-and-prompt`**: Uses tool calls but includes a fallback prompt instruction.
- **`prompt`**: A basic text prompt expecting JSON in the response body.
- **`ladder` (Default)**: An automated fallback mechanism that tries multiple strategies if the primary one fails.

### Validation Logic
The `validate_json_mode_for_provider` function ensures that users do not attempt to use `anthropic-native` with the `openai` command.

```mermaid
graph LR
    subgraph "Validation: validate_json_mode_for_provider"
        Input["JsonMode + ProviderKind::OpenAICompat"]
        CheckAnthropic{"Is mode 'AnthropicNative'?"}
        Allow["Allow Strategy"]
        Deny["Error: 64 (Usage)"]
    end

    Input --> CheckAnthropic
    CheckAnthropic -- "Yes" --> Deny
    CheckAnthropic -- "No" --> Allow
```

Sources: [src/cli/preset.rs:59-73](), [src/cli/preset.rs:14-14]()

## Execution Pipeline

When `run_preset` is called for the OpenAI provider, it performs the following steps:

1.  **Configuration Resolution**: Merges CLI arguments with `DEFAULTS` and environment variables. [src/cli/preset.rs:103-112]()
2.  **Input Reading**: Reads JavaScript source from a file or `stdin`. [src/cli/preset.rs:134-140]()
3.  **HTTP Client Setup**: Initializes an `HttpClient` with a 60-second timeout. [src/cli/preset.rs:150-151]()
4.  **Renamer Initialization**: Wraps the `Ladder` (containing the OpenAI strategies) in an `LlmRenamer`. [src/cli/preset.rs:152-153]()
5.  **Blocking Execution**: Starts a `tokio` runtime and calls `rename_all_identifiers_with_observer`. [src/cli/preset.rs:157-162]()
6.  **Output**: Writes the transformed JavaScript to the specified path or `stdout`. [src/cli/preset.rs:176-179]()

Sources: [src/cli/preset.rs:76-182]()

---

# Page: Anthropic Command

# Anthropic Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/anthropic.rs](src/cli/anthropic.rs)
- [src/cli/preset.rs](src/cli/preset.rs)

</details>



The `anthropic` subcommand enables Humanify to use Anthropic's Claude models for intelligent identifier renaming. It is configured to use `claude-sonnet-4-6` by default and implements specific strategies to handle Anthropic's unique approach to structured JSON output.

## Command Overview

The `anthropic` command is defined as a preset within the CLI layer, utilizing the `ProviderKind::Anthropic` variant to trigger provider-specific logic for API communication and JSON enforcement.

```mermaid
graph TD
    subgraph CLI_Layer ["CLI Layer (src/cli/anthropic.rs)"]
        anthropic_run["run()"]
        DEFAULTS["DEFAULTS (PresetDefaults)"]
    end

    subgraph Preset_Logic ["Preset Engine (src/cli/preset.rs)"]
        run_preset["run_preset()"]
        build_ladder["build_ladder()"]
        validate_json["validate_json_mode_for_provider()"]
    end

    subgraph LLM_Subsystem ["LLM Subsystem (src/llm/mod.rs)"]
        LlmRenamer["LlmRenamer"]
        Ladder["Ladder (Strategy Orchestrator)"]
        AnthropicToolCall["AnthropicToolCallAndPrompt"]
    end

    anthropic_run -->|calls| run_preset
    run_preset -->|validates| validate_json
    run_preset -->|configures| build_ladder
    build_ladder -->|instantiates| AnthropicToolCall
    run_preset -->|executes| LlmRenamer
    LlmRenamer -->|queries| Ladder
    Ladder -->|delegates to| AnthropicToolCall
```

Sources: [src/cli/anthropic.rs:5-12](), [src/cli/preset.rs:76-112](), [src/cli/preset.rs:152-160]()

## Default Configuration

The `anthropic` subcommand uses the following default settings:

| Parameter | Default Value | Source |
|-----------|---------------|--------|
| **Model** | `claude-sonnet-4-6` | [src/cli/anthropic.rs:8]() |
| **Base URL** | `https://api.anthropic.com/v1` | [src/cli/anthropic.rs:7]() |
| **API Key Env** | `ANTHROPIC_API_KEY` | [src/cli/anthropic.rs:9]() |
| **Provider Kind** | `ProviderKind::Anthropic` | [src/cli/anthropic.rs:10]() |
| **Timeout** | 60 seconds | [src/cli/anthropic.rs:11]() |
| **Context Size** | 500 tokens | [src/cli/preset.rs:13]() |
| **JSON Mode** | `ladder` | [src/cli/preset.rs:14]() |

Sources: [src/cli/anthropic.rs:5-12](), [src/cli/preset.rs:13-14]()

## JSON Strategy and The Ladder

Anthropic models do not support the same native JSON Schema enforcement as OpenAI. Consequently, when `ProviderKind::Anthropic` is detected, the system restricts the available `JsonMode` options.

### Strategy Selection Logic
In `src/cli/preset.rs`, the `build_ladder` function constructs a `Ladder` (a fallback chain of strategies). For Anthropic, it defaults to a combination of tool calling and prompting to ensure valid JSON output.

```mermaid
graph LR
    subgraph Strategy_Chain ["Ladder Fallback Chain"]
        S1["AnthropicToolCallAndPrompt"]
        S2["AnthropicNativeJsonSchema"]
        S3["PromptToJson"]
    end

    ProviderKind["ProviderKind::Anthropic"] --> Strategy_Chain
    
    S1 -->|If Fails| S2
    S2 -->|If Fails| S3
```

**Why `AnthropicToolCallAndPrompt` is the default:**
Unlike OpenAI's `json_schema` mode, Anthropic performs most reliably when provided with a tool definition (Function Calling) while simultaneously being prompted to return JSON. The `AnthropicToolCallAndPrompt` strategy [src/cli/preset.rs:7-9]() implements this dual-layered enforcement.

Sources: [src/cli/preset.rs:59-73](), [src/cli/preset.rs:152-153]()

## Data Flow: Code to Claude

When the command runs, the JavaScript source is parsed into a semantic model. The `LlmRenamer` then iterates through symbols, sending context windows to the Anthropic API.

```mermaid
sequenceDiagram
    participant P as "pipe::read_input"
    participant R as "rename_all_identifiers"
    participant L as "LlmRenamer (Bridge)"
    participant Strat as "AnthropicToolCallAndPrompt"
    participant API as "Anthropic API (Claude)"

    P->>R: Source Code
    R->>L: rename(symbol, context)
    L->>Strat: transform_to_json(prompt, schema)
    Note over Strat: Wraps schema in Anthropic <br/> Tool Definition
    Strat->>API: POST /v1/messages
    API-->>Strat: Tool Use Response
    Strat-->>L: Parsed JSON { "newName": "..." }
    L-->>R: New Identifier Name
```

Sources: [src/cli/preset.rs:134-140](), [src/cli/preset.rs:153-162](), [src/rename/mod.rs:11-11]()

## Usage Examples

### Standard Usage
Requires the `ANTHROPIC_API_KEY` environment variable to be set.
```bash
humanify anthropic input.min.js -o output.js
```

### Specifying a Different Claude Model
```bash
humanify anthropic input.min.js --model claude-3-5-sonnet-20240620
```

### Verbose Mode with Progress
The `--verbose` flag prints the provider configuration, including whether the API key was sourced from the environment or CLI.
```bash
humanify anthropic input.min.js --verbose --progress
```

Sources: [src/cli/preset.rs:116-132](), [src/cli/anthropic.rs:15-26]()

---

# Page: Gemini Command

# Gemini Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/gemini.rs](src/cli/gemini.rs)
- [src/cli/preset.rs](src/cli/preset.rs)

</details>



## Purpose

The `gemini` subcommand in Humanify provides an interface to Google's Gemini models via the Google AI Studio API. Although it targets Google's infrastructure, it utilizes an OpenAI-compatible endpoint to integrate with Humanify's core LLM logic. This command is optimized for the `gemini-3.1-flash-lite` model to provide a balance of speed and reasoning capabilities for JavaScript de-minification.

Sources: [src/cli/gemini.rs:5-12]()

## Configuration Defaults

The `gemini` command is built on the `PresetDefaults` structure, which defines the hardcoded fallback values for the provider.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| **Name** | `gemini` | Identifier for the provider preset. |
| **Base URL** | `https://generativelanguage.googleapis.com/v1beta/openai/` | The Google AI Studio OpenAI-compatible base path. |
| **Model** | `gemini-3.1-flash-lite` | The default Google model used for renaming tasks. |
| **API Key Env** | `GEMINI_API_KEY` | The environment variable checked if no key is provided via CLI. |
| **Provider Kind** | `ProviderKind::OpenAICompat` | Uses the OpenAI compatibility layer for requests. |
| **Timeout** | `60s` | Standard timeout for hosted API responses. |

Sources: [src/cli/gemini.rs:5-12]()

## Architecture and Data Flow

The `gemini` command functions as a wrapper around the `run_preset` function. It converts subcommand-specific `Args` into `PresetArgs` and passes them along with the `DEFAULTS` to the main execution pipeline.

### Command Execution Flow

The following diagram illustrates how the `gemini` command bridges the user's CLI input to the internal `LlmRenamer` and the external Google API.

```mermaid
flowchart TD
    subgraph "CLI Layer"
        A["humanify gemini"] --> B["gemini::run(Args)"]
        B --> C["preset::run_preset(PresetArgs, DEFAULTS)"]
    end

    subgraph "Core Logic (Code Entity Space)"
        C --> D["LlmRenamer"]
        D --> E["Ladder"]
        E --> F["HttpClient"]
    end

    subgraph "External (Natural Language Space)"
        F --> G["Google AI Studio API"]
        G -- "JSON suggestions" --> F
    end

    subgraph "Data Entities"
        D1["PresetDefaults (gemini-3.1-flash-lite)"] -.-> C
        D2["GEMINI_API_KEY"] -.-> C
    end
```

Sources: [src/cli/gemini.rs:15-48](), [src/cli/preset.rs:76-182]()

### Mapping Natural Language to Code Entities

The `gemini` command facilitates the transformation of minified symbols into human-readable names by coordinating several key Rust structs.

```mermaid
flowchart LR
    subgraph "Natural Language Space (LLM)"
        LLM["Gemini Model"]
        JSON["JSON Response: { 'original': 'new' }"]
    end

    subgraph "Code Entity Space (Humanify)"
        Renamer["LlmRenamer [src/llm/mod.rs]"]
        Strategy["OpenAIJsonSchema [src/llm/strategy/...]"]
        Client["HttpClient [src/llm/http.rs]"]
    end

    Renamer --> Strategy
    Strategy --> Client
    Client <==> LLM
    LLM -- "Produces" --> JSON
    JSON -- "Parsed by" --> Strategy
    Strategy -- "Returns HashMap" --> Renamer
```

Sources: [src/cli/preset.rs:151-160](), [src/cli/gemini.rs:10-11]()

## Internal Operation

When `humanify gemini` is invoked, the following sequence occurs:

1.  **Argument Mapping**: The `Args` struct captures CLI flags like `--model` or `--api-key`. These are converted into `PresetArgs` [src/cli/gemini.rs:28-43]().
2.  **Preset Execution**: `run_preset` is called with Gemini's `DEFAULTS` [src/cli/gemini.rs:46-48]().
3.  **Client Initialization**: An `HttpClient` is created with a 60-second timeout [src/cli/preset.rs:150-151]().
4.  **Strategy Selection**: Because `ProviderKind` is `OpenAICompat`, the system defaults to the `ladder` strategy, which prioritizes `OpenAIJsonSchema` for structured output [src/cli/preset.rs:152-153]().
5.  **Async Bridge**: A `tokio` runtime is started to bridge the synchronous `rename_all_identifiers_with_observer` call to the asynchronous LLM requests handled by `LlmRenamer` [src/cli/preset.rs:142-162]().

Sources: [src/cli/gemini.rs:45-48](), [src/cli/preset.rs:76-182]()

## Usage Example

### Basic Usage
To use Gemini with the default settings (requires `GEMINI_API_KEY` in environment):
```bash
humanify gemini input.js -o output.js
```

### Advanced Usage
Specifying a different model and a custom context size:
```bash
humanify gemini --model gemini-1.5-pro --context-size 1000 input.js
```

### Overriding Base URL
If using a proxy or a specific regional endpoint:
```bash
humanify gemini --base-url "https://my-proxy.com/v1/" --api-key "my-key" input.js
```

Sources: [src/cli/gemini.rs:15-26](), [src/cli/preset.rs:45-56]()

---

# Page: Ollama Command

# Ollama Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/ollama.rs](src/cli/ollama.rs)
- [src/cli/preset.rs](src/cli/preset.rs)

</details>



The `ollama` subcommand enables local inference for JavaScript de-minification by interfacing with a locally running [Ollama](https://ollama.com/) instance. This provider is designed for users who require high privacy, offline capabilities, or want to leverage local GPU/CPU resources without incurring API costs.

Unlike hosted providers, the Ollama command defaults to a generous timeout to accommodate the slower inference speeds typical of local execution on consumer hardware.

## Command Configuration

The `ollama` command uses a set of hardcoded defaults optimized for local execution while allowing overrides via CLI arguments.

| Property | Default Value | Description |
| :--- | :--- | :--- |
| **Model** | `qwen3.5:4b` | A balanced model optimized for code understanding and JSON output. |
| **Base URL** | `http://localhost:11434/v1` | The default endpoint for Ollama's OpenAI-compatible API. |
| **API Key** | *(None)* | Ollama does not require an API key by default. |
| **Timeout** | `1800s` (30 min) | Extended duration to prevent timeouts during CPU-bound inference. |
| **Provider Kind** | `OpenAICompat` | Uses the standard OpenAI JSON schema and chat completion structures. |

Sources: [src/cli/ollama.rs:5-15](), [src/cli/preset.rs:26-29]()

## Data Flow and Architecture

The `ollama` command follows the standard Humanify preset architecture. It maps its specific `Args` into a generic `PresetArgs` structure, which is then processed by the `run_preset` engine.

### System Interaction Diagram

This diagram illustrates how the `ollama` subcommand bridges the Humanify CLI to the local Ollama service.

```mermaid
flowchart TD
    subgraph "Humanify CLI (Rust)"
        subgraph "ollama.rs"
            Args["Args Struct"]
            Defaults["DEFAULTS Constant"]
        end
        
        subgraph "preset.rs"
            RunPreset["run_preset()"]
            HttpClient["HttpClient (Timeout: 1800s)"]
            Ladder["Ladder (Fallback Strategy)"]
        end
        
        subgraph "llm module"
            LlmRenamer["LlmRenamer"]
            OpenAIJsonSchema["OpenAIJsonSchema Strategy"]
        end
    end

    subgraph "External System"
        OllamaSrv["Ollama Local Server (:11434)"]
        Model["qwen3.5:4b Model"]
    end

    Args --> RunPreset
    Defaults --> RunPreset
    RunPreset --> HttpClient
    RunPreset --> LlmRenamer
    LlmRenamer --> Ladder
    Ladder --> OpenAIJsonSchema
    OpenAIJsonSchema -->|"HTTP POST /v1/chat/completions"| OllamaSrv
    OllamaSrv --> Model
```

Sources: [src/cli/ollama.rs:17-49](), [src/cli/preset.rs:76-182](), [src/cli/preset.rs:150-153]()

## Technical Implementation

### Preset Integration
The `ollama` command is implemented as a thin wrapper around the `run_preset` function. It defines a `DEFAULTS` constant of type `PresetDefaults` which specifies the local environment parameters.

```rust
pub const DEFAULTS: PresetDefaults = PresetDefaults {
    name: "ollama",
    base_url: "http://localhost:11434/v1",
    model: "qwen3.5:4b",
    api_key_env: "", // No environment variable checked by default
    provider_kind: ProviderKind::OpenAICompat,
    timeout_seconds: 1800,
};
```
Sources: [src/cli/ollama.rs:5-15]()

### Inference Timeout Handling
Local inference, especially on CPU-only CI runners or older hardware, can be significantly slower than hosted APIs. A single JSON-schema-constrained completion for a complex code block can take upwards of 10–15 minutes. To handle this, `humanify` sets a default timeout of 1800 seconds (30 minutes) specifically for the Ollama provider.

Sources: [src/cli/ollama.rs:11-14](), [src/cli/preset.rs:150-151]()

### JSON Strategy
Because Ollama provides an OpenAI-compatible endpoint, the `ollama` command utilizes the `ProviderKind::OpenAICompat` logic. By default, it uses the `Ladder` strategy which attempts `OpenAIJsonSchema` first. This ensures that the local model strictly adheres to the renaming schema required by the `LlmRenamer`.

Sources: [src/cli/preset.rs:152-153](), [src/cli/ollama.rs:10]()

## Usage Examples

### Standard Local Execution
Run against a local Ollama instance using default settings:
```bash
humanify ollama input.js -o output.js
```

### Overriding the Model
If you have a larger model pulled in Ollama (e.g., `codellama` or `llama3`), you can specify it via the `--model` flag:
```bash
humanify ollama input.js --model llama3:8b
```

### Verbose Output
To see the exact base URL and model being used during the transformation:
```bash
humanify ollama input.js --verbose
```
This will trigger `print_verbose_config`, displaying whether values were sourced from the CLI or the Ollama defaults.

Sources: [src/cli/preset.rs:116-132](), [src/cli/preset.rs:194-225]()

---

# Page: OpenRouter and Requesty Commands

# OpenRouter and Requesty Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/openrouter.rs](src/cli/openrouter.rs)
- [src/cli/requesty.rs](src/cli/requesty.rs)
- [tests/e2e_requesty.rs](tests/e2e_requesty.rs)

</details>



The `openrouter` and `requesty` subcommands provide access to LLM aggregators and routers. These services act as a single gateway to multiple underlying models from various providers (OpenAI, Anthropic, Meta, etc.) using a unified interface. In `humanify`, both commands are implemented as presets that leverage the `ProviderKind::OpenAICompat` driver, allowing them to utilize standard OpenAI-compatible JSON schema and tool-calling strategies.

### Aggregator Command Configuration

Both commands utilize the `PresetDefaults` structure to define their specific API endpoints and environment variables. They map their local `Args` structures into `PresetArgs` to be processed by the central `run_preset` function.

| Feature | OpenRouter | Requesty |
| :--- | :--- | :--- |
| **Default Model** | `openai/gpt-oss-120b` | `nvidia/nemotron-3-super-120b-a12b` |
| **Base URL** | `https://openrouter.ai/api/v1` | `https://router.requesty.ai/v1` |
| **Env API Key** | `OPENROUTER_API_KEY` | `REQUESTY_API_KEY` |
| **Provider Kind** | `ProviderKind::OpenAICompat` | `ProviderKind::OpenAICompat` |
| **Timeout** | 60 seconds | 60 seconds |

Sources: [src/cli/openrouter.rs:5-12](), [src/cli/requesty.rs:5-12]()

### Implementation Logic

The implementation for these commands is minimal because they delegate the heavy lifting to the `run_preset` function. This function handles the initialization of the `Ladder` fallback mechanism and the `LlmRenamer`.

#### Request and Data Flow
The following diagram illustrates how the CLI arguments for these aggregators are transformed into a running unminification task.

**CLI to Provider Mapping**
```mermaid
graph TD
    subgraph "CLI Entry Points"
        OR_CMD["openrouter::run(Args)"]
        RQ_CMD["requesty::run(Args)"]
    end

    subgraph "Configuration Mapping"
        OR_DEFAULTS["openrouter::DEFAULTS"]
        RQ_DEFAULTS["requesty::DEFAULTS"]
        P_ARGS["PresetArgs"]
    end

    subgraph "Core Execution"
        RUN_PRESET["preset::run_preset"]
        PK_OAI["ProviderKind::OpenAICompat"]
    end

    OR_CMD -->|"[src/cli/openrouter.rs:45]()"| RUN_PRESET
    RQ_CMD -->|"[src/cli/requesty.rs:45]()"| RUN_PRESET
    
    OR_DEFAULTS -.->|provides metadata| RUN_PRESET
    RQ_DEFAULTS -.->|provides metadata| RUN_PRESET
    
    RUN_PRESET -->|instantiates| PK_OAI
```
Sources: [src/cli/openrouter.rs:44-46](), [src/cli/requesty.rs:44-46](), [src/cli/openrouter.rs:5-12](), [src/cli/requesty.rs:5-12]()

### OpenRouter Command
The `openrouter` command is designed for users who want to use models like `gpt-4o` or `claude-3` through the OpenRouter proxy. By default, it uses the `openai/gpt-oss-120b` model [src/cli/openrouter.rs:8]().

**Technical Details:**
- **API Key:** Expected in the `OPENROUTER_API_KEY` environment variable [src/cli/openrouter.rs:9]().
- **JSON Mode:** Supports OpenAI-compatible JSON modes (e.g., `json_object` or `json_schema`) via the `--json-mode` flag [src/cli/openrouter.rs:21]().
- **Provider Kind:** Uses `ProviderKind::OpenAICompat`, which triggers the use of the `OpenAIJsonSchema` strategy in the `Ladder` [src/cli/openrouter.rs:10]().

Sources: [src/cli/openrouter.rs:5-12](), [src/cli/openrouter.rs:14-25]()

### Requesty Command
The `requesty` command provides access to the Requesty router. It defaults to the `nvidia/nemotron-3-super-120b-a12b` model [src/cli/requesty.rs:8]().

**Technical Details:**
- **API Key:** Expected in the `REQUESTY_API_KEY` environment variable [src/cli/requesty.rs:9]().
- **Base URL:** Hardcoded to `https://router.requesty.ai/v1` unless overridden by the user [src/cli/requesty.rs:7]().
- **Integration:** Like OpenRouter, it utilizes the standard OpenAI-compatible interface, allowing it to work seamlessly with `humanify`'s structured output requirements [src/cli/requesty.rs:10]().

Sources: [src/cli/requesty.rs:5-12](), [src/cli/requesty.rs:14-25]()

### End-to-End Testing
Aggregator commands are verified using E2E tests that invoke the binary and use an LLM "Judge" to verify the quality of the unminified code.

**Aggregator E2E Workflow**
```mermaid
sequenceDiagram
    participant Test as "tests/e2e_requesty.rs"
    participant Bin as "humanify binary"
    participant Router as "Router API (Requesty/OpenRouter)"
    participant Judge as "LLM Judge"

    Test->>Bin: invoke "requesty --model ..." [tests/e2e_requesty.rs:13-16]()
    Bin->>Router: POST /chat/completions (with JSON schema)
    Router-->>Bin: return humanified identifiers
    Bin-->>Test: output humanified JS
    Test->>Judge: evaluate output [tests/e2e_requesty.rs:18]()
    Judge-->>Test: return "EXCELLENT" or "GOOD"
```
Sources: [tests/e2e_requesty.rs:7-20]()

---

# Page: Core Subsystems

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

# Page: Rename Engine

# Rename Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rename/mod.rs](src/rename/mod.rs)
- [src/rename/test_dsl.rs](src/rename/test_dsl.rs)
- [src/rename/walker.rs](src/rename/walker.rs)

</details>



## Purpose and Scope

The Rename Engine is the core subsystem responsible for the iterative transformation of obfuscated or minified identifiers into human-readable names. It leverages `oxc` for high-performance AST parsing and semantic analysis, orchestrating a workflow that extracts code context, queries a renaming strategy (typically an LLM), and resolves naming collisions within JavaScript scopes.

The engine is designed to be extensible through the `Renamer` and `RenameObserver` traits, allowing for different renaming logic and progress tracking implementations.

Sources: [src/rename/walker.rs:13-26](), [src/rename/mod.rs:9-21]()

## Core Workflow: `rename_all_identifiers`

The entry point for the renaming process is `rename_all_identifiers` (and its observer-aware variant). It follows a strictly ordered pipeline to ensure that global and large-scope symbols are renamed before local variables, providing better context for subsequent LLM calls.

### Processing Pipeline

```mermaid
graph TD
    A["Input Source Code"] --> B["oxc_parser::Parser"]
    B --> C["oxc_semantic::SemanticBuilder"]
    C --> D["Collect Symbols & Scope Sizes"]
    D --> E["Sort Symbols (Largest Scope First)"]
    E --> F["Iterate Symbols"]
    F --> G["Extract Context Window"]
    G --> H["Renamer::rename()"]
    H --> I["CollisionResolver::collides()"]
    I --> J["oxc_semantic::rename_symbol()"]
    J --> K["Repeat for next symbol"]
    K --> L["oxc_codegen::Codegen"]
    L --> M["Output Humanified Code"]
```

1.  **Parsing and Semantics**: The source is parsed into an AST using the `oxc_allocator`. A `SemanticBuilder` is then used to generate a symbol table and scope tree [src/rename/walker.rs:32-55]().
2.  **Symbol Collection**: All symbols are collected into a list of entries containing the `SymbolId`, the size of its binding scope, and its source position [src/rename/walker.rs:58-81]().
3.  **Processing Order**: Symbols are sorted by the size of their binding-scope span in descending order [src/rename/walker.rs:83-84](). This ensures that "high-level" entities like global functions or classes are renamed first, as their new names will then appear in the "surrounding code" context when renaming local variables inside them.
4.  **Context Extraction**: For each symbol, the engine identifies the closest binding-introducing ancestor (e.g., the function body or block where the variable is defined) and extracts a window of code around the symbol's declaration [src/rename/walker.rs:109-124]().
5.  **Renaming & Collision Resolution**: The `Renamer` provides a candidate name. This name is normalized via `safe_name::to_identifier` and checked against the `CollisionResolver` to ensure it doesn't conflict with existing names in the same or parent/child scopes [src/rename/walker.rs:126-150]().
6.  **Codegen**: Once all symbols in the semantic table are updated, `oxc_codegen` generates the final source string [src/rename/walker.rs:158-164]().

Sources: [src/rename/walker.rs:32-164]()

## The Renamer Trait

The `Renamer` trait defines the interface for the renaming logic. It is synchronous, though in practice, implementations like `LlmRenamer` bridge this to asynchronous LLM providers.

```rust
pub trait Renamer {
    /// Returns the new name for the identifier. 
    /// Returning the same string means "leave it alone".
    fn rename(&mut self, original: &str, surrounding_code: &str) -> String;
}
```

### Implementations for Testing
The codebase provides several mock renamers in `test_dsl.rs` to verify engine behavior without API calls:
*   **`FixedRenamer`**: Always returns the same name [src/rename/test_dsl.rs:7-12]().
*   **`QueueRenamer`**: Returns names from a pre-defined sequence [src/rename/test_dsl.rs:14-19]().
*   **`MapRenamer`**: Uses a lookup table based on the original name, useful for testing scope collisions [src/rename/test_dsl.rs:38-46]().
*   **`RecordingRenamer`**: Captures the `surrounding_code` passed to it to verify context window extraction [src/rename/test_dsl.rs:48-78]().

Sources: [src/rename/mod.rs:9-12](), [src/rename/test_dsl.rs:7-110]()

## Context Window Extraction

To help the LLM provide meaningful names, the engine extracts a "context window". It doesn't just send the whole file; it finds the most relevant block.

```mermaid
flowchart TD
    subgraph "Context Extraction Logic"
        Start["Symbol: 'a'"] --> FindAnc["find_binding_ancestor_span"]
        FindAnc --> ScopeNode["Find node that created the ScopeId"]
        ScopeNode --> Span["Get Span of Scope Block"]
        Span --> Window["compute_context_window"]
        Window --> Final["Result: Surrounding Code String"]
    end

    subgraph "Code Entity Space"
        Function["FunctionDeclaration: 'fetchData'"]
        Variable["VariableDeclaration: 'a'"]
        Function -- "contains" --> Variable
    end

    ScopeNode -- "Refers to" --> Function
    Start -- "Refers to" --> Variable
```

The function `find_binding_ancestor_span` identifies the node that introduced the scope for a symbol (e.g., a `Function` or `BlockStatement`). The `compute_context_window` then takes the source text and crops it to the `context_size` around the symbol's declaration, but stays within the boundaries of that ancestor's span.

Sources: [src/rename/walker.rs:109-124](), [src/rename/walker.rs:174-186]()

## Observation and Hooks

The `RenameObserver` trait allows external components (like the CLI progress bar) to hook into the renaming lifecycle.

| Method | Purpose |
| :--- | :--- |
| `identifiers_found(total)` | Called once after semantic analysis to report the total count of symbols to be renamed [src/rename/mod.rs:15](). |
| `rename_started(current, total, original)` | Called before a `Renamer::rename` call [src/rename/mod.rs:17](). |
| `rename_finished(current, total, original, renamed)` | Called after a name has been chosen and collisions resolved [src/rename/mod.rs:19-20](). |

A `NoopRenameObserver` is provided as a default implementation that performs no actions.

Sources: [src/rename/mod.rs:14-25](), [src/rename/walker.rs:86-155]()

---

# Page: Identifier Renaming System

# Identifier Renaming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rename/collision.rs](src/rename/collision.rs)
- [src/rename/mod.rs](src/rename/mod.rs)
- [src/rename/safe_name.rs](src/rename/safe_name.rs)
- [src/rename/walker.rs](src/rename/walker.rs)

</details>



The Identifier Renaming System is the core transformation engine of Humanify. It bridges the gap between raw, minified JavaScript and human-readable code by using LLMs to analyze code semantics and generate meaningful names. The system ensures that these names are syntactically valid and do not break code execution through a robust collision resolution mechanism.

## Overview

The renaming process is orchestrated by `rename_all_identifiers`, which drives a pipeline from AST parsing to final code generation. It uses the `oxc` ecosystem for high-performance JavaScript analysis.

```mermaid
flowchart TD
    Source["JS Source String"] --> Parse["Parser::new()"]
    Parse --> Semantic["SemanticBuilder::build()"]
    Semantic --> Collect["Collect SymbolIds & Scopes"]
    Collect --> Sort["Sort: Largest Scope First"]
    
    subgraph "Renaming Loop"
        Sort --> Context["compute_context_window()"]
        Context --> Renamer["Renamer::rename()"]
        Renamer --> Safe["safe_name::to_identifier()"]
        Safe --> Collision["CollisionResolver::dedupe()"]
        Collision --> Commit["CollisionResolver::commit()"]
    end
    
    Commit --> Codegen["Codegen::new()"]
    Codegen --> Output["Humanified JS Code"]
```

Sources: [src/rename/walker.rs:13-55](), [src/rename/walker.rs:83-91](), [src/rename/walker.rs:158-164]()

## Core Components

The system is built around several key Rust traits and structures:

*   **`Renamer` Trait**: The interface for identifier suggestion. It takes the original name and surrounding code context, returning a new name string. [src/rename/mod.rs:9-12]()
*   **`CollisionResolver`**: A scope-aware engine that prevents variable shadowing and name capturing using Euler-tour interval indexing. [src/rename/collision.rs:70-84]()
*   **`safe_name`**: A utility module that normalizes LLM-generated strings into valid JavaScript identifiers (e.g., handling reserved words and invalid characters). [src/rename/safe_name.rs:10-53]()

For details on how the LLM implementation fulfills the `Renamer` trait, see [LLM Renamer and Prompt Design](#4.2.2).

## Processing Pipeline

### 1. Symbol Collection and Sorting
The system collects all `SymbolId`s from the semantic analysis. To ensure that high-level context is established first, symbols are sorted by the size of their binding-scope span (largest first). Ties are broken by the symbol's appearance in the source code.

Sources: [src/rename/walker.rs:58-84]()

### 2. Context Extraction
For every identifier, the system calculates a "context window." It walks up the AST to find the closest binding-introducing ancestor (like a function body or block) and extracts the source code within that span, capped by the `context_size` parameter.

Sources: [src/rename/walker.rs:108-124](), [src/rename/walker.rs:174-186]()

### 3. Normalization and Deduplication
Once the `Renamer` returns a suggestion, it passes through two layers of validation:
1.  **`to_identifier`**: Collapses spaces/dashes into camelCase, strips invalid characters, and prepends underscores to reserved keywords (e.g., `class` becomes `_class`). [src/rename/safe_name.rs:10-53]()
2.  **`dedupe`**: If the name is already taken in the current scope chain, the system appends or increments a numeric suffix (e.g., `user2` becomes `user3`). [src/rename/collision.rs:32-45]()

## Collision Resolution

Unlike simple global sets, Humanify uses a scope-aware `CollisionResolver`. It allows the same name to be used in disjoint scopes (sibling functions) but prevents collisions with:
*   **Ancestors**: Avoiding shadowing outer variables.
*   **Descendants**: Preventing an outer rename from "capturing" a variable already defined in a nested scope.
*   **Unresolved References**: Protecting globals or host-provided names.

For details, see [Collision Resolution](#4.2.1).

## Mapping Code Entities to Names

The following diagram illustrates how internal system components map to the JavaScript entities they manage.

```mermaid
flowchart LR
    subgraph "Code Entity Space (JavaScript)"
        GlobalVar["Global: 'a'"]
        Func["Function: 'b'"]
        LocalVar["Local: 'c'"]
    end

    subgraph "System Identifier Space (Rust)"
        SymId["oxc_semantic::SymbolId"]
        ScopeId["oxc_semantic::ScopeId"]
        Ident["oxc_str::Ident"]
    end

    SymId -- "identifies" --> GlobalVar
    SymId -- "identifies" --> Func
    SymId -- "identifies" --> LocalVar
    
    ScopeId -- "contains" --> SymId
    Ident -- "renames" --> SymId
    
    Renamer["Renamer::rename()"] -- "generates" --> Ident
    CollisionResolver["CollisionResolver::commit()"] -- "validates" --> Ident
```

Sources: [src/rename/walker.rs:148-156](), [src/rename/collision.rs:158-163]()

## Summary of Renaming Lifecycle

| Phase | Component | Action |
| :--- | :--- | :--- |
| **Analysis** | `oxc_semantic` | Generates `SymbolId` and `ScopeId` tree. |
| **Inference** | `Renamer` | LLM analyzes context and suggests a natural name. |
| **Sanitization** | `safe_name` | Ensures name is a valid JS token (no spaces, reserved words). |
| **Resolution** | `CollisionResolver` | Checks scope tree for conflicts; applies numeric suffixes. |
| **Application** | `scoping_mut()` | Updates the semantic symbol table with the new `Ident`. |
| **Emission** | `oxc_codegen` | Writes the final JS source with updated names. |

Sources: [src/rename/walker.rs:13-165](), [src/rename/collision.rs:47-69]()

---

# Page: Collision Resolution

# Collision Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rename/collision.rs](src/rename/collision.rs)
- [src/rename/safe_name.rs](src/rename/safe_name.rs)

</details>



## Purpose and Scope

The `CollisionResolver` is a scope-aware engine responsible for ensuring that new identifiers suggested by the LLM do not break the semantics of the JavaScript program. Unlike a global "taken names" set, the `CollisionResolver` allows for name reuse in disjoint scopes while strictly preventing shadowing, accidental capture of outer bindings, and collisions with runtime globals.

Sources: [src/rename/collision.rs:47-70]()

## Scope-Aware Detection Logic

The resolver uses a three-pronged approach to detect collisions based on the visibility of identifiers in the JavaScript scope chain.

### 1. Ancestor and Same-Scope Collisions
A candidate name collides if it is already bound in the current scope or any parent scope. This is detected using `Scoping::find_binding`, which traverses the scope tree upwards. This prevents:
*   Redeclaration of a variable in the same scope.
*   Shadowing an existing outer binding that the current scope might need to reference.

Sources: [src/rename/collision.rs:53-55](), [src/rename/collision.rs:168-171]()

### 2. Descendant Scope Collisions (Euler-Tour Indexing)
If a name is already used in a *descendant* scope, renaming an outer variable to that name would cause the descendant's references to be "captured" by the new outer binding. 

To detect this efficiently in $O(\log n)$ time, the `CollisionResolver` implements an **Euler-tour interval index**. Each scope is assigned an `enter` and `exit` index during a depth-first search (DFS). A scope $D$ is a descendant of scope $A$ if and only if:
`enter[A] < enter[D] < exit[A]`

The resolver maintains a `name_scopes` map where each name points to a `BTreeSet` of `enter` indices of scopes where that name is bound. A collision is flagged if any `enter` index for the candidate name falls within the `[enter, exit]` interval of the current declaration scope.

Sources: [src/rename/collision.rs:56-63](), [src/rename/collision.rs:71-79](), [src/rename/collision.rs:99-122]()

### 3. Unresolved Reference Capture
Names that are not declared in the file (e.g., `window`, `process`, or host-provided globals) are tracked as "unresolved references". The resolver prevents renaming a local variable to a global name if that global is referenced anywhere within the local variable's scope chain.

Sources: [src/rename/collision.rs:64-66](), [src/rename/collision.rs:80-83](), [src/rename/collision.rs:134-145]()

## Implementation Data Flow

The following diagram illustrates how `CollisionResolver` builds its internal state from the `oxc_semantic` data structures and validates a candidate name.

```mermaid
graph TD
    subgraph "Initialization: CollisionResolver::new"
        SC["Scoping (oxc)"] --> DFS["DFS Euler Tour"]
        DFS --> EnterExit["enter/exit Maps"]
        SC --> Bindings["iter_bindings()"]
        Bindings --> NameScopes["name_scopes (BTreeSet)"]
        SC --> Unresolved["root_unresolved_references()"]
        Unresolved --> UnresolvedScopes["unresolved_name_scopes"]
    end

    subgraph "Validation: CollisionResolver::collides"
        Candidate["Candidate Name"] --> FindBinding["Scoping::find_binding(ancestors)"]
        Candidate --> RangeQuery["BTreeSet::range(enter..exit)"]
        FindBinding -- "Found" --> Collision["Return: true"]
        RangeQuery -- "In Range" --> Collision
        Candidate --> GlobalCheck["Check unresolved_name_scopes"]
        GlobalCheck -- "Reference in Scope" --> Collision
    end
```

Sources: [src/rename/collision.rs:90-153](), [src/rename/collision.rs:158-208]()

## Deduplication Algorithm

When a collision is detected, the `dedupe` function generates a unique alternative by appending or incrementing a numeric suffix.

### Numeric Suffixing Logic
The algorithm utilizes `split_numeric_suffix` to separate the "stem" from any trailing digits.
*   **New Suffix**: If `index` is taken, it tries `index2`, then `index3`.
*   **Incrementing**: If `index3` is taken, it tries `index4` (avoiding `index32`).
*   **Disjoint Scopes**: Because the resolver is scope-aware, `dedupe` is only invoked when a true visibility collision occurs, preventing the "underscore pileup" common in simpler renamers.

Sources: [src/rename/collision.rs:10-21](), [src/rename/collision.rs:32-45]()

## Identifier Normalization

Before collision resolution, raw LLM suggestions are passed through `to_identifier` in `src/rename/safe_name.rs` to ensure they are valid JavaScript identifiers.

| Input | Output | Reason |
| :--- | :--- | :--- |
| `user-name` | `userName` | Separator collapse & camelCase |
| `this.kLength` | `thisKLength` | Dot separator removal |
| `class` | `_class` | Reserved word protection |
| `123abc` | `_123abc` | Leading digit protection |
| `!!??` | `_` | Empty/Invalid fallback |

Sources: [src/rename/safe_name.rs:10-53](), [src/rename/safe_name.rs:68-147]()

## Relationship to Renaming Pipeline

The `CollisionResolver` is instantiated once per file and updated via the `commit` method whenever a symbol is successfully renamed. This ensures that subsequent renaming operations in the same file respect the newly assigned names.

```mermaid
sequenceDiagram
    participant R as Renamer
    participant CR as CollisionResolver
    participant LLM as LLM Provider

    R->>LLM: Request name for "a"
    LLM-->>R: Suggests "count"
    R->>CR: collides("count", scope_id)
    CR-->>R: false
    R->>CR: commit("count", scope_id)
    Note over CR: Update name_scopes with new enter index
```

Sources: [src/rename/collision.rs:211-218]()

---

# Page: LLM Renamer and Prompt Design

# LLM Renamer and Prompt Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llm/ladder.rs](src/llm/ladder.rs)
- [src/llm/renamer.rs](src/llm/renamer.rs)

</details>



The `LlmRenamer` serves as the primary bridge between the synchronous code transformation engine and the asynchronous LLM provider layer. It implements the `Renamer` trait, allowing the symbol walker to request descriptive names for obfuscated identifiers based on their surrounding code context.

## LlmRenamer Implementation

The `LlmRenamer` structure encapsulates an `Arc<Ladder>` for LLM communication and a `tokio::runtime::Handle` to bridge the synchronous walker to the asynchronous network calls [src/llm/renamer.rs:19-22]().

Because the `Renamer` trait is synchronous, `LlmRenamer` uses `Handle::block_on` to execute the async `Ladder::call` [src/llm/renamer.rs:54-56](). This requires the renamer to be invoked from a non-async thread (e.g., via `spawn_blocking`) to avoid panicking the Tokio runtime [src/llm/renamer.rs:14-18]().

### Data Flow: Sync to Async Bridge

```mermaid
flowchart TD
    subgraph "Sync Code Space (Renamer Trait)"
        Walker["Renamer::rename_all_identifiers"] -- "Calls" --> LlmRenamer["LlmRenamer::rename(original, context)"]
    end

    subgraph "Async Network Space (Ladder)"
        LlmRenamer -- "runtime.block_on()" --> Ladder["Ladder::call(system, user, schema)"]
        Ladder -- "Probe/Lock" --> Strategy["JsonStrategy::call"]
        Strategy -- "HTTP Request" --> LLM["LLM API (OpenAI/Anthropic/etc)"]
    end

    LLM -- "JSON Response" --> Strategy
    Strategy -- "Result<Value, StrategyError>" --> Ladder
    Ladder -- "Result" --> LlmRenamer
    LlmRenamer -- "String (New Name)" --> Walker
```
Sources: [src/llm/renamer.rs:30-57](), [src/llm/ladder.rs:45-50]()

## Prompt Design

Humanify uses a two-part prompt structure (System and User) to guide the LLM toward generating high-quality identifier names.

### System Prompt
The system prompt establishes the LLM's persona and primary directive:
> "You are a senior software engineer reviewing minified or obfuscated JavaScript. Your job is to assign a single descriptive identifier name based on how the variable is used in the surrounding code. Return JSON only." [src/llm/renamer.rs:9]()

### User Prompt
The user prompt provides the specific context for the identifier being renamed. It includes the original name and a Markdown-fenced block of the surrounding code [src/llm/renamer.rs:36-38](). The prompt enforces several naming rules:
*   **Format**: `camelCase` for variables/functions, `PascalCase` for classes.
*   **Characters**: ASCII letters, digits, and underscores; must start with a letter/underscore.
*   **Constraints**: Avoid JavaScript reserved words.
*   **Identity**: If the current name is already meaningful, it should remain unchanged.

Sources: [src/llm/renamer.rs:9](), [src/llm/renamer.rs:36-38]()

## JSON Schema Enforcement

To ensure the LLM response is programmatically parseable, `LlmRenamer` defines a strict JSON schema that is passed to the `Ladder`. The schema requires an object with a single mandatory property: `name` [src/llm/renamer.rs:40-52]().

| Property | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `name` | `string` | minLength: 1, maxLength: 64 | The replacement identifier name. |

Sources: [src/llm/renamer.rs:40-52]()

## Fallback and Error Handling

`LlmRenamer` is designed to be resilient to LLM failures. If a call fails or returns invalid data, the system falls back to the original identifier name to ensure the code remains valid, even if it remains minified.

### Failure Scenarios

| Scenario | Logic | Result |
| :--- | :--- | :--- |
| **Empty Input** | Short-circuits before LLM call [src/llm/renamer.rs:32-34](). | Returns `""` |
| **Network/API Error** | Catches `Ladder` error and logs to stderr [src/llm/renamer.rs:74-77](). | Returns `original` |
| **Invalid JSON** | Response missing `name` key or `name` is not a string [src/llm/renamer.rs:66-72](). | Returns `original` |
| **Empty/Whitespace** | Trims response; if empty, rejects it [src/llm/renamer.rs:60-64](). | Returns `original` |

### The Ladder Mechanism

The `Ladder` manages multiple `JsonStrategy` implementations. It provides two main execution paths:
1.  **Probing**: When no strategy is "locked," it tries strategies in order. If one returns `NotSupported`, it is marked as `dead` and skipped in future calls [src/llm/ladder.rs:84-114]().
2.  **Locked Path**: Once a strategy succeeds, the `Ladder` "locks" to it for performance. If the locked strategy later fails with `NotSupported`, the lock is cleared and the ladder re-probes [src/llm/ladder.rs:51-77]().

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> Probing : call()
    Probing --> Locked : Strategy Succeeded
    Probing --> DeadSet : Strategy NotSupported
    Locked --> Locked : Success
    Locked --> Unlocked : NotSupported (Clear Lock)
    Probing --> TransientError : Network/Rate Limit
```
Sources: [src/llm/ladder.rs:45-121](), [src/llm/renamer.rs:58-78]()

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llm/anthropic.rs](src/llm/anthropic.rs)
- [src/llm/http.rs](src/llm/http.rs)
- [src/llm/ladder.rs](src/llm/ladder.rs)
- [src/llm/mod.rs](src/llm/mod.rs)
- [src/llm/openai_compat.rs](src/llm/openai_compat.rs)

</details>



The **LLM Provider Layer** is responsible for abstracting various Large Language Model (LLM) APIs into a unified interface for requesting structured JSON data. It manages the complexities of different provider-specific formats, error handling, and fallback logic to ensure the `LlmRenamer` receives valid identifier suggestions regardless of the underlying model's capabilities.

### JsonStrategy Trait

The core of the provider layer is the `JsonStrategy` trait. This trait defines a common interface for sending a prompt (consisting of system and user messages) and a JSON schema to an LLM, expecting a parsed `serde_json::Value` in return.

[src/llm/mod.rs:18-26]()

| Method | Description |
| :--- | :--- |
| `call` | An async function that takes `system`, `user`, and `schema` and returns a `Result<Value, StrategyError>`. |
| `name` | Returns a static string identifier used for logging and CLI flag matching. |

**Sources:** [src/llm/mod.rs:18-26]()

---

### Concrete Implementations

Humanify provides several implementations of `JsonStrategy` to handle different provider requirements and varying levels of "JSON Mode" support.

#### OpenAI-Compatible Strategies
These strategies target the OpenAI Chat Completions API format, used by OpenAI, Gemini, Ollama, and others.

*   **`OpenAIJsonSchema`**: Uses the native `response_format: { "type": "json_schema" }` with `strict: true`. This is the most reliable method for providers that support it. [src/llm/openai_compat.rs:24-82]()
*   **`ForcedToolCall`**: Forces the model to use a specific tool (function calling) named `humanify_response`. The JSON schema is passed as the function's parameters. [src/llm/openai_compat.rs:86-130]()
*   **`ToolCallAndPrompt`**: Similar to `ForcedToolCall`, but adds an explicit "nudge" in the system prompt (`TOOL_NUDGE`) to encourage the model to use the tool correctly. [src/llm/openai_compat.rs:134-179]()
*   **`PromptToJson`**: A fallback strategy that injects the JSON schema directly into the system prompt (`JSON_INSTRUCTION`) and asks for raw JSON in the response body. It includes a regex-based parser to extract JSON from markdown fences if necessary. [src/llm/openai_compat.rs:183-237]()

#### Anthropic-Specific Strategies
Anthropic models use a different API structure (Messages API) and specific header requirements.

*   **`AnthropicNativeJsonSchema`**: Uses Anthropic's structured outputs beta (`output_format`). It requires specific beta headers (`structured-outputs-2025-11-13`). [src/llm/anthropic.rs:48-112]()
*   **`AnthropicToolCallAndPrompt`**: The default for Anthropic; it uses tool use (function calling) combined with a system prompt nudge (`ANTHROPIC_TOOL_NUDGE`). [src/llm/anthropic.rs:116-181]()

**Sources:** [src/llm/openai_compat.rs:10-15](), [src/llm/openai_compat.rs:48-237](), [src/llm/anthropic.rs:14-17](), [src/llm/anthropic.rs:72-181]()

---

### The Ladder Fallback Mechanism

The `Ladder` class manages a prioritized list of `JsonStrategy` objects. It is designed to find the "highest quality" JSON mode supported by a specific model/provider combination and "lock" onto it for subsequent requests.

#### Strategy Selection Flow
The following diagram illustrates how the `Ladder` bridges the high-level `LlmRenamer` request to specific API implementations.

**Diagram: Ladder Strategy Resolution**
```mermaid
graph TD
    subgraph "Code Entity Space"
        LR["LlmRenamer"]
        LAD["Ladder"]
        STRAT["JsonStrategy (Trait)"]
    end

    subgraph "Natural Language Space"
        OJS["OpenAIJsonSchema"]
        FTC["ForcedToolCall"]
        PTJ["PromptToJson"]
    end

    LR -- "call(system, user, schema)" --> LAD
    LAD -- "1. Try" --> OJS
    OJS -- "StrategyError::NotSupported" --> LAD
    LAD -- "2. Try" --> FTC
    FTC -- "Ok(Value)" --> LAD
    LAD -- "Lock Index" --> LAD
    LAD -- "Return Result" --> LR

    OJS -.-> STRAT
    FTC -.-> STRAT
    PTJ -.-> STRAT
```

#### Key Behaviors
1.  **Locking**: Once a strategy returns `Ok`, the `Ladder` stores its index in an `AtomicUsize` named `locked`. Subsequent calls skip the probing phase and go directly to this strategy. [src/llm/ladder.rs:51-77]()
2.  **Probing**: If no strategy is locked, the `Ladder` iterates through the list. If a strategy returns `StrategyError::NotSupported`, it is marked as `dead` (using a bitmask) and skipped in all future attempts. [src/llm/ladder.rs:84-121]()
3.  **Error Handling**: `StrategyError::Transient` (like rate limits or timeouts) does **not** trigger a fallback or mark a strategy as dead; the error is propagated so the caller can retry. [src/llm/ladder.rs:109-112]()

**Sources:** [src/llm/ladder.rs:11-15](), [src/llm/ladder.rs:51-121]()

---

### HttpClient and Error Classification

The `HttpClient` wraps `reqwest` and provides a specialized `post_json` method that handles API authentication and error categorization via `classify_error`. [src/llm/http.rs:23-69]()

#### Error Types
Errors are categorized into the `StrategyError` enum:
*   **`NotSupported(String)`**: The provider explicitly rejected the specific JSON mode (e.g., "unsupported parameter: response_format"). This triggers the `Ladder` to try the next strategy. [src/llm/http.rs:78-80]()
*   **`Transient(anyhow::Error)`**: Network issues, 5xx server errors, rate limits (429), or authentication failures (401). These are considered retriable or fatal to the whole process. [src/llm/http.rs:81-83]()

#### Classification Logic
`classify_error` inspects both the HTTP status code and the response body to distinguish between "this model can't do JSON mode" and "the server is down".

**Diagram: Error Classification Data Flow**
```mermaid
graph TD
    subgraph "HttpClient::post_json"
        RESP["Response (Status + Body)"]
        CE["classify_error()"]
    end

    subgraph "Classification Logic"
        S500["Status >= 500?"]
        S429["Status == 429?"]
        S4XX["Status 400-499?"]
        EX["extract_error_fields()"]
    end

    RESP --> CE
    CE --> S500 -- "Yes" --> TRANS["StrategyError::Transient"]
    CE --> S429 -- "Yes" --> TRANS
    CE --> S4XX -- "Yes" --> EX
    EX -- "Contains 'unsupported parameter'?" --> NS["StrategyError::NotSupported"]
    EX -- "Contains 'tool_choice invalid'?" --> NS
    EX -- "Default" --> TRANS
```

The logic specifically looks for provider-specific error strings like `"response_format"`, `"tool_choice"`, and `"unsupported parameter"` to identify when a fallback is required. [src/llm/http.rs:171-218]()

**Sources:** [src/llm/http.rs:23-29](), [src/llm/http.rs:78-83](), [src/llm/http.rs:155-218]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_smoke.rs](tests/cli_smoke.rs)
- [tests/common/mod.rs](tests/common/mod.rs)

</details>



This page provides an overview of the testing infrastructure and methodologies used in the Humanify project. It explains the multi-layered approach to validating JavaScript de-minification, ranging from unit-level AST transformations to LLM-judged end-to-end scenarios. For specific information about the automated judging system, see [E2E Tests](#5.1). For details on CLI validation and internal logic mocking, see [Unit and Smoke Tests](#5.2).

## Testing Architecture

The Humanify project employs a multi-layered testing approach to ensure that the deobfuscation system works correctly across different LLM providers and with various JavaScript inputs.

### Code to Natural Language Mapping
The following diagram illustrates how internal code entities bridge the gap between raw source code and the natural language assessments provided by LLMs during testing.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Verdict["Verdict: EXCELLENT | GOOD | GIBBERISH | MINIFIED"]
        SystemPrompt["JUDGE_SYSTEM Instructions"]
    end

    subgraph "Code Entity Space"
        DSL["tests/common/mod.rs: DSL Helpers"]
        Judge["judge_with function"]
        LlmRenamer["LlmRenamer Struct"]
        Strategy["JsonStrategy Trait"]
        Binary["humanify CLI Binary"]
    end

    Binary -- "generates" --> JS[JavaScript Output]
    JS -- "input to" --> Judge
    SystemPrompt -- "configures" --> Judge
    Judge -- "uses" --> Strategy
    Strategy -- "returns" --> Verdict
    DSL -- "orchestrates" --> Binary
    DSL -- "calls" --> Judge
```
Sources: [tests/common/mod.rs:23-58](), [tests/common/mod.rs:162-180](), [tests/common/mod.rs:4-11]()

## Test Types

### Unit Tests
Unit tests validate individual components of the Humanify system, such as the `Renamer` logic and the `CollisionResolver`. A specialized `ScriptedStrategy` allows for deterministic testing of the `LlmRenamer` by mocking LLM responses without making network calls. For details, see [Unit and Smoke Tests](#5.2).

### CLI Smoke Tests
These tests use `assert_cmd` to invoke the `humanify` binary as a child process. They verify that CLI flags like `--verbose` and `--progress` correctly report status to `stderr` and that the binary handles unreachable providers gracefully by returning identity output.
Sources: [tests/cli_smoke.rs:11-23](), [tests/cli_smoke.rs:34-51]()

### End-to-End (E2E) Tests
E2E tests validate the complete flow by running the CLI on minified fixtures and using a "Judge" LLM to verify that the output is human-readable. The project uses a `Given-When-Then` DSL to structure these tests.

```mermaid
sequenceDiagram
    participant DSL as "E2E DSL"
    participant CLI as "humanify binary"
    participant Provider as "LLM Provider (e.g. OpenAI)"
    participant Judge as "LLM Judge (e.g. Qwen via Ollama)"
    
    DSL->>Judge: judge_says_minified(fixture)
    Judge-->>DSL: Verdict: MINIFIED
    DSL->>CLI: when(humanify().openai()...)
    CLI->>Provider: Request Renames
    Provider-->>CLI: JSON Names
    CLI-->>DSL: Unminified JS
    DSL->>Judge: judge_with(unminified_js)
    Judge-->>DSL: Verdict: EXCELLENT
    DSL->>DSL: then_judge_says_one_of(["EXCELLENT", "GOOD"])
```
Sources: [tests/common/mod.rs:4-11](), [tests/common/mod.rs:162-211]()

## Readability Assessment (The Judge)

A key aspect of the testing approach is the automated assessment of code readability. The system uses a `JudgeConfig` to define a separate LLM instance that evaluates the quality of the transformations.

| Verdict | Description |
|--------|-------------|
| **EXCELLENT** | Every identifier reads like normal, descriptive code. |
| **GOOD** | Most identifiers are descriptive; a few are vague but plausible. |
| **GIBBERISH** | Identifiers are sensible English but logically wrong (hallucinations). |
| **MINIFIED** | Identifiers are single letters or random-looking. |

Sources: [tests/common/mod.rs:25-29](), [tests/common/mod.rs:64-76]()

### Judge Implementation
The judge is implemented via the `judge_with` function, which wraps a `JsonStrategy` to enforce a specific JSON schema on the judge's response. It includes a retry mechanism with exponential backoff (starting at 5 seconds) to handle transient `429 Too Many Requests` errors from free-tier providers during CI.
Sources: [tests/common/mod.rs:162-180](), [tests/common/mod.rs:186-206]()

## Continuous Integration

Humanify uses GitHub Actions to run per-provider E2E workflows. Because some tests depend on local inference, the CI environment includes an `Ollama` setup to run the `qwen3.5:4b` model as a judge.

```mermaid
flowchart LR
    subgraph "CI Pipeline"
        CargoTest["cargo test"]
        Ollama["Ollama Service"]
        
        CargoTest -- "Spawns" --> CLI["humanify binary"]
        CLI -- "Network" --> CloudLLM["Cloud Provider (Anthropic/OpenAI)"]
        CargoTest -- "Validates" --> Ollama
    end
```
Sources: [tests/common/mod.rs:99-109](), [tests/common/mod.rs:78-81]()

## Test Fixtures

The testing infrastructure uses fixture files located in the `fixtures/` directory. These are typically minified JavaScript files that the `LlmRenamer` must transform into descriptive code. The DSL uses these via the `given("fixtures/...")` helper.
Sources: [tests/common/mod.rs:5]()

---

# Page: E2E Tests

# E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-ollama-judge/action.yml](.github/actions/setup-ollama-judge/action.yml)
- [.github/workflows/e2e-judge.yml](.github/workflows/e2e-judge.yml)
- [tests/common/mod.rs](tests/common/mod.rs)
- [tests/e2e_anthropic.rs](tests/e2e_anthropic.rs)
- [tests/e2e_gemini.rs](tests/e2e_gemini.rs)
- [tests/e2e_judge.rs](tests/e2e_judge.rs)
- [tests/e2e_ollama.rs](tests/e2e_ollama.rs)
- [tests/e2e_openai.rs](tests/e2e_openai.rs)
- [tests/e2e_openrouter.rs](tests/e2e_openrouter.rs)

</details>



This document covers the end-to-end (E2E) testing infrastructure for Humanify. Unlike unit tests, these tests invoke the compiled `humanify` binary as a child process and use an LLM "judge" to verify that the resulting code is human-readable.

## Overview

The E2E tests verify the entire transformation pipeline: from parsing minified JavaScript to LLM-assisted renaming and final code generation. To ensure objective results, the tests use a "Judge" (typically a local Ollama instance or a hosted API) to provide a verdict on code quality.

```mermaid
flowchart TD
    subgraph "Test Execution (tests/common/mod.rs)"
        DSL["Given-When-Then DSL"]
        Judge["LLM Judge (JudgeConfig)"]
        Binary["humanify binary (Command)"]
    end

    subgraph "Natural Language Space"
        Verdict["Verdict: EXCELLENT | GOOD | GIBBERISH | MINIFIED"]
        SystemPrompt["JUDGE_SYSTEM Prompt"]
    end

    subgraph "Code Entity Space"
        Fixture["fixtures/example.min.js"]
        Output["Humanified Output"]
    end

    DSL -- "invokes" --> Binary
    Binary -- "processes" --> Fixture
    Binary -- "produces" --> Output
    Output -- "evaluated by" --> Judge
    Judge -- "uses" --> SystemPrompt
    Judge -- "returns" --> Verdict
    DSL -- "asserts" --> Verdict
```

Sources: [tests/common/mod.rs:2-15](), [tests/common/mod.rs:23-58](), [tests/common/mod.rs:213-248]()

## The Given-When-Then DSL

E2E tests are written using a fluent DSL defined in `tests/common/mod.rs`. This abstraction handles the complexity of child process management, temporary file I/O, and LLM judge communication.

### Key Components

*   **`given(path)`**: Sets the input fixture file [tests/common/mod.rs:213-219]().
*   **`judged_by(config)`**: Configures which LLM provider acts as the judge [tests/common/mod.rs:226-229]().
*   **`judge_says_minified()`**: A pre-check to ensure the input fixture is actually seen as minified by the judge [tests/common/mod.rs:231-237]().
*   **`when(command)`**: Executes the `humanify` binary with specific provider arguments [tests/common/mod.rs:240-248]().
*   **`then_judge_says_one_of(verdicts)`**: Asserts that the final output receives an acceptable verdict (e.g., "EXCELLENT" or "GOOD") [tests/common/mod.rs:250-264]().

### Example Test Case
```rust
#[tokio::test]
#[ignore]
async fn unminifies_example_file_with_openai() {
    given("fixtures/example.min.js")
        .judged_by(JudgeConfig::openai("gpt-5-mini"))
        .judge_says_minified().await
        .when(humanify().openai().model("gpt-5-mini")).await
        .then_judge_says_one_of(&["EXCELLENT", "GOOD"]).await;
}
```
Sources: [tests/e2e_openai.rs:7-15](), [tests/common/mod.rs:4-11]()

## The LLM Judge

The judge is an LLM prompted to act as a code-readability expert. It receives the JavaScript source and must return a JSON object containing a single `verdict`.

### Verdict Categories
| Verdict | Description |
| :--- | :--- |
| `EXCELLENT` | Every identifier is normal and descriptive. |
| `GOOD` | Most identifiers are descriptive; some are vague but plausible. |
| `GIBBERISH` | Identifiers are sensible English but nonsensical for the logic (hallucinations). |
| `MINIFIED` | Identifiers are single letters or random-looking strings. |

Sources: [tests/common/mod.rs:23-29](), [tests/common/mod.rs:64-76]()

### Judge Implementation
The `judge_with` function handles the request to the LLM. It uses the `JsonStrategy` trait to communicate with providers like OpenAI or Anthropic [tests/common/mod.rs:162-180]().

#### Retry Logic and Transient Errors
To handle rate-limiting (HTTP 429) or connection issues during CI, the judge implements a retry loop with exponential backoff:
*   **Initial Backoff**: 5 seconds.
*   **Max Retries**: 4 attempts (up to 60s delay).
*   **Error Handling**: Only `StrategyError::Transient` triggers a retry; hard failures (like invalid JSON) return immediately [tests/common/mod.rs:186-206]().

## Binary Invocation

The `humanify()` function in the DSL initializes a `Command` wrapper. When `.await` is called on the `when()` step, the following occurs:
1.  A temporary directory is created for the output.
2.  The `humanify` binary is located (via `env!("CARGO_BIN_EXE_humanify")`).
3.  The binary is spawned as a child process with the provided arguments (e.g., `openai --model gpt-5-mini`).
4.  The output is read from the temporary file for the judge to evaluate.

Sources: [tests/common/mod.rs:326-340](), [tests/common/mod.rs:457-485]()

## CI/CD and Ollama Integration

For local testing and specific CI runs, Humanify uses **Ollama** with the `qwen3.5:4b` model as a judge. This avoids external API costs and latency for basic validation.

```mermaid
sequenceDiagram
    participant CI as GitHub Action (e2e-judge.yml)
    participant Ollama as Ollama Server
    participant Test as cargo test --test e2e_judge

    CI->>Ollama: setup-ollama-judge action
    Ollama->>Ollama: pull qwen3.5:4b
    Ollama->>Ollama: Warm up model (load into VRAM/RAM)
    CI->>Test: Run tests
    Test->>Ollama: POST /v1/chat/completions (Judge Request)
    Ollama-->>Test: JSON Verdict
    Test->>CI: Result (Pass/Fail)
```

Sources: [.github/actions/setup-ollama-judge/action.yml:1-41](), [.github/workflows/e2e-judge.yml:22-28](), [tests/common/mod.rs:99-109]()

### Model Warm-up
Because CPU-only CI runners are slow, the `setup-ollama-judge` action performs a "warm-up" inference. This ensures the model is fully loaded into memory before the test's HTTP timeout (configured at 1800s for Ollama) starts ticking.

Sources: [.github/actions/setup-ollama-judge/action.yml:31-41](), [tests/common/mod.rs:107-108]()

## Test Files

| File | Purpose |
| :--- | :--- |
| `tests/e2e_openai.rs` | Tests the `openai` subcommand and API integration [tests/e2e_openai.rs:1-16](). |
| `tests/e2e_anthropic.rs` | Tests the `anthropic` subcommand [tests/e2e_anthropic.rs:1-16](). |
| `tests/e2e_gemini.rs` | Tests the `gemini` subcommand [tests/e2e_gemini.rs:1-16](). |
| `tests/e2e_ollama.rs` | Tests local inference using `gemma3:4b` [tests/e2e_ollama.rs:1-15](). |
| `tests/e2e_judge.rs` | Sanity checks for the judge itself to prevent prompt regression [tests/e2e_judge.rs:1-4](). |

---

# Page: Unit and Smoke Tests

# Unit and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llm/test_dsl.rs](src/llm/test_dsl.rs)
- [src/pipe.rs](src/pipe.rs)
- [src/rename/test_dsl.rs](src/rename/test_dsl.rs)
- [tests/cli_smoke.rs](tests/cli_smoke.rs)

</details>



## Purpose and Scope

This page documents the testing infrastructure for Humanify's Rust-based core, focusing on CLI smoke tests, the Rename Engine's Domain Specific Language (DSL) for unit testing, and the LLM mocking framework. These tests ensure the reliability of the unminification pipeline without requiring active LLM API connections for every test run.

## CLI Smoke Tests

CLI smoke tests verify the `humanify` binary's behavior using `assert_cmd`. These tests focus on command-line argument parsing, input/output handling, and UI feedback (verbose/progress outputs) rather than the quality of LLM renames.

### Offline Identity Verification
The system ensures that if an LLM provider is unreachable (e.g., due to a `Transient` error), the walker gracefully returns the original names, resulting in an "identity" transformation where the output matches the input [tests/cli_smoke.rs:4-7]().

```mermaid
flowchart LR
    subgraph "CLI Execution Flow"
        Input["stdin: 'const x = 1;'"] --> Cmd["Command::cargo_bin('humanify')"]
        Cmd --> Args["Args: gemini --base-url http://127.0.0.1:1"]
        Args --> Execution["Walker Execution"]
        Execution --> Error["Transient Error (Unreachable)"]
        Error --> Identity["Return Original Name"]
        Identity --> Output["stdout: 'const x = 1;'"]
    end
```
Sources: [tests/cli_smoke.rs:7-27]()

### Verbose and Progress Output
The CLI provides detailed feedback when flags are enabled:
*   **`--verbose`**: Reports the resolved configuration (provider, model, context size) and individual renaming steps to `stderr`. It explicitly masks sensitive data like API keys [tests/cli_smoke.rs:30-78]().
*   **`--progress`**: Writes plain snapshots (e.g., `[==>---] 1/2 identifiers`) to `stderr` when redirected, ensuring no carriage returns (`\r`) interfere with logs [tests/cli_smoke.rs:81-112]().

Sources: [tests/cli_smoke.rs:30-112]()

## Rename Engine Unit Test DSL

To test the `rename_all_identifiers` logic and scope-aware collision resolution without an LLM, Humanify uses a suite of mock renamers that implement the `Renamer` trait.

### Mock Renamer Types
| Renamer | Logic | Use Case |
|:---|:---|:---|
| `FixedRenamer` | Always returns a specific string | Simple substitution testing [src/rename/test_dsl.rs:7-12]() |
| `QueueRenamer` | Returns names from a `VecDeque` in order | Testing sequential renaming [src/rename/test_dsl.rs:14-19]() |
| `SuffixRenamer`| Appends a suffix to the original name | Verifying which identifiers are visited [src/rename/test_dsl.rs:21-26]() |
| `MapRenamer`   | Uses a `HashMap` lookup | Order-independent scope/collision testing [src/rename/test_dsl.rs:38-46]() |
| `RecordingRenamer`| Logs `(original, surrounding)` pairs | Verifying context window extraction [src/rename/test_dsl.rs:48-78]() |

### Scenario Builder
The `ScenarioBuilder` provides a fluent API for defining a source string and asserting on its transformed output.

```mermaid
sequenceDiagram
    participant T as Test
    participant SB as ScenarioBuilder
    participant R as Renamer (Mock)
    participant E as rename_all_identifiers

    T->>SB: scenario("const x = 1")
    T->>SB: with_context_size(100)
    T->>SB: renamed_with(suffix("_new"))
    SB->>E: call with source & mock
    E->>R: rename("x", "const x = 1")
    R-->>E: "x_new"
    E-->>SB: "const x_new = 1;"
    SB-->>T: RenamedScenario
    T->>T: yields("const x_new = 1;")
```
Sources: [src/rename/test_dsl.rs:114-175]()

## LLM Test DSL and ScriptedStrategy

For testing the `Ladder` and `JsonStrategy` implementations, the `ScriptedStrategy` allows developers to mock LLM responses, including successes and specific error types.

### ScriptedResponse Variants
*   **`Ok(Value)`**: Returns a successful JSON response [src/llm/test_dsl.rs:14-14]().
*   **`NotSupported(String)`**: Simulates a strategy that cannot handle the request (e.g., JSON mode not available), triggering a `Ladder` fallback [src/llm/test_dsl.rs:15-15]().
*   **`Transient(String)`**: Simulates a network or rate-limit error that should be retried or result in an identity rename [src/llm/test_dsl.rs:16-16]().

### Ladder Testing
The `LadderBuilder` and `LadderOutcome` classes facilitate testing the fallback logic across multiple strategies. It can assert that a ladder "locks" to a specific strategy after a success or that it correctly iterates through all strategies before failing [src/llm/test_dsl.rs:109-214]().

```mermaid
flowchart TD
    subgraph "LLM Mocking Architecture"
        LS[("Ladder (System Under Test)")]
        SS1["ScriptedStrategy A (NotSupported)"]
        SS2["ScriptedStrategy B (Ok)"]
        
        LS --> SS1
        SS1 -- "Fallback" --> SS2
        SS2 -- "Success" --> Outcome["LadderOutcome"]
        
        Outcome -- "Assert" --> LockCheck["locks_to('B')"]
        Outcome -- "Assert" --> CountCheck["each_called([('A', 1), ('B', 1)])"]
    end
```
Sources: [src/llm/test_dsl.rs:49-77](), [src/llm/test_dsl.rs:150-214]()

## File I/O Tests
The `pipe` module includes unit tests for `read_input` and `write_output`, ensuring that the system handles stdin, file paths, and UTF-8 validation errors correctly [src/pipe.rs:26-76]().

Sources: [src/pipe.rs:4-24](), [src/pipe.rs:34-76]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)

</details>



This document provides a comprehensive guide for developers who want to contribute to or modify the Humanify JavaScript deobfuscation system. Humanify is a Rust-based tool that leverages the `oxc` ecosystem for high-performance AST manipulation and integrates with various LLM providers for intelligent identifier renaming.

## Development Environment Setup

Humanify is built with Rust. You will need the standard Rust toolchain to build and test the project.

### Prerequisites

- Rust (latest stable version)
- Cargo (Rust package manager)
- Git

### Getting Started

1. Clone the repository.
2. Build the project using Cargo: `cargo build`.
3. Set up environment variables for the LLM providers you intend to use (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).

```mermaid
flowchart LR
    subgraph "Initial Setup"
        Clone["git clone"] --> Build["cargo build"]
        Build --> EnvSetup["Set API Keys"]
    end
    
    subgraph "Development Cycle"
        Code["Edit .rs files"] --> Test["cargo test"]
        Test --> Run["cargo run -- ..."]
        Run --> Code
    end
    
    EnvSetup --> Code
```

Sources: [Cargo.toml:1-4](), [.gitignore:1-2]()

## Project Structure and Dependencies

Humanify is organized as a single Rust crate. It relies heavily on the `oxc` suite of tools for JavaScript processing and `reqwest` for API communication.

### Core Dependencies

| Library | Role in Humanify |
|---------|------------------|
| `oxc_ast`, `oxc_parser` | Parsing JavaScript into a typed Abstract Syntax Tree |
| `oxc_semantic` | Scope analysis and symbol table generation |
| `oxc_codegen` | Converting the transformed AST back into JavaScript string |
| `clap` | Command-line argument parsing and provider subcommands |
| `reqwest`, `tokio` | Asynchronous HTTP networking for LLM requests |

```mermaid
flowchart TB
    subgraph "External Ecosystems"
        OXC["oxc_* crates"] -- "AST/Semantic" --> Core["humanify core"]
        Reqwest["reqwest/tokio"] -- "Async I/O" --> LLM["LLM Providers"]
    end

    subgraph "Internal Modules"
        Core -- "Symbol IDs" --> Renamer["renamer.rs"]
        Renamer -- "Prompts" --> Ladder["ladder.rs"]
        Ladder -- "JSON" --> Strategy["strategy/"]
    end
```

Sources: [Cargo.toml:6-23]()

## CI/CD Workflows

Humanify uses GitHub Actions to ensure code quality and automate the release process. The primary workflows are defined in `.github/workflows/`.

### Continuous Integration (CI)
The main CI workflow triggers on every push to `main` and all pull requests. It performs formatting checks, linting with Clippy, and executes the unit/smoke test suite.

For details, see [CI/CD](#6.1).

### Release Process
The release workflow is triggered by Git tags (e.g., `v3.1.1`). It cross-compiles the `humanify` binary for multiple targets (Linux, macOS, Windows) and creates a GitHub Release with the attached artifacts.

For details, see [Dependency Management and Release](#6.2).

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        Push["git push"] --> CI["ci.yml"]
        Tag["git tag v*"] --> Release["release.yml"]
    end

    subgraph "CI Steps"
        CI --> Fmt["cargo fmt --check"]
        CI --> Clippy["cargo clippy"]
        CI --> Test["cargo test"]
    end

    subgraph "Release Steps"
        Release --> Matrix["Build Matrix (x86/arm64)"]
        Matrix --> Pack["Package (.tar.gz / .zip)"]
        Pack --> GH["GitHub Release Artifacts"]
    end
```

Sources: [.github/workflows/ci.yml:1-34](), [.github/workflows/release.yml:1-120]()

## Testing Strategy

Humanify employs a multi-tiered testing strategy:

1.  **Unit Tests**: Located within the `src/` modules, testing specific logic like `CollisionResolver`.
2.  **Smoke Tests**: Validating CLI behavior using `assert_cmd`.
3.  **End-to-End (E2E) Tests**: Complex tests that invoke the binary against real or mocked LLM providers to verify the full transformation pipeline.

For details on writing and running tests, see [Testing](#5).

Sources: [Cargo.toml:25-28](), [.github/workflows/ci.yml:32-33]()

## Adding a New LLM Provider

To add a new LLM provider to Humanify, you generally need to:

1.  **Define the Command**: Add a new subcommand to the CLI in `src/main.rs`.
2.  **Implement ProviderKind**: Add the provider to the `ProviderKind` enum.
3.  **Configure Strategy**: Determine if the provider uses standard OpenAI JSON schemas or requires a custom `JsonStrategy` (e.g., Tool Calling).
4.  **Add E2E Workflow**: Create a new GitHub Action workflow in `.github/workflows/` to verify the provider integration.

For details on the provider layer, see [LLM Provider Layer](#4.3).

Sources: [Cargo.toml:19-21]()

---

# Page: CI/CD

# CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-ollama-judge/action.yml](.github/actions/setup-ollama-judge/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-anthropic.yml](.github/workflows/e2e-anthropic.yml)
- [.github/workflows/e2e-gemini.yml](.github/workflows/e2e-gemini.yml)
- [.github/workflows/e2e-ollama.yml](.github/workflows/e2e-ollama.yml)
- [.github/workflows/e2e-openai.yml](.github/workflows/e2e-openai.yml)
- [.github/workflows/e2e-openrouter.yml](.github/workflows/e2e-openrouter.yml)
- [.github/workflows/e2e-requesty.yml](.github/workflows/e2e-requesty.yml)
- [tests/e2e_ollama.rs](tests/e2e_ollama.rs)

</details>



This document details the continuous integration (CI) and testing pipeline for the Humanify Rust codebase. The system uses GitHub Actions to verify code quality, perform unit testing, and execute end-to-end (E2E) de-minification tests across multiple LLM providers.

## CI/CD Architecture Overview

Humanify implements a modular CI setup. The core logic is verified in a central `CI` workflow, while provider-specific E2E tests are split into dedicated workflows to manage API secrets and execution triggers.

```mermaid
flowchart TD
    subgraph "Main CI"
        CI_WF["ci.yml"] --> Fmt["cargo fmt"]
        CI_WF --> Clippy["cargo clippy"]
        CI_WF --> UnitTests["cargo test (Unit)"]
    end

    subgraph "E2E Provider Workflows"
        E2E_Ollama["e2e-ollama.yml"]
        E2E_Gemini["e2e-gemini.yml"]
        E2E_OpenAI["e2e-openai.yml (Labeled)"]
        E2E_Anthropic["e2e-anthropic.yml (Labeled)"]
        E2E_Router["e2e-openrouter.yml (Labeled)"]
    end

    UnitTests -.-> E2E_Ollama
    UnitTests -.-> E2E_Gemini
```

Sources:
- [.github/workflows/ci.yml:1-34]()
- [.github/workflows/e2e-ollama.yml:1-29]()
- [.github/workflows/e2e-openai.yml:1-28]()

## Main CI Workflow

The `CI` workflow serves as the primary quality gate. It runs on every push to `main` and on all pull requests. It ensures the Rust code follows project standards before any expensive E2E tests are considered.

1.  **Format Check**: Executes `cargo fmt -- --check` to ensure code style consistency [[.github/workflows/ci.yml:24-25]]().
2.  **Linting**: Runs `cargo clippy -- -D warnings` to catch common Rust mistakes and enforce best practices [[.github/workflows/ci.yml:27-30]]().
3.  **Unit Testing**: Runs `cargo test`, which executes all standard unit tests and smoke tests that do not require external API keys [[.github/workflows/ci.yml:32-33]]().

Sources:
- [.github/workflows/ci.yml:1-34]()

## E2E Provider Workflows

Humanify uses LLMs to perform de-minification, and the CI must verify that the integration with various providers remains functional. These tests are categorized by their trigger mechanism.

### Automated E2E Workflows
Workflows for providers that are either free or locally hosted run automatically on every PR:
*   **Ollama**: Uses a local Ollama instance inside the runner. It utilizes the `setup-ollama-judge` composite action to pull `gemma3:4b` (for renaming) and `qwen3.5:4b` (for judging) [[.github/workflows/e2e-ollama.yml:22-28]]().
*   **Gemini**: Runs on `main` and PRs, utilizing the `GEMINI_API_KEY` secret to run `e2e_gemini` tests [[.github/workflows/e2e-gemini.yml:3-27]]().

### Labeled E2E Workflows
To control costs for paid APIs, certain workflows only trigger when a specific label is added to a PR (e.g., `test-openai`, `test-anthropic`, `test-openrouter`, `test-requesty`) [[.github/workflows/e2e-openai.yml:13-15]]().

| Workflow | Test Target | Secret Required |
| :--- | :--- | :--- |
| `e2e-openai.yml` | `cargo test --test e2e_openai` | `OPENAI_API_KEY` |
| `e2e-anthropic.yml` | `cargo test --test e2e_anthropic` | `ANTHROPIC_API_KEY` |
| `e2e-openrouter.yml` | `cargo test --test e2e_openrouter` | `OPENROUTER_API_KEY` |
| `e2e-requesty.yml` | `cargo test --test e2e_requesty` | `REQUESTY_API_KEY` |

Sources:
- [.github/workflows/e2e-ollama.yml:1-29]()
- [.github/workflows/e2e-gemini.yml:1-27]()
- [.github/workflows/e2e-openai.yml:1-28]()
- [.github/workflows/e2e-anthropic.yml:1-28]()
- [.github/workflows/e2e-openrouter.yml:1-28]()
- [.github/workflows/e2e-requesty.yml:1-28]()

## Ollama Judge Setup

The `setup-ollama-judge` action is a composite action that prepares the environment for local E2E testing. This is critical for testing the `ollama` subcommand without external dependencies.

```mermaid
sequenceDiagram
    participant GH as GitHub Runner
    participant Cache as actions/cache
    participant Ollama as Ollama Service

    GH->>Cache: Restore ~/.ollama/models
    GH->>GH: Install Ollama via install.sh
    GH->>Ollama: ollama serve &
    GH->>Ollama: ollama pull gemma3:4b (Renamer)
    GH->>Ollama: ollama pull qwen3.5:4b (Judge)
    GH->>Ollama: Warm up models (curl /v1/chat/completions)
    Note over GH, Ollama: Environment ready for cargo test --test e2e_ollama
```

Key Implementation Details:
*   **Caching**: Models are cached under `~/.ollama/models` to avoid 1GB+ downloads on every run [[.github/actions/setup-ollama-judge/action.yml:7-11]]().
*   **Warming**: The action performs a dummy inference on both the renamer and judge models. This prevents the Rust `HttpClient` from timing out while Ollama loads the model weights into memory during the first actual test request [[.github/actions/setup-ollama-judge/action.yml:31-41]]().

Sources:
- [.github/actions/setup-ollama-judge/action.yml:1-42]()

## E2E Test Execution Logic

The E2E tests follow a "Given-When-Then" pattern defined in `tests/common/mod.rs`. In the context of CI, these tests invoke the compiled `humanify` binary and use a secondary LLM (the "Judge") to evaluate the quality of the output.

Example from `tests/e2e_ollama.rs`:
1.  **Given**: A minified file (e.g., `fixtures/example.min.js`) [[tests/e2e_ollama.rs:8]]().
2.  **When**: The `humanify` binary is executed using the `ollama` provider and a specific model [[tests/e2e_ollama.rs:11]]().
3.  **Then**: The judge LLM analyzes the output and must return a verdict of `EXCELLENT` or `GOOD` [[tests/e2e_ollama.rs:13]]().

Sources:
- [tests/e2e_ollama.rs:1-16]()
- [tests/common/mod.rs:1-100]() (Referenced logic for `given`, `when`, `then`)

## Summary

The CI/CD pipeline ensures that:
1.  **Code Health**: `cargo fmt` and `clippy` maintain Rust code quality.
2.  **Provider Stability**: Dedicated E2E workflows verify that changes to the `Ladder` or `JsonStrategy` do not break integrations with OpenAI, Anthropic, or Gemini.
3.  **Local Verification**: The Ollama workflow allows for full E2E testing of the `Renamer` and `CollisionResolver` logic in a controlled, local environment.

---

# Page: Dependency Management and Release

# Dependency Management and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page documents how the Humanify JavaScript Deobfuscation System manages its Rust-based dependencies and the automated workflow for publishing binary releases. Humanify has transitioned from a Node.js/Babel architecture to a high-performance Rust implementation leveraging the **oxc** ecosystem.

## Overview

Humanify utilizes **Cargo** for dependency management, ensuring reproducible builds through `Cargo.lock`. The core engine is built upon the **oxc** (Oxidizing Compiler) suite, providing high-performance JavaScript parsing and transformation.

```mermaid
flowchart TD
    subgraph "Rust Dependency Management"
        Cargo["Cargo.toml"]
        Lock["Cargo.lock"]
        
        Cargo -->|"Defines"| Deps["External Crates"]
        Lock -->|"Pins"| Versions["Exact Versions"]
        
        Deps --> OXC["oxc ecosystem"]
        Deps --> Async["tokio / reqwest"]
        Deps --> CLI["clap"]
    end
```

Sources: [Cargo.toml:1-24](), [Cargo.lock:1-20]()

## Core Rust Dependencies

The project is structured around the `oxc` project for all AST and semantic operations.

### The oxc Ecosystem
Humanify pins specific versions of the `oxc` crates to ensure stability across the transformation pipeline.

| Crate | Purpose |
| :--- | :--- |
| `oxc_allocator` | Memory management for AST nodes using bump allocation. |
| `oxc_ast` | Abstract Syntax Tree structures for JavaScript/TypeScript. |
| `oxc_parser` | High-speed JavaScript parsing into the AST. |
| `oxc_semantic` | Scope analysis, symbol tables, and reference tracking. |
| `oxc_codegen` | Converting the transformed AST back into JavaScript source code. |
| `oxc_span` | Source mapping and location tracking within the AST. |

Sources: [Cargo.toml:9-17]()

### Infrastructure & LLM Communication
For CLI handling and network-based LLM interactions, the following crates are utilized:

*   **`clap`**: Handles command-line argument parsing and subcommand generation [Cargo.toml:7]().
*   **`tokio`**: Provides the asynchronous runtime for concurrent LLM requests [Cargo.toml:22]().
*   **`reqwest`**: Used for HTTP communication with LLM providers (OpenAI, Anthropic, etc.), configured with `rustls-tls` [Cargo.toml:19]().
*   **`serde` & `serde_json`**: Facilitate structured JSON communication with LLM APIs [Cargo.toml:20-21]().

### Dependency Graph

```mermaid
graph TD
    subgraph "humanify [Binary]"
        CLI["clap"]
        Runtime["tokio"]
        Network["reqwest"]
    end

    subgraph "Transformation Engine"
        Parser["oxc_parser"]
        Semantic["oxc_semantic"]
        CodeGen["oxc_codegen"]
        Alloc["oxc_allocator"]
    end

    CLI --> Parser
    Parser --> Alloc
    Parser --> Semantic
    Semantic --> CodeGen
    Network --> Runtime
```

Sources: [Cargo.toml:6-23]()

## Release Workflow

Humanify uses GitHub Actions to automate the cross-compilation and release of binaries for multiple platforms. The workflow is triggered by version tags (e.g., `v3.1.1`).

### Release Pipeline Stages

1.  **Check**: Runs `cargo fmt`, `cargo clippy`, and `cargo test` to ensure code quality [.github/workflows/release.yml:13-34]().
2.  **Build**: Cross-compiles the `humanify` binary for five target architectures [.github/workflows/release.yml:35-73]().
3.  **Package**: Compresses binaries into `.tar.gz` (Unix) or `.zip` (Windows) archives [.github/workflows/release.yml:75-83]().
4.  **Publish**: Creates a GitHub Release and uploads the artifacts [.github/workflows/release.yml:98-120]().

### Supported Targets
The release workflow targets the following platforms:

| Target | Runner |
| :--- | :--- |
| `x86_64-apple-darwin` | `macos-latest` |
| `aarch64-apple-darwin` | `macos-latest` |
| `x86_64-unknown-linux-gnu` | `ubuntu-latest` |
| `aarch64-unknown-linux-gnu` | `ubuntu-latest` (via cross-compiler) |
| `x86_64-pc-windows-msvc` | `windows-latest` |

Sources: [.github/workflows/release.yml:41-52]()

### Build and Packaging Logic
For Linux ARM64 support, the workflow installs the `gcc-aarch64-linux-gnu` toolchain [.github/workflows/release.yml:64-69]().

```mermaid
flowchart TD
    subgraph "release.yml Workflow"
        Tag["Push v* Tag"] --> Check["Job: check (fmt, clippy, test)"]
        Check --> Build["Job: build (Matrix)"]
        
        subgraph "Build Matrix"
            Linux["Linux x86/ARM"]
            Mac["macOS Intel/Silicon"]
            Win["Windows x64"]
        end
        
        Build --> Package["Compress Artifacts"]
        Package --> GHRelease["Job: release (softprops/action-gh-release)"]
    end
```

Sources: [.github/workflows/release.yml:1-120]()

## Versioning Strategy

The project follows Semantic Versioning (SemVer). The version is managed in `Cargo.toml` [Cargo.toml:3](). 

To release a new version:
1. Update the version in `Cargo.toml`.
2. Commit the change.
3. Create a git tag: `git tag vX.Y.Z`.
4. Push the tag: `git push origin vX.Y.Z`.

The `release.yml` workflow then automatically generates release notes and attaches the compiled binaries [.github/workflows/release.yml:111-119]().

## Development Dependencies

For testing and local development, the following crates are used:
*   **`tempfile`**: Creates temporary directories for CLI integration tests [Cargo.toml:26]().
*   **`assert_cmd`**: Simplifies testing the `humanify` binary by capturing output and status codes [Cargo.toml:27]().

Sources: [Cargo.toml:25-28]()

---

# Page: Glossary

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