<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/disasm/dis_binary_lift.py](example/disasm/dis_binary_lift.py)
- [example/disasm/dis_binary_lift_model_call.py](example/disasm/dis_binary_lift_model_call.py)
- [miasm/expression/expression.py](miasm/expression/expression.py)
- [test/analysis/data_flow.py](test/analysis/data_flow.py)
- [test/analysis/depgraph.py](test/analysis/depgraph.py)
- [test/analysis/unssa.py](test/analysis/unssa.py)
- [test/core/graph.py](test/core/graph.py)
- [test/expression/expression.py](test/expression/expression.py)
- [test/expression/simplifications.py](test/expression/simplifications.py)
- [test/ir/reduce_graph.py](test/ir/reduce_graph.py)

</details>



This document provides a detailed overview of the fundamental building blocks that form the foundation of the Miasm reverse engineering framework. These core components are essential for understanding how Miasm represents, manipulates, and analyzes binary code.

The core components covered in this document are:
- Expression System
- Intermediate Representation (IR) System
- Architecture Support
- Graph System

For information about Analysis Capabilities built on top of these components, see [Analysis Capabilities](#3). For details on the Emulation System that uses these core components, see [Emulation System](#4).

## Expression System Architecture

The Expression System is the cornerstone of Miasm, providing a unified way to represent operations, data, and control flow in binary code. Expressions are the atomic building blocks used throughout the framework.

```mermaid
classDiagram
    class Expr {
        +size: int
        +canonize()
        +visit()
        +replace_expr()
        +graph()
        +mask: ExprInt
    }
    
    class ExprId {
        +name: str
        +size: int
    }
    
    class ExprInt {
        +arg: int
        +size: int
    }
    
    class ExprMem {
        +ptr: Expr
        +size: int
    }
    
    class ExprOp {
        +op: str
        +args: list
    }
    
    class ExprAssign {
        +dst: Expr
        +src: Expr
    }
    
    class ExprCond {
        +cond: Expr
        +then_expr: Expr
        +else_expr: Expr
    }
    
    class ExprSlice {
        +arg: Expr
        +start: int
        +stop: int
    }
    
    class ExprCompose {
        +args: list
    }
    
    class ExprLoc {
        +loc_key: LocKey
        +size: int
    }
    
    Expr <|-- ExprId
    Expr <|-- ExprInt  
    Expr <|-- ExprMem
    Expr <|-- ExprOp
    Expr <|-- ExprAssign
    Expr <|-- ExprCond
    Expr <|-- ExprSlice
    Expr <|-- ExprCompose
    Expr <|-- ExprLoc
```

### Expression Base Class

The `Expr` class serves as the abstract base class for all expressions. It provides common methods and properties:

- `size`: Expression bit size
- `canonize()`: Convert expression to a canonical form
- `visit()`: Apply a callback function to the expression tree
- `replace_expr()`: Replace sub-expressions with new values
- `graph()`: Generate a graph representation of the expression

All expression types inherit from this base class and implement their specific behavior.

### Expression Types

Miasm defines several types of expressions to represent different aspects of binary code:

- **ExprId**: Represents identifiers such as registers or variables
- **ExprInt**: Represents constant integer values
- **ExprMem**: Represents memory accesses with a pointer expression
- **ExprOp**: Represents operations (arithmetic, logical, etc.) with operator and arguments
- **ExprAssign**: Represents assignments between expressions
- **ExprCond**: Represents conditional expressions (if-then-else)
- **ExprSlice**: Represents bit slicing of an expression
- **ExprCompose**: Represents composition of multiple expressions
- **ExprLoc**: Represents code locations or labels

### Expression Manipulation

Miasm provides several visitor classes to traverse and modify expressions:

- `ExprVisitorBase`: Base class for expression visitors
- `ExprVisitorCallbackTopToBottom`: Visits expressions from top to bottom
- `ExprVisitorCallbackBottomToTop`: Visits expressions from bottom to top
- `ExprWalkBase`: Walks through sub-expressions and calls a callback

These visitors facilitate complex expression analysis and transformations.

Sources: [miasm/expression/expression.py:466-741](miasm/expression/expression.py), [test/expression/expression.py:9-125](test/expression/expression.py), [test/expression/simplifications.py:9-16](test/expression/simplifications.py)

## Intermediate Representation (IR) System

The IR System provides a platform-independent representation of assembly code, building on top of the Expression System. It serves as a bridge between architecture-specific assembly code and architecture-agnostic analyses.

```mermaid
graph TD
    subgraph "IR Components"
        IRBlock["IRBlock<br>(Basic Block)"]
        AssignBlock["AssignBlock<br>(Instructions)"]
        IRCFG["IRCFG<br>(Control Flow Graph)"]
        Lifter["Lifter<br>(ASM to IR)"]
    end
    
    subgraph "Expression System"
        Expr["Expressions"]
    end
    
    subgraph "Architecture"
        Arch["Architecture"]
    end
    
    AssignBlock --> Expr
    IRBlock --> AssignBlock
    IRCFG --> IRBlock
    Lifter --> Arch
    Lifter --> IRCFG
    Lifter --> Expr
```

### IR Components

The IR system consists of several key components:

- **AssignBlock**: A collection of assignments (represented as `ExprAssign` instances) that occur simultaneously within a single atomic step of execution. This represents the effects of a single instruction.

- **IRBlock**: A sequence of `AssignBlock` instances that forms a basic block in the control flow. Each IRBlock has a location key and ends with a special assignment to `IRDst` that determines the next block to execute.

- **IRCFG (IR Control Flow Graph)**: A directed graph where nodes are IRBlocks and edges represent possible control flow between blocks. The IRCFG represents the full program or function being analyzed.

### Lifters

Lifters are responsible for converting architecture-specific assembly code into the architecture-independent IR representation. Different CPU architectures have specific lifter implementations that handle the semantics of each instruction.

Miasm provides two main types of lifters:

- **Lifter**: Basic lifter that converts assembly to equivalent IR
- **LifterModelCall**: Extended lifter that models function calls and returns

The IRs generated by lifters enable various analyses without requiring specific knowledge of the underlying architecture's assembly language.

Sources: [test/analysis/data_flow.py:42-55](test/analysis/data_flow.py), [test/ir/reduce_graph.py:87-100](test/ir/reduce_graph.py), [example/disasm/dis_binary_lift.py:28-39](example/disasm/dis_binary_lift.py), [example/disasm/dis_binary_lift_model_call.py:30-42](example/disasm/dis_binary_lift_model_call.py)

## Architecture Support

Miasm supports multiple CPU architectures through a modular design. Each architecture implements specific components to handle its instruction set and semantics.

```mermaid
graph TD
    subgraph "Architecture Support System"
        ArchBase["Base Architecture"]
        
        X86["x86/x86_64"]
        ARM["ARM/AArch64"]
        MIPS["MIPS32"]
        PPC["PowerPC"]
        MSP430["MSP430"]
        SH4["SH4"]
        MEP["MEP"]
        
        Disasm["Disassembler"]
        Sem["Instruction Semantics"]
        Regs["Register Definitions"]
    end
    
    ArchBase --> X86
    ArchBase --> ARM
    ArchBase --> MIPS
    ArchBase --> PPC
    ArchBase --> MSP430
    ArchBase --> SH4
    ArchBase --> MEP
    
    X86 --> Disasm
    X86 --> Sem
    X86 --> Regs
    
    ARM --> Disasm
    ARM --> Sem
    ARM --> Regs
    
    MIPS --> Disasm
    MIPS --> Sem
    MIPS --> Regs
```

### Architecture Components

Each supported architecture in Miasm implements the following components:

- **Register Definitions**: Specifications of all CPU registers, their sizes, and relationships
- **Instruction Semantics**: The behavior of each instruction expressed using the Expression System
- **Disassembler**: Converts binary code to assembly language representation
- **Lifter**: Converts assembly instructions to IR

These components allow Miasm to handle each architecture's specific details while providing a common interface for analysis.

### Lifters and Architecture

The architecture-specific lifters play a crucial role in converting assembly code to IR. They handle:

- Instruction decoding
- Semantic transformation (what each instruction does)
- Register and memory accesses
- Control flow modeling

This architecture-specific knowledge is encapsulated within the lifters, allowing higher-level analyses to be architecture-agnostic.

Sources: [test/analysis/data_flow.py:58-85](test/analysis/data_flow.py), [test/analysis/depgraph.py:75-106](test/analysis/depgraph.py), [test/ir/reduce_graph.py:54-84](test/ir/reduce_graph.py)

## Graph System

The Graph System provides data structures and algorithms for representing and analyzing various types of graphs, particularly control flow graphs and data dependency graphs.

```mermaid
classDiagram
    class DiGraph {
        +add_node(node)
        +add_edge(src, dst)
        +nodes()
        +edges()
        +predecessors(node)
        +successors(node)
        +compute_dominators(head)
        +compute_postdominators(head)
        +compute_natural_loops(head)
        +compute_immediate_dominators(head)
        +compute_dominance_frontier(head)
    }
    
    class DiGraphExpr {
        +node2str(node)
        +edge2str(nfrom, nto)
    }
    
    class MatchGraph {
        +match(graph)
    }
    
    class MatchGraphJoker {
        +name: str
        +restrict_in: bool
        +restrict_out: bool
        +filt: function
    }
    
    DiGraph <|-- DiGraphExpr
    DiGraph <|-- MatchGraph
```

### DiGraph

The `DiGraph` class is the foundational graph structure in Miasm. It provides methods for:

- Graph construction (adding nodes and edges)
- Graph traversal (getting predecessors and successors)
- Graph analysis algorithms (dominators, natural loops, etc.)

This versatile graph implementation is used throughout Miasm for representing various program structures.

### Specialized Graph Types

Miasm extends the basic DiGraph class for specific needs:

- **DiGraphExpr**: Specialized for visualizing Expression trees
- **MatchGraph**: Used for pattern matching in graphs
- **IRCFG**: Represents control flow in IR (extending DiGraph)

### Graph Algorithms

The Graph System implements several important graph algorithms for program analysis:

- **Dominators and Post-dominators**: Computing nodes that must be executed before/after other nodes
- **Immediate Dominators**: Finding the closest dominator for each node
- **Natural Loops**: Identifying loops in the control flow
- **Strongly Connected Components**: Finding mutually reachable nodes
- **Dominance Frontier**: Identifying nodes where dominance of one node ends

These algorithms enable various advanced program analyses, such as control flow analysis, loop detection, and data flow analysis.

Sources: [miasm/expression/expression.py:103-139](miasm/expression/expression.py), [test/core/graph.py:2-290](test/core/graph.py), [test/analysis/depgraph.py:108-176](test/analysis/depgraph.py)

## Expression Simplification

The Expression Simplification system works on top of the Expression System to transform and optimize expressions while preserving their semantic meaning.

```mermaid
graph TD
    subgraph "Expression Simplification System"
        ExprSimp["ExpressionSimplifier"]
        Passes["Simplification Passes"]
        Rules["Simplification Rules"]
    end
    
    subgraph "Expression System"
        Expr["Expressions"]
    end
    
    ExprSimp --> Passes
    Passes --> Rules
    ExprSimp --> Expr
    Rules --> Expr
```

### ExpressionSimplifier

The `ExpressionSimplifier` class provides a framework for applying various simplification strategies to expressions. It manages:

- Different simplification passes that can be enabled or disabled
- Application of simplification rules in a specific order
- Handling of expression transformations while maintaining semantics

### Simplification Rules

Miasm implements numerous simplification rules for different expression types and operations, including:

- Constant folding (evaluating operations on constants)
- Algebraic simplifications (e.g., `a+0 → a`, `a*1 → a`)
- Bit-level optimizations
- Conditional expression simplification
- Common subexpression detection

These simplifications help reduce the complexity of expressions, making subsequent analyses more efficient and accurate.

Sources: [test/expression/simplifications.py:9-875](test/expression/simplifications.py), [miasm/expression/expression.py:411-466](miasm/expression/expression.py)

## Integration Between Components

The core components of Miasm are designed to work together seamlessly, allowing for powerful binary analysis capabilities.

```mermaid
graph TD
    subgraph "Binary Analysis Flow"
        Binary["Binary File"]
        Assembly["Assembly Code"]
        IRblocks["IR Blocks"]
        IRCFG["IR CFG"]
        Analysis["Analyses"]
    end
    
    subgraph "Core Components"
        Arch["Architecture Support"]
        Expr["Expression System"]
        IR["IR System"]
        Graph["Graph System"]
    end
    
    Binary --> Assembly
    Assembly --> IRblocks
    IRblocks --> IRCFG
    IRCFG --> Analysis
    
    Arch --> Assembly
    Expr --> IRblocks
    IR --> IRCFG
    Graph --> IRCFG
    Graph --> Analysis
```

### Workflow Integration

A typical workflow in Miasm demonstrates the integration of core components:

1. **Binary Loading**: The binary file is loaded and architecture is detected
2. **Disassembly**: Architecture-specific code converts binary to assembly
3. **IR Lifting**: Assembly is transformed into IR using the appropriate lifter
4. **CFG Construction**: IR blocks are organized into a control flow graph
5. **Analysis**: Various analyses are performed on the IR CFG

Throughout this process, expressions represent the operations, data is manipulated through IR assignments, and graphs provide the structure for analysis.

### Component Interaction

- **Expression System + IR System**: Expressions form the building blocks of IR assignments and blocks
- **IR System + Architecture Support**: Architecture-specific lifters create architecture-independent IR
- **IR System + Graph System**: IR blocks become nodes in control flow graphs
- **Expression System + Graph System**: Expressions can be visualized as graphs for complex analysis

This deep integration allows Miasm to handle complex binary analysis tasks while maintaining a clean separation of concerns.

Sources: [example/disasm/dis_binary_lift.py:28-39](example/disasm/dis_binary_lift.py), [example/disasm/dis_binary_lift_model_call.py:30-42](example/disasm/dis_binary_lift_model_call.py)

## Summary

The core components of Miasm provide the foundation for its binary analysis capabilities:

- **Expression System**: Represents operations and data in a unified way
- **IR System**: Provides an architecture-independent representation of code
- **Architecture Support**: Handles architecture-specific details and lifting
- **Graph System**: Enables the representation and analysis of program structure

These components are designed to work together seamlessly, with clean interfaces between them. This modular design makes Miasm both powerful and extensible, allowing for a wide range of binary analysis applications.

Understanding these core components is essential for effectively using Miasm for reverse engineering and developing new analyses on top of the framework.

---

