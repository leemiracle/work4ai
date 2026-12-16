<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [main.go](main.go)

</details>



Poryscript is a higher-level domain-specific language (DSL) designed to streamline the creation of scripts for Pokémon GBA decompilation projects, such as [pokeemerald](https://github.com/pret/pokeemerald), [pokefirered](https://github.com/pret/pokefirered), and [pokeruby](https://github.com/pret/pokeruby) [README.md:8-8](). It functions as a transpiler that converts Poryscript source (typically `.pory` files) into standard GBA assembly macros (`.inc` files) used by the `as` assembler [README.md:84-87]().

By providing high-level control flow constructs and automated data management, Poryscript eliminates the need for manual label management and the "spaghetti code" often associated with raw GBA scripting.

### Key Advantages
*   **Modern Control Flow**: Support for `if`, `elif`, `else`, `while`, `do...while`, and `switch` statements [README.md:9-9]().
*   **Automated Formatting**: Inline text and movement data with automatic line-break calculation and pixel-width validation [README.md:10-11]().
*   **Map Script Organization**: A dedicated `mapscripts` block for structured map-level logic [README.md:12-12]().
*   **Compile-Time Logic**: Constant evaluation and conditional compilation switches via `poryswitch` [README.md:42-45]().

Sources: [README.md:1-13](), [README.md:84-87]()

---

### Role in the Toolchain

Poryscript sits between the developer and the project's assembly build process. It is typically integrated into the project `Makefile` to automatically generate `.inc` files from `.pory` files before the main assembly phase [README.md:100-124]().

#### Data Flow Diagram
This diagram shows how the `main.go` entry point coordinates the transformation from Poryscript source to GBA assembly.

```mermaid
graph LR
    subgraph "Input Space"
        A[".pory Source File"]
        B["font_config.json"]
        C["command_config.json"]
    end

    subgraph "poryscript Tool"
        direction TB
        D["lexer.New"] --> E["parser.New"]
        E --> F["parser.ParseProgram"]
        F --> G["emitter.New"]
        G --> H["emitter.Emit"]
    end

    subgraph "Output Space"
        I[".inc Assembly File"]
    end

    A --> D
    B --> E
    C --> E
    H --> I
```

Sources: [main.go:131-155](), [README.md:100-124]()

---

### System Architecture

The Poryscript compiler is structured as a classic pipeline. The `main` function initializes the `lexer`, which feeds the `parser` to produce an Abstract Syntax Tree (AST). The `emitter` then walks this tree to generate the final assembly [main.go:140-147]().

#### Code Entity Map
The following diagram maps the logical stages of compilation to the specific internal packages and primary functions responsible for the transformation.

```mermaid
graph TD
    subgraph "Frontend (lexer/parser)"
        L["lexer.Lexer"] -- "tokens" --> P["parser.Parser"]
        P -- "AST (ast.Program)" --> AST["ast.Node Tree"]
    end

    subgraph "Backend (emitter)"
        AST -- "Walk" --> EM["emitter.Emitter"]
        EM -- "Optimization Pass" --> OPT["emitter.optimize"]
        OPT -- "String Output" --> OUT["Assembly Code"]
    end

    subgraph "Configuration"
        FC["font_config.json"] -.-> P
        CC["command_config.json"] -.-> P
    end
```

Sources: [main.go:13-16](), [main.go:140-150]()

---

### Wiki Map

The documentation is organized to support both users of the language and developers looking to modify the compiler.

#### [Getting Started](#1.1)
Provides instructions for installing the binary, setting up the tool as a Git submodule, and modifying the `pokeemerald` or `pokefirered` `Makefile` to automate the build process. For details, see [Getting Started](#1.1).

#### [CLI Reference](#1.2)
A complete technical reference for the `poryscript` command-line interface, including flags for optimization (`-optimize`), line markers (`-lm`), and font configuration (`-fc`). For details, see [CLI Reference](#1.2).

#### Language Reference
Comprehensive guides on Poryscript syntax, including:
*   **[Script Blocks and Control Flow](#2.1)**: Logic blocks and branching.
*   **[Data Blocks: text, movement, mart, and raw](#2.2)**: Defining `text`, `movement`, `mart`, and `raw` data.
*   **[mapscripts Block](#2.3)**: Handling `mapscripts` table entries.
*   **[Operators and Expressions](#2.4)**: Using `var()`, `flag()`, and the `format()` text engine.

#### Internal Architecture
For developers contributing to the Go codebase:
*   **[Compiler Architecture](#3)**: Details on the `lexer`, `parser`, and `ast` packages.
*   **[Emitter](#3.3)**: How the compiler decomposes high-level logic into assembly chunks and branches.
*   **[Text Formatting Engine](#5)**: Deep dive into pixel-width calculations and word-wrapping logic.

Sources: [README.md:16-53]()

---

