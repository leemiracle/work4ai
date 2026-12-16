<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · extra page Error Reporting · fetched 2026-11-16 -->

# Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/parse_error.go](parser/parse_error.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



Poryscript utilizes a structured error reporting system designed to provide precise feedback during the parsing stage. Errors are captured as specialized `ParseError` objects that retain spatial metadata about where the error occurred in the source text, including support for multi-line ranges and UTF-8 character offsets.

## The ParseError Structure

The core of the error reporting infrastructure is the `ParseError` struct defined in the `parser` package. Unlike a standard string-based error, `ParseError` stores comprehensive positional data derived from the lexer's tokens.

### Data Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `LineNumberStart` | `int` | The starting line of the error (1-indexed). |
| `LineNumberEnd` | `int` | The ending line of the error (for multi-line issues). |
| `CharStart` | `int` | The byte-offset start position on the starting line. |
| `Utf8CharStart` | `int` | The UTF-8-aware character index on the starting line. |
| `CharEnd` | `int` | The byte-offset end position on the ending line. |
| `Utf8CharEnd` | `int` | The UTF-8-aware character index on the ending line. |
| `Message` | `string` | The human-readable error description. |

Sources: [parser/parse_error.go:9-17]()

## Error Generation Functions

The parser provides two primary constructors for creating errors, allowing developers to report issues associated with a single token or a span of multiple tokens.

### NewParseError
`NewParseError(tok token.Token, message string)` is used when an error is localized to a specific token. It maps the token's positional attributes directly to the `ParseError` fields.
*   **Call Example:** Reporting an unexpected token type during recursive descent.
*   **Source:** [parser/parse_error.go:19-29]()

### NewRangeParseError
`NewRangeParseError(tok1, tok2 token.Token, message string)` is used to highlight a range of code. It takes the start position from `tok1` and the end position from `tok2`. This is particularly useful for reporting malformed blocks or invalid expressions that span multiple tokens.
*   **Call Example:** Reporting an invalid condition within an `if` statement where the entire expression is at fault.
*   **Source:** [parser/parse_error.go:31-41]()

## Infrastructure Flow

The following diagram illustrates how spatial data flows from the source text through the lexer into the error reporting system.

### Spatial Data Flow Diagram
"Source Text to ParseError Mapping"
```mermaid
graph TD
    subgraph "Lexer Space"
        L["lexer.Lexer"] -- "Scans UTF-8" --> T["token.Token"]
        T -- "LineNumber" --> P1["Line Metadata"]
        T -- "StartUtf8CharIndex" --> P2["UTF-8 Metadata"]
    end

    subgraph "Parser Space"
        P["parser.Parser"] -- "Detects Syntax Error" --> NPE["NewParseError()"]
        P -- "Detects Range Error" --> NRPE["NewRangeParseError()"]
        
        NPE -- "Extracts Metadata" --> PE["parser.ParseError"]
        NRPE -- "Extracts Metadata" --> PE
    end

    subgraph "Output Space"
        PE -- "Error() string" --> CLI["CLI Output"]
    end

    T -.->|Provides| NPE
    T -.->|Provides| NRPE
```
Sources: [parser/parse_error.go:1-41](), [lexer/lexer.go:1-50]()

## Implementation Detail: UTF-8 Awareness

Poryscript distinguishes between raw byte offsets (`CharStart`/`CharEnd`) and UTF-8 character indices (`Utf8CharStart`/`Utf8CharEnd`). This is critical for accurate error highlighting in IDEs or editors when the source file contains non-ASCII characters (e.g., special symbols or international characters in `text` blocks).

The `Error()` method of the `ParseError` struct implements the standard Go `error` interface, returning a string formatted as `line <N>: <message>`.

Sources: [parser/parse_error.go:43-45]()

## Integration with CLI and Testing

When the `parser.Parser` encounters an error during `ParseProgram()`, it returns the `ParseError` to the caller. In the CLI context, this is typically caught and printed to `stderr`. In the testing suite, these errors are used to validate that the parser correctly identifies invalid syntax.

### Error Reporting Logic
"Parser to CLI Data Flow"
```mermaid
graph LR
    subgraph "parser/parser.go"
        Parser["Parser.ParseProgram()"]
    end

    subgraph "parser/parse_error.go"
        NewParseError["NewParseError"]
        ParseError["ParseError struct"]
    end

    subgraph "main.go (CLI)"
        Cmd["main()"]
        Print["fmt.Fprintln(os.Stderr, err)"]
    end

    Parser -->|Calls| NewParseError
    NewParseError -->|Returns| ParseError
    ParseError -->|Bubble up| Parser
    Parser -->|Return err| Cmd
    Cmd -->|Output| Print
```
Sources: [parser/parser_test.go:38-41](), [parser/parse_error.go:19-45]()

### Example Usage in Tests
The test suite validates that errors are correctly propagated. If `p.ParseProgram()` returns a non-nil error, the test fails and prints the formatted error message using `err.Error()`.

Sources: [parser/parser_test.go:38-41](), [parser/parser_test.go:209-212]()

---

