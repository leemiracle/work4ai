<!-- source: DeepWiki mcp.deepwiki.com · repo munificent/craftinginterpreters · page 3 Java Implementation (jlox) · fetched 2026-11-17 -->

# Java Implementation (jlox)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/parsing-expressions.md](book/parsing-expressions.md)
- [book/representing-code.md](book/representing-code.md)
- [book/scanning.md](book/scanning.md)
- [java/com/craftinginterpreters/lox/AstPrinter.java](java/com/craftinginterpreters/lox/AstPrinter.java)
- [java/com/craftinginterpreters/lox/Interpreter.java](java/com/craftinginterpreters/lox/Interpreter.java)
- [java/com/craftinginterpreters/lox/Lox.java](java/com/craftinginterpreters/lox/Lox.java)
- [java/com/craftinginterpreters/lox/LoxClass.java](java/com/craftinginterpreters/lox/LoxClass.java)
- [java/com/craftinginterpreters/lox/LoxFunction.java](java/com/craftinginterpreters/lox/LoxFunction.java)
- [java/com/craftinginterpreters/lox/LoxInstance.java](java/com/craftinginterpreters/lox/LoxInstance.java)
- [java/com/craftinginterpreters/lox/Parser.java](java/com/craftinginterpreters/lox/Parser.java)
- [java/com/craftinginterpreters/lox/Resolver.java](java/com/craftinginterpreters/lox/Resolver.java)
- [java/com/craftinginterpreters/tool/GenerateAst.java](java/com/craftinginterpreters/tool/GenerateAst.java)
- [site/contents.html](site/contents.html)
- [site/parsing-expressions.html](site/parsing-expressions.html)
- [site/representing-code.html](site/representing-code.html)
- [site/scanning.html](site/scanning.html)

</details>



