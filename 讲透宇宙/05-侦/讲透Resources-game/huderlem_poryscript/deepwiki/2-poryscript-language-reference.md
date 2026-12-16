<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 2 Poryscript Language Reference · fetched 2026-11-16 -->

# Poryscript Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



Poryscript is a high-level domain-specific language (DSL) designed to streamline script creation for GBA Pokémon decompilation projects (`pokeemerald`, `pokefirered`, `pokeruby`). It abstracts away the complexities of assembly-level branching and manual string formatting, providing a C-like syntax for game logic. [README.md:8-12]()

## Language Overview

The language is composed of top-level statement blocks that define different types of game data and logic. These blocks are parsed into an Abstract Syntax Tree (AST) before being lowered into GBA assembly by the emitter. [ast/ast.go:12-25]()

### Core Syntax Entities

The following diagram illustrates the relationship between Poryscript language constructs and their internal representation within the compiler.

**Language Construct to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Logic Block"]
        B["Data Definitions"]
        C["Map Entry Points"]
        D["Logic Gates"]
    end

    subgraph "Code Entity Space"
        A --> E["ast.ScriptStatement"]
        B --> F["ast.TextStatement"]
        B --> G["ast.MovementStatement"]
        B --> H["ast.MartStatement"]
        C --> I["ast.MapScriptsStatement"]
        D --> J["ast.BooleanExpression"]
    end

    E --> K["emitter.emitScript"]
    F --> L["emitter.emitText"]
    G --> M["emitter.emitMovement"]
    I --> N["emitter.emitMapScripts"]
```
Sources: [ast/ast.go:12-60](), [emitter/emitter.go:130-160]()

## Top-Level Statement Types

Poryscript organizes code into distinct blocks based on the type of data or logic being defined.

| Statement | Purpose | Child Page |
| :--- | :--- | :--- |
| `script` | Defines executable logic with control flow (if, while, switch). | [Script Blocks and Control Flow](#2.1) |
| `text` | Defines string data with optional auto-formatting. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `movement` | Defines NPC/Object movement sequences using `*` repeaters. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `mart` | Defines item lists for `pokemart` commands. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `mapscripts` | Organizes map-level triggers (OnFrame, OnTransition). | [mapscripts Block](#2.3) |
| `raw` | Passes literal assembly through to the output. | [Data Blocks: text, movement, mart, and raw](#2.2) |

Sources: [README.md:22-40](), [CHANGELOG.md:87-89](), [CHANGELOG.md:136-137]()

## Control Flow and Logic

Poryscript replaces manual `goto` and `compare` assembly patterns with structured control flow. The `script` block supports standard programming constructs that the `emitter` package decomposes into branch instructions. [README.md:9]()

*   **Conditionals:** `if`, `elif`, and `else` blocks allow for complex branching. [README.md:24]()
*   **Loops:** `while` and `do...while` loops are supported, including infinite loops. [CHANGELOG.md:92-93]()
*   **Switch:** `switch` statements facilitate multi-way branching based on variable values. [README.md:29]()

For details on implementation and usage, see [Script Blocks and Control Flow](#2.1).

## Expressions and Operators

The language provides built-in operators to evaluate game state within logic blocks.

*   **Boolean Operators:** `var(V)`, `flag(F)`, and `defeated(T)` are used to check variables, flags, and trainer status. [README.md:24-26]()
*   **Inline Operators:** The `format()` operator calculates pixel-perfect line breaks for text, while `moves()` allows inlining movement data directly into command arguments. [CHANGELOG.md:30-36](), [CHANGELOG.md:144-146]()

For details, see [Operators and Expressions](#2.4).

## Compile-Time Features

Poryscript includes features that execute during the compilation phase rather than at runtime on the GBA.

*   **Constants:** The `const` keyword allows defining identifiers for values (e.g., `const ITEM_COUNT = 5`). [CHANGELOG.md:127-128]()
*   **Conditional Compilation:** The `poryswitch` statement enables including or excluding code based on flags passed via the CLI `-s` switch. [CHANGELOG.md:125-126]()

For details, see [Compile-Time Features: poryswitch and const](#2.5).

## System Flow: From Source to Assembly

The following diagram tracks how a `script` statement moves through the system components.

**Poryscript Compilation Pipeline**
```mermaid
graph LR
    subgraph "Input"
        SRC["Source.pory"]
    end

    subgraph "Compiler Internals"
        LX["lexer.Lexer"]
        PS["parser.Parser"]
        AST["ast.Program"]
        EM["emitter.Emitter"]
    end

    subgraph "Output"
        ASM["Output.inc"]
    end

    SRC --> LX
    LX -- "Tokens" --> PS
    PS -- "Nodes" --> AST
    AST --> EM
    EM --> ASM
```
Sources: [README.md:56-57](), [ast/ast.go:12-15]()

---

