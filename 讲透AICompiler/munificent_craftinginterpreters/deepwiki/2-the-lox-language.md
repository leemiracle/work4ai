<!-- source: DeepWiki mcp.deepwiki.com · repo munificent/craftinginterpreters · page 2 The Lox Language · fetched 2026-11-17 -->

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

