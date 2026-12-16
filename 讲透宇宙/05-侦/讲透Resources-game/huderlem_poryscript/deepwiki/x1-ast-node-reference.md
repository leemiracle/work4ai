<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · extra page AST Node Reference · fetched 2026-11-16 -->

# AST Node Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.go](ast/ast.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



The Abstract Syntax Tree (AST) is the central data structure in Poryscript, representing the parsed structure of the source code before it is lowered into assembly by the emitter. All AST nodes are defined in `ast/ast.go` and implement the base `Node` interface.

### Core Interfaces and Root

Every node in the tree must satisfy the `Node` interface, while statements must additionally satisfy the `Statement` interface to be included in block bodies.

| Interface | Method | Description |
| :--- | :--- | :--- |
| `Node` | `TokenLiteral() string` | Returns the literal string value of the associated token. |
| `Statement` | `AllChildren() []Statement` | Recursively retrieves all child statements for traversal. |
| `Statement` | `statementNode()` | A dummy method used for type safety to distinguish statements from expressions. |

#### Program
The `Program` node is the root of the AST. It aggregates all top-level constructs parsed from a single source file or compilation unit.

*   **`TopLevelStatements`**: A slice of `Statement` containing scripts, texts, marts, etc. [[ast/ast.go:51-51]]()
*   **`Texts`**: A collection of `Text` objects, often populated by the parser when encountering "auto-strings" (implicit text) within scripts. [[ast/ast.go:52-52]]()
*   **`Warnings`**: Non-fatal diagnostics (e.g., line length warnings) collected during the parsing phase. [[ast/ast.go:53-53]]()

**Sources:** [ast/ast.go:9-62]()

---

### Control Flow and Scripting Nodes

These nodes represent the executable logic of Poryscript, defining how the engine should branch and execute commands.

#### ScriptStatement and BlockStatement
A `ScriptStatement` defines a named entry point in the generated assembly. Its logic is contained within a `BlockStatement`.

*   **`Name`**: An `Identifier` representing the script's label. [[ast/ast.go:68-68]]()
*   **`Scope`**: Determines if the script is global (`::`) or local (`:`). [[ast/ast.go:70-70]]()
*   **`Body`**: A `BlockStatement` containing a slice of `Statements`. [[ast/ast.go:86-86]]()

#### CommandStatement
Represents a direct call to a script command (e.g., `lock`, `faceplayer`).
*   **`Name`**: The command identifier. [[ast/ast.go:106-106]]()
*   **`Args`**: A slice of strings representing the arguments passed to the command. [[ast/ast.go:107-107]]()

#### Control Flow Nodes (If, While, Switch)
These nodes represent high-level Poryscript constructs that the emitter must decompose into labels and `goto`/`call` commands.

| Node Type | Key Fields | Description |
| :--- | :--- | :--- |
| `IfStatement` | `Condition`, `Consequence`, `Alternative` | Represents `if/elif/else` logic. [[ast/ast.go:273-278]]() |
| `WhileStatement` | `Condition`, `Body` | Represents a loop that continues while a condition is true. [[ast/ast.go:292-295]]() |
| `DoWhileStatement` | `Condition`, `Body` | Represents a loop that executes at least once. [[ast/ast.go:309-312]]() |
| `SwitchStatement` | `Condition`, `Cases`, `Default` | Represents a multi-way branch based on a variable's value. [[ast/ast.go:326-330]]() |

**Sources:** [ast/ast.go:64-117](), [ast/ast.go:273-330]()

---

### Data and Definition Nodes

These nodes handle the definition of data structures like movement sequences, item lists, and raw assembly.

#### MovementStatement
Stores a sequence of movement commands for the `applymovement` command.
*   **`MovementCommands`**: A slice of `token.Token` representing individual movement constants (e.g., `walk_up`). [[ast/ast.go:188-188]]()

#### MartStatement
Defines a list of items for use with the `pokemart` command.
*   **`Items`**: A slice of strings representing the item identifiers. [[ast/ast.go:207-207]]()

#### MapScriptsStatement
A specialized block for defining map-related triggers. It contains `MapScriptEntry` nodes, which can be simple commands or table-based scripts like `MAP_SCRIPT_ON_FRAME_TABLE`. [[ast/ast.go:244-257]]()

#### RawStatement
Contains a string of literal assembly code to be passed through to the output without modification. [[ast/ast.go:150-153]()

**Sources:** [ast/ast.go:150-218](), [ast/ast.go:244-269]()

---

### Expressions and Boolean Logic

Poryscript uses a dedicated expression system for `if`, `while`, and `switch` conditions.

#### OperatorExpression
The most common leaf node in a boolean expression. It represents a check against the game state.
*   **`Type`**: The operator type (e.g., `flag()`, `var()`, `defeated()`). [[ast/ast.go:375-375]]()
*   **`Operand`**: The primary target (e.g., `FLAG_TEMP_1`). [[ast/ast.go:376-376]]()

#### BinaryExpression
Combines two `BooleanExpression` nodes using logical operators like `&&` or `||`. [[ast/ast.go:227-231]]()

#### Logic Flow Diagram: Parser to AST
This diagram illustrates how the `Parser` maps Poryscript syntax into the `ast/ast.go` structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Source Code)"
        S["script MyScript { ... }"]
        I["if (flag(FLAG_1)) { ... }"]
        M["movement MyMove { walk_up }"]
    end

    subgraph "Code Entity Space (ast/ast.go)"
        P["ast.Program"]
        SS["ast.ScriptStatement"]
        BS["ast.BlockStatement"]
        IS["ast.IfStatement"]
        OE["ast.OperatorExpression"]
        MS["ast.MovementStatement"]
    end

    S -->|parsed by| SS
    SS -->|contains| BS
    I -->|parsed by| IS
    IS -->|condition| OE
    M -->|parsed by| MS
    SS & MS -->|appended to| P
```

**Sources:** [ast/ast.go:221-243](), [ast/ast.go:366-384](), [parser/parser_test.go:20-67]()

---

### AST Structural Hierarchy

The following diagram shows the relationship between the base interfaces and the concrete implementations used for control flow.

```mermaid
classDiagram
    class Node {
        <<interface>>
        +TokenLiteral() string
    }
    class Statement {
        <<interface>>
        +AllChildren() Statement[]
        +statementNode()
    }
    class BooleanExpression {
        <<interface>>
        +booleanExpressionNode()
        +String() string
    }

    Node <|-- Statement
    Statement <|-- ScriptStatement
    Statement <|-- BlockStatement
    Statement <|-- IfStatement
    Statement <|-- CommandStatement
    
    BooleanExpression <|-- BinaryExpression
    BooleanExpression <|-- OperatorExpression

    ScriptStatement *-- BlockStatement : Body
    BlockStatement o-- Statement : Statements
    IfStatement o-- BooleanExpression : Condition
    IfStatement o-- BlockStatement : Consequence
```

**Sources:** [ast/ast.go:9-25](), [ast/ast.go:66-108](), [ast/ast.go:221-231]()

### Diagnostic Nodes

#### Warning
The `Warning` struct tracks non-fatal issues. Unlike `ParseError`, these do not halt the compilation but are reported to the user.
*   **`Type`**: Currently supports `WarningLineTooLong`. [[ast/ast.go:34-34]]()
*   **`LineNumberStart/End`**: Tracks the physical location in the source file. [[ast/ast.go:40-41]]()
*   **`Message`**: Human-readable description of the warning. [[ast/ast.go:46-46]]()

**Sources:** [ast/ast.go:30-47]()

---

