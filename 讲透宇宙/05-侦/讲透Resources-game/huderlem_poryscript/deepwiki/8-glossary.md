<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ast/ast.go](ast/ast.go)
- [command_config.json](command_config.json)
- [emitter/branch.go](emitter/branch.go)
- [emitter/chunk.go](emitter/chunk.go)
- [emitter/emitter.go](emitter/emitter.go)
- [font_config.json](font_config.json)
- [parser/formattext.go](parser/formattext.go)
- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)
- [token/token.go](token/token.go)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used throughout the Poryscript codebase. It serves as a reference for onboarding engineers to understand the implementation details and the relationship between Poryscript's high-level constructs and the generated GBA assembly.

## Core Compilation Concepts

### AST (Abstract Syntax Tree)
The intermediate representation of the Poryscript source code after parsing. It is a tree of nodes defined in the `ast` package that represent the logical structure of the script before it is lowered into assembly chunks.
*   **Key Entity:** `Program` struct [ast/ast.go:50-54]() is the root of the tree.
*   **Key Entity:** `Node` [ast/ast.go:9-12]() and `Statement` [ast/ast.go:15-19]() interfaces.

### Chunk
An internal abstraction used by the `emitter` to represent a contiguous block of script commands that ends with a branch or a terminator. Chunks are used to decompose high-level control flow (like `if` or `while`) into assembly labels and `goto` commands.
*   **Key Entity:** `chunk` struct [emitter/chunk.go:13-19]().
*   **Key Function:** `splitChunkForBranch` [emitter/chunk.go:94-111]() handles the creation of new chunks when control flow branches.

### Brancher
An interface used during emission to determine how a `chunk` should exit. Different implementations handle `if` logic, `switch` cases, and `break` statements.
*   **Key Entity:** `brancher` interface [emitter/branch.go:12-15]().
*   **Implementations:** `jump` [emitter/branch.go:24-26](), `breakContext` [emitter/branch.go:44-46](), `leafExpressionBranch` [emitter/branch.go:67-71](), and `switchBranch` [emitter/branch.go:102-107]().

### AutoVar Command
A script command configured in `command_config.json` that implicitly interacts with game variables (like `VAR_RESULT`). The parser uses this configuration to allow these commands to be used directly inside boolean expressions.
*   **Key Configuration:** `autovar_commands` [command_config.json:2-96]().

---

## Language Features & Jargon

### Auto-String
A multi-line string literal where Poryscript automatically determines the appropriate line-break characters (`\n`, `\l`, `\p`) based on newlines and blank lines in the source.
*   **Token Type:** `AUTOSTRING` [token/token.go:41]().
*   **Refactor Logic:** `StyleAuto` [refactor/refactor.go:16]().

### Implicit Text/Movement
Data blocks (text or movement) that are defined inline within a command (e.g., `msgbox("Hello")`) rather than being explicitly declared with a `text` or `movement` statement. The compiler generates unique labels for these.
*   **Implementation:** Handled during parsing and tracked in the `Program` struct [ast/ast.go:52]().

### Poryswitch
A compile-time conditional directive that allows including or excluding code blocks based on switches passed via the `-s` CLI flag.
*   **Token Type:** `PORYSWITCH` [token/token.go:94]().

### Scope Modifier
Keywords (`global` or `local`) applied to top-level statements to control whether the generated assembly labels use the `::` (global) or `:` (local) operator.
*   **Implementation:** `Scope` field in `ScriptStatement` [ast/ast.go:70]() and `TextStatement` [ast/ast.go:171]().

---

## System Architecture Diagrams

### From Source to Assembly Chunks
The following diagram illustrates how the `Emitter` processes an `ast.ScriptStatement` by breaking it into `chunk` entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Poryscript Source"]
    end

    subgraph "Code Entity Space: emitter package"
        E["Emitter.Emit()"]
        ESS["emitScriptStatement()"]
        C0["chunk (ID 0: Entry)"]
        C1["chunk (ID 1: Branch)"]
        BB["brancher interface"]
        
        E -->|Calls| ESS
        ESS -->|Initializes| C0
        C0 -->|splitChunkForBranch| C1
        C1 -->|Uses| BB
        BB -->|Implementation| JB["jump"]
        BB -->|Implementation| LEB["leafExpressionBranch"]
    end

    Source -.->|Parsed into| ESS
```
**Sources:** [emitter/emitter.go:159-172](), [emitter/chunk.go:94-111](), [emitter/branch.go:12-15]()

### Text Formatting & Width Validation
This diagram shows how the `FontConfig` and `FormatText` logic bridges the gap between raw string tokens and the pixel-perfect constraints of the GBA hardware.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Hello {PLAYER}...'"]
        Config["font_config.json"]
    end

    subgraph "Code Entity Space: parser package"
        FC["FontConfig struct"]
        LFC["LoadFontConfig()"]
        VWL["ValidateLineWidths()"]
        ATR["ApplyTextReplacements()"]
        CLPW["computeLinePixelWidth()"]
        
        Config -->|Unmarshaled by| LFC
        LFC --> FC
        UserText --> ATR
        ATR --> VWL
        VWL -->|Calculates via| CLPW
        CLPW -->|Lookups| FC
    end
```
**Sources:** [parser/formattext.go:28-40](), [parser/formattext.go:43-59](), [parser/formattext.go:82-91](), [parser/formattext.go:119-158]()

---

## Technical Definitions Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Return ID** | The ID of the chunk that execution should jump to after the current chunk finishes. | [emitter/chunk.go:15]() |
| **Terminator** | The assembly command (`end` or `return`) that stops script execution. | [emitter/chunk.go:87-92]() |
| **Strict Value Comparison** | A comparison mode (using `compare_var_to_value`) that forces a value to be treated as a literal even if it falls in the variable address range. | [ast/ast.go:246](), [emitter/branch.go:169-172]() |
| **Line Marker** | C-style preprocessor directives (`#line`) inserted into output to map assembly errors back to `.pory` files. | [emitter/emitter.go:18](), [token/token.go:6-14]() |
| **Cursor Overlap** | The pixel width of the "scrolling cursor" in a textbox, which reduces the effective available width for text. | [parser/formattext.go:37](), [font_config.json:182]() |

**Sources:** [emitter/chunk.go:13-19](), [emitter/chunk.go:87-92](), [ast/ast.go:245-247](), [emitter/branch.go:167-172](), [parser/formattext.go:35-40]()