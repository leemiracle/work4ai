<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 6 Refactor Package (LSP / IDE Tooling) · fetched 2026-11-16 -->

# Refactor Package (LSP / IDE Tooling)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)

</details>



The `refactor` package provides the logic necessary for modern IDE integrations and Language Server Protocol (LSP) features. It specializes in the spatial analysis of source code and the structural transformation of Poryscript strings. While the core compiler focuses on lowering code to assembly, this package enables features like "Convert String Style" code actions and precise token-to-cursor mapping.

### System Overview

The package bridges the gap between raw source text and the tokenized representation used by the compiler. It provides utilities to detect how a user has formatted a string and allows for lossless conversion between the three supported Poryscript string styles.

#### Natural Language to Code Entity Mapping

The following diagram illustrates how conceptual IDE actions map to specific entities within the `refactor` package.

**IDE Integration Mapping**
```mermaid
graph TD
    subgraph "IDE / LSP Layer"
        "CursorPosition"["Cursor Position (Line/Char)"]
        "CodeAction"["Code Action: Change String Style"]
    end

    subgraph "refactor package"
        "FindToken"["FindStringTokenAtPosition()"]
        "ExtractText"["ExtractTokenSourceText()"]
        "DetectStyle"["DetectStringStyle()"]
        "Convert"["ConvertString()"]
        "Segments"["segment IR (text + breakType)"]
    end

    "CursorPosition" --> "FindToken"
    "FindToken" --> "ExtractText"
    "ExtractText" --> "DetectStyle"
    "CodeAction" --> "Convert"
    "Convert" --> "Segments"
```
Sources: [refactor/refactor.go:10-86](), [refactor/token_query.go:13-40]()

---

### String Style Conversion

Poryscript supports three distinct styles for defining text data. The `refactor` package defines these in the `StringStyle` enum:

| Style | Description | Code Symbol |
| :--- | :--- | :--- |
| **Auto** | Multi-line string where `\n`, `\l`, and `\p` are derived from source newlines. | `StyleAuto` |
| **Concatenated** | Multiple adjacent quoted strings with explicit break codes. | `StyleConcatenated` |
| **Single Line** | A single quoted string with explicit inline break codes. | `StyleSingleLine` |

The conversion process uses an intermediate representation called `segment`, which pairs a string of text with a `breakType` (`breakNewline`, `breakScroll`, or `breakPage`).

For details on the conversion logic and segment emitters, see [String Style Conversion](#6.1).

Sources: [refactor/refactor.go:10-35]()

---

### Token Spatial Queries

To support IDE features like hovering or code actions, the package provides utilities to map 0-based line and character coordinates back to specific tokens in the source file.

#### Spatial Logic Flow

The following diagram shows how the package resolves a cursor position to a refactorable string.

**Token Resolution Flow**
```mermaid
graph LR
    "Position"["Line/Char Position"] --> "Find"["FindStringTokenAtPosition()"]
    "Find" --> "Filter"{"Is String or Format?"}
    "Filter" -- "Yes" --> "Extract"["ExtractTokenSourceText()"]
    "Extract" --> "Indent"["ComputeConversionIndent()"]
    "Indent" --> "Result"["Source Text + Indentation"]
```
Sources: [refactor/token_query.go:13-80]()

#### Key Utilities
*   **`FindStringTokenAtPosition`**: Iterates through a slice of tokens to find which one encompasses a specific line and character offset [refactor/token_query.go:13-31]().
*   **`ExtractTokenSourceText`**: Reconstructs the raw source text for a token, which is essential for multi-line "Auto" strings where the token value differs from the literal source [refactor/token_query.go:40-62]().
*   **`ComputeConversionIndent`**: Analyzes the start of a line to determine the appropriate whitespace for indented continuation lines during refactoring [refactor/token_query.go:80-92]().
*   **`IsFormatStringToken`**: Identifies if a token represents a string within a `format()` operator, which requires special handling during conversion [refactor/token_query.go:104-114]().

For details on coordinate mapping and source extraction, see [Token Spatial Queries](#6.2).

Sources: [refactor/token_query.go:1-114]()

---

### Child Pages
*   [String Style Conversion](#6.1) — Details the segment intermediate representation and the logic for parsing and emitting different string formats.
*   [Token Spatial Queries](#6.2) — Covers the utilities for mapping IDE cursor positions to source tokens and calculating indentation.

---

