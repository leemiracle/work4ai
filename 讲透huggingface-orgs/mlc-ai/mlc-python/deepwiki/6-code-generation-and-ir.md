<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 6 Code Generation and IR · fetched 2026-11-18 -->

# Code Generation and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/dep_graph.h](cpp/dep_graph.h)
- [include/mlc/printer/ast.h](include/mlc/printer/ast.h)
- [include/mlc/printer/ir_printer.h](include/mlc/printer/ir_printer.h)
- [python/mlc/__init__.py](python/mlc/__init__.py)
- [python/mlc/core/__init__.py](python/mlc/core/__init__.py)
- [python/mlc/core/dep_graph.py](python/mlc/core/dep_graph.py)
- [python/mlc/printer/ast.py](python/mlc/printer/ast.py)
- [python/mlc/printer/ir_printer.py](python/mlc/printer/ir_printer.py)
- [tests/python/test_core_dep_graph.py](tests/python/test_core_dep_graph.py)
- [tests/python/test_printer_ir_printer.py](tests/python/test_printer_ir_printer.py)

</details>



This document provides an overview of the code generation and intermediate representation (IR) system in MLC Python. This system enables representation, manipulation, and generation of code through structured abstractions, facilitating the conversion between MLC's internal data representations and human-readable Python code.

