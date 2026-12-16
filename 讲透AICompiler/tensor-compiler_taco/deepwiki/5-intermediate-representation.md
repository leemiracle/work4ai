<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 5 Intermediate Representation · fetched 2026-11-17 -->

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/ir/ir.h](include/taco/ir/ir.h)
- [include/taco/ir/ir_printer.h](include/taco/ir/ir_printer.h)
- [include/taco/ir/ir_rewriter.h](include/taco/ir/ir_rewriter.h)
- [include/taco/ir/ir_visitor.h](include/taco/ir/ir_visitor.h)
- [src/ir/ir.cpp](src/ir/ir.cpp)
- [src/ir/ir_printer.cpp](src/ir/ir_printer.cpp)
- [src/ir/ir_rewriter.cpp](src/ir/ir_rewriter.cpp)
- [src/ir/ir_visitor.cpp](src/ir/ir_visitor.cpp)

</details>



## Purpose and Scope

The Intermediate Representation (IR) system in TACO provides a structured way to represent computations in a form that's amenable to analysis, optimization, and code generation. It serves as the bridge between high-level tensor algebra expressions (defined in the [Index Notation](#3) system) and low-level executable code (produced by the [Code Generation](#6) system).

This document describes the architecture of TACO's IR system, including its class hierarchy, node types, and manipulation patterns.

## IR System Overview

TACO's IR is structured as a tree of nodes representing computations and control flow. IR nodes are used to express operations ranging from simple arithmetic to complex control structures and memory management.

```mermaid
graph TD
    subgraph "TACO Compilation Pipeline"
        IndexNotation["Index Notation"] --> Lowering["Lowering Process"]
        Lowering --> IR["Intermediate Representation"]
        IR --> CodeGen["Code Generation"]
        CodeGen --> ExecutableCode["Executable Code"]
    end
    
    subgraph "IR Components"
        IRNode["IRNode Base Class"]
        IRExpr["Expressions (Expr)"]
        IRStmt["Statements (Stmt)"]
        IRVisitors["IR Visitors/Rewriters"]
        
        IRNode --> IRExpr
        IRNode --> IRStmt
        IRNode --- IRVisitors
    end
```

Sources: [include/taco/ir/ir.h:87-106](), [src/ir/ir.cpp:9-16]()

## IR Class Hierarchy

The IR system is built around a core set of classes that define a tree-based representation of computations:

```mermaid
classDiagram
    IRNode <|-- BaseExprNode
    IRNode <|-- BaseStmtNode
    BaseExprNode <|-- ExprNode
    BaseStmtNode <|-- StmtNode
    
    IRHandle <|-- Expr
    IRHandle <|-- Stmt
    
    class IRNode {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class BaseExprNode {
        +Datatype type
    }
    
    class BaseStmtNode {
    }
    
    class ExprNode~T~ {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class StmtNode~T~ {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class IRHandle {
        +as~T~(): T*
        +accept(IRVisitorStrict)
    }
    
    class Expr {
        +type(): Datatype
    }
    
    class Stmt {
    }
```

Sources: [include/taco/ir/ir.h:87-203]()

### Key Classes

- **IRNode**: The abstract base class for all IR nodes
- **BaseExprNode**: Base class for expression nodes, which have a type
- **BaseStmtNode**: Base class for statement nodes
- **ExprNode<T>**: Template class for specific expression node types
- **StmtNode<T>**: Template class for specific statement node types
- **IRHandle**: Smart pointer for IR nodes with type checking
- **Expr**: Handle for expression nodes
- **Stmt**: Handle for statement nodes

## IR Node Types

TACO's IR system includes a comprehensive set of node types to represent various computations and operations.

### Expression Nodes

Expression nodes represent computations that produce values. They can be categorized into several groups:

