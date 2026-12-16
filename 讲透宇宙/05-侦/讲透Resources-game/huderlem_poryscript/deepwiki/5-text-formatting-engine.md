<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 5 Text Formatting Engine · fetched 2026-11-16 -->

# Text Formatting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [parser/formattext.go](parser/formattext.go)
- [parser/formattext_test.go](parser/formattext_test.go)

</details>



The Text Formatting Engine is a core subsystem of Poryscript responsible for transforming raw strings into game-ready text. It handles the automatic insertion of line-break control codes (`\n`, `\l`, `\p`) based on pixel-width calculations and provides a linting mechanism to ensure manually formatted text does not overflow the in-game text box.

The engine relies on `font_config.json` to define font metrics, including character widths and line limits [parser/formattext.go:26-40]().

## System Architecture

The formatting process is a pipeline that begins with text replacement and ends with either automated word-wrapping or width validation.

### Text Formatting Pipeline
Title: Text Replacement and Formatting Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "RawString"["Raw Poryscript String"]
    end

    subgraph "Code Entity Space"
        "ApplyTextReplacements"["FontConfig.ApplyTextReplacements()"]
        "FormatText"["FontConfig.FormatText()"]
        "ValidateLineWidths"["FontConfig.ValidateLineWidths()"]
        "ComputeWidth"["FontConfig.computeLinePixelWidth()"]
    end

    "RawString" --> "ApplyTextReplacements"
    "ApplyTextReplacements" --> "FormatText"
    "ApplyTextReplacements" --> "ValidateLineWidths"
    "FormatText" --> "ComputeWidth"
    "ValidateLineWidths" --> "ComputeWidth"
```
**Sources:** [parser/formattext.go:82-91](), [parser/formattext.go:119-158](), [parser/formattext.go:268-292]()

## The format() Operator

The `format()` operator is the primary user interface for the formatting engine. When the compiler encounters this operator, it invokes the `FormatText` logic to automatically wrap text to fit within specified pixel bounds. It supports named parameters to override default font settings and line counts.

For a detailed guide on syntax and usage, see [format() Operator Usage](#5.1).

**Sources:** [parser/formattext.go:268-275](), [parser/formattext_test.go:5-45]()

## Pixel-Width Calculation

At the heart of the engine is the pixel-width calculator. Unlike simple character counting, Poryscript calculates the actual rendered width of strings using font-specific width tables.

*   **Rune Widths:** Individual characters (runes) are looked up in the `Widths` map [parser/formattext.go:36]().
*   **Control Codes:** Text inside braces (e.g., `{PLAYER}`) is treated as a single unit. Its width is calculated based on specific game logic or a fallback value [parser/formattext.go:230-266]().
*   **Cursor Overlap:** The engine accounts for the "waiting" cursor in games like *Emerald*, which reduces the available width on lines ending in `\l` or `\p` [parser/formattext.go:124-140]().

For technical details on the calculation algorithms and font configuration, see [Font Configuration and Width Calculation Internals](#5.2).

**Sources:** [parser/formattext.go:119-125](), [parser/formattext.go:230-240]()

## Word-Wrapping Algorithm

The `FormatText` function implements a greedy word-wrapping algorithm. It tokenizes the input into "words" using `getNextWord`, which respects control codes and existing escape sequences [parser/formattext_test.go:47-85]().

### Wrapping Logic
1.  **Tokenization:** Splits text into words, treating `{...}` blocks as non-breaking units [parser/formattext.go:328-368]().
2.  **Width Check:** Measures the `wordPixelWidth`. If adding the word exceeds the `maxWidth`, a line break is inserted [parser/formattext.go:268-280]().
3.  **Break Selection:** The engine chooses between `\n` (new line), `\l` (scroll line), or `\p` (new page) based on the `numLines` configuration for the selected font [parser/formattext.go:35-40]().

**Sources:** [parser/formattext.go:268-326](), [parser/formattext.go:328-368]()

## Text Replacement Pipeline

Before formatting or validation occurs, Poryscript passes all strings through a replacement pipeline. This allows developers to define global aliases or shorthand for common strings or control codes in `font_config.json`.

*   **Literal Replacements:** Simple string-to-string substitution [parser/formattext.go:87-89]().
*   **Regex Replacements:** Pattern-based substitution for complex transformations [parser/formattext.go:84-86]().

**Sources:** [parser/formattext.go:11-24](), [parser/formattext.go:82-91]()

## Line Width Validation (Linting)

For strings that do not use the `format()` operator (manual strings), the engine provides `ValidateLineWidths`. This function acts as a linter, checking if any segment of the text exceeds the maximum pixel width of the target font.

*   **Segmenting:** Text is split by manual escape codes (`\n`, `\l`, `\p`) [parser/formattext.go:181-228]().
*   **Error Reporting:** If a segment is too long, the engine returns a `LineTooLongError` containing the exact pixel width and character offset [parser/formattext.go:94-103]().

### Validation Logic Entity Map
Title: ValidateLineWidths Internal Logic
```mermaid
graph LR
    subgraph "Code Entity Space"
        "V"["ValidateLineWidths"]
        "S"["splitOnLineBreakEscapes"]
        "C"["computeLinePixelWidth"]
        "E"["LineTooLongError"]
    end

    "V" --> "S"
    "S" -- "Yields lineSegment" --> "C"
    "C" -- "If width > maxWidth" --> "E"
```
**Sources:** [parser/formattext.go:119-158](), [parser/formattext.go:181-187]()

---