For more detailed information about specific components of this system, see:
- [IR Printer](#6.1) - Details about the IR printer implementation
- [AST Representation](#6.2) - Explanation of the Abstract Syntax Tree system
- [Dependency Graph](#6.3) - Documentation of computational graphs

## System Architecture

The Code Generation and IR system consists of three primary components that work together to represent code and its execution flow:

```mermaid
graph TD
    subgraph "AST Representation"
        NodeObj["Node (NodeObj)"]
        ExprObj["Expr (ExprObj)"]
        StmtObj["Stmt (StmtObj)"]
        LiteralObj["Literal (LiteralObj)"]
        IdObj["Id (IdObj)"]
        CallObj["Call (CallObj)"]
    end
    
    subgraph "IR Printer"
        IRPrinterObj["IRPrinter (IRPrinterObj)"]
        VarInfoObj["VarInfo (VarInfoObj)"]
        DefaultFrameObj["DefaultFrame (DefaultFrameObj)"]
        ToPythonFunc["to_python() function"]
    end
    
    subgraph "Dependency Graph"
        DepGraphObj["DepGraph (DepGraphObj)"]
        DepNodeObj["DepNode (DepNodeObj)"]
        GraphOps["Node Operations\n(insert, erase, replace)"]
    end
    
    IRPrinterObj -->|"generates"| NodeObj
    IRPrinterObj -->|"tracks variables"| VarInfoObj
    IRPrinterObj -->|"uses frames"| DefaultFrameObj
    ToPythonFunc -->|"uses"| IRPrinterObj
    
    NodeObj -->|"base for"| ExprObj
    NodeObj -->|"base for"| StmtObj
    ExprObj -->|"base for"| LiteralObj
    ExprObj -->|"base for"| IdObj
    ExprObj -->|"base for"| CallObj
    
    DepGraphObj -->|"contains"| DepNodeObj
    DepGraphObj -->|"provides"| GraphOps
    
    DepGraphObj -.->|"can generate code via"| IRPrinterObj
```

Sources: [include/mlc/printer/ast.h:20-67](include/mlc/printer/ast.h:20-67), [include/mlc/printer/ir_printer.h:42-201](include/mlc/printer/ir_printer.h:42-201), [python/mlc/core/dep_graph.py:13-40](python/mlc/core/dep_graph.py:13-40)

## AST Representation

The Abstract Syntax Tree (AST) system provides a structured representation of Python code elements. The AST is built from a hierarchy of node classes:

```mermaid
classDiagram
    class NodeObj {
        +source_paths: List~ObjectPath~
        +ToPython(cfg: PrinterConfig): String
    }
    
    class ExprObj {
        +Attr(name: String): Expr
        +Index(idx: List~Expr~): Expr
        +Call(args: List~Expr~): Expr
    }
    
    class StmtObj {
        +comment: Optional~String~
    }
    
    class LiteralObj {
        +value: Any
    }
    
    class IdObj {
        +name: String
    }
    
    class CallObj {
        +callee: Expr
        +args: List~Expr~
        +kwargs_keys: List~String~
        +kwargs_values: List~Expr~
    }
    
    class AssignObj {
        +lhs: Expr
        +rhs: Optional~Expr~
        +annotation: Optional~Expr~
    }
    
    NodeObj <|-- ExprObj
    NodeObj <|-- StmtObj
    ExprObj <|-- LiteralObj
    ExprObj <|-- IdObj
    ExprObj <|-- CallObj
    StmtObj <|-- AssignObj
```

Sources: [include/mlc/printer/ast.h:50-779](include/mlc/printer/ast.h:50-779), [python/mlc/printer/ast.py:20-375](python/mlc/printer/ast.py:20-375)

### Key AST Node Types

| Category | Class | Description |
|----------|-------|-------------|
| Base | `Node` | Base class for all AST nodes with path tracking |
| Expressions | `Expr` | Base expression class with operator overloads |
| | `Literal` | Constants (int, string, boolean, None) |
| | `Id` | Variable/identifier references |
| | `Call` | Function/method calls |
| | `Operation` | Arithmetic and logical operations |
| Statements | `Stmt` | Base statement class |
| | `Assign` | Assignment statements |
| | `If` | Conditional statements |
| | `For` | Looping constructs |
| | `Return` | Function return statements |
| Containers | `StmtBlock` | Block of statements |
| | `List` | List expressions |
| | `Dict` | Dictionary expressions |

Sources: [include/mlc/printer/ast.h:168-489](include/mlc/printer/ast.h:168-489), [python/mlc/printer/ast.py:156-248](python/mlc/printer/ast.py:156-248)

## IR Printer

The IR Printer system converts MLC objects to Python code by generating and manipulating AST nodes. It manages variable naming, scoping, and code generation through a frame-based system.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ToPython as "to_python()"
    participant IRPrinter as "IRPrinterObj"
    participant Frame as "DefaultFrame"
    participant AST as "AST Nodes"
    
    Client->>ToPython: Call to_python(obj, cfg)
    ToPython->>IRPrinter: Create printer
    ToPython->>Frame: Create DefaultFrame
    ToPython->>IRPrinter: printer.frame_push(frame)
    ToPython->>IRPrinter: Lib.IRPrint(obj, printer, path)
    
    loop Object Processing
        IRPrinter->>AST: Create AST nodes
        IRPrinter->>IRPrinter: Track variables with var_def()
        IRPrinter->>IRPrinter: Generate unique variable names
    end
    
    ToPython->>IRPrinter: printer.frame_pop()
    ToPython->>AST: ret.ToPython(cfg)
    AST->>ToPython: Return Python code string
    ToPython->>Client: Return formatted code
```

Sources: [include/mlc/printer/ir_printer.h:180-225](include/mlc/printer/ir_printer.h:180-225), [python/mlc/printer/ir_printer.py:62-132](python/mlc/printer/ir_printer.py:62-132)

### Key IR Printer Components

| Component | Purpose |
|-----------|---------|
| `IRPrinter` | Main class that converts objects to AST |
| `VarInfo` | Stores variable information and creator functions |
| `DefaultFrame` | Maintains a scope for variable definitions |
| `to_python()` | Helper function that uses IRPrinter to generate code |
| Variable tracking | Mechanisms to ensure unique, consistent variable names |

Sources: [include/mlc/printer/ir_printer.h:10-178](include/mlc/printer/ir_printer.h:10-178), [python/mlc/printer/ir_printer.py:42-115](python/mlc/printer/ir_printer.py:42-115)

### Variable Management Process

The IRPrinter tracks variables through:

1. **Variable Definition**: When variables are encountered, they are registered with:
   - A unique name (derived from name hints)
   - A creator function to generate the variable's code

2. **Name Management**: The system ensures variables have unique names by:
   - Tracking already defined names
   - Adding suffixes to create unique identifiers
   - Optionally including memory addresses for disambiguation

3. **Scoping**: Variables are tracked within frames to ensure proper scoping:
   - Each frame maintains its own set of variables
   - Variables are removed when their frame is popped

Sources: [include/mlc/printer/ir_printer.h:54-126](include/mlc/printer/ir_printer.h:54-126), [tests/python/test_printer_ir_printer.py:82-107](tests/python/test_printer_ir_printer.py:82-107)

## Dependency Graph

The Dependency Graph system represents computational flows as interconnected nodes with input and output variables. This enables analysis and manipulation of computation sequences.

```mermaid
graph TD
    subgraph "DepGraph Structure"
        HeadNode["Head Node (inputs)"]
        Node1["DepNode 1"]
        Node2["DepNode 2"]
        Node3["DepNode 3"]
        
        VarA["Variable A"]
        VarB["Variable B"]
        VarC["Variable C"]
        VarD["Variable D"]
    end
    
    HeadNode -->|"produces"| VarA
    VarA -->|"consumed by"| Node1
    Node1 -->|"produces"| VarB
    VarB -->|"consumed by"| Node2
    Node2 -->|"produces"| VarC
    VarC -->|"consumed by"| Node3
    Node3 -->|"produces"| VarD
    
    HeadNode -->|"next"| Node1
    Node1 -->|"next"| Node2
    Node2 -->|"next"| Node3
    
    Node1 -->|"prev"| HeadNode
    Node2 -->|"prev"| Node1
    Node3 -->|"prev"| Node2
```

Sources: [python/mlc/core/dep_graph.py:13-92](python/mlc/core/dep_graph.py:13-92), [cpp/dep_graph.h:15-425](cpp/dep_graph.h:15-425)

### Key Dependency Graph Components

| Component | Purpose |
|-----------|---------|
| `DepGraph` | Main class representing the computational graph |
| `DepNode` | Nodes in the graph with input/output variables |
| `from_stmts()` | Static method to create a graph from statements |
| `create_node()` | Creates a new node (not yet linked to graph) |
| `insert_before()` | Inserts a node before another node |
| `insert_after()` | Inserts a node after another node |
| `erase_node()` | Removes a node from the graph |
| `replace()` | Replaces a node with another node |

Sources: [python/mlc/core/dep_graph.py:30-92](python/mlc/core/dep_graph.py:30-92), [cpp/dep_graph.h:116-294](cpp/dep_graph.h:116-294)

### Graph Operations

The DepGraph provides sophisticated operations to manipulate computational flows:

1. **Node Creation**: Create new computation nodes that consume and produce variables
2. **Node Insertion**: Insert nodes at specific points in the computation sequence
3. **Node Removal**: Remove nodes that are no longer needed (only if their outputs aren't consumed)
4. **Node Replacement**: Replace nodes with modified alternatives while maintaining dependencies

The system maintains consistency by tracking:
- Variable producers (which node creates each variable)
- Variable consumers (which nodes use each variable)
- Node ordering through a doubly-linked list structure

Sources: [cpp/dep_graph.h:116-213](cpp/dep_graph.h:116-213), [tests/python/test_core_dep_graph.py:85-107](tests/python/test_core_dep_graph.py:85-107)

## Integration with the Overall System

The Code Generation and IR system serves several key roles in the MLC Python architecture:

```mermaid
graph TD
    subgraph "Python Interface Layer"
        DataClasses["Dataclasses System"]
        TensorAPI["Tensor API"]
    end
    
    subgraph "Code Generation and IR"
        AST["AST Representation"]
        IRPrinter["IR Printer"]
        DepGraph["Dependency Graph"]
    end
    
    subgraph "Core Layer"
        TypeSystem["Dynamic Type System"]
        Objects["Object System"]
    end
    
    DataClasses -->|"generates code via"| IRPrinter
    TensorAPI -->|"represents computations with"| DepGraph
    DepGraph -->|"produces code via"| IRPrinter
    IRPrinter -->|"generates AST with"| AST
    AST -->|"leverages"| Objects
    DepGraph -->|"leverages"| Objects
```

Sources: [python/mlc/__init__.py:1-26](python/mlc/__init__.py:1-26), [python/mlc/core/__init__.py:1-12](python/mlc/core/__init__.py:1-12)

## Usage Examples

### Code Generation Example

```python
from mlc.printer import to_python
from mlc.printer.ast import Id, Literal, Call

# Create AST nodes
x = Id("x")
y = Id("y")
add_call = Call(Id("add"), [x, y])

# Generate Python code
code = to_python(add_call)  # Outputs: "add(x, y)"
```

### Dependency Graph Example

```python
from mlc import DepGraph
from mlc.testing.toy_ir import Var, Assign, Add

# Create variables
a = Var("a")
b = Var("b")
c = Var("c")

# Create statements
stmt1 = Assign(lhs=b, rhs=a)
stmt2 = Assign(lhs=c, rhs=Add(b, a))

# Create dependency graph
graph = DepGraph.from_stmts(
    input_vars=[a],
    stmts=[stmt1, stmt2],
    stmt_to_inputs=lambda s: s.args,
    stmt_to_outputs=lambda s: s.outs
)

# Add a new computation
d = Var("d")
new_stmt = Assign(lhs=d, rhs=c)
new_node = graph.create_node(new_stmt)
graph.insert_after(graph.get_node_from_stmt(stmt2), new_node)
```

Sources: [tests/python/test_printer_ir_printer.py:32-51](tests/python/test_printer_ir_printer.py:32-51), [tests/python/test_core_dep_graph.py:34-45](tests/python/test_core_dep_graph.py:34-45)

---

