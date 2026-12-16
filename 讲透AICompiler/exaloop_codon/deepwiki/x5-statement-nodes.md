<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Statement Nodes · fetched 2026-11-17 -->

# Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)

</details>



## Purpose and Scope

Statement nodes represent executable statements in the Codon Abstract Syntax Tree (AST). Unlike expression nodes which produce values, statements perform actions such as control flow, variable binding, function/class definitions, and I/O operations. This document covers the structure, types, and behavior of all statement node types in the Codon compiler frontend.

For information about expression nodes, see [Expression Nodes](#4.1.1). For details on how statements are type-checked and transformed, see [Expression and Statement Type Checking](#4.4.1).

---

## Statement Node Architecture

### Base Statement Class

All statement nodes inherit from the `Stmt` base class, which provides common infrastructure for AST traversal and state tracking.

```mermaid
classDiagram
    class ASTNode {
        +SrcInfo srcInfo
        +attributes
    }
    
    class Stmt {
        +bool done
        +isDone() bool
        +setDone()
        +firstInBlock() Stmt*
        +wrapStmt() string
    }
    
    class AcceptorExtend {
        +accept(Visitor)
        +clone(bool)
    }
    
    ASTNode <|-- AcceptorExtend
    AcceptorExtend <|-- Stmt
    
    Stmt <|-- SuiteStmt
    Stmt <|-- ControlFlowStmts
    Stmt <|-- DefinitionStmts
    Stmt <|-- ExpressionStmts
    Stmt <|-- ExceptionStmts
```

The `Stmt` class maintains a `done` flag that indicates whether all types in the statement have been successfully inferred during type checking. This flag is critical for the iterative type inference algorithm.

**Sources:** [codon/parser/ast/stmt.h:36-59](), [codon/parser/ast/stmt.cpp:24-31]()

---

## Statement Type Hierarchy

### Complete Statement Node Taxonomy

The Codon AST defines 27 distinct statement node types organized into functional categories:

```mermaid
graph TD
    Stmt["Stmt (Base)"]
    
    Stmt --> Suite["SuiteStmt"]
    Stmt --> Control["Control Flow"]
    Stmt --> Defs["Definitions"]
    Stmt --> ExprBased["Expression-Based"]
    Stmt --> Exceptions["Exception Handling"]
    Stmt --> Advanced["Advanced Features"]
    Stmt --> Metadata["Metadata"]
    
    Control --> Break["BreakStmt"]
    Control --> Continue["ContinueStmt"]
    Control --> While["WhileStmt"]
    Control --> For["ForStmt"]
    Control --> If["IfStmt"]
    Control --> Match["MatchStmt"]
    Control --> Return["ReturnStmt"]
    Control --> Yield["YieldStmt"]
    Control --> YieldFrom["YieldFromStmt"]
    Control --> Await["AwaitStmt"]
    
    Defs --> Function["FunctionStmt"]
    Defs --> Class["ClassStmt"]
    
    ExprBased --> Expr["ExprStmt"]
    ExprBased --> Assign["AssignStmt"]
    ExprBased --> AssignMember["AssignMemberStmt"]
    ExprBased --> Del["DelStmt"]
    ExprBased --> Print["PrintStmt"]
    ExprBased --> Assert["AssertStmt"]
    
    Exceptions --> Try["TryStmt"]
    Exceptions --> Except["ExceptStmt"]
    Exceptions --> Throw["ThrowStmt"]
    
    Advanced --> With["WithStmt"]
    Advanced --> Import["ImportStmt"]
    Advanced --> Global["GlobalStmt"]
    Advanced --> Custom["CustomStmt"]
    
    Metadata --> Comment["CommentStmt"]
    Metadata --> Directive["DirectiveStmt"]
```

**Sources:** [codon/parser/ast/stmt.h:14-679](), [codon/parser/visitors/visitor.h:57-84]()

---

## Suite Statement

`SuiteStmt` is a container statement that holds a sequence of other statements, representing a block of code. It is the fundamental building block for compound statements.

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `items` | `std::vector<Stmt*>` | Ordered list of child statements |

### Key Methods

- **`flatten()`**: Recursively flattens nested `SuiteStmt` nodes into a single level
- **`addStmt(Stmt*)`**: Appends a statement to the suite
- **`wrap(Stmt*)`**: Static factory method that wraps a statement in a suite if it isn't already one
- **`firstInBlock()`**: Returns the first non-suite statement in the block

```mermaid
graph LR
    Suite["SuiteStmt"]
    S1["Stmt 1"]
    S2["Stmt 2"]
    Nested["SuiteStmt"]
    S3["Stmt 3"]
    S4["Stmt 4"]
    
    Suite --> S1
    Suite --> S2
    Suite --> Nested
    Suite --> S4
    Nested --> S3
    
    Suite2["After flatten()"]
    Suite2 --> S1b["Stmt 1"]
    Suite2 --> S2b["Stmt 2"]
    Suite2 --> S3b["Stmt 3"]
    Suite2 --> S4b["Stmt 4"]
```

**Sources:** [codon/parser/ast/stmt.h:61-79](), [codon/parser/ast/stmt.cpp:33-76]()

---

## Control Flow Statements

### Simple Control Flow

#### BreakStmt and ContinueStmt

These are minimal statements with no child nodes, used to control loop execution.

```mermaid
graph LR
    Break["BreakStmt"]
    Continue["ContinueStmt"]
    
    Break -.exits.-> Loop["Innermost Loop"]
    Continue -.jumps to.-> Loop
```

**Sources:** [codon/parser/ast/stmt.h:81-97](), [codon/parser/ast/stmt.cpp:78-83]()

#### ReturnStmt and YieldStmt

Both statements optionally carry an expression that produces a value.

| Statement | Field | Type | Description |
|-----------|-------|------|-------------|
| `ReturnStmt` | `expr` | `Expr*` | Expression to return (nullable) |
| `YieldStmt` | `expr` | `Expr*` | Expression to yield (nullable) |

A `nullptr` expr indicates an empty return/yield statement.

**Sources:** [codon/parser/ast/stmt.h:176-206](), [codon/parser/ast/stmt.cpp:122-135]()

### Conditional Statements

#### IfStmt

Represents if-elif-else chains.

```mermaid
graph TD
    If["IfStmt"]
    Cond["cond: Expr*"]
    IfSuite["ifSuite: SuiteStmt*"]
    ElseSuite["elseSuite: SuiteStmt*"]
    
    If --> Cond
    If --> IfSuite
    If --> ElseSuite
    
    ElseSuite -.can be.-> NextIf["Another IfStmt (elif)"]
    ElseSuite -.or.-> FinalElse["Final else block"]
    ElseSuite -.or.-> Null["nullptr (no else)"]
```

**Grammar Transformation**: The parser builds elif chains by nesting `IfStmt` nodes in the `elseSuite` field.

**Sources:** [codon/parser/ast/stmt.h:311-334](), [codon/parser/ast/stmt.cpp:212-228](), [codon/parser/peg/grammar.peg:265-274]()

#### MatchStmt

Pattern matching statement with multiple cases.

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Expression to match against |
| `items` | `std::vector<MatchCase>` | List of match cases |

**MatchCase Structure:**
- `pattern`: Expression representing the pattern
- `guard`: Optional guard condition (`if` clause)
- `suite`: Code to execute if pattern matches

```mermaid
graph TD
    Match["MatchStmt"]
    Expr["expr: Expr*"]
    Cases["items: vector&lt;MatchCase&gt;"]
    
    Match --> Expr
    Match --> Cases
    
    Cases --> Case1["MatchCase"]
    Cases --> Case2["MatchCase"]
    Cases --> CaseN["..."]
    
    Case1 --> Pattern1["pattern: Expr*"]
    Case1 --> Guard1["guard: Expr* (optional)"]
    Case1 --> Suite1["suite: SuiteStmt*"]
```

**Sources:** [codon/parser/ast/stmt.h:336-371](), [codon/parser/ast/stmt.cpp:230-255]()

### Loop Statements

#### WhileStmt

```mermaid
graph TD
    While["WhileStmt"]
    Cond["cond: Expr*"]
    Suite["suite: SuiteStmt*"]
    Else["elseSuite: SuiteStmt*"]
    Goto["gotoVar: string"]
    
    While --> Cond
    While --> Suite
    While --> Else
    While --> Goto
    
    Else -.executes if.-> NoBreak["Loop completes without break"]
    Goto -.used for.-> GotoEmulation["Emulating goto statements"]
```

The `elseSuite` executes only if the loop completes normally without encountering a `break` statement. The `gotoVar` field is used internally to emulate goto statements as `while gotoVar: ...`.

**Sources:** [codon/parser/ast/stmt.h:240-264](), [codon/parser/ast/stmt.cpp:154-175]()

#### ForStmt

A comprehensive loop statement with support for async iteration and parallel execution.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `Expr*` | Loop variable(s) |
| `iter` | `Expr*` | Iterable expression |
| `suite` | `SuiteStmt*` | Loop body |
| `elseSuite` | `SuiteStmt*` | Else clause (optional) |
| `decorator` | `Expr*` | Loop decorator (e.g., `@par`) |
| `ompArgs` | `std::vector<CallArg>` | OpenMP-style arguments |
| `async` | `bool` | Whether loop is async |
| `wrapped` | `bool` | Whether iter was wrapped with `__iter__()` |
| `flat` | `bool` | True if no break/continue within loop |

```mermaid
graph TD
    For["ForStmt"]
    
    For --> Var["var: Expr*"]
    For --> Iter["iter: Expr*"]
    For --> Suite["suite: SuiteStmt*"]
    For --> Else["elseSuite: SuiteStmt*"]
    For --> Dec["decorator: Expr*"]
    
    Dec -.examples.-> Par["@par (parallel)"]
    Dec -.examples.-> Prefetch["@prefetch"]
    Dec -.examples.-> GPU["@gpu"]
    
    For --> Flags["Flags"]
    Flags --> Async["async: bool"]
    Flags --> Wrapped["wrapped: bool"]
    Flags --> Flat["flat: bool"]
```

**Sources:** [codon/parser/ast/stmt.h:266-309](), [codon/parser/ast/stmt.cpp:177-210]()

---

## Exception Handling

### TryStmt

The try-except-else-finally statement for exception handling.

```mermaid
graph TD
    Try["TryStmt"]
    Suite["suite: SuiteStmt*"]
    Catches["items: vector&lt;ExceptStmt*&gt;"]
    Else["elseSuite: SuiteStmt*"]
    Finally["finally: SuiteStmt*"]
    
    Try --> Suite
    Try --> Catches
    Try --> Else
    Try --> Finally
    
    Catches --> Catch1["ExceptStmt 1"]
    Catches --> Catch2["ExceptStmt 2"]
    Catches --> CatchN["..."]
    
    Else -.executes if.-> NoException["No exception raised"]
    Finally -.always.-> Executes["Executes regardless"]
```

**Sources:** [codon/parser/ast/stmt.h:434-458](), [codon/parser/ast/stmt.cpp:293-319]()

### ExceptStmt

Represents a single exception handler within a try statement.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `std::string` | Variable name to bind exception (empty if unnamed) |
| `exc` | `Expr*` | Exception type to catch (nullable for catch-all) |
| `suite` | `SuiteStmt*` | Handler body |

**Sources:** [codon/parser/ast/stmt.h:414-432](), [codon/parser/ast/stmt.cpp:279-291]()

### ThrowStmt

Raises an exception.

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Exception to raise (nullable for re-raise) |
| `from` | `Expr*` | Source exception for chaining |
| `transformed` | `bool` | Flag to prevent multiple transformations |

During type checking, `throw` statements are transformed to include exception metadata:

```
raise exc
↓
raise __internal__.set_header(exc, "fn", "file", line, col)
```

**Sources:** [codon/parser/ast/stmt.h:460-479](), [codon/parser/ast/stmt.cpp:321-330](), [codon/parser/visitors/typecheck/error.cpp:176-204]()

---

## Definition Statements

### FunctionStmt

Defines a function with parameters, return type, and body.

```mermaid
graph TD
    Func["FunctionStmt"]
    Name["name: string"]
    Items["items: vector&lt;Param&gt;"]
    Ret["ret: Expr*"]
    Suite["suite: SuiteStmt*"]
    Decs["decorators: vector&lt;Expr*&gt;"]
    Async["async: bool"]
    Sig["signature: string"]
    
    Func --> Name
    Func --> Items
    Func --> Ret
    Func --> Suite
    Func --> Decs
    Func --> Async
    Func --> Sig
    
    Items --> Param1["Param: name, type, default"]
    Items --> Param2["Param: *args"]
    Items --> Param3["Param: **kwargs"]
```

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `getSignature()` | `std::string` | S-expression of generic and argument types |
| `getStarArgs()` | `size_t` | Index of `*args` parameter |
| `getKwStarArgs()` | `size_t` | Index of `**kwargs` parameter |
| `getDocstr()` | `std::string` | First string literal in body (if any) |
| `getNonInferrableGenerics()` | `set<string>` | Generic parameters not used in signature |
| `hasFunctionAttribute()` | `bool` | Check for specific function attribute |

**Sources:** [codon/parser/ast/stmt.h:497-538](), [codon/parser/ast/stmt.cpp:340-408](), [codon/parser/ast/stmt.cpp:410-458]()

### ClassStmt

Defines a class with members, methods, and inheritance.

```mermaid
graph TD
    Class["ClassStmt"]
    Name["name: string"]
    Items["items: vector&lt;Param&gt;"]
    Suite["suite: SuiteStmt*"]
    Decs["decorators: vector&lt;Expr*&gt;"]
    Bases["baseClasses: vector&lt;Expr*&gt;"]
    Static["staticBaseClasses: vector&lt;Expr*&gt;"]
    
    Class --> Name
    Class --> Items
    Class --> Suite
    Class --> Decs
    Class --> Bases
    Class --> Static
    
    Items --> Field1["Field/Generic"]
    Items --> Field2["Field/Generic"]
    
    Suite --> Methods["Method definitions"]
    Suite --> Nested["Nested classes"]
```

**Special Class Types:**

- **Records (Tuples)**: Classes with `@tuple` attribute, created using `isRecord()` method
- **Class Variables**: Identified by `isClassVar()` - fields with `ClassVar[T]` type annotation or no type

**Sources:** [codon/parser/ast/stmt.h:540-574](), [codon/parser/ast/stmt.cpp:460-522]()

---

## Expression-Based Statements

### ExprStmt

Wraps an expression as a statement (for expressions evaluated for side effects).

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Expression to evaluate |

**Sources:** [codon/parser/ast/stmt.h:99-111](), [codon/parser/ast/stmt.cpp:85-90]()

### AssignStmt

Assignment statement with optional type annotation.

```mermaid
graph TD
    Assign["AssignStmt"]
    Lhs["lhs: Expr*"]
    Rhs["rhs: Expr*"]
    Type["type: Expr*"]
    Mode["update: UpdateMode"]
    
    Assign --> Lhs
    Assign --> Rhs
    Assign --> Type
    Assign --> Mode
    
    Mode --> Assign1["Assign"]
    Mode --> Update["Update"]
    Mode --> Atomic["UpdateAtomic"]
```

**Update Modes:**
- `Assign`: Normal assignment (`a = b`)
- `Update`: In-place update (`a += b`)
- `UpdateAtomic`: Atomic update for concurrent operations

**Augmented Assignment Transformation:**
```
a += b
↓
a = a + b  (with special handling to ensure a is evaluated once)
```

**Sources:** [codon/parser/ast/stmt.h:113-144](), [codon/parser/ast/stmt.cpp:92-103](), [codon/parser/peg/grammar.peg:137-146]()

### AssignMemberStmt

Specialized assignment for class member fields (created during type checking).

| Field | Type | Description |
|-------|------|-------------|
| `lhs` | `Expr*` | Object expression |
| `member` | `std::string` | Member name |
| `rhs` | `Expr*` | Value to assign |
| `type` | `Expr*` | Type annotation (optional) |

**Sources:** [codon/parser/ast/stmt.h:640-661](), [codon/parser/ast/stmt.cpp:590-599]()

### DelStmt, PrintStmt, AssertStmt

Simple expression-carrying statements:

| Statement | Field | Description |
|-----------|-------|-------------|
| `DelStmt` | `expr` | Expression to delete |
| `PrintStmt` | `items: vector<Expr*>` | Expressions to print |
| | `noNewline: bool` | Trailing comma suppresses newline |
| `AssertStmt` | `expr` | Condition to assert |
| | `message: Expr*` | Optional error message |

**Assert Transformation:**
```
assert foo(), "msg"
↓
if not foo(): 
    raise __internal__.seq_assert(file, line, str(msg))
```

**Sources:** [codon/parser/ast/stmt.h:146-224](), [codon/parser/ast/stmt.cpp:105-145](), [codon/parser/visitors/typecheck/error.cpp:14-36]()

---

## Advanced Statement Features

### ImportStmt

Handles various import forms including C imports and Python interop.

```mermaid
graph TD
    Import["ImportStmt"]
    From["from: Expr*"]
    What["what: Expr*"]
    As["as: string"]
    Dots["dots: size_t"]
    Args["args: vector&lt;Param&gt;"]
    Ret["ret: Expr*"]
    IsFunc["isFunction: bool"]
    
    Import --> From
    Import --> What
    Import --> As
    Import --> Dots
    Import --> Args
    Import --> Ret
    Import --> IsFunc
    
    Import -.form1.-> Simple["import module"]
    Import -.form2.-> FromImport["from module import name"]
    Import -.form3.-> Relative["from ...module import name"]
    Import -.form4.-> CImport["from c import func(int) -> int"]
    Import -.form5.-> PyImport["from python import module.func"]
```

**Import Statement Variants:**

| Form | `from` | `what` | `args` | `ret` |
|------|--------|--------|--------|-------|
| `import a` | `a` | `nullptr` | `[]` | `nullptr` |
| `from b import a` | `b` | `a` | `[]` | `nullptr` |
| `from c import foo(int) -> int` | `c` | `foo` | `[int]` | `int` |

The `dots` field counts leading dots in relative imports (`from ...foo`).

**Sources:** [codon/parser/ast/stmt.h:373-412](), [codon/parser/ast/stmt.cpp:257-277]()

### WithStmt

Context manager statement that ensures cleanup actions.

| Field | Type | Description |
|-------|------|-------------|
| `items` | `std::vector<Expr*>` | Context manager expressions |
| `vars` | `std::vector<std::string>` | Variable names (empty if unnamed) |
| `suite` | `SuiteStmt*` | Body |

**Transformation:**
```
with foo() as a, bar() as b:
    ...
↓
tmp1 = foo()
tmp1.__enter__()
try:
    a = bar()
    a.__enter__()
    try:
        ...
    finally:
        a.__exit__()
finally:
    tmp1.__exit__()
```

**Sources:** [codon/parser/ast/stmt.h:590-607](), [codon/parser/ast/stmt.cpp:531-565](), [codon/parser/visitors/typecheck/error.cpp:206-237]()

### GlobalStmt

Declares a variable as global or nonlocal.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `std::string` | Variable name |
| `nonLocal` | `bool` | True for `nonlocal`, false for `global` |

**Sources:** [codon/parser/ast/stmt.h:481-495](), [codon/parser/ast/stmt.cpp:332-338]()

### CustomStmt

Extensible statement for DSL plugins.

| Field | Type | Description |
|-------|------|-------------|
| `keyword` | `std::string` | Custom keyword |
| `expr` | `Expr*` | Optional expression |
| `suite` | `SuiteStmt*` | Optional body |

Used by the plugin system (see [Plugin System](#3.2)) to add domain-specific constructs like `@gpu` blocks.

**Sources:** [codon/parser/ast/stmt.h:609-625](), [codon/parser/ast/stmt.cpp:567-579]()

### YieldFromStmt and AwaitStmt

Async programming primitives.

| Statement | Field | Description |
|-----------|-------|-------------|
| `YieldFromStmt` | `expr` | Generator to yield from |
| `AwaitStmt` | `expr` | Coroutine to await |

**Sources:** [codon/parser/ast/stmt.h:576-588, 226-238](), [codon/parser/ast/stmt.cpp:524-529, 147-152]()

---

## Metadata Statements

### CommentStmt

Represents a comment (used for pretty-printing only).

| Field | Type | Description |
|-------|------|-------------|
| `comment` | `std::string` | Comment text |

**Sources:** [codon/parser/ast/stmt.h:663-675](), [codon/parser/ast/stmt.cpp:601-607]()

### DirectiveStmt

Compiler directive (`## codon:key = value`).

| Field | Type | Description |
|-------|------|-------------|
| `key` | `std::string` | Directive key |
| `value` | `std::string` | Directive value |

**Sources:** [codon/parser/ast/stmt.h:627-638](), [codon/parser/ast/stmt.cpp:581-588]()

---

## Visitor Pattern Integration

### Statement Traversal

All statement nodes implement the visitor pattern through the `accept()` method defined by the `ACCEPT` macro:

```mermaid
graph LR
    Client["Client Code"]
    Stmt["Stmt Node"]
    Visitor["ASTVisitor"]
    
    Client -->|"stmt->accept(visitor)"| Stmt
    Stmt -->|"visitor.visit(this)"| Visitor
    Visitor -->|"process node"| Stmt
```

### Visitor Types

| Visitor | Purpose | Example |
|---------|---------|---------|
| `ASTVisitor` | Base visitor interface | Type checking, scoping |
| `CallbackASTVisitor<TE,TS>` | Generic transformation | Statement rewriting |
| `ReplacingCallbackASTVisitor` | In-place transformation | AST mutations |
| `FormatVisitor` | Pretty-printing | Code generation |

**Common Visitor Operations:**

```mermaid
graph TD
    Visit["visit(Stmt*)"]
    
    Visit --> Suite["SuiteStmt: iterate items"]
    Visit --> Control["Control flow: process conditions/bodies"]
    Visit --> Def["Definitions: process params/suite"]
    Visit --> Expr["Expr-based: process expressions"]
    
    Suite --> Child1["Transform each child"]
    Control --> Cond["Transform condition"]
    Control --> Body["Transform body"]
    Def --> Params["Transform parameters"]
    Def --> DefBody["Transform body"]
```

**Sources:** [codon/parser/visitors/visitor.h:13-509](), [codon/parser/ast/stmt.h:16-27](), [codon/parser/ast/stmt.cpp:14-17]()

---

## Statement Cloning and Serialization

### Cloning Mechanism

Each statement implements a `clone()` method that creates a deep copy. The `clean` parameter controls whether to reset transient state:

| When `clean=true` | Effect |
|-------------------|--------|
| `done` flag | Reset to `false` |
| Temporary attributes | Cleared |
| Source information | Preserved |

**Implementation Pattern:**
```
SuiteStmt::SuiteStmt(const SuiteStmt &stmt, bool clean)
    : AcceptorExtend(stmt, clean), 
      Items(ast::clone(stmt.items, clean)) {}
```

**Sources:** [codon/parser/ast/stmt.cpp:27-30, 35-36]()

### Serialization Support

Statements use the `SERIALIZE` macro to support serialization via the `tser` library:

```mermaid
graph LR
    Stmt["Statement Node"]
    Archive["Archive"]
    Serializer["PolymorphicSerializer"]
    
    Stmt -->|"operator<<"| Archive
    Archive -->|"save(key, type)"| Serializer
    Serializer -->|"stores"| File["Persistent Storage"]
    
    File -->|"loads"| Serializer2["PolymorphicSerializer"]
    Serializer2 -->|"operator>>"| Archive2["Archive"]
    Archive2 -->|"reconstructs"| Stmt2["Statement Node"]
```

The serialization system supports polymorphic types by storing a type key along with each statement.

**Sources:** [codon/parser/ast/stmt.h:27](), [codon/parser/ast/stmt.h:681-702]()

---

## Statement Parsing

### Grammar Integration

Statements are parsed according to the PEG grammar rules:

```mermaid
graph TD
    Program["program"]
    Statements["statements"]
    Statement["statement"]
    
    Program --> Statements
    Statements --> Statement
    
    Statement --> Simple["simple_stmt"]
    Statement --> Compound["compound_stmt"]
    
    Simple --> SmallStmt["small_stmt"]
    SmallStmt --> Pass["pass"]
    SmallStmt --> Break["break"]
    SmallStmt --> Continue["continue"]
    SmallStmt --> Return["return"]
    SmallStmt --> Yield["yield"]
    SmallStmt --> Assert["assert"]
    SmallStmt --> Del["del"]
    SmallStmt --> Print["print"]
    SmallStmt --> Import["import"]
    SmallStmt --> Assign["assignment"]
    SmallStmt --> ExprS["expressions"]
    
    Compound --> Func["function"]
    Compound --> If["if_stmt"]
    Compound --> Class["class"]
    Compound --> With["with_stmt"]
    Compound --> For["for"]
    Compound --> Try["try_stmt"]
    Compound --> While["while_stmt"]
    Compound --> Match["match_stmt"]
    Compound --> Custom["custom_stmt"]
```

**Indentation Sensitivity:**
- `SAMEDENT`: Enforces same indentation level
- `INDENT`/`DEDENT`: Marks block boundaries
- Used for suite grouping

**Sources:** [codon/parser/peg/grammar.peg:87-500]()

---

## Statement Type Checking Transformations

During type checking, several statements undergo significant transformations:

### Transform Summary Table

| Statement | Transformation | Purpose |
|-----------|----------------|---------|
| `assert` | Wraps in `if` + `seq_assert()` | Error reporting with location |
| `with` | Expands to try-finally | Ensures cleanup via `__exit__()` |
| `throw` | Adds `set_header()` call | Exception metadata tracking |
| `try` | Separates Python exceptions | Special handling for `pyobj` types |

### Python Exception Handling

Try-except blocks with Python exceptions are specially transformed:

```mermaid
graph TD
    Original["try:<br/>  ...<br/>except python.Error as e:<br/>  ...<br/>except PyExc as f:<br/>  ..."]
    
    Transformed["try:<br/>  ...<br/>except PyExc as pyexc:<br/>  while True:<br/>    if isinstance(pyexc.pytype, python.Error):<br/>      e = pyexc.pytype; ...; break<br/>    f = pyexc; ...; break<br/>    raise"]
    
    Original -->|"Type checking"| Transformed
```

This transformation allows Python exceptions (which have dynamic types) to be caught alongside static Codon exceptions.

**Sources:** [codon/parser/visitors/typecheck/error.cpp:38-239]()

---