jlox is the tree-walk interpreter implementation of the Lox programming language, written in Java. It serves as a clear, readable implementation that prioritizes code clarity over performance. Unlike the C implementation (clox) that uses bytecode compilation (see [C Implementation (clox)](#4)), jlox directly interprets the Abstract Syntax Tree (AST) without any intermediate representation.

## Architecture Overview

The jlox interpreter follows a traditional compiler/interpreter pipeline with distinct phases:

```mermaid
graph TD
    Source["Source Code"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Parser["Parser"]
    Parser -->|"AST"| Resolver["Resolver"]
    Resolver -->|"Resolved AST"| Interpreter["Interpreter"]
    Interpreter --> Output["Program Output"]
    
    ErrorReporter["Error Reporter"] -.->|"Reports errors"| Scanner
    ErrorReporter -.->|"Reports errors"| Parser
    ErrorReporter -.->|"Reports errors"| Resolver
    ErrorReporter -.->|"Reports errors"| Interpreter
```

Sources: [java/com/craftinginterpreters/lox/Lox.java:63-105]()

## Core Components

### Lox Class

The `Lox` class serves as the main entry point for the interpreter:
- Handles loading and running files (`runFile()`)
- Provides an interactive REPL (`runPrompt()`)
- Manages centralized error reporting
- Coordinates the interpretation pipeline

```mermaid
classDiagram
    Lox --> Scanner : creates
    Lox --> Parser : creates
    Lox --> Resolver : creates
    Lox --> Interpreter : uses
    
    class Lox {
        +static void main(String[] args)
        +static void runFile(String path)
        +static void runPrompt()
        +static void run(String source)
        +static void error(int line, String message)
        +static void error(Token token, String message)
        +static void runtimeError(RuntimeError error)
    }
```

Sources: [java/com/craftinginterpreters/lox/Lox.java:12-59]()

### Scanner (Lexical Analysis)

The `Scanner` converts source code text into a sequence of tokens:
- Reads individual characters from the source code
- Groups them into meaningful lexemes (like identifiers, keywords, literals)
- Creates `Token` objects with type, lexeme, literal value, and line information

Sources: [java/com/craftinginterpreters/lox/Scanner.java]()

### Parser (Syntax Analysis)

The `Parser` implements a recursive descent parser that:
- Consumes tokens from the Scanner
- Constructs an Abstract Syntax Tree (AST)
- Handles syntax errors
- Follows the grammar rules defined for Lox

Sources: [java/com/craftinginterpreters/lox/Parser.java:14-33]()

### AST Classes

The AST is structured using generated classes from the metaprogramming tool `GenerateAst`:

```mermaid
classDiagram
    Expr <|-- Binary
    Expr <|-- Unary
    Expr <|-- Literal
    Expr <|-- Grouping
    Expr <|-- Variable
    Expr <|-- Assign
    
    Stmt <|-- Expression
    Stmt <|-- Print
    Stmt <|-- Var
    Stmt <|-- Block
    Stmt <|-- If
    Stmt <|-- While
    Stmt <|-- Function
    Stmt <|-- Return
    Stmt <|-- Class
    
    class Expr {
        +accept(Visitor visitor)
    }
    class Stmt {
        +accept(Visitor visitor)
    }
```

The AST uses the Visitor design pattern, allowing operations on the syntax tree without modifying the node classes themselves.

Sources: [java/com/craftinginterpreters/tool/GenerateAst.java:16-51](), [java/com/craftinginterpreters/tool/GenerateAst.java:92-136]()

### Resolver (Static Analysis)

The `Resolver` performs static analysis before interpretation:
- Resolves variable references to their declarations
- Detects variable usage errors (like using a variable in its own initializer)
- Analyzes scopes and builds information for the interpreter to efficiently access variables

Sources: [java/com/craftinginterpreters/lox/Resolver.java:9-20]()

### Interpreter (Execution)

The `Interpreter` executes the program by walking the AST:
- Implements the Visitor pattern for both expressions and statements
- Evaluates expressions to produce values
- Executes statements for their side effects
- Manages runtime environment and variable bindings
- Handles runtime errors

Sources: [java/com/craftinginterpreters/lox/Interpreter.java:21-33](), [java/com/craftinginterpreters/lox/Interpreter.java:65-75]()

## Key Language Features Implementation

### Environment and Scope

Variable scopes are managed through linked `Environment` objects:

```mermaid
graph TD
    GlobalEnv["Global Environment"] 
    FunctionEnv["Function Environment"]
    BlockEnv["Block Environment"]
    
    BlockEnv -->|"enclosing"| FunctionEnv
    FunctionEnv -->|"enclosing"| GlobalEnv
```

- Each new scope (function or block) creates a new `Environment`
- Environments form a chain that reflects lexical scoping
- Variable lookups traverse the chain to find the right binding

Sources: [java/com/craftinginterpreters/lox/Interpreter.java:27-30]()

### Functions and Closures

Functions are implemented through the `LoxFunction` class:
- Captures the lexical environment at definition time (creating closures)
- Stores the function's declaration (parameters and body)
- Implements the `LoxCallable` interface for function invocation
- Handles return values using a specialized exception mechanism

Sources: [java/com/craftinginterpreters/lox/LoxFunction.java:6-29]()

### Object System

The object-oriented features of Lox are implemented with three main classes:

```mermaid
classDiagram
    LoxCallable <|-- LoxFunction
    LoxCallable <|-- LoxClass
    LoxClass --> LoxClass : superclass
    LoxClass --> LoxFunction : methods
    LoxInstance --> LoxClass : klass
    LoxInstance --> "Map<String, Object>" : fields
    
    class LoxClass {
        +String name
        +LoxClass superclass
        +Map<String, LoxFunction> methods
        +LoxFunction findMethod(String name)
    }
    
    class LoxInstance {
        +get(Token name)
        +set(Token name, Object value)
    }
    
    class LoxFunction {
        +bind(LoxInstance instance)
    }
```

- `LoxClass` - Represents class definitions and creates instances
- `LoxInstance` - Represents object instances with fields and methods
- `LoxFunction` - Provides method binding with `this` reference

Sources: [java/com/craftinginterpreters/lox/LoxClass.java:11-16](), [java/com/craftinginterpreters/lox/LoxInstance.java:7-11]()

## Error Handling

jlox implements a robust error reporting system:
- Syntax errors - reported during scanning and parsing
- Static errors - detected during variable resolution
- Runtime errors - caught during interpretation

The interpreter tracks error states and avoids executing code with known errors.

Sources: [java/com/craftinginterpreters/lox/Lox.java:109-118]()

## Interpretation Pipeline Flow

The complete interpretation process flows as follows:

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant Scanner as "Scanner"
    participant Parser as "Parser"
    participant Resolver as "Resolver"
    participant Interpreter as "Interpreter"
    
    Source->>Scanner: Input text
    Scanner->>Parser: List<Token> tokens
    Parser->>Resolver: List<Stmt> statements (AST)
    Resolver->>Interpreter: Resolved variable references
    Interpreter->>Interpreter: execute statements
    Note over Interpreter: Evaluates expressions<br>Executes statements<br>Manages environment
```

Sources: [java/com/craftinginterpreters/lox/Lox.java:63-105]()

## Summary

jlox provides a complete implementation of the Lox language using a tree-walk interpreter approach. Its design prioritizes clarity and maintainability over performance, making it an excellent learning tool for understanding language implementation. The separation of concerns between scanning, parsing, static analysis, and interpretation follows traditional compiler design principles while the visitor pattern provides an elegant way to operate on the AST.

While not as efficient as a bytecode or machine code implementation, the tree-walk approach in jlox offers a straightforward path to understanding interpreter construction without the complexity of code generation and virtual machine design.

---

