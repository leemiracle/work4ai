<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 3 Compiler Architecture · fetched 2026-11-16 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.go](ast/ast.go)
- [main.go](main.go)

</details>



Poryscript utilizes a classic four-stage compilation pipeline to transform high-level script DSL into GBA-compatible assembly. The process is linear, starting with raw source text and ending with optimized assembly code.

### Pipeline Overview

The `main` function in `main.go` orchestrates the flow of data between the core packages: `lexer`, `parser`, and `emitter`.

1.  **Lexing**: The `lexer` package consumes raw `string` input and produces a stream of `token.Token` objects.
2.  **Parsing**: The `parser` package consumes the token stream and constructs an Abstract Syntax Tree (AST) represented by the `ast.Program` structure.
3.  **Emission**: The `emitter` package traverses the AST to generate the final assembly string.

#### Data Flow Diagram
This diagram illustrates how data transforms from Natural Language/Source space into the Code Entity space managed by the compiler.

```mermaid
graph TD
    subgraph "Source Space"
        Input["Source Text (Poryscript)"]
    end

    subgraph "lexer package"
        Lexer["lexer.New()"]
        TokenStream["[]token.Token"]
    end

    subgraph "parser package"
        Parser["parser.New()"]
        AST["ast.Program"]
    end

    subgraph "emitter package"
        Emitter["emitter.New()"]
        ASM["Assembly Output"]
    end

    Input --> Lexer
    Lexer --> TokenStream
    TokenStream --> Parser
    Parser --> AST
    AST --> Emitter
    Emitter --> ASM
```
Sources: [main.go:131-155]()

---

### 1. Lexer
The Lexer is the first stage of the pipeline. It performs lexical analysis, breaking the input string into meaningful symbols called tokens. It handles low-level concerns such as:
*   Identifying keywords, identifiers, and operators.
*   Handling multi-line strings and comments.
*   Tracking UTF-8 positions for error reporting.

For details, see [Lexer](#3.1).

Sources: [main.go:140](), [lexer/lexer.go]()

---

### 2. Parser and AST
The Parser performs syntactic analysis using a recursive descent strategy. It consumes the tokens provided by the Lexer and organizes them into a hierarchical **Abstract Syntax Tree (AST)**.

*   **Recursive Descent**: The `parser.ParseProgram()` function serves as the entry point [main.go:141]().
*   **AST Nodes**: Every language construct (e.g., `if`, `while`, `script`) has a corresponding node type in the `ast` package, such as `ast.ScriptStatement` or `ast.IfStatement` [ast/ast.go:66-100]().
*   **Constant Evaluation**: The parser handles compile-time constant substitution and `poryswitch` evaluation during the tree construction.

For details, see [Parser and AST](#3.2).

#### AST Hierarchy (Partial)
```mermaid
graph TD
    Program["ast.Program"]
    TopLevel["ast.Statement (Interface)"]
    Script["ast.ScriptStatement"]
    Block["ast.BlockStatement"]
    Command["ast.CommandStatement"]
    Text["ast.TextStatement"]

    Program -->|"TopLevelStatements[]"| TopLevel
    TopLevel --> Script
    TopLevel --> Text
    Script -->|"Body"| Block
    Block -->|"Statements[]"| Command
    Block -->|"Statements[]"| Block
```
Sources: [ast/ast.go:49-110]()

---

### 3. Emitter
The Emitter is the final stage of the pipeline. It takes the `ast.Program` and "lowers" it into GBA assembly code. 

*   **Control Flow Decomposition**: Complex structures like `while` loops and nested `if` statements are broken down into basic blocks and jump instructions.
*   **Label Management**: It automatically generates and manages local labels to ensure unique branching targets.
*   **Optimization**: If enabled via the `-optimize` flag [main.go:56](), the emitter performs passes to remove redundant jumps and optimize fallthrough behavior.

For details, see [Emitter](#3.3).

Sources: [main.go:146-147](), [emitter/emitter.go]()

---

### Configuration Integration
The compiler's behavior is influenced by two external JSON configurations which are injected into the parser and emitter during initialization:
*   `parser.CommandConfig`: Defines how specific engine commands interact with control flow (e.g., `autovar` commands) [main.go:114-129]().
*   `font_config.json`: Provides pixel-width data for the text formatting engine used by the `format()` operator.

Sources: [main.go:139-140]()

---

