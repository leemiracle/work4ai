<!-- source: DeepWiki mcp.deepwiki.com · repo T14Raptor/go-fAST · page 3 Parser System · fetched 2026-11-16 -->

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/expression.go](parser/expression.go)
- [parser/lexer.go](parser/lexer.go)
- [parser/parser.go](parser/parser.go)
- [parser/statement.go](parser/statement.go)

</details>



The Parser System is a core component of go-fAST that converts JavaScript/ECMAScript source code into an Abstract Syntax Tree (AST). It implements a recursive descent parser that handles the complexities of JavaScript syntax, including expressions, statements, lexical declarations, and modern language features such as destructuring, arrow functions, classes, and async/await.

For information about the AST nodes themselves, see [Abstract Syntax Tree (AST)](#2), and for details about scope resolution which operates on the AST, see [Scope Resolution](#4).

## Architecture Overview

The Parser System consists of several tightly integrated components:

1. **Lexer**: Performs lexical analysis, converting source text into a stream of tokens
2. **Parser**: Coordinates the parsing process and manages state
3. **Expression Parser**: Handles parsing of expressions based on precedence rules
4. **Statement Parser**: Processes statements and declarations
5. **Scope Manager**: Tracks lexical scopes during parsing

### Parser System Architecture Diagram

```mermaid
graph TD
    SourceCode["Source Code String"] --> Parser
    
    subgraph "Parser System"
        Parser["parser struct"] -->|scans tokens| Lexer["Lexical Scanner"]
        Parser -->|parses expressions| ExpressionParser["Expression Parser"]
        Parser -->|parses statements| StatementParser["Statement Parser"]
        Parser -->|manages scope| ScopeManager["Scope Manager"]
        
        Lexer -->|produces| Tokens["Token Stream"]
        Tokens -->|consumed by| ExpressionParser
        Tokens -->|consumed by| StatementParser
        
        ExpressionParser <-->|mutual recursion| StatementParser
    end
    
    Parser --> AST["AST (Program Node)"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Parser,Lexer,ExpressionParser,StatementParser,ScopeManager component;
```

Sources: [parser/parser.go:8-120](), [parser/lexer.go:16-95](), [parser/expression.go:10-786](), [parser/statement.go:8-950]()

### Parsing Process Flow

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Parser as Parser
    participant Lexer as Lexer
    participant Expr as Expression Parser
    participant Stmt as Statement Parser
    participant AST as AST

    Client->>Parser: ParseFile(sourceCode)
    activate Parser
    Parser->>Parser: newParser(sourceCode)
    Parser->>Parser: parse()
    Parser->>Parser: openScope()
    Parser->>Lexer: scan() (next token)
    
    Parser->>Parser: parseProgram()
    activate Parser
    
    loop For each statement in program
        Parser->>Stmt: parseStatement()
        activate Stmt
        
        alt Switch on token type
            Stmt->>Stmt: parseBlockStatement()
            Stmt->>Stmt: parseIfStatement()
            Stmt->>Stmt: parseForOrForInStatement()
            Stmt->>Stmt: parseLexicalDeclaration()
            Stmt->>Stmt: parseFunctionDeclaration()
            Stmt->>Stmt: parseClassDeclaration()
            Stmt->>Expr: parseExpression()
            activate Expr
            Expr-->>Stmt: Expression
            deactivate Expr
        end
        
        Stmt-->>Parser: Statement
        deactivate Stmt
    end
    
    Parser-->>AST: Program Node
    deactivate Parser
    
    Parser-->>Client: Program, Error
    deactivate Parser
```

Sources: [parser/parser.go:50-63](), [parser/statement.go:22-828](), [parser/expression.go:360-1378]()

## Lexical Analysis

The lexer converts the source code string into a sequence of tokens. It handles JavaScript tokens including keywords, identifiers, literals, and operators.

### Key Lexer Features

- Unicode support for identifiers
- Template literal parsing
- Regular expression literal detection
- Automatic semicolon insertion
- Comment handling (single and multi-line)
- Number literal parsing (decimal, hex, octal, binary)

### Lexer State Machine

```mermaid
stateDiagram-v2
    [*] --> Scanning
    Scanning --> Identifier: isIdentifierStart
    Scanning --> Number: isDigit
    Scanning --> String: " or '
    Scanning --> Template: `
    Scanning --> RegExp: / (context-dependent)
    Scanning --> Comment: // or /*
    Scanning --> Operator: + - * / etc.
    Scanning --> Punctuator: { } ( ) etc.
    
    Identifier --> Scanning: !isIdentifierPart
    Number --> Scanning: !isDigit && !isExponent
    String --> Scanning: matching quote
    Template --> Scanning: `
    Template --> Expression: ${
    Expression --> Template: }
    RegExp --> Scanning: /
    Comment --> Scanning: newline or */
    Operator --> Scanning
    Punctuator --> Scanning
    
    Scanning --> [*]: EOF
```

Sources: [parser/lexer.go:236-508](), [parser/lexer.go:510-569](), [parser/lexer.go:710-854]()

### Token Processing

The parser's `scan()` method processes characters from the input stream and categorizes them into tokens such as identifiers, keywords, literals, and operators. It handles complex scenarios like:

- Disambiguating division operators (`/`) from regular expression literals
- Handling escaped keywords in identifiers
- Tracking line terminators for automatic semicolon insertion
- Processing multi-character operators with proper precedence

Sources: [parser/lexer.go:236-508](), [parser/lexer.go:178-210]()

## Expression Parsing

Expression parsing is handled through a set of methods implementing the Pratt parsing algorithm (recursive descent with precedence climbing). This enables proper handling of operator precedence without requiring a separate grammar definition.

### Expression Parsing Hierarchy

```mermaid
graph TD
    PE["parseExpression"]
    PAE["parseAssignmentExpression"]
    PCE["parseConditionalExpression"]
    PLO["parseLogicalOrExpression"]
    PLA["parseLogicalAndExpression"]
    PBO["parseBitwiseOrExpression"]
    PBEO["parseBitwiseExclusiveOrExpression"]
    PBA["parseBitwiseAndExpression"]
    PEE["parseEqualityExpression"]
    PRE["parseRelationalExpression"]
    PSE["parseShiftExpression"]
    PAD["parseAdditiveExpression"]
    PM["parseMultiplicativeExpression"]
    PEX["parseExponentiationExpression"]
    PUE["parseUnaryExpression"]
    PUPE["parseUpdateExpression"]
    PLHSE["parseLeftHandSideExpressionAllowCall"]
    PLHS["parseLeftHandSideExpression"]
    PPE["parsePrimaryExpression"]
    
    PE --> PAE
    PAE --> PCE
    PCE --> PLO
    PLO --> PLA
    PLA --> PBO
    PBO --> PBEO
    PBEO --> PBA
    PBA --> PEE
    PEE --> PRE
    PRE --> PSE
    PSE --> PAD
    PAD --> PM
    PM --> PEX
    PEX --> PUE
    PUE --> PUPE
    PUPE --> PLHSE
    PLHSE --> PLHS
    PLHS --> PPE
```

Sources: [parser/expression.go:1200-1378](), [parser/expression.go:1001-1157](), [parser/expression.go:898-991](), [parser/expression.go:735-876]()

### Primary Expressions

Primary expressions are the basic building blocks, parsed by `parsePrimaryExpression()`, and include:

- Identifiers
- Literals (string, number, boolean, null, regex)
- Object literals
- Array literals
- Function expressions
- Class expressions
- Template literals
- Parenthesized expressions

The parser handles nesting and recursion through mutual calls between expression and statement parsing functions.

Sources: [parser/expression.go:20-104](), [parser/expression.go:500-550](), [parser/expression.go:251-441]()

### Advanced Expression Features

The expression parser handles modern JavaScript features including:

- Arrow functions (with various parameter forms)
- Destructuring patterns (array and object)
- Spread/rest operators
- Optional chaining (`?.`)
- Nullish coalescing (`??`)
- Tagged template literals

Sources: [parser/expression.go:1158-1198](), [parser/expression.go:1408-1534](), [parser/expression.go:710-786]()

## Statement Parsing

Statement parsing begins with the `parseStatement()` method, which dispatches to specialized parsers based on the current token. The statement parser creates appropriate AST nodes for various JavaScript statements.

### Statement Type Decision Tree

```mermaid
graph TD
    PS["parseStatement()"] --> |token switch| Decision
    Decision -->|token.Semicolon| Empty["parseEmptyStatement()"]
    Decision -->|token.LeftBrace| Block["parseBlockStatement()"]
    Decision -->|token.If| If["parseIfStatement()"]
    Decision -->|token.Do| Do["parseDoWhileStatement()"]
    Decision -->|token.While| While["parseWhileStatement()"]
    Decision -->|token.For| For["parseForOrForInStatement()"]
    Decision -->|token.Break| Break["parseBreakStatement()"]
    Decision -->|token.Continue| Continue["parseContinueStatement()"]
    Decision -->|token.Return| Return["parseReturnStatement()"]
    Decision -->|token.With| With["parseWithStatement()"]
    Decision -->|token.Switch| Switch["parseSwitchStatement()"]
    Decision -->|token.Throw| Throw["parseThrowStatement()"]
    Decision -->|token.Try| Try["parseTryStatement()"]
    Decision -->|token.Debugger| Debugger["parseDebuggerStatement()"]
    Decision -->|token.Var/Let/Const| VarDec["parseLexicalDeclaration()"]
    Decision -->|token.Function| FuncDec["parseFunctionDeclaration()"]
    Decision -->|token.Class| ClassDec["parseClassDeclaration()"]
    Decision -->|token.Async| Async["parseMaybeAsyncFunction()"]
    Decision -->|default| ExprStmt["parseExpression() + ExpressionStatement"]
    
    ExprStmt -->|identifier + colon| Label["Labelled Statement"]
```

Sources: [parser/statement.go:31-120](), [parser/statement.go:637-728](), [parser/statement.go:741-956]()

### Control Flow Statements

The parser handles a variety of control flow statements:

- If-else statements
- Loops (while, do-while, for, for-in, for-of)
- Switch statements with case clauses
- Try-catch-finally blocks
- Break and continue with optional labels

Sources: [parser/statement.go:758-819](), [parser/statement.go:500-547](), [parser/statement.go:122-155](), [parser/statement.go:836-917]()

### Declarations

The statement parser handles declarations including:

- Function declarations (regular, async, generator)
- Class declarations with methods and fields
- Variable declarations (var, let, const)
- Method definitions within classes and objects

Sources: [parser/statement.go:198-265](), [parser/statement.go:290-441](), [parser/statement.go:741-756]()

## Scope Management

The parser maintains scope information during parsing, which is crucial for implementing JavaScript's scoping rules correctly. The scope tracking affects:

- Let/const handling in different contexts
- Function parameters
- Block scopes
- Function body scopes
- Module scopes

Key scope flags include:
- `allowLet` - Whether let declarations are allowed in the current context
- `allowYield` - Whether yield expressions are allowed (inside generators)
- `allowAwait` - Whether await expressions are allowed (inside async functions)
- `inFunction` - Whether we're parsing inside a function
- `inIteration` - Whether we're inside a loop
- `inAsync` - Whether we're in an async context
- `labels` - Currently active statement labels

Sources: [parser/statement.go:576-583](), [parser/statement.go:256-265](), [parser/statement.go:97-105]()

## Error Handling and Recovery

The parser implements error recovery mechanisms to continue parsing after encountering syntax errors. This allows it to report multiple errors in a single parse and generate a partial AST even when the source has errors.

The main recovery techniques include:

- Synchronization at statement boundaries
- Insertion of missing tokens in common error cases
- Creation of BadStatement and InvalidExpression nodes
- State tracking with mark/restore capabilities
- Limiting maximum recovery attempts to prevent infinite loops

Sources: [parser/statement.go:919-950](), [parser/expression.go:101-104](), [parser/expression.go:1253-1325](), [parser/lexer.go:201-227]()

## API and Usage

The main entry point to the Parser System is the `ParseFile` function, which takes a source string and returns an AST:

```go
func ParseFile(src string) (*ast.Program, error)
```

This function creates a new parser, initializes it with the source, and triggers the parsing process.

### Parsing Process Steps

1. Create a new parser instance with the source code
2. Initialize the parser state (token stream, scope, etc.)
3. Enter the top-level scope
4. Parse the program by processing statements until EOF
5. Return the AST (Program node) and any encountered errors

Sources: [parser/parser.go:50-63](), [parser/statement.go:821-828](), [parser/parser.go:66-120]()

## Conclusion

The Parser System in go-fAST implements a complete JavaScript/ECMAScript parser that converts source code into an Abstract Syntax Tree. It supports modern JavaScript features and provides error recovery for robustness. The recursive descent implementation with precedence climbing allows for a clean translation of the language grammar into code, while the scope tracking ensures correct semantics for JavaScript's variable scoping rules.

---

