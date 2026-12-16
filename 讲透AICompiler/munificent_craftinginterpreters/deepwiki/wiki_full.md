# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [book/a-map-of-the-territory.md](book/a-map-of-the-territory.md)
- [book/introduction.md](book/introduction.md)
- [book/the-lox-language.md](book/the-lox-language.md)
- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)
- [site/a-map-of-the-territory.html](site/a-map-of-the-territory.html)
- [site/introduction.html](site/introduction.html)
- [site/the-lox-language.html](site/the-lox-language.html)
- [tool/bin/test.dart](tool/bin/test.dart)
- [tool/lib/src/mustache.dart](tool/lib/src/mustache.dart)
- [tool/lib/src/page_parser.dart](tool/lib/src/page_parser.dart)
- [tool/lib/src/term.dart](tool/lib/src/term.dart)
- [tool/pubspec.lock](tool/pubspec.lock)
- [tool/pubspec.yaml](tool/pubspec.yaml)

</details>



This document provides a comprehensive overview of the Crafting Interpreters repository, which contains two complete implementations of the Lox programming language along with the source for the "Crafting Interpreters" book. The repository demonstrates how to build interpreters from scratch using two different approaches: a tree-walk interpreter in Java (jlox) and a bytecode virtual machine in C (clox).

For detailed information about the Lox language itself, see [The Lox Language](#2). For specific implementation details, refer to the [Java Implementation (jlox)](#3) or [C Implementation (clox)](#4) documentation.

## Repository Structure

The repository is organized into several main components:

- `book/`: Markdown source files for the book content
- `java/`: Source code for the Java implementation (jlox)
- `c/`: Source code for the C implementation (clox)
- `site/`: Generated HTML files for the published book
- `tool/`: Build system written in Dart

Sources: [README.md:1-66]()

## The Lox Language

Lox is a dynamically-typed, garbage-collected programming language with C-like syntax. It supports variables, functions, classes, inheritance, and closures. The language was designed to be small enough to implement in a book but complete enough to demonstrate key programming language concepts.

Key language features include:

- **Data Types**: Numbers, strings, Booleans, nil, functions, classes, and instances
- **Expressions**: Arithmetic, comparison, logical operators, etc.
- **Statements**: Variable declarations, control flow, functions, classes
- **Object-Oriented Programming**: Classes, methods, inheritance
- **First-class Functions**: Functions can be passed as arguments and stored in variables
- **Closures**: Functions capture and remember their surrounding lexical scope

```mermaid
graph TD
    subgraph "Lox Syntax Elements"
        Expressions["Expressions"] --> Literals["Literals\n(numbers, strings, etc.)"]
        Expressions --> Operators["Operators\n(arithmetic, comparison, etc.)"]
        Expressions --> FunctionCalls["Function Calls"]
        
        Statements["Statements"] --> VariableDeclarations["Variable Declarations"]
        Statements --> ControlFlow["Control Flow\n(if, while, for)"]
        Statements --> FunctionDeclarations["Function Declarations"]
        Statements --> ClassDeclarations["Class Declarations"]
        Statements --> Print["Print Statements"]
    end
```

Sources: [site/the-lox-language.html:110-326](), [book/the-lox-language.md:5-235]()

## Implementation Approaches

The repository contains two distinct implementations of Lox:

### jlox - Tree-walk Interpreter (Java)

The Java implementation is a classic tree-walk interpreter that:
1. Scans source code into tokens
2. Parses tokens into an Abstract Syntax Tree (AST)
3. Resolves variables
4. Directly interprets the AST by walking the tree

### clox - Bytecode Virtual Machine (C)

The C implementation is a bytecode virtual machine that:
1. Scans source code into tokens
2. Compiles directly to bytecode (without building an explicit AST)
3. Executes the bytecode in a virtual machine
4. Manages memory using a mark-sweep garbage collector

```mermaid
graph LR
    subgraph "Implementation Comparison"
        subgraph "jlox (Java)"
            jSource["Source Code"] --> jScanner["Scanner"]
            jScanner --> jParser["Parser"]
            jParser --> jAST["AST"]
            jAST --> jResolver["Resolver"]
            jResolver --> jInterpreter["Interpreter"]
            jInterpreter --> jResult["Result"]
        end
        
        subgraph "clox (C)"
            cSource["Source Code"] --> cScanner["Scanner"]
            cScanner --> cCompiler["Compiler"]
            cCompiler --> cBytecode["Bytecode"]
            cBytecode --> cVM["Virtual Machine"]
            cVM --> cResult["Result"]
        end
    end
```

Sources: [c/compiler.c:22-1587](), [c/vm.c:27-100](), [site/a-map-of-the-territory.html:99-267]()

## clox Architecture

The C implementation (clox) consists of several interconnected components:

### Scanner

The scanner reads source code and breaks it into tokens, handling lexical analysis.

### Compiler

The compiler converts tokens directly into bytecode without building an intermediate AST representation. It performs:
- Parsing expressions and statements 
- Variable resolution
- Function and class declaration compilation
- Bytecode generation

```mermaid
graph TD
    subgraph "Compiler Pipeline"
        Source["Source Code"] --> Scanner["Scanner"]
        Scanner --> |"Tokens"| Compiler["Compiler"]
        Compiler --> |"Parse"| ParsePrecedence["parsePrecedence()"]
        ParsePrecedence --> Expression["expression()"]
        ParsePrecedence --> Binary["binary()"]
        ParsePrecedence --> Unary["unary()"]
        Expression --> Statement["statement()"]
        Statement --> Declaration["declaration()"]
        Compiler --> |"Bytecode"| Chunk["Chunk"]
    end
```

Sources: [c/compiler.c:22-280](), [c/compiler.c:402-866]()

### Chunk

A chunk represents a sequence of bytecode instructions along with related data like constants and line number information.

```mermaid
flowchart TD
    subgraph "Bytecode Structure"
        Chunk["Chunk"] --> Code["code[]\n(bytecode instructions)"]
        Chunk --> Constants["constants\n(ValueArray)"]
        Chunk --> Lines["lines[]\n(line number information)"]
    end
```

Sources: [c/chunk.h:1-78]()

### Virtual Machine

The VM executes bytecode instructions and manages runtime state, including:
- Instruction dispatch
- Stack operations
- Memory management
- Garbage collection
- Runtime error handling

```mermaid
flowchart TD
    subgraph "Virtual Machine Architecture"
        VM["VM"] --> Stack["stack[]"]
        VM --> Frames["CallFrame[]"]
        VM --> IP["instruction pointer"]
        VM --> Objects["objects (linked list)"]
        VM --> Globals["globals (hash table)"]
        VM --> Strings["strings (hash table)"]
        VM --> GC["Garbage Collector"]
        
        Frames --> Closure["closure (function)"]
        Frames --> LocalIP["ip (instruction pointer)"]
        Frames --> Slots["slots (stack view)"]
    end
```

Sources: [c/vm.h:9-109](), [c/vm.c:395-455](), [c/vm.c:477-830]()

### Object System

The object system implements various runtime objects:
- Strings
- Functions and closures
- Classes and instances
- Native functions
- Upvalues (for closures)

```mermaid
classDiagram
    class Obj {
        +ObjType type
        +bool isMarked
        +Obj* next
    }
    
    class ObjString {
        +Obj obj
        +int length
        +char* chars
        +uint32_t hash
    }
    
    class ObjFunction {
        +Obj obj
        +int arity
        +int upvalueCount
        +Chunk chunk
        +ObjString* name
    }
    
    class ObjClosure {
        +Obj obj
        +ObjFunction* function
        +ObjUpvalue** upvalues
        +int upvalueCount
    }
    
    class ObjClass {
        +Obj obj
        +ObjString* name
        +Table methods
    }
    
    class ObjInstance {
        +Obj obj
        +ObjClass* klass
        +Table fields
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
```

Sources: [c/object.h:11-219](), [c/object.c:12-253]()

### Memory Management

The memory management system allocates and frees memory, with a garbage collector to automatically reclaim unused objects:
- Mark-sweep garbage collection algorithm
- Object allocation and freeing
- Memory usage tracking
- Runtime roots identification (stack, globals, etc.)

```mermaid
flowchart TD
    subgraph "Garbage Collection Process"
        Allocation["Object Allocation"] --> |"Trigger\nCollection"| MarkRoots["Mark Roots\n(stack, globals, upvalues)"]
        MarkRoots --> TraceReferences["Trace References\n(transitive closure)"]
        TraceReferences --> Sweep["Sweep Unmarked Objects"]
        Sweep --> |"Reclaim\nMemory"| Allocation
    end
```

Sources: [c/memory.c:19-349]()

## Build System

The repository includes a Dart-based build system that:
- Processes book Markdown content
- Extracts and compiles code snippets
- Generates the HTML site
- Provides a development server

Sources: [tool/pubspec.yaml:1-18](), [README.md:77-110]()

## Running the Interpreters

After building the project, you can run either interpreter from the root of the repository:

```
./clox    # Run the C implementation
./jlox    # Run the Java implementation
```

Both interpreters accept a file path to run a Lox script or can be run without arguments for an interactive REPL session.

Sources: [README.md:67-76]()

---

# Page: The Lox Language

# The Lox Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/a-map-of-the-territory.md](book/a-map-of-the-territory.md)
- [book/appendix-i.md](book/appendix-i.md)
- [book/introduction.md](book/introduction.md)
- [book/the-lox-language.md](book/the-lox-language.md)
- [site/a-map-of-the-territory.html](site/a-map-of-the-territory.html)
- [site/appendix-i.html](site/appendix-i.html)
- [site/appendix-ii.html](site/appendix-ii.html)
- [site/introduction.html](site/introduction.html)
- [site/the-lox-language.html](site/the-lox-language.html)

</details>



This page provides a detailed description of the Lox programming language implemented in the Crafting Interpreters project. Lox is a high-level, dynamically typed language with a C-style syntax that serves as the demonstration language for the book's two implementations: a tree-walk interpreter in Java (jlox) and a bytecode virtual machine in C (clox). This page focuses on the language itself rather than its implementations, which are covered in [Java Implementation (jlox)](#3) and [C Implementation (clox)](#4).

## Language Design Philosophy

Lox is designed to be a compact yet expressive language that illustrates fundamental programming language concepts without excessive complexity. It balances familiar syntax with powerful features, drawing inspiration from JavaScript, Scheme, and Lua.

```mermaid
graph TD
    subgraph "Lox Language Features"
        Dynamic["Dynamic Typing"] --> Features["Lox Features"]
        GC["Automatic Memory Management"] --> Features
        Closures["First-class Functions & Closures"] --> Features
        OOP["Class-based OOP"] --> Features
        Lexical["Lexical Scoping"] --> Features
    end
```

Sources: [book/the-lox-language.md:104-142](), [book/the-lox-language.md:698-736]()

## Data Types

Lox has a small set of built-in data types:

| Type | Description | Examples |
|------|-------------|----------|
| Booleans | Logical values | `true`, `false` |
| Numbers | Double-precision floating point | `123`, `12.34` |
| Strings | Text in double quotes | `"hello"`, `""` |
| Nil | Absence of value | `nil` |
| Functions | First-class callable objects | `fun add(a, b) { return a + b; }` |
| Classes | Object templates | `class Person { ... }` |
| Instances | Objects created from classes | `Person()` |

```mermaid
graph TD
    subgraph "Lox Type System"
        Value["Value"] --> Boolean["Boolean"]
        Value --> Number["Number (double-precision)"]
        Value --> String["String"]
        Value --> Nil["nil"]
        Value --> Object["Object"]
        Object --> Function["Function"]
        Object --> Class["Class"]
        Object --> Instance["Instance"]
    end
```

Sources: [book/the-lox-language.md:162-235](), [site/the-lox-language.html:216-276]()

## Grammar Structure

Lox's grammar follows a hierarchical structure, from programs down to individual expressions.

```mermaid
graph TD
    subgraph "Lox Grammar Structure"
        Program["Program"] --> Declaration["Declaration"]
        Declaration --> ClassDecl["ClassDecl"]
        Declaration --> FunDecl["FunDecl"]
        Declaration --> VarDecl["VarDecl"]
        Declaration --> Statement["Statement"]
        
        Statement --> ExprStmt["ExprStmt"]
        Statement --> ForStmt["ForStmt"]
        Statement --> IfStmt["IfStmt"]
        Statement --> PrintStmt["PrintStmt"]
        Statement --> ReturnStmt["ReturnStmt"]
        Statement --> WhileStmt["WhileStmt"]
        Statement --> Block["Block"]
        
        ExprStmt --> Expression["Expression"]
        Expression --> Assignment["Assignment"]
        Assignment --> LogicOr["Logic_Or"]
        LogicOr --> LogicAnd["Logic_And"]
        LogicAnd --> Equality["Equality"]
    end
```

Sources: [book/appendix-i.md:6-97](), [site/appendix-i.html:85-160]()

## Expressions

Expressions in Lox produce values and follow a precedence hierarchy similar to C-family languages.

### Expression Hierarchy

```mermaid
graph TD
    subgraph "Expression Precedence (Highest to Lowest)"
        Primary["Primary (literals, identifiers, grouping)"] --> Unary["Unary (!, -)"]
        Unary --> Factor["Factor (*, /)"]
        Factor --> Term["Term (+, -)"]
        Term --> Comparison["Comparison (<, >, <=, >=)"]
        Comparison --> Equality["Equality (==, !=)"]
        Equality --> LogicAnd["Logic AND (and)"]
        LogicAnd --> LogicOr["Logic OR (or)"]
        LogicOr --> Assignment["Assignment (=)"]
    end
```

### Expression Types

Lox supports the following expression types:

1. **Literals** - Direct values like `123`, `"text"`, `true`, `false`, `nil`
2. **Unary expressions** - Single operand expressions like `-x` or `!condition`
3. **Binary expressions** - Two operand expressions like `a + b` or `x == y`
4. **Logical expressions** - Short-circuiting `and` and `or` operations
5. **Grouping** - Parenthesized expressions for precedence: `(a + b) * c`
6. **Variable references** - Using a variable's name to access its value
7. **Assignment** - Setting a variable's value: `name = value`
8. **Call expressions** - Function calls: `function(arg1, arg2)`
9. **Property access** - Getting object properties: `object.property`
10. **Method calls** - Invoking methods: `object.method()`
11. **Super calls** - Accessing superclass methods: `super.method()`
12. **This expressions** - Referring to the current object: `this`

Sources: [book/the-lox-language.md:236-381](), [site/the-lox-language.html:276-374](), [site/appendix-i.html:131-160]()

## Statements

Statements in Lox produce effects rather than values. They form the basic building blocks of Lox programs.

### Statement Types

```mermaid
graph TD
    subgraph "Lox Statement Types"
        Stmt["Statement"] --> ExprStmt["Expression Statement\n(expr;)"]
        Stmt --> PrintStmt["Print Statement\n(print expr;)"]
        Stmt --> VarDecl["Variable Declaration\n(var name = expr;)"]
        Stmt --> Block["Block\n({ statements... })"]
        Stmt --> IfStmt["If Statement\n(if (cond) stmt else stmt)"]
        Stmt --> WhileStmt["While Loop\n(while (cond) stmt)"]
        Stmt --> ForStmt["For Loop\n(for (init; cond; incr) stmt)"]
        Stmt --> FunDecl["Function Declaration\n(fun name() {})"]
        Stmt --> ReturnStmt["Return Statement\n(return expr;)"]
        Stmt --> ClassDecl["Class Declaration\n(class Name {})"]
    end
```

Sources: [book/the-lox-language.md:382-426](), [site/the-lox-language.html:371-424](), [site/appendix-i.html:107-130]()

## Variables and Scope

Lox uses lexical scoping for variables, similar to most modern languages. Variables are declared with the `var` keyword and can hold any type of value.

```mermaid
graph TD
    subgraph "Lox Variable Scoping"
        GlobalScope["Global Scope"] --> FunctionScope1["Function Scope"]
        FunctionScope1 --> BlockScope1["Block Scope"]
        GlobalScope --> FunctionScope2["Function Scope"]
        FunctionScope2 --> BlockScope2["Block Scope"]
        BlockScope2 --> NestedBlock["Nested Block Scope"]
        
        BlockScope1 --- Var1["var x (shadowing outer x)"]
        FunctionScope1 --- Var2["var y"]
        GlobalScope --- Var3["var x"]
    end
```

Key variable rules:
- Variables must be declared before use
- Variables default to `nil` if no initializer is provided
- Global variables are accessible throughout the program
- Local variables are only accessible in their block and nested blocks
- Inner scopes can shadow variables from outer scopes

Sources: [book/the-lox-language.md:427-467](), [site/the-lox-language.html:400-426]()

## Control Flow

Lox provides standard control flow constructs borrowed from C-style languages.

### Conditional Execution
- `if (condition) { ... } else { ... }` - Executes code conditionally

### Loops
- `while (condition) { ... }` - Repeats as long as condition is true
- `for (initializer; condition; increment) { ... }` - Classic C-style loop

### Logical Operators
- `and` - Short-circuiting logical AND
- `or` - Short-circuiting logical OR

Sources: [book/the-lox-language.md:468-538](), [site/the-lox-language.html:425-467]() 

## Functions

Functions in Lox are first-class values, meaning they can be stored in variables, passed as arguments, and returned from other functions.

### Function Declaration

```
fun name(param1, param2) {
  // function body
  return value; // optional
}
```

If a function doesn't explicitly return a value, it implicitly returns `nil`.

### Function Calls

Functions are called using parentheses with comma-separated arguments:
```
name(arg1, arg2);
```

### Closures

Lox supports closures, allowing functions to capture and remember variables from their surrounding scope, even after that scope has exited:

```mermaid
graph TD
    subgraph "Closure Example"
        OuterFun["function outerFunction()"] --> DeclareVar["var x = 10"]
        DeclareVar --> DefineInner["function innerFunction() { print x; }"]
        DefineInner --> ReturnInner["return innerFunction"]
        
        Call["var closure = outerFunction()"] --> Execute["closure() // Prints 10"]
    end
```

Sources: [book/the-lox-language.md:539-694](), [site/the-lox-language.html:476-589]()

## Classes and Object-Oriented Programming

Lox supports class-based object-oriented programming with single inheritance.

### Class Declaration

```
class ClassName {
  method1(param1, param2) {
    // method body
  }
  
  method2() {
    // method body
  }
}
```

### Instantiation and Method Calls

```mermaid
flowchart LR
    subgraph "Class-Based OOP in Lox"
        Class["class Circle"] --> Instance["var circle = Circle()"]
        Instance --> Method["circle.area()"]
        
        Class --> Fields["Instance Fields\n(stored in instance)"]
        Class --> Methods["Methods\n(stored in class)"]
    end
```

### Inheritance

Lox supports single inheritance using the `<` operator:

```
class Child < Parent {
  // Child methods and overrides
}
```

### Special Keywords

- `this` - Refers to the current instance
- `super` - Refers to the parent class, enabling access to overridden methods

Sources: [book/the-lox-language.md:695-1020](), [site/the-lox-language.html:590-886]()

## Standard Library

Lox has a minimal standard library:

| Feature | Description |
|---------|-------------|
| `print` | Built-in statement to display values |
| `clock()` | Native function returning current time in seconds |

The standard library is deliberately small since the focus of the project is on implementing the language rather than building a comprehensive standard library.

Sources: [book/the-lox-language.md:1021-1023](), [site/the-lox-language.html:886-900]()

## Complete Grammar

Lox's grammar can be divided into two parts: the syntax grammar (which defines the structure of the language) and the lexical grammar (which defines how characters are grouped into tokens).

### Syntax Grammar

The syntax grammar defines how tokens are combined to form expressions, statements, and ultimately complete programs.

```mermaid
graph TD
    subgraph "Lox Syntax Grammar Hierarchy"
        Program["program → declaration* EOF"]
        
        Program --> Declaration["declaration"]
        Declaration --> ClassDecl["classDecl"]
        Declaration --> FunDecl["funDecl"]
        Declaration --> VarDecl["varDecl"]
        Declaration --> Statement["statement"]
        
        Statement --> ExprStmt["exprStmt"]
        Statement --> ForStmt["forStmt"]
        Statement --> IfStmt["ifStmt"]
        Statement --> PrintStmt["printStmt"]
        Statement --> ReturnStmt["returnStmt"]
        Statement --> WhileStmt["whileStmt"]
        Statement --> Block["block"]
        
        ExprStmt --> Expression["expression"]
        Expression --> Assignment["assignment"]
    end
```

### Lexical Grammar

The lexical grammar defines how characters are grouped into tokens, forming the basic building blocks used by the syntax grammar.

Key token types:
- `NUMBER`: Numeric literals (`123`, `45.67`)
- `STRING`: String literals (`"hello"`)
- `IDENTIFIER`: Variable and function names
- Keywords: (`if`, `else`, `while`, `for`, `fun`, `class`, etc.)
- Operators and symbols: (`+`, `-`, `*`, `/`, `(`, `)`, `{`, `}`, etc.)

Sources: [book/appendix-i.md:1-115](), [site/appendix-i.html:85-170]()

## Conclusion

Lox is a small but complete programming language that includes essential features like variables, control flow, functions, closures, and classes. Its design balances simplicity with expressiveness, making it an ideal vehicle for learning about programming language implementation. While not designed for production use, Lox includes all the core elements necessary to write meaningful programs and serves its primary purpose as a teaching language for the Crafting Interpreters book.

---

# Page: Java Implementation (jlox)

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

# Page: Scanning and Parsing

# Scanning and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/parsing-expressions.md](book/parsing-expressions.md)
- [book/representing-code.md](book/representing-code.md)
- [book/scanning.md](book/scanning.md)
- [site/parsing-expressions.html](site/parsing-expressions.html)
- [site/representing-code.html](site/representing-code.html)
- [site/scanning.html](site/scanning.html)

</details>



This page describes the lexical analysis (scanning) and parsing phases of the jlox interpreter. These two phases form the front-end of the interpreter, transforming raw source code first into tokens and then into an abstract syntax tree (AST) that represents the structure of the code.

## Overview

The scanning and parsing process in jlox follows a traditional compiler front-end design:

```mermaid
flowchart LR
    SourceCode["Source Code\n(String)"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Parser["Parser"]
    Parser -->|"AST"| Resolver["Resolver"]
    
    subgraph "Scanning Phase"
        Scanner
    end
    
    subgraph "Parsing Phase"
        Parser
    end
```

In this pipeline, the scanner (lexical analyzer) processes the raw source code and produces a sequence of tokens. The parser then analyzes these tokens according to the grammar rules and constructs an abstract syntax tree representing the program structure.

Sources: [site/scanning.html:105-125](), [site/representing-code.html:98-148]()

## Scanning

### Lexical Analysis Process

Scanning is the first phase in the interpreter pipeline. It takes raw source code as a series of characters and converts it into a series of tokens. Each token represents a meaningful "word" or "punctuation" in the language.

```mermaid
flowchart LR
    SourceCode["Source Code"] --> Scanner["Scanner"]
    Scanner --> TokenStream["Token Stream"]
    
    subgraph "Scanner Implementation"
        direction TB
        ScanToken["scanTokens()"]
        Recognize["scan single token"]
        Advance["advance()"]
        AddToken["addToken()"]
        
        ScanToken --> Recognize
        Recognize --> Advance
        Recognize --> AddToken
    end
    
    Scanner --- ScanToken
```

The scanner processes the source code character by character, identifying lexemes (sequences of characters that form a token) and converting them into tokens with associated metadata.

Sources: [site/scanning.html:277-291]()

### Token Structure

In jlox, a token consists of:

1. **Type**: Identifies what kind of token it is (keyword, identifier, etc.)
2. **Lexeme**: The actual string of characters that make up the token
3. **Literal Value**: For literals (like numbers and strings), the actual value
4. **Line Number**: The line where the token appears (for error reporting)

```java
class Token {
  final TokenType type;
  final String lexeme;
  final Object literal;
  final int line;
}
```

```mermaid
classDiagram
    class Token {
        +TokenType type
        +String lexeme
        +Object literal
        +int line
        +Token(TokenType, String, Object, int)
        +toString() String
    }
    
    class TokenType {
        <<enumeration>>
        LEFT_PAREN
        RIGHT_PAREN
        LEFT_BRACE
        RIGHT_BRACE
        COMMA
        DOT
        MINUS
        PLUS
        SEMICOLON
        SLASH
        STAR
        BANG
        BANG_EQUAL
        EQUAL
        EQUAL_EQUAL
        GREATER
        GREATER_EQUAL
        LESS
        LESS_EQUAL
        IDENTIFIER
        STRING
        NUMBER
        AND
        CLASS
        ELSE
        FALSE
        FUN
        FOR
        IF
        NIL
        OR
        PRINT
        RETURN
        SUPER
        THIS
        TRUE
        VAR
        WHILE
        EOF
    }
    
    Token --> TokenType
```

Sources: [site/scanning.html:334-436]()

### Scanner Implementation

The Scanner class is responsible for converting the source code into tokens. Here's how it works:

```mermaid
flowchart TD
    Start["Start"] --> Init["Initialize scanner\nwith source string"]
    Init --> ScanTokens["Call scanTokens()"]
    ScanTokens --> WhileLoop["While not at end of source"]
    WhileLoop --> StartLexeme["Set start to current position"]
    StartLexeme --> ScanToken["Scan next token"]
    ScanToken --> AddToken["Add token to list"]
    ScanToken --> HandleErrors["Handle errors if any"]
    AddToken --> WhileLoop
    HandleErrors --> WhileLoop
    WhileLoop -->|"End of source"| AddEOF["Add EOF token"]
    AddEOF --> ReturnTokens["Return list of tokens"]
```

The `Scanner` class maintains its position in the source code with two indices:
- `start`: Points to the first character of the current lexeme
- `current`: Points to the character currently being examined

Key methods in the Scanner class:
- `scanTokens()`: Main method that drives the scanning process
- `scanToken()`: Identifies and processes a single token
- `advance()`: Consumes the next character
- `addToken()`: Creates a token and adds it to the list
- `match()`: Conditional character consumption (for two-character tokens)
- `peek()` and `peekNext()`: Lookahead without consuming characters

Sources: [site/scanning.html:352-403](), [site/scanning.html:404-425]()

### Token Recognition

The scanner recognizes different types of tokens:

1. **Single-character tokens**: Punctuation like `(`, `)`, `{`, `}`, etc.
2. **One or two character tokens**: Operators like `!`, `!=`, `=`, `==`, etc.
3. **Literals**: Numbers, strings, and identifiers
4. **Keywords**: Reserved words like `if`, `else`, `for`, etc.

For complex tokens (like strings, numbers, and identifiers), the scanner uses specialized methods to consume all relevant characters before creating the token.

Sources: [site/scanning.html:426-469](), [site/scanning.html:476-512]()

## Parsing

### Grammar and Abstract Syntax Tree

The parser takes the tokens produced by the scanner and structures them into an abstract syntax tree (AST) according to Lox's grammar. The Lox expression grammar is defined as:

```
expression     → equality ;
equality       → comparison ( ( "!=" | "==" ) comparison )* ;
comparison     → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term           → factor ( ( "-" | "+" ) factor )* ;
factor         → unary ( ( "/" | "*" ) unary )* ;
unary          → ( "!" | "-" ) unary | primary ;
primary        → NUMBER | STRING | "true" | "false" | "nil"
               | "(" expression ")" ;
```

This grammar is structured to handle operator precedence correctly.

Sources: [site/representing-code.html:419-442](), [site/parsing-expressions.html:355-367]()

### AST Structure

The abstract syntax tree represents the hierarchical structure of the program. Each node in the tree corresponds to a grammar rule:

```mermaid
classDiagram
    class Expr {
        <<abstract>>
    }
    
    class Binary {
        +Expr left
        +Token operator
        +Expr right
    }
    
    class Grouping {
        +Expr expression
    }
    
    class Literal {
        +Object value
    }
    
    class Unary {
        +Token operator
        +Expr right
    }
    
    Expr <|-- Binary
    Expr <|-- Grouping
    Expr <|-- Literal
    Expr <|-- Unary
```

The AST classes are generated using metaprogramming to reduce repetitive code. The `GenerateAst` tool creates the expression classes based on their structure.

Sources: [site/representing-code.html:445-483](), [site/representing-code.html:522-545]()

### Recursive Descent Parsing

jlox uses a recursive descent parser, which is a top-down parsing technique where each grammar rule is implemented as a method. The parser class contains methods that correspond to the grammar rules:

```mermaid
flowchart TD
    Expression["expression()"] --> Equality["equality()"]
    Equality --> Comparison["comparison()"]
    Comparison --> Term["term()"]
    Term --> Factor["factor()"]
    Factor --> Unary["unary()"]
    Unary --> Primary["primary()"]
```

Each method is responsible for parsing expressions at its precedence level or higher. This hierarchical structure ensures that the parser handles operator precedence correctly.

Sources: [site/parsing-expressions.html:372-421](), [site/parsing-expressions.html:446-467]()

### Parser Implementation

The `Parser` class takes a list of tokens as input and builds an AST:

```mermaid
flowchart TB
    Start["Start"] --> Init["Initialize Parser with tokens"]
    Init --> Parse["Call parse() method"]
    Parse --> Expression["Call expression() method"]
    Expression --> BuildAST["Build AST"]
    BuildAST --> ReturnAST["Return AST"]
    
    subgraph "Parser Methods"
        direction TB
        Match["match(): Check if current token matches types"]
        Check["check(): Check current token type"]
        Advance["advance(): Consume current token"]
        Consume["consume(): Expect and consume token"]
        Error["error(): Report parsing error"]
        Synchronize["synchronize(): Recover from errors"]
    end
```

Key methods in the Parser class:
- `expression()`, `equality()`, etc.: Methods for each grammar rule
- `match()`: Checks if the current token is of the given types
- `advance()`: Consumes the current token
- `consume()`: Expects a token of a specific type and consumes it
- `error()`: Reports parsing errors
- `synchronize()`: Recovers from parsing errors

Sources: [site/parsing-expressions.html:422-519](), [site/parsing-expressions.html:539-590]()

### Error Handling

The parser includes robust error handling to detect syntax errors and recover from them. It uses "panic mode" error recovery, which:

1. Reports the error to the user
2. Synchronizes the parser state by discarding tokens until it reaches a synchronization point
3. Continues parsing to find additional errors

This approach allows the parser to report multiple errors in a single pass without getting stuck after the first error.

Sources: [site/parsing-expressions.html:621-740](), [site/parsing-expressions.html:785-813]()

## Putting It All Together

The complete scanning and parsing process transforms source code into an AST through these steps:

```mermaid
flowchart LR
    SourceCode["Source Code"] --> Lox["Lox.run()"]
    Lox --> Scanner["Scanner.scanTokens()"]
    Scanner --> Tokens["List&lt;Token&gt;"]
    Tokens --> Parser["Parser.parse()"]
    Parser --> AST["Abstract Syntax Tree"]
    
    subgraph "Token Examples"
        direction TB
        VarToken["VAR: 'var'"]
        IdentToken["IDENTIFIER: 'language'"]
        EqualToken["EQUAL: '='"]
        StringToken["STRING: '\"lox\"'"]
        SemiToken["SEMICOLON: ';'"]
    end
    
    subgraph "AST Structure"
        direction TB
        VarStmt["Variable Statement"]
        IdExpr["Identifier: 'language'"]
        LiteralExpr["Literal: 'lox'"]
        
        VarStmt --> IdExpr
        VarStmt --> LiteralExpr
    end
    
    Tokens --- VarToken
    AST --- VarStmt
```

This diagram shows how a simple Lox statement like `var language = "lox";` flows through the scanning and parsing phases.

Sources: [site/scanning.html:210-222](), [site/parsing-expressions.html:818-829]()

---

# Page: Abstract Syntax Tree

# Abstract Syntax Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/appendix-i.md](book/appendix-i.md)
- [book/parsing-expressions.md](book/parsing-expressions.md)
- [book/representing-code.md](book/representing-code.md)
- [book/scanning.md](book/scanning.md)
- [site/appendix-i.html](site/appendix-i.html)
- [site/appendix-ii.html](site/appendix-ii.html)
- [site/parsing-expressions.html](site/parsing-expressions.html)
- [site/representing-code.html](site/representing-code.html)
- [site/scanning.html](site/scanning.html)

</details>



This document provides a detailed overview of the Abstract Syntax Tree (AST) implementation in the jlox interpreter. The AST is a tree representation of the syntactic structure of Lox code, serving as the bridge between the scanner (which produces tokens) and the interpreter (which evaluates the code). For information about scanning tokens, see [Scanning and Parsing](#3.1), and for details on how the AST is evaluated, see [Expression Evaluation](#3.3).

## Overview and Purpose

An Abstract Syntax Tree represents the grammatical structure of code in a hierarchical tree-like data structure. In jlox, the AST captures the nested nature of expressions, providing a suitable structure for the interpreter to traverse and evaluate the code's semantics.

The key purposes of the AST in jlox are:

1. To represent code's structure after parsing, discarding syntactic details that aren't needed for interpretation
2. To organize expressions and statements according to their natural hierarchical relationships
3. To provide a structure that can be traversed during interpretation

```mermaid
flowchart TD
    subgraph "Interpreter Pipeline"
        direction LR
        SourceCode["Source Code"] --> Scanner["Scanner"]
        Scanner -->|"Tokens"| Parser["Parser"]
        Parser -->|"AST"| Interpreter["Interpreter"]
        Interpreter --> Result["Evaluation Result"]
    end

    subgraph "AST Structure"
        direction TB
        Expr["Expr (Base class)"] --> Binary["Binary"]
        Expr --> Unary["Unary"]
        Expr --> Literal["Literal"]
        Expr --> Grouping["Grouping"]
        Expr --> Other["...Other Expression Types"]
    end
```

Sources: [site/representing-code.html:92-117](), [site/representing-code.html:445-467]()

## AST Design

The AST in jlox follows an object-oriented design where each type of expression is represented by a different class, all inheriting from a common base class.

### Class Hierarchy

The base class of the AST is `Expr`, an abstract class that defines the structure and common behaviors for all expression types. Specific types of expressions (Binary, Unary, Literal, etc.) are implemented as nested subclasses of `Expr`.

```mermaid
classDiagram
    class Expr {
        <<abstract>>
        +accept(Visitor~R~ visitor): R
    }
    
    class Binary {
        +final Expr left
        +final Token operator
        +final Expr right
        +Binary(Expr left, Token operator, Expr right)
        +accept(Visitor~R~ visitor): R
    }
    
    class Grouping {
        +final Expr expression
        +Grouping(Expr expression)
        +accept(Visitor~R~ visitor): R
    }
    
    class Literal {
        +final Object value
        +Literal(Object value)
        +accept(Visitor~R~ visitor): R
    }
    
    class Unary {
        +final Token operator
        +final Expr right
        +Unary(Token operator, Expr right)
        +accept(Visitor~R~ visitor): R
    }
    
    Expr <|-- Binary
    Expr <|-- Grouping
    Expr <|-- Literal
    Expr <|-- Unary
```

Sources: [site/representing-code.html:474-491](), [site/appendix-ii.html:91-114]()

### Expression Types

jlox defines various expression types to represent different language constructs:

| Expression Type | Description | Fields |
|----------------|-------------|--------|
| Binary | A binary operation with two operands | `left` (Expr), `operator` (Token), `right` (Expr) |
| Grouping | A parenthesized expression | `expression` (Expr) |
| Literal | A literal value like a number or string | `value` (Object) |
| Unary | A unary operation with one operand | `operator` (Token), `right` (Expr) |
| Variable | A variable reference | `name` (Token) |
| Assign | A variable assignment | `name` (Token), `value` (Expr) |
| Logical | A logical operation (`and`/`or`) | `left` (Expr), `operator` (Token), `right` (Expr) |
| Call | A function call | `callee` (Expr), `paren` (Token), `arguments` (List<Expr>) |
| Get | Property access on an object | `object` (Expr), `name` (Token) |
| Set | Property assignment on an object | `object` (Expr), `name` (Token), `value` (Expr) |
| This | A reference to `this` | `keyword` (Token) |
| Super | A reference to a superclass method | `keyword` (Token), `method` (Token) |

Sources: [site/appendix-ii.html:118-333]()

## Metaprogramming for AST Generation

Rather than handwriting all the AST classes, jlox uses a code generation approach to create them programmatically.

### The GenerateAst Tool

A utility class called `GenerateAst` generates the `Expr.java` file containing all expression classes. This approach keeps the code DRY and maintainable, as all expression classes follow a similar pattern.

```mermaid
flowchart TD
    GenerateAst["GenerateAst.java"] -->|"Generates"| ExprJava["Expr.java"]
    subgraph "Expression Type Definitions"
        TypeDefs["Type definitions:\nBinary: Expr left, Token operator, Expr right\nGrouping: Expr expression\nLiteral: Object value\nUnary: Token operator, Expr right\n..."]
    end
    TypeDefs --> GenerateAst
    ExprJava --> |"Used by"| Parser["Parser"]
    ExprJava --> |"Used by"| Interpreter["Interpreter"]
```

Sources: [site/representing-code.html:527-594]()

The expression types are defined in a simple string format:

```
"Binary   : Expr left, Token operator, Expr right"
"Grouping : Expr expression"
"Literal  : Object value"
"Unary    : Token operator, Expr right"
```

And the generator converts these into fully implemented Java classes.

Sources: [site/representing-code.html:578-583]()

## The Visitor Pattern

The AST implementation uses the Visitor pattern to separate operations on the AST from its structure.

### Visitor Interface

The `Expr` class defines a nested `Visitor<R>` interface with a visit method for each expression type:

```java
interface Visitor<R> {
  R visitAssignExpr(Assign expr);
  R visitBinaryExpr(Binary expr);
  R visitCallExpr(Call expr);
  // ...other visit methods for each expression type
}
```

Each expression class implements an `accept()` method that delegates to the appropriate visitor method.

Sources: [site/appendix-ii.html:96-108]()

### How the Visitor Pattern Works

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ExprInstance as "Expression Instance"
    participant Visitor as "Visitor Implementation"
    
    Client->>ExprInstance: accept(visitor)
    ExprInstance->>Visitor: visitXxxExpr(this)
    Visitor-->>ExprInstance: Result of visiting
    ExprInstance-->>Client: Result
```

This pattern allows for implementing various operations on the AST (like interpretation, pretty-printing, etc.) without modifying the AST classes themselves.

Sources: [site/representing-code.html:705-759]()

## Example AST Representation

To demonstrate how Lox code is represented as an AST, consider the expression `1 + 2 * 3`. This is parsed into a tree structure where the multiplication has higher precedence:

```mermaid
graph TD
    Binary1["Binary Expression"] --> Literal1["Literal(1)"]
    Binary1 --> OpPlus["+"]
    Binary1 --> Binary2["Binary Expression"]
    Binary2 --> Literal2["Literal(2)"]
    Binary2 --> OpMult["*"]
    Binary2 --> Literal3["Literal(3)"]
```

The above expression is equivalent to `1 + (2 * 3)` because of operator precedence. The AST naturally captures this hierarchical structure.

Sources: [site/parsing-expressions.html:167-184]()

## Grammar and AST Relationship

The structure of the AST directly reflects the context-free grammar of the Lox language.

### Expression Grammar

```
expression     → assignment ;
assignment     → ( call "." )? IDENTIFIER "=" assignment | logic_or ;
logic_or       → logic_and ( "or" logic_and )* ;
logic_and      → equality ( "and" equality )* ;
equality       → comparison ( ( "!=" | "==" ) comparison )* ;
comparison     → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term           → factor ( ( "-" | "+" ) factor )* ;
factor         → unary ( ( "/" | "*" ) unary )* ;
unary          → ( "!" | "-" ) unary | call ;
call           → primary ( "(" arguments? ")" | "." IDENTIFIER )* ;
primary        → NUMBER | STRING | "true" | "false" | "nil" | "this" | IDENTIFIER | "(" expression ")" | "super" "." IDENTIFIER ;
```

Each grammar rule typically corresponds to an AST node type or a method in the parser that constructs AST nodes.

Sources: [site/appendix-i.html:136-152]()

## Conclusion

The Abstract Syntax Tree in jlox serves as the central data structure that holds the structured representation of the parsed code. Its design follows an object-oriented approach with a base `Expr` class and specific subclasses for different expression types. The use of the Visitor pattern allows for flexible operations on the AST, and the metaprogramming approach for generating AST classes helps maintain a clean and consistent codebase.

The AST bridges the gap between the linear sequence of tokens produced by the scanner and the hierarchical structure needed by the interpreter for evaluation, making it a crucial component in the implementation of the Lox language.

---

# Page: Expression Evaluation

# Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/evaluating-expressions.md](book/evaluating-expressions.md)
- [site/evaluating-expressions.html](site/evaluating-expressions.html)

</details>



This document explains how expressions are evaluated in the jlox interpreter, which is the Java implementation of the Lox language. It covers the process of converting abstract syntax tree (AST) nodes into runtime values through a tree-walk interpreter.

The expression evaluator is responsible for traversing the syntax tree and computing the result of each expression according to the language semantics. This includes handling literals, grouping, unary and binary operations, as well as proper runtime error handling.

For information about how expressions are parsed and converted into an AST, see [Scanning and Parsing](#3.1) and [Abstract Syntax Tree](#3.2).

## Value Representation

Before we can evaluate expressions, we need a way to represent Lox values in our Java implementation. Since Lox is dynamically typed, variables can store values of any type, and the type checking happens at runtime. 

The jlox interpreter uses Java's `Object` class as the foundation for representing Lox values:

| Lox type | Java representation |
|----------|---------------------|
| Any Lox value | Object |
| `nil` | `null` |
| Boolean | Boolean |
| number | Double |
| string | String |

Using `Object` allows us to determine the runtime type of values using Java's `instanceof` operator, which is essential for implementing dynamic type checking in operations like the `+` operator that behaves differently based on operand types.

Sources: [lox/Interpreter.java:234-240](), [book/evaluating-expressions.md:38-115]()

## Interpreter Architecture

The expression evaluator uses the Visitor pattern to implement evaluation logic separately from the expression tree nodes. This creates a clean separation between the syntax tree structure and the behavior applied to it.

```mermaid
classDiagram
    class Expr {
        <<abstract>>
        accept(Visitor visitor)
    }
    
    class Literal {
        Object value
        accept(Visitor visitor)
    }
    
    class Grouping {
        Expr expression
        accept(Visitor visitor)
    }
    
    class Unary {
        Token operator
        Expr right
        accept(Visitor visitor)
    }
    
    class Binary {
        Expr left
        Token operator
        Expr right
        accept(Visitor visitor)
    }
    
    class Interpreter {
        Object visitLiteralExpr(Literal expr)
        Object visitGroupingExpr(Grouping expr)
        Object visitUnaryExpr(Unary expr)
        Object visitBinaryExpr(Binary expr)
        Object evaluate(Expr expr)
        void interpret(Expr expression)
    }
    
    class "Expr.Visitor~Object~" {
        <<interface>>
        Object visitLiteralExpr(Literal expr)
        Object visitGroupingExpr(Grouping expr)
        Object visitUnaryExpr(Unary expr)
        Object visitBinaryExpr(Binary expr)
    }
    
    Expr <|-- Literal
    Expr <|-- Grouping
    Expr <|-- Unary
    Expr <|-- Binary
    "Expr.Visitor~Object~" <|.. Interpreter
    Interpreter --> Expr : evaluates
```

The `Interpreter` class implements the `Expr.Visitor<Object>` interface, with visitor methods for each expression type that return `Object` (representing Lox values). The expression evaluation works through recursive traversal, where each node evaluates its children before performing its own operation.

Sources: [lox/Interpreter.java:204-210](), [book/evaluating-expressions.md:118-136]()

## Expression Evaluation Process

The evaluation process works by recursively traversing the syntax tree in a post-order fashion—each node evaluates its children before doing its own work. Different types of expressions are evaluated according to their semantics.

```mermaid
flowchart TD
    A["interpret(expression)"] --> B["evaluate(expression)"]
    B --> C["expr.accept(interpreter)"]
    
    C --> D{"Expression Type?"}
    
    D -->|"Literal"| E["Return literal value"]
    D -->|"Grouping"| F["Evaluate inner expression"]
    
    D -->|"Unary"| G["Evaluate operand"]
    G --> H{"Operator?"}
    H -->|"-"| I["Check and negate number"]
    H -->|"!"| J["Apply logical NOT\n(using truthiness rules)"]
    
    D -->|"Binary"| K["Evaluate left operand"]
    K --> L["Evaluate right operand"]
    L --> M{"Operator?"}
    M -->|"Arithmetic (+,-,*,/)"| N["Perform arithmetic operation\n(with type checking)"]
    M -->|"Comparison (>,>=,<,<=)"| O["Perform comparison\n(numbers only)"]
    M -->|"Equality (==,!=)"| P["Compare any types"]
    
    %% Return paths
    E --> Q["Return result"]
    F --> Q
    I --> Q
    J --> Q
    N --> Q
    O --> Q
    P --> Q
```

### Evaluating Literals

For literal expressions (numbers, strings, booleans, nil), evaluation simply returns the value that was stored in the token and transferred to the syntax tree node. This effectively converts the literal syntax into an actual runtime value.

Sources: [lox/Interpreter.java:234-240](), [book/evaluating-expressions.md:146-173]()

### Evaluating Parentheses (Grouping)

For grouping expressions, the interpreter recursively evaluates the contained expression and returns its result. The parentheses themselves don't affect the value; they only control evaluation order.

Sources: [lox/Interpreter.java:249-254](), [book/evaluating-expressions.md:175-196]()

### Evaluating Unary Expressions

For unary expressions (`-` and `!`):
1. First evaluate the operand
2. Then apply the operator to the result

- The negation operator (`-`) requires a numeric operand and negates it
- The logical NOT operator (`!`) applies Lox's truthiness rules, where `false` and `nil` are falsey, and everything else is truthy

Sources: [lox/Interpreter.java:280-294](), [book/evaluating-expressions.md:200-272]()

### Evaluating Binary Expressions

Binary expressions require evaluating both operands (in left-to-right order) before applying the operator:

1. Arithmetic operators (`+`, `-`, `*`, `/`) perform numeric operations, with `+` being overloaded to also handle string concatenation
2. Comparison operators (`>`, `>=`, `<`, `<=`) compare numeric values and return a boolean result
3. Equality operators (`==`, `!=`) compare any types, with special handling for `nil`

Sources: [lox/Interpreter.java:362-379](), [book/evaluating-expressions.md:273-373]()

## Type Checking and Runtime Errors

As a dynamically typed language, Lox performs type checking at runtime. The interpreter validates that operands have the correct types before performing operations.

```mermaid
flowchart TD
    A["Operation requires\nspecific type"] --> B{"Check operand\ntypes"}
    B -->|"Types match"| C["Perform operation"]
    B -->|"Types don't match"| D["Create RuntimeError\nwith token information"]
    D --> E["Throw RuntimeError"]
    
    F["interpret()"] --> G["try {...}"]
    G -->|"Success"| H["Display result"]
    G -->|"Catch RuntimeError"| I["Report error with line number"]
    I --> J["Set hadRuntimeError flag"]
    
    K["runFile()"] --> L{"hadRuntimeError?"}
    L -->|"Yes"| M["Exit with code 70"]
    L -->|"No"| N["Continue"]
```

For example, when evaluating a unary minus (`-`) expression, the interpreter checks if the operand is a number. If not, it throws a `RuntimeError` with the token information to pinpoint where the error occurred.

The error handling provides:
1. Descriptive error messages that explain what went wrong
2. Line number information for where the error occurred
3. A way to abort expression evaluation without crashing the entire interpreter (especially important for REPL sessions)

Sources: [lox/Interpreter.java:551-565](), [lox/RuntimeError.java:571-582](), [book/evaluating-expressions.md:380-446]()

## Putting It All Together

The entire evaluation process starts with the `interpret` method, which is the interpreter's public API:

```mermaid
sequenceDiagram
    participant Lox as "Lox"
    participant Interpreter as "Interpreter"
    participant ExprVisitors as "Visit Methods"
    participant ErrorHandler as "Error Handling"
    
    Lox->>Interpreter: interpret(expression)
    activate Interpreter
    
    Interpreter->>ExprVisitors: evaluate(expression)
    activate ExprVisitors
    
    ExprVisitors-->>Interpreter: result value (Object)
    deactivate ExprVisitors
    
    Interpreter->>Interpreter: stringify(value)
    Interpreter-->>Lox: print result
    
    alt Runtime Error Occurs
        ExprVisitors->>ErrorHandler: throw RuntimeError
        activate ErrorHandler
        ErrorHandler-->>Interpreter: catch RuntimeError
        Interpreter->>Lox: runtimeError(error)
        Lox->>Lox: set hadRuntimeError flag
        deactivate ErrorHandler
    end
    
    deactivate Interpreter
```

The integration points with the rest of the system include:

1. The `interpret` method that takes an expression AST and either produces a value or reports an error
2. The runtime error reporting mechanism that connects to the Lox class's error handling system
3. Value stringification that transforms Java objects back into Lox value representations for display

Sources: [lox/Interpreter.java:707-716](), [lox/Lox.java:767-771](), [book/evaluating-expressions.md:546-639]()

## Truthiness and Equality

A key aspect of dynamic languages is how they handle truthiness and equality for different types. In Lox:

1. **Truthiness**: `false` and `nil` are falsey, everything else is truthy (following Ruby's approach)
2. **Equality**: 
   - `nil` is only equal to `nil`
   - For other types, Lox leverages Java's `equals()` method behavior
   - There's no implicit type conversion in equality comparisons

These rules are implemented in the `isTruthy` and `isEqual` helper methods in the `Interpreter` class.

Sources: [lox/Interpreter.java:350-354](), [lox/Interpreter.java:462-468](), [book/evaluating-expressions.md:323-346]()

## Interpreter Integration

The interpreter is integrated into the main Lox class which creates a static instance of the interpreter to maintain state between REPL lines:

```java
private static final Interpreter interpreter = new Interpreter();
```

When the user runs Lox code, the parsed expression is passed to the interpreter's `interpret` method. If a runtime error occurs, it's reported to the user with the line number, and an error flag is set. In script mode, this flag causes the process to exit with an appropriate status code.

Sources: [lox/Lox.java:813-815](), [lox/Lox.java:829-832](), [book/evaluating-expressions.md:619-637]()

By implementing this expression evaluator, the jlox interpreter can now calculate arithmetic, perform string concatenation, and evaluate logical expressions—forming the foundation upon which more complex language features will be built.

---

# Page: Statements and State

# Statements and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/control-flow.md](book/control-flow.md)
- [book/resolving-and-binding.md](book/resolving-and-binding.md)
- [book/statements-and-state.md](book/statements-and-state.md)
- [site/control-flow.html](site/control-flow.html)
- [site/resolving-and-binding.html](site/resolving-and-binding.html)
- [site/statements-and-state.html](site/statements-and-state.html)

</details>



This page documents the implementation of statements and state management in the jlox interpreter. It covers the foundation for program structure through statements and introduces state management via variable declarations, environments, and scoping mechanisms. These components provide the basic building blocks needed to create meaningful programs that can store and manipulate data, rather than just calculate values.

For information about control flow statements like `if`, `while`, and `for`, see [Control Flow](#3.7). For variable resolution and binding issues, see [Variable Resolution](#3.5).

## Statement Implementation Overview

In jlox, statements form the backbone of program structure. Unlike expressions that produce values, statements perform actions and control program flow. The implementation distinguishes between statements and expressions through separate class hierarchies.

```mermaid
classDiagram
    class Stmt {
        <<abstract>>
        +accept(visitor)
    }
    class Expression {
        Expr expression
    }
    class Print {
        Expr expression
    }
    class Var {
        Token name
        Expr initializer
    }
    class Block {
        List~Stmt~ statements
    }
    
    Stmt <|-- Expression
    Stmt <|-- Print
    Stmt <|-- Var
    Stmt <|-- Block
```

Statements include:
1. **Expression statements** - Evaluate an expression for its side effects
2. **Print statements** - Output a value to the console
3. **Variable declarations** - Create named storage for values
4. **Block statements** - Group statements and create scope

Sources: [tool/GenerateAst.java:202-207](), [lox/Parser.java:223-260]()

## Parsing Statements

The parser's entry point is the `parse()` method, which parses a series of statements that make up a Lox program. The grammar rules define how these statements are structured:

```
program        → declaration* EOF ;
declaration    → varDecl | statement ;
statement      → exprStmt | printStmt | block ;
```

Each statement type has its own parsing method:

```mermaid
flowchart TD
    parse["parse()"] --> declaration["declaration()"]
    declaration --> varDeclaration["varDeclaration()"]
    declaration --> statement["statement()"]
    statement --> printStatement["printStatement()"]
    statement --> expressionStatement["expressionStatement()"]
    statement --> block["block()"]
    
    varDeclaration --> |"creates"| VarStmt["Stmt.Var"]
    printStatement --> |"creates"| PrintStmt["Stmt.Print"]
    expressionStatement --> |"creates"| ExprStmt["Stmt.Expression"]
    block --> |"creates"| BlockStmt["Stmt.Block"]
```

The `declaration()` method includes error recovery logic to handle parse errors gracefully by synchronizing at statement boundaries.

Sources: [lox/Parser.java:222-292](), [lox/Parser.java:577-622]()

## Executing Statements

The interpreter executes statements using the Visitor pattern. Each statement type has a corresponding `visit` method in the `Interpreter` class:

- `visitExpressionStmt`: Evaluates the expression and discards the result
- `visitPrintStmt`: Evaluates the expression and prints its value
- `visitVarStmt`: Creates a new variable binding in the current environment
- `visitBlockStmt`: Creates a new environment for the block's scope

```mermaid
flowchart TD
    interpret["interpret(List<Stmt>)"] --> |"for each statement"| execute["execute(Stmt)"]
    execute --> |"visitor pattern"| visitExpressionStmt["visitExpressionStmt()"]
    execute --> |"visitor pattern"| visitPrintStmt["visitPrintStmt()"]
    execute --> |"visitor pattern"| visitVarStmt["visitVarStmt()"]
    execute --> |"visitor pattern"| visitBlockStmt["visitBlockStmt()"]
```

Sources: [lox/Interpreter.java:324-349](), [lox/Interpreter.java:361-369](), [lox/Interpreter.java:376-380]()

## Environment Implementation

The Environment class is the core mechanism for storing and managing variables. It maintains a map of variable names to their values, supporting definition, lookup, and assignment operations.

```mermaid
classDiagram
    class Environment {
        +Environment enclosing
        -Map~String, Object~ values
        +define(String name, Object value)
        +get(Token name): Object
        +assign(Token name, Object value)
        +ancestor(int distance): Environment
        +getAt(int distance, String name): Object
        +assignAt(int distance, String name, Object value)
    }
    
    Environment --> "0..1" Environment: enclosing
```

When a block statement is executed, a new environment is created with the current environment as its parent, forming a chain that represents nested scopes.

Sources: [lox/Environment.java:530-536](), [lox/Environment.java:541-544](), [lox/Environment.java:581-586]()

## Variable Declaration and Access

Variables are declared using the `var` keyword, and can optionally be initialized with an expression:

```
varDecl        → "var" IDENTIFIER ( "=" expression )? ";" ;
```

The parser creates a `Var` statement that stores the variable name and its initializer expression. When executed, the interpreter evaluates the initializer (or uses `nil` if none is provided) and defines the variable in the current environment.

For variable access, a new expression type `Variable` is used, which simply stores the token for the variable name. When evaluated, the interpreter looks up the variable's value in the environment chain.

```mermaid
flowchart TD
    subgraph "Variable Declaration"
        varDecl["var x = 10;"] --> parseVar["Parse to Stmt.Var"]
        parseVar --> visitVar["visitVarStmt()"]
        visitVar --> defineVar["environment.define('x', 10)"]
    end
    
    subgraph "Variable Access"
        varExpr["print x;"] --> parseAccess["Parse to Expr.Variable"]
        parseAccess --> visitVar2["visitVariableExpr()"]
        visitVar2 --> lookupVar["environment.get(name)"]
    end
```

Sources: [lox/Parser.java:611-622](), [lox/Interpreter.java:678-689](), [lox/Interpreter.java:703-708]()

## Assignment

Assignment in Lox is an expression, not a statement, which allows it to be used within larger expressions. The syntax is:

```
assignment     → IDENTIFIER "=" assignment | equality ;
```

This makes assignment right-associative and gives it the lowest precedence of any expression.

The parser handles assignment expressions specially, first parsing the left-hand side as if it were an equality expression, then checking if it should be reinterpreted as an assignment target:

```mermaid
flowchart TD
    assignment["assignment()"] --> parseEquality["Parse as equality expression"]
    parseEquality --> isAssign{"Is '=' token?"}
    isAssign -->|Yes| parseValue["Parse right-hand value"]
    parseValue --> createAssign["Create Expr.Assign"]
    isAssign -->|No| returnExpr["Return original expression"]
```

When executing an assignment, the interpreter:
1. Evaluates the right-hand expression to get the value
2. Finds the variable in the environment chain
3. Updates the variable's value
4. Returns the assigned value as the result of the expression

Sources: [lox/Parser.java:763-793](), [lox/Interpreter.java:720-726]()

## Scope and Block Statements

Blocks create local scopes for variables and are delimited by curly braces:

```
block          → "{" declaration* "}" ;
```

When the interpreter executes a block, it:
1. Creates a new Environment with the current environment as its parent
2. Executes each statement in the block within this new environment
3. Restores the previous environment when the block ends

This environment chaining creates the lexical scoping rules that allow inner blocks to access variables from outer scopes, while also allowing inner blocks to shadow outer variables with the same name.

```mermaid
flowchart TD
    subgraph "Environment Chain Example"
        direction LR
        globalEnv["Global Environment\n{a: 1, b: 2}"]
        blockEnv["Block Environment\n{a: 3, c: 4}"]
        
        blockEnv -->|"enclosing"| globalEnv
    end
```

In this example, code in the block can access both `a` and `c` directly, as well as `b` from the global scope. The local `a` shadows the global `a`.

Sources: [lox/Interpreter.java:972-982](), [lox/Environment.java:530-536]()

## Potential Issues in Variable Resolution

This implementation works correctly for most cases, but has a subtle issue with closures and variable resolution that will be addressed in the [Variable Resolution](#3.5) section. The problem arises because environments are mutable, and closures capture a reference to the environment rather than the environment's state at the time of capture.

```mermaid
flowchart TD
    subgraph "Problem Case"
        direction TB
        code["var a = 'global';\n{\n  fun showA() {\n    print a;\n  }\n  \n  showA();\n  var a = 'block';\n  showA();\n}"]
        result["Output:\nglobal\nblock"]
    end
```

The issue is that both calls to `showA()` should print "global" due to lexical scoping rules, but the second call prints "block" because the environment has been modified after the function was defined.

Sources: [book/resolving-and-binding.md:134-145](), [book/resolving-and-binding.md:194-229]()

## Summary

The Statements and State implementation provides:

1. **Foundation for program structure** through various statement types
2. **State management** via variables and environments
3. **Scoping mechanisms** through block statements and environment chaining

This infrastructure enables Lox programs to store and manipulate data, making the language capable of expressing more complex programs beyond simple expressions.

The implementation uses the Visitor pattern throughout, separating syntax (in the form of abstract syntax trees) from semantics (in the interpreter's visitor methods). This separation makes the code maintainable and extensible, allowing for easy addition of new statement types in later chapters.

---

# Page: Functions and Closures

# Functions and Closures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/classes.md](book/classes.md)
- [book/functions.md](book/functions.md)
- [book/inheritance.md](book/inheritance.md)
- [site/classes.html](site/classes.html)
- [site/functions.html](site/functions.html)
- [site/inheritance.html](site/inheritance.html)

</details>



This document describes the implementation of functions and closures in the jlox interpreter (the tree-walk interpreter written in Java). It covers function call syntax, function declarations, function objects, native functions, return statements, and closures. For information about the bytecode implementation of functions in clox, see [C Implementation of Functions and Closures](#4.8).

## Overview

Functions are a fundamental building block in programming languages. In the jlox interpreter, functions are implemented as first-class values that can be called, passed around, and returned from other functions. The implementation includes:

1. Parsing function calls and declarations
2. Runtime representation of functions through the `LoxFunction` class
3. Function execution environment management
4. Return value handling
5. Closure implementation for capturing lexical scope

## Function Call Mechanism

Function calls in Lox use C-style syntax with parentheses following an expression that evaluates to a function.

```mermaid
flowchart TD
    subgraph "Function Call Flow"
        A["Parser: Parse Call Expression"]
        B["Interpreter: Evaluate Callee"]
        C["Interpreter: Evaluate Arguments"]
        D["Type Check: Is Callee Callable?"]
        E["Arity Check: Right Number of Arguments?"]
        F["Call the Function"]
        G["Return Value"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [lox/Parser.java:182-208](). [lox/Interpreter.java:298-309](), [lox/LoxCallable.java:1-345]()

### Grammar and Parsing

The grammar for function calls builds on the expression grammar, where a call is a primary expression followed by parentheses containing optional arguments:

```mermaid
flowchart LR
    subgraph "Function Call Grammar"
        A["unary → ( '!' | '-' ) unary | call"]
        B["call → primary ( '(' arguments? ')' )*"]
        C["arguments → expression ( ',' expression )*"]
    end
```

The parser converts this into an `Expr.Call` AST node:

```mermaid
classDiagram
    class Expr {
        <<abstract>>
    }
    class Call {
        Expr callee
        Token paren
        List~Expr~ arguments
    }
    
    Expr <|-- Call
```

Sources: [tool/GenerateAst.java:167-169](), [lox/Parser.java:182-242]()

### Function Call Execution

When the interpreter executes a function call, it:

1. Evaluates the callee expression to get a callable object
2. Evaluates each argument expression in order
3. Verifies the callee is actually callable (implements `LoxCallable`)
4. Checks that the argument count matches the function's arity
5. Invokes the function's `call()` method

Sources: [lox/Interpreter.java:298-309](), [lox/LoxCallable.java:343-344]()

## LoxCallable Interface

All callable objects in Lox (both user-defined functions and native functions) implement the `LoxCallable` interface:

```mermaid
classDiagram
    class LoxCallable {
        <<interface>>
        +call(Interpreter, List~Object~) Object
        +arity() int
    }
    
    class LoxFunction {
        -declaration: Stmt.Function
        -closure: Environment
        -isInitializer: boolean
    }
    
    class LoxClass {
        +name: String
        -methods: Map~String, LoxFunction~
    }
    
    LoxCallable <|.. LoxFunction
    LoxCallable <|.. LoxClass
```

Sources: [lox/LoxCallable.java:342-344](), [lox/LoxFunction.java:563-583]()

## Native Functions

The interpreter provides built-in functions implemented in Java rather than Lox. These are called "native functions" and they implement the `LoxCallable` interface:

```mermaid
flowchart TD
    subgraph "Native Function System"
        A["Interpreter Constructor"]
        B["Define Native Function"]
        C["Store in Global Environment"]
        D["User Calls Native Function"]
        E["Native Implementation Executes"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

The interpreter provides a `clock()` native function that returns the current time in seconds, useful for benchmarking:

Sources: [lox/Interpreter.java:518-532]()

## Function Declarations

Function declarations create new function objects and bind them to names in the current environment.

### Grammar and Parsing

The grammar for function declarations:

```mermaid
flowchart LR
    subgraph "Function Declaration Grammar"
        A["declaration → funDecl | varDecl | statement"]
        B["funDecl → 'fun' function"]
        C["function → IDENTIFIER '(' parameters? ')' block"]
        D["parameters → IDENTIFIER ( ',' IDENTIFIER )*"]
    end
```

When the parser encounters a function declaration, it creates a `Stmt.Function` AST node:

```mermaid
classDiagram
    class Stmt {
        <<abstract>>
    }
    class Function {
        +name: Token
        +params: List~Token~
        +body: List~Stmt~
    }
    
    Stmt <|-- Function
```

Sources: [tool/GenerateAst.java:496-500](), [lox/Parser.java:519-546]()

## Function Objects

When a function declaration is executed, the interpreter creates a `LoxFunction` object to represent the function at runtime:

```mermaid
flowchart LR
    subgraph "Function Creation"
        A["Function Declaration"]
        B["Create LoxFunction Object"]
        C["Capture Current Environment"]
        D["Define Function in Environment"]
        
        A --> B
        B --> C
        C --> D
    end
```

The `LoxFunction` class implements the `LoxCallable` interface and stores:
1. The function's declaration (AST node)
2. The environment where the function was declared (closure)
3. A flag indicating if it's a method initializer

Sources: [lox/LoxFunction.java:563-583](), [lox/Interpreter.java:677-685]()

## Function Execution Environment Chain

When a function is called, a new environment is created for its parameters and local variables:

```mermaid
flowchart TD
    subgraph "Function Call Environment Chain"
        A["Global Environment"]
        B["Function Declaration Environment (Closure)"]
        C["Function Call Environment"]
        
        C -->|parent| B
        B -->|parent| A
        
        D["Parameter 1"] -->|defined in| C
        E["Parameter 2"] -->|defined in| C
        F["Local Variable"] -->|defined in| C
        G["Closure Variable"] -->|accessed from| B
    end
```

The environment chain enables the implementation of closures, where functions can access variables from their enclosing scope even after that scope has exited.

Sources: [lox/LoxFunction.java:600-615](), [lox/Interpreter.java:676-681]()

## Return Statements

Return statements provide a mechanism for functions to return values and exit early:

```mermaid
flowchart TD
    subgraph "Return Flow"
        A["Parse Return Statement"]
        B["Execute Return Statement"]
        C["Evaluate Return Expression"]
        D["Throw Return Exception"]
        E["Function Call Catches Exception"]
        F["Extract Return Value"]
        G["Pass Value to Caller"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

The interpreter uses Java exceptions for non-local control flow. When a return statement is executed, it throws a `Return` exception that contains the return value. The function call catches this exception and extracts the value.

Sources: [lox/Stmt.java:765-769](), [lox/Interpreter.java:752-764](), [lox/Return.java:1-8](), [lox/LoxFunction.java:606-611]()

## Closures

Closures are functions that "close over" their lexical environment, capturing variables from the scope where they were defined:

```mermaid
flowchart TD
    subgraph "Closure Example"
        A["fun makeCounter() {"]
        B["  var count = 0;"]
        C["  fun counter() {"]
        D["    count = count + 1;"]
        E["    return count;"]
        F["  }"]
        G["  return counter;"]
        H["}"]
        
        I["Environment for makeCounter"]
        J["Environment for counter"]
        
        K["count = 0"] -->|defined in| I
        L["counter function"] -->|defined in| I
        J -->|closure references| I
    end
```

When a function is declared, it captures a reference to its surrounding environment. When the function is later called, it can access variables in that environment, even if the original scope is no longer active.

Sources: [lox/LoxFunction.java:565-583](), [lox/LoxFunction.java:600-612]()

### Implementation Details

The key to implementing closures in jlox is storing a reference to the environment where the function was declared:

```mermaid
classDiagram
    class LoxFunction {
        -declaration: Stmt.Function
        -closure: Environment
        -isInitializer: boolean
        +call(Interpreter, List~Object~) Object
        +bind(LoxInstance) LoxFunction
    }
    
    class Environment {
        -enclosing: Environment
        -values: Map~String, Object~
        +define(String, Object) void
        +get(Token) Object
        +assign(Token, Object) void
    }
    
    LoxFunction --> Environment : captures
```

When a function is called:
1. A new environment is created with the closure as its parent
2. Parameters are defined in this new environment
3. The function body executes in this environment
4. Variables referenced but not defined in the function look up the environment chain

This mechanism allows functions to "remember" their lexical context and access variables from enclosing scopes.

Sources: [lox/LoxFunction.java:563-579](), [lox/LoxFunction.java:600-612](), [lox/Environment.java:1-56]()

## Variable Resolution and Closures

The resolver pass plays a crucial role in making closures work correctly. For each variable reference, it determines how many environments to traverse at runtime to find the variable:

```mermaid
flowchart TD
    subgraph "Variable Resolution for Closures"
        A["Resolver Pass"]
        B["Analyze Function Declaration"]
        C["Create New Scope for Function Body"]
        D["Resolve Parameters in Function Scope"]
        E["Resolve Function Body"]
        F["For Each Variable Reference:"]
        G["Calculate Distance to Definition"]
        H["Store Distance in Interpreter"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
    end
```

This static analysis helps optimize variable lookups at runtime and ensures closures capture the correct variables.

Sources: [lox/Resolver.java:218-233](), [lox/Interpreter.java:128-138]()

## Conclusion

The implementation of functions and closures in jlox demonstrates how a relatively small amount of code can provide powerful language features. By managing environments appropriately and linking them in chains, the interpreter supports lexical scoping and closures, enabling functions to be first-class values in the language.

Sources: [lox/LoxFunction.java:563-612](), [lox/Interpreter.java:298-309](), [lox/Interpreter.java:677-685](), [lox/Environment.java:1-56]()

---

# Page: Classes and Inheritance

# Classes and Inheritance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/classes.md](book/classes.md)
- [book/functions.md](book/functions.md)
- [book/inheritance.md](book/inheritance.md)
- [site/classes.html](site/classes.html)
- [site/functions.html](site/functions.html)
- [site/inheritance.html](site/inheritance.html)

</details>



This document explains how classes and inheritance are implemented in the Java version of the Lox interpreter (jlox). We'll cover the parsing, resolution, and runtime representation of classes, method definition and lookup, property access, the `this` keyword, and inheritance. For information about the bytecode implementation of these features, see [Object-Oriented Programming](#4.9).

## Runtime Model

The jlox interpreter implements classes and inheritance using several core classes:

```mermaid
classDiagram
    class LoxClass {
        +String name
        +LoxClass superclass
        +Map~String, LoxFunction~ methods
        +call()
        +findMethod()
    }
    
    class LoxInstance {
        +LoxClass klass
        +Map~String, Object~ fields
        +get()
        +set()
    }
    
    class LoxFunction {
        +Stmt.Function declaration
        +Environment closure
        +call()
        +bind()
    }
    
    LoxClass --> LoxClass : inherits from
    LoxInstance --> LoxClass : instance of
    LoxClass --> LoxFunction : has methods
    LoxClass ..|> LoxCallable : implements
    LoxFunction ..|> LoxCallable : implements
```

- `LoxClass`: The runtime representation of a class
- `LoxInstance`: The runtime representation of an instance of a class
- `LoxFunction`: Represents both standalone functions and methods
- `LoxCallable`: Interface implemented by both classes and functions

Sources:
- [lox/LoxClass.java]()
- [lox/LoxInstance.java]()
- [lox/LoxFunction.java]()
- [lox/LoxCallable.java]()

## Class Declaration and Definition

### Syntax and Parsing

In Lox, classes are declared using this syntax:

```
class ClassName [< SuperClass] {
  method1() { /* body */ }
  method2() { /* body */ }
  // ...
}
```

The parser creates a `Stmt.Class` AST node for class declarations, which contains:
- The class name token
- An optional superclass reference (as an `Expr.Variable`)
- A list of method declarations (as `Stmt.Function` nodes)

```mermaid
flowchart TD
    A["Parsing"] --> B["classDeclaration()"]
    B --> C["Parse class name"]
    B --> D{"Has superclass?"}
    D -->|Yes| E["Parse superclass name"]
    D -->|No| F["superclass = null"]
    B --> G["Parse method declarations"]
    G --> H["Create Stmt.Class node"]
```

Sources:
- [lox/Parser.java:231-243]()
- [tool/GenerateAst.java:204-207]()

### Resolving Classes

Before execution, the resolver:
1. Declares and defines the class name in its scope
2. If there's a superclass, checks it's not the class itself
3. Resolves the superclass expression if present
4. Creates a new scope for `this` and `super` bindings
5. Resolves each method body in that scope

Sources:
- [lox/Resolver.java:263-268]()
- [lox/Resolver.java:248-257]()

### Executing Class Declarations

When a class declaration is executed:
1. If it has a superclass, the superclass expression is evaluated
2. A new `LoxClass` object is created with the class name, superclass, and methods
3. The class is stored in the environment

```mermaid
flowchart TD
    A["Interpreter.visitClassStmt()"] --> B{"Has superclass?"}
    B -->|Yes| C["Evaluate superclass expression"]
    C --> D{"Is superclass a LoxClass?"}
    D -->|No| E["Runtime error"]
    D -->|Yes| F["Create environment for 'super'"]
    B -->|No| G["No superclass environments needed"]
    F --> H["Create LoxClass with methods"]
    G --> H
    H --> I["Store in environment"]
```

Sources:
- [lox/Interpreter.java:279-285]()
- [lox/Interpreter.java:295-297]()

## Instance Creation and Properties

### Creating Instances

Classes implement `LoxCallable`, allowing them to be instantiated using function call syntax:

```
var instance = ClassName();
```

When a class is called:
1. A new `LoxInstance` is created linked to that class
2. If the class defines an `init()` method, it's automatically called with any arguments
3. The new instance is returned

Sources:
- [lox/LoxClass.java:371-374]()
- [lox/LoxInstance.java:401-404]()

### Properties and Fields

Instances store properties in a `Map<String, Object>`:

```mermaid
flowchart TD
    A["LoxInstance"] --> B["fields: Map<String, Object>"]
    B --> C["name1: value1"]
    B --> D["name2: value2"]
    B --> E["..."]
```

- Property access (`instance.property`) evaluates to the property's value
- Property assignment (`instance.property = value`) sets the property's value
- If a property doesn't exist when accessed, it's looked up as a method

The Lox language doesn't require properties to be declared in advance - they can be added dynamically to any instance.

Sources:
- [lox/LoxInstance.java:396-400]()
- [lox/LoxInstance.java:394-410]()

## Methods and `this`

### Method Declaration and Storage

Methods are parsed like function declarations but without the `fun` keyword. Each method is stored in the class's method map, with its name as the key.

```mermaid
flowchart LR
    A["LoxClass"] --> B["methods: Map<String, LoxFunction>"]
    B --> C["method1: LoxFunction"]
    B --> D["method2: LoxFunction"]
    B --> E["..."]
```

Sources:
- [lox/Interpreter.java:282-283]()
- [lox/LoxClass.java:304-308]()

### Method Lookup and `this` Binding

When a method is accessed:
1. The interpreter checks if the property exists as a field
2. If not, it looks for a method on the class
3. If found, the method is "bound" to the instance by creating a closure environment that defines `this`

```mermaid
flowchart TD
    A["instance.method"] --> B["LoxInstance.get(name)"]
    B --> C{"Is it a field?"}
    C -->|Yes| D["Return field value"]
    C -->|No| E["Look up method on class"]
    E --> F{"Method found?"}
    F -->|Yes| G["Bind method to instance"]
    F -->|No| H["Runtime error"]
    G --> I["Return bound method"]
```

The special `this` binding allows methods to access the instance they're called on:

```
class Counter {
  init() {
    this.count = 0;
  }
  
  increment() {
    this.count = this.count + 1;
  }
}
```

Sources:
- [lox/LoxInstance.java:394-410]()
- [lox/LoxFunction.java:46-50]()
- [lox/Interpreter.java:506-508]()

## Inheritance

### Inheritance Syntax and Resolution

Lox uses `<` for inheritance:

```
class Child < Parent {
  // Methods...
}
```

During parsing, the superclass name is stored as an `Expr.Variable` in the `Stmt.Class` node. The resolver checks that:
1. A class doesn't inherit from itself
2. The superclass expression resolves to a class

Sources:
- [lox/Parser.java:195-198]()
- [lox/Resolver.java:252-254]()

### Method Inheritance

When a method is called on an instance, jlox:
1. Looks for the method on the instance's class
2. If not found, checks the superclass
3. Continues up the inheritance chain until found or no more superclasses

This simple code enables method inheritance:

```mermaid
flowchart TD
    A["LoxClass.findMethod(name)"] --> B{"Method in this.methods?"}
    B -->|Yes| C["Return method"]
    B -->|No| D{"Has superclass?"}
    D -->|Yes| E["superclass.findMethod(name)"]
    D -->|No| F["Return null"]
```

Sources:
- [lox/LoxClass.java:348-351]()

### Super Calls

The `super` keyword allows a subclass method to call an overridden method in its superclass:

```
class Child < Parent {
  method() {
    super.method();  // Calls Parent's implementation
    // Additional code...
  }
}
```

The interpreter uses environments to implement `super`:
1. When a class with a superclass is defined, a new environment binds "super" to the superclass
2. When a `super` expression is evaluated:
   - The interpreter looks up "super" to get the superclass
   - It finds the method on that superclass
   - It binds the method to the current instance (`this`)

```mermaid
flowchart TD
    A["Environment Chain for Methods"] --> B["Method Body Environment"]
    B --> C["'this' Environment"]
    C --> D["'super' Environment"]
    D --> E["Class Environment"]
    E --> F["Global Environment"]
```

Sources:
- [lox/Interpreter.java:484-507]()
- [lox/Resolver.java:553-556]()

## Constructors

Lox doesn't have special constructor syntax. Instead, a method named `init()` serves as the constructor:

```
class Person {
  init(name) {
    this.name = name;
  }
}

var person = Person("Bob");  // Calls init() automatically
```

When a class is instantiated:
1. The `LoxClass.call()` method creates a new instance
2. It looks for an `init()` method
3. If found, it calls it with the provided arguments
4. The result of `init()` is ignored, and the instance is returned

This makes constructors a natural extension of the method system.

Sources:
- [lox/LoxClass.java:371-380]()
- [lox/LoxFunction.java:69-71]()

## Error Handling

The implementation includes several validations to catch error conditions:

1. Preventing a class from inheriting from itself
2. Ensuring the superclass is actually a class
3. Validating `super` is only used in methods within subclasses
4. Reporting when properties or methods don't exist

These checks ensure that errors are reported with helpful messages rather than causing interpreter crashes.

Sources:
- [lox/Resolver.java:250-254]()
- [lox/Interpreter.java:267-270]()
- [lox/Resolver.java:585-588]()

---

# Page: C Implementation (clox)

# C Implementation (clox)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/a-virtual-machine.md](book/a-virtual-machine.md)
- [book/chunks-of-bytecode.md](book/chunks-of-bytecode.md)
- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)
- [site/a-virtual-machine.html](site/a-virtual-machine.html)
- [site/chunks-of-bytecode.html](site/chunks-of-bytecode.html)

</details>



This page provides an overview of the C implementation of the Lox programming language, known as clox. Unlike the Java implementation (jlox) described in [Java Implementation (jlox)](#3), clox is a bytecode virtual machine implementation designed for performance. This document explains the architecture, key components, and implementation details of clox.

## Overview

clox is a bytecode virtual machine implementation of the Lox language written in C. It follows a two-step approach:
1. Compilation: Source code is compiled to an intermediate bytecode representation
2. Execution: The bytecode is executed by a virtual machine

This approach offers significant performance advantages over jlox's tree-walking interpreter approach. For example, a recursive Fibonacci calculation that might take jlox over a minute could run in under a second in clox.

## System Architecture

```mermaid
flowchart TB
    SourceCode["Source Code"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Compiler["Compiler"]
    Compiler -->|"Bytecode"| VM["Virtual Machine"]
    VM --> Result["Execution Result"]
    
    VM --> GC["Garbage Collector"]
    GC --> VM
    
    subgraph CompilerInternals["Compiler Internals"]
        direction TB
        Parse["Parse"] --> Expression["expression()"]
        Expression --> Statement["statement()"]
        Statement --> Declaration["declaration()"]
    end
    
    subgraph VMExecution["VM Execution"]
        direction TB
        Run["run()"] --> ReadByte["READ_BYTE()"]
        ReadByte --> Dispatch["Instruction Dispatch"]
        Dispatch --> StackOps["Stack Operations"]
    end
```

Sources: [c/compiler.c](), [c/vm.c](), [c/object.c]()

The architecture provides several advantages:
1. **Memory efficiency**: Bytecode is a more compact representation than an AST
2. **Execution speed**: Bytecode instructions execute faster than walking a tree
3. **Cache-friendly**: Sequential bytecode instructions have better memory locality

## Bytecode Representation

At the core of clox is the bytecode representation, defined primarily in the Chunk structure.

```mermaid
classDiagram
    class Chunk {
        int count
        int capacity
        uint8_t* code
        int* lines
        ValueArray constants
    }
    
    class ValueArray {
        int capacity
        int count
        Value* values
    }
    
    class Value {
        ValueType type
        union data
    }
    
    Chunk --> ValueArray : contains
    ValueArray --> Value : contains many
```

Sources: [c/chunk.h:10-120]()

A `Chunk` represents a sequence of bytecode instructions. Each instruction consists of an operation code (OpCode) followed by zero or more operand bytes. The `code` array stores these bytes sequentially.

The OpCodes are defined in [c/chunk.h:11-103]() and include operations for:
- Loading constants (OP_CONSTANT)
- Arithmetic operations (OP_ADD, OP_SUBTRACT, etc.)
- Variable manipulation (OP_GET_LOCAL, OP_SET_GLOBAL, etc.)
- Control flow (OP_JUMP, OP_LOOP, etc.)
- Function calls (OP_CALL, OP_CLOSURE)
- Object operations (OP_GET_PROPERTY, OP_METHOD, etc.)

The `constants` field in Chunk stores a table of constant values used by the bytecode. When an instruction needs to reference a constant (like a number or string), it uses an index into this table.

The `lines` array maintains a mapping from instruction offsets to source line numbers, which is essential for error reporting.

## Virtual Machine

The Virtual Machine (VM) is responsible for executing the bytecode, defined in `vm.h` and `vm.c`.

```mermaid
classDiagram
    class VM {
        CallFrame frames[FRAMES_MAX]
        int frameCount
        Value stack[STACK_MAX]
        Value* stackTop
        Table globals
        Table strings
        Obj* objects
        ObjUpvalue* openUpvalues
        size_t bytesAllocated
        size_t nextGC
    }
    
    class CallFrame {
        ObjClosure* closure
        uint8_t* ip
        Value* slots
    }
    
    VM --> CallFrame : contains many
```

Sources: [c/vm.h:28-82](), [c/vm.c:28-148]()

The VM is stack-based, meaning operations primarily work with values on a stack. The `stack` array stores these values, with `stackTop` pointing to the next available slot.

The instruction pointer (`ip` in each CallFrame) keeps track of the current instruction being executed. As each instruction is processed, the VM:
1. Reads the next instruction byte
2. Dispatches to the appropriate handler based on the opcode
3. Manipulates the stack and other VM state according to the instruction
4. Advances the instruction pointer

```mermaid
flowchart LR
    subgraph VirtualMachine["Virtual Machine Execution"]
        direction TB
        IP["Instruction Pointer"] --> Decode["Decode Instruction"]
        Decode --> Execute["Execute Instruction"]
        Execute --> Advance["Advance IP"]
        Advance --> IP
        
        Execute --> Push["Push to Stack"]
        Execute --> Pop["Pop from Stack"]
    end
    
    subgraph ValueStack["Value Stack"]
        direction TB
        Value1["Value n"] --> Value2["Value n-1"]
        Value2 --> ValueBottom["..."]
    end
    
    Push --> ValueStack
    Pop --> Execute
```

Sources: [c/vm.c:395-872]()

The main execution loop is in the `run()` function in `vm.c`. It uses a big switch statement to handle different opcodes.

Call frames (`frames` array) represent active function calls. Each frame contains:
- A pointer to the closure being executed
- The instruction pointer within that closure's code
- A pointer to the base of the frame's stack slots

Other important VM components include:
- `globals`: A hash table storing global variables
- `strings`: A hash table for string interning
- `objects`: A linked list of all heap-allocated objects
- `openUpvalues`: A list of upvalues for closures

## Compiler

The compiler translates Lox source code into bytecode. Unlike many language implementations that separate lexing, parsing, and code generation into distinct phases, clox uses a single-pass compiler that performs all these tasks in one go.

```mermaid
flowchart TB
    Source["Source Code"] --> Scanner["Scanner"]
    Scanner -->|"Tokens"| Parser["Parser"]
    Parser --> Expression["Expression Parsing"]
    Expression --> Statement["Statement Compilation"]
    Statement --> EmitCode["Code Emission"]
    EmitCode --> Chunk["Bytecode Chunk"]
    
    subgraph ParsingStrategy["Pratt Parsing"]
        direction TB
        ParsePrecedence["parsePrecedence()"] --> PrefixRule["Prefix Rule"]
        ParsePrecedence --> InfixRule["Infix Rule"]
        PrefixRule --> EmitInstruction["Emit Instructions"]
        InfixRule --> EmitInstruction
    end
```

Sources: [c/compiler.c:24-34](), [c/compiler.c:52-65](), [c/compiler.c:410-411]()

Key components of the compiler include:

1. **Parser State**: Tracks the current and previous tokens, error states, and panic mode for error recovery
2. **Precedence Rules**: Define how expressions are parsed based on operator precedence
3. **Local Variables**: Managed in a stack-like array for efficient access
4. **Emitter Functions**: Generate bytecode instructions for the parsed constructs

The parsing strategy is based on Vaughan Pratt's "top-down operator precedence parsing," which is particularly well-suited for expression-oriented languages like Lox. The `parsePrecedence()` function is the heart of this approach, handling the parsing of expressions with different precedence levels.

## Object System

clox uses a flexible object system to represent different types of runtime values. All objects share a common header but have type-specific data.

```mermaid
classDiagram
    class Obj {
        ObjType type
        bool isMarked
        Obj* next
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    class ObjFunction {
        Obj obj
        int arity
        int upvalueCount
        Chunk chunk
        ObjString* name
    }
    
    class ObjClosure {
        Obj obj
        ObjFunction* function
        ObjUpvalue** upvalues
        int upvalueCount
    }
    
    class ObjClass {
        Obj obj
        ObjString* name
        Table methods
    }
    
    class ObjInstance {
        Obj obj
        ObjClass* klass
        Table fields
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
```

Sources: [c/object.h:64-178](), [c/object.c:13-254]()

The object types include:
- **Strings** (`ObjString`): Immutable sequences of characters
- **Functions** (`ObjFunction`): Chunks of bytecode with metadata
- **Closures** (`ObjClosure`): Functions that capture variables from their enclosing scopes
- **Classes** (`ObjClass`): Templates for creating instances
- **Instances** (`ObjInstance`): Objects with fields and methods
- **Bound Methods** (`ObjBoundMethod`): Methods attached to specific instances
- **Upvalues** (`ObjUpvalue`): References to variables in outer scopes
- **Natives** (`ObjNative`): C functions callable from Lox

Each object type has specific allocation, manipulation, and garbage collection behavior.

## Memory Management

clox uses a mark-sweep garbage collector to manage memory:

```mermaid
flowchart TB
    Allocate["Object Allocation"] -->|"fills memory"| Collect["Garbage Collection"]
    Collect -->|"identifies unused"| Free["Object Freeing"]
    Free -->|"makes space"| Allocate
    
    subgraph MarkAndSweep["Mark and Sweep Process"]
        direction TB
        MarkRoots["Mark Roots"] --> Trace["Trace References"]
        Trace --> Sweep["Sweep Unmarked Objects"]
    end
    
    subgraph Roots["Root Objects"]
        Stack["VM Stack"] --> MarkRoots
        Globals["Global Variables"] --> MarkRoots
        CallFrames["Call Frames"] --> MarkRoots
        OpenUpvalues["Open Upvalues"] --> MarkRoots
    end
```

Sources: [c/memory.c:19-349]()

The garbage collection process:
1. **Mark Phase**: Starting from "root" objects (those directly accessible from the VM), mark all reachable objects
2. **Sweep Phase**: Free any objects that weren't marked

The marking process is implemented in several functions:
- `markRoots()`: Marks all directly accessible objects
- `markObject()`: Marks a single object
- `markValue()`: Marks a value if it's an object
- `blackenObject()`: Recursively marks all objects referenced by an object

The sweep phase is implemented in `sweep()`, which traverses the linked list of all objects and frees those that aren't marked.

To make the garbage collector more efficient, objects are stored in a linked list, and the VM keeps track of the total amount of allocated memory to trigger collection at appropriate times. The growth factor for the heap is defined in [c/memory.c:20]().

## Hash Tables

Hash tables are used extensively in clox for:
- Global variable storage
- String interning
- Instance fields
- Class methods

```mermaid
classDiagram
    class Table {
        int count
        int capacity
        Entry* entries
    }
    
    class Entry {
        ObjString* key
        Value value
    }
    
    Table --> Entry : contains many
```

Sources: [c/table.h:8-19](), [c/table.c:10-213]()

The hash table implementation uses linear probing for collision resolution and supports tombstone entries for deletion. The string hash function uses a variation of FNV-1a, implemented in [c/table.c:136-143]().

A key optimization is string interning: by ensuring that equal strings are represented by the same object, string equality can be checked by simply comparing pointers. This is implemented in the `tableFindString()` function in [c/table.c:164-193]().

## Value Representation

Values in clox need to represent different types (numbers, booleans, nil, objects) efficiently:

```mermaid
classDiagram
    class Value {
        ValueType type
        union { bool boolean, double number, Obj* obj }
    }
    
    class ValueType {
        <<enumeration>>
        VAL_BOOL
        VAL_NIL
        VAL_NUMBER
        VAL_OBJ
    }
    
    Value --> ValueType : has
```

Each Value stores a type tag and the actual value in a union. This allows the VM to check a value's type before attempting operations and to perform appropriate type-specific handling.

## Debugging Facilities

clox includes debugging capabilities to help understand what's happening during execution:

1. **Chunk Disassembly**: Converts bytecode back to a human-readable form in [c/debug.c:12-18]()
2. **Instruction Tracing**: Optionally prints each instruction as it's executed in [c/vm.c:450-474]()
3. **Stack Visualization**: Shows the stack contents during execution in [c/vm.c:452-459]()
4. **Line Number Tracking**: Maps bytecode instructions back to source code lines in [c/debug.c:69-75]()

The disassembly functionality is particularly useful for understanding the compiled bytecode. The `disassembleChunk()` function in [c/debug.c:12-18]() prints out each instruction in a chunk, and `disassembleInstruction()` in [c/debug.c:67-228]() handles the details of displaying individual instructions.

## Conclusion

clox represents a significant improvement in performance over jlox while maintaining the complete semantics of the Lox language. Its bytecode-based approach provides both execution speed and memory efficiency advantages.

The modular design makes clox a good foundation for further language experimentation and extension, with clearly separated components for compilation, execution, and memory management.

---

# Page: Scanner and Compiler

# Scanner and Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/compiling-expressions.md](book/compiling-expressions.md)
- [book/scanning-on-demand.md](book/scanning-on-demand.md)
- [c/main.c](c/main.c)
- [c/scanner.c](c/scanner.c)
- [c/scanner.h](c/scanner.h)
- [site/compiling-expressions.html](site/compiling-expressions.html)
- [site/scanning-on-demand.html](site/scanning-on-demand.html)

</details>



This page documents the front end of the clox interpreter, which consists of two main components: the Scanner and the Compiler. The Scanner performs lexical analysis, converting source code into tokens. The Compiler then takes these tokens and generates bytecode for the Virtual Machine to execute. These components represent the first two stages in the clox interpreter pipeline, bridging the gap between human-readable source code and the bytecode instructions that the VM can execute.

For details about the Virtual Machine that executes the bytecode, see [Virtual Machine](#4.3).

## Architecture Overview

```mermaid
flowchart LR
    Source["Source Code"] --> Scanner
    Scanner -->|"Tokens"| Compiler
    Compiler -->|"Bytecode Chunk"| VM["Virtual Machine"]
    
    subgraph "Scanner"
        scanToken["scanToken()"]
    end
    
    subgraph "Compiler"
        compile["compile()"]
        expression["expression()"]
        parsePrecedence["parsePrecedence()"]
        emitByte["emitByte()"]
    end
```

The Scanner and Compiler operate in a demand-driven fashion. The Compiler requests tokens from the Scanner as needed, rather than scanning the entire source code upfront. This approach minimizes memory usage and simplifies the implementation.

Sources: [c/scanner.h:38-41](), [c/compiler.c:187-202]()

## The Scanner

### Purpose and Structure

The Scanner reads the source code character by character and groups them into meaningful tokens like keywords, identifiers, literals, and operators. It maintains minimal state and operates on demand.

```mermaid
classDiagram
    class Scanner {
        const char* start
        const char* current
        int line
        initScanner(const char* source)
        scanToken()
    }
    
    class Token {
        TokenType type
        const char* start
        int length
        int line
    }
    
    class TokenType {
        <<enumeration>>
        TOKEN_LEFT_PAREN
        TOKEN_RIGHT_PAREN
        TOKEN_IDENTIFIER
        TOKEN_NUMBER
        TOKEN_STRING
        TOKEN_AND
        TOKEN_CLASS
        TOKEN_ERROR
        TOKEN_EOF
    }
    
    Scanner -- Token : produces
    Token -- TokenType : has
```

The scanner uses a simple structure to track its state:
- `start` - Points to the beginning of the current lexeme being scanned
- `current` - Points to the current character being examined
- `line` - Tracks the current line number for error reporting

Sources: [c/scanner.c:8-14](), [c/scanner.h:30-35](), [c/scanner.h:6-26]()

### Token Types

The scanner recognizes various token types:

| Category | Examples | Description |
|----------|----------|-------------|
| Single-character | `(`, `)`, `{`, `}`, `;` | Simple punctuation tokens |
| Two-character | `!=`, `==`, `<=`, `>=` | Comparison operators |
| Identifiers | Variable and function names | User-defined names |
| Keywords | `if`, `while`, `class` | Reserved words |
| Literals | Numbers, strings | Data values |
| Error | Unrecognized characters | For error reporting |

Sources: [c/scanner.h:6-26](), [c/scanner.c:212-252]()

### Scanner Workflow

The scanner scans tokens on demand through the `scanToken()` function:

```mermaid
flowchart TD
    Start["scanToken() called"] --> Skip["skipWhitespace()"]
    Skip --> Begin["Set scanner.start = scanner.current"]
    Begin --> EOF{"isAtEnd()?"}
    EOF -->|"Yes"| ReturnEOF["Return EOF token"]
    EOF -->|"No"| Advance["c = advance()"]
    Advance --> CheckType{"Determine token type"}
    
    CheckType -->|"Identifier/Keyword"| ScanId["identifier()"]
    CheckType -->|"Number"| ScanNum["number()"]
    CheckType -->|"String"| ScanStr["string()"]
    CheckType -->|"Punctuation"| MakeToken["makeToken(type)"]
    CheckType -->|"Unknown"| Error["errorToken()"]
    
    ScanId --> Return["Return token"]
    ScanNum --> Return
    ScanStr --> Return
    MakeToken --> Return
    Error --> Return
```

The scanner processes each character to identify complete tokens:
1. Skip whitespace and comments
2. Mark the start of a new token
3. Check for end of file
4. Read the next character and determine token type
5. Process the token based on its type
6. Return the complete token to the compiler

Sources: [c/scanner.c:205-256](), [c/scanner.c:85-114]()

### Keyword Recognition

The scanner uses a trie-like approach to efficiently recognize keywords:

```mermaid
flowchart TD
    Start["identifierType()"] --> FirstChar{"Check first character"}
    FirstChar -->|"a"| CheckAnd["checkKeyword(1,2,\"nd\",TOKEN_AND)"]
    FirstChar -->|"c"| CheckClass["checkKeyword(1,4,\"lass\",TOKEN_CLASS)"]
    FirstChar -->|"f"| SecondChar{"Check second character"}
    FirstChar -->|"Other letters"| OtherChecks["Check other keywords..."]
    FirstChar -->|"Not keyword start"| ReturnId["Return TOKEN_IDENTIFIER"]
    
    SecondChar -->|"a"| CheckFalse["checkKeyword(2,3,\"lse\",TOKEN_FALSE)"]
    SecondChar -->|"o"| CheckFor["checkKeyword(2,1,\"r\",TOKEN_FOR)"]
    SecondChar -->|"u"| CheckFun["checkKeyword(2,1,\"n\",TOKEN_FUN)"]
    
    CheckAnd --> Return["Return appropriate token type"]
    CheckClass --> Return
    CheckFalse --> Return
    CheckFor --> Return
    CheckFun --> Return
    OtherChecks --> Return
    ReturnId --> Return
```

This algorithm efficiently checks whether an identifier is actually a reserved keyword by comparing characters without needing to store the entire lexeme as a string.

Sources: [c/scanner.c:127-168](), [c/scanner.c:117-125]()

## The Compiler

### Purpose and Structure

The Compiler takes tokens from the Scanner and translates them into bytecode instructions. It uses a single-pass compilation approach that combines parsing and code generation into a single phase.

```mermaid
classDiagram
    class Parser {
        Token current
        Token previous
        bool hadError
        bool panicMode
    }
    
    class Compiler {
        compile(const char* source, Chunk* chunk)
        expression()
        parsePrecedence(Precedence precedence)
        number()
        grouping()
        unary()
        binary()
        emitByte(uint8_t byte)
        emitConstant(Value value)
        endCompiler()
    }
    
    class Chunk {
        uint8_t* code
        ValueArray constants
        int* lines
        int count
        int capacity
    }
    
    Compiler -- Parser : uses
    Compiler -- Chunk : writes to
```

The compiler maintains minimal state in a global `Parser` struct:
- `current` - Current token being examined
- `previous` - Most recently consumed token
- `hadError` - Flag indicating if compilation errors occurred
- `panicMode` - Flag for error recovery mode

Sources: [c/compiler.c:301-306](), [c/compiler.c:475-487]()

### Single-Pass Compilation

Unlike many traditional compilers that first build an Abstract Syntax Tree (AST) and then generate code from it, clox uses a single-pass approach where parsing and code generation happen simultaneously. This approach:

1. Requires less memory as no intermediate AST is stored
2. Simplifies the implementation
3. Works well for languages with simple context requirements like Lox

Sources: [site/compiling-expressions.html:129-155]()

### Parsing Expressions with Pratt Parsing

The compiler uses Pratt parsing (top-down operator precedence parsing) to handle expressions efficiently:

```mermaid
flowchart TD
    Expression["expression()"] --> ParsePrec["parsePrecedence(PREC_ASSIGNMENT)"]
    
    ParsePrec --> Prefix["Parse prefix expression"]
    Prefix -->|"Number"| Number["number()"]
    Prefix -->|"Grouping"| Group["grouping()"]
    Prefix -->|"Unary op"| Unary["unary()"]
    
    ParsePrec --> CheckInfix{"Check for infix operator"}
    CheckInfix -->|"Yes"| Infix["Parse infix expression"]
    CheckInfix -->|"No"| Done["Done"]
    
    Infix -->|"Binary op"| Binary["binary()"]
    Binary --> Emit["Emit operation bytecode"]
    Infix --> CheckInfix
```

This parsing technique:
1. Efficiently handles prefix, infix, and postfix operators
2. Correctly respects operator precedence and associativity
3. Allows for elegant handling of complex expression grammars

Sources: [c/compiler.c:506-511](), [c/compiler.c:563-577](), [site/compiling-expressions.html:505-554]()

### Operator Precedence Table

The compiler enforces operator precedence through numerical values assigned to each precedence level:

| Precedence Level | Operators | Description |
|-----------------|-----------|-------------|
| PREC_NONE | | Lowest precedence |
| PREC_ASSIGNMENT | `=` | Assignment |
| PREC_OR | `or` | Logical OR |
| PREC_AND | `and` | Logical AND |
| PREC_EQUALITY | `==`, `!=` | Equality |
| PREC_COMPARISON | `<`, `>`, `<=`, `>=` | Comparison |
| PREC_TERM | `+`, `-` | Addition, subtraction |
| PREC_FACTOR | `*`, `/` | Multiplication, division |
| PREC_UNARY | `-`, `!` | Unary operators |
| PREC_CALL | `()`, `.` | Function calls, property access |
| PREC_PRIMARY | | Highest precedence |

Sources: [c/compiler.c:506-511](), [site/compiling-expressions.html:514-530]()

### Code Generation

The compiler generates bytecode through several helper functions:

```mermaid
flowchart LR
    Expr["Expression Parsing"] --> EmitByte["emitByte(byte)"]
    Expr --> EmitBytes["emitBytes(byte1, byte2)"]
    Expr --> EmitConstant["emitConstant(value)"]
    
    EmitByte --> WriteChunk["writeChunk(currentChunk(), byte, line)"]
    EmitBytes --> EmitByte
    EmitConstant --> MakeConstant["makeConstant(value)"]
    MakeConstant --> AddConstant["addConstant(currentChunk(), value)"]
    MakeConstant --> EmitBytes["emitBytes(OP_CONSTANT, index)"]
    
    WriteChunk --> Chunk["Chunk of Bytecode"]
    AddConstant --> Chunk
```

Key code generation functions:
- `emitByte()` - Adds a single byte (opcode or operand) to the chunk
- `emitBytes()` - Convenience function to emit two bytes in sequence
- `emitConstant()` - Adds a constant to the chunk's constant table and emits bytecode to load it
- `makeConstant()` - Helper that adds a value to the constant table and returns its index

Sources: [c/compiler.c:473-477](), [c/compiler.c:549-552](), [c/compiler.c:607-626]()

### Error Handling

The compiler includes robust error reporting and recovery:

```mermaid
flowchart TD
    Error["Error detected"] --> CheckPanic{"In panic mode?"}
    CheckPanic -->|"Yes"| Suppress["Suppress error"]
    CheckPanic -->|"No"| SetPanic["Set panicMode = true"]
    SetPanic --> Report["Report error with line number"]
    Report --> SetError["Set hadError = true"]
    Suppress --> Continue["Continue compilation"]
    SetError --> Continue
```

Error handling features:
1. Error reporting with precise line numbers and messages
2. Panic mode to prevent cascading errors
3. Will eventually support synchronization at statement boundaries

Sources: [c/compiler.c:342-355](), [c/compiler.c:333-341]()

## Compilation Process

The complete compilation process flows through several stages:

```mermaid
flowchart TD
    Start["interpret(source)"] --> Init["initScanner(source)"]
    Init --> InitParser["Initialize parser"]
    InitParser --> InitChunk["Set compilingChunk"]
    InitChunk --> Prime["advance()"] 
    Prime --> ParseExpr["expression()"]
    ParseExpr --> CheckEOF["Consume EOF token"]
    CheckEOF --> EndCompile["endCompiler()"]
    EndCompile --> Return["Return compilation result"]
```

In the current implementation, the compiler only handles expressions (statements will be added in future chapters):
1. Initialize the scanner with the source code
2. Prepare the parser and chunk
3. Prime the parser by consuming the first token
4. Parse a single expression
5. Verify we've reached the end of the source code
6. Finalize the chunk with an `OP_RETURN` instruction

Sources: [c/compiler.c:187-202](), [c/compiler.c:528-530]()

## Integration with VM

The compilation pipeline connects to the VM through the `interpret()` function:

```mermaid
flowchart LR
    Source["Source Code"] --> Interpret["interpret(source)"]
    Interpret --> Compile["compile(source, &chunk)"]
    Compile -->|"Success"| Execute["vm.chunk = &chunk"]
    Execute --> Run["run()"]
    Run --> FreeChunk["freeChunk(&chunk)"]
    Compile -->|"Error"| FreeAndReturn["freeChunk(&chunk); return INTERPRET_COMPILE_ERROR"]
```

The `interpret()` function in the VM:
1. Creates a new empty chunk
2. Passes it to the compiler along with the source code
3. If compilation succeeds, sets up the VM to run the bytecode
4. Executes the chunk using the `run()` function
5. Frees the chunk after execution

Sources: [c/vm.c:318-354](), [c/main.c:71-78]()

## Current Limitations and Future Extensions

The current Scanner and Compiler implementation described on this page has some limitations:

1. Only handles expressions, not statements or declarations
2. Limited to a subset of Lox's features (numbers, basic operators)
3. Simple constant pool with a maximum of 256 constants per chunk
4. No support for variables, control flow, or functions yet

These limitations will be addressed in future chapters as the implementation expands to support the full Lox language.

Sources: [site/compiling-expressions.html:332-339](), [site/compiling-expressions.html:378-393]()

## Summary

The Scanner and Compiler form the front end of the clox interpreter, transforming Lox source code into bytecode that the VM can execute. Key characteristics include:

- **On-demand scanning**: The Scanner produces tokens only when requested by the Compiler
- **Single-pass compilation**: The Compiler combines parsing and code generation in one step
- **Pratt parsing**: An elegant technique for handling expressions with proper precedence
- **Minimal memory usage**: No intermediate AST is built during compilation
- **Efficient error handling**: Reports errors with line information and prevents error cascades

Together, these components form an efficient and straightforward approach to language implementation that balances simplicity with effectiveness.

---

# Page: Bytecode Representation

# Bytecode Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/a-virtual-machine.md](book/a-virtual-machine.md)
- [book/chunks-of-bytecode.md](book/chunks-of-bytecode.md)
- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)
- [site/a-virtual-machine.html](site/a-virtual-machine.html)
- [site/chunks-of-bytecode.html](site/chunks-of-bytecode.html)

</details>



This page explains how the bytecode is structured and represented in the clox implementation of the Lox programming language. Bytecode is the intermediate representation that bridges the source code and the virtual machine that executes it. For information about how the bytecode is executed by the virtual machine, see [A Virtual Machine](#4.3).

## Core Bytecode Structure

The heart of clox's bytecode representation is the `Chunk` structure. A chunk is a sequence of bytecode instructions that represents a unit of code (such as a function or the top-level program). The chunk not only contains the bytecode instructions but also metadata about them.

```mermaid
classDiagram
    class Chunk {
        +int count
        +int capacity
        +uint8_t* code
        +int* lines
        +ValueArray constants
    }
    
    class ValueArray {
        +int capacity
        +int count
        +Value* values
    }
    
    Chunk --> ValueArray : contains
```

Sources: [c/chunk.h:106-120]()

Each chunk contains:

- `code`: An array of bytes that stores the actual bytecode instructions
- `count` and `capacity`: Fields that track the number of bytes used and allocated
- `lines`: An array that maps each bytecode instruction to its corresponding source line number
- `constants`: A `ValueArray` that stores constants referenced by the bytecode

The constants pool allows the bytecode to reference values (like numbers and strings) that appear in the program without embedding them directly in the instruction stream.

## Instruction Format

Each instruction in the bytecode consists of an opcode (operation code) followed by zero or more operands. The opcode is a single byte that identifies the instruction type. The operands, if any, are additional bytes that provide parameters to the instruction.

```mermaid
flowchart LR
    subgraph "Instruction"
        OpCode["OpCode (1 byte)"] --> Operands["Operands (0+ bytes)"]
    end
```

The set of opcodes is defined by the `OpCode` enum, which contains entries for all possible bytecode instructions:

| Category | Opcodes | Description |
|----------|---------|-------------|
| Constants | OP_CONSTANT | Loads a constant from the constant pool |
| Literals | OP_NIL, OP_TRUE, OP_FALSE | Loads literal values |
| Stack | OP_POP | Removes the top value from the stack |
| Variables | OP_GET_LOCAL, OP_SET_LOCAL | Accesses local variables |
| | OP_GET_GLOBAL, OP_SET_GLOBAL, OP_DEFINE_GLOBAL | Accesses global variables |
| | OP_GET_UPVALUE, OP_SET_UPVALUE | Accesses upvalues (for closures) |
| Properties | OP_GET_PROPERTY, OP_SET_PROPERTY | Accesses object properties |
| | OP_GET_SUPER | Accesses superclass methods |
| Arithmetic | OP_ADD, OP_SUBTRACT, OP_MULTIPLY, OP_DIVIDE | Performs arithmetic operations |
| | OP_NEGATE | Negates a number |
| Comparison | OP_EQUAL, OP_GREATER, OP_LESS | Compares values |
| Logic | OP_NOT | Logical negation |
| Control Flow | OP_JUMP, OP_JUMP_IF_FALSE, OP_LOOP | Controls execution flow |
| Functions | OP_CALL, OP_RETURN | Calls and returns from functions |
| | OP_CLOSURE, OP_CLOSE_UPVALUE | Creates and manages closures |
| OOP | OP_CLASS, OP_METHOD, OP_INHERIT | Implements OOP features |
| I/O | OP_PRINT | Prints values |

Sources: [c/chunk.h:10-103]()

## Instruction Encoding

Different instructions have different operand formats. Here are some examples of how instructions are encoded:

1. Instructions with no operands (e.g., OP_RETURN, OP_ADD):
   ```
   [opcode]
   ```

2. Instructions with a single operand referring to the constant pool (e.g., OP_CONSTANT):
   ```
   [opcode][constant index]
   ```

3. Instructions with jump offsets (e.g., OP_JUMP):
   ```
   [opcode][high byte of offset][low byte of offset]
   ```

4. Instructions for local variables (e.g., OP_GET_LOCAL):
   ```
   [opcode][local slot index]
   ```

The VM decodes these instructions during execution, extracting the operands as needed based on the opcode.

```mermaid
flowchart TD
    subgraph "Bytecode Instruction Examples"
        SimpleInstr["Simple Instruction\n[OP_ADD]"]
        ConstantInstr["Constant Instruction\n[OP_CONSTANT][index]"]
        JumpInstr["Jump Instruction\n[OP_JUMP][high byte][low byte]"]
        LocalInstr["Local Variable Instruction\n[OP_GET_LOCAL][slot]"]
    end
```

Sources: [c/debug.c:19-65](), [c/vm.c:402-422]()

## Chunk Creation and Manipulation

The chunk API provides functions for creating and manipulating chunks:

- `initChunk`: Initializes a new chunk
- `freeChunk`: Frees memory used by a chunk
- `writeChunk`: Appends a byte to a chunk's code array
- `addConstant`: Adds a value to the chunk's constant pool and returns its index

When adding constants to a chunk, values are stored in the chunk's constant pool, and instructions reference them by index.

```mermaid
sequenceDiagram
    participant Compiler
    participant Chunk
    participant ValueArray
    
    Compiler->>Chunk: initChunk()
    Note over Compiler,Chunk: Initialize chunk
    
    Compiler->>ValueArray: Add constant value
    ValueArray-->>Compiler: Return constant index
    
    Compiler->>Chunk: writeChunk(OP_CONSTANT)
    Compiler->>Chunk: writeChunk(constant_index)
    Note over Compiler,Chunk: Write instruction with operand
    
    Compiler->>Chunk: writeChunk(OP_RETURN)
    Note over Compiler,Chunk: Write final return instruction
```

Sources: [c/compiler.c:219-278]()

## Value Representation

Values in the constant pool are represented using the `Value` type, which can hold different kinds of values (numbers, booleans, nil, objects). This allows the bytecode to work with various data types.

The `Value` type uses a tagged union approach to represent different types efficiently. For objects (strings, functions, etc.), the constant pool stores references to heap-allocated objects.

Sources: [c/object.h:92-181]()

## Bytecode Debugging

The VM includes a disassembler in the `debug.c` file that can print human-readable representations of bytecode. This is useful for debugging and understanding how the bytecode works.

The disassembler shows:
- Instruction offset
- Line number in source code
- Opcode name
- Operands (if any)

Example output might look like:
```
== test chunk ==
0000    123 OP_CONSTANT         0 '1.2'
0002    123 OP_CONSTANT         1 '3.4'
0004    123 OP_ADD
0005    123 OP_PRINT
0006    124 OP_RETURN
```

In the above, each line shows:
- The offset in the chunk (0000, 0002, etc.)
- The source line number (123, 124)
- The opcode name (OP_CONSTANT, OP_ADD, etc.)
- Any operands (constant indices 0 and 1)
- The value of constants (when applicable)

Sources: [c/debug.c:12-227]()

## Bytecode Generation

The compiler is responsible for generating bytecode from source code. It parses the source code and emits appropriate bytecode instructions.

When the compiler encounters different language constructs, it translates them into sequences of bytecode instructions:

- Expressions become instructions that push values onto the stack
- Statements become instructions that perform actions
- Control structures (if, while, for) become instructions that control the flow of execution

Several helper functions assist in bytecode generation:
- `emitByte`: Emits a single byte
- `emitBytes`: Emits two bytes (usually an opcode followed by an operand)
- `emitConstant`: Adds a value to the constant pool and emits an OP_CONSTANT instruction
- `emitReturn`: Emits an OP_RETURN instruction

Sources: [c/compiler.c:218-279]()

## VM Interpretation

The bytecode is executed by the VM, which:
1. Reads each instruction from the chunk
2. Decodes the opcode and operands
3. Performs the corresponding operation
4. Advances to the next instruction

```mermaid
flowchart LR
    subgraph "Virtual Machine Execution"
        direction TB
        Start["Start VM"] --> ReadByte["Read byte (opcode)"]
        ReadByte --> DecodeInstruction["Decode instruction"]
        DecodeInstruction --> ReadOperands["Read operands (if any)"]
        ReadOperands --> ExecuteInstruction["Execute instruction"]
        ExecuteInstruction --> More{"More bytes?"}
        More -->|Yes| ReadByte
        More -->|No| End["End VM"]
    end
```

The VM maintains an instruction pointer (`ip`) that points to the current instruction being executed. The VM also keeps a stack of values that instructions operate on.

Sources: [c/vm.c:394-447](), [c/vm.c:143-148]()

## Conclusion

The bytecode representation in clox provides a compact, efficient format for representing Lox programs in a way that can be easily executed by the VM. It strikes a balance between simplicity and expressiveness, allowing for efficient execution of Lox programs while being relatively straightforward to generate and interpret.

---

# Page: Virtual Machine

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)

</details>



This document explains the virtual machine (VM) architecture and implementation in clox, the C implementation of the Lox programming language. The VM executes bytecode produced by the compiler (for details on the bytecode format, see [Bytecode Representation](#4.2)). This page covers the VM's data structures, execution model, and key operations.

## Overview

The clox VM is a stack-based bytecode interpreter that executes instructions sequentially. It maintains a value stack for operands, a call frame stack for function calls, and manages runtime objects through a garbage collector.

```mermaid
graph TD
    subgraph "Virtual Machine"
        VM["VM Structure"] --> Stack["Value Stack"]
        VM --> Frames["Call Frames"]
        VM --> Globals["Global Variables Table"]
        VM --> Strings["String Intern Table"]
        VM --> Objs["Objects Linked List"]
        VM --> OpenUpvals["Open Upvalues"]
        VM --> GC["Garbage Collection Fields"]
    end
    
    subgraph "Execution"
        Run["run()"] --> Dispatch["Instruction Dispatch"]
        Dispatch --> OpHandlers["Opcode Handlers"]
    end
    
    subgraph "External Components"
        Compiler["Compiler"] --> VM
        Chunks["Bytecode Chunks"] --> VM
        Memory["Memory Manager"] <--> VM
    end
    
    Run -.-> Stack
    Run -.-> Frames
```

Sources: [c/vm.h:24-82](), [c/vm.c:395-1076]()

## VM Data Structures

### VM Structure

The core VM structure holds all runtime state:

```mermaid
classDiagram
    class VM {
        CallFrame frames[FRAMES_MAX]
        int frameCount
        Value stack[STACK_MAX]
        Value* stackTop
        Table globals
        Table strings
        ObjString* initString
        ObjUpvalue* openUpvalues
        size_t bytesAllocated
        size_t nextGC
        Obj* objects
        int grayCount
        int grayCapacity
        Obj** grayStack
    }
    
    class CallFrame {
        ObjClosure* closure
        uint8_t* ip
        Value* slots
    }
    
    VM "1" -- "0..*" CallFrame : contains
```

The key components of the VM structure are:

- **Value stack**: A fixed-size array of values that holds operands for instructions and function call arguments
- **Call frames**: An array of call frames for function calls, with each frame containing:
  - A pointer to the current closure being executed
  - An instruction pointer (IP) to the current bytecode instruction
  - A pointer to the frame's slice of the value stack
- **Global variables**: A hash table mapping variable names to values
- **String intern table**: A hash table for efficient string storage and comparison
- **Objects list**: A linked list of all heap-allocated objects
- **Garbage collection fields**: Metadata for the garbage collector

Sources: [c/vm.h:20-82](), [c/vm.h:28-39]()

### Stack Organization

The VM uses a single contiguous stack array to store values. Each call frame has a `slots` pointer that points to its starting position in the value stack:

```mermaid
graph TD
    subgraph "VM Stack"
        Stack["Value stack[STACK_MAX]"] 
    end
    
    subgraph "CallFrame 0 (Script)"
        Frame0["frames[0]"] --> IP0["ip: current bytecode position"]
        Frame0 --> Slots0["slots: points to stack base"]
        Frame0 --> Closure0["closure: current function"]
    end
    
    subgraph "CallFrame 1 (Function Call)"
        Frame1["frames[1]"] --> IP1["ip: current bytecode position"]
        Frame1 --> Slots1["slots: points after arguments"]
        Frame1 --> Closure1["closure: current function"]
    end
    
    Slots0 --> Stack
    Slots1 --> Stack
    
    stackTop["stackTop"] --> Stack
```

Stack operations are implemented with simple pointer manipulation:

```
push(): *vm.stackTop++ = value
pop(): return *--vm.stackTop
peek(distance): return vm.stackTop[-1 - distance]
```

Sources: [c/vm.h:24-26](), [c/vm.c:150-164]()

## VM Initialization and Operation

### Initialization and Cleanup

The VM is initialized with `initVM()` which:
- Resets the stack
- Initializes the global variable table
- Sets up the string intern table
- Registers native functions

When the VM is no longer needed, `freeVM()` cleans up all resources.

Sources: [c/vm.c:98-148]()

### Execution Model

The core of the VM is the `run()` function which implements the bytecode interpreter loop:

```mermaid
flowchart TD
    Start["Start run()"] --> Loop["Main Execution Loop"]
    
    Loop --> ReadByte["Read next byte (opcode)"]
    ReadByte --> Switch["Switch on opcode"]
    
    Switch --> |OP_CONSTANT| Constant["Push constant onto stack"]
    Switch --> |OP_RETURN| Return["Handle return"]
    Switch --> |OP_CALL| Call["Call function"]
    Switch --> |OP_GET_PROPERTY| GetProp["Get object property"]
    Switch --> |other opcodes...| Other["Handle other operations"]
    
    Constant --> Loop
    Return --> |if top frame| End["Return from run()"]
    Return --> |else| Loop
    Call --> Loop
    GetProp --> Loop
    Other --> Loop
```

Each instruction is processed by:
1. Reading the opcode
2. Fetching any operands
3. Performing the required operation (often manipulating the stack)
4. Updating the instruction pointer

Sources: [c/vm.c:395-1076]()

## Instruction Handling

The VM uses a big switch statement to dispatch opcodes. Here's how some key instructions are handled:

| Opcode Type | Description | Implementation |
|-------------|-------------|----------------|
| Stack Operations | OP_CONSTANT, OP_POP, etc. | Push values onto or pop values from the stack |
| Arithmetic | OP_ADD, OP_SUBTRACT, etc. | Pop operands, perform operation, push result |
| Variables | OP_GET_GLOBAL, OP_SET_LOCAL, etc. | Access or modify variables in appropriate scope |
| Control Flow | OP_JUMP, OP_LOOP, etc. | Modify the instruction pointer to change execution flow |
| Function Calls | OP_CALL, OP_RETURN, etc. | Create/destroy call frames, manage call stack |
| Object Operations | OP_GET_PROPERTY, OP_METHOD, etc. | Manipulate object fields and methods |

Source: [c/vm.c:477-1075]()

## Function Calls

Function calls in the VM involve creating a new call frame. The process is:

1. Push the function and arguments onto the stack
2. Check arity (argument count)
3. Create a new call frame with:
   - A pointer to the function's closure
   - The instruction pointer set to the function's code
   - The slots pointer set to the function's location on the stack
4. Increment the frame count
5. Continue execution with the new frame

When a function returns (OP_RETURN), the VM:
1. Gets the return value from the top of the stack
2. Closes any open upvalues
3. Decrements the frame count
4. Pushes the return value onto the caller's stack

Sources: [c/vm.c:170-206](), [c/vm.c:209-264]()

```mermaid
sequenceDiagram
    participant VM
    participant Stack
    participant CallFrames
    
    VM->>Stack: Push function and arguments
    VM->>VM: callValue(callee, argCount)
    Note over VM: Check if callee is callable
    VM->>VM: call(closure, argCount)
    Note over VM: Verify argument count
    VM->>CallFrames: Create new frame
    VM->>VM: Continue execution in new frame
    
    Note over VM: ... function execution ...
    
    VM->>VM: Handle OP_RETURN
    VM->>Stack: Pop values up to function
    VM->>CallFrames: Restore previous frame
    VM->>Stack: Push return value
```

Sources: [c/vm.c:170-264]()

## Object Management

The VM creates and manages objects through the object system. Objects are heap-allocated structures with a common header:

```mermaid
classDiagram
    class Obj {
        ObjType type
        bool isMarked
        Obj* next
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    class ObjFunction {
        Obj obj
        int arity
        int upvalueCount
        Chunk chunk
        ObjString* name
    }
    
    class ObjClosure {
        Obj obj
        ObjFunction* function
        ObjUpvalue** upvalues
        int upvalueCount
    }
    
    class ObjClass {
        Obj obj
        ObjString* name
        Table methods
    }
    
    class ObjInstance {
        Obj obj
        ObjClass* klass
        Table fields
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
```

All objects are linked in a list starting at `vm.objects`, which the garbage collector uses to traverse all objects.

Sources: [c/object.h:62-178](), [c/object.c:18-38]()

## Memory Management and Garbage Collection

The VM integrates with the garbage collector through:

1. **Root marking**: Identifying all directly accessible objects from the VM (stack, globals, etc.)
2. **Reference tracing**: Following references from roots to find all reachable objects
3. **Sweeping**: Freeing memory for unreachable objects

The VM provides several entry points for the garbage collector:
- `markRoots()`: Marks all values directly accessible from the VM
- `traceReferences()`: Follows references from marked objects
- `sweep()`: Frees memory for unmarked objects

The garbage collector runs when memory usage exceeds a threshold or can be triggered during development.

Sources: [c/memory.c:52-334]()

## Runtime Errors

When the VM encounters a runtime error, it:
1. Formats and prints an error message
2. Prints a stack trace showing the call stack at the point of the error
3. Resets the stack
4. Returns an error code to the caller

```c
static void runtimeError(const char* format, ...) {
  // Format and print error message
  
  // Print stack trace
  for (int i = vm.frameCount - 1; i >= 0; i--) {
    CallFrame* frame = &vm.frames[i];
    ObjFunction* function = frame->closure->function;
    // Print function name and line number
  }
  
  resetStack();
}
```

Sources: [c/vm.c:46-86]()

## Native Functions

The VM supports native functions implemented in C through the `ObjNative` type. Native functions:
1. Are registered during VM initialization
2. Have direct access to the VM's stack
3. Can manipulate values directly
4. Return values that get pushed onto the VM stack

The VM comes with a built-in native function `clock()` that measures time.

Source: [c/vm.c:30-32](), [c/vm.c:89-95](), [c/vm.c:131-132]()

## Conclusion

The clox Virtual Machine implements a complete stack-based bytecode interpreter that efficiently executes Lox code. It handles function calls, object management, memory management, and error handling, providing the runtime environment for Lox programs.

For details on the bytecode format executed by the VM, see [Bytecode Representation](#4.2), and for information about memory management, see [Memory Management and Garbage Collection](#4.5).

---

# Page: Value Representation

# Value Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/common.h](c/common.h)
- [c/value.c](c/value.c)
- [c/value.h](c/value.h)

</details>



This document explains how different types of values are represented in memory within the C implementation (clox) of the Lox programming language. It covers both the standard tagged union approach and the NaN boxing optimization technique for efficiently storing and manipulating values. For information about the virtual machine that operates on these values, see [Virtual Machine](#4.3).

## Value Types Overview

The clox implementation needs to represent all of Lox's runtime values:

- **Primitive Values**: booleans (`true`/`false`), `nil`, and numbers (double-precision floating point)
- **Object Values**: strings, functions, closures, classes, and instances

The challenge is to create a C representation that can efficiently store and manipulate all these different types of values.

```mermaid
classDiagram
    class "Value" {
        Can be any of these types
    }
    Value <|-- "Boolean"
    Value <|-- "Nil"
    Value <|-- "Number"
    Value <|-- "Object"
    Object <|-- "String"
    Object <|-- "Function"
    Object <|-- "Closure"
    Object <|-- "Class"
    Object <|-- "Instance"
    
    class "Boolean" {
        true/false
    }
    class "Nil" {
        nil
    }
    class "Number" {
        double-precision
    }
    class "Object" {
        heap-allocated
    }
```

Sources: [c/value.h:98-106]()

## Standard Value Representation: Tagged Union

In the standard representation, values are stored using a tagged union pattern where a type tag indicates which field of the union contains the actual value.

```mermaid
classDiagram
    class "Value" {
        ValueType type
        union {
            bool boolean
            double number
            Obj* obj
        } as
    }
    
    class "ValueType" {
        <<enum>>
        VAL_BOOL
        VAL_NIL
        VAL_NUMBER
        VAL_OBJ
    }
    
    Value --> ValueType : contains
```

This approach provides a clean, type-safe way to store different types of values with explicit type information. Each Value consists of:

1. A `type` field indicating what kind of value it is
2. A union containing the actual value data

The union ensures we only use the memory needed for the largest type (typically the `double` field at 8 bytes on most systems), while the `type` field adds a small overhead to store the type information.

Sources: [c/value.h:98-123]()

## Value Access Macros

To make working with the Value type more convenient, clox defines a set of macros:

### Type Checking Macros

```
IS_BOOL(value)    - Returns true if value is a boolean
IS_NIL(value)     - Returns true if value is nil
IS_NUMBER(value)  - Returns true if value is a number
IS_OBJ(value)     - Returns true if value is an object
```

### Value Extraction Macros

```
AS_BOOL(value)    - Extracts the boolean from a value
AS_NUMBER(value)  - Extracts the number from a value
AS_OBJ(value)     - Extracts the object pointer from a value
```

### Value Creation Macros

```
BOOL_VAL(value)   - Creates a Value containing a boolean
NIL_VAL           - Creates a Value containing nil
NUMBER_VAL(value) - Creates a Value containing a number
OBJ_VAL(object)   - Creates a Value containing an object pointer
```

These macros hide the internal structure of the Value type, allowing the implementation to be changed without affecting the rest of the codebase.

Sources: [c/value.h:124-149]()

## NaN Boxing Optimization

As an optimization, clox can be configured to use NaN boxing instead of the tagged union approach. NaN boxing is a clever technique that exploits properties of IEEE 754 floating-point numbers to pack both type information and value data into a single 64-bit value.

```mermaid
graph TD
    subgraph "NaN Boxing Value (64 bits)"
        direction LR
        SignBit["Sign Bit (1 bit)"] --- QuietNaN["Quiet NaN Bits (12-13 bits)"] --- Payload["Payload (50-51 bits)"]
    end
```

### IEEE 754 Double-Precision Format

In the IEEE 754 format, a specific bit pattern represents NaN (Not a Number):
- The sign bit can be 0 or 1
- The exponent bits are all 1s
- The mantissa (fraction) bits are non-zero

This means there are many bit patterns that all represent NaN. NaN boxing exploits this to encode other value types within these unused NaN patterns.

### Encoding Scheme

```mermaid
graph TB
    Value["64-bit Value"] --> IsNaN{"Is NaN Pattern?"}
    IsNaN -->|"No"| Number["Regular IEEE Number"]
    IsNaN -->|"Yes"| TypeCheck{"Check Tag Bits"}
    TypeCheck -->|"Sign=1, QNAN=1"| Object["Object Pointer"]
    TypeCheck -->|"TAG_NIL=01"| Nil["Nil Value"]
    TypeCheck -->|"TAG_FALSE=10"| False["False Value"]
    TypeCheck -->|"TAG_TRUE=11"| True["True Value"]
```

The encoding works as follows:

1. If the quiet NaN bits are NOT set, the value is a regular number.
2. If the quiet NaN bits are set, the value is a special value:
   - Sign bit clear, TAG_NIL (01): nil value
   - Sign bit clear, TAG_FALSE (10): false value
   - Sign bit clear, TAG_TRUE (11): true value
   - Sign bit set: object pointer (stored in the payload bits)

This clever encoding allows all Lox values to fit in a single 64-bit word, improving memory usage and performance.

Sources: [c/value.h:18-93](), [c/common.h:10-12]()

## Memory Layout Comparison

Here's a comparison of memory layouts between the standard representation and NaN boxing:

| Implementation | Memory Usage | Type Information | Value Storage |
|----------------|--------------|------------------|--------------|
| Tagged Union | 16 bytes (typically) | Explicit type field | Union of possible values |
| NaN Boxing | 8 bytes | Encoded in bit patterns | Same 64 bits as type info |

NaN boxing reduces memory usage by 50% compared to the tagged union approach, which is significant for a language implementation.

## Value Arrays

Values are often stored in arrays, particularly for constant pools in bytecode chunks. The `ValueArray` structure provides a dynamic array specifically for values:

```mermaid
classDiagram
    class "ValueArray" {
        int capacity
        int count
        Value* values
    }
    
    ValueArray --> "Value" : contains
```

The ValueArray provides basic operations:
- `initValueArray()`: Initialize an empty array
- `writeValueArray()`: Add a value to the array, growing if needed
- `freeValueArray()`: Free the array's memory

Sources: [c/value.h:154-170](), [c/value.c:13-36]()

## Value Operations

### Printing Values

The `printValue()` function outputs a human-readable representation of a value, handling each value type differently:

- Booleans: "true" or "false"
- Nil: "nil"
- Numbers: The numeric value
- Objects: Delegates to `printObject()` which handles different object types

### Comparing Values

The `valuesEqual()` function determines if two values are equal:

- Values of different types are never equal
- For booleans: Compare the boolean values
- For nil: Always equal (there's only one nil)
- For numbers: Compare the numeric values
- For objects: In the standard implementation, compare object identity (pointers)

These operations adapt to the value representation in use (tagged union or NaN boxing).

Sources: [c/value.c:38-110]()

## Implementation Switching

The codebase can switch between the standard tagged union representation and the NaN boxing optimization through a compile-time flag:

```c
#define NAN_BOXING
```

When this flag is defined in `common.h`, the NaN boxing implementation is used; otherwise, the standard tagged union is used. This conditional compilation allows for easy benchmarking and comparison between the two approaches.

Sources: [c/common.h:10-12](), [c/value.h:18-152]()

---

# Page: Memory Management and Garbage Collection

# Memory Management and Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/chunk.h](c/chunk.h)
- [c/compiler.c](c/compiler.c)
- [c/compiler.h](c/compiler.h)
- [c/debug.c](c/debug.c)
- [c/memory.c](c/memory.c)
- [c/object.c](c/object.c)
- [c/object.h](c/object.h)
- [c/table.c](c/table.c)
- [c/table.h](c/table.h)
- [c/vm.c](c/vm.c)
- [c/vm.h](c/vm.h)
- [note/log.txt](note/log.txt)

</details>



This page documents the memory management system and garbage collection implementation in the clox interpreter. It explains how objects are allocated, tracked, and freed when no longer needed. For information about the value representation system that works alongside this memory management system, see [Value Representation](#4.4).

## Overview

Clox implements an automatic memory management system with a mark-sweep garbage collector. This system handles all dynamic memory allocation for the interpreter, ensuring that memory is properly cleaned up when objects are no longer in use.

```mermaid
flowchart TB
    subgraph "Memory Lifecycle"
        Allocate["Object Allocation"]
        Track["Object Tracking"]
        Collect["Garbage Collection"]
        Free["Object Freeing"]
        
        Allocate --> Track
        Track --> Collect
        Collect --> Free
        Free --> Allocate
    end
```

Sources: [c/memory.c:18-51](), [c/object.c:14-42]()

## Core Memory Management

### Memory Allocator

The central function for memory management is `reallocate` in memory.c. It serves as a universal memory handling function that can allocate new memory, resize existing allocations, or free memory:

```mermaid
flowchart TD
    Start["reallocate(pointer, oldSize, newSize)"]
    UpdateBytes["Update bytesAllocated counter"]
    CheckGrow["Is newSize > oldSize?"]
    CheckThreshold["bytesAllocated > nextGC?"]
    RunGC["collectGarbage()"]
    CheckFree["Is newSize == 0?"]
    FreeMemory["free(pointer)"]
    ReturnNull["Return NULL"]
    Reallocate["void* result = realloc(pointer, newSize)"]
    CheckNull["Is result == NULL?"]
    ExitProgram["exit(1)"]
    ReturnResult["Return result"]
    
    Start --> UpdateBytes
    UpdateBytes --> CheckGrow
    CheckGrow -- Yes --> CheckThreshold
    CheckThreshold -- Yes --> RunGC
    CheckGrow -- No --> CheckFree
    CheckThreshold -- No --> CheckFree
    RunGC --> CheckFree
    
    CheckFree -- Yes --> FreeMemory
    FreeMemory --> ReturnNull
    CheckFree -- No --> Reallocate
    
    Reallocate --> CheckNull
    CheckNull -- Yes --> ExitProgram
    CheckNull -- No --> ReturnResult
```

Sources: [c/memory.c:23-51]()

### Object Allocation

All runtime objects in clox share a common header defined by the `Obj` struct. New objects are allocated using the `ALLOCATE_OBJ` macro which calls `allocateObject()`:

```mermaid
classDiagram
    class Obj {
        ObjType type
        bool isMarked
        Obj* next
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    class ObjFunction {
        Obj obj
        int arity
        int upvalueCount
        Chunk chunk
        ObjString* name
    }
    
    class ObjClosure {
        Obj obj
        ObjFunction* function
        ObjUpvalue** upvalues
        int upvalueCount
    }
    
    class ObjClass {
        Obj obj
        ObjString* name
        Table methods
    }
    
    class ObjInstance {
        Obj obj
        ObjClass* klass
        Table fields
    }
    
    class ObjUpvalue {
        Obj obj
        Value* location
        Value closed
        ObjUpvalue* next
    }
    
    class ObjBoundMethod {
        Obj obj
        Value receiver
        ObjClosure* method
    }
    
    Obj <|-- ObjString
    Obj <|-- ObjFunction
    Obj <|-- ObjClosure
    Obj <|-- ObjClass
    Obj <|-- ObjInstance
    Obj <|-- ObjUpvalue
    Obj <|-- ObjBoundMethod
```

Sources: [c/object.h:15-216](), [c/object.c:14-42]()

When a new object is allocated:
1. Memory is allocated for the specific object type
2. The base `Obj` fields are initialized
3. The `isMarked` field is set to false
4. The object is added to the VM's linked list of objects

Sources: [c/object.c:19-38]()

## Garbage Collection

Clox implements a mark-sweep garbage collection algorithm. This process consists of three main phases:

```mermaid
flowchart LR
    subgraph "Garbage Collection Process"
        Mark["Mark Phase"]
        Trace["Trace References"]
        Sweep["Sweep Phase"]
        
        Mark --> Trace --> Sweep
    end
```

Sources: [c/memory.c:297-334]()

### When Collection Occurs

Garbage collection is triggered when:
1. The total allocated memory (`vm.bytesAllocated`) exceeds the threshold (`vm.nextGC`)
2. Explicitly for debugging with `DEBUG_STRESS_GC` defined

After each collection, the next collection threshold is set to a multiple of the current memory usage (defined by `GC_HEAP_GROW_FACTOR`).

Sources: [c/memory.c:20-38](), [c/memory.c:319-322]()

### Mark Phase

The mark phase starts by identifying all "root" objects that are directly accessible. This includes:

1. Values on the VM stack
2. All closures in the call frames
3. Open upvalues
4. Global variables
5. Compiler internals (during compilation)
6. The VM's `initString`

For each root object, the `markObject` function is called, which:
1. Marks the object as reachable by setting `isMarked` to true
2. Adds the object to a "gray stack" for processing its references

Sources: [c/memory.c:53-82](), [c/memory.c:233-261]()

### Trace References

After marking root objects, the collector processes the gray stack, "blackening" each object by recursively marking all objects it references:

```mermaid
flowchart TB
    subgraph "Tracing References"
        Process["Process gray stack"]
        CheckType["Check object type"]
        MarkReferences["Mark all referenced objects"]
        Pop["Remove from gray stack"]
        Empty["Is gray stack empty?"]
        
        Process --> CheckType
        CheckType --> MarkReferences
        MarkReferences --> Pop
        Pop --> Empty
        Empty -- No --> Process
        Empty -- Yes --> Done["Done tracing"]
    end
```

The `blackenObject` function handles marking an object's references based on its type:
- `ObjBoundMethod`: Mark its receiver and method
- `ObjClass`: Mark its name and methods table
- `ObjClosure`: Mark its function and upvalues
- `ObjFunction`: Mark its name and constants
- `ObjInstance`: Mark its class and fields table
- `ObjUpvalue`: Mark its closed value

Sources: [c/memory.c:96-160](), [c/memory.c:264-269]()

### Sweep Phase

After marking all reachable objects, the sweep phase frees any objects that weren't marked:

```mermaid
flowchart LR
    subgraph "Sweep Phase"
        Traverse["Traverse object list"]
        IsMarked{"Is object marked?"}
        Unmark["Unmark for next GC"]
        Continue["Move to next object"]
        Free["Free object's memory"]
        Update["Update object list"]
        
        Traverse --> IsMarked
        IsMarked -- Yes --> Unmark
        Unmark --> Continue
        IsMarked -- No --> Free
        Free --> Update
        Update --> Continue
        Continue --> Traverse
    end
```

The `sweep` function:
1. Iterates through the VM's linked list of objects
2. For marked objects, resets the `isMarked` flag and continues
3. For unmarked objects, removes them from the list and frees their memory

Sources: [c/memory.c:272-294](), [c/memory.c:163-231]()

## Object Tracking

All objects allocated in clox are tracked through a linked list, starting at `vm.objects`. This enables the garbage collector to find all objects during the sweep phase.

```mermaid
flowchart LR
    subgraph "Object Tracking"
        VM["VM Objects List"]
        Obj1["Object 1"]
        Obj2["Object 2"]
        Obj3["Object 3"]
        ObjN["Object N"]
        
        VM --> Obj1
        Obj1 --> Obj2
        Obj2 --> Obj3
        Obj3 --> "..." --> ObjN
        ObjN --> NULL
    end
```

When a new object is allocated, it's added to the front of this list:

```
object->next = vm.objects;
vm.objects = object;
```

Sources: [c/vm.h:75](), [c/object.c:26-28]()

## Special Memory Handling Cases

### String Interning

To optimize string handling, clox implements string interning. When a new string is created, the system first checks if an identical string already exists:

```mermaid
flowchart TD
    Start["copyString/takeString"]
    Hash["Compute string hash"]
    Lookup["Look up in vm.strings table"]
    Found{"String found?"}
    Return["Return existing string"]
    Allocate["Allocate new string"]
    Store["Store in strings table"]
    
    Start --> Hash --> Lookup --> Found
    Found -- Yes --> Return
    Found -- No --> Allocate --> Store --> Return
```

This approach ensures that identical strings have the same pointer, enabling fast equality checks and reducing memory usage.

Sources: [c/object.c:146-183](), [c/table.c:163-193]()

### Upvalue Management

Upvalues represent variables captured by closures. When a variable is captured, an upvalue points to its location on the stack. When the variable goes out of scope, its value is copied into the upvalue's `closed` field, and the upvalue is removed from the list of open upvalues.

This process is handled by:
- `captureUpvalue`: Creates or reuses an upvalue for a local variable
- `closeUpvalues`: Closes upvalues when variables go out of scope

```mermaid
flowchart TB
    subgraph "Upvalue Lifecycle"
        direction LR
        Capture["captureUpvalue()"]
        Access["Access via upvalue"]
        Close["closeUpvalues()"]
        
        Capture --> Access
        Access --> Close
    end
    
    subgraph "Variable Scope"
        direction LR
        Create["Create local variable"]
        Use["Use in current scope"]
        OutOfScope["Variable out of scope"]
        
        Create --> Use --> OutOfScope
    end
    
    Create --> Capture
    OutOfScope --> Close
```

Sources: [c/vm.c:317-354](), [c/compiler.c:443-489]()

### Garbage Collection Gray Stack

During the mark phase, the garbage collector uses a gray stack to track objects that have been marked but whose references haven't been processed yet. This avoids recursive marking, which could cause stack overflows for deeply nested objects.

```mermaid
flowchart TB
    subgraph "Gray Stack Usage"
        Mark["markObject()"]
        Add["Add to gray stack"]
        Process["traceReferences()"]
        Remove["Remove from gray stack"]
        
        Mark --> Add
        Process --> Remove
    end
```

The gray stack is dynamically allocated and resized as needed:

```
if (vm.grayCapacity < vm.grayCount + 1) {
  vm.grayCapacity = GROW_CAPACITY(vm.grayCapacity);
  vm.grayStack = (Obj**)realloc(vm.grayStack, sizeof(Obj*) * vm.grayCapacity);
  
  if (vm.grayStack == NULL) exit(1);
}

vm.grayStack[vm.grayCount++] = object;
```

Sources: [c/memory.c:69-80](), [c/vm.h:77-80]()

## Debugging Memory Management

Clox includes several debugging options for memory management:

1. `DEBUG_LOG_GC`: Logs garbage collection events
2. `DEBUG_STRESS_GC`: Triggers garbage collection on every allocation
3. `DEBUG_PRINT_CODE`: Prints compiled bytecode (helps trace memory usage)

```
#ifdef DEBUG_LOG_GC
  printf("%p allocate %zu for %d\n", (void*)object, size, type);
#endif
```

Sources: [c/memory.c:32-34](), [c/memory.c:298-332]()

## How Garbage Collection Integrates with the VM

The garbage collector is tightly integrated with the VM:

1. The VM initializes memory management fields in `initVM()`
2. Memory is tracked during execution
3. Garbage collection may be triggered during calls to `reallocate()`
4. All objects are freed in `freeVM()`

```
void initVM() {
  resetStack();
  vm.objects = NULL;
  vm.bytesAllocated = 0;
  vm.nextGC = 1024 * 1024;
  
  vm.grayCount = 0;
  vm.grayCapacity = 0;
  vm.grayStack = NULL;
  
  initTable(&vm.globals);
  initTable(&vm.strings);
  
  vm.initString = NULL;
  vm.initString = copyString("init", 4);
  
  defineNative("clock", clockNative);
}
```

Sources: [c/vm.c:98-133](), [c/vm.c:135-148]()

## Table Handling During Garbage Collection

Hash tables (used for global variables, string interning, and object fields) receive special handling during garbage collection:

1. `tableRemoveWhite()`: Removes entries with unmarked keys from a table
2. `markTable()`: Marks all keys and values in a table

```
void tableRemoveWhite(Table* table) {
  for (int i = 0; i < table->capacity; i++) {
    Entry* entry = &table->entries[i];
    if (entry->key != NULL && !entry->key->obj.isMarked) {
      tableDelete(table, entry->key);
    }
  }
}
```

Sources: [c/table.c:196-213](), [c/memory.c:314-315]()

---

# Page: Functions and Closures

# Functions and Closures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/calls-and-functions.md](book/calls-and-functions.md)
- [book/closures.md](book/closures.md)
- [book/garbage-collection.md](book/garbage-collection.md)
- [book/types-of-values.md](book/types-of-values.md)
- [site/calls-and-functions.html](site/calls-and-functions.html)
- [site/closures.html](site/closures.html)
- [site/garbage-collection.html](site/garbage-collection.html)
- [site/types-of-values.html](site/types-of-values.html)

</details>



This page documents the implementation of functions and closures in the clox C implementation of the Lox programming language. In clox, functions are first-class values that can be called, passed around, and stored in variables, while closures are functions that can capture and reference variables from their enclosing scopes.

For information about function calls and basic function implementation without closures, see [Calls and Functions](#4.7). For information about classes and methods built on top of this implementation, see [Object-Oriented Programming](#4.9).

## Overview

In clox, functions and closures are implemented with a two-part approach:

1. `ObjFunction` - The compile-time representation containing bytecode and metadata
2. `ObjClosure` - The runtime wrapper that includes captured variables (upvalues)

The key challenge in implementing closures is handling variables that need to outlive their original scope. Clox uses a clever approach that keeps variables on the stack for as long as possible, and only moves them to the heap when necessary.

```mermaid
classDiagram
    class Obj {
        ObjType type
        Obj* next
    }
    
    class ObjFunction {
        Obj obj
        int arity
        Chunk chunk
        ObjString* name
        int upvalueCount
    }
    
    class ObjClosure {
        Obj obj
        ObjFunction* function
        ObjUpvalue** upvalues
        int upvalueCount
    }
    
    class ObjUpvalue {
        Obj obj
        Value* location
        ObjUpvalue* next
        Value closed
    }
    
    Obj <|-- ObjFunction : inherits
    Obj <|-- ObjClosure : inherits
    Obj <|-- ObjUpvalue : inherits
    ObjClosure --> ObjFunction : references
    ObjClosure --> ObjUpvalue : contains array of
```

Sources: [site/closures.html](), [object.h](), [site/calls-and-functions.html]()

## Function and Closure Object Structure

### Function Objects

The `ObjFunction` struct represents the compile-time state of a function:

- `arity`: Number of parameters the function expects
- `chunk`: Contains the bytecode and constants for the function
- `name`: Function name (for debugging)
- `upvalueCount`: Number of variables captured from outer scopes

Functions are created during compilation and stored in constant tables.

### Closure Objects

The `ObjClosure` struct wraps a function and adds captured variables:

- `function`: Pointer to the underlying `ObjFunction`
- `upvalues`: Array of pointers to `ObjUpvalue` objects
- `upvalueCount`: Number of upvalues

Every function, even those that don't capture variables, is wrapped in a closure at runtime for consistency.

Sources: [object.h](), [site/closures.html:166-167](), [site/closures.html:220-222]()

## Upvalue Mechanism

The most complex part of the closure implementation is the upvalue system, which handles captured variables.

```mermaid
graph TD
    subgraph "Runtime State"
        Stack["VM Stack"] --> LocalVar["Local Variables"]
        Closure["ObjClosure"] --> Upvalues["Upvalue Array"]
        Upvalues --> OpenUpvalue["Open Upvalue (points to stack)"]
        Upvalues --> ClosedUpvalue["Closed Upvalue (contains value)"]
        OpenUpvalue -.-> LocalVar["Variable on Stack"]
        VM["VM"] --> OpenUpvalueList["Linked List of Open Upvalues"]
        OpenUpvalueList -.-> OpenUpvalue
    end
```

An upvalue represents a captured variable and can be in one of two states:

1. **Open**: The variable is still on the stack, and the upvalue points to its stack slot
2. **Closed**: The variable has been moved off the stack, and the upvalue contains its own copy

Sources: [site/closures.html:378-418](), [site/closures.html:528-570]()

### Upvalue Object Structure

The `ObjUpvalue` struct has these key fields:

- `location`: Pointer to where the variable's value is stored (initially on the stack)
- `closed`: Storage for the value after the variable leaves the stack
- `next`: Pointer to the next upvalue in a linked list of open upvalues

Sources: [object.h](), [site/closures.html:562-570]()

## Variable Capture Process

The process of capturing variables involves both compile-time and runtime components.

### Compile-Time Resolution

When the compiler encounters a variable reference, it:

1. First tries to resolve it as a local variable in the current function
2. If not found, it tries to resolve it in enclosing functions
3. If found in an enclosing function, it marks it as an upvalue

The compiler tracks upvalues for each function, recording whether they:
- Directly capture a local from the immediately enclosing function
- Indirectly capture an upvalue from the enclosing function

```mermaid
flowchart TD
    A["Variable Reference"] --> B{"Is it a local variable?"}
    B -->|"Yes"| C["Use local variable instructions\n(OP_GET_LOCAL/OP_SET_LOCAL)"]
    B -->|"No"| D{"Is it in an enclosing function?"}
    D -->|"Yes"| E["Create upvalue reference"]
    D -->|"No"| F["Treat as global variable"]
    E --> G["Use upvalue instructions\n(OP_GET_UPVALUE/OP_SET_UPVALUE)"]
```

Sources: [compiler.c](), [site/closures.html:422-450](), [site/closures.html:600-639]()

### Runtime Capture

When a closure is created at runtime (when executing `OP_CLOSURE`):

1. The VM creates the `ObjClosure` object
2. For each upvalue, the VM:
   - Either captures a variable from the current stack frame
   - Or reuses an upvalue from the enclosing closure
3. Captured stack variables become "open upvalues" that point directly to the stack

Sources: [vm.c](), [site/closures.html:376-412](), [site/closures.html:684-707]()

## Closing Upvalues

When a variable's scope ends (e.g., when returning from a function), its stack slot will be reclaimed. If the variable is captured, the VM must "close" the upvalue:

```mermaid
graph TD
    subgraph "Before Closing"
        Stack["Value on Stack"] 
        UpvalueOpen["Open Upvalue"] -->|"location points to"| Stack
        VMList["VM's Open Upvalue List"] -->|"contains"| UpvalueOpen
    end
    
    subgraph "After Closing"
        UpvalueClosed["Closed Upvalue"]
        UpvalueClosed -->|"location points to"| ClosedField["closed field"]
        VMListUpdated["VM's Open Upvalue List"] -/->|"no longer contains"| UpvalueClosed
    end
```

1. The value is copied from the stack to the upvalue's `closed` field
2. The `location` pointer is updated to point to this field
3. The upvalue is removed from the VM's list of open upvalues

This process allows variables to exist on the heap after their stack frames are gone.

Sources: [vm.c](), [site/closures.html:713-754](), [site/closures.html:851-877]()

## Implementation Flow

The complete lifecycle of a function and closure involves these steps:

```mermaid
sequenceDiagram
    participant Compiler
    participant VM
    participant Stack
    participant Heap
    
    Note over Compiler: Compilation Phase
    Compiler->>Compiler: Parse function declaration
    Compiler->>Heap: Create ObjFunction
    Compiler->>Compiler: Analyze variable captures
    Compiler->>Compiler: Emit OP_CLOSURE instruction
    
    Note over VM: Runtime Phase
    VM->>VM: Execute OP_CLOSURE
    VM->>Heap: Create ObjClosure
    VM->>VM: Initialize upvalue array
    
    Note over VM: Function Execution
    VM->>VM: Call closure (OP_CALL)
    VM->>Stack: Create CallFrame
    VM->>VM: Execute function body
    
    Note over VM: When returning/exiting scope
    VM->>VM: Close upvalues for variables leaving scope
    VM->>Heap: Copy values from stack to closed upvalues
    Stack-->>Heap: Variables move from stack to heap
```

Sources: [vm.c](), [compiler.c](), [site/closures.html:222-341](), [site/closures.html:713-754]()

## Technical Design Considerations

### Efficient Stack Usage

Unlike jlox, which allocates all variables on the heap in Environment objects, clox keeps variables on the stack for as long as possible. This is significantly more efficient, especially for variables that are never captured by closures.

Only when a variable is both:
1. Captured by a closure, and
2. About to have its stack frame popped

is it moved to the heap through the closing mechanism.

### Shared Upvalues

When multiple nested closures capture the same variable, they share the same upvalue object. This ensures they access the same instance of the variable.

### Memory Management

Closures, functions, and upvalues are all heap-allocated objects managed by the garbage collector. The collector is responsible for freeing these objects when they're no longer reachable.

Sources: [site/closures.html:61-66](), [site/garbage-collection.html:147-215]()

## Key Instructions and Operations

Closures add these key bytecode instructions to the VM:

- `OP_CLOSURE`: Creates a new closure from a function
- `OP_GET_UPVALUE`: Reads a value from a captured variable
- `OP_SET_UPVALUE`: Writes a value to a captured variable
- `OP_CLOSE_UPVALUE`: Closes upvalues for variables leaving scope

Sources: [chunk.h](), [vm.c](), [site/closures.html:617-631]()

## Example Execution Flow

To illustrate the closure mechanism, let's trace what happens with this code:

```lox
fun makeCounter() {
  var count = 0;
  fun counter() {
    count = count + 1;
    return count;
  }
  return counter;
}

var counter = makeCounter();
print counter(); // Prints 1
print counter(); // Prints 2
```

1. When `makeCounter()` executes:
   - `count` is allocated on the stack
   - A closure is created for `counter()`
   - The closure captures `count` as an upvalue (pointing to stack)
   - The closure is returned, and `makeCounter()` exits
   - Before returning, the VM closes the upvalue for `count`

2. When `counter()` is called:
   - It accesses and modifies `count` through its upvalue
   - The value persists between calls because it's stored in the closed upvalue

Sources: [site/closures.html:34-45](), [site/closures.html:121-134]()

This implementation successfully balances performance (by keeping variables on the stack when possible) with the flexibility needed for true lexical closures.

---

# Page: Strings and Hash Tables

# Strings and Hash Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/hash-tables.md](book/hash-tables.md)
- [book/strings.md](book/strings.md)
- [site/hash-tables.html](site/hash-tables.html)
- [site/strings.html](site/strings.html)

</details>



This page documents the implementation of strings and hash tables in the clox virtual machine. These components are fundamental building blocks for the VM, enabling efficient storage and lookup of values. Strings provide a way to represent text data, while hash tables offer constant-time lookups for variable names, instance fields, and other key-value associations. 

## String Representation

In clox, strings are heap-allocated objects that need special handling compared to simpler value types like numbers and booleans. The VM represents strings through a two-level structure that combines the Value type with heap allocation.

```mermaid
classDiagram
    class Value {
        ValueType type
        union as {
            bool boolean
            double number
            Obj* obj
        }
    }
    
    class Obj {
        ObjType type
        Obj* next
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    Value --> Obj : if type == VAL_OBJ
    Obj <|-- ObjString : "struct inheritance"
```

Every string in clox is represented as an `ObjString`, which begins with an `Obj` header. This header contains a type tag that identifies it as a string object and a pointer to the next object in the VM's linked list of objects. Following the header, the `ObjString` contains:

- `length`: The number of bytes in the string
- `chars`: A pointer to the heap-allocated character array
- `hash`: A cached hash code of the string's contents

Sources: [object.h:288-293](), [value.h:149-152](), [object.h:232-235]()

### Memory Layout and Struct Inheritance

Clox uses a technique called "struct inheritance" to allow treating different object types uniformly. By placing the base `Obj` structure as the first field in each specialized object type, the VM can safely cast between the base and derived types.

```mermaid
graph TD
    subgraph "Memory Layout"
        A["ObjString Memory"]
        B["struct ObjString {"]
        C["    Obj obj;         // type tag"]
        D["    int length;      // string length"]
        E["    char* chars;     // character array"]
        F["    uint32_t hash;   // cached hash"]
        G["}"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

This layout ensures that a pointer to an `ObjString` can be safely cast to an `Obj*` pointer, and the VM can inspect the `type` field to determine what kind of object it is dealing with.

Sources: [object.h:233](), [object.c:535-539]()

### String Creation

The VM provides two primary functions for creating strings:

1. `copyString()`: Creates a string by copying characters from an existing array
2. `takeString()`: Creates a string by taking ownership of an already allocated character array

Both functions calculate a hash code for the string and ultimately call `allocateString()` which handles the actual allocation of the `ObjString`.

Sources: [object.c:452-457](), [object.c:737-739](), [object.c:498-503]()

### String Operations

The VM supports two main operations on strings:

1. **Equality**: Two strings are equal if they have the same length and character contents. After implementing string interning, the VM can optimize this to a simple pointer comparison.

2. **Concatenation**: The `+` operator on strings creates a new string by concatenating the characters of the operands.

```mermaid
flowchart LR
    A["String A"] --> C["allocate new array"]
    B["String B"] --> C
    C --> D["copy A's characters"]
    D --> E["copy B's characters"]
    E --> F["create new ObjString"]
    F --> G["return new string"]
```

The concatenation operation allocates a new character array large enough to hold both strings, copies the characters, and then creates a new `ObjString` to hold the result.

Sources: [value.c:612-618](), [vm.c:693-705]()

## Hash Tables

Hash tables in clox provide a way to efficiently associate string keys with values. They are used for variable lookups, instance fields, and string interning.

### Structure

The hash table implementation consists of two main structures:

1. `Table`: The main hash table structure containing:
   - `count`: Number of entries in the table
   - `capacity`: Size of the bucket array
   - `entries`: Pointer to the array of entries

2. `Entry`: Each bucket in the hash table, containing:
   - `key`: Pointer to an `ObjString` that serves as the key
   - `value`: The associated `Value`

```mermaid
classDiagram
    class Table {
        int count
        int capacity
        Entry* entries
    }
    
    class Entry {
        ObjString* key
        Value value
    }
    
    Table "1" --> "*" Entry : contains
    Entry --> ObjString : key references
```

Sources: [table.h:406-410](), [table.h:425-428]()

### Hash Function

The hash table uses the FNV-1a hash function to generate hash codes from string contents. This hash function is chosen for its simplicity and reasonable distribution properties.

```mermaid
flowchart TD
    A["Start with hash = 2166136261u"] --> B["For each character in string:"]
    B --> C["hash ^= character"]
    C --> D["hash *= 16777619"]
    D --> E{More characters?}
    E -->|Yes| B
    E -->|No| F["Return hash"]
```

The hash value is calculated once when the string is created and stored in the `ObjString` to avoid recalculating it for each hash table operation.

Sources: [object.c:583-590]()

### Operations and Collision Resolution

The hash table uses open addressing with linear probing to handle collisions. When a collision occurs, the table scans linearly from the preferred bucket until it finds an empty bucket or the desired key.

```mermaid
flowchart LR
    A["Calculate bucket index from hash"] --> B{"Bucket empty?"}
    B -->|Yes| C["Use this bucket"]
    B -->|No| D{"Same key?"}
    D -->|Yes| E["Update existing entry"]
    D -->|No| F["Move to next bucket"]
    F --> B
```

The main operations are:

1. **tableSet**: Adds or updates a key-value pair
2. **tableGet**: Retrieves a value by key
3. **tableDelete**: Removes a key-value pair
4. **findEntry**: Core function that locates the bucket for a given key

Sources: [table.c:624-632](), [table.c:708-732](), [table.c:686-699]()

### Dynamic Resizing

To maintain good performance, the hash table automatically resizes when its load factor (ratio of entries to buckets) exceeds 0.75. When resizing, the table allocates a new, larger array and rehashes all existing entries into it.

Sources: [table.c:650-653](), [table.c:668](), [table.c:757-777]()

### Deletion and Tombstones

When deleting an entry, the hash table uses a "tombstone" approach to avoid breaking probe sequences. Instead of completely removing the entry, it marks the bucket with a tombstone (null key with a non-null value) to indicate that the bucket is available for future insertions but should be skipped during lookups.

```mermaid
flowchart TD
    A["Original Table"] --> B["Delete Entry"]
    B --> C["Replace with Tombstone"]
    C --> D["During lookup, skip over tombstones"]
    C --> E["During insertion, can reuse tombstone buckets"]
```

Sources: [table.c:780-787](), [table.c:803-810]()

## String Interning

String interning is a technique for deduplicating strings. When interning is used, only one copy of each unique string is stored in memory, and all references to that string point to the same instance. This provides two key benefits:

1. Memory efficiency (no duplicate strings)
2. Fast equality comparisons (pointer equality instead of character-by-character comparison)

```mermaid
flowchart TD
    A["Create String"] --> B{"Already interned?"}
    B -->|Yes| C["Return existing string"]
    B -->|No| D["Allocate new string"]
    D --> E["Add to string table"]
    E --> F["Return new string"]
```

Clox implements string interning using a hash table stored in the VM. Whenever a new string is created, the VM first checks if an identical string already exists in this table. If so, it returns the existing string; otherwise, it creates a new string and adds it to the table.

Sources: [vm.c:966-967](), [object.c:986-989](), [object.c:994-997]()

### Implementation

The string interning system relies on two key components:

1. The VM's `strings` table that maps string content to `ObjString` instances
2. The `tableFindString()` function that checks if a string with given content already exists

```mermaid
classDiagram
    class VM {
        Table strings
        Obj* objects
    }
    
    class Table {
        int count
        int capacity
        Entry* entries
    }
    
    class ObjString {
        Obj obj
        int length
        char* chars
        uint32_t hash
    }
    
    VM "1" --> "1" Table : strings
    VM "1" --> "*" Obj : objects
    Table --> ObjString : stores
```

When comparing strings for equality through the string table, the system first checks if the length and hash match. If they do, it then performs a character-by-character comparison to verify equality.

Sources: [vm.c:966](), [table.c:1014-1035](), [object.c:986-997]()

## Memory Management

The VM keeps track of all allocated objects through a linked list. This linked list enables the VM to free all objects when shutting down and, later, supports the garbage collector in finding live objects.

```mermaid
flowchart LR
    VM["VM.objects"] --> A["ObjString A"]
    A --> B["ObjFunction B"]
    B --> C["ObjString C"]
    C --> D["..."]
```

Each time an object is allocated, it's added to the front of this list. When the VM shuts down, it walks the list and frees each object.

Sources: [object.c:564-565](), [vm.c:593-594]()

### Object Lifetime

Without a garbage collector, the VM doesn't free any objects during execution. Instead, it accumulates all objects in the linked list and frees them only when the program completes.

For strings, freeing involves two steps:
1. Freeing the character array
2. Freeing the `ObjString` itself

Sources: [vm.c:593-594](), [object.c:598-604]()

## Applications of Hash Tables and Strings

In the clox VM, the strings and hash tables are fundamental components used for:

1. String literals and string operations in Lox programs
2. Variable name lookups
3. Instance field access
4. Method lookups
5. Optimizing string equality through interning

The hash table implementation provides a foundation for later features like global variables, instance fields, and method tables.

Sources: [vm.c:966](), [table.c:624-632]()

## Summary

The strings and hash tables implementation in clox provides efficient text representation and key-value storage capabilities. Key features include:

1. Heap-allocated strings with cached hash codes
2. Open addressing hash tables with linear probing
3. String interning for memory efficiency and fast equality checks
4. Support for string operations like equality testing and concatenation

These components form essential building blocks for many other parts of the VM, including variable lookup, instance fields, and method dispatch.

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/classes-and-instances.md](book/classes-and-instances.md)
- [book/methods-and-initializers.md](book/methods-and-initializers.md)
- [book/optimization.md](book/optimization.md)
- [book/superclasses.md](book/superclasses.md)
- [note/todo.txt](note/todo.txt)
- [site/classes-and-instances.html](site/classes-and-instances.html)
- [site/methods-and-initializers.html](site/methods-and-initializers.html)
- [site/optimization.html](site/optimization.html)
- [site/superclasses.html](site/superclasses.html)

</details>



This document covers the performance optimization techniques implemented in the clox virtual machine. It focuses on the key strategies used to make Lox programs run faster without changing their semantics. The clox VM employs several optimization techniques, with the most significant being faster hash table probing, NaN boxing for value representation, and optimized method invocations.

## Performance Measurement

Before implementing optimizations, it's essential to properly measure performance to identify bottlenecks and validate improvements.

### Benchmarks

Benchmarks are specially crafted Lox programs designed to stress particular parts of the VM. A good benchmark for evaluating method calls and property access looks like this:

```lox
class Zoo {
  init() {
    this.aardvark = 1;
    this.baboon   = 1;
    this.cat      = 1;
    this.donkey   = 1;
    this.elephant = 1;
    this.fox      = 1;
  }
  ant()    { return this.aardvark; }
  banana() { return this.baboon; }
  tuna()   { return this.cat; }
  hay()    { return this.donkey; }
  grass()  { return this.elephant; }
  mouse()  { return this.fox; }
}

var zoo = Zoo();
var sum = 0;
while (sum < 100000000) {
  sum = sum + zoo.ant()
            + zoo.banana()
            + zoo.tuna()
            + zoo.hay()
            + zoo.grass()
            + zoo.mouse();
}
```

This benchmark measures the performance of property access and method calls, which are common operations in Lox programs. The benchmark ensures results are used by calculating a rolling sum, preventing compilers from optimizing away the operations.

### Profiling

Profiling tools track hardware resource usage as code executes. For the above benchmark, profiling revealed that 72% of execution time was spent in the `tableGet()` function, with most of that time consumed by a single line of code involving the modulo operation.

Sources: [book/optimization.md:115-157](), [site/optimization.html:104-220]()

## Faster Hash Table Probing

Hash tables are fundamental to many operations in dynamic languages like Lox, including:
- Method lookups
- Property access
- Global variable lookup
- String interning

### The Optimization

The original hash table lookup code used the modulo operation to calculate array indices:

```c
uint32_t index = key->hash % capacity;
```

And in the linear probing loop:

```c
index = (index + 1) % capacity;
```

Profiling showed that this modulo operation was extremely expensive, taking up to 70% of the total execution time. The optimization replaces modulo with bitwise AND:

```c
uint32_t index = key->hash & (capacity - 1);
```

And:

```c
index = (index + 1) & (capacity - 1);
```

This works because the hash table's capacity is always a power of two, so `capacity - 1` produces a bit mask with all bits set below the power of two.

#### How Bit Masking Works

```mermaid
graph TD
    subgraph "Modulo vs. Bitwise AND"
        A["Original hash: 229 (11100101 in binary)"]
        B["Capacity: 64 (1000000 in binary)"]
        C["Capacity - 1: 63 (111111 in binary)"]
        
        A --> D["229 % 64 = 37"]
        A --> E["229 & 63 = 37"]
        
        F["Modulo: Expensive CPU operation"]
        G["Bitwise AND: Fast single-cycle operation"]
        
        D --> F
        E --> G
    end
```

The bit masking approach is significantly faster than modulo because bitwise operations are much more efficient at the CPU level.

### Implementation

This optimization was applied to the `findEntry()` and `tableFindString()` functions:

In `findEntry()`:
```c
// Original
uint32_t index = key->hash % capacity;
// Optimized
uint32_t index = key->hash & (capacity - 1);
```

And for the linear probing:
```c
// Original
index = (index + 1) % capacity;
// Optimized
index = (index + 1) & (capacity - 1);
```

### Performance Impact

This small change doubled performance on the benchmark, increasing from 3,192 to 6,249 batches processed in the same time period. The time spent in `tableGet()` dropped from 72% to 35% of total execution time.

Sources: [site/optimization.html:221-429](), [book/optimization.md:158-428]()

## NaN Boxing

NaN boxing is a technique for compressing the representation of values to improve memory efficiency and cache performance.

### The Problem

In the original implementation, the `Value` type was a 16-byte struct:
- A type tag enum (plus padding)
- A union for the payload (8 bytes for a double or object pointer)

```mermaid
graph TD
    subgraph "Original Value Representation (16 bytes)"
        TypeTag["Type Tag (1 byte)"]
        Padding["Padding (7 bytes)"]
        Union["Union Payload (8 bytes)\nDouble or Object Pointer"]
        
        TypeTag --> Padding --> Union
    end
```

This representation had several downsides:
- Memory usage was larger than necessary
- Fewer values fit in a cache line, causing more cache misses
- Accessing a value required checking a separate type tag

### IEEE 754 Double Representation

NaN boxing takes advantage of IEEE 754 double-precision floating-point number representation:

```mermaid
graph LR
    subgraph "IEEE 754 Double (64 bits)"
        Sign["Sign\n(1 bit)"]
        Exponent["Exponent\n(11 bits)"]
        Mantissa["Mantissa/Fraction\n(52 bits)"]
        
        Sign --> Exponent --> Mantissa
    end
```

When all 11 exponent bits are set to 1, the value represents NaN (Not a Number). IEEE 754 defines multiple bit patterns for NaN, leaving many possible bit patterns that can be repurposed to encode other types of values.

### NaN Boxing Implementation

```mermaid
graph TD
    subgraph "NaN Boxing Scheme"
        A["64-bit value"]
        
        A -->|"Sign bit = 0"| B["IEEE 754 Double\n(Number)"]
        A -->|"Sign bit = 1"| C["NaN pattern"]
        
        C --> D["Specific patterns\nfor nil/true/false"]
        C --> E["Object pointers\n(lower 48 bits)"]
    end
```

The implementation uses the sign bit to differentiate between numbers and other types:
- If the sign bit is 0, it's a regular double
- If the sign bit is 1, it's a NaN-boxed value encoding:
  - `nil`, `true`, or `false` (using specific bit patterns)
  - Object pointers (using the lower 48 bits)

This works because most architectures don't use the full 64 bits for pointers - typically only 48 bits are needed.

### Benefits

NaN boxing reduces the `Value` type from 16 bytes to 8 bytes, improving:
- Memory usage
- Cache efficiency
- Value access performance (no separate type tag access)

### Implementation Details

The implementation includes:
- A new `Value` definition as a 64-bit integer
- Macros for creating values of each type
- Macros for extracting types and values
- A new approach to value comparison

Sources: [site/optimization.html:430-1053](), [book/optimization.md:429-1050]()

## Optimized Method Invocations

While covered in the "Methods and Initializers" chapter rather than the "Optimization" chapter, method invocation optimization is a significant performance improvement.

### The Problem

The normal method call process involves two steps:
1. Access the method on the instance (creates a bound method object)
2. Call the bound method

For a simple method call like `instance.method(arg)`, this creates a temporary bound method object that's immediately discarded.

```mermaid
flowchart TD
    subgraph "Standard Method Call"
        A["OP_GET_PROPERTY\n(load method)"]
        B["Create bound method\nobject on heap"]
        C["OP_CALL\n(invoke method)"]
        D["Discard bound method"]
        
        A --> B --> C --> D
    end
```

### The Optimization

The `OP_INVOKE` instruction combines property lookup and method call:

```mermaid
flowchart TD
    subgraph "Optimized Method Call"
        E["OP_INVOKE\n(find and call method\nin one instruction)"]
    end
```

This optimization:
- Avoids creating temporary bound method objects
- Reduces memory allocations
- Decreases garbage collection pressure
- Improves method call performance by over 7x

### Implementation

The compiler identifies method calls during parsing. When it sees a property access followed immediately by a function call, it emits an `OP_INVOKE` instruction instead of separate property access and call instructions.

The VM's implementation of `OP_INVOKE` loads the method directly from the class's method table and calls it without creating an intermediate bound method object.

Sources: [site/methods-and-initializers.html:104-522](), [book/methods-and-initializers.md:10-22](), [book/methods-and-initializers.md:576-606]()

## Other Optimization Opportunities

The clox implementation includes other potential optimization areas that weren't fully implemented but are worth mentioning:

1. **Constant folding** - Evaluating constant expressions at compile time
2. **Inline caching** - Remembering the location of properties to avoid repeated lookups
3. **Computed gotos** - Using computed gotos instead of a switch statement in the interpreter loop
4. **Just-In-Time compilation** - Compiling hot code paths to native machine code

These optimizations would further improve performance but weren't necessary to meet the performance goals of the clox implementation.

## Performance Comparison

The combination of these optimizations significantly improves clox's performance compared to the jlox implementation:

```mermaid
flowchart TD
    subgraph "Language Implementation Performance"
        A["jlox (Java-based AST walker)"]
        B["clox without optimizations"]
        C["clox with optimizations"]
        
        A -->|"10-15x faster"| B
        B -->|"2-10x faster"| C
    end
```

The optimized clox implementation is approximately 20-150x faster than the original jlox implementation, depending on the specific benchmark.

Sources: [site/optimization.html:1-103](), [site/optimization.html:474-487](), [book/optimization.md:1-114]()

## Conclusion

The optimization techniques implemented in clox demonstrate the importance of:
1. **Measuring before optimizing** - Using benchmarks and profiling to identify bottlenecks
2. **Understanding the runtime costs** - Optimizing where the VM spends most of its time
3. **Using hardware-aware techniques** - Leveraging knowledge of how CPUs and memory systems work

These optimization principles are applicable to any virtual machine or language implementation project.

---

# Page: Book and Documentation

# Book and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [asset/sass/chapter.scss](asset/sass/chapter.scss)
- [asset/sass/print.scss](asset/sass/print.scss)
- [asset/sass/shared.scss](asset/sass/shared.scss)
- [asset/style.scss](asset/style.scss)
- [site/index.css](site/index.css)
- [site/index.css.map](site/index.css.map)
- [site/style.css](site/style.css)
- [site/style.css.map](site/style.css.map)
- [tool/bin/build.dart](tool/bin/build.dart)
- [tool/bin/test.dart](tool/bin/test.dart)
- [tool/lib/src/book.dart](tool/lib/src/book.dart)
- [tool/lib/src/location.dart](tool/lib/src/location.dart)
- [tool/lib/src/mustache.dart](tool/lib/src/mustache.dart)
- [tool/lib/src/page.dart](tool/lib/src/page.dart)
- [tool/lib/src/page_parser.dart](tool/lib/src/page_parser.dart)
- [tool/lib/src/snippet.dart](tool/lib/src/snippet.dart)
- [tool/lib/src/source_file_parser.dart](tool/lib/src/source_file_parser.dart)
- [tool/lib/src/term.dart](tool/lib/src/term.dart)
- [tool/lib/src/text.dart](tool/lib/src/text.dart)
- [tool/pubspec.lock](tool/pubspec.lock)
- [tool/pubspec.yaml](tool/pubspec.yaml)

</details>



This document describes the book building system and documentation infrastructure of the Crafting Interpreters repository. It explains how the Markdown content, source code snippets, templates, and styles come together to produce the book's website at [craftinginterpreters.com](https://craftinginterpreters.com).

## Overview

The Crafting Interpreters book is built using a custom static site generator written in Dart. The system combines Markdown files containing the prose with code snippets extracted directly from the working Java and C interpreter implementations. This ensures the code shown in the book is actually functional and up-to-date.

```mermaid
graph TD
    subgraph "Content Sources"
        MD["Markdown Files"]
        JAVA["Java Source Code"]
        C["C Source Code"]
        SASS["SASS Stylesheets"]
        MUSTACHE["Mustache Templates"]
    end
    
    subgraph "Build System"
        BUILD["Build Script"]
        BOOK["Book Model"]
        PAGES["Page Processing"]
        SNIPPETS["Code Extraction"]
        TEMPLATES["Template Rendering"]
        STYLING["CSS Generation"]
    end
    
    subgraph "Output"
        SITE["Static Website"]
    end
    
    MD --> BOOK
    JAVA --> SNIPPETS
    C --> SNIPPETS
    SNIPPETS --> PAGES
    BOOK --> PAGES
    SASS --> STYLING
    MUSTACHE --> TEMPLATES
    
    PAGES --> TEMPLATES
    STYLING --> SITE
    TEMPLATES --> SITE
```

Sources: [tool/bin/build.dart:33-71](), [README.md:77-97]()

## Book Structure

The book is organized into parts and chapters, defined in the `_tableOfContents` structure within the Book class. The book's content is structured as follows:

- Frontmatter
  - Dedication
  - Acknowledgements
  - Table of Contents
- Welcome
  - Introduction
  - A Map of the Territory
  - The Lox Language
- A Tree-Walk Interpreter (Part I)
  - Scanning
  - Representing Code
  - ... (more chapters)
- A Bytecode Virtual Machine (Part II)
  - Chunks of Bytecode
  - A Virtual Machine
  - ... (more chapters)
- Backmatter
  - Appendix I
  - Appendix II

Each chapter is represented as a Page object, containing metadata such as its title, number, part, and content. The book's structure is loaded during initialization of the Book class.

```mermaid
classDiagram
    class Book {
        List~Page~ parts
        List~Page~ frontmatter
        List~Page~ pages
        Map~CodeTag, Snippet~ snippets
        findChapter(String)
        findNumber(String)
        adjacentPage(Page, int)
        findSnippet(CodeTag)
    }
    
    class Page {
        String title
        String numberString
        int ordinal
        List~Page~ chapters
        Page part
        String fileName
        String markdownPath
        String htmlPath
        List~String~ lines
        Map~String, Header~ headers
        Iterable~CodeTag~ codeTags
        findCodeTag(String)
    }
    
    class Snippet {
        SourceFile file
        CodeTag tag
        List~String~ added
        List~String~ removed
        List~String~ contextBefore
        List~String~ contextAfter
        calculateContext()
    }
    
    Book "1" --> "*" Page: contains
    Book "1" --> "*" Snippet: contains
    Page "1" --> "*" CodeTag: references
    Snippet --> "1" CodeTag: identified by
```

Sources: [tool/lib/src/book.dart:11-58](), [tool/lib/src/page.dart:1-46]()

## Documentation Build System

The build process is orchestrated by the `build.dart` script, which coordinates the transformation of Markdown content and source code into a complete website.

### Build Process Flow

```mermaid
sequenceDiagram
    participant BuildScript as "build.dart"
    participant BookClass as "Book class"
    participant PageProcessor as "Page processor"
    participant SnippetExtractor as "Snippet extractor"
    participant Markdown as "Markdown renderer"
    participant Mustache as "Mustache renderer"
    participant SassCompiler as "Sass compiler"
    
    BuildScript->>BookClass: Initialize book structure
    BookClass->>SnippetExtractor: Parse source files for snippets
    SnippetExtractor-->>BookClass: Return code snippets
    
    BuildScript->>SassCompiler: Build SASS files
    SassCompiler-->>BuildScript: Generate CSS
    
    BuildScript->>BookClass: Get pages
    
    loop For each page
        BuildScript->>PageProcessor: Process page
        PageProcessor->>BookClass: Get snippets for page
        PageProcessor->>Markdown: Render Markdown with snippets
        Markdown-->>PageProcessor: Return HTML body
        PageProcessor->>Mustache: Apply template
        Mustache-->>PageProcessor: Return complete HTML
        PageProcessor-->>BuildScript: Return rendered page
        BuildScript->>BuildScript: Write HTML file
    end
    
    opt Development mode
        BuildScript->>BuildScript: Start HTTP server
    end
```

Sources: [tool/bin/build.dart:33-71](), [tool/bin/build.dart:73-135](), [tool/bin/build.dart:157-186]()

### Main Components

1. **Book Class**: Represents the book's structure and content organization
2. **Page Class**: Represents individual chapters or parts
3. **Snippet Class**: Manages code snippets extracted from source files
4. **Mustache**: Handles template rendering
5. **SASS Compiler**: Processes stylesheets
6. **Development Server**: Serves content during development

Sources: [tool/lib/src/book.dart:60-188](), [tool/lib/src/page.dart:10-97](), [tool/lib/src/snippet.dart:7-156](), [tool/lib/src/mustache.dart:12-132]()

## Code Snippet Integration

A key feature of the build system is its ability to extract code snippets from the source files and integrate them into the book. This ensures that the code examples shown in the book are correct and functional.

### Snippet Extraction Process

```mermaid
graph TD
    subgraph "Source Code Files"
        SRC["Java/C Source Files"]
        MARKER1["//> tag-name"]
        CODE["Source Code"]
        MARKER2["//< tag-name"]
    end
    
    subgraph "Markdown Content"
        MD["Markdown File"]
        TAG["^code tag-name (options)"]
    end
    
    subgraph "Processing"
        PARSER["SourceFileParser"]
        EXTRACT["Extract code between markers"]
        MAP["Map tags to snippets"]
        REPLACE["Replace tags with code"]
    end
    
    SRC --> PARSER
    MARKER1 --> PARSER
    MARKER2 --> PARSER
    PARSER --> EXTRACT
    EXTRACT --> MAP
    
    MD --> REPLACE
    TAG --> REPLACE
    MAP --> REPLACE
    
    REPLACE --> HTML["HTML with code snippets"]
```

Sources: [tool/lib/src/source_file_parser.dart:8-31](), [tool/lib/src/snippet.dart:7-96](), [tool/lib/src/page_parser.dart:7-11]()

### Snippet Configuration

Code snippets can be configured with various options:
- `before` and `after`: Show context lines before/after the snippet
- `no location`: Hide source file location information
- Specify specific source lines to display

In Markdown files, snippets are included using the syntax:

```
^code tag-name (options)
```

In source files, snippets are marked with special comments:

```
//> tag-name
code here
//< tag-name
```

Sources: [tool/lib/src/page_parser.dart:76-106](), [tool/lib/src/snippet.dart:96-155]()

## Website Generation

### Page Rendering Process

The build system converts Markdown content and code snippets into HTML pages using the following process:

1. Parse Markdown files to extract content, headers, and code tags
2. Process code tags by replacing them with the corresponding snippets
3. Render Markdown to HTML
4. Apply Mustache templates to create the complete page
5. Write the output HTML file

Each page is rendered with navigation links to previous/next chapters and the table of contents.

```mermaid
graph TD
    subgraph "Input"
        MD["Markdown File"]
        SNIPPETS["Code Snippets"]
        TEMPLATE["Mustache Template"]
    end
    
    subgraph "Processing"
        PARSE["Parse Markdown"]
        EXTRACT["Extract Headers & Tags"]
        PROCESS["Process Code Tags"]
        RENDER_MD["Render Markdown to HTML"]
        APPLY["Apply Template"]
    end
    
    subgraph "Output"
        HTML["HTML Page"]
        TOC["Table of Contents"]
        NAV["Navigation Links"]
    end
    
    MD --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> PROCESS
    SNIPPETS --> PROCESS
    PROCESS --> RENDER_MD
    RENDER_MD --> APPLY
    TEMPLATE --> APPLY
    
    APPLY --> HTML
    APPLY --> TOC
    APPLY --> NAV
```

Sources: [tool/bin/build.dart:73-135](), [tool/lib/src/mustache.dart:21-85]()

### Styling and Layout

The website's styling is implemented using SASS, which is compiled to CSS during the build process. The style system includes:

1. Responsive layouts with breakpoints for different screen sizes
2. Typography using custom fonts
3. Code syntax highlighting
4. Special styling for challenges and design notes

The SASS files are organized into modules:
- `shared.scss`: Common variables and styles
- `chapter.scss`: Chapter-specific layouts
- `contents.scss`: Table of contents styling
- `sign-up.scss`: Email signup form
- `print.scss`: Print-specific styles

Sources: [asset/style.scss:1-6](), [site/style.css:1-47](), [asset/sass/chapter.scss:1-240](), [asset/sass/shared.scss:1-100]()

## Development Workflow

The build system includes a development server that allows for incremental building and testing changes locally.

### Local Development Server

```mermaid
sequenceDiagram
    participant Developer
    participant Server as "Development Server"
    participant Builder as "Build System"
    participant Browser
    
    Developer->>Server: Start server ("make serve")
    activate Server
    
    Browser->>Server: Request page
    Server->>Builder: Check if file needs rebuilding
    
    alt File needs rebuilding
        Builder->>Builder: Rebuild page
    end
    
    Builder-->>Server: Return page
    Server-->>Browser: Serve page
    
    Developer->>Developer: Edit Markdown or source
    Browser->>Server: Request page again
    Server->>Builder: Check if file needs rebuilding
    Builder->>Builder: Rebuild page
    Builder-->>Server: Return updated page
    Server-->>Browser: Serve updated page
    
    Developer->>Server: Stop server
    deactivate Server
```

Sources: [tool/bin/build.dart:157-186](), [README.md:98-110]()

### Building the Book

To build the book locally:

1. Install Dart and other prerequisites
2. Run `make get` to download dependencies
3. Use the following commands:
   - `make book`: Build the entire book at once
   - `make serve`: Start the development server
   - `make`: Build both the book and compilers

The build system is smart about rebuilding only what's necessary, checking modification times to avoid redundant work.

Sources: [README.md:36-55](), [README.md:59-74](), [tool/bin/build.dart:187-211]()

## Testing Framework

The repository also includes a comprehensive test framework for validating the Lox implementations. The test system runs Lox programs against both implementations to ensure they behave correctly.

For more details on the testing framework, see [Testing Framework](#5.3).

Sources: [tool/bin/test.dart:10-429]()

## Tools and Dependencies

The build system relies on several Dart packages:

| Package | Purpose |
|---------|---------|
| `args` | Command-line argument parsing |
| `glob` | File pattern matching |
| `markdown` | Markdown processing |
| `mustache_template` | Template rendering |
| `path` | File path manipulation |
| `sass` | SASS compilation |
| `shelf` | HTTP server for development |

Sources: [tool/pubspec.yaml:5-17](), [tool/pubspec.lock:1-286]()

## Conclusion

The book and documentation system of Crafting Interpreters represents a sophisticated approach to technical authoring, where code and prose are tightly integrated. The build system ensures that code examples are always in sync with the actual implementations, providing readers with accurate and working code samples. This tight integration of code and documentation exemplifies the project's goal of creating a comprehensive and educational guide to interpreter implementation.

---

# Page: Book Build System

# Book Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [note/BISAC.txt](note/BISAC.txt)
- [note/blurb.txt](note/blurb.txt)
- [tool/bin/build.dart](tool/bin/build.dart)
- [tool/bin/build_xml.dart](tool/bin/build_xml.dart)
- [tool/lib/src/book.dart](tool/lib/src/book.dart)
- [tool/lib/src/format.dart](tool/lib/src/format.dart)
- [tool/lib/src/location.dart](tool/lib/src/location.dart)
- [tool/lib/src/markdown/block_syntax.dart](tool/lib/src/markdown/block_syntax.dart)
- [tool/lib/src/markdown/code_syntax.dart](tool/lib/src/markdown/code_syntax.dart)
- [tool/lib/src/markdown/html_renderer.dart](tool/lib/src/markdown/html_renderer.dart)
- [tool/lib/src/markdown/inline_syntax.dart](tool/lib/src/markdown/inline_syntax.dart)
- [tool/lib/src/markdown/markdown.dart](tool/lib/src/markdown/markdown.dart)
- [tool/lib/src/markdown/xml_renderer.dart](tool/lib/src/markdown/xml_renderer.dart)
- [tool/lib/src/page.dart](tool/lib/src/page.dart)
- [tool/lib/src/snippet.dart](tool/lib/src/snippet.dart)
- [tool/lib/src/source_file_parser.dart](tool/lib/src/source_file_parser.dart)
- [tool/lib/src/syntax/highlighter.dart](tool/lib/src/syntax/highlighter.dart)
- [tool/lib/src/text.dart](tool/lib/src/text.dart)

</details>



This document explains the build system used to generate the "Crafting Interpreters" book from source files. It covers how the book content is processed from Markdown source files to generate both HTML for the website and XML for importing into InDesign for the print version. For information about the website structure itself, see [Website Structure](#5.2).

## System Overview

The book build system takes Markdown source files, code snippets from the Java and C implementations, and converts them into formatted HTML pages for the website and XML for the print version. This process includes syntax highlighting, cross-referencing, and special handling for code snippets that are automatically extracted from the source code.

### Book Build System Architecture

```mermaid
flowchart TD
    subgraph "Input"
        MD["Markdown Files\n(book/*.md)"]
        SC["Source Code\n(java/*.java, c/*.{c,h})"]
        SASS["SASS Files\n(asset/*.scss)"]
    end

    subgraph "Build Tools"
        CSS["SASS Compiler"]
        BLD["Book Builder\n(tool/bin/build.dart)"]
        XML["XML Generator\n(tool/bin/build_xml.dart)"]
        SNP["Snippet Extractor"]
        MK["Makefile"]
    end

    subgraph "Output"
        HTML["HTML Files\n(site/*.html)"]
        CSSOUT["CSS Files\n(site/*.css)"]
        XMLOUT["XML Files\n(build/xml/*.xml)"]
    end

    MD --> BLD
    SC --> SNP
    SNP --> BLD
    SASS --> CSS
    CSS --> CSSOUT
    BLD --> HTML
    MD --> XML
    SC --> XML
    XML --> XMLOUT
    MK --> BLD
    MK --> XML
    MK --> CSS
```

Sources: [Makefile:1-212](), [tool/bin/build.dart:1-211](), [tool/bin/build_xml.dart:1-44]()

### Build Process Flow

```mermaid
sequenceDiagram
    participant Make as "Makefile"
    participant Builder as "build.dart"
    participant Book as "Book Class"
    participant Page as "Page Class"
    participant Markdown as "Markdown Processor"
    participant Highlighter as "Syntax Highlighter"
    participant Output as "HTML/XML Output"

    Make->>Builder: "make book"
    Builder->>Book: instantiate Book()
    Book->>+Book: load chapters & pages
    Book->>-Book: parse source files for snippets
    Builder->>+Page: for each page in book
    Page->>Page: load Markdown content
    Page->>Markdown: render markdown
    Markdown->>Highlighter: process code blocks
    Highlighter->>Markdown: return highlighted code
    Markdown->>Page: return HTML/XML
    Page->>-Builder: return formatted content
    Builder->>Output: write output files
```

Sources: [tool/bin/build.dart:33-71](), [tool/lib/src/book.dart:60-187]()

## Book Structure and Content

The book is organized into parts and chapters, with a predefined structure that's maintained in the source code.

### Book Organization

```mermaid
classDiagram
    class Book {
        List~Page~ parts
        List~Page~ frontmatter
        List~Page~ pages
        Map~CodeTag, Snippet~ _snippets
        +findChapter(title)
        +findSnippet(tag)
        +lastSnippet(page)
    }
    
    class Page {
        String title
        String numberString
        int ordinal
        List~Page~ chapters
        Page part
        String fileName
        List~String~ lines
        Map~String, Header~ headers
        Iterable~CodeTag~ codeTags
        +findCodeTag(name)
    }
    
    class Snippet {
        SourceFile file
        CodeTag tag
        List~String~ added
        List~String~ removed
        List~String~ contextBefore
        List~String~ contextAfter
        String addedComma
        +calculateContext()
    }
    
    class CodeTag {
        Page chapter
        String name
        int index
        int beforeCount
        int afterCount
        bool showLocation
    }
    
    Book "1" o--> "*" Page : contains
    Book "1" o--> "*" Snippet : manages
    Page "1" o--> "*" CodeTag : has
    Snippet --> CodeTag : references
```

Sources: [tool/lib/src/book.dart:60-187](), [tool/lib/src/page.dart:1-141](), [tool/lib/src/snippet.dart:1-156]()

### Table of Contents Structure

The book structure is defined in `tool/lib/src/book.dart` with the following organization:

| Part | Chapters |
|------|----------|
| (Frontmatter) | Crafting Interpreters, Dedication, Acknowledgements, Table of Contents |
| Welcome | Introduction, A Map of the Territory, The Lox Language |
| A Tree-Walk Interpreter | Scanning, Representing Code, Parsing Expressions, Evaluating Expressions, Statements and State, Control Flow, Functions, Resolving and Binding, Classes, Inheritance |
| A Bytecode Virtual Machine | Chunks of Bytecode, A Virtual Machine, Scanning on Demand, Compiling Expressions, Types of Values, Strings, Hash Tables, Global Variables, Local Variables, Jumping Back and Forth, Calls and Functions, Closures, Garbage Collection, Classes and Instances, Methods and Initializers, Superclasses, Optimization |
| (Backmatter) | Appendix I, Appendix II |

Sources: [tool/lib/src/book.dart:11-58]()

## Markdown Processing System

The book build system uses a custom Markdown processor that extends the standard Markdown syntax with book-specific features.

### Markdown Processing Flow

```mermaid
flowchart LR
    subgraph "Input"
        MD["Markdown Content"]
    end

    subgraph "Processors"
        BP["BlockParser"]
        CP["CodeTagBlockSyntax"]
        HS["HighlightedCodeBlockSyntax"]
        BHS["BookHeaderSyntax"]
        IS["InlineSyntax Extensions"]
    end

    subgraph "Renderers"
        HR["HtmlRenderer"]
        XR["XmlRenderer"]
    end

    subgraph "Output"
        HTML["HTML Content"]
        XML["XML Content"]
    end

    MD --> BP
    BP --> CP & HS & BHS & IS
    CP & HS & BHS & IS --> HR
    CP & HS & BHS & IS --> XR
    HR --> HTML
    XR --> XML
```

Sources: [tool/lib/src/markdown/markdown.dart:1-34](), [tool/lib/src/markdown/code_syntax.dart:1-285](), [tool/lib/src/markdown/block_syntax.dart:1-47](), [tool/lib/src/markdown/inline_syntax.dart:1-128]()

### Custom Markdown Extensions

The build system includes several custom Markdown extensions:

1. **BookHeaderSyntax**: Handles headers with section numbers and anchor links
2. **CodeTagBlockSyntax**: Processes `^code` tags that insert code snippets
3. **HighlightedCodeBlockSyntax**: Handles code blocks with syntax highlighting
4. **Custom Inline Syntax**:
   - EllipseSyntax: Properly formats ellipses
   - ApostropheSyntax: Converts straight apostrophes to curly ones
   - SmartQuoteSyntax: Converts straight quotes to curly ones
   - EmDashSyntax: Formats em dashes correctly

Sources: [tool/lib/src/markdown/markdown.dart:13-25](), [tool/lib/src/markdown/block_syntax.dart:1-47](), [tool/lib/src/markdown/inline_syntax.dart:1-128]()

## Code Snippet System

One of the key features of the book build system is its ability to extract code snippets directly from the Java and C source files and include them in the book with proper context.

### Code Snippet Extraction Process

```mermaid
flowchart TD
    subgraph "Source Code Files"
        JV["Java Source Files"]
        C["C Source Files"]
    end

    subgraph "Processing"
        SFP["SourceFileParser"]
        LOC["Location Tracking"]
        TAG["Code Tagging System"]
        SNP["Snippet Construction"]
    end

    subgraph "Book Integration"
        CT["CodeTagBlockSyntax"]
        MD["Markdown Processing"]
        SH["Syntax Highlighting"]
    end

    JV & C --> SFP
    SFP --> LOC
    SFP --> TAG
    TAG & LOC --> SNP
    SNP --> CT
    CT --> MD
    MD --> SH
```

Sources: [tool/lib/src/source_file_parser.dart:1-330](), [tool/lib/src/snippet.dart:1-156](), [tool/lib/src/markdown/code_syntax.dart:105-190]()

### Code Tagging System

Code snippets in source files are marked with special comment tags that the build system uses to extract the relevant code:

- `//> tag-name` - Start of a snippet with the given tag
- `//< tag-name` - End of a snippet
- `//> Chapter Name tag-name` - Start a snippet for a specific chapter
- `//< Chapter Name tag-name` - End a snippet for a specific chapter
- `/* Chapter Name tag-name < Chapter Name tag-name */` - Block start/end

When the build system processes the source code files, it extracts these snippets and associates them with the corresponding tags in the book's Markdown files.

Sources: [tool/lib/src/source_file_parser.dart:8-14](), [tool/lib/src/source_file_parser.dart:241-287]()

## Output Generation

The build system generates two main types of output: HTML for the website and XML for InDesign to produce the print version.

### HTML Generation Process

```mermaid
flowchart LR
    subgraph "Inputs"
        MD["Markdown Files"]
        SC["Source Code Snippets"]
        SASS["SASS Stylesheets"]
    end

    subgraph "Processing"
        MDP["Markdown Processor"]
        SH["Syntax Highlighter"]
        CSSC["SASS Compiler"]
        TMPL["Mustache Templates"]
    end

    subgraph "Outputs"
        HTML["HTML Files"]
        CSS["CSS Files"]
    end

    MD --> MDP
    SC --> SH
    SH --> MDP
    MDP --> TMPL
    TMPL --> HTML
    SASS --> CSSC
    CSSC --> CSS
```

Sources: [tool/bin/build.dart:41-135](), [tool/bin/build.dart:138-155]()

### XML Generation for Print

```mermaid
flowchart LR
    subgraph "Inputs"
        MD["Markdown Files"]
        SC["Source Code Snippets"]
    end

    subgraph "Processing"
        MDP["Markdown Processor"]
        SH["Syntax Highlighter"]
        XR["XmlRenderer"]
    end

    subgraph "Outputs"
        XML["XML Files"]
        TAGS["All-Tags.xml"]
    end

    MD --> MDP
    SC --> SH
    SH --> MDP
    MDP --> XR
    XR --> XML
    XR --> TAGS
```

Sources: [tool/bin/build_xml.dart:15-33](), [tool/lib/src/markdown/xml_renderer.dart:1-542]()

## Build Commands and Usage

The book build system is controlled through Makefile targets that provide a convenient interface for building the book and running a development server.

### Key Build Commands

| Command | Purpose |
|---------|---------|
| `make book` | Build the book website |
| `make serve` | Run a local development server with auto-rebuild |
| `make xml` | Generate XML for importing into InDesign |
| `make clean` | Remove all build outputs |

Sources: [Makefile:6-24](), [Makefile:202-205]()

### Development Server

The build system includes a development server that automatically rebuilds pages when they are requested, making it easy to see changes in real-time:

```mermaid
sequenceDiagram
    participant User
    participant Server as "Development Server"
    participant Builder as "Builder"
    participant FileSystem as "File System"
    
    User->>Server: Request page.html
    Server->>FileSystem: Check file modification times
    FileSystem->>Server: Return timestamps
    Server->>Builder: Build page if needed
    Builder->>FileSystem: Write updated HTML
    FileSystem->>Server: Read HTML file
    Server->>User: Return HTML
```

Sources: [tool/bin/build.dart:157-186](), [Makefile:22-23]()

## Syntax Highlighting System

The book build system includes a custom syntax highlighter that processes code blocks and source code snippets.

### Syntax Highlighting Process

```mermaid
flowchart LR
    subgraph "Inputs"
        CB["Code Block"]
        CF["Code Fragment"]
    end

    subgraph "Processing"
        HL["Highlighter"]
        SC["Scanner"]
        TK["Token Rules"]
    end

    subgraph "Outputs"
        HTML["HTML with Spans"]
        XML["XML with Tags"]
    end

    CB & CF --> HL
    HL --> SC
    SC --> TK
    TK --> HL
    HL --> HTML
    HL --> XML
```

Sources: [tool/lib/src/syntax/highlighter.dart:15-151](), [tool/lib/src/markdown/code_syntax.dart:12-103]()

## Summary

The Book Build System for Crafting Interpreters provides a sophisticated toolchain for generating both HTML and print-ready XML from Markdown source files and code snippets extracted from the actual Java and C implementations. The system includes custom Markdown extensions, syntax highlighting, a development server, and special handling for code snippets to ensure they match the actual implementation code. This ensures that the book's content stays synchronized with the code, reducing the risk of discrepancies between the text and the implementations.

---

# Page: Website Structure

# Website Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asset/index.scss](asset/index.scss)
- [asset/mustache/index.html](asset/mustache/index.html)
- [asset/mustache/page.html](asset/mustache/page.html)
- [asset/sass/chapter.scss](asset/sass/chapter.scss)
- [asset/sass/print.scss](asset/sass/print.scss)
- [asset/sass/shared.scss](asset/sass/shared.scss)
- [asset/style.scss](asset/style.scss)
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
- [site/image/format-ebook.jpg](site/image/format-ebook.jpg)
- [site/image/format-pdf.jpg](site/image/format-pdf.jpg)
- [site/image/format-print.jpg](site/image/format-print.jpg)
- [site/image/format-web.jpg](site/image/format-web.jpg)
- [site/image/header-small.png](site/image/header-small.png)
- [site/index.css](site/index.css)
- [site/index.css.map](site/index.css.map)
- [site/index.html](site/index.html)
- [site/style.css](site/style.css)
- [site/style.css.map](site/style.css.map)

</details>



This page documents the structure and organization of the Crafting Interpreters website, which presents the book content in HTML format. It covers the CSS architecture, page templates, and responsive design elements that power the site. For information on how the book content is built from source files, see [Book Build System](#5.1).

## Overview

The Crafting Interpreters website displays the full book content in a responsive web format, optimized for various devices. The site is built using static HTML with Mustache templating, organized CSS files (compiled from SCSS), and careful responsive breakpoints to ensure readability across screen sizes.

```mermaid
flowchart TB
    subgraph "Website Structure"
        Templates["Mustache Templates"] --> Build
        SCSS["SCSS Source Files"] --> Build
        Content["Markdown Content Files"] --> Build
        Build["Build Process"] --> Site["Static Site"]
        Site --> Pages["HTML Pages"]
        Site --> Styles["CSS Styles"]
        Site --> Assets["Images & Fonts"]
    end
```

Sources: [asset/mustache/page.html](), [site/style.css](), [asset/style.scss]()

## Page Types and Templates

The site consists of several distinct page types, each using specific templates and styling:

1. **Landing Page** - The main entry point (`index.html`)
2. **Table of Contents** - Lists all chapters and sections (`contents.html`)
3. **Chapter Pages** - Individual book chapters with rich content formatting
4. **Appendix Pages** - Supporting reference materials

```mermaid
classDiagram
    class "BasePage" {
        header
        footer
        navigation
    }
    
    class "IndexPage" {
        book format options
        author information
        signup form
    }
    
    class "ContentsPage" {
        chapterList
        partDividers
    }
    
    class "ChapterPage" {
        chapterNumber
        chapterTitle
        contentBody
        codeBlocks
        asides
        challenges
        designNotes
    }
    
    BasePage <|-- IndexPage
    BasePage <|-- ContentsPage
    BasePage <|-- ChapterPage
```

Sources: [site/index.html](), [site/contents.html](), [asset/mustache/page.html]()

## CSS Architecture

The site's styling is organized through a modular SCSS architecture that compiles to CSS. The organization follows component-based patterns with responsive breakpoints.

### SCSS Organization

```mermaid
flowchart LR
    subgraph "SCSS Files"
        StyleScss["style.scss"] --> SharedScss["shared.scss"]
        StyleScss --> ChapterScss["chapter.scss"]
        StyleScss --> ContentsScss["contents.scss"]
        StyleScss --> SignUpScss["sign-up.scss"]
        StyleScss --> PrintScss["print.scss"]
        
        IndexScss["index.scss"] --> SharedScss
        IndexScss --> SignUpScss
    end
    
    subgraph "Generated CSS"
        StyleScss --> StyleCSS["style.css"]
        IndexScss --> IndexCSS["index.css"]
    end
```

Sources: [asset/style.scss:1-5](), [site/style.css](), [site/index.css]()

### Key Style Components

The CSS uses modular components for different page elements:

| Component | Purpose | Source |
|-----------|---------|--------|
| `article.chapter` | Styles for chapter content | [asset/sass/chapter.scss]() |
| `article.contents` | Styles for table of contents | [asset/sass/contents.scss]() |
| `.sign-up` | Email signup form styling | [asset/sass/sign-up.scss]() |
| Navigation styles | Three different navigation variants | [asset/style.scss:486-650]() |
| Code highlighting | Syntax highlighting for code blocks | [asset/style.scss:927-962]() |

Sources: [site/style.css](), [asset/style.scss]()

## Navigation System

The site implements a responsive navigation system with three different layouts depending on screen size:

```mermaid
flowchart TD
    subgraph "Navigation Components"
        WideNav["nav.wide\n(Fixed sidebar)"] 
        FloatingNav["nav.floating\n(Collapsible header)"]
        NarrowNav["nav.narrow\n(Mobile top bar)"]
    end
    
    ViewportWidth["Viewport Width"] --> |"> 1344px"| WideNav
    ViewportWidth --> |"960px-1344px"| FloatingNav
    ViewportWidth --> |"< 960px"| NarrowNav
    
    WideNav --> NavContents["Contents\n- Chapter links\n- Previous/Next\n- Part dividers"]
    FloatingNav --> NavContents
    NarrowNav --> |"Limited to"| PrevNextOnly["Previous/Next buttons only"]
```

Sources: [asset/style.scss:486-650](), [site/style.css:486-650]()

### Navigation Implementation

The website uses CSS media queries to switch between navigation modes based on screen width:

1. **Wide Navigation (Desktop)**: Fixed sidebar with full table of contents
   - Implemented as `nav.wide` class
   - Visible when viewport width > 1344px

2. **Floating Navigation (Medium screens)**: Collapsible header navigation 
   - Implemented as `nav.floating` class
   - Visible for screens between 960px and 1344px
   - Includes expandable/collapsible functionality

3. **Narrow Navigation (Mobile)**: Minimal top navigation bar
   - Implemented as `nav.narrow` class
   - For screens < 960px
   - Shows only previous/next buttons

Sources: [asset/style.scss:637-755](), [site/style.css:486-660]()

## Page Layout and Responsiveness

The page layout adapts to different screen sizes using CSS media queries. The main layout transitions occur at these breakpoints:

```mermaid
flowchart LR
    subgraph "Responsive Breakpoints"
        direction TB
        B1["1344px"] --> FromColumn3["Three-column layout\n(Nav + Content + Asides)"]
        B1 --> ToColumn2["Two-column layout\n(Content + Asides)"]
        B2["960px"] --> FromColumn2["Two-column layout"]
        B2 --> ToColumn1["Single-column layout\n(Content with inline asides)"]
        B3["630px"] --> FromNarrow["Narrow margins"]
        B3 --> ToNarrower["Narrower margins"]
        B4["580px"] --> FromSmallText["Regular text size"]
        B4 --> ToSmallText["Reduced text size"]
    end
```

Sources: [asset/style.scss:633-836](), [site/style.css:963-1132]()

### Layout Components

The page structure consists of these key components:

```mermaid
classDiagram
    class "Page" {
        +div.page
    }
    
    class "Navigation" {
        +nav.wide
        +nav.floating
        +nav.narrow
    }
    
    class "Article" {
        +article.chapter
        +h1: title
        +div.number: chapterNumber
        +p, h2, h3: content
    }
    
    class "CodeBlocks" {
        +div.codehilite
        +pre: code
        +span: syntax highlighting
    }
    
    class "Asides" {
        +aside: sideNotes
        +div.challenges: challengeBoxes
        +div.design-note: designNoteBoxes
    }
    
    class "Footer" {
        +footer
        +a.next: nextChapterLink
    }
    
    Page --> Navigation
    Page --> Article
    Article --> CodeBlocks
    Article --> Asides
    Article --> Footer
```

Sources: [site/style.css:660-786](), [asset/style.scss:338-499]()

## Content Styling

### Typography

The site uses a carefully selected set of fonts:

1. **Crimson** - Primary serif font for main text content
2. **Source Sans Pro** - Sans-serif font for navigation and UI elements
3. **Source Code Pro** - Monospace font for code examples

Font faces are loaded with multiple weights and styles to ensure proper typography across the site.

Sources: [site/style.css:2-32](), [asset/style.scss:7-31]()

### Code Highlighting

Code examples are a central element of the book. They're formatted using the following structure:

```mermaid
flowchart TD
    subgraph "Code Example Structure"
        CodeBlock["div.codehilite"] --> Pre["pre"]
        Pre --> Code["code with syntax classes"]
        
        Code --> KeywordClass["span.k\n(keywords)"]
        Code --> NumberClass["span.n\n(numbers)"]
        Code --> StringClass["span.s\n(strings)"]
        Code --> CommentClass["span.c\n(comments)"]
        Code --> IdentifierClass["span.i\n(identifiers)"]
        Code --> TypeClass["span.t\n(type names)"]
        
        CodeBlock --> InsertClass["div.insert\n(insertion highlights)"]
        CodeBlock --> DeleteClass["div.delete\n(deletion highlights)"]
    end
```

Sources: [site/style.css:910-962](), [asset/style.scss:578-630]()

### Special Content Elements

The book features several specialized content elements with custom styling:

1. **Challenges** (`div.challenges`) - End-of-chapter exercises
2. **Design Notes** (`div.design-note`) - Commentary on language design decisions
3. **Asides** (`aside`) - Supplementary information and clarifications
4. **Blockquotes** - Quotations with distinct styling

Sources: [site/style.css:95-158](), [asset/sass/chapter.scss:48-137]()

## Responsive Behavior

The website's responsive design ensures content readability across devices:

| Breakpoint | Layout Change | CSS Implementation |
|------------|---------------|-------------------|
| > 1344px   | Three-column layout (nav, content, asides) | Default layout |
| 960px-1344px | Two-column layout (content, asides) | `@media (max-width: 1344px)` |
| < 960px    | Single-column layout | `@media (max-width: 960px)` |
| < 630px    | Narrower margins | `@media (max-width: 630px)` |
| < 580px    | Smaller text and spacing | `@media (max-width: 580px)` |

As screen width decreases, the layout adapts by:
1. Removing the fixed sidebar navigation
2. Converting to a floating collapsible navigation
3. Moving asides inline with the main content
4. Reducing margins and font sizes
5. Adjusting element spacing

Sources: [asset/style.scss:633-837](), [site/style.css:963-1132]()

## Print Styles

The website includes specialized print styles that optimize the content for printing:

1. Converts all text to black color
2. Removes navigation elements and signup forms
3. Adjusts code blocks to work well in black and white
4. Removes extra margins to fit the printed page

These optimizations ensure that printed chapters remain readable and efficient with ink usage.

Sources: [asset/sass/print.scss](), [site/style.css:419-456]()

## Image Assets

The site includes several types of image assets:

1. **Logo and header images** - Site branding
2. **Background patterns** - Subtle visual elements
3. **Format illustrations** - Images for book format options on landing page
4. **Content illustrations** - Diagrams in the book content

Sources: [site/image/format-ebook.jpg](), [site/image/format-print.jpg](), [site/image/format-web.jpg](), [site/image/header-small.png]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [tool/bin/test.dart](tool/bin/test.dart)
- [tool/lib/src/mustache.dart](tool/lib/src/mustache.dart)
- [tool/lib/src/page_parser.dart](tool/lib/src/page_parser.dart)
- [tool/lib/src/term.dart](tool/lib/src/term.dart)
- [tool/pubspec.lock](tool/pubspec.lock)
- [tool/pubspec.yaml](tool/pubspec.yaml)
- [util/intellij/snippet_test.iml](util/intellij/snippet_test.iml)

</details>



This document describes the automated testing system used to verify the correctness of both Lox language implementations (jlox and clox) in the Crafting Interpreters codebase. The testing framework allows for comprehensive verification of language features across different implementation stages.

## System Overview

The Crafting Interpreters testing framework consists of:

1. A Dart-based test runner that executes Lox test files
2. A collection of test files written in Lox
3. Special comment annotations in test files to specify expected behavior
4. Test suites defined for different chapters/versions of the interpreters

This framework enables both regression testing for the complete interpreters and targeted testing at specific development stages corresponding to individual book chapters.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        TestRunner["Test Runner\n(Dart)"]
        TestSuites["Test Suite Definitions"]
        TestFiles["Lox Test Files"]
        MakeTargets["Makefile Test Targets"]
    end

    subgraph "Implementations"
        Jlox["jlox (Java)"]
        Clox["clox (C)"]
        JloxChapters["Chapter-specific jlox versions"]
        CloxChapters["Chapter-specific clox versions"]
    end

    TestRunner --> RunsTests
    TestSuites --> DefineTests
    TestFiles --> ProvideTestCases
    MakeTargets --> OrchestrateTesting
    
    RunsTests --> Jlox
    RunsTests --> Clox
    RunsTests --> JloxChapters
    RunsTests --> CloxChapters
    
    DefineTests -.-> RunsTests
    ProvideTestCases -.-> RunsTests
    OrchestrateTesting -.-> RunsTests
```

Sources: [Makefile:31-58](), [tool/bin/test.dart:10-43]()

## Test Organization

The test files are organized in the `test/` directory, grouped by language feature or functionality. The test runner dynamically discovers test files and executes them against the appropriate interpreter.

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TestRoot["test/"]
        Features["Feature Directories"]
        TestFiles["Individual .lox Test Files"]
    end
    
    subgraph "Test Categories"
        Expressions["Expressions"]
        Statements["Statements"]
        Variables["Variables"]
        Functions["Functions"]
        Classes["Classes"]
        Inheritance["Inheritance"]
        Closures["Closures"]
        Limits["Implementation Limits"]
        Regression["Regression Tests"]
    end
    
    TestRoot --> Features
    Features --> TestFiles
    Features --> Expressions & Statements & Variables
    Features --> Functions & Classes & Inheritance
    Features --> Closures & Limits & Regression
```

Sources: [tool/bin/test.dart:120-122](), [README.md:206]()

## Test Runner Architecture

The test runner is a Dart program that interprets special comment directives in test files, executes the tests, and verifies the expected behavior.

```mermaid
classDiagram
    class Suite {
        +String name
        +String language
        +String executable
        +List~String~ args
        +Map~String,String~ tests
    }
    
    class Test {
        -String _path
        -List~ExpectedOutput~ _expectedOutput
        -Set~String~ _expectedErrors
        -String _expectedRuntimeError
        -int _runtimeErrorLine
        -int _expectedExitCode
        -List~String~ _failures
        +parse()
        +run()
        -validate methods...
    }
    
    class ExpectedOutput {
        +int line
        +String output
    }
    
    Suite "1" -- "many" Test : runs
    Test "1" -- "many" ExpectedOutput : expects
```

Sources: [tool/bin/test.dart:34-183]()

## Test File Format

Lox test files use special comment annotations to specify expected behavior. These annotations tell the test runner what output or errors to expect from each test.

| Annotation | Purpose |
|------------|---------|
| `// expect: value` | The interpreter should output the given value |
| `// Error...` | A compile-time error should be reported |
| `// expect runtime error: message` | A runtime error should be thrown with the given message |
| `// [line N] Error...` | An error should occur on the specified line |
| `// nontest` | File should be skipped (not a test) |

Example of a test file with annotations:

```lox
var a = 1;
print a;
// expect: 1

a = 2;
print a;
// expect: 2

print nonexistent;
// Error: Undefined variable 'nonexistent'.
```

Sources: [tool/bin/test.dart:12-18](), [tool/bin/test.dart:206-282]()

## Test Suites

The test system defines several test suites for different versions of the interpreters, corresponding to different chapters in the book. This allows testing the evolution of each implementation throughout the development process.

```mermaid
flowchart LR
    subgraph "Test Suites"
        direction TB
        FullSuites["Complete Interpreters"]
        ChapterSuites["Chapter-specific Versions"]
    end
    
    subgraph "Complete Interpreters"
        Clox["clox Suite"]
        Jlox["jlox Suite"]
    end
    
    subgraph "Chapter-specific Suites"
        JloxChapters["jlox Chapter Suites\n(4-13)"]
        CloxChapters["clox Chapter Suites\n(14-30)"]
    end
    
    FullSuites --> Clox & Jlox
    ChapterSuites --> JloxChapters & CloxChapters
    
    Clox --> FinalC["Final C Implementation"]
    Jlox --> FinalJava["Final Java Implementation"]
    JloxChapters --> IntermediateJava["Intermediate Java\nImplementations"]
    CloxChapters --> IntermediateC["Intermediate C\nImplementations"]
```

Sources: [tool/bin/test.dart:430-818](), [Makefile:31-53]()

## Running Tests

The test framework provides several Makefile targets to run different suites of tests:

| Target | Purpose |
|--------|---------|
| `make test` | Test the final versions of both clox and jlox |
| `make test_clox` | Test the final version of clox |
| `make test_jlox` | Test the final version of jlox |
| `make test_c` | Test every chapter's version of clox |
| `make test_java` | Test every chapter's version of jlox |
| `make test_all` | Run all tests |

The test runner can also be invoked directly to test custom Lox implementations:

```
dart tool/bin/test.dart clox --interpreter path/to/interpreter
```

Sources: [Makefile:31-58](), [README.md:152-166](), [README.md:169-188]()

## Test Runner Implementation

The test runner executes tests in the following sequence:

```mermaid
flowchart TD
    Start["Start Test Run"] --> SelectSuite["Select Test Suite"]
    SelectSuite --> FindTests["Find Test Files"]
    FindTests --> ForEach["For Each Test File"]
    
    ForEach --> Parse["Parse Test Expectations"]
    Parse --> ValidTest{"Valid Test?"}
    
    ValidTest -- "Yes" --> Execute["Execute Test with Interpreter"]
    ValidTest -- "No" --> Skip["Skip Test"]
    
    Execute --> ValidateErrors["Validate Error Messages"]
    ValidateErrors --> ValidateOutput["Validate Output"]
    ValidateOutput --> ValidateExitCode["Validate Exit Code"]
    
    ValidateExitCode --> ReportResult["Report Pass/Fail"]
    ReportResult --> NextTest{"More Tests?"}
    Skip --> NextTest
    
    NextTest -- "Yes" --> ForEach
    NextTest -- "No" --> DisplaySummary["Display Test Summary"]
    DisplaySummary --> End["End Test Run"]
```

Sources: [tool/bin/test.dart:102-135](), [tool/bin/test.dart:137-176](), [tool/bin/test.dart:295-316]()

## Test Result Reporting

The test runner provides terminal output with colored formatting to clearly indicate test results. It shows:

- A real-time progress indicator showing passed/failed/skipped tests
- Detailed error messages for failed tests
- A summary of total passed and failed tests at the end

Failed tests show the exact discrepancy between expected and actual behavior, making it easy to diagnose issues in the interpreter.

Sources: [tool/bin/test.dart:124-134](), [tool/bin/test.dart:151-175](), [tool/lib/src/term.dart:1-39]()

## Testing Different Implementation Stages

One of the key features of the testing framework is its ability to test different implementation stages of both interpreters. This is accomplished by:

1. Using a script (`split_chapters.dart`) to extract chapter-specific code
2. Compiling separate interpreter executables for each chapter
3. Running tests against each chapter's implementation using appropriate test expectations

This enables verification that each chapter's code works correctly and provides a way to test incomplete implementations that only support a subset of the Lox language.

```mermaid
flowchart TD
    SplitChapters["split_chapters.dart"] --> ExtractCode["Extract Chapter-specific Code"]
    ExtractCode --> CompileChapterVersions["Compile Per-chapter Interpreters"]
    CompileChapterVersions --> BuildTestSuites["Build Chapter-specific Test Suites"]
    BuildTestSuites --> RunTests["Run Appropriate Tests"]
    
    subgraph "Test Features by Chapter"
        direction LR
        Ch04["Ch04: Scanning"]
        Ch08["Ch08: Statements"]
        Ch12["Ch12: Classes"]
        Ch17["Ch17: Compiling"]
        Ch23["Ch23: Control Flow"]
        Ch30["Ch30: Optimization"]
    end
    
    RunTests --> Ch04 & Ch08 & Ch12 & Ch17 & Ch23 & Ch30
```

Sources: [Makefile:43-53](), [Makefile:87-143](), [README.md:122-147](), [tool/bin/test.dart:444-480](), [tool/bin/test.dart:699-809]()

## Custom Implementation Testing

The testing framework also supports testing third-party Lox implementations. This is useful for anyone building their own Lox implementation while following the book. The test runner accepts command-line arguments to specify a custom interpreter executable and additional arguments:

```
dart tool/bin/test.dart clox --interpreter my_code/boblox --arguments "--verbose"
```

When testing a custom implementation, the developer still needs to specify which suite to use (jlox, clox, or a specific chapter) to determine the expected behavior for the tests.

Sources: [README.md:168-188](), [tool/bin/test.dart:47-76](), [tool/bin/test.dart:300-301]()