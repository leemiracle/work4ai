<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Expression Nodes · fetched 2026-11-17 -->

# Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/expr.cpp](codon/parser/ast/expr.cpp)
- [codon/parser/ast/expr.h](codon/parser/ast/expr.h)
- [test/parser/simplify_stmt.codon](test/parser/simplify_stmt.codon)
- [test/parser/typecheck_stmt.codon](test/parser/typecheck_stmt.codon)
- [test/parser/types.codon](test/parser/types.codon)

</details>



## Purpose and Scope

This document details the expression node types that form the Abstract Syntax Tree (AST) in the Codon compiler frontend. Expression nodes represent all value-producing constructs in Codon source code, from simple literals to complex operators and function calls. Each expression node type is defined as a C++ class that inherits from the base `Expr` class and implements the visitor pattern for processing by various compiler passes.

For information about statement nodes, see [Statement Nodes](#4.1.2). For details on how these nodes are processed during type checking, see [Expression and Statement Type Checking](#4.4.1). For AST-to-IR translation, see [AST to IR Translation](#5.1).

---

## Base Expression Class

### Expr Base Class Structure

The `Expr` class is the base class for all expression nodes in the AST. It provides common functionality including type information, completion status, and cloning support.

```mermaid
classDiagram
    class ASTNode {
        +SrcInfo srcInfo
        +Cache* cache
    }
    
    class Expr {
        -TypePtr type
        -bool done
        -Expr* origExpr
        +getType() Type*
        +setType(TypePtr)
        +isDone() bool
        +setDone()
        +getOrigExpr() Expr*
        +setOrigExpr(Expr*)
        +wrapType(string) string
    }
    
    ASTNode <|-- Expr
    
    note for Expr "Base class for all expression nodes\nProvides type tracking and visitor support"
```

**Sources:** [codon/parser/ast/expr.h:38-72](), [codon/parser/ast/expr.cpp:32-49]()

#### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `type` | `types::TypePtr` | The inferred type of the expression (nullptr until type checking) |
| `done` | `bool` | Flag indicating whether all types in the expression are fully inferred |
| `origExpr` | `Expr*` | Pointer to the original expression before transformations |

The `done` flag is set to `true` when the type-checking procedure successfully infers all types in the expression. The `origExpr` field preserves the original AST node before any transformations, which is useful for error reporting.

**Sources:** [codon/parser/ast/expr.h:65-71](), [codon/parser/ast/expr.cpp:32-49]()

---

## Param Helper Class

The `Param` class represents function signature parameters, including their names, types, default values, and generic status.

```mermaid
classDiagram
    class Param {
        +string name
        +Expr* type
        +Expr* defaultValue
        +enum status
        +getName() string
        +getType() Expr*
        +getDefault() Expr*
        +isValue() bool
        +isGeneric() bool
        +isHiddenGeneric() bool
        +getNameWithStars() pair~int,string~
    }
    
    class ParamStatus {
        <<enumeration>>
        Value
        Generic
        HiddenGeneric
    }
    
    Param --> ParamStatus
    
    note for Param "Used for function parameters\nSupports generic type parameters"
```

**Sources:** [codon/parser/ast/expr.h:75-101](), [codon/parser/ast/expr.cpp:51-81]()

### Parameter Status

The `status` field determines how the parameter is treated:

- **Value** (0): Regular function parameter
- **Generic** (1): Generic type parameter (e.g., `T` in `def foo[T](x: T)`)
- **HiddenGeneric** (2): Implicitly generic parameter (detected from type annotations)

The constructor at [codon/parser/ast/expr.cpp:51-60]() automatically detects generic parameters by checking if the type expression matches `Type`, `Trait`, or `Static[T]`/`Literal[T]` patterns.

**Sources:** [codon/parser/ast/expr.h:79-95](), [codon/parser/ast/expr.cpp:51-60]()

---

## Literal Expression Nodes

### Literal Node Hierarchy

```mermaid
graph TB
    Expr["Expr (base)"]
    
    subgraph "Literal Expressions"
        NoneExpr["NoneExpr<br/>None values"]
        BoolExpr["BoolExpr<br/>True/False"]
        IntExpr["IntExpr<br/>Integer literals<br/>with optional suffix"]
        FloatExpr["FloatExpr<br/>Float literals<br/>with optional suffix"]
        StringExpr["StringExpr<br/>String literals<br/>with prefix support"]
    end
    
    Expr --> NoneExpr
    Expr --> BoolExpr
    Expr --> IntExpr
    Expr --> FloatExpr
    Expr --> StringExpr
    
    note1["Examples:<br/>None, True, 42,<br/>3.14, 'hello'"]
```

**Sources:** [codon/parser/ast/expr.h:103-215]()

### NoneExpr

Represents the `None` literal value. This is the simplest expression node with no additional fields.

**Sources:** [codon/parser/ast/expr.h:105-110](), [codon/parser/ast/expr.cpp:83-85]()

### BoolExpr

Represents boolean literals (`True` or `False`). Stores the boolean value internally.

```mermaid
classDiagram
    class BoolExpr {
        -bool value
        +getValue() bool
    }
```

**Sources:** [codon/parser/ast/expr.h:114-124](), [codon/parser/ast/expr.cpp:87-93]()

### IntExpr

Represents integer literals with optional suffixes (e.g., `123u`, `0b1010`). Supports binary, octal, decimal, and hexadecimal formats.

```mermaid
classDiagram
    class IntExpr {
        -string value
        -string suffix
        -optional~int64_t~ intValue
        +getValue() int64_t
        +hasStoredValue() bool
        +getRawData() pair~string,string~
    }
    
    note for IntExpr "Parses integers on construction\nSupports suffixes like 'u'\nHandles underscores in literals"
```

The `value` field stores the raw string representation (with underscores removed). The `intValue` field stores the parsed 64-bit integer value if it fits, otherwise it remains empty for large integers that require arbitrary precision handling during type checking.

**Sources:** [codon/parser/ast/expr.h:130-148](), [codon/parser/ast/expr.cpp:95-125]()

### FloatExpr

Represents floating-point literals with optional suffixes. Uses the fast_float library for efficient parsing.

```mermaid
classDiagram
    class FloatExpr {
        -string value
        -string suffix
        -optional~double~ floatValue
        +getValue() double
        +hasStoredValue() bool
        +getRawData() pair~string,string~
    }
    
    note for FloatExpr "Uses fast_float for parsing\nSupports scientific notation\nHandles suffixes for precision"
```

**Sources:** [codon/parser/ast/expr.h:154-172](), [codon/parser/ast/expr.cpp:127-157]()

### StringExpr

Represents string literals with support for prefixes (e.g., `s'ACGT'`), f-strings, and string concatenation. Complex structure for handling formatted strings.

```mermaid
classDiagram
    class StringExpr {
        -vector~String~ strings
        +getValue() string
        +isSimple() bool
    }
    
    class String {
        +string value
        +string prefix
        +Expr* expr
        +FormatSpec format
    }
    
    class FormatSpec {
        +string text
        +string conversion
        +string spec
    }
    
    StringExpr --> String
    String --> FormatSpec
    
    note for StringExpr "Supports f-strings and prefixes\nHandles string concatenation\nStores format specifications"
```

The `strings` vector can contain multiple string segments for concatenation and f-string interpolation. Each `String` can have an optional `expr` for f-string expressions and a `FormatSpec` for format specifications.

**Sources:** [codon/parser/ast/expr.h:177-215](), [codon/parser/ast/expr.cpp:159-183]()

---

## Identifier and Collection Nodes

### IdExpr

Represents identifier references to variables, functions, classes, or other named entities.

```mermaid
classDiagram
    class IdExpr {
        -string value
        +getValue() string
        -setValue(string)
    }
    
    note for IdExpr "Resolved during scoping phase\nCan refer to variables, functions, or types"
```

The `setValue` method is private and only accessible to `ScopingVisitor`, which resolves identifiers to their canonical names.

**Sources:** [codon/parser/ast/expr.h:218-232](), [codon/parser/ast/expr.cpp:185-190]()

### Collection Expression Nodes

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Collection Nodes"
        TupleExpr["TupleExpr<br/>(1, 2, 3)"]
        ListExpr["ListExpr<br/>[1, 2, 3]"]
        SetExpr["SetExpr<br/>{1, 2, 3}"]
        DictExpr["DictExpr<br/>{'a': 1, 'b': 2}"]
    end
    
    Items["Items&lt;Expr*&gt;<br/>mixin"]
    
    Expr --> TupleExpr
    Expr --> ListExpr
    Expr --> SetExpr
    Expr --> DictExpr
    
    TupleExpr -.implements.-> Items
    ListExpr -.implements.-> Items
    SetExpr -.implements.-> Items
    DictExpr -.implements.-> Items
    
    note1["All collection nodes inherit from Items<br/>which provides iteration over elements"]
```

**Sources:** [codon/parser/ast/expr.h:264-297]()

All collection nodes inherit from the `Items<Expr*>` mixin, which provides container functionality (iteration, indexing, size) for the vector of expression items. The `DictExpr` stores key-value pairs as `TupleExpr` nodes with exactly two elements.

**Sources:** [codon/parser/ast/expr.cpp:206-241]()

---

## Unpacking and Generator Expressions

### Star Expression Nodes

```mermaid
classDiagram
    class StarExpr {
        -Expr* expr
        +getExpr() Expr*
    }
    
    class KeywordStarExpr {
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for StarExpr "Used for unpacking: *args"
    note for KeywordStarExpr "Used for keyword unpacking: **kwargs"
```

**Sources:** [codon/parser/ast/expr.h:236-260](), [codon/parser/ast/expr.cpp:192-204]()

### GeneratorExpr

Represents generator expressions and comprehensions (list, set, dict, tuple). Contains a complex nested structure of for-loops and if-statements.

```mermaid
classDiagram
    class GeneratorExpr {
        -GeneratorKind kind
        -Stmt* loops
        +loopCount() int
        +getFinalSuite() Stmt*
        +getFinalExpr() Expr*
        -getFinalStmt() Stmt**
        -setFinalExpr(Expr*)
        -setFinalStmt(Stmt*)
    }
    
    class GeneratorKind {
        <<enumeration>>
        Generator
        ListGenerator
        SetGenerator
        TupleGenerator
        DictGenerator
    }
    
    GeneratorExpr --> GeneratorKind
    
    note for GeneratorExpr "Nested structure:<br/>ForStmt -> IfStmt -> ForStmt -> ...<br/>-> SuiteStmt(ExprStmt)"
```

The `loops` field contains a nested chain of `ForStmt` and `IfStmt` nodes, with the final expression stored in an `ExprStmt` at the deepest level. The constructor at [codon/parser/ast/expr.cpp:243-259]() builds this nested structure from a flat vector of loop/condition statements.

**Key Methods:**
- `loopCount()`: Counts the number of for-loops and if-conditions
- `getFinalExpr()`: Retrieves the expression being generated
- `formCompleteStmt()`: Constructs the nested statement structure

**Sources:** [codon/parser/ast/expr.h:302-334](), [codon/parser/ast/expr.cpp:243-330]()

---

## Operator Expression Nodes

### Operator Node Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Operator Expressions"
        UnaryExpr["UnaryExpr<br/>-x, not y"]
        BinaryExpr["BinaryExpr<br/>x + y, a and b"]
        ChainBinaryExpr["ChainBinaryExpr<br/>1 &lt; x &lt;= 10"]
        PipeExpr["PipeExpr<br/>a |> b ||> c"]
    end
    
    Expr --> UnaryExpr
    Expr --> BinaryExpr
    Expr --> ChainBinaryExpr
    Expr --> PipeExpr
```

**Sources:** [codon/parser/ast/expr.h:353-425]()

### UnaryExpr

Represents unary operators applied to a single operand.

```mermaid
classDiagram
    class UnaryExpr {
        -string op
        -Expr* expr
        +getOp() string
        +getExpr() Expr*
    }
    
    note for UnaryExpr "Operators: -, not, ~, +, etc."
```

**Sources:** [codon/parser/ast/expr.h:355-367](), [codon/parser/ast/expr.cpp:343-349]()

### BinaryExpr

Represents binary operators with left and right operands. Supports in-place operations (e.g., `+=`).

```mermaid
classDiagram
    class BinaryExpr {
        -string op
        -Expr* lexpr
        -Expr* rexpr
        -bool inPlace
        +getOp() string
        +getLhs() Expr*
        +getRhs() Expr*
        +isInPlace() bool
    }
    
    note for BinaryExpr "Operators: +, -, *, /, and, or, etc.<br/>inPlace flag for augmented assignment"
```

**Sources:** [codon/parser/ast/expr.h:372-390](), [codon/parser/ast/expr.cpp:351-360]()

### ChainBinaryExpr

Represents chained comparison operators (e.g., `a < b <= c`). Stores a vector of operator-expression pairs.

```mermaid
classDiagram
    class ChainBinaryExpr {
        -vector~pair~string,Expr*~~ exprs
    }
    
    note for ChainBinaryExpr "Example: 1 < x <= 10<br/>exprs: [('', 1), ('<', x), ('<=', 10)]"
```

**Sources:** [codon/parser/ast/expr.h:394-402](), [codon/parser/ast/expr.cpp:362-374]()

### PipeExpr

Represents pipeline operations with `|>` and `||>` operators. Used for function composition and parallel pipelines.

```mermaid
classDiagram
    class PipeExpr {
        -vector~Pipe~ items
        -vector~TypePtr~ inTypes
    }
    
    class Pipe {
        +string op
        +Expr* expr
    }
    
    PipeExpr --> Pipe
    
    note for PipeExpr "Operators: |> (sequential), ||> (parallel)<br/>inTypes tracks intermediate types"
```

The `inTypes` vector stores the type of each intermediate result in the pipeline, which is used during type checking to resolve partial applications.

**Sources:** [codon/parser/ast/expr.h:404-425](), [codon/parser/ast/expr.cpp:376-396]()

---

## Access and Call Expression Nodes

### Access Expression Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Access Expressions"
        IndexExpr["IndexExpr<br/>a[5], List[int]"]
        CallExpr["CallExpr<br/>foo(1, b=2)"]
        DotExpr["DotExpr<br/>obj.member"]
        SliceExpr["SliceExpr<br/>1:10:2"]
    end
    
    Expr --> IndexExpr
    Expr --> CallExpr
    Expr --> DotExpr
    Expr --> SliceExpr
```

**Sources:** [codon/parser/ast/expr.h:429-518]()

### IndexExpr

Represents indexing operations and generic type instantiation.

```mermaid
classDiagram
    class IndexExpr {
        -Expr* expr
        -Expr* index
        +getExpr() Expr*
        +getIndex() Expr*
    }
    
    note for IndexExpr "Used for both:<br/>- Element access: a[5]<br/>- Generic instantiation: List[int]"
```

**Sources:** [codon/parser/ast/expr.h:429-440](), [codon/parser/ast/expr.cpp:398-406]()

### CallExpr and CallArg

Represents function and method calls with positional and keyword arguments.

```mermaid
classDiagram
    class CallExpr {
        -Expr* expr
        -vector~CallArg~ items
        -bool ordered
        -bool partial
        +getExpr() Expr*
        +isOrdered() bool
        +isPartial() bool
    }
    
    class CallArg {
        +string name
        +Expr* value
        +getName() string
        +getExpr() Expr*
    }
    
    CallExpr --> CallArg
    
    note for CallExpr "ordered: args reordered by typechecker<br/>partial: partial application"
```

The `ordered` flag is set to `true` after the type checker reorders arguments to match the function signature. The `partial` flag indicates that the call is a partial application (some arguments are ellipsis).

**Sources:** [codon/parser/ast/expr.h:442-482](), [codon/parser/ast/expr.cpp:408-445]()

### DotExpr

Represents member access operations.

```mermaid
classDiagram
    class DotExpr {
        -Expr* expr
        -string member
        +getExpr() Expr*
        +getMember() string
    }
    
    note for DotExpr "Used for:<br/>- Attribute access<br/>- Method calls"
```

**Sources:** [codon/parser/ast/expr.h:486-499](), [codon/parser/ast/expr.cpp:447-454]()

### SliceExpr

Represents slice expressions used in indexing operations. Any component can be `nullptr` for partial slices.

```mermaid
classDiagram
    class SliceExpr {
        -Expr* start
        -Expr* stop
        -Expr* step
        +getStart() Expr*
        +getStop() Expr*
        +getStep() Expr*
    }
    
    note for SliceExpr "Examples:<br/>1:10:2 (all present)<br/>::  (all null)<br/>::-1 (only step)"
```

**Sources:** [codon/parser/ast/expr.h:505-518](), [codon/parser/ast/expr.cpp:456-466]()

---

## Special Expression Nodes

### Special Expression Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Special Expressions"
        EllipsisExpr["EllipsisExpr<br/>... (partial/pipe)"]
        LambdaExpr["LambdaExpr<br/>lambda x: x + 1"]
        YieldExpr["YieldExpr<br/>yield in generators"]
        AssignExpr["AssignExpr<br/>x := value"]
        RangeExpr["RangeExpr<br/>1 ... 10"]
        IfExpr["IfExpr<br/>a if cond else b"]
    end
    
    Expr --> EllipsisExpr
    Expr --> LambdaExpr
    Expr --> YieldExpr
    Expr --> AssignExpr
    Expr --> RangeExpr
    Expr --> IfExpr
```

**Sources:** [codon/parser/ast/expr.h:338-595]()

### EllipsisExpr

Represents ellipsis (`...`) with three different modes for different contexts.

```mermaid
classDiagram
    class EllipsisExpr {
        -EllipsisType mode
        +getMode() EllipsisType
        +isStandalone() bool
        +isPipe() bool
        +isPartial() bool
    }
    
    class EllipsisType {
        <<enumeration>>
        PIPE
        PARTIAL
        STANDALONE
    }
    
    EllipsisExpr --> EllipsisType
    
    note for EllipsisExpr "PIPE: placeholder in pipe expressions<br/>PARTIAL: partial application<br/>STANDALONE: general ellipsis"
```

**Sources:** [codon/parser/ast/expr.h:522-541](), [codon/parser/ast/expr.cpp:468-474]()

### LambdaExpr

Represents anonymous function expressions.

```mermaid
classDiagram
    class LambdaExpr {
        -vector~Param~ items
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for LambdaExpr "Syntax: lambda a, b: a + b<br/>items contains parameters<br/>expr is the body"
```

**Sources:** [codon/parser/ast/expr.h:545-555](), [codon/parser/ast/expr.cpp:476-486]()

### AssignExpr

Represents walrus operator (`:=`) for assignment within expressions.

```mermaid
classDiagram
    class AssignExpr {
        -Expr* var
        -Expr* expr
        +getVar() Expr*
        +getExpr() Expr*
    }
    
    note for AssignExpr "Syntax: x := value<br/>Allows assignment in expressions"
```

**Sources:** [codon/parser/ast/expr.h:568-579](), [codon/parser/ast/expr.cpp:492-500]()

### IfExpr

Represents ternary conditional expressions.

```mermaid
classDiagram
    class IfExpr {
        -Expr* cond
        -Expr* ifexpr
        -Expr* elsexpr
        +getCond() Expr*
        +getIf() Expr*
        +getElse() Expr*
    }
    
    note for IfExpr "Syntax: ifexpr if cond else elsexpr"
```

**Sources:** [codon/parser/ast/expr.h:338-351](), [codon/parser/ast/expr.cpp:332-341]()

### RangeExpr

Represents range expressions used exclusively in match-case statements.

```mermaid
classDiagram
    class RangeExpr {
        -Expr* start
        -Expr* stop
        +getStart() Expr*
        +getStop() Expr*
    }
    
    note for RangeExpr "Syntax: start ... stop<br/>Only used in match cases"
```

**Sources:** [codon/parser/ast/expr.h:584-595](), [codon/parser/ast/expr.cpp:502-510]()

### YieldExpr

Represents yield expressions in generator functions.

```mermaid
classDiagram
    class YieldExpr {
    }
    
    note for YieldExpr "Minimal node<br/>Indicates generator function"
```

**Sources:** [codon/parser/ast/expr.h:559-564](), [codon/parser/ast/expr.cpp:488-490]()

---

## Type-Checking Generated Expressions

These expression types are created during the type-checking phase and do not appear in the original parsed AST.

### StmtExpr

Represents a sequence of statements followed by an expression. Used to support short-circuit evaluation and deferred execution.

```mermaid
classDiagram
    class StmtExpr {
        -vector~Stmt*~ items
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for StmtExpr "Created during type-checking<br/>Statements execute only if expr evaluates<br/>Supports short-circuiting"
```

**Sources:** [codon/parser/ast/expr.h:603-615](), [codon/parser/ast/expr.cpp:512-533]()

### InstantiateExpr

Represents explicit type parameter instantiation for generic functions and classes.

```mermaid
classDiagram
    class InstantiateExpr {
        -Expr* expr
        -vector~Expr*~ items
        +getExpr() Expr*
    }
    
    note for InstantiateExpr "Created during type-checking<br/>Explicitly instantiates generics<br/>Example: foo[int, str](args)"
```

**Sources:** [codon/parser/ast/expr.h:619-631](), [codon/parser/ast/expr.cpp:535-545]()

---

## Expression Composition Patterns

### Visitor Pattern Implementation

All expression nodes implement the visitor pattern through the `ACCEPT` macro, which generates the necessary methods for double dispatch.

```mermaid
graph LR
    subgraph "Visitor Pattern"
        ASTVisitor["ASTVisitor<br/>(abstract)"]
        TypecheckVisitor["TypecheckVisitor"]
        TranslateVisitor["TranslateVisitor"]
        ScopingVisitor["ScopingVisitor"]
        
        ASTVisitor --> TypecheckVisitor
        ASTVisitor --> TranslateVisitor
        ASTVisitor --> ScopingVisitor
    end
    
    subgraph "Expression Nodes"
        Expr1["BinaryExpr::accept()"]
        Expr2["CallExpr::accept()"]
        Expr3["IdExpr::accept()"]
    end
    
    Expr1 -.calls.-> TypecheckVisitor
    Expr2 -.calls.-> TypecheckVisitor
    Expr3 -.calls.-> ScopingVisitor
    
    note1["Each node's accept() method<br/>calls visitor.visit(this)"]
```

**Sources:** [codon/parser/ast/expr.cpp:22-25](), [codon/parser/ast/expr.cpp:562-590]()

### Cloning and Transformation

Expressions support deep cloning with optional "clean" mode that resets type information and completion status.

```mermaid
graph TB
    Original["Original Expression<br/>(type set, done=true)"]
    Clone1["clone(false)<br/>Preserves type info"]
    Clone2["clone(true)<br/>Cleans type info"]
    
    Original --> Clone1
    Original --> Clone2
    
    Clone1Res["Cloned Expression<br/>(type preserved, done=true)"]
    Clone2Res["Cleaned Expression<br/>(type=nullptr, done=false)"]
    
    Clone1 --> Clone1Res
    Clone2 --> Clone2Res
```

Each expression node implements a copy constructor that takes a `bool clean` parameter. When `clean` is `true`, the `type` pointer is set to `nullptr` and `done` is set to `false`, creating a fresh expression ready for re-analysis.

**Sources:** [codon/parser/ast/expr.cpp:33-38]()

### Helper Functions

The `expr.cpp` file provides utility functions for expression analysis:

| Function | Purpose |
|----------|---------|
| `isId(Expr*, string)` | Checks if an expression is an `IdExpr` with a specific value |
| `getStaticGeneric(Expr*)` | Extracts static/literal type parameters from type expressions |

**Sources:** [codon/parser/ast/expr.cpp:547-558]()

### Expression Nesting Example

```mermaid
graph TB
    CallExpr["CallExpr<br/>foo(x + 1, y)"]
    FuncId["IdExpr<br/>'foo'"]
    Arg1["BinaryExpr<br/>x + 1"]
    Arg2["IdExpr<br/>'y'"]
    
    ArgX["IdExpr<br/>'x'"]
    ArgInt["IntExpr<br/>1"]
    
    CallExpr --> FuncId
    CallExpr --> Arg1
    CallExpr --> Arg2
    
    Arg1 --> ArgX
    Arg1 --> ArgInt
    
    note1["Expressions compose recursively<br/>CallExpr contains BinaryExpr<br/>BinaryExpr contains IdExpr and IntExpr"]
```

This diagram illustrates how expressions nest to form complex AST structures. The `CallExpr` contains multiple child expressions, including a `BinaryExpr` which itself contains two leaf expressions.

**Sources:** [codon/parser/ast/expr.h:1-639]()

---

## Complete Expression Node Taxonomy

```mermaid
graph TB
    Expr["Expr<br/>(base class)"]
    
    subgraph "Literals"
        L1["NoneExpr"]
        L2["BoolExpr"]
        L3["IntExpr"]
        L4["FloatExpr"]
        L5["StringExpr"]
    end
    
    subgraph "Identifiers"
        I1["IdExpr"]
    end
    
    subgraph "Collections"
        C1["TupleExpr"]
        C2["ListExpr"]
        C3["SetExpr"]
        C4["DictExpr"]
    end
    
    subgraph "Unpacking"
        U1["StarExpr"]
        U2["KeywordStarExpr"]
    end
    
    subgraph "Operators"
        O1["UnaryExpr"]
        O2["BinaryExpr"]
        O3["ChainBinaryExpr"]
        O4["PipeExpr"]
    end
    
    subgraph "Access"
        A1["IndexExpr"]
        A2["CallExpr"]
        A3["DotExpr"]
        A4["SliceExpr"]
    end
    
    subgraph "Control Flow"
        F1["IfExpr"]
        F2["GeneratorExpr"]
        F3["LambdaExpr"]
    end
    
    subgraph "Special"
        S1["EllipsisExpr"]
        S2["YieldExpr"]
        S3["AssignExpr"]
        S4["RangeExpr"]
    end
    
    subgraph "Type-Checking Generated"
        T1["StmtExpr"]
        T2["InstantiateExpr"]
    end
    
    Expr --> L1 & L2 & L3 & L4 & L5
    Expr --> I1
    Expr --> C1 & C2 & C3 & C4
    Expr --> U1 & U2
    Expr --> O1 & O2 & O3 & O4
    Expr --> A1 & A2 & A3 & A4
    Expr --> F1 & F2 & F3
    Expr --> S1 & S2 & S3 & S4
    Expr --> T1 & T2
```

**Sources:** [codon/parser/ast/expr.h:38-632](), [codon/parser/ast/expr.cpp:562-590]()

---