```mermaid
graph TD
    Expr["Expr (Expression)"]
    
    subgraph "Literals and Variables"
        Literal["Literal (constants)"]
        Var["Var (variables)"]
    end
    
    subgraph "Arithmetic"
        Neg["Neg (negation)"]
        Sqrt["Sqrt (square root)"]
        Add["Add (addition)"]
        Sub["Sub (subtraction)"]
        Mul["Mul (multiplication)"]
        Div["Div (division)"]
        Rem["Rem (remainder)"]
        Min["Min (minimum)"]
        Max["Max (maximum)"]
    end
    
    subgraph "Logical and Bitwise"
        BitAnd["BitAnd (bitwise and)"]
        BitOr["BitOr (bitwise or)"]
        Eq["Eq (equality)"]
        Neq["Neq (inequality)"]
        Gt["Gt (greater than)"]
        Lt["Lt (less than)"]
        Gte["Gte (greater or equal)"]
        Lte["Lte (less or equal)"]
        And["And (logical and)"]
        Or["Or (logical or)"]
    end
    
    subgraph "Memory and Other"
        Cast["Cast (type casting)"]
        Call["Call (function call)"]
        Load["Load (array access)"]
        Malloc["Malloc (memory allocation)"]
        Sizeof["Sizeof (type size)"]
        GetProperty["GetProperty (tensor property)"]
    end
    
    Expr --> Literal
    Expr --> Var
    Expr --> Neg
    Expr --> Sqrt
    Expr --> Add
    Expr --> Sub
    Expr --> Mul
    Expr --> Div
    Expr --> Rem
    Expr --> Min
    Expr --> Max
    Expr --> BitAnd
    Expr --> BitOr
    Expr --> Eq
    Expr --> Neq
    Expr --> Gt
    Expr --> Lt
    Expr --> Gte
    Expr --> Lte
    Expr --> And
    Expr --> Or
    Expr --> Cast
    Expr --> Call
    Expr --> Load
    Expr --> Malloc
    Expr --> Sizeof
    Expr --> GetProperty
```

Sources: [include/taco/ir/ir.h:204-797](), [src/ir/ir.cpp:12-184](), [src/ir/ir.cpp:274-400]()

#### Common Expression Nodes

- **Literal**: Represents constant values of various types
- **Var**: Represents variables, which can be scalar or tensor
- **Add, Sub, Mul, Div**: Arithmetic operations
- **Eq, Neq, Gt, Lt, Gte, Lte**: Comparison operations
- **And, Or**: Logical operations
- **Load**: Array element access (`arr[loc]`)
- **Call**: Function call
- **GetProperty**: Access to tensor properties

### Statement Nodes

Statement nodes represent operations with side effects. They can be categorized as follows:

```mermaid
graph TD
    Stmt["Stmt (Statement)"]
    
    subgraph "Control Flow"
        IfThenElse["IfThenElse (conditional)"]
        Case["Case (multi-branch)"]
        Switch["Switch (switch statement)"]
        For["For (for loop)"]
        While["While (while loop)"]
    end
    
    subgraph "Variable Management"
        VarDecl["VarDecl (variable declaration)"]
        Assign["Assign (assignment)"]
    end
    
    subgraph "Memory Management"
        Store["Store (array store)"]
        Allocate["Allocate (memory allocation)"]
        Free["Free (memory deallocation)"]
    end
    
    subgraph "Structure"
        Block["Block (statement sequence)"]
        Scope["Scope (variable scope)"]
        Function["Function (function definition)"]
    end
    
    subgraph "Miscellaneous"
        Yield["Yield (result component)"]
        Comment["Comment (code comment)"]
        BlankLine["BlankLine (empty line)"]
        Continue["Continue (loop continue)"]
        Break["Break (loop break)"]
        Print["Print (debug print)"]
        Sort["Sort (sort operation)"]
    end
    
    Stmt --> IfThenElse
    Stmt --> Case
    Stmt --> Switch
    Stmt --> For
    Stmt --> While
    Stmt --> VarDecl
    Stmt --> Assign
    Stmt --> Store
    Stmt --> Allocate
    Stmt --> Free
    Stmt --> Block
    Stmt --> Scope
    Stmt --> Function
    Stmt --> Yield
    Stmt --> Comment
    Stmt --> BlankLine
    Stmt --> Continue
    Stmt --> Break
    Stmt --> Print
    Stmt --> Sort
```

Sources: [include/taco/ir/ir.h:546-767](), [src/ir/ir.cpp:546-852]()

#### Common Statement Nodes

- **Block**: Sequence of statements
- **IfThenElse**: Conditional statement
- **For, While**: Loop constructs
- **VarDecl**: Variable declaration
- **Assign**: Variable assignment
- **Store**: Array element assignment (`arr[loc] = data`)
- **Allocate, Free**: Memory management
- **Function**: Function definition
- **Comment, Print**: Debugging aids

## IR Node Creation

IR nodes are created using static `make` methods defined on each node type. These methods ensure proper initialization of the nodes.

### Example: Creating Expression Nodes

```cpp
// Create a literal with value 42
Expr lit = Literal::make(42);

// Create a variable 'x' of type Int32
Expr x = Var::make("x", Int32);

// Create an addition expression: x + 1
Expr add = Add::make(x, Literal::make(1));

// Create a greater-than comparison: x > 0
Expr gt = Gt::make(x, Literal::make(0));
```

Sources: [include/taco/ir/ir.h:210-217](), [include/taco/ir/ir.h:246-257](), [include/taco/ir/ir.h:297-304](), [include/taco/ir/ir.h:433-443]()

### Example: Creating Statement Nodes

```cpp
// Create a variable declaration: int x = 0
Stmt decl = VarDecl::make(x, Literal::make(0));

// Create an if statement: if (x > 0) { ... }
Stmt ifStmt = IfThenElse::make(gt, thenBlock);

// Create a for loop: for (int i = 0; i < n; i++) { ... }
Expr i = Var::make("i", Int32);
Stmt forLoop = For::make(i, Literal::make(0), n, Literal::make(1), loopBody);
```

Sources: [include/taco/ir/ir.h:677-684](), [include/taco/ir/ir.h:592-596](), [include/taco/ir/ir.h:628-641]()

## IR Manipulation

TACO provides several mechanisms for manipulating IR:

### The Visitor Pattern

TACO uses the visitor pattern to traverse and manipulate IR trees:

```mermaid
classDiagram
    class IRVisitorStrict {
        +visit(Literal*)
        +visit(Var*)
        +visit(Add*)
        +visit(For*)
        ...
    }
    
    class IRVisitor {
        +visit(Literal*)
        +visit(Var*)
        +visit(Add*)
        +visit(For*)
        ...
    }
    
    class IRPrinter {
        -ostream& stream
        -int indent
        +print(Stmt)
        ...
    }
    
    class IRRewriter {
        -Expr expr
        -Stmt stmt
        +rewrite(Expr): Expr
        +rewrite(Stmt): Stmt
        ...
    }
    
    IRVisitorStrict <|-- IRVisitor
    IRVisitor <|-- IRPrinter
    IRVisitorStrict <|-- IRRewriter
```

Sources: [include/taco/ir/ir_visitor.h:55-163](), [include/taco/ir/ir_printer.h:15-116](), [include/taco/ir/ir_rewriter.h:11-74]()

#### Key Visitor Classes

- **IRVisitorStrict**: Interface with visit methods for all node types
- **IRVisitor**: Default implementation that recursively visits child nodes
- **IRPrinter**: Visitor that prints IR to a stream
- **IRRewriter**: Visitor for transforming IR trees

### IR Printing

The `IRPrinter` class allows pretty-printing of IR for debugging purposes. It handles proper indentation, operator precedence, and can optionally colorize the output.

```cpp
// Print a statement to std::cout
IRPrinter printer(std::cout);
printer.print(stmt);
```

Sources: [src/ir/ir_printer.cpp:33-45](), [src/ir/ir_printer.cpp:47-59]()

### IR Rewriting

The `IRRewriter` class allows systematic transformation of IR trees. Subclasses can override the visit methods to implement specific transformations.

```cpp
// Rewrite an expression
IRRewriter rewriter;
Expr rewritten = rewriter.rewrite(expr);

// Rewrite a statement
Stmt rewritten = rewriter.rewrite(stmt);
```

Sources: [src/ir/ir_rewriter.cpp:16-40]()

## Integration in the Compilation Pipeline

In TACO's compilation pipeline, the IR system serves as a bridge between the high-level Index Notation representation and the low-level code generation:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Index as "Index Notation"
    participant Lower as "Lowering Process"
    participant IR as "IR System"
    participant CodeGen as "Code Generation"
    participant Exec as "Execution"
    
    User->>Index: Create tensor expressions
    Index->>Lower: Lower to concrete iteration
    Lower->>IR: Generate IR
    
    Note over IR: Represent computation in<br>target-independent form
    
    IR->>CodeGen: Generate target code
    CodeGen->>Exec: Compile and execute
```

Sources: [include/taco/ir/ir.h:87-106]()

### From Lowering to IR

The [Lowering Process](#4) translates high-level index notation into concrete IR constructs:
- Index variables become `For` loops
- Tensor accesses become `Load` and `Store` operations
- Expressions become IR expression trees

### From IR to Code

The [Code Generation](#6) system translates IR into executable code:
- IR nodes are visited and translated to corresponding code in the target language
- `IRPrinter` subclasses can generate C or CUDA code
- Memory management is handled appropriately for the target platform

## Conclusion

TACO's IR system provides a flexible and powerful intermediate representation for tensor computations. It bridges the gap between high-level tensor algebra expressions and low-level executable code, enabling various optimizations and supporting multiple target platforms.

The visitor-based design allows for easy traversal and manipulation of IR trees, making it straightforward to implement analysis, optimization, and code generation passes.

---

