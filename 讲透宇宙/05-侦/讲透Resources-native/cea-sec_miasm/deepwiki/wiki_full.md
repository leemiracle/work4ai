# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/actions/install/action.yml](.github/actions/install/action.yml)
- [.github/actions/install/install.sh](.github/actions/install/install.sh)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [example/disasm/full.py](example/disasm/full.py)
- [example/expression/asm_to_ir.py](example/expression/asm_to_ir.py)
- [example/expression/constant_propagation.py](example/expression/constant_propagation.py)
- [example/expression/get_read_write.py](example/expression/get_read_write.py)
- [example/expression/graph_dataflow.py](example/expression/graph_dataflow.py)
- [example/symbol_exec/depgraph.py](example/symbol_exec/depgraph.py)
- [miasm/jitter/jitcore_cc_base.py](miasm/jitter/jitcore_cc_base.py)
- [miasm/jitter/jitcore_gcc.py](miasm/jitter/jitcore_gcc.py)
- [miasm/jitter/jitcore_llvm.py](miasm/jitter/jitcore_llvm.py)
- [optional_requirements.txt](optional_requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/test_all.py](test/test_all.py)

</details>



Miasm is a free and open-source (GPLv2) reverse engineering framework designed to analyze, modify, and generate binary programs. This document provides a high-level overview of the framework's architecture, core components, and capabilities. For more detailed information about specific components, please refer to their dedicated pages in this wiki.

## What is Miasm?

Miasm is a Python-based framework that provides tools for binary analysis, including:

- Disassembly and assembly for multiple architectures (x86, ARM, MIPS, etc.)
- An intermediate representation (IR) for architecture-independent analysis
- Symbolic execution for program analysis without actual execution
- Emulation through Just-In-Time (JIT) compilation
- Binary file format handling (PE, ELF)
- Expression simplification for automated de-obfuscation

The framework is modular and extensible, allowing for integration with other tools like IDA Pro or Z3.

Sources: [README.md:12-24](), [setup.py:315-352]()

## System Architecture

Miasm's architecture consists of several interconnected components organized in a layered approach:

```mermaid
graph TD
    subgraph "Core Components"
        ExprSystem["Expression System"]
        IRSystem["Intermediate Representation"]
        ArchSupport["Architecture Support"]
        GraphSystem["Graph System"]
    end
    
    subgraph "Analysis Layer"
        DFA["Data Flow Analysis"]
        DepGraph["Dependency Graph"]
        SymbExec["Symbolic Execution"]
        DSE["Dynamic Symbolic Execution"]
        ExpSimp["Expression Simplification"]
    end
    
    subgraph "Emulation Layer"
        JITCompile["JIT Compilation"]
        Sandbox["Sandbox Environment"]
        APISim["API Simulation"]
    end
    
    subgraph "Integration Layer"
        IDA["IDA Pro Integration"]
        BinLoad["Binary Loaders"]
        Z3Trans["Z3/SMT2 Translation"]
    end
    
    ExprSystem --> IRSystem
    ArchSupport --> IRSystem
    GraphSystem --> IRSystem
    
    IRSystem --> DFA
    IRSystem --> DepGraph
    IRSystem --> SymbExec
    
    ExprSystem --> ExpSimp
    ExpSimp --> SymbExec
    ExpSimp --> DSE
    
    IRSystem --> JITCompile
    IRSystem --> Sandbox
    JITCompile --> Sandbox
    APISim --> Sandbox
    
    SymbExec --> Z3Trans
    DSE --> Z3Trans
```

The architecture follows a layered design where each component builds upon the lower layers to provide more sophisticated functionality.

Sources: [README.md:506-510](), [test_all.py:310-340]()

## Core Components

### Expression System

The expression system is Miasm's foundation, representing assembly operations as expressions that can be manipulated and analyzed. It provides a hierarchy of expression types to represent various assembly constructs.

```mermaid
classDiagram
    class Expr {
        +size: int
        +canonize()
        +visit()
        +replace_expr()
        +graph()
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
    
    Expr <|-- ExprId
    Expr <|-- ExprInt  
    Expr <|-- ExprMem
    Expr <|-- ExprOp
    Expr <|-- ExprAssign
    Expr <|-- ExprCond
```

This class hierarchy allows representation of:
- Registers and variables (`ExprId`)
- Immediate values (`ExprInt`)
- Memory accesses (`ExprMem`)
- Operations (`ExprOp`)
- Assignments (`ExprAssign`)
- Conditional expressions (`ExprCond`)

Sources: [test_all.py:324-340](), [example/expression/get_read_write.py:1-36]()

### Intermediate Representation (IR)

Miasm translates assembly instructions into an intermediate representation that's easier to analyze. The IR consists of:

- **IRBlock**: Contains a sequence of assignment blocks at a given location
- **AssignBlock**: A set of assignments representing the effects of an instruction
- **IRCFG**: A control-flow graph of IR blocks

```mermaid
graph TD
    subgraph "IR Structure"
        IRCFG["IRCFG (IR Control Flow Graph)"]
        IRBlock["IRBlock (Block of IR Instructions)"]
        AssignBlock["AssignBlock (Instruction Effects)"]
        Expr["Expressions (Register/Memory/Operations)"]
    end
    
    IRCFG -->|"contains"| IRBlock
    IRBlock -->|"contains"| AssignBlock
    AssignBlock -->|"contains"| Expr
    
    subgraph "IR Transformations"
        SSA["SSA Form (Static Single Assignment)"]
        DeadRemoval["Dead Code Elimination"]
        ConstProp["Constant Propagation"]
        IRSimplifier["IR Simplification"]
    end
    
    IRCFG -->|"transformed by"| SSA
    IRCFG -->|"simplified by"| DeadRemoval
    IRCFG -->|"optimized by"| ConstProp
    IRCFG -->|"simplified by"| IRSimplifier
```

This representation abstracts away architecture-specific details, allowing analysis to be performed independent of the original architecture.

Sources: [test_all.py:347-357](), [example/expression/asm_to_ir.py:1-65]()

### Architecture Support

Miasm supports multiple CPU architectures through modules that handle architecture-specific details:

```mermaid
graph TD
    subgraph "Architecture Components" 
        DisEngine["Disassembly Engine"]
        AsmEngine["Assembly Engine"]
        Lifter["IR Lifter"]
        Semantics["Instruction Semantics"]
    end
    
    subgraph "Supported Architectures"
        X86["x86/x86_64"]
        ARM["ARM/AArch64"]
        MIPS["MIPS32"]
        PPC["PowerPC"]
        MSP430["MSP430"]
        SH4["SH4"]
        MEP["MEP"]
    end
    
    X86 --- DisEngine
    X86 --- AsmEngine
    X86 --- Lifter
    X86 --- Semantics
    
    ARM --- DisEngine
    ARM --- AsmEngine
    ARM --- Lifter
    ARM --- Semantics
    
    MIPS --- DisEngine
    MIPS --- AsmEngine
    MIPS --- Lifter
    MIPS --- Semantics
    
    PPC --- DisEngine
    PPC --- AsmEngine
    PPC --- Lifter
    PPC --- Semantics
    
    MSP430 --- DisEngine
    MSP430 --- AsmEngine
    MSP430 --- Lifter
    MSP430 --- Semantics
    
    SH4 --- DisEngine
    SH4 --- AsmEngine
    SH4 --- Lifter
    SH4 --- Semantics
    
    MEP --- DisEngine
    MEP --- AsmEngine
    MEP --- Lifter
    MEP --- Semantics
```

Each architecture implements:
- A disassembly engine for converting binary to assembly
- An assembly engine for converting assembly to binary
- An IR lifter for translating instructions to IR
- Instruction semantics that define how instructions affect the system state

Sources: [setup.py:132-154](), [test_all.py:55-67](), [test_all.py:854-858]()

## Analysis Capabilities

### Data Flow Analysis

Miasm provides tools for analyzing how data flows through a program:

- **Reaching definitions**: Determines which definitions reach a given point
- **Def-use chains**: Tracks where variables are defined and used
- **Dependency graph**: Visualizes dependencies between variables

Sources: [example/expression/graph_dataflow.py:1-168](), [example/disasm/full.py:266-268]()

### Symbolic Execution

Miasm's symbolic execution engine (`SymbolicExecutionEngine`) analyzes program behavior by tracking symbolic values through execution paths:

```python
# Initialize the symbolic execution engine
from miasm.ir.symbexec import SymbolicExecutionEngine
sb = SymbolicExecutionEngine(lifter)

# Run symbolic execution starting from a specific address
symbolic_pc = sb.run_at(ircfg, 0)
```

This allows exploring multiple execution paths and reasoning about program behavior without executing it directly.

Sources: [README.md:283-306]()

### Dynamic Symbolic Execution (DSE)

DSE combines concrete execution with symbolic analysis for more effective path exploration. It uses actual execution traces to guide symbolic analysis, making it more efficient for complex programs.

Sources: [test_all.py:387-391](), [README.md:393-501]()

### Expression Simplification

Miasm includes an expression simplifier (`ExpressionSimplifier`) that applies transformation rules to reduce the complexity of expressions. This is particularly useful for deobfuscation and making analysis results more readable.

Sources: [test_all.py:334-340]()

## Emulation System

### JIT Compilation

Miasm supports multiple JIT (Just-In-Time) compilation backends that translate IR to executable code:

```mermaid
graph TD
    subgraph "JIT System"
        IR["IR Code"]
        JitCore["JitCore (Base Class)"]
        
        JitCoreLLVM["JitCore_LLVM"]
        JitCoreGCC["JitCore_Gcc"]
        JitCorePython["JitCore_Python"]
        
        JittedFunc["Jitted Functions"]
    end
    
    IR -->|"translated by"| JitCore
    JitCore --> JitCoreLLVM
    JitCore --> JitCoreGCC
    JitCore --> JitCorePython
    
    JitCoreLLVM -->|"generates"| JittedFunc
    JitCoreGCC -->|"generates"| JittedFunc
    JitCorePython -->|"generates"| JittedFunc
```

Each backend offers different trade-offs between performance and portability:
- **LLVM**: Highest performance, requires LLVM
- **GCC**: Good performance, requires GCC
- **Python**: Lower performance but highest portability

Sources: [miasm/jitter/jitcore_cc_base.py:1-128](), [miasm/jitter/jitcore_gcc.py:1-142](), [miasm/jitter/jitcore_llvm.py:1-145]()

### Sandbox Environment

The sandbox provides a controlled environment for executing code, including:

- Memory management
- CPU state tracking
- API call simulation
- Exception handling

```python
# Initialize the JIT engine with a sandbox
jitter = machine.jitter(loc_db, jit_type="llvm")
jitter.init_stack()

# Add code to emulate
jitter.vm.add_memory_page(0x40000000, PAGE_READ | PAGE_WRITE, code)

# Run the code
jitter.init_run(0x40000000)
jitter.continue_run()
```

This allows safe analysis of potentially malicious code by controlling its execution environment.

Sources: [README.md:159-268](), [test_all.py:466-479]()

## Binary Handling

### Container and Binary Streams

Miasm uses the `Container` class to abstract binary file handling, supporting multiple formats (PE, ELF, raw binary):

```python
# Load a binary file
with open("binary.bin", "rb") as fstream:
    cont = Container.from_stream(fstream, loc_db)

# Access the binary stream
bs = cont.bin_stream
```

The `BinStream` class provides methods for reading from binary data at specific offsets.

Sources: [example/disasm/full.py:79-97]()

### PE/ELF Loading

Miasm can load, parse, and modify PE and ELF files, which allows analyzing Windows and Unix binaries.

Sources: [README.md:19]()

## Integration with External Tools

### IDA Pro Integration

Miasm integrates with IDA Pro, allowing users to leverage Miasm's analysis capabilities within the IDA interface.

Sources: [README.md:570-578]()

### Z3/SMT2 Integration

For constraint solving, Miasm interfaces with Z3 and other SMT solvers:

```python
# Using Z3 with Miasm for constraint solving
from miasm.ir.translators import z3_expr
z3_solver = z3_expr.TranslatorZ3()
z3_expr = z3_solver.from_expr(miasm_expr)
```

This enables more powerful analyses, especially for symbolic execution and path exploration.

Sources: [test_all.py:354-357]()

## Typical Workflow

A typical Miasm workflow involves:

1. Loading a binary file using `Container`
2. Disassembling code using the appropriate architecture's disassembly engine
3. Lifting assembly to IR using the architecture's lifter
4. Performing analysis on the IR (symbolic execution, data flow analysis, etc.)
5. Optionally, emulating the code using the JIT system

```mermaid
graph LR
    BinFile["Binary File"] -->|"loaded by"| Container
    Container -->|"disassembled by"| Machine["Machine (Arch)"]
    Machine -->|"produces"| AsmCFG["Assembly CFG"]
    AsmCFG -->|"lifted by"| Lifter
    Lifter -->|"produces"| IRCFG["IR CFG"]
    
    IRCFG -->|"analyzed by"| SymbExec["Symbolic Execution"]
    IRCFG -->|"analyzed by"| DataFlow["Data Flow Analysis"]
    IRCFG -->|"analyzed by"| DepGraph["Dependency Graph"]
    
    IRCFG -->|"compiled by"| JIT["JIT Compiler"]
    JIT -->|"executed by"| Sandbox
```

This workflow combines static analysis (disassembly, IR analysis) with dynamic analysis (emulation) to provide a comprehensive understanding of the binary being analyzed.

Sources: [example/disasm/full.py:1-320](), [README.md:48-501]()

## Installation and Requirements

### Software Requirements

- Python (2.7 or 3.6+)
- python-pyparsing
- python-dev

Optional dependencies:
- GCC or LLVM (for JIT compilation)
- Z3 (for constraint solving)
- pycparser (for C parsing)

Sources: [README.md:534-541](), [requirements.txt:1-4](), [optional_requirements.txt:1-4]()

### Installation

```bash
git clone https://github.com/cea-sec/miasm
cd miasm
python setup.py build
python setup.py install
```

Sources: [README.md:558-563](), [setup.py:1-436]()

## Testing

Miasm includes a comprehensive test suite covering all aspects of the framework:

```bash
cd miasm/test
python test_all.py
```

The test suite is organized into categories (regression, architecture, examples, etc.) that can be tested individually.

Sources: [test_all.py:1-1207](), [.github/workflows/tests.yml:1-109](), [.travis.yml:1-44](), [.appveyor.yml:1-38]()

---

# Page: Core Components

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

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/expression.py](miasm/expression/expression.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [test/expression/expression.py](test/expression/expression.py)
- [test/expression/simplifications.py](test/expression/simplifications.py)

</details>



The Expression System is the foundation of Miasm that provides a unified way to symbolically represent and manipulate machine code operations. It defines a hierarchy of expression classes that can be combined to model CPU operations, registers, memory accesses, and control flow - forming the basis for all analysis capabilities in the framework.

## Overview

The Expression System allows Miasm to represent assembly instructions and their semantics as manipulable expression objects. These expressions can be:

- Combined to form more complex operations
- Simplified using expression rewriting rules
- Traversed and analyzed using visitor patterns
- Used by other components like the IR System, symbolic execution engines, and more

For information about how expressions are lifted to platform-independent representations, see [Intermediate Representation (IR)](#2.2).

```mermaid
classDiagram
    class Expr {
        +size: int
        +canonize()
        +visit()
        +replace_expr()
        +graph()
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
    
    Expr <|-- ExprId
    Expr <|-- ExprInt  
    Expr <|-- ExprMem
    Expr <|-- ExprOp
    Expr <|-- ExprAssign
    Expr <|-- ExprCond
    Expr <|-- ExprSlice
    Expr <|-- ExprCompose
```

Sources: [miasm/expression/expression.py:466-740](). This diagram shows the expression class hierarchy with the base `Expr` class and its various subclasses.

## Expression Types

The Miasm Expression System defines several types of expressions to represent different aspects of machine code:

| Expression Type | Description | Example |
|----------------|-------------|---------|
| `ExprId` | Identifier (variables, registers) | `EAX`, `ESP` |
| `ExprInt` | Integer constant | `0x1234` |
| `ExprMem` | Memory access | `@32[EAX + 0x10]` |
| `ExprOp` | Operation | `EAX + 0x10` |
| `ExprAssign` | Assignment | `EAX = EBX` |
| `ExprCond` | Conditional | `EAX ? EBX : ECX` |
| `ExprSlice` | Bit extraction | `EAX[0:8]` |
| `ExprCompose` | Concatenation | `EAX[0:16] . EBX[0:16]` |

Sources: [miasm/expression/expression.py:742-936](). These classes all inherit from the base `Expr` class.

### Base Expression Class

All expressions inherit from the base `Expr` class, which provides common functionality:

```mermaid
classDiagram
    class Expr {
        +size: int
        +canonize() Expr
        +replace_expr(dict) Expr
        +visit(callback) Expr
        +get_r(mem_read, cst_read) set
        +get_w() set
        +is_int(), is_id(), is_mem(), is_op() bool
        +graph() DiGraph
    }
```

Sources: [miasm/expression/expression.py:466-740](). The base class defines common methods used by all expressions.

### Integer and Identifier Expressions

Integer constants and identifiers (like registers) are the most basic expressions:

```mermaid
flowchart TD
    subgraph "Basic Expressions"
        ExprInt["ExprInt - Constants"]
        ExprId["ExprId - Identifiers"]
        ExprLoc["ExprLoc - Code Locations"]
    end

    subgraph "Examples"
        Int42["ExprInt(0x42, 32)"]
        IdEAX["ExprId('EAX', 32)"]
        LocMain["ExprLoc(loc_key_main, 32)"]
    end

    ExprInt --> Int42
    ExprId --> IdEAX
    ExprLoc --> LocMain
```

Sources: [miasm/expression/expression.py:742-812](). Integer expressions store a numeric value and size, while identifiers store a name and size.

### Complex Expressions

More complex expressions like memory accesses, operations, and conditions are built from simpler expressions:

```mermaid
flowchart TD
    subgraph "Memory Access"
        ExprMem["ExprMem(ptr, size)"]
    end

    subgraph "Operations"
        ExprOp["ExprOp(op, *args)"]
        ExprCond["ExprCond(cond, src1, src2)"]
        ExprSlice["ExprSlice(arg, start, stop)"]
        ExprCompose["ExprCompose(*args)"]
    end

    subgraph "Examples"
        MemEx["@32[EAX + 0x10]"]
        OpEx["EAX + EBX * 4"]
        CondEx["ZF ? EAX : EBX"]
        SliceEx["EAX[0:8]"]
        CompEx["EAX[0:16] . EBX[16:32]"]
    end

    ExprMem --> MemEx
    ExprOp --> OpEx
    ExprCond --> CondEx
    ExprSlice --> SliceEx
    ExprCompose --> CompEx
```

Sources: [miasm/expression/expression.py:884-980](). Complex expressions compose simpler expressions to represent more complex operations.

### Assignment Expression

Assignments represent operations that update values:

```mermaid
flowchart LR
    ExprAssign["ExprAssign(dst, src)"]
    Example["EAX = EBX + 1"]
    
    ExprAssign --> Example
```

Sources: [miasm/expression/expression.py:931-986](). Assignment expressions connect a destination with a source expression.

## Expression Creation and Manipulation

### Creating Expressions

Expressions are created by instantiating the appropriate class:

```
# Creating an ExprId for a register
eax = ExprId('EAX', 32)

# Creating an integer constant
const = ExprInt(0x42, 32)

# Creating a memory access
mem = ExprMem(eax + const, 32)

# Creating an operation
op = ExprOp('+', eax, const)

# Creating an assignment
assign = ExprAssign(eax, op)
```

Sources: [miasm/expression/expression.py:742-986](), [test/expression/expression.py:1-125]().

### Expression Operators

The Expression System supports Python operators for easier expression creation:

| Python Operator | Expression Equivalent | Example |
|-----------------|----------------------|---------|
| `+` | `ExprOp('+', a, b)` | `a + b` |
| `-` | `ExprOp('-', a)` or `ExprOp('+', a, ExprOp('-', b))` | `-a` or `a - b` |
| `*` | `ExprOp('*', a, b)` | `a * b` |
| `/` | `ExprOp('/', a, b)` | `a / b` |
| `%` | `ExprOp('%', a, b)` | `a % b` |
| `&` | `ExprOp('&', a, b)` | `a & b` |
| <code>&#124;</code> | <code>ExprOp('&#124;', a, b)</code> | <code>a &#124; b</code> |
| `^` | `ExprOp('^', a, b)` | `a ^ b` |
| `<<` | `ExprOp('<<', a, b)` | `a << b` |
| `>>` | `ExprOp('>>', a, b)` | `a >> b` |
| `[start:stop]` | `ExprSlice(a, start, stop)` | `a[start:stop]` |

Sources: [miasm/expression/expression.py:566-613](). These operator overloads make it more natural to build complex expressions.

### Manipulating Expressions

The Expression System provides several methods to manipulate expressions:

```mermaid
flowchart LR
    subgraph "Expression Manipulation"
        Replace["replace_expr(dict)"]
        Canonize["canonize()"]
        Visit["visit(callback)"]
        GetRW["get_r() / get_w()"]
    end

    subgraph "Description"
        ReplaceDesc["Replace sub-expressions"]
        CanonizeDesc["Normalize expression form"]
        VisitDesc["Traverse and transform"]
        GetRWDesc["Get read/written expressions"]
    end

    Replace --> ReplaceDesc
    Canonize --> CanonizeDesc
    Visit --> VisitDesc
    GetRW --> GetRWDesc
```

Sources: [miasm/expression/expression.py:614-740](). These methods allow for transformation, analysis, and normalization of expressions.

## Expression Simplification

A key feature of the Expression System is the ability to simplify expressions through various rewriting rules.

```mermaid
flowchart TD
    subgraph "Simplification System"
        ExprSimp["ExpressionSimplifier"]
        Commons["Common Simplifications"]
        Cond["Conditional Simplifications"]
        Explicit["Explicit Simplifications"]
    end

    subgraph "Examples"
        Ex1["a + 0 → a"]
        Ex2["a - a → 0"]
        Ex3["a ? b : b → b"]
        Ex4["a | a → a"]
    end

    ExprSimp --> Commons
    ExprSimp --> Cond
    ExprSimp --> Explicit
    Commons --> Ex1
    Commons --> Ex2
    Cond --> Ex3
    Commons --> Ex4
```

Sources: [miasm/expression/simplifications.py:1-202](), [miasm/expression/simplifications_common.py:1-159]().

### Simplification Passes

The Expression System defines several simplification passes:

| Pass Type | Description | Examples |
|-----------|-------------|---------|
| Common | Basic simplifications, constant folding | `a + 0 → a`, `a & 0 → 0` |
| Heavy | More complex optimizations | Various context-specific rules |
| Conditional | Simplifications for comparison operations | `a == a → True` |
| Explicit | Converting high-level ops to explicit computation | `FLAG_ADD_CF → explicit carry flag calculation` |

Sources: [miasm/expression/simplifications.py:38-125](), [miasm/expression/simplifications_common.py:14-396](), [miasm/expression/simplifications_explicit.py:1-160]().

### Using the Simplifier

```
# Get the default simplifier with common passes enabled
from miasm.expression.simplifications import expr_simp

# Simplify an expression
simplified = expr_simp(complex_expression)

# Create a custom simplifier with specific passes
custom_simp = ExpressionSimplifier()
custom_simp.enable_passes(ExpressionSimplifier.PASS_COND)

# Apply custom simplifier
result = custom_simp(expression)
```

Sources: [miasm/expression/simplifications.py:192-202](), [test/expression/simplifications.py:861-873]().

## Expression Visitors

The Visitor pattern is extensively used to traverse and transform expressions.

```mermaid
classDiagram
    class ExprWalkBase {
        +visit(expr, *args, **kwargs)
    }
    
    class ExprVisitorBase {
        +visit(expr, *args, **kwargs)
    }
    
    class ExprVisitorCallbackTopToBottom {
        +visit(expr, *args, **kwargs)
    }
    
    class ExprVisitorCallbackBottomToTop {
        +visit(expr, *args, **kwargs)
    }
    
    ExprWalkBase <|-- ExprWalk
    ExprVisitorBase <|-- ExprVisitorCallbackTopToBottom
    ExprVisitorBase <|-- ExprVisitorCallbackBottomToTop
    ExprVisitorCallbackBottomToTop <|-- ExprVisitorCanonize
```

Sources: [miasm/expression/expression.py:208-463](). Visitors provide a way to traverse expression trees and perform operations on them.

### Visitor Types

| Visitor Type | Description |
|--------------|-------------|
| `ExprWalkBase` | Base visitor that walks through expressions |
| `ExprWalk` | Visitor with caching to avoid revisiting nodes |
| `ExprGetR` | Extract identifiers and memory accesses used by an expression |
| `ExprVisitorBase` | Base class for rebuilding expressions by visiting sub-expressions |
| `ExprVisitorCallbackTopToBottom` | Apply callback from root to leaves |
| `ExprVisitorCallbackBottomToTop` | Apply callback from leaves to root |
| `ExprVisitorCanonize` | Canonize expressions to a standard form |

Sources: [miasm/expression/expression.py:208-463](). Different visitor types support different traversal strategies and operations.

### Using Visitors

```
# Get all expressions read by an expression
reads = expr.get_r()

# Get all expressions written by an expression
writes = expr.get_w()

# Apply a transformation to all sub-expressions
def my_callback(expr):
    # Transform expr
    return transformed_expr

result = expr.visit(my_callback)
```

Sources: [miasm/expression/expression.py:614-740](), [test/expression/expression.py:77-105]().

## Integration with Other Systems

The Expression System is the foundation for many other components in Miasm:

```mermaid
flowchart TD
    ExprSys["Expression System"]
    IR["Intermediate Representation"]
    SymbExec["Symbolic Execution"]
    DSE["Dynamic Symbolic Execution"]
    DepGraph["Dependency Graph"]
    
    ExprSys --> IR
    ExprSys --> SymbExec
    ExprSys --> DSE
    ExprSys --> DepGraph
```

Sources: [miasm/analysis/dse.py:1-249](), [miasm/analysis/depgraph.py:1-85]().

### Intermediate Representation

The IR system uses expressions to represent the semantics of instructions in a platform-independent way.

### Symbolic Execution

The symbolic execution engine manipulates expressions to track the symbolic state of the program.

### Dynamic Symbolic Execution

DSE combines concrete execution with symbolic expressions to explore program paths.

### Dependency Graph

The dependency graph system uses expressions to track data dependencies between program elements.

## Example Usage

Here's a simple example of using the Expression System to model and simplify an arithmetic operation:

```python
# Create expressions for registers and constants
eax = ExprId('EAX', 32)
ebx = ExprId('EBX', 32)
ecx = ExprId('ECX', 32)
const = ExprInt(0, 32)

# Build a complex expression: (EAX + EBX) - EBX + (ECX * 0)
expr = (eax + ebx) - ebx + (ecx * const)

# Simplify the expression
result = expr_simp(expr)
# Result will be 'EAX' as simplification rules apply:
# (EAX + EBX) - EBX = EAX
# ECX * 0 = 0
# EAX + 0 = EAX
```

Sources: [test/expression/simplifications.py:123-127]().

## Conclusion

The Expression System is the core foundation of Miasm, providing a flexible and powerful way to represent and manipulate assembly operations as symbolic expressions. It enables all the higher-level analysis capabilities of the framework, from intermediate representation to symbolic execution and beyond.

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ir/lift.ipynb](doc/ir/lift.ipynb)
- [doc/locationdb/locationdb.ipynb](doc/locationdb/locationdb.ipynb)
- [example/disasm/dis_binary.py](example/disasm/dis_binary.py)
- [miasm/analysis/data_flow.py](miasm/analysis/data_flow.py)
- [miasm/arch/mep/regs.py](miasm/arch/mep/regs.py)
- [miasm/arch/x86/sem.py](miasm/arch/x86/sem.py)
- [miasm/loader/pe.py](miasm/loader/pe.py)
- [test/analysis/data_flow.py](test/analysis/data_flow.py)
- [test/analysis/depgraph.py](test/analysis/depgraph.py)
- [test/arch/mep/ir/test_loadstore.py](test/arch/mep/ir/test_loadstore.py)
- [test/core/sembuilder.py](test/core/sembuilder.py)
- [test/ir/reduce_graph.py](test/ir/reduce_graph.py)

</details>



## Overview

The Intermediate Representation (IR) is a core component of the Miasm reverse engineering framework. It provides a platform-independent representation of assembly code which serves as the foundation for various analyses, transformations, and emulation capabilities. The IR system bridges the gap between native assembly instructions and a more abstract, analyzable representation that captures their semantics.

The IR system in Miasm abstracts away architecture-specific details, allowing analysis algorithms to be implemented once and used across different processor architectures. For information about the Expression System that forms the foundation of IR, see [Expression System](#2.1).

## Key Concepts

The Miasm IR system follows a hierarchical structure, with each level representing a different abstraction:

1. **IRCFG (IR Control Flow Graph)**: Represents the control flow between code blocks
2. **IRBlock**: Represents a single basic block containing a sequence of statements
3. **AssignBlock**: Contains parallel assignments that represent instruction side effects
4. **Expressions**: The actual values and operations used in assignments

```mermaid
classDiagram
    class IRCFG {
        +loc_db: LocationDB
        +blocks: Dict[LocKey, IRBlock]
        +add_irblock(irblock)
        +add_uniq_edge(src, dst)
    }
    class IRBlock {
        +loc_key: LocKey
        +assignblks: List[AssignBlock]
        +dst: Expr
        +get_rw()
    }
    class AssignBlock {
        +assignments: Dict[Expr, Expr]
        +instr
        +get_r()
        +get_w()
    }
    class Expression {
        +size: int
        +replace_expr()
        +visit()
    }
    
    IRCFG "1" *-- "many" IRBlock: contains
    IRBlock "1" *-- "many" AssignBlock: contains
    AssignBlock "1" *-- "many" Expression: uses
```

Sources: [miasm/ir/ir.py](https://github.com/cea-sec/miasm/blob/master/miasm/ir/ir.py), [miasm/analysis/data_flow.py:8-18]()

## Relationship to Assembly

The translation from assembly instructions to IR involves these mappings:

```mermaid
graph TD
    subgraph "Assembly Representation"
        AsmCFG["AsmCFG (Control Flow Graph)"]
        BasicBlock["Basic Block (sequence of instructions)"]
        Instruction["Assembly Instruction"]
    end
    
    subgraph "Intermediate Representation"
        IRCFG["IRCFG (IR Control Flow Graph)"]
        IRBlock["IRBlock (sequence of AssignBlocks)"]
        AssignBlock["AssignBlock (parallel assignments)"]
    end
    
    AsmCFG --> IRCFG["Lifter translates to"]
    BasicBlock --> IRBlock["Lifter translates to"]
    Instruction --> AssignBlock["Lifter translates to"]
    
    style AsmCFG fill:white,stroke:black
    style BasicBlock fill:white,stroke:black
    style Instruction fill:white,stroke:black
    style IRCFG fill:white,stroke:black
    style IRBlock fill:white,stroke:black
    style AssignBlock fill:white,stroke:black
```

Sources: [doc/ir/lift.ipynb:7-16]()

## IR Structure in Detail

### IRCFG

The IR Control Flow Graph (IRCFG) represents the entire program structure in IR form. It consists of:

- A collection of IRBlocks, indexed by their location keys
- Edges representing control flow between blocks
- Methods for adding blocks and edges, and analyzing the control flow

### IRBlock

An IRBlock represents a basic block in IR form. It has:

- A location key (LocKey) that uniquely identifies it
- A sequence of AssignBlocks that represent the instructions in the block
- A destination expression (typically IRDst) that determines the next block

### AssignBlock

An AssignBlock represents the side effects of an instruction as a set of parallel assignments. Key characteristics:

- Assignments are executed simultaneously (not sequentially)
- Contains a dictionary mapping destination expressions to source expressions
- May be linked to the original instruction that generated it
- Can compute read/write information for data flow analysis

```python
# Example of an IR translation for "MOV EAX, EBX" in x86:
# AssignBlock: {EAX = EBX}

# Example of an IR translation for "ADD EAX, EBX" in x86:
# AssignBlock: {
#   EAX = EAX + EBX,
#   zf = (EAX + EBX == 0),
#   of = (... overflow logic ...),
#   cf = (... carry logic ...)
# }
```

Sources: [miasm/ir/ir.py](https://github.com/cea-sec/miasm/blob/master/miasm/ir/ir.py), [doc/ir/lift.ipynb:13-16]()

## Lifting Process

The process of converting assembly code to IR is called "lifting" and is performed by architecture-specific lifters:

```mermaid
flowchart TD
    subgraph "Assembly Input"
        A1["Binary File"] --> A2["Machine Code"]
        A2 --> A3["Disassembled Assembly"]
        A3 --> A4["AsmCFG"]
    end

    subgraph "Lifting Process"
        B1["Architecture Lifter"]
        B2["Instruction Semantics"]
    end

    subgraph "IR Output"
        C1["IRCFG"]
        C2["IRBlocks"]
        C3["AssignBlocks"]
    end

    A4 --> B1
    B2 --> B1
    B1 --> C1
    C1 --- C2
    C2 --- C3

    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style A4 fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
```

The lifting process involves several steps:

1. **Disassembly**: The binary is first disassembled into an AsmCFG (Assembly Control Flow Graph)
2. **Semantic Translation**: Each assembly instruction is translated into its semantic effects using expression objects
3. **IR Construction**: The semantic effects are organized into IRBlocks and AssignBlocks

Different architectures have their own lifters that implement the specific translation rules for that architecture.

Sources: [example/disasm/dis_binary.py](), [miasm/arch/x86/sem.py]()

## Example IR Translation

Let's look at some examples of how assembly instructions are translated to IR:

| Assembly Instruction | IR Representation (AssignBlock) |
|----------------------|--------------------------------|
| `MOV EAX, EBX`       | `{EAX = EBX}` |
| `ADD EAX, 1`         | `{EAX = EAX + 0x1, zf = (EAX + 0x1 == 0), cf = (... carry logic ...), ... other flags ...}` |
| `JZ label`           | `{IRDst = zf?(ExprLoc(label_loc_key, 32), ExprLoc(next_loc_key, 32))}` |

The IR captures not only the main operation but also all side effects, such as flag updates.

Sources: [miasm/arch/x86/sem.py:419-424](), [doc/ir/lift.ipynb]()

## IR Analysis

The IR is designed to facilitate various types of analysis:

### Data Flow Analysis

```mermaid
graph TD
    subgraph "IR Components"
        A1["IRCFG"] --> A2["IRBlocks"]
        A2 --> A3["AssignBlocks"]
        A3 --> A4["Assignments"]
    end
    
    subgraph "Data Flow Analysis"
        B1["Reaching Definitions"]
        B2["Definition-Use Chains"]
        B3["Dead Code Elimination"]
    end
    
    A4 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> A2

    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style A4 fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
```

Miasm provides several data flow analysis capabilities:

1. **ReachingDefinitions**: Determines which definitions of variables can reach specific points in the program
2. **DiGraphDefUse**: Builds a dependency graph showing relationships between definitions and uses
3. **DeadRemoval**: Eliminates code that doesn't contribute to the program's observable behavior

Sources: [miasm/analysis/data_flow.py:20-396]()

### Control Flow Transformations

The IR can be simplified through various control flow transformations:

1. **merge_blocks**: Combines sequential blocks to reduce graph complexity
2. **remove_empty_assignblks**: Eliminates empty blocks that don't perform any operations

These transformations help simplify the IR for better analysis and visualization.

Sources: [miasm/analysis/data_flow.py:586-663](), [test/ir/reduce_graph.py]()

## IR and LocationDB Integration

The IR system is tightly integrated with Miasm's LocationDB system:

```mermaid
graph TD
    subgraph "LocationDB System"
        LocDB["LocationDB"]
        LocKey["LocKey Objects"]
        Names["Symbol Names"]
        Offsets["Memory Offsets"]
    end
    
    subgraph "IR System"
        IRCFG["IRCFG"]
        IRBlock["IRBlocks"]
        ExprLoc["ExprLoc Expressions"]
    end
    
    LocDB --> LocKey
    LocKey --> Names
    LocKey --> Offsets
    
    LocKey --> IRBlock
    IRBlock --> IRCFG
    LocKey --> ExprLoc
    ExprLoc --> IRCFG

    style LocDB fill:white,stroke:black
    style LocKey fill:white,stroke:black
    style Names fill:white,stroke:black
    style Offsets fill:white,stroke:black
    style IRCFG fill:white,stroke:black
    style IRBlock fill:white,stroke:black
    style ExprLoc fill:white,stroke:black
```

Key aspects of this integration:

1. Each IRBlock is identified by a LocKey from the LocationDB
2. ExprLoc expressions are used to reference locations in the control flow
3. The IRDst expression typically contains ExprLoc values to specify the next block
4. Adding symbolic names to locations in the LocationDB improves IR readability

Sources: [doc/locationdb/locationdb.ipynb](), [test/ir/reduce_graph.py:25-41]()

## Applications of IR

The IR serves as a foundation for many of Miasm's advanced capabilities:

1. **Symbolic Execution**: The IR allows instructions to be executed symbolically, tracking constraints and possible values
2. **Emulation**: The IR can be translated to executable code via JIT compilation
3. **Static Analysis**: The IR enables sophisticated static analyses like taint tracking and vulnerability identification
4. **Program Transformation**: The IR can be modified to implement program transformations like instrumentation or optimization

Sources: [test/analysis/depgraph.py](), [miasm/analysis/data_flow.py]()

## IR vs Assembly Representation

|  | Assembly Representation | Intermediate Representation |
|--|-------------------------|------------------------------|
| **Structure** | Linear sequence of instructions | Graph of blocks with parallel assignments |
| **Semantics** | Implicit side effects | Explicit representation of all effects |
| **Analysis** | Architecture-specific | Architecture-independent |
| **Modification** | Difficult to modify precisely | Easy to transform and optimize |
| **Control Flow** | Implicit through jumps | Explicit through graph structure |
| **Granularity** | Instruction-level | Effect-level |

Sources: [doc/ir/lift.ipynb]()

## Conclusion

The Intermediate Representation in Miasm provides a powerful abstraction layer that captures the semantics of assembly instructions in a form amenable to analysis and transformation. By lifting code to IR, Miasm enables a wide range of architecture-independent analyses while preserving the full behavior of the original program.

The IR system's integration with the Expression system and LocationDB creates a comprehensive framework for program analysis and manipulation, serving as a foundation for Miasm's more advanced capabilities.

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/arch/aarch64/arch.py](miasm/arch/aarch64/arch.py)
- [miasm/arch/aarch64/regs.py](miasm/arch/aarch64/regs.py)
- [miasm/arch/arm/arch.py](miasm/arch/arm/arch.py)
- [miasm/arch/mep/arch.py](miasm/arch/mep/arch.py)
- [miasm/arch/mips32/arch.py](miasm/arch/mips32/arch.py)
- [miasm/arch/msp430/arch.py](miasm/arch/msp430/arch.py)
- [miasm/arch/ppc/arch.py](miasm/arch/ppc/arch.py)
- [miasm/arch/sh4/arch.py](miasm/arch/sh4/arch.py)
- [miasm/arch/x86/arch.py](miasm/arch/x86/arch.py)
- [miasm/core/asmblock.py](miasm/core/asmblock.py)
- [miasm/core/cpu.py](miasm/core/cpu.py)
- [test/arch/aarch64/arch.py](test/arch/aarch64/arch.py)
- [test/arch/arm/arch.py](test/arch/arm/arch.py)
- [test/arch/mips32/arch.py](test/arch/mips32/arch.py)
- [test/arch/msp430/arch.py](test/arch/msp430/arch.py)
- [test/arch/sh4/arch.py](test/arch/sh4/arch.py)
- [test/arch/x86/arch.py](test/arch/x86/arch.py)
- [test/core/sembuilder.py](test/core/sembuilder.py)

</details>



## Purpose and Scope

This document explains how Miasm supports multiple CPU architectures through its modular design. It covers the architecture-specific components, their organization, and how they interact with the core framework. For information about how architectures translate to the intermediate representation, see [Intermediate Representation (IR)](#2.2).

## Overview of Architecture Support

Miasm implements a modular architecture support system that enables the framework to work with various CPU architectures while maintaining a consistent interface. This design allows developers to analyze, disassemble, and emulate code from different architectures using the same underlying tools.

```mermaid
graph TD
    subgraph "Architecture Support System"
        CoreCPU["Core CPU Module"] --> BaseClasses["Base Classes"]
        BaseClasses --> Instruction["instruction class"]
        BaseClasses --> ClsMn["cls_mn class"]
        BaseClasses --> RegInfo["reg_info class"]
        
        CoreCPU --> ArchModules["Architecture Modules"]
        ArchModules --> X86["x86/x86_64"]
        ArchModules --> ARM["ARM/AArch64"]
        ArchModules --> MIPS["MIPS32"]
        ArchModules --> PPC["PowerPC"]
        ArchModules --> MSP430["MSP430"]
        ArchModules --> SH4["SH4"]
        ArchModules --> MEP["Toshiba MEP"]
        
        X86 --> X86Inst["instruction_x86 class"]
        X86 --> X86Mn["mn_x86 class"]
        X86 --> X86Regs["x86 Register Definitions"]
        
        ARM --> ARMInst["instruction_arm class"]
        ARM --> ARMMn["mn_arm class"]
        ARM --> ARMRegs["ARM Register Definitions"]
    end
```

Sources: [miasm/core/cpu.py](), [miasm/arch/x86/arch.py](), [miasm/arch/arm/arch.py]()

## Architecture Module Structure

Each supported architecture in Miasm follows a common structure:

1. **Architecture Directory**: Located at `miasm/arch/<architecture>/`
2. **Register Definitions**: Defined in `miasm/arch/<architecture>/regs.py`
3. **Architecture Implementation**: Main implementation in `miasm/arch/<architecture>/arch.py`
4. **Semantic Rules**: Defined in `miasm/arch/<architecture>/sem.py` (for some architectures)

### Common Components

All architecture modules implement the following key components:

| Component | Purpose | Example |
|-----------|---------|---------|
| Register Definitions | Define architecture-specific registers | `gpregs32_str`, `gpregs64_str` |
| Instruction Class | Extended from base `instruction` class | `instruction_x86`, `instruction_arm` |
| Mnemonics Class | Extended from base `cls_mn` class | `mn_x86`, `mn_arm` |
| Operand Parsers | Parse operands in assembly code | Parsing functions in arch.py |
| Semantic Rules | Define instruction behavior | In sem.py files |

Sources: [miasm/arch/x86/arch.py](), [miasm/arch/arm/arch.py](), [miasm/arch/aarch64/arch.py]()

## Supported Architectures

Miasm currently supports the following architectures:

```mermaid
classDiagram
    class instruction {
        +offset: int
        +name: str
        +args: list
        +dstflow(): bool
        +splitflow(): bool
        +getdstflow(): list
        +is_subcall(): bool
        +fixdstoffset()
    }
    
    class instruction_x86 {
        +v_opmode(): int
        +v_admode(): int
        +dstflow(): bool
    }
    
    class instruction_arm {
        +dstflow(): bool
        +breakflow(): bool
    }
    
    class instruction_aarch64 {
        +dstflow(): bool
        +breakflow(): bool
    }
    
    class instruction_mips32 {
        +dstflow(): bool
        +breakflow(): bool
    }
    
    class cls_mn {
        +name: str
        +regs: module
        +instruction: class
        +delayslot: int
        +getpc(): ExprId
        +getsp(): ExprId
        +dis(bin_stream, mode): instruction
        +asm(instr): bytes
    }
    
    instruction <|-- instruction_x86
    instruction <|-- instruction_arm
    instruction <|-- instruction_aarch64
    instruction <|-- instruction_mips32
    
    cls_mn --> instruction : uses
```

Sources: [miasm/core/cpu.py:382-456](), [miasm/arch/x86/arch.py:467-641](), [miasm/arch/arm/arch.py:55-173](), [miasm/arch/aarch64/arch.py:318-465]()

## Core Architecture Components

### The Base `instruction` Class

The `instruction` class in `miasm/core/cpu.py` provides the foundation for all architecture-specific instruction implementations. It defines common methods that all architecture instructions must implement:

- `dstflow()`: Indicates if the instruction modifies control flow
- `splitflow()`: Indicates if execution continues after this instruction
- `getdstflow()`: Returns destination(s) if the instruction modifies control flow
- `is_subcall()`: Indicates if the instruction is a function call
- `fixdstoffset()`: Fixes destination offset for relocatable code

### The Base `cls_mn` Class

The `cls_mn` class defines the interface for architecture-specific mnemonics handling. Key attributes and methods include:

- `name`: Architecture name
- `regs`: Module containing register definitions
- `instruction`: Architecture-specific instruction class
- `delayslot`: Number of delay slot instructions
- `dis()`: Disassemble binary into an instruction
- `asm()`: Assemble an instruction into binary

### Register Information

Register information is managed through the `reg_info` and `reg_info_dct` classes, which provide:

- String names for registers
- Expression objects representing registers
- Parsers for register operands in assembly

## Architecture-Specific Implementation

Each architecture extends the base classes with architecture-specific functionality:

### Register Definitions

Registers are defined in the architecture's `regs.py` file using functions like `gen_regs()` from the core CPU module:

```python
# Example from aarch64/regs.py
gpregs64_str = ["X%d" % i for i in range(0x1E)] + ["LR", "SP"]
gpregs64_expr, gpregs64_init, gpregs64_info = gen_regs(
    gpregs64_str, globals(), 64)
```

### Instruction Class

Each architecture implements its own instruction class that extends the base `instruction` class:

```python
# Example from aarch64/arch.py
class instruction_aarch64(instruction):
    def dstflow(self):
        return self.name in BRCOND + ["B", "BL", "BR", "BLR"]
    
    def breakflow(self):
        return self.name in BRCOND + ["BR", "BLR", "RET", "ERET", "DRPS", "B", "BL"]
```

### Mnemonics Class

Each architecture also implements its own mnemonics class that extends the base `cls_mn` class:

```python
# Example from aarch64/arch.py
class mn_aarch64(cls_mn):
    delayslot = 0
    name = "aarch64"
    regs = regs_module
    # Additional architecture-specific properties
```

## Disassembly and Assembly Process

The architecture support system enables disassembly and assembly through:

1. **Disassembly**: Converting binary code to instructions
   - `mn_<arch>.dis(bin_stream, mode)` parses binary and creates instruction objects

2. **Assembly**: Converting instructions to binary code
   - `mn_<arch>.asm(instruction)` generates binary representation of instructions

```mermaid
graph LR
    subgraph "Disassembly Process"
        BinCode["Binary Code"] --> DisEngine["Disassembly Engine"]
        DisEngine --> Instructions["Architecture Instructions"]
    end
    
    subgraph "Assembly Process"
        AsmCode["Assembly Code"] --> Parser["Architecture Parser"]
        Parser --> InstObj["Instruction Objects"]
        InstObj --> AsmEngine["Assembly Engine"]
        AsmEngine --> BinOut["Binary Output"]
    end
```

Sources: [miasm/core/cpu.py:490-514](), [miasm/arch/x86/arch.py:1140-1165](), [miasm/arch/arm/arch.py:250-275]()

## Usage Examples

### Disassembling x86 Code

```python
from miasm.arch.x86.arch import mn_x86
from miasm.core.bin_stream import bin_stream_str

# Create binary stream
bs = bin_stream_str(b"\x90\x89\xd8")  # NOP; MOV EAX, EBX
# Create disassembler for 32-bit mode
mn = mn_x86()
# Disassemble first instruction
instr = mn.dis(bs, 32)
print(instr)  # Output: NOP
```

### Working with ARM Instructions

```python
from miasm.arch.arm.arch import mn_arm
from miasm.core.bin_stream import bin_stream_str

# Create binary stream for ARM instruction
bs = bin_stream_str(b"\x01\x00\xa0\xe3")  # MOV R0, #1
# Create ARM disassembler in little-endian mode
mn = mn_arm()
# Disassemble instruction
instr = mn.dis(bs, "l")
print(instr)  # Output: MOV R0, #1
```

Sources: [test/arch/x86/arch.py](), [test/arch/arm/arch.py]()

## Architecture-Specific Parsing

Each architecture implements its own parsing logic for assembly operands. Common patterns include:

1. **Register Parsing**: Using `reg_info` parsers
2. **Immediate Value Parsing**: Using base expression parsers
3. **Memory Reference Parsing**: Architecture-specific implementations for memory operands

For example, ARM uses constructs like:

```python
# ARM memory reference parsing
deref_reg_disp = (Optional(base_expr) + LPARENTHESIS + gpregs.parser + RPARENTHESIS)
```

Sources: [miasm/arch/arm/arch.py:177-243](), [miasm/arch/x86/arch.py:169-264]()

## Key Architecture Common Features

Across all architectures, Miasm implements:

1. **Control Flow Analysis**: Through `dstflow()`, `splitflow()` methods
2. **Instruction Formatting**: Through `__str__()` and string representation methods
3. **Operand Handling**: Through expression objects representing operands
4. **Binary Encoding/Decoding**: Through `dis()` and `asm()` methods

## Integration with Other Miasm Components

The architecture support system integrates with other parts of Miasm:

1. **Intermediate Representation**: Architecture instructions are lifted to IR
2. **Symbolic Execution**: Architecture semantics are used for symbolic analysis
3. **Emulation**: Architecture instructions are emulated in sandbox environments

## Conclusion

Miasm's architecture support system provides a flexible, extensible framework for adding and working with various CPU architectures. By following a consistent pattern based on core classes and interfaces, each architecture implementation seamlessly integrates into the broader Miasm ecosystem, enabling cross-architecture analysis and emulation capabilities.

For more details on how architectures interact with the Intermediate Representation system, see the [Intermediate Representation (IR)](#2.2) page.

Sources: [miasm/core/cpu.py](), [miasm/arch/x86/arch.py](), [miasm/arch/arm/arch.py](), [miasm/arch/aarch64/arch.py](), [miasm/arch/mips32/arch.py]()

---

# Page: Graph System

# Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/disasm/dis_binary_lift.py](example/disasm/dis_binary_lift.py)
- [example/disasm/dis_binary_lift_model_call.py](example/disasm/dis_binary_lift_model_call.py)
- [test/analysis/data_flow.py](test/analysis/data_flow.py)
- [test/analysis/depgraph.py](test/analysis/depgraph.py)
- [test/analysis/unssa.py](test/analysis/unssa.py)
- [test/core/graph.py](test/core/graph.py)
- [test/ir/reduce_graph.py](test/ir/reduce_graph.py)

</details>



The Graph System in Miasm provides the foundation for representing, manipulating, and analyzing control flow graphs and dependency graphs. It serves as a critical component that enables various analyses built on top of Miasm, including data flow analysis, dependency tracking, and graph-based transformations.

This page documents the core graph classes and utilities available in Miasm for creating, manipulating, and analyzing graph structures. For information about Dependency Graphs specifically, see [Dependency Graph](#3.2).

## Overview of the Graph System

The Graph System in Miasm consists of directed graph implementations that support various graph theory algorithms and transformations. These graphs are extensively used throughout the framework to represent control flow, data dependencies, and other relationships between program elements.

```mermaid
flowchart TD
    subgraph "Core Graph Classes"
        DiGraph["DiGraph (Directed Graph)"]
        MatchGraph["MatchGraph"]
        MatchGraphJoker["MatchGraphJoker"]
    end

    subgraph "Specialized Graph Classes"
        DepGraph["DependencyGraph"]
        DepNode["DependencyNode"]
        DefUseGraph["DiGraphDefUse"]
    end

    subgraph "Graph Operations"
        Dominators["Dominators & Postdominators"]
        SCC["Strongly Connected Components"]
        Loops["Natural Loops"]
        Merge["Block Merging"]
        Transform["Graph Transformations"]
    end

    DiGraph --> MatchGraph
    DiGraph --> DepGraph
    DiGraph --> DefUseGraph
    
    MatchGraphJoker --> MatchGraph
    DepNode --> DepGraph
    
    DiGraph --> Dominators
    DiGraph --> SCC
    DiGraph --> Loops
    DiGraph --> Merge
    DiGraph --> Transform
```

Sources: [test/core/graph.py:1-311](), [test/analysis/depgraph.py:1-226]()

## Core Classes

### DiGraph

The `DiGraph` (Directed Graph) class is the foundation of the Graph System. It represents a directed graph with nodes and edges, providing methods for graph traversal, analysis, and transformation.

```mermaid
classDiagram
    class DiGraph {
        +nodes()
        +edges()
        +add_node(node)
        +add_edge(src, dst)
        +add_uniq_edge(src, dst)
        +remove_node(node)
        +remove_edge(src, dst)
        +predecessors(node)
        +successors(node)
        +leaves()
        +heads()
        +compute_dominators(head)
        +compute_postdominators(head)
        +compute_immediate_dominators(head)
        +compute_dominance_frontier(head)
        +compute_natural_loops(head)
        +compute_strongly_connected_components()
        +compute_weakly_connected_components()
        +walk_dominators(node, dominators)
        +walk_postdominators(node, postdominators)
        +replace_node(node, new_node)
        +copy()
    }
```

Sources: [test/core/graph.py:1-33](), [test/core/graph.py:131-168](), [test/core/graph.py:183-196](), [test/core/graph.py:290-310]()

#### Key Features of DiGraph

1. **Basic Graph Operations**:
   - Adding and removing nodes and edges
   - Querying predecessors and successors
   - Finding graph heads (nodes with no predecessors) and leaves (nodes with no successors)

2. **Dominator Analysis**:
   - Computing dominators and postdominators
   - Computing immediate dominators
   - Computing dominance frontiers

3. **Loop and Component Analysis**:
   - Finding natural loops
   - Computing strongly connected components (SCCs)
   - Computing weakly connected components

4. **Graph Transformations**:
   - Node replacement
   - Graph copying and merging

Sources: [test/core/graph.py:36-129](), [test/core/graph.py:169-182](), [test/core/graph.py:197-219]()

### MatchGraph and MatchGraphJoker

The `MatchGraph` and `MatchGraphJoker` classes provide pattern matching capabilities on graphs. They allow defining graph patterns and searching for matching subgraphs.

```mermaid
classDiagram
    class MatchGraph {
        +nodes()
        +edges()
        +match(graph)
    }
    
    class MatchGraphJoker {
        +name: str
        +restrict_in: bool
        +restrict_out: bool
        +filt: function
    }
    
    MatchGraphJoker --> MatchGraph: used to build
```

Key operations on `MatchGraph`:
- Building match patterns using `MatchGraphJoker` instances
- Matching patterns against actual graphs using the `match` method
- Combining patterns using the `>>` operator

Sources: [test/core/graph.py:222-289]()

## Specialized Graph Classes

### DependencyNode and DependencyGraph

The `DependencyNode` class represents a node in a dependency graph, typically associated with a specific program location, variable, and line number.

```mermaid
classDiagram
    class DependencyNode {
        +loc_key: LocKey
        +element: Expr
        +line_nb: int
    }
    
    class DependencyGraph {
        +track(elements, head, elements_to_track)
        +get_element_dependencies(element, line_nb)
    }
    
    DependencyNode <-- DependencyGraph: contains
```

The `DependencyGraph` class tracks dependencies between elements in an IR control flow graph, helping to determine which definitions affect which uses.

Sources: [test/analysis/depgraph.py:11-13](), [test/analysis/depgraph.py:226-234]()

### DiGraphDefUse

The `DiGraphDefUse` class is a specialized graph for representing definition-use relationships in a program. It builds on the results of reaching definitions analysis to create a graph where edges represent data flow dependencies.

```mermaid
flowchart TD
    subgraph "Data Flow Analysis"
        RD["ReachingDefinitions"]
        DU["DiGraphDefUse"]
        DR["DeadRemoval"]
    end
    
    RD --> DU
    DU --> DR
```

Sources: [test/analysis/data_flow.py:8-8](), [test/analysis/data_flow.py:697-697]()

## Graph Operations

### Dominators and Postdominators

The Graph System provides methods to compute dominator and postdominator relationships:

1. **Dominators**: A node D dominates node N if every path from the entry node to N must go through D
2. **Postdominators**: A node P postdominates node N if every path from N to the exit node must go through P

```mermaid
flowchart TD
    subgraph "Dominator Analysis"
        D["compute_dominators()"]
        ID["compute_immediate_dominators()"]
        DF["compute_dominance_frontier()"]
        PD["compute_postdominators()"]
    end
    
    D --> ID
    D --> DF
    PD
```

Sources: [test/core/graph.py:36-96](), [test/core/graph.py:132-168]()

### Strongly Connected Components and Natural Loops

The Graph System provides methods for identifying loop structures in the control flow:

1. **Strongly Connected Components (SCCs)**: Groups of nodes where each node is reachable from every other node in the group
2. **Natural Loops**: Loops with a single entry point, identified by back edges in the control flow graph

```mermaid
flowchart TD
    subgraph "Loop Analysis"
        SCC["compute_strongly_connected_components()"]
        NL["compute_natural_loops()"]
    end
```

Sources: [test/core/graph.py:187-196]()

### Graph Transformations

#### Block Merging

The `merge_blocks` function simplifies a control flow graph by merging adjacent blocks when possible, reducing the number of basic blocks while preserving semantics.

```mermaid
flowchart TD
    subgraph "Before Merging"
        B0["Block 0"] --> B1["Block 1"]
        B1 --> B2["Block 2"]
    end
    
    subgraph "After Merging"
        M0["Block 0"] --> M2["Block 2"]
    end
```

Sources: [test/ir/reduce_graph.py:14-14](), [test/ir/reduce_graph.py:674-674]()

#### Node Replacement

The `replace_node` method allows substituting a node with another while preserving the graph structure, automatically updating all incoming and outgoing edges.

Sources: [test/core/graph.py:290-299]()

## Graph Visualization

The Graph System includes utilities for visualizing graphs, particularly useful for debugging and analysis:

### Control Flow Graph Visualization

```mermaid
flowchart TD
    subgraph "Control Flow Visualization"
        CFG["IRCFG.dot()"]
        B2G["bloc2graph()"]
    end
```

The `dot` method generates a Graphviz DOT representation of the graph, which can be rendered to visualize the graph structure.

Sources: [test/analysis/depgraph.py:108-176]()

### Dependency Graph Visualization

```mermaid
flowchart TD
    subgraph "Dependency Graph Visualization"
        DG2G["dg2graph()"]
    end
```

The `dg2graph` function generates a DOT representation specifically for dependency graphs.

Sources: [test/analysis/depgraph.py:179-224]()

## Integration with Other Systems

The Graph System integrates with other Miasm systems to enable various analyses:

```mermaid
flowchart TD
    subgraph "Miasm Core Systems"
        GS["Graph System"]
        ES["Expression System"]
        IRS["IR System"]
        AS["Architecture Support"]
    end
    
    subgraph "Analysis Systems"
        DFA["Data Flow Analysis"]
        DG["Dependency Graph"]
        SSA["SSA Transformation"]
    end
    
    GS --> IRS
    ES --> IRS
    AS --> IRS
    
    GS --> DFA
    GS --> DG
    GS --> SSA
    
    IRS --> DFA
    IRS --> DG
    IRS --> SSA
```

The Graph System is used by:

1. **IR System**: For representing control flow graphs (IRCFG)
2. **Data Flow Analysis**: For tracking definition-use relationships
3. **Dependency Analysis**: For building dependency graphs
4. **SSA Transformation**: For computing dominance frontiers needed for SSA form

Sources: [test/analysis/data_flow.py:696-697](), [test/analysis/depgraph.py:11-13](), [test/analysis/unssa.py:7-7]()

## Usage Examples

### Creating a Graph

```python
from miasm.core.graph import DiGraph

# Create a directed graph
g = DiGraph()

# Add nodes
g.add_node('a')
g.add_node('b')

# Add edges
g.add_edge('a', 'b')
g.add_edge('a', 'c')  # Node 'c' is implicitly added
```

Sources: [test/core/graph.py:1-11]()

### Computing Dominators

```python
# Create a graph
g = DiGraph()
g.add_edge(1, 2)
g.add_edge(2, 3)
g.add_edge(2, 4)
g.add_edge(3, 5)
g.add_edge(4, 5)
g.add_edge(5, 2)
g.add_edge(2, 6)

# Compute dominators with node 1 as entry point
dominators = g.compute_dominators(1)
```

Sources: [test/core/graph.py:25-42]()

### Finding Natural Loops

```python
# Compute natural loops with node 1 as entry point
loops = g.compute_natural_loops(1)
```

Sources: [test/core/graph.py:187-189]()

### Pattern Matching with MatchGraph

```python
from miasm.core.graph import MatchGraphJoker

# Create jokers to match specific nodes
j1 = MatchGraphJoker(name="parent")
j2 = MatchGraphJoker(name="child")

# Create a matcher for parent->child pattern
matcher = j1 >> j2

# Match against a graph
results = list(matcher.match(graph))
```

Sources: [test/core/graph.py:225-248]()

## Conclusion

The Graph System forms a crucial foundation for Miasm's analysis capabilities. By providing powerful graph representations and algorithms, it enables complex analyses like control flow tracing, data flow analysis, and dependency tracking. The flexibility of the graph classes makes them suitable for representing various program properties and relationships, while the integrated algorithms enable sophisticated program analysis techniques.

---

# Page: Analysis Capabilities

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ir/lift.ipynb](doc/ir/lift.ipynb)
- [doc/locationdb/locationdb.ipynb](doc/locationdb/locationdb.ipynb)
- [example/asm/simple.py](example/asm/simple.py)
- [example/disasm/dis_binary.py](example/disasm/dis_binary.py)
- [example/expression/solve_condition_stp.py](example/expression/solve_condition_stp.py)
- [example/symbol_exec/single_instr.py](example/symbol_exec/single_instr.py)
- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/data_flow.py](miasm/analysis/data_flow.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/arch/mep/regs.py](miasm/arch/mep/regs.py)
- [miasm/arch/x86/sem.py](miasm/arch/x86/sem.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [miasm/loader/pe.py](miasm/loader/pe.py)
- [test/arch/arm/sem.py](test/arch/arm/sem.py)
- [test/arch/mep/ir/test_loadstore.py](test/arch/mep/ir/test_loadstore.py)
- [test/arch/msp430/sem.py](test/arch/msp430/sem.py)
- [test/arch/x86/sem.py](test/arch/x86/sem.py)
- [test/core/parse_asm.py](test/core/parse_asm.py)
- [test/ir/symbexec.py](test/ir/symbexec.py)

</details>



This page provides an overview of Miasm's analysis capabilities, which form a comprehensive suite of tools for analyzing binary code. These capabilities build upon Miasm's [Core Components](#2) to enable advanced program analysis, reverse engineering, and vulnerability research.

## Overview of Analysis Components

Miasm's analysis capabilities include several interrelated components that work together to analyze program behavior:

```mermaid
graph TD
    subgraph "Core Components"
        Expr["Expression System"]
        IR["IR System"]
        Arch["Architecture Support"]
    end
    
    subgraph "Analysis Capabilities"
        DFA["Data Flow Analysis"]
        DepGraph["Dependency Graph"]
        SymbExec["Symbolic Execution"]
        DSE["Dynamic Symbolic Execution"]
        ExpSimp["Expression Simplifications"]
        TypeInf["Type Inference"]
    end
    
    Expr --> DFA
    Expr --> DepGraph
    Expr --> SymbExec
    Expr --> DSE
    
    IR --> DFA
    IR --> DepGraph
    IR --> SymbExec
    IR --> TypeInf
    
    SymbExec --> DSE
    ExpSimp --> SymbExec
    ExpSimp --> DSE
```

Sources: [miasm/analysis/data_flow.py](), [miasm/analysis/depgraph.py](), [miasm/analysis/dse.py](), [miasm/expression/simplifications.py]()

## Analysis Workflow

The following diagram shows a typical analysis workflow in Miasm, from a binary file to various analysis results:

```mermaid
graph LR
    Binary["Binary File"] --> Container["Container"]
    Container --> Machine["Machine"]
    Machine --> Disassembler["Disassembler"]
    Disassembler --> AsmCFG["Assembly CFG"]
    AsmCFG --> Lifter["Lifter"]
    Lifter --> IRCFG["IR CFG"]
    
    IRCFG --> DataFlow["Data Flow Analysis"]
    IRCFG --> DepGraph["Dependency Graph"]
    IRCFG --> SymbExec["Symbolic Execution"]
    
    SymbExec --> DSE["Dynamic Symbolic Execution"]
    DSE --> Z3["Z3 Solver"]
    Z3 --> NewInputs["New Inputs"]
```

Sources: [example/symbol_exec/single_instr.py](), [miasm/analysis/dse.py](), [miasm/expression/simplifications.py]()

## Data Flow Analysis

Data flow analysis tracks how data moves through a program, which is essential for understanding program behavior and performing optimizations.

### Reaching Definitions

The `ReachingDefinitions` class computes for each assignment block the set of reaching definitions - variable definitions that reach a particular point in the program without being overwritten.

```python
# Example of creating a ReachingDefinitions object
reaching_defs = ReachingDefinitions(ircfg)
```

The computed reaching definitions can be accessed using `get_definitions(block_lbl, assignblk_index)`, which returns a dictionary mapping lvalues to the set of locations where they were defined.

### DefUse Graph

The `DiGraphDefUse` class represents a Use-Definition graph, showing how variables are defined and used throughout a program.

```mermaid
classDiagram
    class DiGraphDefUse {
        +blocks: dict
        +edge_attr: dict
        +add_node(node)
        +add_data_edge(src, dst)
        +node2lines(node)
    }
    
    class AssignblkNode {
        +label: LocKey
        +index: int
        +var: Expr
    }
    
    DiGraphDefUse "1" --> "*" AssignblkNode: contains
```

Sources: [miasm/analysis/data_flow.py:114-197]()

### Dead Code Elimination

The `DeadRemoval` class identifies and removes assignments that have no effect on the program's output, which is known as dead code elimination.

```python
# Example of performing dead code elimination
remover = DeadRemoval(lifter)
remover(ircfg)  # Modifies ircfg by removing dead code
```

Sources: [miasm/analysis/data_flow.py:211-395]()

## Dependency Graph

The dependency graph tracks data dependencies between expressions, allowing for advanced analyses like taint tracking and understanding how different parts of a program influence each other.

### DependencyNode and DependencyGraph

A `DependencyNode` represents a node in the dependency graph, corresponding to an expression at a specific location in the program. The `DependencyGraph` class builds and manages the complete dependency graph.

```mermaid
classDiagram
    class DependencyGraph {
        +heads: list
        +pending: set
        +depnodes: dict
        +relevant_nodes: set
        +links: dict
        +build_depgraph()
        +get_relevant_nodes()
    }
    
    class DependencyNode {
        +loc_key: LocKey
        +element: Expr
        +line_nb: int
    }
    
    DependencyGraph "1" --> "*" DependencyNode: contains
```

The dependency graph can be used to:
- Trace back all expressions that influence a given expression
- Identify expressions affected by a specific input
- Analyze how values propagate through a program

Sources: [miasm/analysis/depgraph.py:22-78]()

## Symbolic Execution

Symbolic execution analyzes a program by tracking symbolic values instead of concrete ones, allowing for exploration of multiple execution paths simultaneously.

### SymbolicExecutionEngine

The `SymbolicExecutionEngine` class performs symbolic execution of a program, tracking symbolic values and constraints on those values.

```python
# Example of symbolic execution
symb = SymbolicExecutionEngine(lifter)
symb.run_at(ircfg, addr)  # Execute starting at addr
```

The symbolic execution engine maintains a mapping from expressions to their symbolic values, which can be accessed through the `symbols` attribute.

```mermaid
graph TD
    subgraph "Symbolic Execution"
        SymbInit["Initialize Symbolic State"]
        SymbEval["Evaluate IR Block"]
        SymbBranch["Handle Branching"]
        SymbUpdate["Update Symbolic State"]
    end
    
    SymbInit --> SymbEval
    SymbEval --> SymbBranch
    SymbBranch --> SymbUpdate
    SymbUpdate --> SymbEval
```

Sources: [test/ir/symbexec.py](), [example/symbol_exec/single_instr.py]()

## Dynamic Symbolic Execution (DSE)

Dynamic Symbolic Execution extends symbolic execution by combining it with concrete execution, allowing for more precise analysis and exploration of execution paths.

### DSEEngine

The `DSEEngine` class performs dynamic symbolic execution, tracking both symbolic and concrete values and using constraint solving to explore different execution paths.

```python
# Example of dynamic symbolic execution
dse = DSEEngine(machine, loc_db)
dse.attach(jitter)  # Attach to a jitter for concrete execution
```

### Path Constraints and Solving

DSE can track constraints on symbolic values that must be satisfied for a particular path to be taken. These constraints can be used to generate inputs that will cause the program to follow specific paths using constraint solvers like Z3.

```mermaid
graph TD
    subgraph "Dynamic Symbolic Execution"
        ConcreteExec["Concrete Execution"]
        SymbolicTrack["Symbolic Tracking"]
        PathConstr["Path Constraint Collection"]
        ConstrSolve["Constraint Solving"]
        NewInputs["Generate New Inputs"]
    end
    
    ConcreteExec --> SymbolicTrack
    SymbolicTrack --> PathConstr
    PathConstr --> ConstrSolve
    ConstrSolve --> NewInputs
    NewInputs --> ConcreteExec
```

Sources: [miasm/analysis/dse.py:158-233](), [example/expression/solve_condition_stp.py]()

## Expression Simplifications

Expression simplifications reduce the complexity of expressions for more efficient analysis by applying transformation rules.

### ExpressionSimplifier

The `ExpressionSimplifier` class manages different simplification passes, applying them to expressions to reduce their complexity.

```python
# Using the expression simplifier
simplified = expr_simp(expr)  # Simplify an expression
```

### Simplification Passes

Miasm includes many simplification passes for different types of expressions that can be enabled or disabled based on the needs of the analysis.

| Pass Category | Description | Example |
|---------------|-------------|---------|
| Commons | Common simplifications like constant folding | `a + 0 => a` |
| Heavy | Rare passes for obfuscated code | Complex pattern matching |
| Cond | Conditional expression simplification | `(a?1:0) == 1 => a` |
| High to Explicit | Transform high-level ops to explicit computations | Flags computation |

Sources: [miasm/expression/simplifications.py:26-201](), [miasm/expression/simplifications_common.py]()

## Integration of Analysis Capabilities

Miasm's analysis capabilities are designed to work together, creating a powerful ecosystem for binary analysis:

1. **Data Flow Analysis** provides information about variable definitions and uses
2. **Dependency Graph** tracks relationships between expressions
3. **Symbolic Execution** evaluates program behavior with symbolic values
4. **Dynamic Symbolic Execution** enables path exploration and bug finding
5. **Expression Simplifications** make all analyses more efficient

This integration enables complex analyses like:

- Finding vulnerabilities by symbolically executing user input and tracking its influence
- Analyzing malware behavior without executing harmful code
- Optimizing programs by identifying dead code
- Reconstructing high-level logic from binary code

Sources: [example/expression/solve_condition_stp.py](), [test/arch/x86/sem.py](), [test/arch/arm/sem.py]()

## Example Use Cases

### Solving Conditions

Miasm can use symbolic execution and constraint solving to find inputs that satisfy specific conditions:

```python
# Excerpt from example/expression/solve_condition_stp.py
symbexec = SymbolicExecutionEngine(lifter)
cond = translator_smt2.from_expr(ExprAssign(expr_test, value))
# Solve using STP to find values that satisfy the condition
```

### Analyzing Instructions

Symbolic execution can be used to analyze the effects of individual instructions:

```python
# From example/symbol_exec/single_instr.py
symb = SymbolicExecutionEngine(lifter_model_call)
symb.run_at(ircfg, START_ADDR)
# Print modified registers and memory
symb.dump(mems=False)
```

### Debugging and Tracing

Miasm provides debugging facilities for analyzing execution step by step:

```python
# From miasm/analysis/debugging.py
# Add a breakpoint at a specific address
debugger.add_breakpoint(addr)
# Run until the breakpoint is hit
debugger.run()
```

Sources: [example/expression/solve_condition_stp.py](), [example/symbol_exec/single_instr.py](), [miasm/analysis/debugging.py]()

## Conclusion

Miasm's analysis capabilities form a comprehensive and integrated system for binary analysis, reverse engineering, and vulnerability research. By combining data flow analysis, dependency tracking, symbolic execution, and constraint solving, Miasm provides powerful tools for understanding and manipulating binary code.

---

# Page: Data Flow Analysis

# Data Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ir/lift.ipynb](doc/ir/lift.ipynb)
- [doc/locationdb/locationdb.ipynb](doc/locationdb/locationdb.ipynb)
- [example/disasm/dis_binary.py](example/disasm/dis_binary.py)
- [miasm/analysis/data_flow.py](miasm/analysis/data_flow.py)
- [miasm/arch/mep/regs.py](miasm/arch/mep/regs.py)
- [miasm/arch/x86/sem.py](miasm/arch/x86/sem.py)
- [miasm/loader/pe.py](miasm/loader/pe.py)
- [test/arch/mep/ir/test_loadstore.py](test/arch/mep/ir/test_loadstore.py)

</details>



This page documents the data flow analysis capabilities provided by Miasm. Data flow analysis is a technique to track how values flow through a program, specifically how definitions and uses of variables are related throughout code execution. Miasm's data flow analysis framework enables several important analysis capabilities, including reaching definition tracking, def-use relationship mapping, dead code elimination, and liveness analysis.

## Overview and Purpose

Miasm's data flow analysis implementation builds on the Intermediate Representation (IR) system described in [IR System](#2.2) to analyze how data moves and transforms within a program. It provides essential building blocks for more advanced analyses, such as [Dependency Graph](#3.2) and [Symbolic Execution](#3.3).

```mermaid
graph TD
    subgraph "Data Flow Analysis Components"
        RD["Reaching Definitions"]
        DU["Def-Use Graph"]
        DCR["Dead Code Removal"]
        LA["Liveness Analysis"]
        SA["Stack Analysis"]
    end
    
    IR["IR CFG"] --> RD
    RD --> DU
    RD --> DCR
    DU --> DCR
    IR --> LA
    IR --> SA
    
    DCR --> OptimizedIR["Optimized IR CFG"]
    SA --> ImprovedIR["IR with Stack Variables"]
```

Sources: [miasm/analysis/data_flow.py:20-106](), [miasm/analysis/data_flow.py:114-198]()

## Core Algorithms and Classes

### Reaching Definitions

Reaching definitions analysis identifies, for each point in a program, which assignments (definitions) may reach that point without being overwritten. This is one of the fundamental building blocks for most other data flow analyses.

```mermaid
classDiagram
    class ReachingDefinitions {
        +ircfg: IRCFG
        +compute()
        +process_block(block)
        +process_assignblock(block, assignblk_index)
        +get_definitions(block_lbl, assignblk_index)
    }
    
    ReachingDefinitions --* IRCFG : "analyzes"
```

The implementation follows the MK algorithm from Kennedy's 1979 paper "A survey of data flow analysis techniques" and is structured as a dictionary with the following organization:

```
{ (block, index): { lvalue: set((def_block_lbl, def_index)) } }
```

For example, given this IR block:
```
lbl0:
   0 A = 1
     B = 3
   1 B = 2
   2 A = A + B + 4
```

The reaching definitions would be:
```
(lbl0, 0) => {}
(lbl0, 1) => {A: {(lbl0, 0)}, B: {(lbl0, 0)}}
(lbl0, 2) => {A: {(lbl0, 0)}, B: {(lbl0, 1)}}
(lbl0, 3) => {A: {(lbl0, 2)}, B: {(lbl0, 1)}}
```

Sources: [miasm/analysis/data_flow.py:20-106]()

### Def-Use Graph

The Def-Use graph is a directed graph that represents the relationship between variable definitions and their uses. Each node in the graph represents a definition of a variable, and edges connect definitions to points where that definition is used.

```mermaid
classDiagram
    class DiGraphDefUse {
        +_edge_attr: dict
        +_blocks: dict
        +compute_def_use(reaching_defs, deref_mem, apply_simp)
        +compute_def_use_block(block, reaching_defs, deref_mem, apply_simp)
        +add_data_edge(src, dst)
    }
    
    class AssignblkNode {
        +label: LocKey
        +index: int
        +var: ExprId/ExprMem
    }
    
    DiGraphDefUse --|> DiGraph : "extends"
    DiGraphDefUse --> AssignblkNode : "uses"
    DiGraphDefUse --> ReachingDefinitions : "depends on"
```

Example of a Def-Use graph for the same IR block:
```
(lbl0, 0, A) => {(lbl0, 2, A)}
(lbl0, 0, B) => {}
(lbl0, 1, B) => {(lbl0, 2, A)}
(lbl0, 2, A) => {}
```

Sources: [miasm/analysis/data_flow.py:111-198]()

### Dead Code Removal

Dead code removal identifies and eliminates assignments that don't affect the program's behavior. This optimization helps simplify the IR and improve analysis performance.

```mermaid
flowchart TD
    subgraph "Dead Code Removal Process"
        A["Construct Reaching Definitions"] --> B["Build Def-Use Graph"]
        B --> C["Identify Unkillable Destinations"]
        C --> D["Find Uses of Out Registers"]
        D --> E["Collect All Useful Assignments"]
        E --> F["Remove Useless Assignments"]
    end
    
    subgraph "Unkillable Destinations"
        UK1["Memory Writes"]
        UK2["IRDst Assignments"]
        UK3["Exception Flags"]
        UK4["Function Calls"]
    end
    
    C --- UK1
    C --- UK2
    C --- UK3
    C --- UK4
```

Sources: [miasm/analysis/data_flow.py:211-395]()

### Liveness Analysis

Liveness analysis determines which variables are "live" at each program point - meaning their values may be used later in the execution. This is important for register allocation, code optimization, and understanding data dependencies.

```mermaid
classDiagram
    class AssignBlockLivenessInfos {
        +gen: set
        +kill: set
        +var_in: set
        +var_out: set
        +live: set
        +assignblk: AssignBlock
    }
    
    class IRBlockLivenessInfos {
        +loc_key: LocKey
        +infos: list
        +assignblks: list
        +process_block(block)
    }
    
    class DiGraphLiveness {
        +blocks: dict
        +init_var_info()
        +back_propagate_compute(block)
        +back_propagate_update(block)
    }
    
    DiGraphLiveness --|> DiGraph : "extends"
    DiGraphLiveness --> IRBlockLivenessInfos : "contains"
    IRBlockLivenessInfos --> AssignBlockLivenessInfos : "contains"
```

The liveness analysis works backward through the program, propagating liveness information from uses to definitions. For each assignment block, it computes:
- Gen set: variables used in the block
- Kill set: variables defined in the block
- Live in: variables live at the start of the block
- Live out: variables live at the end of the block

Sources: [miasm/analysis/data_flow.py:995-1146]()

## Example Use Cases

### Dead Code Elimination Example

Consider the following IR code:
```
A = 1
B = 2
C = A + B
D = C * 3
```

If D is never used in subsequent code and doesn't affect program behavior (e.g., it's not stored to memory or used in a condition), it's considered dead code. Similarly, if C is only used to compute D, and D is dead, then the assignment to C is also dead.

The dead code elimination algorithm would identify these unnecessary assignments and remove them, resulting in:
```
A = 1
B = 2
```

### Stack Variable Analysis

Stack variable analysis identifies memory accesses that use stack offsets and replaces them with more meaningful variable references. This makes the IR easier to analyze and understand.

```mermaid
flowchart TD
    A["Identify Stack Accesses"] --> B["Group by Base Address"]
    B --> C["Check for Non-Overlapping Intervals"]
    C --> D["Create Named Variables"]
    D --> E["Replace Memory References with Variables"]
```

For example, transforming:
```
@32[ESP + 4] = EAX
EBX = @32[ESP + 4]
```

Into:
```
var_1 = EAX
EBX = var_1
```

Sources: [miasm/analysis/data_flow.py:808-914]()

## Integration with Other Miasm Components

Data flow analysis is a foundational component of Miasm's analysis capabilities, providing essential information for other analyses:

```mermaid
graph TD
    subgraph "Miasm Analysis Components"
        DFA["Data Flow Analysis"] --> DG["Dependency Graph"]
        DFA --> SE["Symbolic Execution"]
        DFA --> TI["Type Inference"]
        DFA --> BA["Binary Analysis"]
    end
    
    subgraph "Core IR Components"
        IR["IR System"] --> DFA
        EXP["Expression System"] --> DFA
    end
    
    subgraph "Applications"
        DFA --> DCE["Dead Code Elimination"]
        DFA --> VT["Variable Tracking"]
        DFA --> DP["Decompilation"]
    end
```

This diagram shows how data flow analysis builds on the IR and expression systems and provides information to higher-level analyses.

Sources: System Architecture diagram from the provided context

## Internal Implementation Details

### Fixpoint Computation

Many data flow analysis algorithms use fixpoint computation - iteratively applying a transfer function until no more changes occur. This is seen in both reaching definitions and liveness analysis:

```mermaid
flowchart TD
    A["Initialize"] --> B["Apply Transfer Function"]
    B --> C{"Any Changes?"}
    C -->|"Yes"| B
    C -->|"No"| D["Done"]
```

For reaching definitions, the fixpoint algorithm flows forward through the code, propagating definitions. For liveness, it flows backward, propagating uses.

Sources: [miasm/analysis/data_flow.py:59-87](), [miasm/analysis/data_flow.py:1137-1146]()

### Block Merging Optimization

Miasm includes optimization functions to merge blocks for more efficient analysis:

```mermaid
flowchart TD
    A["Identify Mergeable Blocks"] --> B{"Is B the only successor of A?"}
    B -->|"Yes"| C{"Is A the only predecessor of B?"}
    C -->|"Yes"| D["Merge A and B"]
    B -->|"No"| E["Don't Merge"]
    C -->|"No"| E
    
    F["Remove Jump-Only Blocks"] --> G{"Block only assigns to IRDst?"}
    G -->|"Yes"| H["Remove block, update references"]
    G -->|"No"| I["Keep block"]
```

Sources: [miasm/analysis/data_flow.py:586-640]()

## API Reference

Key classes and methods provided by the data flow analysis module:

| Class/Function | Purpose | Key Methods |
|----------------|---------|-------------|
| `ReachingDefinitions` | Compute reaching definitions | `compute()`, `get_definitions(block_lbl, assignblk_index)` |
| `DiGraphDefUse` | Create a def-use graph | `compute_def_use()`, `add_data_edge(src, dst)` |
| `DeadRemoval` | Remove dead code | `do_dead_removal(ircfg)`, `get_useful_assignments(ircfg, defuse, reaching_defs)` |
| `DiGraphLiveness` | Compute liveness information | `init_var_info()`, `back_propagate_compute(block)` |
| `retrieve_stack_accesses()` | Identify stack variables | N/A |
| `replace_stack_vars()` | Replace stack memory accesses with variables | N/A |
| `merge_blocks()` | Optimize IR by merging blocks | N/A |

Sources: [miasm/analysis/data_flow.py]()

## Conclusion

Miasm's data flow analysis provides powerful capabilities for understanding and optimizing code. By tracking how data flows through a program, it enables dead code elimination, variable tracking, and provides the foundation for more advanced analyses. The implementation is based on well-established algorithms from compiler theory and offers a flexible framework that can be extended for custom analyses.

Understanding data flow is essential for many reverse engineering tasks, from identifying important code paths to simplifying complex functions and understanding variable relationships. Miasm's implementation makes these capabilities accessible within a comprehensive reverse engineering framework.

---

# Page: Dependency Graph

# Dependency Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ida/ctype_propagation.py](example/ida/ctype_propagation.py)
- [example/ida/depgraph.py](example/ida/depgraph.py)
- [example/ida/graph_ir.py](example/ida/graph_ir.py)
- [example/ida/symbol_exec.py](example/ida/symbol_exec.py)
- [example/ida/utils.py](example/ida/utils.py)
- [miasm/core/bin_stream_ida.py](miasm/core/bin_stream_ida.py)
- [test/analysis/data_flow.py](test/analysis/data_flow.py)
- [test/analysis/depgraph.py](test/analysis/depgraph.py)
- [test/ir/reduce_graph.py](test/ir/reduce_graph.py)

</details>



The Dependency Graph system is a core analysis capability in Miasm that tracks data dependencies within a program's execution flow. It allows analysts to identify all the instructions and operations that contribute to the value of a specific variable or memory location at a particular point in the program. This is crucial for understanding program behavior, identifying relevant code sections during reverse engineering, and tracing data flow through complex programs.

For related analysis capabilities, see [Data Flow Analysis](#3.1), [Symbolic Execution](#3.3), and [Dynamic Symbolic Execution](#3.4).

## Overview

The Dependency Graph analyzes Miasm's Intermediate Representation (IR) to determine how values are propagated through a program. Given a target element (register, memory location, or expression) at a specific point in the code, the graph shows which previous operations affect that element's value.

```mermaid
flowchart TD
    subgraph "Input"
        IR["IR CFG"] 
        Target["Target Element\n(register, memory, expression)"]
        Location["Location\n(block, line number)"]
    end
    
    subgraph "Dependency Graph System"
        DG["DependencyGraph"]
        DN["DependencyNode"]
    end
    
    subgraph "Output" 
        Graph["Dependency Graph"]
        Emulation["Emulated Values\n(optional)"]
    end
    
    IR --> DG
    Target --> DG
    Location --> DG
    DG --> Graph
    DG --> Emulation
    DN --> Graph
```

Sources: [test/analysis/depgraph.py:12-13](), [example/ida/depgraph.py:21](), [example/ida/depgraph.py:146-151]()

## Core Components

### DependencyNode

A `DependencyNode` represents an element (such as a register or memory location) at a specific point in the program. Each node contains:

- `loc_key`: The location (basic block) identifier
- `element`: The tracked element (register, memory access, or expression)
- `line_nb`: The line number within the block

Nodes are connected in the graph to represent how data flows between operations.

```mermaid
classDiagram
    class DependencyNode {
        loc_key
        element
        line_nb
    }
    
    class DependencyGraph {
        ircfg
        follow_mem
        follow_call
        implicit
        get(loc_key, elements, line_nb, heads)
        emul(lifter)
    }
    
    DependencyGraph --> DependencyNode : creates
```

Sources: [test/analysis/depgraph.py:227-230](), [test/analysis/depgraph.py:12]()

### DependencyGraph Class

The `DependencyGraph` class is responsible for building and analyzing the dependency graph. It takes an IR CFG (Control Flow Graph) and offers several configuration options:

- `follow_mem`: Whether to follow memory dependencies
- `follow_call`: Whether to follow function call dependencies
- `implicit`: Whether to include implicit dependencies

The main method is `get()`, which returns all possible dependency graphs for a given element at a specific location.

Sources: [example/ida/depgraph.py:146-151](), [example/ida/depgraph.py:264-265]()

## Operation and Usage

### Building a Dependency Graph

1. Create an IR CFG of the program
2. Instantiate a `DependencyGraph` with the IR CFG
3. Specify the target element, location, and line number
4. Call the `get()` method to retrieve the dependency graphs

```mermaid
sequenceDiagram
    participant User
    participant DG as DependencyGraph
    participant IRCFG as IR CFG
    
    User->>DG: Create(ircfg, follow_mem, follow_call, implicit)
    User->>DG: get(loc_key, elements, line_nb, heads)
    DG->>IRCFG: Query IR blocks
    IRCFG-->>DG: Return IR instructions
    DG->>DG: Analyze dependencies
    DG-->>User: Return graphs
    User->>DG: emul(lifter)
    DG-->>User: Return emulated values
```

Sources: [example/ida/depgraph.py:146-151](), [example/ida/depgraph.py:264-265]()

### Handling Loops and Complex Control Flow

The dependency graph system can handle various control flow structures including:

- Linear flows
- Conditionals (if/else)
- Loops with varying iteration counts
- Nested loops
- Function calls (optional)

When loops are detected, the system may need to perform fixpoint analysis to ensure all dependencies are captured. This can be computationally intensive for complex programs.

Sources: [test/analysis/depgraph.py:262-286](), [test/analysis/depgraph.py:304-336]()

### Emulating Values

The DependencyGraph provides an `emul()` method that can compute concrete values for the target element by emulating the execution of the relevant instructions. This is useful for understanding the possible values an element might take.

Sources: [example/ida/depgraph.py:198]()

## Integration with IDA Pro

The Dependency Graph system integrates with IDA Pro through the `depGraphSettingsForm` class, providing a graphical interface for dependency analysis.

```mermaid
flowchart TD
    subgraph "IDA Pro Integration"
        Form["depGraphSettingsForm"]
        UI["IDA UI Components"]
        Highlighting["Code Highlighting"]
    end
    
    subgraph "Miasm Core"
        DGraph["DependencyGraph"]
        IR["IRCFG"]
        Disasm["Disassembler"]
    end
    
    User([User]) --> Form
    Form --> DGraph
    DGraph --> Highlighting
    IDAFunction["IDA Function API"] --> IR
    Disasm --> IR
    IR --> DGraph
```

The integration workflow consists of:

1. User selects a target register or memory location in IDA
2. The form collects analysis settings (follow memory, calls, etc.)
3. Miasm disassembles the function and creates the IR
4. The dependency graph is computed
5. Results are displayed by highlighting relevant instructions in IDA

Sources: [example/ida/depgraph.py:27-155](), [example/ida/depgraph.py:209-276]()

## Configuration Options

### Follow Memory

When enabled, the system follows dependencies through memory reads and writes. This is useful for tracking how values flow through the stack or heap.

```
DependencyGraph(ircfg, follow_mem=True)
```

### Follow Call

When enabled, the system follows dependencies through function calls. This allows tracking values across function boundaries.

```
DependencyGraph(ircfg, follow_call=True)
```

### Implicit Dependencies

When enabled, the system includes implicit dependencies such as:
- CPU flag register effects
- Conditional execution side effects
- Memory aliasing effects

```
DependencyGraph(ircfg, implicit=True)
```

Sources: [example/ida/depgraph.py:146-151]()

## Use Cases

### Reverse Engineering

The dependency graph helps reverse engineers quickly identify relevant parts of the code during analysis:

1. Select a critical variable or memory location
2. Generate the dependency graph
3. Focus analysis efforts on the highlighted instructions

### Vulnerability Analysis

For vulnerability research:

1. Identify potentially vulnerable functions or variables
2. Generate the dependency graph to find all code paths that influence them
3. Analyze those paths for vulnerabilities

### Slicing and Simplification

The dependency graph enables program slicing—extracting only the parts of a program necessary for computing a specific value, which can simplify complex code analysis.

Sources: [example/ida/depgraph.py:1-276]()

## Example Flow

```mermaid
flowchart LR
    subgraph "Source Program"
        A["a = 1"]
        B["b = 2"]
        C["c = a + b"]
        D["d = c * 2"]
        E["r = d + 3"]
    end

    subgraph "Dependency Graph for 'r'"
        A2["a = 1"] --> C2["c = a + b"]
        B2["b = 2"] --> C2
        C2 --> D2["d = c * 2"]
        D2 --> E2["r = d + 3"]
    end

    Source --> Analysis["Dependency Analysis"]
    Analysis --> DGraph["Dependency Graph"]
```

This diagram shows:
1. A simple program with assignments
2. The dependency graph when tracking the value of 'r'
3. All operations that contribute to 'r' are included in the graph

Sources: [test/analysis/depgraph.py:227-240](), [test/analysis/depgraph.py:624-636]()

## Visualizing Dependency Graphs

The dependency graph can be visualized as a directed graph where:
- Nodes represent operations on data elements
- Edges represent data flow between operations

In the IDA Pro integration, the graph is visualized by highlighting relevant instructions in the disassembly view, and a graphical representation can be exported to a DOT file.

Sources: [example/ida/depgraph.py:183-184](), [test/analysis/depgraph.py:179-224]()

## Performance Considerations

Dependency analysis can be computationally expensive, especially when:
- Analyzing large functions
- Following memory dependencies
- Including function calls
- Dealing with complex control flow

For best performance:
- Limit the scope to specific functions
- Selectively enable follow_mem and follow_call options
- Use specific target elements rather than analyzing everything

Sources: [example/ida/depgraph.py:146-151]()

## Related Components

The dependency graph system works in conjunction with other Miasm analysis capabilities:

- **IR System**: Provides the code representation analyzed by the dependency graph
- **Expression System**: Defines the data elements tracked in the graph
- **Symbolic Execution**: Can be used alongside dependency graphs for deeper analysis
- **IDA Pro Integration**: Provides a user interface for dependency analysis

Sources: [example/ida/graph_ir.py:10-364](), [test/analysis/depgraph.py:1-1437]()

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/asm/simple.py](example/asm/simple.py)
- [example/expression/solve_condition_stp.py](example/expression/solve_condition_stp.py)
- [example/symbol_exec/single_instr.py](example/symbol_exec/single_instr.py)
- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [test/arch/arm/sem.py](test/arch/arm/sem.py)
- [test/arch/msp430/sem.py](test/arch/msp430/sem.py)
- [test/arch/x86/sem.py](test/arch/x86/sem.py)
- [test/core/parse_asm.py](test/core/parse_asm.py)
- [test/ir/symbexec.py](test/ir/symbexec.py)

</details>



Symbolic execution is a core analysis capability in Miasm that enables the simulation of code execution using symbolic values instead of concrete ones. This approach allows Miasm to reason about program behavior across multiple execution paths and determine what conditions must be satisfied to reach specific parts of a program.

Unlike the Dynamic Symbolic Execution system (covered in [Dynamic Symbolic Execution](#3.4)), the basic symbolic execution engine doesn't integrate with concrete execution but operates purely on symbolic values and Miasm's Intermediate Representation (IR).

## Core Components

The symbolic execution system in Miasm is built around several key components:

```mermaid
graph TD
    subgraph "Core Components"
        SE["SymbolicExecutionEngine"]
        SymbState["Symbolic State\n(symbols)"]
        ExprSimp["Expression Simplifier"]
    end

    subgraph "Inputs"
        IR["IR Blocks"]
        InitState["Initial State"]
        Lifter["Architecture Lifter"]
    end

    subgraph "Operations"
        Eval["Expression Evaluation"]
        Update["State Updates"]
        Execute["Block Execution"]
    end

    Lifter --> SE
    IR --> Execute
    InitState --> SymbState
    SE --> SymbState
    SE --> Eval
    SE --> Update
    SE --> Execute
    Eval --> ExprSimp
    Execute --> Update
```

### SymbolicExecutionEngine

The main class that performs symbolic execution is `SymbolicExecutionEngine`. It maintains the symbolic state and provides methods to evaluate expressions, update the state, and execute IR blocks.

The engine is initialized with an architecture lifter and an optional initial state:

```python
symb = SymbolicExecutionEngine(lifter, initial_state)
```

Key methods include:
- `eval_expr(expr)`: Evaluate an expression in the current context
- `apply_change(dst, src)`: Apply a state change
- `run_at(ircfg, addr)`: Run symbolic execution from a specific address
- `eval_updt_irblock(irblock)`: Evaluate an IR block and update state
- `dump()`: Display the current state

Sources: [example/symbol_exec/single_instr.py:29-33](), [test/ir/symbexec.py:39-45]()

### Symbolic State

The symbolic state in Miasm is represented as a dictionary mapping expressions to their symbolic values. This is stored in the `symbols` attribute of the `SymbolicExecutionEngine` instance.

```mermaid
graph LR
    subgraph "Symbolic State Example"
        RegEAX["ExprId('EAX')"] --> Value1["ExprInt(0x42, 32)"]
        RegEBX["ExprId('EBX')"] --> Value2["ExprId('x', 32)"]
        Memory["ExprMem(0x1000, 32)"] --> Value3["ExprOp('+', ExprId('x', 32), ExprInt(1, 32))"]
    end
```

The state can be initialized with concrete values, symbolic expressions, or a mix of both. Memory is modeled as `ExprMem` expressions that map to their contents.

Sources: [test/ir/symbexec.py:39-60]()

### Expression Evaluation and Simplification

When evaluating expressions, the symbolic execution engine uses the expression simplification system to reduce complex expressions to simpler forms where possible. This helps keep the symbolic state manageable.

```python
# Evaluate an expression and simplify the result
result = symb.eval_expr(expr)
```

Expression simplifications include constant folding, algebraic simplifications, and other transformations defined in the `ExpressionSimplifier` class.

Sources: [miasm/expression/simplifications.py:26-194]()

## Basic Usage

Using symbolic execution in Miasm typically follows these steps:

1. Create a lifter for the target architecture
2. Create an IR control flow graph (IRCFG) from assembly
3. Initialize the symbolic execution engine
4. Run execution on the IRCFG
5. Examine the resulting state

Here's a simple example:

```python
# Initialize architecture and disassembler
loc_db = LocationDB()
machine = Machine("x86_32")
mdis = machine.dis_engine(bin_stream, loc_db=loc_db)
lifter = machine.lifter(loc_db)
ircfg = lifter.new_ircfg()

# Disassemble and lift to IR
asmblock = mdis.dis_block(START_ADDR)
lifter.add_asmblock_to_ircfg(asmblock, ircfg)

# Initialize symbolic execution engine
symb = SymbolicExecutionEngine(lifter)

# Run execution
symb.run_at(ircfg, START_ADDR)

# Display modified registers
symb.dump(mems=False)
```

Sources: [example/symbol_exec/single_instr.py:10-45]()

## Memory Modeling

Memory in symbolic execution is modeled using `ExprMem` expressions. Reading from memory returns the symbolic value stored at that location, or a new `ExprMem` if the location has not been written to yet.

```python
# Read from memory at address 0x1000
val = symb.eval_expr(ExprMem(ExprInt(0x1000, 32), 32))

# Write to memory
symb.apply_change(ExprMem(ExprInt(0x1000, 32), 32), ExprInt(0x42, 32))
```

Memory accesses can involve complex expressions as addresses, and Miasm handles these by maintaining symbolic relationships.

Sources: [test/ir/symbexec.py:66-75](), [test/ir/symbexec.py:124-129]()

## Handling Conditionals

When execution reaches a conditional branch with a symbolic condition, the basic symbolic execution engine doesn't explore both paths. Instead, it returns the conditional expression as the next address.

```python
# If addr is an ExprCond, it represents a conditional branch
if isinstance(addr, ExprCond):
    # Branch condition
    cond = addr.cond
    # True branch
    true_branch = addr.src1
    # False branch
    false_branch = addr.src2
```

To explore multiple paths, you can manually evaluate the expression with different conditions:

```python
# Evaluate true branch
true_addr = symb.eval_expr(addr.replace_expr({cond: ExprInt(1, cond.size)}))

# Evaluate false branch
false_addr = symb.eval_expr(addr.replace_expr({cond: ExprInt(0, cond.size)}))
```

Sources: [example/expression/solve_condition_stp.py:53-68]()

## Applications and Use Cases

### Instruction Semantics Testing

Symbolic execution is used in Miasm to test the semantics of instructions by comparing the symbolic results with expected outcomes.

```python
def compute(asm, inputstate={}, debug=False):
    # Initialize symbolic execution with input state
    sympool = dict(regs_init)
    sympool.update({k: ExprInt(v, k.size) for k, v in viewitems(inputstate)})
    symexec = SymbolicExecutionEngine(lifter, sympool)
    
    # Run execution
    symexec.run_at(ircfg, lbl)
    
    # Check results
    out = {}
    for k, v in viewitems(symexec.symbols):
        if k in EXCLUDE_REGS:
            continue
        elif regs_init.get(k, None) == v:
            continue
        elif isinstance(v, ExprInt):
            out[k] = int(v)
        else:
            out[k] = v
    return out
```

Sources: [test/arch/arm/sem.py:27-54](), [test/arch/x86/sem.py:32-45]()

### Condition Solving

Symbolic execution can be used to solve conditions and find inputs that lead to specific execution paths.

```python
# Evaluate condition with different possible values
cond_group_a = {addr.cond: ExprInt(0, addr.cond.size)}
cond_group_b = {addr.cond: ExprInt(1, addr.cond.size)}
addr_a = expr_simp(symbexec.eval_expr(addr.replace_expr(cond_group_a), {}))
addr_b = expr_simp(symbexec.eval_expr(addr.replace_expr(cond_group_b), {}))

# Create states for both branches
states_todo.add((addr_a, symbexec.symbols.copy(), tuple(list(conds) + list(viewitems(cond_group_a)))))
states_todo.add((addr_b, symbexec.symbols.copy(), tuple(list(conds) + list(viewitems(cond_group_b)))))
```

Once path constraints are collected, they can be sent to SMT solvers like Z3 or STP to find satisfying assignments.

Sources: [example/expression/solve_condition_stp.py:55-68](), [example/expression/solve_condition_stp.py:145-197]()

## Extensions and Related Systems

### ESETrackModif

`ESETrackModif` extends the basic symbolic execution engine to track modified expressions. This is particularly useful for dependency analysis.

```python
class ESETrackModif(EmulatedSymbExec):
    """Extension of EmulatedSymbExec to be used by DSE engines
    
    Add the tracking of modified expressions, and the ability to symbolize
    memory areas
    """
    
    def __init__(self, *args, **kwargs):
        super(ESETrackModif, self).__init__(*args, **kwargs)
        self.modified_expr = set() # Expr modified since the last reset
        self.dse_memory_range = [] # List/Intervals of memory addresses to symbolize
        self.dse_memory_to_expr = None # function(addr) -> Expr used to symbolize
```

Sources: [miasm/analysis/dse.py:95-109]()

### Dynamic Symbolic Execution

The Dynamic Symbolic Execution (DSE) system builds on top of basic symbolic execution, combining concrete execution with symbolic tracking to explore multiple execution paths and generate inputs for path exploration.

```python
class DSEEngine(object):
    """Dynamic Symbolic Execution Engine
    
    This class aims to be overridden for each specific purpose
    """
    SYMB_ENGINE = ESETrackModif
    
    def __init__(self, machine, loc_db):
        # ... setup ...
        self.symb = None # SymbolicExecutionEngine
        # ... more setup ...
```

See [Dynamic Symbolic Execution](#3.4) for more details.

Sources: [miasm/analysis/dse.py:158-188]()

## Relationship to Other Components

```mermaid
graph TD
    subgraph "Core IR System"
        IR["IR Representation"]
        Lifter["Architecture Lifter"]
    end
    
    subgraph "Expression System"
        Expr["Expressions"]
        ExprSimp["Expression Simplifier"]
    end
    
    subgraph "Analysis Tools"
        SymbExec["Symbolic Execution"]
        DSE["Dynamic Symbolic Execution"]
        DepGraph["Dependency Analysis"]
    end
    
    IR --> SymbExec
    Lifter --> SymbExec
    Expr --> SymbExec
    ExprSimp --> SymbExec
    
    SymbExec --> DSE
    SymbExec --> DepGraph
```

The symbolic execution engine is a central component in Miasm's analysis capabilities:

1. It builds on the IR system, which provides a platform-independent representation of code
2. It uses the expression system to represent and manipulate symbolic values
3. It serves as a foundation for more advanced analyses like dynamic symbolic execution and dependency tracking

Sources: [miasm/analysis/depgraph.py:187-188](), [miasm/analysis/dse.py:158-502]()

## Example: Symbolic Execution of a Single Instruction

Here's a complete example showing how to symbolically execute a single instruction and examine the result:

```python
from miasm.analysis.binary import Container
from miasm.analysis.machine import Machine
from miasm.ir.symbexec import SymbolicExecutionEngine
from miasm.core.locationdb import LocationDB

# Setup
START_ADDR = 0
machine = Machine("x86_32")
loc_db = LocationDB()

# Assemble and disassemble a MOV instruction
line = machine.mn.fromstring("MOV EAX, EBX", loc_db, 32)
asm = machine.mn.asm(line)[0]

# Get block
cont = Container.from_string(asm, loc_db=loc_db)
mdis = machine.dis_engine(cont.bin_stream, loc_db=loc_db)
mdis.lines_wd = 1
asm_block = mdis.dis_block(START_ADDR)

# Translate ASM -> IR
lifter = machine.lifter_model_call(mdis.loc_db)
ircfg = lifter.new_ircfg()
lifter.add_asmblock_to_ircfg(asm_block, ircfg)

# Instantiate symbolic execution engine
symb = SymbolicExecutionEngine(lifter)

# Run symbolic execution
symb.run_at(ircfg, START_ADDR)

# Check results
eax, ebx = lifter.arch.regs.EAX, lifter.arch.regs.EBX
assert symb.symbols[eax] == ebx  # EAX should now equal EBX
```

This example shows how the symbolic execution engine tracks the effects of instructions and updates its symbolic state accordingly.

Sources: [example/symbol_exec/single_instr.py:2-45]()

---

# Page: Dynamic Symbolic Execution

# Dynamic Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [test/ir/translators/smt2.py](test/ir/translators/smt2.py)
- [test/ir/translators/z3_ir.py](test/ir/translators/z3_ir.py)

</details>



## Purpose and Scope

This document describes the Dynamic Symbolic Execution (DSE) system in Miasm, which enables symbolic execution alongside concrete execution to explore program paths and solve constraints. For information about standard symbolic execution without the dynamic component, see [Symbolic Execution](#3.3).

Dynamic Symbolic Execution in Miasm offers the ability to:
- Run symbolic execution in parallel with concrete execution
- Track and collect path constraints during execution
- Generate new inputs to reach unexplored code paths
- Interact with external SMT solvers like Z3 to solve constraints

## Architecture Overview

Dynamic Symbolic Execution in Miasm combines concrete emulation with symbolic reasoning to explore program paths that might be difficult to reach through other analysis methods.

```mermaid
flowchart TB
    subgraph "DSE Core Components"
        DSEEngine["DSEEngine"]
        ESETrackModif["ESETrackModif"]
        DSEPathConstraint["DSEPathConstraint"]
    end

    subgraph "External Components"
        Z3["Z3 Solver"]
        EmulationEngine["Jitter Emulation"]
    end

    subgraph "Code Coverage Methods"
        CodeCov["Code Coverage"]
        BranchCov["Branch Coverage"]
        PathCov["Path Coverage"]
    end

    DSEEngine --> ESETrackModif
    DSEPathConstraint --> DSEEngine
    DSEPathConstraint --> Z3
    DSEEngine --> EmulationEngine
    DSEPathConstraint --> CodeCov
    DSEPathConstraint --> BranchCov
    DSEPathConstraint --> PathCov
```

The DSE system works by attaching to a concrete emulation (jitter), tracking symbolic state while the concrete emulation drives execution, and generating constraints at branch points to find alternative paths.

Sources: [miasm/analysis/dse.py:158-733](), [miasm/analysis/dse.py:1-49]()

## Core Components

### DSEEngine Base Class

`DSEEngine` is the main class that coordinates dynamic symbolic execution. It manages:

- Attaching to a concrete emulator (jitter)
- Synchronizing symbolic and concrete state
- Handling branch points
- Tracking memory and register values

```mermaid
classDiagram
    class DSEEngine {
        +jitter: JitLoad
        +symb: ESETrackModif
        +symb_concrete: ESENoVMSideEffects
        +handler: dict
        +instrumentation: dict
        +attach(emulator)
        +prepare()
        +handle(cur_addr)
        +update_state(assignblk)
        +update_state_from_concrete(cpu, mem)
        +eval_expr(expr)
        +memory_to_expr(addr)
        +symbolize_memory(memory_range)
    }
    
    class ESETrackModif {
        +modified_expr: set
        +dse_memory_range: list
        +mem_read(expr_mem)
        +mem_write(expr, data)
        +reset_modified()
        +apply_change(dst, src)
    }
    
    DSEEngine --> ESETrackModif: uses
```

The `DSEEngine` is designed to be extended for specific use cases and provides the infrastructure for synchronizing between concrete and symbolic execution.

Sources: [miasm/analysis/dse.py:158-502]()

### Symbolic Execution with Modification Tracking

`ESETrackModif` extends the standard emulated symbolic execution engine to track modifications and symbolize memory areas:

- Tracks all expressions modified during execution
- Allows symbolizing specific memory regions
- Provides custom memory read and write operations

This component is crucial for maintaining the symbolic state and tracking changes during execution.

Sources: [miasm/analysis/dse.py:95-147]()

### Path Constraint Management

`DSEPathConstraint` extends `DSEEngine` to manage path constraints and produce new solutions for alternative paths:

```mermaid
flowchart TD
    A["Concrete Execution Branch"] -->|"Condition (c)"| B["Path Taken"]
    A -->|"NOT Condition (!c)"| C["Path Not Taken"]
    
    D["DSEPathConstraint"]
    D -->|"Records constraint (c)"| E["Current Solution"]
    D -->|"Solves for (!c)"| F["New Solution\nto explore alternative path"]
    
    G["Z3 Solver"] --> F
```

Key features include:

- Different solution strategies (code coverage, branch coverage, path coverage)
- Integration with Z3 solver for constraint solving
- Methods to check satisfiability of alternative paths

Sources: [miasm/analysis/dse.py:504-733](), [test/ir/translators/z3_ir.py:1-178]()

## Path Exploration Strategies

Miasm's DSE offers three different strategies for path exploration:

| Strategy | Constant | Description |
|----------|----------|-------------|
| Code Coverage | `PRODUCE_SOLUTION_CODE_COV` | Generates a solution if the destination address has never been seen |
| Branch Coverage | `PRODUCE_SOLUTION_BRANCH_COV` | Generates a solution if the current branch has never been taken |
| Path Coverage | `PRODUCE_SOLUTION_PATH_COV` | Generates a solution if the current execution path has never been taken |

These strategies offer different trade-offs between exploration depth and breadth.

Sources: [miasm/analysis/dse.py:520-529](), [miasm/analysis/dse.py:587-619]()

## Z3 Integration

DSE in Miasm integrates with the Z3 SMT solver to solve path constraints and generate new inputs:

```mermaid
sequenceDiagram
    participant DSE as "DSEPathConstraint"
    participant Translator as "Z3 Translator"
    participant Solver as "Z3 Solver"
    
    DSE->>DSE: Collect path constraints
    DSE->>Translator: Translate constraints to Z3
    Translator->>DSE: Return Z3 expressions
    DSE->>Solver: Add constraints
    DSE->>Solver: Check satisfiability
    Solver->>DSE: Return SAT/UNSAT
    DSE->>Solver: Get model (if SAT)
    Solver->>DSE: Return solution model
    DSE->>DSE: Generate new inputs from model
```

Key aspects of Z3 integration:

1. Translation of Miasm expressions to Z3 expressions
2. Path constraint collection and solving
3. Generation of concrete inputs from solver models

Sources: [miasm/ir/translators/z3_ir.py:1-178](), [miasm/analysis/dse.py:400-412]()

## Memory Symbolization

One key feature of DSE is the ability to symbolize memory regions:

```python
def symbolize_memory(self, memory_range):
    """Register a range of memory addresses to symbolize
    @memory_range: object with support of __in__ operation (intervals, list, ...)
    """
    self.symb.dse_memory_range = memory_range
    self.symb.dse_memory_to_expr = self.memory_to_expr
```

When memory is symbolized, reads from those memory regions will return symbolic variables instead of concrete values. This allows analysis of how memory values affect program flow.

Sources: [miasm/analysis/dse.py:495-501]()

## Usage Example

Here's a typical workflow for using DSE in Miasm:

```python
# Create a DSE engine
dse = DSEPathConstraint(machine, loc_db)

# Attach to a jitter (concrete emulator)
dse.attach(jitter)

# Symbolize memory if needed
dse.symbolize_memory(memory_range)

# Update state from concrete execution
dse.update_state_from_concrete(cpu=True, mem=True)

# Run the emulation
jitter.init_run(entry_point)
jitter.continue_run()

# Explore new solutions
for solution_id, model in dse.new_solutions.items():
    # Use model to generate new input
    # ...
```

## Practical Applications

Dynamic Symbolic Execution in Miasm has several practical applications:

1. **Vulnerability Discovery**: Generate inputs that trigger potential vulnerabilities
2. **Test Case Generation**: Automatically create test cases that exercise different code paths
3. **Reverse Engineering**: Understand program behavior by exploring different execution paths
4. **Protocol Analysis**: Reconstruct protocol specifications by exploring different message handling paths
5. **Malware Analysis**: Identify malware behavior that would be triggered under specific conditions

## Limitations and Considerations

1. **Path Explosion**: The number of paths can grow exponentially with program size
2. **Solver Limitations**: SMT solvers may not be able to solve complex constraints
3. **Memory Constraints**: Tracking too many memory dependencies can overwhelm the solver
4. **External Environment**: Interactions with the system or network can be difficult to model

Sources: [miasm/analysis/dse.py:37-49]()

## Integration with Other Miasm Components

DSE in Miasm is designed to work with other components of the framework:

```mermaid
flowchart LR
    subgraph "Core Components"
        ExprSystem["Expression System"]
        IR["IR System"]
    end
    
    subgraph "Analysis"
        SymbExec["Symbolic Execution"]
        DSE["Dynamic Symbolic Execution"]
        DepGraph["Dependency Graph"]
    end
    
    subgraph "Emulation"
        Jitter["JIT Compilation"]
        Sandbox["Sandbox Environment"]
    end
    
    ExprSystem --> SymbExec
    ExprSystem --> DSE
    IR --> SymbExec
    IR --> DSE
    SymbExec --> DSE
    DSE --> Jitter
    Jitter --> Sandbox
    DSE --> DepGraph
```

DSE relies on the expression system for representation, the IR system for code structure, and the jitter for concrete execution. It can also feed into the dependency graph for additional analysis.

Sources: [miasm/analysis/dse.py:158-204](), [miasm/analysis/depgraph.py:1-975]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/core/bin_stream.py](miasm/core/bin_stream.py)
- [test/core/utils.py](test/core/utils.py)

</details>



## Purpose and Scope

This document covers Miasm's binary analysis capabilities, focusing on tools and components for analyzing binary files, including loading, stream manipulation, and address space representation. This forms the foundation upon which disassembly and function identification are built. For information on architecture-specific disassembly, see [Architecture Support](#2.3), and for the Intermediate Representation system that binaries are lifted to, see [Intermediate Representation (IR)](#2.2).

## Binary Stream System

The binary stream system provides abstractions for accessing binary data from various sources. It serves as the foundational layer for all binary analysis operations in Miasm.

### Core Binary Stream Class

The `bin_stream` class is the base class for all binary stream implementations. It provides methods for reading binary data with support for different endianness and atomic access modes.

```mermaid
classDiagram
    class bin_stream {
        +endianness
        +_cache
        +CACHE_SIZE
        +_atomic_mode
        +enter_atomic_mode()
        +leave_atomic_mode()
        +getbytes(start, l)
        +getbits(start, n)
        +get_u8(addr, endianness)
        +get_u16(addr, endianness)
        +get_u32(addr, endianness)
        +get_u64(addr, endianness)
    }
    class bin_stream_str {
        +bin
        +offset
        +base_address
        +l
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    class bin_stream_file {
        +bin
        +base_address
        +l
        +offset
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    class bin_stream_container {
        +bin
        +l
        +offset
        +is_addr_in(ad)
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    class bin_stream_pe {
        +endianness
    }
    class bin_stream_elf {
        +endianness
    }
    class bin_stream_vm {
        +offset
        +base_offset
        +vm
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    bin_stream <|-- bin_stream_str
    bin_stream <|-- bin_stream_file
    bin_stream <|-- bin_stream_container
    bin_stream <|-- bin_stream_vm
    bin_stream_container <|-- bin_stream_pe
    bin_stream_container <|-- bin_stream_elf
```

Sources: [miasm/core/bin_stream.py:27-320]()

### Binary Stream Implementations

Miasm provides several implementations of the binary stream interface to handle different data sources:

| Class | Description | Use Cases |
|-------|-------------|-----------|
| `bin_stream_str` | Handles binary data from in-memory strings | Small binary snippets, testing |
| `bin_stream_file` | Accesses binary data from files | Loading executables from disk |
| `bin_stream_container` | Works with binary containers (abstract) | Base class for containers |
| `bin_stream_pe` | Specialized for PE format | Windows executables |
| `bin_stream_elf` | Specialized for ELF format | Linux/Unix executables |
| `bin_stream_vm` | Accesses memory from a virtual machine | Runtime analysis |

Sources: [miasm/core/bin_stream.py:172-320]()

### Binary Data Access

The binary stream system provides several methods to access binary data:

1. **Byte Access**: Reading raw bytes from specified offsets
   - `getbytes(start, l)`: Read `l` bytes starting at `start`
   - `readbs(l)`: Read `l` bytes from current offset and advance

2. **Structured Data Access**: Reading structured data with proper endianness handling
   - `get_u8(addr)`: Read unsigned byte
   - `get_u16(addr)`: Read unsigned 16-bit word
   - `get_u32(addr)`: Read unsigned 32-bit dword
   - `get_u64(addr)`: Read unsigned 64-bit qword

3. **Bit-level Access**: Reading specific bits
   - `getbits(start, n)`: Read `n` bits starting at bit position `start`

Sources: [miasm/core/bin_stream.py:61-169]()

## Binary Analysis Flow

The following diagram illustrates the typical flow of binary analysis in Miasm:

```mermaid
graph TD
    BinaryFile["Binary File"] --> BinStream["Binary Stream Creation"]
    BinStream -->|"bin_stream_file"| FileAccess["File Access"]
    BinStream --> |"bin_stream_str"| MemoryAccess["Memory Access"]
    BinStream --> |"bin_stream_container"| ContainerAccess["Container Access"]
    
    ContainerAccess --> PEELF["PE/ELF Parsing"]
    PEELF --> |"bin_stream_pe/bin_stream_elf"| StructuredAccess["Structured Access"]
    
    FileAccess --> Machine["Architecture Detection"]
    MemoryAccess --> Machine
    StructuredAccess --> Machine
    
    Machine --> Disassembler["Disassembly Process"]
    Disassembler --> AsmCFG["Assembly Control Flow Graph"]
    AsmCFG --> Lifter["IR Lifting"]
    Lifter --> IRCFG["IR Control Flow Graph"]
    
    IRCFG --> Analysis["Analysis Phase"]
    Analysis --> SymbolicExecution["Symbolic Execution"]
    Analysis --> DataFlow["Data Flow Analysis"]
    Analysis --> DepGraph["Dependency Graph"]
```

The binary analysis process begins with loading a binary file through one of the binary stream implementations. The stream is then used to access the binary data for parsing, disassembly, and further analysis.

Sources: [miasm/core/bin_stream.py:27-320]()

## Binary Container Handling

Binary containers (like PE and ELF) are handled through specialized binary stream implementations. These provide access to the virtual address space of the binary, mapping file offsets to virtual addresses as defined in the binary's headers.

### Virtual Address Space Representation

Container-based binary streams abstract the virtual address space of a binary:

```mermaid
graph LR
    subgraph "Binary Container"
        BinFile["File on Disk"] --> LoadProcess["Loading Process"]
        LoadProcess --> VirtAddressSpace["Virtual Address Space"]
        
        subgraph "Virtual Address Management"
            VirtAddressSpace --> Sections["Sections"]
            Sections --> Section1["Section 1\n(code)"]
            Sections --> Section2["Section 2\n(data)"]
            Sections --> Section3["Section 3\n(imports)"]
            
            VirtAddressSpace --> ImportResolution["Import Resolution"]
            VirtAddressSpace --> ExportTable["Export Table"]
        end
    end
    
    VirtAddressSpace --> BinStreamContainer["bin_stream_container"]
    BinStreamContainer --> |"is_addr_in()"| AddressValidation["Address Validation"]
    BinStreamContainer --> |"get()"| DataRetrieval["Data Retrieval"]
```

The container's virtual address space provides methods to:
- Check if an address is valid (`is_addr_in`)
- Retrieve data from a virtual address range
- Map between file offsets and virtual addresses

Sources: [miasm/core/bin_stream.py:242-286]()

## Atomic Mode for Performance

Binary streams support an "atomic mode" for caching repeated reads, which can significantly improve performance:

```mermaid
sequenceDiagram
    participant Client as "Analysis Client"
    participant Stream as "bin_stream"
    participant Cache as "Cache System"
    participant Source as "Data Source"
    
    Client->>Stream: enter_atomic_mode()
    Stream->>Cache: Initialize cache
    
    Client->>Stream: getbytes(addr1, len1)
    Stream->>Cache: Check cache for (addr1, len1)
    Cache-->>Stream: Not found in cache
    Stream->>Source: Retrieve bytes
    Source-->>Stream: Return bytes
    Stream->>Cache: Store in cache
    Stream-->>Client: Return bytes
    
    Client->>Stream: getbytes(addr1, len1)
    Stream->>Cache: Check cache for (addr1, len1)
    Cache-->>Stream: Found in cache
    Stream-->>Client: Return cached bytes
    
    Client->>Stream: leave_atomic_mode()
    Stream->>Cache: Discard cache
```

The atomic mode provides a performance optimization for cases where the same data is read multiple times, such as during recursive disassembly or data flow analysis.

Sources: [miasm/core/bin_stream.py:49-60](), [miasm/core/bin_stream.py:64-78]()

## Integration with Miasm Ecosystem

Binary analysis in Miasm integrates with other components to provide a comprehensive analysis framework:

```mermaid
graph TD
    subgraph "Binary Analysis"
        BinStream["Binary Stream"] --> BinContainer["Binary Container"]
        BinContainer --> VirtAddressSpace["Virtual Address Space"]
    end
    
    subgraph "Architecture Support"
        VirtAddressSpace --> Disassembler["Disassembler"]
        Disassembler --> AsmCFG["Assembly CFG"]
    end
    
    subgraph "IR System"
        AsmCFG --> Lifter["IR Lifter"]
        Lifter --> IRCFG["IR CFG"]
    end
    
    subgraph "Analysis Capabilities"
        IRCFG --> DataFlow["Data Flow Analysis"]
        IRCFG --> DepGraph["Dependency Graph"]
        IRCFG --> SymbExec["Symbolic Execution"]
        SymbExec --> DSE["Dynamic Symbolic Execution"]
    end
    
    subgraph "Emulation"
        VirtAddressSpace --> JIT["JIT Compilation"]
        VirtAddressSpace --> Sandbox["Sandbox Environment"]
    end
```

The binary analysis components provide the foundation for:
- Disassembly of binary code into architecture-specific assembly
- Construction of control flow graphs
- Lifting of assembly to intermediate representation for further analysis
- Emulation of binary code through JIT compilation and sandboxing

Sources: [miasm/core/bin_stream.py:27-320]()

## Key Methods for Binary Analysis

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getbytes(start, l)` | Read bytes from a specific offset | All binary streams |
| `readbs(l)` | Read bytes and advance offset | All binary streams except base |
| `get_u8/16/32/64(addr)` | Read structured data | Base binary stream |
| `getbits(start, n)` | Read specific bits | Base binary stream |
| `is_addr_in(ad)` | Check if address is valid | Container-based streams |
| `enter_atomic_mode()` | Enable caching for repeated reads | Base binary stream |
| `leave_atomic_mode()` | Disable caching | Base binary stream |

Sources: [miasm/core/bin_stream.py:27-320]()

## Endianness Handling

Binary analysis in Miasm supports both little and big endian formats. The endianness is determined:
- For container-based streams, from the binary format itself
- For VM-based streams, from the VM's configuration
- For other streams, defaulting to little endian unless specified

Proper endianness handling is crucial for correct interpretation of multi-byte values in binary files of different architectures.

Sources: [miasm/core/bin_stream.py:119-169](), [miasm/core/bin_stream.py:278-286](), [miasm/core/bin_stream.py:292-299]()

---

# Page: Emulation System

# Emulation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/jitter/jitcore_cc_base.py](miasm/jitter/jitcore_cc_base.py)
- [miasm/jitter/jitcore_gcc.py](miasm/jitter/jitcore_gcc.py)
- [miasm/jitter/jitcore_llvm.py](miasm/jitter/jitcore_llvm.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)
- [optional_requirements.txt](optional_requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/arch/x86/unit/mn_seh.py](test/arch/x86/unit/mn_seh.py)
- [test/os_dep/common.py](test/os_dep/common.py)

</details>



The Emulation System in Miasm provides facilities for executing binary code within a controlled environment. It enables dynamic analysis of binaries, testing code behaviors, and observing runtime characteristics without running code natively on the host system. This allows for safer analysis of potentially malicious code and extensive instrumentation capabilities.

For related systems, see [Symbolic Execution](#3.3) for static analysis using symbolic values and [Dynamic Symbolic Execution](#3.4) for combining concrete execution with symbolic constraints.

## Architecture Overview

```mermaid
graph TD
    IRBlock["IR Block"] --> JIT["JIT Compilation"]
    JIT --> VM["Virtual Machine Manager"]
    Binary["Binary File"] --> Loader["Binary Loader"]
    Loader --> Sandbox["Sandbox Environment"]
    VM --> Sandbox
    Sandbox --> OSEmulation["OS API Emulation"]
```

The Emulation System consists of several interconnected components:

1. **JIT Compilation**: Converts IR blocks to executable native code
2. **Virtual Machine Manager (VmMngr)**: Handles memory management and CPU state
3. **Sandbox Environment**: Provides a controlled execution context
4. **OS API Emulation**: Simulates operating system functions
5. **Binary Loaders**: Handle different executable formats (PE, ELF)

Sources: [miasm/jitter/jitcore_cc_base.py](), [miasm/jitter/jitcore_gcc.py](), [miasm/jitter/jitcore_llvm.py](), [setup.py:154-277]()

## JIT Compilation System

The Just-In-Time (JIT) compilation system converts Miasm's IR to native executable code for efficient execution. Miasm provides multiple JIT backends to balance performance and compatibility across platforms.

```mermaid
graph TD
    IRBlock["IR Block"] --> JitCore["JitCore"] 
    JitCore --> JitCc["JitCore_Cc_Base"]
    JitCore --> JitPython["Python JIT"]
    JitCc --> JitGcc["JitCore_Gcc"]
    JitCc --> JitLLVM["JitCore_LLVM"]
    
    JitGcc --> GCC["GCC Compiler"]
    JitLLVM --> LLVM["LLVM Library"]
    
    GCC --> SharedLib["Shared Library (.so/.dll)"]
    LLVM --> LLVMFunc["LLVM Function"]
    
    SharedLib --> Exec["Execute Native Code"]
    LLVMFunc --> Exec
    JitPython --> Exec
```

### JIT Backends

Miasm offers three JIT backends:

| Backend | Class | Description | Performance | Platform Support |
|---------|-------|-------------|------------|------------------|
| GCC | `JitCore_Gcc` | Uses system GCC to compile | Fast | All with GCC |
| LLVM | `JitCore_LLVM` | Uses LLVM for optimized compilation | Fast | All with LLVM |
| Python | Built-in | Pure Python implementation | Slow | All |

The GCC and LLVM backends both inherit from `JitCore_Cc_Base`, which provides common functionality for C compiler-based backends.

Sources: [miasm/jitter/jitcore_cc_base.py](), [miasm/jitter/jitcore_gcc.py](), [miasm/jitter/jitcore_llvm.py]()

### JIT Core Implementation 

```mermaid
graph TD
    JitCore_Gcc["JitCore_Gcc Class"] --> init["__init__(lifter, bin_stream)"]
    JitCore_Gcc --> deleteCB["deleteCB(offset)"]
    JitCore_Gcc --> load_code["load_code(label, fname_so)"]
    JitCore_Gcc --> add_block["add_block(block)"]
    JitCore_Gcc --> gen_C_source["gen_C_source(lifter, func_code)"]
    
    add_block --> gen_c_code["gen_c_code(block)"]
    gen_c_code --> compile["Compile with GCC"]
    compile --> cache["Cache in tempdir"]
    
    JitCore_Gcc --> Jitgcc["Jitgcc Module"]
    Jitgcc --> gcc_exec_block["gcc_exec_block"]
    
    load_code --> ctypes["ctypes.cdll.LoadLibrary"]
```

The JIT compilation process:

1. IR blocks are converted to C code
2. The C code is compiled to a shared library using the selected backend
3. The compiled code is loaded and executed
4. Compiled functions are cached to avoid recompilation

The JIT system supports multiple CPU architectures through architecture-specific modules:
- JitCore_x86 (x86/x64)
- JitCore_arm (ARM)
- JitCore_aarch64 (AArch64)
- JitCore_msp430 (MSP430)
- JitCore_mips32 (MIPS32)
- JitCore_ppc32 (PowerPC32)
- JitCore_m68k (Motorola 68000)

Sources: [setup.py:155-277](), [miasm/jitter/jitcore_gcc.py:16-142](), [miasm/jitter/jitcore_llvm.py:18-145]()

## Virtual Machine Management

The Virtual Machine Manager (`VmMngr`) provides memory management and CPU state tracking for the emulation environment.

```mermaid
graph TD
    VmMngr["VmMngr"] --> MemoryMgmt["Memory Management"]
    VmMngr --> ExcHandling["Exception Handling"]
    VmMngr --> CPUState["CPU State"]
    
    MemoryMgmt --> PagesMgmt["Page Management"]
    MemoryMgmt --> Permissions["Page Permissions (R/W/X)"]
    
    ExcHandling --> MemFault["Memory Access Fault"]
    ExcHandling --> DivZero["Division by Zero"]
    ExcHandling --> BadInstr["Invalid Instruction"]
    
    CPUState --> Registers["Register State"]
    CPUState --> Flags["CPU Flags"]
```

### Memory Management

VmMngr implements a paged memory model with the following features:

- Pages with read, write, and execute permissions
- Memory protection exceptions
- Memory mapping functions

Memory permissions are defined in [miasm/jitter/csts.py]():

| Constant | Value | Description |
|----------|-------|-------------|
| PAGE_READ | 1 | Read permission |
| PAGE_WRITE | 2 | Write permission |
| PAGE_EXEC | 4 | Execute permission |

Sources: [setup.py:156-162](), [miasm/jitter/csts.py]()

## Sandbox Environment

The Sandbox component provides a high-level interface for emulation, handling execution flow, system call emulation, and execution control.

```mermaid
graph TD
    SandboxBase["Sandbox"] --> OS["OS"]
    SandboxBase --> Arch["Arch"]
    
    OS --> OS_Win["OS_Win"]
    OS --> OS_Linux["OS_Linux"]
    
    Arch --> ArchX86["x86 Architecture"]
    Arch --> ArchARM["ARM Architecture"]
    Arch --> ArchMIPS["MIPS Architecture"]
    
    OS_Win --> WinAPI["Windows API Emulation"]
    OS_Win --> SEH["SEH Handling"]
    OS_Win --> PELoader["PE Loader"]
    
    OS_Linux --> LinuxAPI["Linux API Emulation"]
    OS_Linux --> ELFLoader["ELF Loader"]
```

The Sandbox class hierarchy provides:

- OS-specific functionality (Windows/Linux)
- Architecture-specific capabilities
- Binary loading and execution
- Debugging interfaces

### Sandbox Usage

The Sandbox class provides methods for:

- Loading binaries (`__init__`)
- Running emulation (`run`)
- Direct function calls (`call`)
- Debugging and tracing (`set_trace_log`)
- Command-line argument handling (`parser`)

Sources: [miasm/analysis/sandbox.py:18-149](), [miasm/analysis/sandbox.py:185-283](), [example/jitter/unpack_generic.py:1-54]()

## OS API Emulation

The emulation system includes OS API emulation, particularly for Windows, to allow binaries to execute as they would in their native environment.

```mermaid
graph TD
    winobjs["c_winobjs Class"] --> heap["heap Object"]
    winobjs --> handle_pool["handle_generator"]
    winobjs --> allocated_pages["allocated_pages Dict"]
    winobjs --> files_hwnd["files_hwnd Dict"]
    winobjs --> cryptcontext["cryptcontext Dict"]
    
    kernel32["Win32 API Functions"] --> kernel32_CreateFile["CreateFile"]
    kernel32 --> kernel32_ReadFile["ReadFile"]
    kernel32 --> kernel32_VirtualAlloc["VirtualAlloc"]
    kernel32 --> kernel32_GlobalAlloc["GlobalAlloc"]
    
    advapi32["Advapi32 Functions"] --> advapi32_CryptAcquireContext["CryptAcquireContext"]
    advapi32 --> advapi32_CryptCreateHash["CryptCreateHash"]
    
    SEH["SEH Handling"] --> set_win_fs_0["set_win_fs_0"]
    SEH --> fake_seh_handler["fake_seh_handler"]
    SEH --> build_teb["build_teb"]
```

### Windows API Emulation

Windows API emulation is implemented in `win_api_x86_32.py` and includes emulation for:

- Memory management (HeapAlloc, VirtualAlloc, GlobalAlloc)
- File operations (CreateFile, ReadFile)
- Process and thread management
- Cryptographic functions
- Registry operations

### Structured Exception Handling (SEH)

Windows SEH is emulated in `win_api_x86_32_seh.py`, allowing binaries with exception handling to execute properly.

Sources: [miasm/os_dep/win_api_x86_32.py:89-1040](), [miasm/os_dep/win_api_x86_32_seh.py:51-590](), [test/arch/x86/unit/mn_seh.py:1-109]()

## Binary Loading

The emulation system includes loaders for various binary formats, primarily PE (Windows) and ELF (Linux).

```mermaid
graph TD
    BinaryFile["Binary File"] --> Loader["Binary Loader"]
    
    Loader --> PE["PE Loader"]
    Loader --> ELF["ELF Loader"]
    
    PE --> LoadPE["vm_load_pe"]
    PE --> LoadPEDeps["vm_load_pe_and_dependencies"]
    
    LoadPE --> SetupMemory["Setup Memory Pages"]
    LoadPE --> ResolveImports["Resolve Imports"]
    
    PE --> ImportRec["Import Reconstruction"]
    ImportRec --> ImpRecStrategy["ImpRecStrategy Class"]
    
    ELF --> LoadELF["vm_load_elf"]
```

### PE Loading

PE loading is implemented in `miasm/jitter/loader/pe.py` and provides:

- Loading PE headers and sections
- Import resolution
- DLL dependency handling
- Import reconstruction for packed binaries

### Key Functions

| Function | Description |
|----------|-------------|
| `vm_load_pe` | Loads a PE file into the virtual memory |
| `vm_load_pe_libs` | Loads DLL dependencies |
| `vm_load_pe_and_dependencies` | Recursively loads a PE and all its dependencies |
| `preload_pe` | Resolves imports for a loaded PE |
| `get_pe_dependencies` | Extracts DLL dependencies from a PE |

Sources: [miasm/jitter/loader/pe.py:24-800](), [example/jitter/unpack_generic.py:1-54]()

## Putting It All Together

The complete emulation flow typically involves:

1. **Loading the binary**: Using the appropriate loader for the file format
2. **Setting up the sandbox**: Configuring the OS environment and architecture
3. **JIT compilation**: Converting code blocks to executable native code
4. **Execution**: Running the code with appropriate hooks and callbacks
5. **Analysis**: Collecting execution data and handling results

### Example: Unpacking a Windows Binary

Here's how the various components interact in a typical use case:

```mermaid
graph TD
    PE["PE Binary"] --> Sandbox["Sandbox_Win_x86_32"]
    Sandbox --> JIT["JitCore_Gcc"]
    Sandbox --> APIEmul["Windows API Emulation"]
    Sandbox --> VmMngr["VmMngr"]
    
    JIT --> IRBlocks["IR Blocks"]
    IRBlocks --> NativeCode["Native Code"]
    
    Sandbox --> Run["sandbox.run()"]
    Run --> Error["Exception Handling"]
    
    Error --> ImpRec["Import Reconstruction"]
    ImpRec --> Dump["Dump Unpacked Binary"]
```

This example shows how the emulation system can be used to unpack a packed Windows binary, allowing for further static analysis.

Sources: [example/jitter/unpack_generic.py:1-54](), [miasm/jitter/loader/pe.py:700-790]()

## Limitations and Considerations

- Performance trade-offs between different JIT backends
- Incomplete API emulation for complex OS interactions
- Memory usage for large binaries or extensive emulation

The emulation system provides a powerful framework for dynamic analysis, but complete OS emulation is an ongoing development effort.

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [miasm/jitter/jitcore_cc_base.py](miasm/jitter/jitcore_cc_base.py)
- [miasm/jitter/jitcore_gcc.py](miasm/jitter/jitcore_gcc.py)
- [miasm/jitter/jitcore_llvm.py](miasm/jitter/jitcore_llvm.py)
- [optional_requirements.txt](optional_requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/arch/x86/unit/mn_seh.py](test/arch/x86/unit/mn_seh.py)
- [test/os_dep/common.py](test/os_dep/common.py)

</details>



## Purpose and Scope

The JIT (Just-In-Time) Compilation system is a key component of Miasm's emulation framework that dynamically converts Intermediate Representation (IR) blocks into native executable code. This system enables efficient execution of binary code during analysis by compiling blocks on-demand rather than interpreting them instruction by instruction. This page covers the architecture, components, workflow, and backend implementations of Miasm's JIT compilation system. For information about the Sandbox Environment that utilizes the JIT, see [Sandbox Environment](#4.2).

## Overview

Miasm's JIT system translates the IR blocks generated by the architecture-specific lifters into efficient native code that can be executed directly on the host machine. This compilation happens at runtime, allowing for dynamic code analysis and emulation.

```mermaid
flowchart TB
    subgraph "JIT Compilation System"
        JitCore["JitCore (Base Class)"]
        JitCore_Cc_Base["JitCore_Cc_Base (C Compiler Base)"]
        JitCore_Gcc["JitCore_Gcc (GCC Backend)"]
        JitCore_LLVM["JitCore_LLVM (LLVM Backend)"]
        
        JitCore --> JitCore_Cc_Base
        JitCore_Cc_Base --> JitCore_Gcc
        JitCore --> JitCore_LLVM
    end
    
    subgraph "Native Components"
        VmMngr["VmMngr (Memory Manager)"]
        JitCore_Arch["JitCore_arch (x86, ARM, etc.)"]
        Jitgcc["Jitgcc (GCC Interface)"]
        Jitllvm["Jitllvm (LLVM Interface)"]
    end
    
    subgraph "IR System"
        IRBlock["IR Block"]
        IRCFG["IR CFG"]
    end
    
    IRCFG --> JitCore
    JitCore_Gcc --> Jitgcc
    JitCore_LLVM --> Jitllvm
    JitCore_Gcc --> VmMngr
    JitCore_LLVM --> VmMngr
    JitCore_Gcc --> JitCore_Arch
    JitCore_LLVM --> JitCore_Arch
```

Sources: [miasm/jitter/jitcore_cc_base.py:50-128](), [miasm/jitter/jitcore_gcc.py:16-142](), [miasm/jitter/jitcore_llvm.py:18-145]()

## Key Components

### JitCore Base Class

The base JitCore class provides the foundation for all JIT implementations in Miasm. It handles:

- Block hashing and caching
- Initialization of architecture-specific components
- Management of jitted functions by memory offset

### C Compiler Base Class

The JitCore_Cc_Base serves as an abstract base class for C compiler-based backends (like GCC). It provides:

- Common infrastructure for C code generation
- Directory management for temporary files
- Loading of architecture-specific shared libraries

```mermaid
classDiagram
    class JitCore {
        +init_jit(lifter, bin_stream)
        +set_options(options)
        +hash_block(block)
        +add_block(block)
        +run_block(block)
        +run_at(offset)
    }
    
    class JitCore_Cc_Base {
        +tempdir: str
        +codegen: object
        +include_files: list
        +libs: list
        +load()
        +init_codegen(codegen)
        +gen_c_code(block)
        +gen_C_source()
    }
    
    class JitCore_Gcc {
        +deleteCB(offset)
        +load_code(label, fname_so)
        +add_block(block)
    }
    
    class JitCore_LLVM {
        +context: LLVMContext_JIT
        +load()
        +add_block(block)
    }
    
    JitCore <|-- JitCore_Cc_Base
    JitCore <|-- JitCore_LLVM
    JitCore_Cc_Base <|-- JitCore_Gcc
```

Sources: [miasm/jitter/jitcore_cc_base.py:50-128](), [miasm/jitter/jitcore_gcc.py:16-142](), [miasm/jitter/jitcore_llvm.py:18-145]()

## JIT Compilation Process

The JIT compilation process follows these general steps:

1. A block of IR code is passed to the JitCore's `add_block` method
2. The block is hashed to create a unique identifier
3. The JIT checks if the block has already been compiled (caching)
4. If not compiled:
   - The IR is converted to the backend's target format (C code or LLVM IR)
   - The code is compiled using the appropriate backend
   - The compiled code is stored in the temporary directory for future use
5. The compiled code is loaded and associated with the block's memory offset
6. When execution reaches that offset, the JIT system calls the compiled function

```mermaid
flowchart TD
    Start["Execution Request at Offset"] --> CheckCache["Check JIT Cache"]
    CheckCache --> CacheDecision{"Block in Cache?"}
    CacheDecision -- "Yes" --> LoadBlock["Load Compiled Block"]
    CacheDecision -- "No" --> GetIRBlock["Get IR Block for Offset"]
    GetIRBlock --> SelectBackend{"Select JIT Backend"}
    
    SelectBackend -- "GCC" --> GenCCode["Generate C Code\nfrom IR Block"]
    GenCCode --> CompileGCC["Compile with GCC\nto Shared Library"]
    CompileGCC --> SaveLib["Save .so/.dll File\nin Temp Directory"]
    
    SelectBackend -- "LLVM" --> GenLLVM["Convert to\nLLVM IR"]
    GenLLVM --> OptimizeLLVM["Apply LLVM\nOptimizations"]
    OptimizeLLVM --> CompileLLVM["Compile with LLVM JIT"]
    CompileLLVM --> SaveBC["Save Bitcode File\nin Temp Directory"]
    
    SaveLib --> LoadCompiled["Load Compiled Code"]
    SaveBC --> LoadCompiled
    LoadBlock --> Execute["Execute Native Code"]
    LoadCompiled --> CacheJitFunc["Cache JIT Function\nby Offset"]
    CacheJitFunc --> Execute
```

Sources: [miasm/jitter/jitcore_gcc.py:35-133](), [miasm/jitter/jitcore_llvm.py:98-144]()

## Backend Implementations

### GCC Backend

The GCC backend compiles IR blocks into native code by:

1. Generating C source code representing the IR block
2. Invoking the C compiler (gcc on Linux, cl.exe on Windows) to create a shared library
3. Loading the compiled library and extracting the function pointer

Key features:
- Platform independent (supports both Windows and Linux)
- Uses the system's C compiler
- Handles cleanup of temporary files

Sources: [miasm/jitter/jitcore_gcc.py:16-142]()

### LLVM Backend

The LLVM backend uses the LLVM infrastructure to compile IR blocks:

1. Converts Miasm IR to LLVM IR
2. Applies optimizations using LLVM's optimization passes
3. Uses LLVM's JIT capabilities to generate executable code

Key features:
- Performance optimization options
- Architecture-specific modules
- Caching of compiled LLVM bitcode

The LLVM backend is particularly useful for advanced optimization and analysis.

Sources: [miasm/jitter/jitcore_llvm.py:18-145]()

## Architecture Support

The JIT system supports multiple CPU architectures through dedicated native modules:

| Architecture | JIT Support Module     |
|--------------|------------------------|
| x86/x86_64   | JitCore_x86           |
| ARM          | JitCore_arm           |
| AArch64      | JitCore_aarch64       |
| MIPS32       | JitCore_mips32        |
| MSP430       | JitCore_msp430        |
| PowerPC      | JitCore_ppc32         |
| MEP          | JitCore_mep           |
| SH4          | JitCore_sh4           |
| Motorola 68k | JitCore_m68k          |

These architecture-specific modules provide the necessary semantics for generating correct native code.

Sources: [setup.py:156-272](), [miasm/jitter/jitcore_llvm.py:22-29]()

## Integration with Emulation System

The JIT compilation system integrates with Miasm's wider emulation system:

```mermaid
flowchart TB
    subgraph "Emulation System"
        Sandbox["Sandbox Environment"]
        VmMngr["Virtual Memory Manager"]
        JitCore["JIT Compilation System"]
    end
    
    subgraph "Analysis System"
        IR["Intermediate Representation"]
        Lifter["Architecture Lifters"]
    end
    
    BinaryCode["Binary Code"] --> Lifter
    Lifter --> IR
    IR --> JitCore
    JitCore --> VmMngr
    VmMngr --> Sandbox
    JitCore --> Sandbox
```

When the sandbox executes code:
1. The binary code is first lifted to IR
2. The IR is passed to the JIT system
3. The JIT compiles the block and returns a function pointer
4. The sandbox executes the compiled code
5. Execution continues until a new block is encountered

This integration allows for efficient emulation while maintaining the flexibility to analyze code behavior.

Sources: [miasm/jitter/jitcore_cc_base.py:50-128](), [miasm/jitter/jitcore_gcc.py:16-142](), [miasm/jitter/jitcore_llvm.py:18-145]()

## Setup and Dependencies

The JIT compilation system requires several dependencies:

- For GCC backend: A working C compiler (GCC on Linux, Visual C++ on Windows)
- For LLVM backend: The llvmlite package and LLVM libraries

During installation, Miasm compiles the necessary native components:
- Memory management components (VmMngr)
- Architecture-specific JitCore modules
- Backend interfaces (Jitgcc, Jitllvm)

Sources: [setup.py:156-272](), [optional_requirements.txt:1-4](), [.github/workflows/tests.yml:28-32]()

## Best Practices

When using the JIT compilation system:

1. Choose the appropriate backend for your use case:
   - GCC backend is generally more portable
   - LLVM backend provides better optimization options

2. Consider enabling caching for repeated analysis of the same code

3. Pay attention to architecture-specific details when analyzing cross-platform code

4. The JIT system works best with the Miasm sandbox for full emulation

---

# Page: Sandbox Environment

# Sandbox Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)
- [test/arch/x86/unit/mn_seh.py](test/arch/x86/unit/mn_seh.py)
- [test/os_dep/common.py](test/os_dep/common.py)

</details>



The Sandbox Environment in Miasm provides a controlled execution environment for binary code emulation and analysis. It serves as a high-level interface to Miasm's JIT Compilation system and virtual machine infrastructure, enabling safe execution of potentially malicious code while providing OS-specific features like API emulation, memory management, and exception handling.

This page focuses on the sandbox system for controlled code execution. For information about JIT Compilation, see [JIT Compilation](#4.1), and for Windows API Simulation, see [Windows API Simulation](#4.3).

## Sandbox Architecture

The Sandbox system uses multiple inheritance to combine operating system (OS) and architecture-specific components, creating a flexible framework for supporting different platforms.

```mermaid
classDiagram
    class Sandbox {
        +run(addr)
        +call(prepare_cb, addr, *args)
        +static code_sentinelle(jitter)
        +CALL_FINISH_ADDR: 0x13371acc
    }
    
    class OS {
        +update_parser(parser)
        +__init__(custom_methods, **kwargs)
    }
    
    class Arch {
        +_ARCH_: string
        +STACK_SIZE: int
        +STACK_BASE: int
        +init_stack()
        +update_parser(parser)
    }
    
    class OS_Win {
        +ALL_IMP_DLL: list
        +modules_path: "win_dll"
        +__init__(custom_methods, **kwargs)
    }
    
    class OS_Linux {
        +PROGRAM_PATH: "./program"
        +__init__(custom_methods, **kwargs)
    }
    
    class Arch_x86_32 {
        +_ARCH_: "x86_32"
        +STACK_SIZE: 0x10000
        +STACK_BASE: 0x130000
    }
    
    class Arch_x86_64 {
        +_ARCH_: "x86_64"
        +STACK_SIZE: 0x10000
        +STACK_BASE: 0x130000
    }
    
    class Sandbox_Win_x86_32 {
        +__init__(loc_db, *args, **kwargs)
        +run(addr)
        +call(addr, *args)
    }
    
    class Sandbox_Linux_x86_32 {
        +__init__(loc_db, *args, **kwargs)
        +run(addr)
        +call(addr, *args)
    }
    
    Sandbox <|-- Sandbox_Win_x86_32
    Sandbox <|-- Sandbox_Linux_x86_32
    
    OS <|-- OS_Win
    OS <|-- OS_Linux
    
    Arch <|-- Arch_x86_32
    Arch <|-- Arch_x86_64
    
    OS_Win <|-- Sandbox_Win_x86_32
    Arch_x86_32 <|-- Sandbox_Win_x86_32
    
    OS_Linux <|-- Sandbox_Linux_x86_32
    Arch_x86_32 <|-- Sandbox_Linux_x86_32
```

Sources: [miasm/analysis/sandbox.py:18-150](), [miasm/analysis/sandbox.py:153-165](), [miasm/analysis/sandbox.py:167-182]()

The core components are:

1. **Sandbox Base Class**: Provides common functionality for all sandbox implementations, including the `run()` and `call()` methods.

2. **OS Classes**: Abstract operating system specifics (Windows, Linux), handling binary loading, import resolution, and API emulation.

3. **Architecture Classes**: Handle architecture-specific details (x86_32, x86_64, ARM, etc.), including stack initialization and register management.

4. **Combined Classes**: Inherit from both OS and Arch to create concrete sandbox implementations like `Sandbox_Win_x86_32` and `Sandbox_Linux_x86_64`.

## Sandbox Initialization and Execution Flow

The following diagram illustrates how a sandbox is initialized and executes code:

```mermaid
graph TD
    subgraph "Initialization"
        Start["Create Sandbox Instance"] --> LoadBinary["Load Binary File"]
        LoadBinary --> SetupStack["Setup Stack"]
        SetupStack --> SetupEnv["Setup OS Environment"]
        SetupEnv --> InitJitter["Initialize Jitter"]
    end
    
    subgraph "Execution"
        InitJitter --> RunCode["Run Code"]
        RunCode --> |"Breakpoint/Exception"| HandleBreak["Handle Breakpoint/Exception"]
        HandleBreak --> |"Continue"| RunCode
        HandleBreak --> |"Stop"| End["End Execution"]
        RunCode --> |"Completion"| End
    end
    
    subgraph "OS Environment Setup"
        SetupEnv --> |"Windows"| SetupWin["Setup Windows Environment"]
        SetupEnv --> |"Linux"| SetupLin["Setup Linux Environment"]
        SetupWin --> LoadPE["Load PE and DLLs"]
        SetupWin --> SetupAPI["Setup Windows API"]
        SetupWin --> SetupSEH["Setup SEH"]
        SetupLin --> LoadELF["Load ELF"]
        SetupLin --> SetupStdlib["Setup Linux Stdlib"]
    end
```

Sources: [miasm/analysis/sandbox.py:45-77](), [miasm/analysis/sandbox.py:110-136](), [miasm/analysis/sandbox.py:194-269]()

## Supported Platforms

The Sandbox system supports multiple operating systems and architectures:

| Operating System | Architectures | Main Classes |
|------------------|---------------|-------------|
| Windows | x86_32, x86_64 | `Sandbox_Win_x86_32`, `Sandbox_Win_x86_64` |
| Linux | x86_32, x86_64, ARM, MIPS, AArch64 | `Sandbox_Linux_x86_32`, `Sandbox_Linux_x86_64`, etc. |

Sources: [miasm/analysis/sandbox.py:509-539](), [miasm/analysis/sandbox.py:541-574](), [miasm/analysis/sandbox.py:577-633]()

## Creating and Using a Sandbox

### Basic Usage

Here's how to create and use a Windows x86_32 sandbox:

```python
from miasm.analysis.sandbox import Sandbox_Win_x86_32
from miasm.core.locationdb import LocationDB

# Create a location database
loc_db = LocationDB()

# Parse command-line options
parser = Sandbox_Win_x86_32.parser(description="My Sandbox")
options = parser.parse_args()

# Create the sandbox
sandbox = Sandbox_Win_x86_32(loc_db, "program.exe", options)

# Run from entry point
sandbox.run()
```

Sources: [example/jitter/unpack_generic.py:1-53](), [miasm/analysis/sandbox.py:110-136]()

### Configuration Options

The sandbox can be configured with various options through the command-line parser:

| Option | Description |
|--------|-------------|
| `-a/--address` | Force entry point address |
| `-b/--dumpblocs` | Log disassembly blocks |
| `-z/--singlestep` | Log single step instructions |
| `-d/--debugging` | Enable debug shell |
| `-g/--gdbserver` | Start GDB server on specified port |
| `-j/--jitter` | Specify jitter engine (gcc, llvm, python) |
| `-q/--quiet-function-calls` | Don't log function calls |
| `-i/--dependencies` | Load PE and its dependencies |

Sources: [miasm/analysis/sandbox.py:79-108]()

OS-specific options include:

- Windows:
  - `-o/--load-hdr`: Load PE header
  - `-y/--use-windows-structs`: Create Windows structures (PEB, LDR, SEH)
  - `-l/--loadbasedll`: Load base DLLs (from 'win_dll' path)
  - `-r/--parse-resources`: Load resources

- Linux:
  - `-c/--command-line`: Command line arguments
  - `--environment-vars`: Environment variables
  - `--mimic-env`: Mimic environment of starting executable

Sources: [miasm/analysis/sandbox.py:274-282](), [miasm/analysis/sandbox.py:321-381]()

## Windows Sandbox Implementation

The Windows sandbox implementation (`OS_Win` class) provides a comprehensive environment for executing Windows binaries.

### Loading PE Files

PE files are loaded using functions from `jitter/loader/pe.py`:

```python
# Load main PE file
with open(self.fname, "rb") as fstream:
    self.pe = vm_load_pe(
        self.jitter.vm,
        fstream.read(),
        load_hdr=self.options.load_hdr,
        name=self.fname,
        winobjs=win_api_x86_32.winobjs
    )
```

Additional DLLs can be loaded:

```python
# Load libraries
self.name2module.update(
    vm_load_pe_libs(
        self.jitter.vm,
        self.ALL_IMP_DLL,  # List of DLLs to load
        libs,
        self.modules_path,
        winobjs=win_api_x86_32.winobjs
    )
)
```

Sources: [miasm/analysis/sandbox.py:194-251](), [miasm/jitter/loader/pe.py:172-292]()

### Windows Environment Setup

The Windows sandbox sets up a complete environment including:

1. **Windows Object Storage**: A `c_winobjs` instance stores OS state like heaps, handles, and environment variables.

2. **PE Imports**: PE imports are resolved using `libimp_pe`.

3. **Windows Structures**: If enabled, structures like PEB (Process Environment Block), TEB (Thread Environment Block), and SEH chains are created.

Sources: [miasm/os_dep/win_api_x86_32.py:133-197](), [miasm/os_dep/win_api_x86_32_seh.py:89-151](), [miasm/os_dep/win_api_x86_32_seh.py:444-463]()

### Windows API Emulation

The Windows sandbox implements a wide range of Windows API functions:

| API Category | Example Functions |
|--------------|-------------------|
| Memory Management | `HeapAlloc`, `VirtualAlloc`, `GlobalAlloc` |
| File Operations | `CreateFile`, `ReadFile`, `GetFileSize` |
| Module Handling | `LoadLibrary`, `GetProcAddress`, `GetModuleHandle` |
| Process/Thread | `GetCurrentProcess`, `GetCurrentProcessId` |
| System Info | `GetTickCount`, `GetVersion`, `GetLastError` |
| Registry | `RegOpenKey`, `RegQueryValue` |
| Cryptography | `CryptAcquireContext`, `CryptCreateHash` |

Sources: [miasm/os_dep/win_api_x86_32.py:276-302](), [miasm/os_dep/win_api_x86_32.py:603-720](), [miasm/os_dep/win_api_x86_32.py:1020-1068]()

### Structured Exception Handling (SEH)

The Windows sandbox implements SEH through:

1. Setting up the Thread Information Block (TIB)
2. Creating exception handler chains
3. Handling exceptions and invoking registered handlers

```python
# Setting up SEH
win_api_x86_32_seh.set_win_fs_0(jitter)  # Setup FS segment register
win_api_x86_32_seh.init_seh(jitter)      # Initialize SEH chain
```

Sources: [miasm/os_dep/win_api_x86_32_seh.py:89-151](), [miasm/os_dep/win_api_x86_32_seh.py:444-463](), [test/arch/x86/unit/mn_seh.py:14-105]()

## Linux Sandbox Implementation

The Linux sandbox (`OS_Linux` class) provides support for ELF binaries:

### Loading ELF Files

```python
# Load ELF file
with open(self.fname, "rb") as fstream:
    self.elf = vm_load_elf(
        self.jitter.vm,
        fstream.read(),
        name=self.fname
    )
```

### Linux Environment Setup

The Linux sandbox sets up:
1. Command-line arguments
2. Environment variables
3. Standard library functions

Sources: [miasm/analysis/sandbox.py:285-320]()

## Sandbox Internals

### Memory Management

The sandbox uses Miasm's virtual memory system:

```python
# VM memory operations
vm = sandbox.jitter.vm
vm.add_memory_page(address, PAGE_READ | PAGE_WRITE, data, "Section name")
data = vm.get_mem(address, size)
vm.set_mem(address, new_data)
```

For Windows, the sandbox also provides a heap implementation:

```python
# Windows heap allocation
alloc_addr = winobjs.heap.alloc(jitter, size)
```

Sources: [miasm/os_dep/win_api_x86_32.py:276-302](), [miasm/os_dep/win_api_x86_32.py:856-884](), [miasm/os_dep/common.py:1-39]()

### Import Resolution

The sandbox handles library imports for loaded binaries:

```python
# PE import resolution
libs = libimp_pe()
preload_pe(jitter.vm, pe, libs)
```

The sandbox can also recover imports for unpacked or modified binaries:

```python
# Import recovery
imprec = ImpRecStrategy(jitter, libs, 32)
imprec.recover_import()
```

Sources: [miasm/jitter/loader/pe.py:93-108](), [miasm/jitter/loader/pe.py:424-483](), [miasm/jitter/loader/pe.py:771-834]()

## Advanced Features

### Debugging Capabilities

The sandbox offers debugging features:

```python
# Enable debugging shell
options.debugging = True
sandbox = Sandbox_Win_x86_32(loc_db, "program.exe", options)

# Set a breakpoint
def my_callback(jitter):
    # Examine registers, memory, etc.
    return True  # Continue execution

sandbox.jitter.add_breakpoint(0x401000, my_callback)
sandbox.run()
```

GDB integration is also available:

```python
# Start GDB server on port 8888
options.gdbserver = 8888
sandbox = Sandbox_Win_x86_32(loc_db, "program.exe", options)
sandbox.run()
```

Sources: [miasm/analysis/sandbox.py:118-132]()

### Direct Function Calling

The sandbox allows calling functions with arguments:

```python
# Call a function at address 0x401000 with arguments 1, 2, 3
sandbox.call(0x401000, 1, 2, 3)
```

Different calling conventions can be specified:

```python
# Use a specific calling convention
sandbox.call(0x401000, 1, 2, 3, prepare_cb=jitter.func_prepare_cdecl)
```

Sources: [miasm/analysis/sandbox.py:138-149](), [miasm/analysis/sandbox.py:537-538](), [miasm/analysis/sandbox.py:632-633]()

## Example: Binary Unpacking

The sandbox system can be used for generic binary unpacking:

```python
# Create and configure sandbox
loc_db = LocationDB()
sb = Sandbox_Win_x86_32(loc_db, "packed.exe", options)

# Set OEP (Original Entry Point) breakpoint if provided
if options.oep:
    sb.jitter.add_breakpoint(int(options.oep, 0), stop)

# Run until error or breakpoint
sb.run()

# Recover imports
imprec = ImpRecStrategy(sb.jitter, sb.libs, 32)
imprec.recover_import()

# Dump unpacked binary
vm2pe(sb.jitter, "unpacked.exe", libs=sb.libs, e_orig=sb.pe)
```

Sources: [example/jitter/unpack_generic.py:1-53]()

## Conclusion

The Sandbox Environment provides a flexible and powerful system for emulating and analyzing binary code in a controlled way. Its modular architecture supports multiple operating systems and CPU architectures, making it a key component of Miasm's reverse engineering capabilities.

The tight integration with Miasm's JIT Compilation system, coupled with comprehensive OS API emulation and memory management facilities, enables accurate and secure analysis of potentially malicious code without risking the host system.

---

# Page: Windows API Simulation

# Windows API Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)
- [test/arch/x86/unit/mn_seh.py](test/arch/x86/unit/mn_seh.py)
- [test/os_dep/common.py](test/os_dep/common.py)

</details>



This page documents Miasm's implementation of Windows API simulation, which allows binaries compiled for Windows to be executed within the Miasm emulation environment without requiring an actual Windows system. The simulation provides implementations for common Windows API functions, handling memory management, file operations, process management, cryptography, registry access, and structured exception handling.

For information about the sandbox environment that uses this system, see [Emulation System](#4).

## Overview and Architecture

The Windows API simulation system consists of function implementations that mimic the behavior of real Windows API functions. When a binary being analyzed calls a Windows API function, the call is intercepted and redirected to the corresponding simulation function.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Windows API Simulation Components"
        WinObjs["c_winobjs (Global State)"]
        HandleGen["handle_generator (Handle Management)"]
        APIFuncs["API Function Implementations"]
        PELoader["PE File Loading"]
        SEH["Structured Exception Handling"]
    end
    
    subgraph "API Categories"
        MemAPI["Memory Management APIs"]
        FileAPI["File Operations APIs"]
        ProcAPI["Process Management APIs"]
        CryptoAPI["Cryptography APIs"]
        RegAPI["Registry APIs"]
    end
    
    APIFuncs --> MemAPI
    APIFuncs --> FileAPI
    APIFuncs --> ProcAPI
    APIFuncs --> CryptoAPI
    APIFuncs --> RegAPI
    
    MemAPI --> WinObjs
    FileAPI --> WinObjs
    ProcAPI --> WinObjs
    CryptoAPI --> WinObjs
    RegAPI --> WinObjs
    
    HandleGen --> WinObjs
    SEH --> WinObjs
    PELoader --> WinObjs
```

Sources: [miasm/os_dep/win_api_x86_32.py:1-198](), [miasm/os_dep/win_api_x86_32_seh.py:1-50]()

### Integration Flow

The following diagram shows how Windows API simulation integrates with the Miasm execution environment:

```mermaid
sequenceDiagram
    participant Binary as "Windows Binary"
    participant Jitter as "Miasm Jitter"
    participant LibHandler as "Library Handler"
    participant APIFunc as "API Function Implementation"
    participant WinObjs as "c_winobjs"
    
    Binary->>Jitter: Call Windows API function
    Jitter->>LibHandler: Intercept call
    LibHandler->>APIFunc: Forward to API implementation
    APIFunc->>WinObjs: Interact with simulated state
    APIFunc->>Jitter: Modify VM memory/registers
    WinObjs-->>APIFunc: Return state information
    APIFunc-->>Jitter: Return result
    Jitter-->>Binary: Continue execution
```

Sources: [miasm/os_dep/win_api_x86_32.py:250-319](), [miasm/analysis/sandbox.py:250-268]()

## Core Components

### Windows Objects (c_winobjs)

The `c_winobjs` class serves as the central repository for all simulated Windows environment state. This includes:

- Memory allocations
- File handles
- Process information
- Cryptographic contexts
- Registry state
- Environment variables

```python
class c_winobjs(object):
    def __init__(self):
        self.alloc_ad = 0x20000000
        self.alloc_align = 0x1000
        self.heap = heap()
        self.handle_toolhelpsnapshot = 0xaaaa00
        # ...more state variables
```

The `winobjs` global instance of this class is used by all API implementations to maintain consistent state.

Sources: [miasm/os_dep/win_api_x86_32.py:133-197]()

### Handle Management

Windows handles are managed through the `handle_generator` and `whandle` classes:

```mermaid
classDiagram
    class whandle {
        +name: str
        +info: any
    }
    
    class handle_generator {
        +offset: int
        +all_handles: dict
        +add(name, info): int
        +__getitem__(item): whandle
        +__delitem__(item): void
    }
    
    handle_generator --> whandle: creates
```

Handles are used throughout the simulation to represent resources like files, mutexes, and cryptographic objects.

Sources: [miasm/os_dep/win_api_x86_32.py:89-131]()

## API Implementation Categories

### Memory Management

The simulation implements common Windows memory management functions:

- `HeapAlloc`/`HeapFree`
- `GlobalAlloc`/`GlobalFree`
- `LocalAlloc`/`LocalFree`
- `VirtualAlloc`/`VirtualProtect`/`VirtualFree`

These functions interact with Miasm's virtual memory system to allocate, protect, and free memory pages.

Example of memory allocation implementation:

```python
def kernel32_HeapAlloc(jitter):
    ret_ad, args = jitter.func_args_stdcall(["heap", "flags", "size"])
    alloc_addr = winobjs.heap.alloc(jitter, args.size, cmt=hex(ret_ad))
    jitter.func_ret_stdcall(ret_ad, alloc_addr)
```

Sources: [miasm/os_dep/win_api_x86_32.py:276-319](), [miasm/os_dep/win_api_x86_32.py:854-889]()

### File Operations

File operation functions include:

- `CreateFile`
- `ReadFile`
- `GetFileSize`
- `CloseHandle`

These functions map Windows file operations to the host system's file operations, with appropriate sandboxing.

Example implementation:

```python
def kernel32_CreateFile(jitter, funcname, get_str):
    ret_ad, args = jitter.func_args_stdcall(["lpfilename", "access",
                                           "dwsharedmode",
                                           "lpsecurityattr",
                                           "dwcreationdisposition",
                                           "dwflagsandattr",
                                           "htemplatefile"])
    # File creation logic
    jitter.func_ret_stdcall(ret_ad, ret)
```

Sources: [miasm/os_dep/win_api_x86_32.py:603-710](), [miasm/os_dep/win_api_x86_32.py:722-783]()

### Process and Thread Management

Process management functions include:

- `GetCurrentProcess`/`GetCurrentProcessId`
- `CreateToolhelp32Snapshot`
- `Process32First`/`Process32Next`
- `GetLastError`/`SetLastError`

These functions provide information about the current process and process enumeration capabilities.

Sources: [miasm/os_dep/win_api_x86_32.py:331-365](), [miasm/os_dep/win_api_x86_32.py:1002-1013]()

### Cryptographic Operations

The simulation provides basic cryptographic function implementations:

- `CryptAcquireContext`
- `CryptCreateHash`
- `CryptHashData`
- `CryptGetHashParam`

Example implementation:

```python
def advapi32_CryptCreateHash(jitter):
    ret_ad, args = jitter.func_args_stdcall(["hprov", "algid", "hkey",
                                           "dwflags", "phhash"])
    
    winobjs.cryptcontext_num += 1
    
    if args.algid == 0x00008003:
        # MD5 algorithm
        jitter.vm.set_u32(args.phhash, winobjs.cryptcontext_bnum + winobjs.cryptcontext_num)
        winobjs.cryptcontext[winobjs.cryptcontext_bnum + winobjs.cryptcontext_num] = hobj()
        winobjs.cryptcontext[winobjs.cryptcontext_bnum + winobjs.cryptcontext_num].h = MD5.new()
    # More algorithm handling...
    jitter.func_ret_stdcall(ret_ad, 1)
```

Sources: [miasm/os_dep/win_api_x86_32.py:483-593]()

### Structured Exception Handling (SEH)

The SEH system simulates Windows' structured exception handling, allowing for the analysis of exception-handling code. Key components include:

- Thread Information Block (TIB) setup
- Process Environment Block (PEB) setup
- Exception registration and handling
- Module chain creation

```mermaid
graph TD
    subgraph "SEH Components"
        TIB["Thread Information Block (TIB)"]
        PEB["Process Environment Block (PEB)"]
        ExcHandler["Exception Handlers"]
        ModuleChain["Module Chains"]
    end
    
    ExcHandler --> TIB
    TIB --> PEB
    PEB --> ModuleChain
```

Sources: [miasm/os_dep/win_api_x86_32_seh.py:89-119](), [miasm/os_dep/win_api_x86_32_seh.py:124-148](), [miasm/os_dep/win_api_x86_32_seh.py:444-464]()

## PE File Integration

The Windows API simulation works closely with Miasm's PE file loading capabilities to create a realistic Windows execution environment.

### Loading Process

```mermaid
graph TD
    PE["PE File"] --> PEParser["PE Parser"]
    PEParser --> Sections["Load Sections"]
    Sections --> ImportTable["Process Import Table"]
    ImportTable --> ResolveImports["Resolve Imports"]
    ResolveImports --> EntryPoint["Set Entry Point"]
    EntryPoint --> Execute["Execute"]
    
    ImportTable -.-> APISimulation["Windows API Simulation"]
    APISimulation -.-> ResolveImports
```

During PE loading:
1. The PE file is parsed
2. Sections are loaded into virtual memory
3. Import tables are processed
4. API functions are resolved to simulation implementations
5. Execution begins at the entry point

Sources: [miasm/jitter/loader/pe.py:93-108](), [miasm/jitter/loader/pe.py:172-252]()

## Using Windows API Simulation

The Windows API simulation is typically used through Miasm's sandbox environment:

```python
from miasm.analysis.sandbox import Sandbox_Win_x86_32
from miasm.core.locationdb import LocationDB

loc_db = LocationDB()
sb = Sandbox_Win_x86_32(loc_db, "myprogram.exe", options)
sb.run()
```

### Customizing API Implementations

Custom API implementations can be provided to override or extend default behavior:

```python
def my_custom_function(jitter):
    # Custom implementation
    ret_ad, args = jitter.func_args_stdcall(["arg1", "arg2"])
    # Do something with args
    jitter.func_ret_stdcall(ret_ad, result)

custom_methods = {
    "kernel32_SomeFunction": my_custom_function
}

sb = Sandbox_Win_x86_32(loc_db, "myprogram.exe", options, 
                        custom_methods=custom_methods)
```

Sources: [miasm/analysis/sandbox.py:186-268]()

## Limitations

The Windows API simulation has several limitations:

| Limitation | Description |
|------------|-------------|
| API Coverage | Not all Windows API functions are implemented |
| Implementation Depth | Many functions have simplified implementations |
| Environmental Factors | Some Windows-specific behaviors are difficult to simulate |
| Version Differences | Different Windows versions have API variations |
| Complex Interactions | Interactions between multiple subsystems may not be fully accurate |

Future enhancements may include:
- Implementing more API functions
- Improving implementation fidelity
- Better handling of Windows version differences
- More comprehensive exception handling

Sources: [miasm/os_dep/win_api_x86_32.py:1-100]()

---

# Page: Integration and Extensions

# Integration and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/expression/access_c.py](example/expression/access_c.py)
- [example/expression/expr_c.py](example/expression/expr_c.py)
- [example/expression/expr_reduce.py](example/expression/expr_reduce.py)
- [example/ida/ctype_propagation.py](example/ida/ctype_propagation.py)
- [example/ida/depgraph.py](example/ida/depgraph.py)
- [example/ida/graph_ir.py](example/ida/graph_ir.py)
- [example/ida/symbol_exec.py](example/ida/symbol_exec.py)
- [example/ida/utils.py](example/ida/utils.py)
- [miasm/core/bin_stream_ida.py](miasm/core/bin_stream_ida.py)
- [test/expr_type/test_chandler.py](test/expr_type/test_chandler.py)
- [test/ir/translators/smt2.py](test/ir/translators/smt2.py)
- [test/ir/translators/z3_ir.py](test/ir/translators/z3_ir.py)

</details>



## Purpose and Scope

This document describes how Miasm integrates with external tools and supports various extensions to enhance its reverse engineering capabilities. It covers the high-level integration architecture and key extension points, including integration with IDA Pro, Z3/SMT2 solvers, and C type inference capabilities. For detailed analyses capabilities, see [Analysis Capabilities](#3).

## Integration Architecture Overview

Miasm provides a flexible architecture that allows it to integrate with various external tools and be extended in multiple ways. The framework exposes several interfaces for integration and maintains translation layers between its internal representation and external formats.

```mermaid
flowchart TD
    subgraph "Miasm Core"
        IR["IR System"]
        Expr["Expression System"]
        SymbExec["Symbolic Execution"]
    end

    subgraph "IDA Pro Integration"
        IDAPlugins["IDA Python Plugins"]
        IDAViz["Graph Visualization"]
        IDATypes["Type Propagation"]
        IDADep["Dependency Analysis"]
    end

    subgraph "SMT Integration"
        Z3Trans["Z3 Translator"]
        SMT2Trans["SMT2 Translator"]
        Solvers["Constraint Solving"]
    end

    subgraph "C Type System"
        CTypes["C Types Manager"]
        CHandler["C Handler"]
        TypeInfer["Type Inference"]
        CodeGen["C Code Generation"]
    end

    IR --> IDAViz
    Expr --> Z3Trans
    Expr --> SMT2Trans
    Z3Trans --> Solvers
    SMT2Trans --> Solvers
    SymbExec --> IDAPlugins
    SymbExec --> Z3Trans
    CTypes --> IDATypes
    CTypes --> TypeInfer
    TypeInfer --> CodeGen
    IDAPlugins --> IDAViz
    IDAPlugins --> IDADep
    IDAPlugins --> IDATypes
```

Sources: [example/ida/graph_ir.py]()), [example/ida/symbol_exec.py]()), [test/ir/translators/z3_ir.py]()), [test/ir/translators/smt2.py]()), [example/expression/access_c.py]())

## IDA Pro Integration

Miasm integrates with IDA Pro through a set of Python plugins that extend IDA's functionality with Miasm's analysis capabilities. This integration leverages IDA's user interface while using Miasm's powerful analysis engine.

### Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro"
        UI["IDA UI"]
        API["IDA API"]
        Binary["Binary Data"]
    end

    subgraph "Miasm IDA Integration"
        BinStreamIDA["bin_stream_ida"]
        ActionHandlers["IDA Action Handlers"]
        Forms["IDA Forms"]
        Visualization["Visualization Tools"]
    end

    subgraph "Miasm Core"
        MiasmEngine["Miasm Engine"]
        IRSystem["IR System"]
        Lifters["Lifters"]
        SymbExec["Symbolic Execution"]
        DepGraph["Dependency Graph"]
        TypeSys["Type System"]
    end

    Binary --> BinStreamIDA
    BinStreamIDA --> MiasmEngine
    UI --> Forms
    Forms --> ActionHandlers
    ActionHandlers --> MiasmEngine
    IRSystem --> Visualization
    Visualization --> UI
    MiasmEngine --> IRSystem
    MiasmEngine --> Lifters
    MiasmEngine --> SymbExec
    MiasmEngine --> DepGraph
    MiasmEngine --> TypeSys
    API --> BinStreamIDA
```

Sources: [example/ida/graph_ir.py]()), [example/ida/utils.py]()), [miasm/core/bin_stream_ida.py]())

### Key Components

#### Binary Stream IDA

The `bin_stream_ida` class provides an implementation of Miasm's binary stream interface for IDA Pro, allowing Miasm to read binary data directly from IDA's database:

```python
class bin_stream_ida(bin_stream_str):
    """bin_stream implementation for IDA"""
    def _getbytes(self, start, l=1):
        # Reads bytes directly from IDA database
```

Sources: [miasm/core/bin_stream_ida.py:10-45]())

#### Machine Identification

Miasm can automatically detect the architecture of the binary being analyzed in IDA:

```python
def guess_machine(addr=None):
    "Return an instance of Machine corresponding to the IDA guessed processor"
    processor_name = get_inf_attr(INF_PROCNAME)
    info = idaapi.get_inf_structure()
    # Determine architecture and create appropriate Machine instance
```

Sources: [example/ida/utils.py:10-75]())

#### Integration Features

The IDA integration provides several features:

1. **IR Graph Visualization** - Displays Miasm's IR graphs in IDA
2. **Dependency Graph Analysis** - Analyzes data dependencies in IDA
3. **Type Propagation** - Propagates C types through assembly code
4. **Symbolic Execution** - Executes code symbolically and displays results

##### IR Graph Visualization

The `GraphMiasmIR` class in [example/ida/graph_ir.py]() extends IDA's `GraphViewer` to visualize Miasm's IR:

```python
class GraphMiasmIR(idaapi.GraphViewer):
    def __init__(self, ircfg, title, result):
        # Initialize graph viewer with Miasm IR
    
    def OnRefresh(self):
        # Create nodes for each IR block
```

Sources: [example/ida/graph_ir.py:121-162]())

This allows for analysis at different levels of abstraction:
- Raw IR
- IR with SSA transformation
- IR with SSA and simplifications

##### Dependency Graph Analysis

The dependency graph analysis in IDA allows users to track dependencies of registers and memory locations:

```python
def launch_depgraph():
    # Set up dependency graph analysis
    dg = settings.depgraph
    graphs = dg.get(loc_key, elements, line_nb,
                    set([loc_db.get_offset_location(func.start_ea)]))
```

Sources: [example/ida/depgraph.py:209-273]())

##### Type Propagation

Type propagation allows Miasm to infer and propagate C types through assembly code in IDA:

```python
class TypePropagationEngine(SymbExecCType):
    def __init__(self, lifter, types_mngr, state):
        mychandler = MyCHandler(types_mngr, state.symbols)
        super(TypePropagationEngine, self).__init__(lifter,
                                                   state.symbols,
                                                   mychandler)
```

Sources: [example/ida/ctype_propagation.py:149-156]())

##### Symbolic Execution

The symbolic execution integration allows running Miasm's symbolic engine on code selected in IDA:

```python
def symbolic_exec():
    # Set up and run symbolic execution
    sb = SymbolicExecutionEngine(lifter_model_call, machine.mn.regs.regs_init)
    sb.run_at(ircfg, start)
    modified = {}
    for dst, src in sb.modified(init_state=machine.mn.regs.regs_init):
        modified[dst] = src
```

Sources: [example/ida/symbol_exec.py:133-169]())

### Usage Example

To use the IDA integration:

1. Load the Miasm plugins in IDA Pro
2. Select code to analyze
3. Run the appropriate Miasm function (graph IR, dependency analysis, type propagation, symbolic execution)
4. View results in IDA's interface

Sources: [example/ida/graph_ir.py:346-368]())

## Z3/SMT2 Integration

Miasm can translate its expressions to Z3 and SMT2 formats for constraint solving and formal verification.

### Architecture

```mermaid
flowchart TD
    subgraph "Miasm Expression System"
        Expr["Miasm Expressions"]
        ExprId["ExprId"]
        ExprInt["ExprInt"]
        ExprMem["ExprMem"]
        ExprOp["ExprOp"]
        ExprCond["ExprCond"]
    end

    subgraph "Translation Layer"
        TransZ3["TranslatorZ3"]
        TransSMT2["TranslatorSMT2"]
    end

    subgraph "Z3/SMT2 Integration"
        Z3Mem["Z3Mem"]
        Z3Expr["Z3 Expressions"]
        SMT2Str["SMT2 Strings"]
        Z3Solver["Z3 Solver"]
    end

    Expr --> TransZ3
    Expr --> TransSMT2
    ExprId --> TransZ3
    ExprInt --> TransZ3
    ExprMem --> TransZ3
    ExprOp --> TransZ3
    ExprCond --> TransZ3
    ExprId --> TransSMT2
    ExprInt --> TransSMT2
    ExprMem --> TransSMT2
    ExprOp --> TransSMT2
    ExprCond --> TransSMT2
    TransZ3 --> Z3Expr
    TransZ3 --> Z3Mem
    TransSMT2 --> SMT2Str
    Z3Expr --> Z3Solver
    SMT2Str --> Z3Solver
```

Sources: [test/ir/translators/z3_ir.py]()), [test/ir/translators/smt2.py]())

### Key Components

#### Z3 Translation

The `TranslatorZ3` class translates Miasm expressions to Z3 expressions:

```python
translator = TranslatorZ3(endianness="<", loc_db=loc_db)
z3_expr = translator.from_expr(miasm_expr)
```

Sources: [test/ir/translators/z3_ir.py:11-12]())

#### Z3Mem for Memory Modeling

The `Z3Mem` class provides a way to model memory in Z3, handling different endianness:

```python
mem = Z3Mem(endianness='<')  # little endian
# Access memory at expression
mem.get(expr, size)
```

Sources: [test/ir/translators/z3_ir.py:41-42]())

#### SMT2 Translation

The `TranslatorSMT2` class translates Miasm expressions to SMT2 strings:

```python
t_smt2 = TranslatorSMT2()
smt2 = t_smt2.to_smt2([t_smt2.from_expr(expr)])
```

Sources: [test/ir/translators/smt2.py:37-43]())

### Usage Examples

#### Constraint Solving

```python
# Translate to Z3
z3_expr = translator.from_expr(expr)
# Create solver
solver = z3.Solver()
# Add constraint
solver.add(z3_expr == 10)
# Check satisfiability
solver.check()
# Get model
model = solver.model()
```

Sources: [test/ir/translators/z3_ir.py:96-101]())

#### Proving Equivalence

```python
# Translate expressions to Z3
e_z3 = t_z3.from_expr(e)
# Translate to SMT2
smt2 = t_smt2.to_smt2([t_smt2.from_expr(e)])
# Parse SMT2 string with Z3
result = parse_smt2_string(smt2)
smt2_z3 = result[0]
# Prove equivalence
s = Solver()
s.add(e_z3 != smt2_z3)
assert (s.check() == unsat)
```

Sources: [test/ir/translators/smt2.py:40-53]())

## C Type Inference and Code Generation

Miasm provides capabilities for C type inference and code generation from binary code. This allows for recovering high-level C-like representations from assembly.

### Architecture

```mermaid
flowchart TD
    subgraph "Miasm Core"
        IR["IR System"]
        DepGraph["Dependency Graph"]
        Expr["Expression System"]
    end

    subgraph "C Type System"
        CAstTypes["CAstTypes"]
        CTypesManager["CTypesManagerNotPacked"]
        CHandler["CHandler"]
        BaseTypes["Base Types"]
    end

    subgraph "C Code Generation"
        ExprToC["ExprToAccessC"]
        CReducer["Expression Reducer"]
        CodeGen["C Code Generator"]
    end

    IR --> DepGraph
    DepGraph --> Expr
    Expr --> ExprToC
    BaseTypes --> CTypesManager
    CAstTypes --> CTypesManager
    CTypesManager --> CHandler
    CHandler --> ExprToC
    ExprToC --> CReducer
    CReducer --> CodeGen
```

Sources: [example/expression/access_c.py]()), [example/expression/expr_c.py]()), [example/expression/expr_reduce.py]())

### Key Components

#### C Types Management

The C types system in Miasm uses several components:

1. **CAstTypes** - Parses C declarations and creates an AST
2. **CTypesManagerNotPacked** - Manages C types and structures
3. **Base type classes** (e.g., `CTypeAMD64_unk`) - Provides architecture-specific base types

```python
# Parse C declarations
base_types = CTypeAMD64_unk()
types_ast = CAstTypes()
types_ast.add_c_decl(text)  # Add C types definition
types_mngr = CTypesManagerNotPacked(types_ast, base_types)
```

Sources: [example/expression/access_c.py:137-141]())

#### C Handler

The `CHandler` class connects Miasm expressions with C types:

```python
ptr_rectangle = types_mngr.get_objc(CTypePtr(CTypeStruct('rectangle')))
ptr = ExprId('ptr', 64)
c_context = {ptr.name: ptr_rectangle}
mychandler = CHandler(types_mngr, C_types=c_context)
```

Sources: [example/expression/expr_c.py:42-46]())

#### Expression to C Conversion

The `ExprToAccessC` class translates Miasm expressions to C code:

```python
class MyExprToAccessC(ExprToAccessC):
    """Custom ExprToAccessC to complete expression traduction to C"""
    def reduce_compose(self, node, **kwargs):
        # Custom reduction rule
```

Sources: [example/expression/access_c.py:81-95]())

### Type Inference Workflow

1. **Define C types** that could be present in the binary
2. **Initialize type context** with known types for arguments or variables
3. **Analyze dependencies** to find expressions for variables
4. **Infer types** based on usage patterns
5. **Generate C code** for accessing the variables

```python
# Initialize with types
expr_types = {arg0: (ptr_llhuman,)}
mychandler = MyCHandler(types_mngr, expr_types)

# For each expression found through dependency analysis
for expr in get_funcs_arg0(ctx, lifter, ircfg, lbl_head):
    # Get C representation and type
    for c_str, ctype in mychandler.expr_to_c_and_types(expr):
        print('\taccess:', c_str)
        print('\tc type:', ctype)
```

Sources: [example/expression/access_c.py:168-172]())

### C to Expression Conversion

Miasm can also parse C expressions and convert them to Miasm expressions:

```python
# Parse C accesses
c_acceses = ["ptr->width",
             "ptr->length",
             "ptr->line"]
for c_str in c_acceses:
    expr = mychandler.c_to_expr(c_str)
    c_type = mychandler.c_to_type(c_str)
```

Sources: [example/expression/expr_c.py:48-62]())

### Expression Reduction

The `ExprReducer` class provides a framework for expression pattern matching and reduction:

```python
class StructLookup(ExprReducer):
    """ExprReduce example to retrieve the nature of a given expression"""
    # Reduction rules
    def reduce_ptr_struct(self, node, **kwargs):
        # Reduction: ECX -> FIELD_A_PTR
        if node.expr.is_id("ECX"):
            return self.FIELD_A_PTR
        return None
```

Sources: [example/expression/expr_reduce.py:5-72]())

## Extension Points

Miasm provides several extension points that allow users to customize and extend its functionality.

### Custom Translators

Miasm's translator system can be extended to support new target languages:

```python
class TranslatorIDA(Translator):
    """Translate a Miasm expression to a IDA colored string"""
    # Implemented language
    __LANG__ = "ida_w_color"
    
    def from_ExprId(self, expr):
        # Custom translation for IDA
```

Sources: [example/ida/utils.py:78-152]())

### Custom Expression Reducers

Extend the `ExprReducer` class to implement custom expression pattern matching:

```python
class MyReducer(ExprReducer):
    # Define custom reduction rules
    def my_rule(self, node, **kwargs):
        # Custom pattern matching and reduction
    
    reduction_rules = [my_rule]
```

Sources: [example/expression/expr_reduce.py:5-72]())

### Custom Model Lifters

Create custom lifters for modifying how Miasm handles specific instructions:

```python
def get_lifter_model_call_call_fixer(lifter_model_call):
    class lifter_model_callCallStackFixer(lifter_model_call):
        def call_effects(self, ad, instr):
            # Custom handling of call effects
    return lifter_model_callCallStackFixer
```

Sources: [example/ida/ctype_propagation.py:225-244]())

## Summary

Miasm's integration and extension capabilities allow it to connect with external tools like IDA Pro and Z3, and to be extended with custom type systems, expression reducers, and translators. These features make Miasm a powerful and flexible framework for reverse engineering and binary analysis.

By leveraging these integrations and extensions, users can:

1. Visualize and analyze Miasm's IR in IDA Pro
2. Perform advanced dependency analysis
3. Infer C types from binary code
4. Translate expressions to Z3/SMT2 for constraint solving
5. Generate C code from assembly
6. Create custom extensions for specific needs

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ida/ctype_propagation.py](example/ida/ctype_propagation.py)
- [example/ida/depgraph.py](example/ida/depgraph.py)
- [example/ida/graph_ir.py](example/ida/graph_ir.py)
- [example/ida/symbol_exec.py](example/ida/symbol_exec.py)
- [example/ida/utils.py](example/ida/utils.py)
- [miasm/core/bin_stream_ida.py](miasm/core/bin_stream_ida.py)

</details>



This page documents the integration between Miasm and IDA Pro, a popular interactive disassembler used for reverse engineering. The integration extends IDA Pro with Miasm's advanced analysis capabilities, including intermediate representation visualization, dependency analysis, symbolic execution, and type inference.

## Overview

Miasm's IDA Pro integration provides several powerful analysis tools that enhance IDA's capabilities:

1. **IR Visualization** - Visualize Miasm's intermediate representation as interactive graphs
2. **Dependency Analysis** - Trace data dependencies through the code
3. **Symbolic Execution** - Perform symbolic execution directly within IDA
4. **Type Propagation** - Infer and propagate C types through the code

The integration works by connecting IDA Pro's user interface and binary database with Miasm's analysis framework.

## Architecture

The integration consists of several Python modules that bridge IDA Pro's API with Miasm's core functionality:

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA_UI["IDA UI Components"]
        IDA_DB["IDA Database"]
    end

    subgraph "Integration Layer"
        BIN_STREAM["bin_stream_ida"]
        UTILS["Utility Functions"]
        FORMS["IDA Forms"]
        VIEWERS["Custom Viewers"]
    end

    subgraph "Miasm Features"
        IR_GRAPH["IR Graph"]
        DEP_GRAPH["Dependency Graph"]
        SYM_EXEC["Symbolic Execution"]
        TYPE_PROP["Type Propagation"]
    end

    subgraph "Miasm Core"
        EXPR["Expression System"]
        IR["IR System"]
        ARCH["Architecture Support"]
        ANAL["Analysis Modules"]
    end

    IDA_UI --> FORMS
    IDA_UI --> VIEWERS
    IDA_DB --> BIN_STREAM

    BIN_STREAM --> ARCH
    UTILS --> FORMS
    UTILS --> VIEWERS

    FORMS --> IR_GRAPH
    FORMS --> DEP_GRAPH
    FORMS --> SYM_EXEC
    FORMS --> TYPE_PROP

    VIEWERS --> IR_GRAPH
    VIEWERS --> DEP_GRAPH
    VIEWERS --> SYM_EXEC

    IR_GRAPH --> IR
    IR_GRAPH --> EXPR
    DEP_GRAPH --> ANAL
    SYM_EXEC --> ANAL
    TYPE_PROP --> ANAL
```

Sources: [example/ida/graph_ir.py](), [example/ida/depgraph.py](), [example/ida/symbol_exec.py](), [miasm/core/bin_stream_ida.py]()

## Core Components

### Binary Stream IDA

The `bin_stream_ida` class provides access to IDA's binary data for Miasm's analysis engine:

```mermaid
classDiagram
    class "bin_stream_str" {
        +offset: int
        +base_address: int
        +getbytes(start, l): bytes
        +readbs(l): bytes
    }
    
    class "bin_stream_ida" {
        +_getbytes(start, l): bytes
        +readbs(l): bytes
        +setoffset(val): void
        +getlen(): int
    }
    
    bin_stream_str <|-- bin_stream_ida
```

The class implements specialized methods for reading binary data directly from IDA's database, including:

- `_getbytes()`: Reads bytes from specific addresses in IDA
- `getlen()`: Determines binary length based on IDA segments
- Error handling for unmapped memory regions

Sources: [miasm/core/bin_stream_ida.py:10-45]()

### Utility Functions

The `utils.py` module provides essential utility functions:

1. **Machine Detection**: `guess_machine()` identifies the processor architecture based on IDA's information
2. **Expression Translation**: `TranslatorIDA` and `expr2colorstr()` convert Miasm expressions to colorized IDA display strings
3. **Translation Forms**: `translatorForm` displays Miasm expressions in different languages (Python, C, etc.)

Sources: [example/ida/utils.py:10-76](), [example/ida/utils.py:78-163](), [example/ida/utils.py:165-217]()

## Features

### IR Graph Visualization

The IR Graph feature displays Miasm's intermediate representation of a function as an interactive graph in IDA.

```mermaid
flowchart TD
    START["User selects function"]
    FORM["GraphIRForm"]
    DISASM["Disassemble function"]
    LIFT["Convert to Miasm IR"]
    SIMPLIFY["Optional: Simplify IR"]
    SSA["Optional: Convert to SSA"]
    GRAPH["Display IR Graph"]
    
    START --> FORM
    FORM --> DISASM
    DISASM --> LIFT
    LIFT --> SIMPLIFY
    SIMPLIFY --> SSA
    SSA --> GRAPH
```

**Key Components:**
- `GraphIRForm`: Configuration dialog for IR graph options
- `GraphMiasmIR`: IDA graph viewer for displaying the IR
- `build_graph()`: Main function that processes and displays the graph

**Configuration Options:**
- Analysis type (basic IR, SSA, SSA+UnSSA)
- Code simplification
- Stack handling options
- Memory loading behavior

**Usage Example:**
```python
# Press Alt+P in IDA or run:
function_graph_ir()
```

This feature helps reverse engineers understand the control flow and data relationships within a function at a deeper level than assembly.

Sources: [example/ida/graph_ir.py:34-72](), [example/ida/graph_ir.py:121-162](), [example/ida/graph_ir.py:181-345](), [example/ida/graph_ir.py:346-368]()

### Dependency Graph Analysis

The Dependency Graph feature traces data dependencies and visualizes them directly in IDA's disassembly view.

```mermaid
flowchart TD
    START["User selects code location"]
    FORM["depGraphSettingsForm"]
    IR["Generate IR"]
    SIMPLIFY["Simplify expressions"]
    DEP["Compute dependency graph"]
    HIGHLIGHT["Highlight & annotate in IDA"]
    
    START --> FORM
    FORM --> IR
    IR --> SIMPLIFY
    SIMPLIFY --> DEP
    DEP --> HIGHLIGHT
```

**Key Components:**
- `depGraphSettingsForm`: Configuration dialog for dependency analysis
- `launch_depgraph()`: Main function for executing the analysis
- `treat_element()`: Processes and displays each dependency

**Configuration Options:**
- Element to track (register, memory, stack argument)
- Analysis point (before line, after line, end of block)
- Analysis method (follow memory, follow calls, include implicit dependencies)
- Visual highlighting options

This feature helps identify how specific values are created and transformed throughout the code.

Sources: [example/ida/depgraph.py:27-159](), [example/ida/depgraph.py:169-206](), [example/ida/depgraph.py:209-274]()

### Type Propagation

The Type Propagation feature infers and propagates C types through the code:

```mermaid
flowchart TD
    START["User selects function/region"]
    FORM["TypePropagationForm"]
    IR["Generate IR"]
    CST["Optional: Constant propagation"]
    TYPE["Load type definitions"]
    ANALYSIS["Perform type propagation"]
    ANNOTATE["Annotate IDA disassembly"]
    
    START --> FORM
    FORM --> IR
    IR --> CST
    CST --> TYPE
    TYPE --> ANALYSIS
    ANALYSIS --> ANNOTATE
```

**Key Components:**
- `TypePropagationForm`: Configuration dialog with typing options
- `TypePropagationEngine`: Engine for analyzing and propagating types
- `CTypeEngineFixer`: Displays typing information as comments

**Configuration Options:**
- Analysis scope (whole function, from address, between addresses)
- Architecture/compiler specification
- Type information source (header file, manual definitions)
- Stack handling behavior

Sources: [example/ida/ctype_propagation.py:24-120](), [example/ida/ctype_propagation.py:149-157](), [example/ida/ctype_propagation.py:247-361]()

### Symbolic Execution

The Symbolic Execution feature symbolically interprets code selections and displays the results:

```mermaid
flowchart TD
    START["User selects code region"]
    DISASM["Disassemble selection"]
    IR["Generate IR"]
    SYMB["Execute symbolically"]
    DISPLAY["Display in custom view"]
    EXPAND["Optional: Expand variables"]
    TRANSLATE["Optional: Translate expressions"]
    
    START --> DISASM
    DISASM --> IR
    IR --> SYMB
    SYMB --> DISPLAY
    DISPLAY --> EXPAND
    DISPLAY --> TRANSLATE
```

**Key Components:**
- `symbolicexec_t`: Custom IDA viewer for symbolic execution results
- `symbolic_exec()`: Main function for performing symbolic execution
- Keyboard shortcuts for exploration and translation

The viewer allows further interaction through:
- Expanding expressions to reveal constituent variables (E key)
- Translating expressions to different representations (T key)
- Navigating results with shortcut keys

Sources: [example/ida/symbol_exec.py:40-117](), [example/ida/symbol_exec.py:133-169]()

## Usage Workflow

A typical workflow using Miasm's IDA integration might include:

1. **Initial Analysis**:
   - Open a binary in IDA Pro
   - Perform basic IDA analysis

2. **IR Exploration**:
   - Use `function_graph_ir()` to visualize a function's IR
   - Identify complex control flow patterns

3. **Dependency Tracing**:
   - Select a critical variable
   - Use `launch_depgraph()` to trace its dependencies
   - Follow data flow through the program

4. **Type Analysis**:
   - Create or import C header definitions
   - Use type propagation to infer types throughout the code
   - Annotate IDA disassembly with type information

5. **Symbolic Analysis**:
   - Select code regions of interest
   - Use symbolic execution to understand possible behaviors
   - Export results for further analysis

## Integration with Other Miasm Components

The IDA integration works with other Miasm components:

- **Expression System**: Expressions are translated between Miasm and IDA representations
- **IR System**: Provides the foundation for all analysis types
- **Architecture Support**: Enables analysis across different processor architectures
- **Analysis Capabilities**: Uses Miasm's analysis modules (symbolic execution, dependency analysis, etc.)

For more details on these core components, see [Core Components](#2) and [Analysis Capabilities](#3).

## Implementation Details

### Architecture Detection

The `guess_machine()` function in `utils.py` maps IDA's processor information to Miasm machine types:

```python
def guess_machine(addr=None):
    "Return an instance of Machine corresponding to the IDA guessed processor"
    
    processor_name = get_inf_attr(INF_PROCNAME)
    info = idaapi.get_inf_structure()
    
    # Determine architecture size (16/32/64-bit)
    if info.is_64bit():
        size = 64
    elif info.is_32bit():
        size = 32
    else:
        size = None
        
    # Map to appropriate Miasm machine
    if processor_name == "metapc":
        # x86 architecture family
        size2machine = {
            64: "x86_64",
            32: "x86_32",
            None: "x86_16",
        }
        machine = Machine(size2machine[size])
    elif processor_name == "ARM":
        # ARM architecture family
        # ...
```

Sources: [example/ida/utils.py:10-76]()

### User Interface Components

The integration leverages IDA's UI components:

1. **Forms**: Configuration dialogs (`GraphIRForm`, `depGraphSettingsForm`, etc.)
2. **Custom Views**: Specialized viewers (`GraphMiasmIR`, `symbolicexec_t`)
3. **Highlighting**: Visual annotations in the disassembly
4. **Comments**: Contextual information added to instructions

Each analysis tool follows a similar pattern:
1. Create a configuration form
2. Process user settings
3. Perform analysis using Miasm
4. Display results in an appropriate way

## Conclusion

Miasm's IDA Pro integration significantly enhances IDA's analysis capabilities by providing access to Miasm's advanced analysis tools. The integration bridges the gap between IDA's user interface and Miasm's analysis framework, enabling reverse engineers to leverage both systems' strengths.

The modular design allows for extensibility and customization to meet specific analysis needs, making it a powerful tool for complex reverse engineering tasks.

---

# Page: Z3/SMT2 Integration

# Z3/SMT2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [test/ir/translators/smt2.py](test/ir/translators/smt2.py)
- [test/ir/translators/z3_ir.py](test/ir/translators/z3_ir.py)

</details>



This document covers Miasm's integration with Z3 and SMT2 solvers for constraint solving. The integration provides translation capabilities from Miasm expressions to Z3 expressions and SMT2 format, enabling advanced constraint solving and symbolic reasoning. This functionality is particularly important for the symbolic execution and dynamic symbolic execution components of Miasm, which rely on constraint solving to analyze execution paths and generate new test cases.

## Architecture Overview

The Z3/SMT2 integration provides a bridge between Miasm's internal expression system and external SMT solvers. This allows symbolic reasoning about complex program states and path constraints.

```mermaid
graph TD
    subgraph "Miasm Expression Layer"
        ExprId["ExprId (Variables)"]
        ExprInt["ExprInt (Constants)"]
        ExprMem["ExprMem (Memory)"]
        ExprOp["ExprOp (Operations)"]
        ExprCond["ExprCond (Conditionals)"]
        ExprSlice["ExprSlice (Bit extraction)"]
    end
    
    subgraph "Translation Layer"
        TrZ3["TranslatorZ3"]
        TrSMT2["TranslatorSMT2"]
    end
    
    subgraph "Solver Layer"
        Z3Solver["z3.Solver"]
        SMT2Format["SMT2 Format"]
        ExternalSolvers["External SMT2 Solvers"]
    end
    
    subgraph "Application Layer"
        DSE["DSEPathConstraint"]
        SymbExec["SymbolicExecution"]
    end
    
    %% Connection from expressions to translators
    ExprId --> TrZ3
    ExprInt --> TrZ3
    ExprMem --> TrZ3
    ExprOp --> TrZ3
    ExprCond --> TrZ3
    ExprSlice --> TrZ3
    
    ExprId --> TrSMT2
    ExprInt --> TrSMT2
    ExprMem --> TrSMT2
    ExprOp --> TrSMT2
    ExprCond --> TrSMT2
    ExprSlice --> TrSMT2
    
    %% Connection from translators to solvers
    TrZ3 --> Z3Solver
    TrSMT2 --> SMT2Format
    SMT2Format --> Z3Solver
    SMT2Format --> ExternalSolvers
    
    %% Applications using solvers
    Z3Solver --> DSE
    Z3Solver --> SymbExec
```

Sources: [miasm/ir/translators/z3_ir.py](), [test/ir/translators/z3_ir.py](), [test/ir/translators/smt2.py](), [miasm/analysis/dse.py]()

## Translator Components

### TranslatorZ3

The `TranslatorZ3` class provides methods to translate Miasm expressions to Z3 expressions, making it possible to use Z3's powerful constraint-solving capabilities with Miasm's expression system.

```mermaid
classDiagram
    class TranslatorZ3 {
        +from_expr(expr)
        -mem Z3Mem
        -endianness str
        -loc_db LocationDB
    }
    
    class Z3Mem {
        +get(addr, size)
        +get_mem_array(size)
        -endianness str
        -mem_dict dict
    }
    
    TranslatorZ3 --> Z3Mem : uses
```

The translator supports a wide range of expression types:
- Variables (`ExprId`)
- Constants (`ExprInt`)
- Memory access (`ExprMem`)
- Operations (`ExprOp`) - arithmetic, logical, shifts, etc.
- Conditionals (`ExprCond`)
- Bit extraction (`ExprSlice`) and composition (`ExprCompose`)

#### Memory Handling

A key component is the `Z3Mem` class that models memory in Z3. It handles memory accesses with proper endianness and maintains separate arrays for different access sizes.

Sources: [miasm/ir/translators/z3_ir.py](), [test/ir/translators/z3_ir.py]()

### TranslatorSMT2

The `TranslatorSMT2` class translates Miasm expressions to SMT2 format, a standardized language for SMT (Satisfiability Modulo Theories) solvers. This allows interoperability with various SMT solvers that support the SMT2 format.

The primary methods are:
- `from_expr`: Translates a Miasm expression to an intermediate representation
- `to_smt2`: Generates SMT2 format string from the intermediate representation

Sources: [test/ir/translators/smt2.py]()

## Integration with Dynamic Symbolic Execution

The Z3/SMT2 integration is critical for Miasm's Dynamic Symbolic Execution (DSE) capabilities. The `DSEPathConstraint` class uses Z3 for path constraint generation and solving.

```mermaid
sequenceDiagram
    participant DSE as DSEPathConstraint
    participant Translator as Translator.to_language("z3")
    participant Z3Solver as z3.Solver
    
    Note over DSE: Symbolic execution of a path
    DSE->>DSE: Track path constraints
    DSE->>Translator: Translate constraints to Z3
    Translator->>Z3Solver: Add constraints
    DSE->>Z3Solver: Check satisfiability
    Z3Solver-->>DSE: Return result
    
    alt is satisfiable
        DSE->>Z3Solver: Get model
        Z3Solver-->>DSE: Return model
        DSE->>DSE: Generate new test case
    end
```

The DSE process:
1. Symbolically executes a path in the program
2. Collects path constraints along the way
3. Translates those constraints to Z3 format
4. Adds constraints to a Z3 solver
5. Checks satisfiability to determine if alternative paths are possible
6. If satisfiable, generates a model that provides input values to explore a new path

Sources: [miasm/analysis/dse.py:504-622]()

## Use Cases and Examples

### Constraint Solving

The primary use case for the Z3/SMT2 integration is solving constraints to:
- Find inputs that trigger specific program behaviors
- Detect unreachable code
- Identify potential vulnerabilities
- Understand program logic through path exploration

```python
# Example of translating and solving constraints
translator = TranslatorZ3()
expr = ExprCond(ExprId("x", 32) < ExprInt(10, 32), 
                ExprInt(1, 32), 
                ExprInt(0, 32))
z3_expr = translator.from_expr(expr)

# Create solver and add constraint
solver = z3.Solver()
solver.add(z3_expr == 1)  # We want the condition to be true

# Check satisfiability and get a model
if solver.check() == z3.sat:
    model = solver.model()
    print(f"x = {model.eval(translator.from_expr(ExprId('x', 32)))}")
```

### Path Exploration in DSE

In Dynamic Symbolic Execution, Z3 is used to solve path constraints and find inputs that trigger different execution paths:

```mermaid
graph LR
    Start["Program Entry"]
    CondA{"if (x > 10)"}
    CondB{"if (y < 5)"}
    CondC{"if (x + y == 15)"}
    PathA["Path A"]
    PathB["Path B"]
    PathC["Path C"]
    PathD["Path D"]
    
    Start --> CondA
    CondA -->|"True"| CondB
    CondA -->|"False"| CondC
    CondB -->|"True"| PathA
    CondB -->|"False"| PathB
    CondC -->|"True"| PathC
    CondC -->|"False"| PathD
    
    style PathA fill:#f9f9f9
    style PathB fill:#f9f9f9
    style PathC fill:#f9f9f9
    style PathD fill:#f9f9f9
```

For each path, the DSE engine:
1. Collects constraints (e.g., `x > 10 && y < 5` for Path A)
2. Negates a constraint to find an alternative path (e.g., `x > 10 && !(y < 5)` for Path B)
3. Solves the constraints using Z3 to generate inputs for the new path

Sources: [miasm/analysis/dse.py:504-622]()

## Z3 vs SMT2 Approaches

While both `TranslatorZ3` and `TranslatorSMT2` serve similar purposes, they have different use cases:

| Feature | TranslatorZ3 | TranslatorSMT2 |
|---------|-------------|----------------|
| Target | Direct Z3 API | SMT2 format file/string |
| Integration | Tightly coupled with Z3 | Works with any SMT2-compatible solver |
| Usage | In-process constraint solving | Can be used for external solvers |
| Performance | Better for interactive solving | Better for batch processing |

## Implementations Details

### Expression Simplifications

Before translation to Z3/SMT2, expressions often undergo simplification to make constraint solving more efficient:

```python
# Example of simplifying before solving
from miasm.expression.simplifications import expr_simp
simplified_expr = expr_simp(complex_expr)
z3_expr = translator.from_expr(simplified_expr)
```

The simplification system handles common patterns like:
- Constant propagation
- Arithmetic simplifications
- Boolean logic simplifications
- Bit manipulation optimizations

Sources: [miasm/expression/simplifications_common.py:15-395](), [miasm/expression/simplifications.py:17-201]()

### Memory Modeling in Z3

The `Z3Mem` class models memory as a collection of Z3 arrays, with separate arrays for different access sizes:

```python
# Z3Mem maintains arrays for different access sizes
mem_arrays = {
    8: z3.Array('mem_8', z3.BitVecSort(32), z3.BitVecSort(8)),
    16: z3.Array('mem_16', z3.BitVecSort(32), z3.BitVecSort(16)),
    32: z3.Array('mem_32', z3.BitVecSort(32), z3.BitVecSort(32)),
    64: z3.Array('mem_64', z3.BitVecSort(32), z3.BitVecSort(64)),
}
```

This approach helps handle memory access with appropriate sizes and endianness.

Sources: [test/ir/translators/z3_ir.py:41-48]()

## Conclusion

The Z3/SMT2 integration in Miasm provides powerful constraint solving capabilities that enable advanced program analysis. By translating Miasm expressions to Z3 and SMT2 formats, Miasm can leverage external solvers for symbolic reasoning, path exploration, and vulnerability discovery. This integration is particularly valuable for dynamic symbolic execution, where constraint solving is essential for exploring alternative program paths.

---

# Page: C Type Inference

# C Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/expression/access_c.py](example/expression/access_c.py)
- [example/expression/expr_c.py](example/expression/expr_c.py)
- [example/expression/expr_reduce.py](example/expression/expr_reduce.py)
- [test/expr_type/test_chandler.py](test/expr_type/test_chandler.py)

</details>



This document provides a technical overview of Miasm's C Type Inference system, which enables the translation between Miasm's internal expression representation and C language constructs. The system allows for inferring C types from assembly code expressions and generating corresponding C code access patterns.

For information about symbolic execution, see [Symbolic Execution](#3.3). For details on Z3/SMT2 integration, see [Z3/SMT2 Integration](#5.2).

## 1. System Overview

The C Type Inference system provides functionality to:

1. Infer possible C types for variables in assembly/binary code
2. Generate C code that corresponds to memory accesses in binary code
3. Translate between Miasm expressions and C type representations
4. Support bidirectional conversion between C code and Miasm IR

```mermaid
graph TD
    subgraph "Miasm Expression System"
        ExprSystem["Expression System"]
    end

    subgraph "C Type Inference"
        TypesMgr["CTypesManager"]
        CHandler["CHandler"]
        Expr2C["ExprToAccessC"]
        C2Expr["ExprCToExpr"]
        ASTTypes["CAstTypes"]
    end

    subgraph "Usage"
        TypeAnalysis["Type Analysis"]
        CodeGen["C Code Generation"]
        ReverseEng["Reverse Engineering"]
    end

    ExprSystem --> Expr2C
    C2Expr --> ExprSystem
    
    ASTTypes --> TypesMgr
    TypesMgr --> CHandler
    CHandler --> Expr2C
    CHandler --> C2Expr
    
    Expr2C --> CodeGen
    C2Expr --> TypeAnalysis
    TypesMgr --> ReverseEng
```

Sources: [example/expression/access_c.py:1-41](), [example/expression/expr_c.py:1-16]()

## 2. Core Components

### 2.1 C Types Manager

The C Types Manager is responsible for storing and managing C type definitions. It provides functionality to:
- Parse C declarations and maintain type information
- Retrieve C type objects
- Check compatibility between types
- Calculate type sizes and field offsets

Two main implementations are available:
- `CTypesManagerNotPacked`: Standard, non-packed structure layout
- `CTypesManagerPacked`: Packed structure layout (no padding between fields)

Sources: [example/expression/access_c.py:56-57](), [example/expression/expr_c.py:8-10]()

### 2.2 C Handler

The `CHandler` class serves as the central interface for all C type operations. It provides methods to:
- Convert Miasm expressions to C code and types
- Convert C code to Miasm expressions and types
- Manage type context for variables

```mermaid
classDiagram
    class CHandler {
        +types_mngr: CTypesManager
        +expr_types: dict
        +C_types: dict
        +exprc2expr: ExprCToExpr
        +expr_to_c(expr): str
        +expr_to_types(expr): types
        +expr_to_c_and_types(expr): tuple
        +c_to_expr(c_str): Expr
        +c_to_type(c_str): CType
        +c_to_expr_and_type(c_str): tuple
    }
    
    class ExprToAccessC {
        +expr_types: dict
        +types_mngr: CTypesManager
        +get_expr_type(expr): type
        +expr_to_c(expr): str
    }
    
    class ExprCToExpr {
        +expr_types: dict
        +types_mngr: CTypesManager
        +get_expr(ast, context): tuple
    }
    
    CHandler --> ExprToAccessC: uses
    CHandler --> ExprCToExpr: uses
```

Sources: [example/expression/access_c.py:114-118](), [example/expression/expr_c.py:46-47](), [test/expr_type/test_chandler.py:514-516]()

### 2.3 C Type Classes

Miasm provides several classes to represent C types:

- `CTypeId`: Represents basic types (int, char, etc.)
- `CTypePtr`: Represents pointer types
- `CTypeArray`: Represents array types
- `CTypeStruct`: Represents structure types
- `CTypeUnion`: Represents union types
- `CTypeFunc`: Represents function types
- `CTypeEnum`: Represents enumeration types

Sources: [test/expr_type/test_chandler.py:20-126](), [example/expression/expr_c.py:19-31]()

## 3. Type Inference Workflow

### 3.1 Type Definition

The first step in using the C Type Inference system is to define the C types that may be present in the binary. This is typically done by providing C declarations:

```mermaid
flowchart TD
    A["Define C Types"] --> B["Create Base Types"]
    B --> C["Create AST Types"]
    C --> D["Add C Declarations"]
    D --> E["Create Types Manager"]
    
    A["Define C Types"] --> F["Create Expression Type Mapping"]
    F --> G["Initialize CHandler"]
    E --> G
```

Sources: [example/expression/access_c.py:121-138](), [example/expression/expr_c.py:18-39]()

### 3.2 Expression Type Mapping

To enable type inference, Miasm needs a mapping between expressions and their potential types. This is provided as a dictionary where:
- Keys are Miasm expressions (typically function arguments)
- Values are sets of possible C types for those expressions

Sources: [example/expression/access_c.py:160-164](), [test/expr_type/test_chandler.py:215-216]()

### 3.3 Expression to C Code

The process of converting a Miasm expression to C code involves:
1. Identifying the expression pattern (memory access, pointer arithmetic, etc.)
2. Determining the appropriate C type based on the expression context
3. Generating C code that represents the expression

```mermaid
sequenceDiagram
    participant App as Application
    participant CH as CHandler
    participant E2C as ExprToAccessC
    participant TM as TypesManager
    
    App->>CH: expr_to_c(expr)
    CH->>E2C: expr_to_c(expr)
    E2C->>TM: get_objc(type_id)
    TM-->>E2C: CType object
    E2C->>E2C: Apply reduction rules
    E2C-->>CH: C code string
    CH-->>App: C code string
```

Sources: [example/expression/access_c.py:169-172](), [test/expr_type/test_chandler.py:519-533]()

### 3.4 C Code to Expression

The reverse process converts C code to Miasm expressions:
1. Parse the C code into an abstract syntax tree
2. Traverse the AST to build the corresponding Miasm expression
3. Determine the associated C type

Sources: [test/expr_type/test_chandler.py:537-554]()

## 4. Custom Expression Reduction

The system supports custom reduction rules to handle specific expression patterns. This is particularly useful for dealing with complex expressions or type conversions.

### 4.1 Expression Reducer

The `ExprReducer` class provides a framework for defining custom reduction rules:

```mermaid
classDiagram
    class ExprReducer {
        +reduction_rules: list
        +reduce(expr): ReduceResult
    }
    
    class StructLookup {
        +CST: str
        +FIELD_A_PTR: str
        +FIELD_A: str
        +reduce_int(node): str
        +reduce_ptr_struct(node): str
        +reduce_ptr_plus_int(node): str
        +reduce_cst_op(node): str
        +reduce_at_struct_ptr(node): str
    }
    
    ExprReducer <|-- StructLookup
```

Sources: [example/expression/expr_reduce.py:1-72]()

### 4.2 Custom ExprToAccessC

For type inference, custom reduction rules can be implemented by extending the `ExprToAccessC` class:

```mermaid
classDiagram
    class ExprToAccessC {
        +reduction_rules: list
    }
    
    class MyExprToAccessC {
        +reduce_compose(node): list
    }
    
    ExprToAccessC <|-- MyExprToAccessC
```

Sources: [example/expression/access_c.py:81-95]()

## 5. Limitations and Capabilities

### 5.1 Supported Expression Patterns

The C type inference system can infer types and generate C code for expressions such as:

| Expression Pattern | Example |
|-------------------|---------|
| Field access | `var1.field` |
| Array indexing | `var1[12][4]` |
| Pointer dereferencing | `*(var1.field->tab[4])` |

Sources: [example/expression/access_c.py:19-26]()

### 5.2 Unsupported Patterns

The system currently has limitations in handling:

| Unsupported Pattern | Example |
|---------------------|---------|
| Arithmetic operations | `var1 + var2` |
| Dynamic indexing | `var1[var2+4]` |
| Conditional expressions | `var1?var2->field:6` |

Sources: [example/expression/access_c.py:27-31]()

## 6. Integration with Dependency Graph

The C Type Inference system integrates with Miasm's Dependency Graph to retrieve possible expressions for a variable and infer types based on those expressions.

```mermaid
flowchart TD
    A["Identify Target Variable"] --> B["Compute DependencyGraph"]
    B --> C["Get Possible Expressions"]
    C --> D["For Each Expression"]
    D --> E["Check If Depends on Typed Arguments"]
    E --> F["Infer Variable Type"]
    F --> G["Generate C Access Code"]
```

Sources: [example/expression/access_c.py:98-111]()

## 7. Usage Examples

### 7.1 Inferring Types from Binary Code

The following example demonstrates how to use the C Type Inference system to infer types from binary code:

1. Define C structure definitions
2. Create a types manager with these definitions
3. Set up the context with argument types
4. Analyze expressions and infer types

Sources: [example/expression/access_c.py:120-172]()

### 7.2 Converting Between C and Miasm Expressions

Another common use case is parsing C expressions to access variables:

1. Define C structure definitions
2. Create a context mapping variable names to types
3. Parse C expressions to get Miasm expressions and types

Sources: [example/expression/expr_c.py:17-62]()

## 8. Implementation Details

### 8.1 Type Definition Process

The process of defining types involves:
1. Creating base types (architecture-specific)
2. Creating an AST representation of types
3. Adding C declarations to the AST
4. Creating a types manager to handle the types

Sources: [example/expression/access_c.py:137-141](), [example/expression/expr_c.py:32-39]()

### 8.2 Architecture-Specific Types

Miasm provides architecture-specific type definitions. For example, `CTypeAMD64_unk` defines types for the AMD64 architecture.

Sources: [example/expression/access_c.py:53](), [example/expression/expr_c.py:9]()

## 9. Practical Applications

### 9.1 Reverse Engineering

The C Type Inference system is particularly useful for reverse engineering, as it allows:
- Recovering structure definitions from binary code
- Understanding memory access patterns
- Generating C code that mimics the binary's behavior

### 9.2 Vulnerability Analysis

By understanding the types and memory access patterns, analysts can identify potential vulnerabilities:
- Buffer overflows
- Type confusions
- Memory corruption issues

Sources: [example/expression/access_c.py:1-16]()

## Summary

Miasm's C Type Inference system provides powerful capabilities for translating between binary code expressions and C language constructs. While it has some limitations with complex expression patterns, it offers valuable functionality for reverse engineering and binary analysis tasks. By integrating with other Miasm components like the Dependency Graph, it enables comprehensive analysis of binary code.

---

# Page: Binary Handling

# Binary Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/core/bin_stream.py](miasm/core/bin_stream.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)

</details>



## Overview

The Binary Handling system in Miasm provides functionality for loading, parsing, and manipulating binary files such as PE (Portable Executable) and ELF (Executable and Linkable Format). This system is responsible for reading binary data, understanding different binary formats, resolving imports/exports, and managing memory for loaded binaries. 

For emulation and execution of loaded binaries, see [Emulation System](#4); for analysis of binary code, see [Binary Analysis](#3.5).

## Binary Stream System

The binary stream system is the foundation of Miasm's binary handling capabilities, providing abstractions for reading binary data from various sources. It offers a unified interface for accessing bytes regardless of whether they come from a file, memory, or other sources.

### Binary Stream Class Hierarchy

```mermaid
classDiagram
    class bin_stream {
        +endianness
        +getbytes(start, l)
        +getbits(start, n)
        +get_u8(addr)
        +get_u16(addr)
        +get_u32(addr)
        +get_u64(addr)
    }
    
    class bin_stream_str {
        +bin: bytes
        +offset: int
        +base_address: int
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class bin_stream_file {
        +bin: file
        +offset: int
        +base_address: int
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class bin_stream_container {
        +bin: Container
        +offset: int
        +readbs(l)
        +_getbytes(start, l)
        +setoffset(val)
    }
    
    class bin_stream_pe {
        +endianness: PE_endianness
    }
    
    class bin_stream_elf {
        +endianness: ELF_endianness
    }
    
    class bin_stream_vm {
        +vm: VmMngr
        +offset: int
        +base_offset: int
        +readbs(l)
        +_getbytes(start, l)
        +setoffset(val)
    }
    
    bin_stream <|-- bin_stream_str
    bin_stream <|-- bin_stream_file
    bin_stream <|-- bin_stream_container
    bin_stream_container <|-- bin_stream_pe
    bin_stream_container <|-- bin_stream_elf
    bin_stream <|-- bin_stream_vm
```

The `bin_stream` class provides methods for reading bytes and bits from a binary source with different endianness. Key capabilities include:

- **Atomic Mode**: Optimizes repeated reads by caching data
- **Endianness Handling**: Supports both little and big endian formats
- **Multi-sized Reads**: Read 8, 16, 32, or 64-bit values efficiently

Specialized subclasses adapt the base functionality for different sources:
- `bin_stream_str`: Reads from strings/bytes in memory
- `bin_stream_file`: Reads from file objects
- `bin_stream_container`: Reads from container objects (PE/ELF)
- `bin_stream_vm`: Reads from the Jitter's virtual memory

Sources: [miasm/core/bin_stream.py:27-320]()

## Binary Format Support

Miasm provides support for loading and manipulating different binary formats, particularly PE and ELF. The focus below is on PE format since it has the most extensive support.

### PE Loading Process

```mermaid
flowchart TD
    A["File Data"] --> B["vm_load_pe()"]
    B --> C{"Are all sections\naligned?"}
    C -->|Yes| D["Load header\nand sections"]
    C -->|No| E["Create single\nlarge section"]
    D --> F["PE Object"]
    E --> F
    F --> G["preload_pe()"]
    G --> H["Fix Imports"]
    H --> I["Executable in Memory"]
```

The PE loader handles various aspects of the PE format:

- **Section Alignment**: Handles both aligned and non-aligned sections
- **Memory Mapping**: Maps sections with appropriate permissions (read/write/execute)
- **Import Directory**: Processes the PE import directory and resolves imports
- **Export Directory**: Processes the PE export directory and handles forwarded exports

Sources: [miasm/jitter/loader/pe.py:172-292]()

### Dependencies and Libraries

The PE loader can also load a binary's dependencies:

```mermaid
flowchart TD
    A["Original Binary"] --> B["get_pe_dependencies()"]
    B --> C["Dependencies List"]
    C --> D["vm_load_pe_and_dependencies()"]
    D --> E["Load Main PE"]
    D --> F["Load Dependencies"]
    F --> G["Handle Forwarded Exports"]
    E --> H["Resolve Imports"]
    G --> H
    H --> I["Ready for Execution"]
```

When loading a binary with dependencies, Miasm:
1. Extracts the list of dependencies from the import directory
2. Loads each dependent library recursively
3. Handles forwarded exports between libraries
4. Resolves all imports to their actual addresses

Sources: [miasm/jitter/loader/pe.py:24-59](), [miasm/jitter/loader/pe.py:585-684]()

## Import and Export Resolution

Import and export resolution is a critical part of binary loading, allowing the program to correctly call external functions.

### Import Resolution

```mermaid
flowchart TD
    A["PE Object"] --> B["get_import_address_pe()"]
    B --> C["Import Table Entries"]
    C --> D["preload_pe()"]
    D --> E["Map DLL to Functions"]
    E --> F["Patch Import Addresses"]
    F --> G["Binary Ready for Execution"]
```

The import resolution system:
1. Extracts import information from the PE file using `get_import_address_pe()`
2. Creates a mapping between DLL names, function names, and virtual addresses
3. Patches the import addresses in the binary's virtual memory

Sources: [miasm/jitter/loader/pe.py:62-90](), [miasm/jitter/loader/pe.py:93-108]()

### Export Resolution and Forwarding

```mermaid
flowchart TD
    A["PE Object"] --> B["get_export_name_addr_list()"]
    B --> C["Export Entries"]
    C --> D["Check Each Export"]
    D --> E{"Is Export\nForwarded?"}
    E -->|Yes| F["Resolve Forwarded Export"]
    E -->|No| G["Use Export Directly"]
    F --> H["Load Target DLL"]
    H --> I["Get Actual Address"]
    G --> J["Final Export Table"]
    I --> J
```

The export resolution system:
1. Extracts export information from the PE file using `get_export_name_addr_list()`
2. Identifies forwarded exports using `is_redirected_export()`
3. For forwarded exports, loads the target DLL and resolves to the actual function
4. Creates a final export table with all functions properly resolved

Sources: [miasm/jitter/loader/pe.py:111-136](), [miasm/jitter/loader/pe.py:139-169]()

## Memory Management for Binaries

When loading a binary, Miasm manages memory allocation and permissions based on the binary format.

### PE Memory Mapping

```mermaid
flowchart TD
    A["PE File Data"] --> B["vm_load_pe()"]
    B --> C{"Section Alignment Check"}
    C -->|Aligned| D["Load PE Header"]
    D --> E["Align Sections"]
    E --> F["Map Each Section"]
    F --> G["Set Permissions"]
    C -->|Not Aligned| H["Create Single Large Page"]
    H --> I["Copy Section Data"]
    G --> J["Loaded PE in Memory"]
    I --> J
```

For PE files, the memory mapping process involves:
1. Checking if sections are aligned
2. For aligned sections:
   - Loading the PE header at the ImageBase
   - Aligning section sizes if needed
   - Mapping each section with appropriate permissions
3. For non-aligned sections:
   - Creating a single large memory page
   - Copying section data to appropriate offsets
4. Setting memory permissions based on section flags (read/write/execute)

Sources: [miasm/jitter/loader/pe.py:172-292]()

## Sandbox Integration

Miasm provides a sandbox system that utilizes the binary handling components to create an environment for executing and analyzing binaries.

### Windows Binary Loading in Sandbox

```mermaid
sequenceDiagram
    participant App as Application
    participant SB as Sandbox_Win_x86_32
    participant PE as PE Loader
    participant Libs as Import Libraries
    participant VM as Virtual Memory
    
    App->>SB: Create(filename)
    SB->>PE: vm_load_pe(filename)
    PE->>VM: Allocate memory pages
    PE->>VM: Load PE header and sections
    PE-->>SB: Return PE object
    SB->>Libs: Create libraries manager
    SB->>PE: preload_pe(pe_obj, libs)
    PE->>Libs: Extract imports
    Libs->>VM: Patch import addresses
    SB->>App: Ready for execution
```

The Sandbox_Win_x86_32 class:
1. Loads the PE file into memory
2. Sets up necessary Windows structures (optional)
3. Loads required DLLs (optional)
4. Resolves imports and exports
5. Prepares the binary for execution

Sources: [miasm/analysis/sandbox.py:185-283]()

## Import Reconstruction

For analyzing obfuscated or packed binaries, Miasm provides import reconstruction capabilities that can recover import information from memory.

### Import Recovery

```mermaid
flowchart TD
    A["Memory Snapshot"] --> B["ImpRecStrategy"]
    B --> C["Search for Import Patterns"]
    C --> D["Identify Import Tables"]
    D --> E["Map to Known Libraries"]
    E --> F["Update Virtual Memory"]
    F --> G["Dump Recovered Binary"]
```

The `ImpRecStrategy` class:
1. Scans memory for patterns that match import tables
2. Identifies sequences of function pointers ending with NULL
3. Maps these to known library functions
4. Updates the libimp_pe object with recovered information
5. Can be used to dump a reconstructed binary via `vm2pe()`

Sources: [miasm/jitter/loader/pe.py:700-834](), [example/jitter/unpack_generic.py:1-53]()

## Practical Applications

The binary handling system supports several key use cases:

1. **Loading and executing binaries** - For emulation and dynamic analysis
2. **Static analysis of binary structure** - Examining the PE/ELF structure without execution
3. **Binary unpacking** - Extracting packed or obfuscated binaries
4. **Binary instrumentation** - Modifying binaries by altering imports, sections, etc.
5. **Memory dumping** - Creating PE/ELF files from memory snapshots

### Binary Unpacking Example

```mermaid
sequenceDiagram
    participant Script as Unpacker
    participant SB as Sandbox
    participant Jit as Jitter
    participant ImRec as ImpRecStrategy
    participant Dumper as vm2pe
    
    Script->>SB: Create sandbox
    SB->>Jit: Load and execute binary
    Note over Jit: Execution until exception
    Script->>ImRec: Create(jitter, libs)
    ImRec->>Jit: Scan memory for imports
    ImRec->>SB: Update libs with recovered imports
    Script->>Dumper: Dump memory to PE file
    Dumper->>Script: Unpacked binary file
```

The `unpack_generic.py` example demonstrates:
1. Loading a potentially packed binary
2. Executing until an error or breakpoint (usually after unpacking)
3. Recovering imports from memory
4. Dumping the unpacked binary to a new PE file

Sources: [example/jitter/unpack_generic.py:1-53]()

## Summary

Miasm's binary handling system provides a comprehensive framework for working with binary files:

- **Binary Streams** - For efficient reading of binary data
- **Binary Format Support** - For understanding PE and ELF structures
- **Import/Export Resolution** - For handling external function calls
- **Memory Management** - For properly mapping binaries in virtual memory
- **Integration with Analysis** - For using loaded binaries in analysis and emulation
- **Import Reconstruction** - For recovering obfuscated import tables

These components work together to provide a foundation for Miasm's analysis and emulation capabilities, allowing for both static and dynamic analysis of binary files.

---

# Page: Binary Streams

# Binary Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [miasm/core/bin_stream.py](miasm/core/bin_stream.py)

</details>



## Purpose and Scope

Binary Streams in Miasm provide a unified interface for reading and accessing binary data from various sources. They serve as the foundation for binary analysis and manipulation tasks within the framework, allowing other components to work with binary data regardless of its origin. 

This page covers the Binary Stream system architecture, interface methods for reading data, specialized streams for different data sources, and how they integrate with other Miasm components. For loading and parsing specific binary formats like PE/ELF, see [PE/ELF Loading](#6.2).

## Overview of Binary Streams

Binary Streams provide a standardized way to access binary data with various utility methods for reading bytes, bits, and integers of different sizes. They handle endianness concerns, support caching for performance optimization, and provide specialized implementations for different data sources including strings, files, and memory.

### Binary Stream Architecture

```mermaid
classDiagram
    class "bin_stream" {
        +endianness
        +enter_atomic_mode()
        +leave_atomic_mode()
        +getbytes(start, l)
        +getbits(start, n)
        +get_u8(addr)
        +get_u16(addr)
        +get_u32(addr)
        +get_u64(addr)
    }
    
    class "bin_stream_str" {
        +bin: input_str
        +offset
        +base_address
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class "bin_stream_file" {
        +bin: binary file
        +offset
        +base_address
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class "bin_stream_container" {
        +bin: binary container
        +offset
        +readbs(l)
        +setoffset(val)
        +getlen()
        +is_addr_in(ad)
    }
    
    class "bin_stream_pe" {
        +endianness from binary._sex
    }
    
    class "bin_stream_elf" {
        +endianness from binary.sex
    }
    
    class "bin_stream_vm" {
        +vm
        +offset
        +base_offset
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    "bin_stream" <|-- "bin_stream_str"
    "bin_stream" <|-- "bin_stream_file"
    "bin_stream" <|-- "bin_stream_container"
    "bin_stream_container" <|-- "bin_stream_pe"
    "bin_stream_container" <|-- "bin_stream_elf"
    "bin_stream" <|-- "bin_stream_vm"
```

Sources: [miasm/core/bin_stream.py:27-320]()

### Integration with Miasm System

```mermaid
graph TD
    subgraph "BinaryStreams"
        BinStream["bin_stream"]
        StrStream["bin_stream_str"]
        FileStream["bin_stream_file"]
        ContStream["bin_stream_container"]
        PEStream["bin_stream_pe"]
        ELFStream["bin_stream_elf"]
        VMStream["bin_stream_vm"]
    end
    
    subgraph "BinaryLoading"
        PELoader["PE Loader"]
        ELFLoader["ELF Loader"]
    end
    
    subgraph "Analysis"
        Disasm["Disassembler"]
        Emulation["Emulation"]
    end
    
    BinStream --> StrStream
    BinStream --> FileStream
    BinStream --> ContStream
    BinStream --> VMStream
    ContStream --> PEStream
    ContStream --> ELFStream
    
    FileStream --> PELoader
    FileStream --> ELFLoader
    PELoader --> PEStream
    ELFLoader --> ELFStream
    
    PEStream --> Disasm
    ELFStream --> Disasm
    VMStream --> Emulation
```

Sources: [miasm/core/bin_stream.py:27-320]()

## Base Binary Stream Interface

The `bin_stream` class is the foundation of the binary stream system, providing the core interface for accessing binary data.

### Core Methods

| Method | Description |
|--------|-------------|
| `getbytes(start, l)` | Read `l` bytes starting at offset `start` |
| `getbits(start, n)` | Read `n` bits starting at bit offset `start` |
| `get_u8(addr)` | Read 8-bit unsigned integer at address `addr` |
| `get_u16(addr)` | Read 16-bit unsigned integer at address `addr` |
| `get_u32(addr)` | Read 32-bit unsigned integer at address `addr` |
| `get_u64(addr)` | Read 64-bit unsigned integer at address `addr` |

Sources: [miasm/core/bin_stream.py:64-169]()

### Endianness Handling

Binary streams support both little-endian and big-endian data formats. The `endianness` attribute of the stream defaults to `LITTLE_ENDIAN` but can be changed. Each of the integer accessor methods (`get_u8`, `get_u16`, etc.) accepts an optional `endianness` parameter to override the default.

```python
# Read 32-bit integer using stream's default endianness
value = stream.get_u32(address)

# Read 32-bit integer with explicit big endianness
value = stream.get_u32(address, endianness=BIG_ENDIAN)
```

Sources: [miasm/core/bin_stream.py:36, 119-169]()

### Atomic Mode and Caching

Binary streams include a caching mechanism to improve performance when reading the same data multiple times. This is controlled by "atomic mode":

```python
# Enter atomic mode (enables caching)
stream.enter_atomic_mode()

# Multiple reads of the same data will be cached
data1 = stream.getbytes(0x1000, 16)
data2 = stream.getbytes(0x1000, 16)  # Retrieved from cache

# Leave atomic mode (disables caching)
stream.leave_atomic_mode()
```

The caching mechanism works by storing results in an internal dictionary, using the tuple `(start, length)` as the key.

Sources: [miasm/core/bin_stream.py:30-78]()

## Specialized Binary Stream Classes

### String-Based Streams

`bin_stream_str` provides a stream interface over Python string or bytes objects.

Key features:
- Works with in-memory binary data stored as strings/bytes
- Supports base address offset for virtual addressing
- Provides `readbs()` method for sequential reading

```python
# Create a stream from a binary string
data = b"\x01\x02\x03\x04"
stream = bin_stream_str(data, base_address=0x1000)

# Read from a specific offset (in absolute addresses)
value = stream.get_u32(0x1000)  # Reads all 4 bytes
```

Sources: [miasm/core/bin_stream.py:172-207]()

### File-Based Streams

`bin_stream_file` provides a stream interface over file objects.

Key features:
- Works with file objects (opened in binary mode)
- Maintains a file pointer for sequential reading
- Supports base address offset for virtual addressing

```python
# Create a stream from a file
with open("binary.bin", "rb") as f:
    stream = bin_stream_file(f, base_address=0x1000)
    
    # Read data
    u32_value = stream.get_u32(0x1000)
```

Sources: [miasm/core/bin_stream.py:209-240]()

### Container-Based Streams

`bin_stream_container` provides a stream interface over Miasm binary containers (like PE and ELF), using the container's virtual address space.

Specialized extensions include:
- `bin_stream_pe` - For PE files, automatically sets endianness based on the PE header
- `bin_stream_elf` - For ELF files, automatically sets endianness based on the ELF header

Key features:
- Accesses data through the container's virtual address mapping
- Handles format-specific details like endianness automatically
- Provides additional methods like `is_addr_in()` to check address validity

Sources: [miasm/core/bin_stream.py:242-287]()

### Virtual Memory Streams

`bin_stream_vm` provides a stream interface over Miasm's virtual memory system (VM).

Key features:
- Reads directly from VM memory
- Automatically determines endianness from the VM
- Useful for emulation and dynamic analysis

```python
# Create a stream from a VM instance
vm_stream = bin_stream_vm(vm, base_offset=0)

# Read memory from the VM
data = vm_stream.getbytes(0x1000, 16)
```

Sources: [miasm/core/bin_stream.py:289-320]()

## Data Flow in Binary Stream Processing

```mermaid
graph LR
    subgraph "InputSources"
        StringData["String/Bytes Data"]
        FileData["File Data"]
        Container["PE/ELF Container"]
        VM["Virtual Memory"]
    end
    
    subgraph "BinaryStreamSystem"
        BSStr["bin_stream_str"]
        BSFile["bin_stream_file"]
        BSCont["bin_stream_container"]
        BSVM["bin_stream_vm"]
        
        GetBytes["getbytes()"]
        GetBits["getbits()"]
        GetU8["get_u8()"]
        GetU16["get_u16()"]
        GetU32["get_u32()"]
        GetU64["get_u64()"]
    end
    
    subgraph "Consumers"
        Disassembler["Disassembler"]
        BinaryLoader["Binary Loader"]
        Analyzer["Analysis Tools"]
    end
    
    StringData --> BSStr
    FileData --> BSFile
    Container --> BSCont
    VM --> BSVM
    
    BSStr --> GetBytes
    BSFile --> GetBytes
    BSCont --> GetBytes
    BSVM --> GetBytes
    
    GetBytes --> GetBits
    GetBytes --> GetU8
    GetBytes --> GetU16
    GetBytes --> GetU32
    GetBytes --> GetU64
    
    GetBytes --> Disassembler
    GetBytes --> BinaryLoader
    GetU32 --> Analyzer
    GetU64 --> Analyzer
```

Sources: [miasm/core/bin_stream.py:27-320]()

## Common Usage Patterns

### Reading Binary Data with Different Endianness

Binary Streams handle both little-endian and big-endian formats. By default, streams use little-endian, but this can be changed:

```python
# Set the stream's default endianness
stream.endianness = BIG_ENDIAN

# Or override for a specific read
value = stream.get_u32(addr, endianness=LITTLE_ENDIAN)
```

### Virtual Addressing

Several binary stream classes support virtual addressing through a base address or offset:

```python
# Create a stream with base address 0x1000
stream = bin_stream_str(data, base_address=0x1000)

# Reading from 0x1000 actually reads from the start of the data
value = stream.get_u32(0x1000)  # Reads bytes 0-3 of the data
```

This feature is particularly useful when working with memory dumps or binary files that have a preferred base address different from zero.

### Sequential Reading

In addition to random access methods like `getbytes()`, some stream classes provide sequential reading methods:

```python
# Set position
stream.offset = 0x1000

# Read bytes sequentially
data1 = stream.readbs(4)  # Reads 4 bytes and advances offset
data2 = stream.readbs(4)  # Reads the next 4 bytes
```

Sources: [miasm/core/bin_stream.py:119-169, 172-207, 209-240]()

## Integration with Other Miasm Components

Binary Streams integrate with many other components in the Miasm framework:

1. **Binary Loading** - PE and ELF loaders use Binary Streams to read file data.
2. **Disassembly** - Disassemblers read instruction bytes through Binary Streams.
3. **Emulation** - VM-based analysis uses `bin_stream_vm` to access emulated memory.
4. **Analysis Tools** - Binary analysis components consume data through the Binary Stream interface.

This abstraction allows these components to operate independently of the underlying data source, whether it's a file, memory region, or other binary container.

The flexibility of the Binary Stream system helps Miasm maintain a clean separation between data access and higher-level analysis, making it easier to extend the framework for different types of binary data sources.

Sources: [miasm/core/bin_stream.py:27-320]()

---

# Page: PE/ELF Loading

# PE/ELF Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)

</details>



## Purpose and Scope

This document details Miasm's capabilities for loading and parsing Portable Executable (PE) and Executable and Linkable Format (ELF) binary files. As a critical component of the Miasm reverse engineering framework, the binary loading subsystem allows analysts to load executable files into Miasm's emulation environment for analysis, manipulation, and execution.

The PE/ELF loading system bridges the gap between static binary formats and Miasm's dynamic analysis capabilities, handling tasks such as:
- Loading binary files into virtual memory
- Resolving imports and dependencies
- Managing exports
- Supporting binary manipulation and instrumentation

This document focuses on the implementation details of the loaders themselves. For information about the emulation system that uses loaded binaries, see [Emulation System](#4).

## Architecture Overview

The binary loading subsystem in Miasm provides unified interfaces for handling both PE and ELF formats while accommodating their structural differences.

```mermaid
graph TD
    subgraph "Binary Loading System"
        BinStream["Binary Streams"]
        PE["PE Loader"]
        ELF["ELF Loader"]
        ImportResolution["Import Resolution"]
        ExportHandling["Export Handling"]
    end
    
    subgraph "External Components"
        VM["Virtual Memory Manager"]
        Sandbox["Sandbox Environment"]
        WinAPI["Windows API Emulation"]
        LinuxAPI["Linux API Emulation"]
    end
    
    BinaryFile["Binary File"] --> BinStream
    BinStream --> PE
    BinStream --> ELF
    
    PE --> ImportResolution
    ELF --> ImportResolution
    
    PE --> ExportHandling
    ELF --> ExportHandling
    
    ImportResolution --> VM
    ExportHandling --> VM
    
    PE --> WinAPI
    ELF --> LinuxAPI
    
    PE --> Sandbox
    ELF --> Sandbox
```

Sources: [miasm/jitter/loader/pe.py:62-90](), [miasm/analysis/sandbox.py:186-256]()

## PE Loading System

### Core Components

The PE loading system consists of several key components that work together to load PE files into memory and prepare them for execution:

```mermaid
classDiagram
    class vm_load_pe {
        +load PE into virtual memory
        +align sections
        +set permissions
    }
    
    class get_import_address_pe {
        +extract import addresses
        +map to library functions
    }
    
    class preload_pe {
        +resolve imports
        +patch virtual memory
    }
    
    class libimp_pe {
        +manage library imports
        +track functions
        +handle redirections
    }
    
    class vm2pe {
        +convert VM memory to PE
        +rebuild import tables
    }
    
    vm_load_pe --> get_import_address_pe: uses
    preload_pe --> get_import_address_pe: uses
    preload_pe --> libimp_pe: updates
    vm2pe --> libimp_pe: references
```

Sources: [miasm/jitter/loader/pe.py:172-292](), [miasm/jitter/loader/pe.py:424-477]()

### Loading Process

The PE loading process involves several steps to properly map the PE file into memory and prepare it for execution:

1. **Parse PE Structure**: The PE file is parsed to extract its headers, sections, and other metadata.
2. **Allocate Memory**: Memory is allocated in the virtual machine for headers and sections.
3. **Map Sections**: Each section of the PE file is loaded into memory with appropriate permissions.
4. **Resolve Imports**: Import tables are parsed and functions are resolved.
5. **Handle Exports**: Export tables are processed for use by other modules.

```mermaid
flowchart TD
    A["Binary PE File"] --> B["Parse PE Structure"]
    B --> C["Check Section Alignment"]
    
    C -- "Aligned" --> D1["Load PE Header"]
    D1 --> E1["Map Each Section with Permissions"]
    
    C -- "Not Aligned" --> D2["Create Single Big Section"]
    D2 --> E2["Copy Section Contents"]
    
    E1 --> F["Resolve Imports"]
    E2 --> F
    
    F --> G["Load Dependencies"]
    G --> H["Return PE Object"]
```

Sources: [miasm/jitter/loader/pe.py:172-292]()

### Import Resolution

Import resolution is a critical part of the PE loading process, allowing the loaded binary to access functions from external libraries:

```mermaid
flowchart LR
    A["PE File"] --> B["Extract Import Descriptors"]
    B --> C["Identify Required Libraries"]
    C --> D["For Each Import"]
    D --> E{"Is It a Redirected Export?"}
    E -- "Yes" --> F["Load Redirected Library"]
    F --> G["Resolve Function Address"]
    E -- "No" --> G
    G --> H["Patch Virtual Memory"]
    H --> I["Next Import"]
    I -- "More Imports" --> D
    I -- "Done" --> J["Imports Resolved"]
```

Sources: [miasm/jitter/loader/pe.py:93-108](), [miasm/jitter/loader/pe.py:524-582]()

### PE Dependencies

Miasm can load and manage PE dependencies automatically:

```mermaid
flowchart TD
    A["Main PE File"] --> B["Extract Dependencies"]
    B --> C["For Each Dependency"]
    C --> D{"Already Loaded?"}
    D -- "Yes" --> E["Use Existing Module"]
    D -- "No" --> F["Load Dependency"]
    F --> G["Get Dependency's Dependencies"]
    G --> C
    C -- "All Dependencies Loaded" --> H["Resolve Cross-Module References"]
    H --> I["Return Loaded Modules"]
```

Sources: [miasm/jitter/loader/pe.py:585-684]()

## ELF Loading System

While the provided code samples include less detail about ELF loading than PE loading, we can infer the general structure and behavior from the sandbox implementation and references to the ELF loader.

### Loading Process

The ELF loading process in Miasm follows a similar structure to PE loading but handles the ELF-specific format:

1. **Parse ELF Structure**: Extract headers, segments, and sections from the ELF file.
2. **Map Segments**: Load segments into virtual memory with appropriate permissions.
3. **Resolve Symbols**: Process dynamic symbol tables to resolve external references.
4. **Set Entry Point**: Determine the program's entry point for execution.

```mermaid
flowchart TD
    A["Binary ELF File"] --> B["Parse ELF Structure"]
    B --> C["Map Program Headers/Segments"]
    C --> D["Resolve Dynamic Symbols"]
    D --> E["Set Up Runtime Environment"]
    E --> F["Return ELF Object"]
```

Sources: [miasm/analysis/sandbox.py:285-314]()

## Integration with Sandbox

The PE/ELF loading system integrates tightly with Miasm's sandbox environment, allowing loaded binaries to be analyzed and executed in a controlled setting.

### Windows Sandbox Integration

```mermaid
flowchart TD
    A["Create Sandbox_Win Instance"] --> B["Load Main PE"]
    B --> C{"Load Base DLLs?"}
    C -- "Yes" --> D["Load Standard Windows DLLs"]
    C -- "No" --> E["Skip DLL Loading"]
    D --> F["Patch PE Imports"]
    E --> F
    F --> G["Set up SEH and PEB Structures"]
    G --> H["Return Ready Sandbox"]
```

Sources: [miasm/analysis/sandbox.py:186-256](), [miasm/os_dep/win_api_x86_32_seh.py:439-463]()

### Linux Sandbox Integration

```mermaid
flowchart TD
    A["Create Sandbox_Linux Instance"] --> B["Load Main ELF"]
    B --> C["Load Required Libraries"]
    C --> D["Preload ELF"]
    D --> E["Set Up Runtime Environment"]
    E --> F["Return Ready Sandbox"]
```

Sources: [miasm/analysis/sandbox.py:285-314]()

## Advanced Features

### Converting VM State to PE

Miasm can convert the state of a virtual machine back to a PE file, which is useful for unpacking or analyzing self-modifying code:

```mermaid
flowchart TD
    A["VM State"] --> B["Create New PE Object"]
    B --> C["Extract Memory Regions"]
    C --> D["Add Sections for Each Memory Region"]
    D --> E["Rebuild Import Table"]
    E --> F["Add Resource Section (Optional)"]
    F --> G["Write PE File to Disk"]
```

Sources: [miasm/jitter/loader/pe.py:336-421](), [example/jitter/unpack_generic.py:45-53]()

### Import Reconstruction

Miasm provides functionality to reconstruct import tables from memory, which is particularly useful for unpacking or analyzing obfuscated binaries:

```mermaid
flowchart TD
    A["Memory Image"] --> B["Create ImpRecStrategy"]
    B --> C["Scan Memory for Function Pointers"]
    C --> D["Identify Library Functions"]
    D --> E["Group Functions by Library"]
    E --> F["Rebuild Import Tables"]
    F --> G["Update Virtual Memory"]
```

Sources: [miasm/jitter/loader/pe.py:700-834](), [example/jitter/unpack_generic.py:47-49]()

## Usage Examples

### Loading a PE File

```python
# Create a sandbox for Windows x86_32
sandbox = Sandbox_Win_x86_32(loc_db, filename, options, globals())

# The PE file is automatically loaded during sandbox initialization
# Access the loaded PE object
pe_obj = sandbox.pe

# Run the loaded binary
sandbox.run()
```

Sources: [miasm/analysis/sandbox.py:509-529]()

### Converting VM State to PE

```python
# After running in the sandbox (perhaps after unpacking)
# Dump the current VM state as a PE file
output_filename = "output.exe"
vm2pe(sandbox.jitter, output_filename, libs=sandbox.libs, e_orig=sandbox.pe)
```

Sources: [example/jitter/unpack_generic.py:45-53]()

## Conclusion

The PE/ELF loading system in Miasm provides a powerful interface for loading, manipulating, and analyzing binary files. By properly handling the complexities of different binary formats, it enables the rest of the Miasm framework to focus on analysis and emulation without worrying about the specifics of binary loading.

The system is designed to be flexible and extensible, supporting different architectures and operating systems while providing a consistent interface for the rest of the framework.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/disasm/full.py](example/disasm/full.py)
- [example/expression/asm_to_ir.py](example/expression/asm_to_ir.py)
- [example/expression/constant_propagation.py](example/expression/constant_propagation.py)
- [example/expression/get_read_write.py](example/expression/get_read_write.py)
- [example/expression/graph_dataflow.py](example/expression/graph_dataflow.py)
- [example/symbol_exec/depgraph.py](example/symbol_exec/depgraph.py)
- [test/arch/arm/arch.py](test/arch/arm/arch.py)
- [test/arch/mips32/arch.py](test/arch/mips32/arch.py)
- [test/arch/msp430/arch.py](test/arch/msp430/arch.py)
- [test/arch/sh4/arch.py](test/arch/sh4/arch.py)
- [test/arch/x86/arch.py](test/arch/x86/arch.py)
- [test/test_all.py](test/test_all.py)

</details>



The Miasm Testing Framework provides comprehensive testing capabilities to ensure the correctness and stability of Miasm's reverse engineering functionality. This document describes the testing infrastructure, test types, and how to run and create tests for the Miasm project.

## Overview

Miasm's testing framework validates various aspects of the system, from low-level architecture support to high-level analysis features. The framework includes:

- A test orchestration system with support for dependencies and products
- Specialized test classes for different types of components
- A tagging system for categorizing and filtering tests
- Support for multiple execution environments (Python, LLVM, GCC)

The testing framework is primarily implemented in [test/test_all.py](), which serves as both the test runner and the definition point for test classes.

Sources: [test/test_all.py:1-42]()

## Test Organization

The testing infrastructure is structured around a hierarchy of test classes, each targeting specific aspects of Miasm's functionality.

```mermaid
classDiagram
    class Test {
        +base_dir: str
        +command_line: list
        +products: list
        +tags: list
        +depends: list
    }
    class RegressionTest {
        +base_dir: "test/" + base_dir
        +get_sample(sample_name): str
    }
    class ArchUnitTest {
        +jitter_engines: list
    }
    class QEMUTest {
        +SCRIPT_NAME: str
        +SAMPLE_NAME: str
        +EXPECTED_PATH: str
    }
    class SemanticTestAsm {
        +shellcode_script: str
    }
    class SemanticTestExec {
        +launcher_dct: dict
    }
    class Example {
        +sample_dir: str
        +example_dir: str
    }
    class TestDepgraph {
        +example_depgraph: str
        +launcher: str
    }
    
    Test <|-- RegressionTest
    Test <|-- Example
    RegressionTest <|-- ArchUnitTest
    RegressionTest <|-- QEMUTest
    RegressionTest <|-- SemanticTestAsm
    RegressionTest <|-- SemanticTestExec
    RegressionTest <|-- TestDepgraph
    Example <|-- ExampleAssembler
    Example <|-- ExampleDisassembler
    Example <|-- ExampleExpression
    Example <|-- ExampleJitter
    Example <|-- ExampleLoader
    Example <|-- ExampleSymbolExec
    
    ExampleAssembler <|-- ExampleShellcode
    ExampleDisassembler <|-- ExampleDisasmFull
    ExampleJitter <|-- ExampleJitterNoPython
```

Sources: [test/test_all.py:18-86](), [test/test_all.py:126-176](), [test/test_all.py:258-299](), [test/test_all.py:415-506](), [test/test_all.py:482-784]()

### Core Test Components

- **Test**: Base class for all tests, defining common attributes like command line, dependencies, and expected outputs
- **TestSet**: Collection of tests to execute, provides methods to add tests and run them
- **RegressionTest**: Specialized test for regression testing, typically located in the test directory
- **Example**: Specialized test for example code, located in the example directory

The system supports test dependencies (tests that must run before other tests) and products (files produced by tests that may be used by other tests).

Sources: [test/test_all.py:38-49](), [test/test_all.py:39-54](), [test/test_all.py:482-501]()

## Test Types

### Regression Tests

Regression tests ensure that core functionality continues to work as expected after code changes. These tests focus on:

- Core components: graph system, location database, etc.
- Expression system: operations, simplifications, parsing
- IR: symbolic execution, IR transformations
- OS-dependent features: Windows API, Linux stdlib

```mermaid
graph TD
    subgraph "Regression Tests"
        Core["Core Tests"]
        Expression["Expression Tests"]
        IR["IR Tests"]
        OSDep["OS Dependent Tests"]
        Analysis["Analysis Tests"]
    end
    
    Core --> |"Tests"| CoreModules["Core Modules
    - graph.py
    - locationdb.py
    - asmblock.py
    - modint.py"]
    
    Expression --> |"Tests"| ExprModules["Expression Modules
    - expression.py
    - simplifications.py
    - parser.py"]
    
    IR --> |"Tests"| IRModules["IR Modules
    - symbexec.py
    - ir.py
    - reduce_graph.py"]
    
    OSDep --> |"Tests"| OSModules["OS Modules
    - Windows API
    - Linux stdlib"]
    
    Analysis --> |"Tests"| AnalysisModules["Analysis Modules
    - depgraph.py
    - data_flow.py
    - range.py"]
```

Sources: [test/test_all.py:38-54](), [test/test_all.py:310-402]()

### Architecture Tests

Architecture tests validate the correctness of architecture-specific functionality:

- Instruction decoding
- Assembly syntax
- Semantic behavior
- Architecture-specific IR lifting

Each supported architecture (x86, ARM, MIPS, etc.) has its own set of tests with instruction test cases.

Sources: [test/test_all.py:56-69](), [test/test_all.py:72-121](), [test/arch/x86/arch.py:34-556](), [test/arch/arm/arch.py:19-246](), [test/arch/mips32/arch.py:11-241](), [test/arch/msp430/arch.py:19-106](), [test/arch/sh4/arch.py:14-391]()

### QEMU Tests

QEMU tests compare Miasm's behavior against QEMU's implementation, focusing on:

- Instruction execution
- Register operations
- Memory operations
- Flags computation

These tests are particularly important for validating the correctness of the emulation system.

Sources: [test/test_all.py:126-146](), [test/test_all.py:149-244]()

### Semantic Tests

Semantic tests focus on the semantic behavior of assembly code:

- `SemanticTestAsm`: Tests assembling source code into binary
- `SemanticTestExec`: Tests executing assembled code

Sources: [test/test_all.py:258-308]()

### Example Tests

Example tests demonstrate Miasm's usage and serve as functional tests:

- Assembler examples
- Disassembler examples
- Expression analysis examples
- Jitter (Just-In-Time) examples
- Symbol execution examples

Sources: [test/test_all.py:482-501](), [test/test_all.py:504-590](), [test/test_all.py:596-662](), [test/test_all.py:670-704](), [test/test_all.py:720-772](), [test/test_all.py:776-851]()

## Test Execution System

The test execution system in Miasm provides flexibility in running tests with different configurations and environments.

```mermaid
graph TB
    subgraph "Test Execution Flow"
        TestSet["TestSet
        Collection of tests"]
        Arguments["Command-line Arguments
        - Tags filtering
        - Execution mode
        - Coverage"]
        TestRunner["Test Runner
        test_all.py"]
        
        TestSet --> TestRunner
        Arguments --> TestRunner
        
        TestRunner --> Filtering["Test Filtering
        - Include/exclude tags
        - Test selection"]
        
        Filtering --> |"Selected tests"| Execution["Test Execution
        - Sequential/Parallel
        - With/without coverage"]
        
        Execution --> |"Test products"| Results["Test Results
        - Success/Failure
        - Generated files"]
    end
```

Sources: [test/test_all.py:912-977]()

### Command-line Options

The test runner supports multiple command-line options:

| Option | Description |
|--------|-------------|
| `-m, --mono` | Force monothreading |
| `-c, --coverage` | Include code coverage |
| `-t, --omit-tags` | Omit tests based on tags |
| `-o, --only-tags` | Restrict to tests based on tags |
| `-n, --do-not-clean` | Do not clean test products |

Sources: [test/test_all.py:912-924]()

### Tags System

The tags system allows categorizing and filtering tests based on their characteristics:

| Tag | Description |
|-----|-------------|
| `regression` | Regression tests |
| `example` | Examples |
| `long` | Very time-consuming tests |
| `llvm` | Tests requiring LLVM |
| `gcc` | GCC-based tests |
| `python` | Python jitted tests |
| `z3` | Tests needing Z3 dependency |
| `qemu` | QEMU tests |
| `cparser` | Tests needing pycparser |
| `linux` | Tests that must run on Linux |

Sources: [test/test_all.py:26-36]()

## Creating Tests

### Creating Regression Tests

Regression tests are created by extending the `RegressionTest` class:

```python
testset += RegressionTest(["script_name.py"], base_dir="path/to/dir")
```

For tests with expected output files (products):

```python
testset += RegressionTest(["script_name.py"], 
                         base_dir="path/to/dir",
                         products=["output1.txt", "output2.dot"])
```

Sources: [test/test_all.py:310-320]()

### Creating Architecture Tests

Architecture tests require defining test cases with assembly instructions and their binary encodings:

```python
reg_tests_arch = [
    ("address    INSTRUCTION  OPERANDS", "binary_encoding"),
    # More test cases...
]

for s, l in reg_tests_arch:
    # Test disassembly
    mn = machine.dis(binary, options)
    assert str(mn) == assembly_string
    
    # Test assembly
    l = machine.fromstring(assembly_string, options)
    a = machine.asm(l)
    assert binary in a
```

Sources: [test/arch/x86/arch.py:34-556](), [test/arch/arm/arch.py:19-246](), [test/arch/mips32/arch.py:11-241]()

### Creating Example Tests

Example tests demonstrate how to use Miasm's features and validate their functionality:

```python
testset += ExampleClass(["script_name.py", "arg1", "arg2"], 
                       products=["output.dot"])
```

Sources: [test/test_all.py:502-590]()

## Integration with unittest

Miasm's testing framework integrates with Python's `unittest` module for compatibility with standard Python testing tools.

The `TestSequence` class provides this integration by parameterizing tests and running them through the unittest framework.

Sources: [test/test_all.py:861-906]()

## Testing Architecture-Specific Features

Architecture testing is a significant part of Miasm's testing framework, focusing on instruction decoding, encoding, and semantic behavior.

The workflow for architecture tests typically follows this pattern:

```mermaid
graph LR
    subgraph "Architecture Testing Workflow"
        TestCases["Test Cases
        - Assembly instructions
        - Binary encodings"]
        
        TestCases --> Disassembly["Disassembly Test
        Binary → Assembly"]
        
        Disassembly --> Assembly["Assembly Test
        Assembly → Binary"]
        
        Assembly --> Semantic["Semantic Test
        Execute instructions"]
    end
```

Each architecture module (x86, ARM, MIPS, etc.) includes comprehensive test cases for its instruction set.

Sources: [test/arch/x86/arch.py:1-836](), [test/arch/arm/arch.py:1-787](), [test/arch/mips32/arch.py:1-277](), [test/arch/msp430/arch.py:1-108](), [test/arch/sh4/arch.py:1-433]()

## Example Use Cases

### Basic Regression Test

Running a simple regression test for a core module:

```bash
python test/test_all.py -o regression
```

### Architecture-Specific Test

Testing a specific architecture:

```bash
python test/test_all.py -o regression -o x86
```

### Testing with Different JIT Engines

Testing with specific JIT engines:

```bash
python test/test_all.py -o llvm  # Test with LLVM JIT
python test/test_all.py -o gcc   # Test with GCC JIT
python test/test_all.py -o python # Test with Python JIT
```

Sources: [test/test_all.py:75-121](), [test/test_all.py:784-849]()

## Conclusion

Miasm's testing framework provides a robust system for validating the correctness of the various components of the framework. By combining different test types, execution environments, and validation methods, it ensures that Miasm's functionality remains reliable across different platforms and use cases.

The modular design of the testing framework also makes it easier to add new tests as the framework evolves, maintaining the quality and reliability of the codebase.

---

# Page: Regression Testing

# Regression Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/disasm/full.py](example/disasm/full.py)
- [example/expression/asm_to_ir.py](example/expression/asm_to_ir.py)
- [example/expression/constant_propagation.py](example/expression/constant_propagation.py)
- [example/expression/get_read_write.py](example/expression/get_read_write.py)
- [example/expression/graph_dataflow.py](example/expression/graph_dataflow.py)
- [example/symbol_exec/depgraph.py](example/symbol_exec/depgraph.py)
- [test/test_all.py](test/test_all.py)

</details>



Miasm's regression testing system ensures code modifications maintain expected behavior by validating functionality across all framework components. This automated testing infrastructure extends Python's unittest framework with additional capabilities such as test dependencies, tagging, and specialized test types for different components.

## Testing Framework Architecture

The testing framework is built around several key classes that organize and execute tests:

```mermaid
classDiagram
    class Test {
        +base_dir: str
        +command_line: list
        +products: list
        +tags: list
        +depends: list
        +cmd(): void
    }
    
    class TestSet {
        +tests: list
        +add_test(test): void
        +__add__(test): TestSet
    }
    
    class RegressionTest {
        +base_dir: str = "test/base_dir"
        +tags: list = ["REGRESSION"]
        +get_sample(sample_name): str
    }
    
    class ArchUnitTest {
        +jitter_engines: list = ["llvm", "gcc", "python"]
        +__init__(script, jitter, *args, **kwargs)
    }
    
    class QEMUTest {
        +SCRIPT_NAME: str = "testqemu.py"
        +SAMPLE_NAME: str = "test-i386"
        +EXPECTED_PATH: str = "expected"
        +jitter_engines: list = ["llvm", "python", "gcc"]
    }
    
    class Example {
        +sample_dir: str = "../samples"
        +example_dir: str
        +tags: list = ["EXAMPLE"]
    }
    
    Test <|-- RegressionTest
    RegressionTest <|-- ArchUnitTest
    RegressionTest <|-- QEMUTest
    Test <|-- Example
    TestSet o-- Test : contains
```

- `Test`: Base class for all tests, defining common properties like command line arguments and dependencies
- `TestSet`: Container that manages collections of tests
- `RegressionTest`: Specialization for regression tests, setting appropriate base directory and tagging
- Specialized test classes: Handle specific test scenarios (architecture unit tests, QEMU compatibility tests, etc.)

Sources: [test/test_all.py:17-50]()

## Test Categories and Organization

Tests in Miasm are organized into logical categories based on the framework component they validate:

### Architecture Tests
Basic tests for each supported architecture's core functionality:

```python
testset += RegressionTest(["x86/arch.py"], base_dir="arch",
                         products=["x86_speed_reg_test.bin",
                                  "regression_test16_ia32.bin",
                                  "regression_test32_ia32.bin",
                                  "regression_test64_ia32.bin"])
testset += RegressionTest(["arm/arch.py"], base_dir="arch")
testset += RegressionTest(["aarch64/arch.py"], base_dir="arch")
# ... more architectures
```

Sources: [test/test_all.py:56-67]()

### Architecture Unit Tests
Tests specific to architecture instructions and behaviors:

```python
class ArchUnitTest(RegressionTest):
    """Test against arch unit regression tests"""
    jitter_engines = ["llvm", "gcc", "python"]
```

These tests run instruction-specific tests (floating point, string operations, etc.) across multiple execution engines.

Sources: [test/test_all.py:72-121]()

### QEMU Compatibility Tests
Tests that verify Miasm's compatibility with QEMU's behavior:

```python
class QEMUTest(RegressionTest):
    """Test against QEMU regression tests
    An expected output is provided, computed on a x86 host"""
    SCRIPT_NAME = "testqemu.py"
    SAMPLE_NAME = "test-i386"
    EXPECTED_PATH = "expected"
    jitter_engines = ["llvm", "python", "gcc"]
```

Sources: [test/test_all.py:126-202]()

### Core and Expression System Tests
Tests for fundamental components like expressions, IR, and graph handling:

```python
# Core component tests
for script in ["modint.py", "interval.py", "graph.py", "parse_asm.py", ...]:
    testset += RegressionTest([script], base_dir="core")

# Expression system tests
for script in ["expression.py", "stp.py", "simplifications.py", ...]:
    testset += RegressionTest([script], base_dir="expression")
```

Sources: [test/test_all.py:310-340]()

### Analysis Tool Tests
Tests for advanced analysis capabilities like dependency graphs and data flow analysis:

```python
testset += RegressionTest(["depgraph.py"], base_dir="analysis", 
                         products=["graph_test_01_00.dot", ...])
testset += RegressionTest(["data_flow.py"], base_dir="analysis",
                         products=["simp_graph_01.dot", ...])
```

Sources: [test/test_all.py:372-403]()

## Test Execution Workflow

The testing process follows a structured workflow:

```mermaid
flowchart TD
    A["test_all.py main"] --> B["Parse Command-Line Arguments"]
    B --> C["Initialize TestSet"]
    C --> D["Add Tests to TestSet"]
    D --> E["Filter Tests by Tags"]
    E --> F["Execute Shellcode Generation Tests"]
    F --> G["Execute Main Tests"]
    G --> H["Report Results"]
    
    subgraph "Test Execution"
    J["Setup Test Environment"] --> K["Run Test Command"]
    K -- Success --> L["Verify Products"]
    K -- Failure --> M["Report Failure"]
    L -- Success --> N["Test Passed"]
    L -- Failure --> O["Test Failed"]
    end
```

Sources: [test/test_all.py:861-905](), [test/test_all.py:910-949]()

## Running Tests

### Command-Line Interface

To run regression tests, use the `test_all.py` script with various options:

```
python test/test_all.py [options]
```

Options include:
- `-m, --mono`: Force monothreading
- `-c, --coverage`: Include code coverage
- `-t, --omit-tags`: Omit tests based on tags
- `-o, --only-tags`: Restrict to tests based on tags
- `-n, --do-not-clean`: Do not clean test products

Sources: [test/test_all.py:911-925]()

### Test Tags

Tests are categorized using tags that can be used for filtering:

| Tag | Description |
|-----|-------------|
| `REGRESSION` | Regression tests |
| `EXAMPLE` | Example tests |
| `LONG` | Very time-consuming tests |
| `LLVM` | Tests requiring LLVM |
| `GCC` | GCC-based tests |
| `PYTHON` | Python jitted tests |
| `Z3` | Tests requiring Z3 |
| `QEMU` | QEMU tests |
| `CPARSER` | Tests requiring pycparser |
| `LINUX` | Tests that must run on Linux |

For example, to run only regression tests that don't require LLVM:

```
python test/test_all.py --only-tags regression --omit-tags llvm
```

Sources: [test/test_all.py:26-36](), [test/test_all.py:933-948]()

## Test Dependencies and Products

### Test Dependencies

Tests can depend on other tests, ensuring they run in the correct order:

```python
# Generate a binary file
test_x86_64_mul_div = SemanticTestAsm("x86_64", "PE", ["mul_div"])
testset += test_x86_64_mul_div

# Test that depends on the generated binary
testset += SemanticTestExec("x86_64", "PE", 0x401000, ["mul_div"],
                          depends=[test_x86_64_mul_div])
```

Dependencies are particularly important for tests that rely on files generated by other tests, such as compiled binaries or assembly outputs.

Sources: [test/test_all.py:301-308]()

### Test Products

Tests can generate output files (products) that may be used by other tests or manually inspected:

```python
testset += RegressionTest(["asmblock.py"], base_dir="core",
                         products=["graph.dot", "graph2.dot",
                                  "graph3.dot", "graph4.dot"])
```

By default, these products are cleaned up after test execution, but this can be disabled with the `--do-not-clean` option.

Sources: [test/test_all.py:321-323]()

## Real-World Test Examples

### Dependency Graph Analysis Tests

These tests validate the dependency graph functionality:

```python
class TestDepgraph(RegressionTest):
    """Dependency graph test"""
    example_depgraph = os.path.join("..", "..", "example", "symbol_exec",
                                   "depgraph.py")
    launcher = "dg_check.py"

    def __init__(self, test_nb, implicit, base_addr, target_addr, elements,
                 nb_sol, *args, **kwargs):
        super(TestDepgraph, self).__init__([self.launcher],
                                          *args, **kwargs)
        self.base_dir = os.path.join(self.base_dir, "analysis")
        self.products = ["sol_%d.dot" % i for i in range(nb_sol)]
        # ...
```

This test class runs the dependency graph script (`example/symbol_exec/depgraph.py`) with different parameters and verifies its output.

Sources: [test/test_all.py:415-445](), [example/symbol_exec/depgraph.py:1-127]()

### Disassembler Tests

These tests validate the disassembler functionality:

```python
class ExampleDisasmFull(ExampleDisassembler):
    """DisasmFull specificities:
    - script: disasm/full.py
    - flags: -g -s
    - @products: graph_execflow.dot, graph_irflow.dot, graph_irflow_raw.dot,
                 lines.dot, out.dot
    """

    def __init__(self, *args, **kwargs):
        super(ExampleDisasmFull, self).__init__(*args, **kwargs)
        self.command_line = ["full.py", "-g", "-ss", "-d", "-p", "-x", "-m"] + self.command_line
        self.products += ["graph_defuse.dot", "graph_execflow.dot", "ssa.dot",
                          "graph_irflow.dot", "graph_irflow_raw.dot", "lines.dot", "graph_irflow_reduced.dot"]
```

This test runs the full disassembler script (`example/disasm/full.py`) with various options and verifies the generated output files.

Sources: [test/test_all.py:616-628](), [example/disasm/full.py:1-320]()

## Creating New Tests

To add a new regression test:

1. Determine the appropriate test category and base class
2. Define the test script, parameters, and expected products
3. Add the test to the testset

Example for a basic regression test:

```python
# Define a new regression test
new_test = RegressionTest(["path/to/test_script.py"], base_dir="category",
                         products=["expected_output.bin"])
testset += new_test
```

For architecture-specific tests:

```python
# Define a new architecture unit test
new_arch_test = ArchUnitTest("x86/unit/new_test.py", "llvm", base_dir="arch")
testset += new_arch_test
```

Sources: [test/test_all.py:301-308](), [test/test_all.py:84-117]()

## Relationship to Other Testing Components

The regression testing system works alongside other testing components in Miasm:

```mermaid
graph TD
    subgraph "Testing Framework"
        A["Regression Testing"]
        B["Architecture Testing"]
        C["Example Testing"]
    end
    
    subgraph "Core Components Being Tested"
        D["Expression System"]
        E["IR System"]
        F["Architecture Support"]
        G["Analysis Tools"]
    end
    
    A -->|validates| D
    A -->|validates| E
    A -->|validates| F
    A -->|validates| G
    
    B -->|specializes| A
    B -->|focuses on| F
    
    C -->|specializes| A
    C -->|validates examples| D
    C -->|validates examples| E
    C -->|validates examples| F
    C -->|validates examples| G
```

While Architecture Testing (covered in [Architecture Testing](#7.2)) focuses specifically on validating individual architectures, the regression testing system provides a broader framework for testing all components of Miasm.

Sources: [test/test_all.py:17-50](), [test/test_all.py:56-67](), [test/test_all.py:482-497]()

## Conclusion

Miasm's regression testing system provides a robust infrastructure for ensuring code changes don't break existing functionality. By organizing tests into categories, supporting dependencies between tests, and allowing for selective test execution through tagging, the system enables comprehensive validation of the framework's components.

The system's design allows it to grow alongside the framework, with specialized test classes for new features and capabilities. This ensures that Miasm maintains its reliability and correctness as it evolves.

---

# Page: Architecture Testing

# Architecture Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/arch/arm/arch.py](test/arch/arm/arch.py)
- [test/arch/mips32/arch.py](test/arch/mips32/arch.py)
- [test/arch/msp430/arch.py](test/arch/msp430/arch.py)
- [test/arch/sh4/arch.py](test/arch/sh4/arch.py)
- [test/arch/x86/arch.py](test/arch/x86/arch.py)

</details>



## Purpose and Scope

This document details how Miasm tests its architecture-specific components to ensure proper disassembly, assembly, and semantic lifting across multiple CPU architectures. Architecture testing in Miasm focuses on verifying that the framework can correctly convert between binary machine code and assembly representations for each supported CPU architecture, and that the semantics of instructions are correctly implemented.

For information about general regression testing, see [Regression Testing](#7.1).

## Overview of Architecture Testing

Architecture testing in Miasm verifies several critical functionalities:

1. **Disassembly**: Converting binary machine code to assembly instructions
2. **Assembly**: Converting assembly instructions back to binary machine code
3. **Instruction semantics**: Ensuring that the behavior of instructions is correctly modeled
4. **Cross-architecture support**: Maintaining consistent functionality across multiple CPU architectures

```mermaid
flowchart TD
    subgraph "Architecture Testing Flow"
        TestCase["Test Case Definition"]
        Disassemble["Disassemble Hex to Assembly"]
        Assemble["Assemble to Hex"]
        Validate["Validate Results"]
        Performance["Performance Testing"]
        
        TestCase --> Disassemble
        Disassemble --> Validate
        TestCase --> Assemble
        Assemble --> Validate
        TestCase --> Performance
    end
```

Sources: [test/arch/x86/arch.py:31-614](test/arch/x86/arch.py:31-614), [test/arch/arm/arch.py:19-615](test/arch/arm/arch.py:19-615)

## Test Structure and Organization

Architecture tests in Miasm are organized in a consistent structure within the `test/arch/` directory, with subdirectories for each supported architecture.

```mermaid
graph TD
    subgraph "Architecture Test Organization"
        TestArch["test/arch/"]
        X86["x86/arch.py"]
        ARM["arm/arch.py"]
        MIPS["mips32/arch.py"]
        MSP["msp430/arch.py"]
        SH4["sh4/arch.py"]
        Others["...other architectures"]
        
        TestArch --> X86
        TestArch --> ARM
        TestArch --> MIPS
        TestArch --> MSP
        TestArch --> SH4
        TestArch --> Others
        
        subgraph "Common Test Components"
            TestCases["Test Case Definitions"]
            DisTest["Disassembly Testing"]
            AsmTest["Assembly Testing"]
            PerfTest["Performance Testing"]
        end
        
        X86 --- TestCases
        X86 --- DisTest
        X86 --- AsmTest
        X86 --- PerfTest
    end
```

Sources: [test/arch/x86/arch.py:1-13](test/arch/x86/arch.py:1-13), [test/arch/arm/arch.py:1-11](test/arch/arm/arch.py:1-11), [test/arch/mips32/arch.py:1-9](test/arch/mips32/arch.py:1-9)

## Test Case Definition

Test cases for architecture testing follow a standardized format across all architectures. Each test case is defined as a tuple containing:

1. The architecture mode (e.g., 16-bit, 32-bit, 64-bit for x86)
2. The expected assembly instruction string
3. The hexadecimal representation of the machine code

For example, in the x86 architecture tests:

```
(m32, "XXXXXXXX    CPUID", "0fa2")
```

This represents a 32-bit mode test case for the CPUID instruction with hexadecimal representation "0fa2".

### Test Case Coverage

For comprehensive testing, Miasm's architecture tests include a wide variety of instruction types:

| Instruction Category | Examples | Purpose |
|----------------------|----------|---------|
| Basic Arithmetic | ADD, SUB, MUL, DIV | Verify core arithmetic operations |
| Logical Operations | AND, OR, XOR, NOT | Test bitwise operations |
| Control Flow | JMP, CALL, RET, Bcc | Ensure proper branching behavior |
| Data Movement | MOV, PUSH, POP, LEA | Test data transfer instructions |
| SIMD Instructions | MMX, SSE operations | Verify vector instruction support |
| Special Instructions | CPUID, SVC, syscalls | Test architecture-specific features |
| Floating Point | FADD, FMUL, FDIV | Verify FPU operations |

Sources: [test/arch/x86/arch.py:31-614](test/arch/x86/arch.py:31-614), [test/arch/arm/arch.py:19-240](test/arch/arm/arch.py:19-240), [test/arch/mips32/arch.py:11-254](test/arch/mips32/arch.py:11-254)

## Test Execution Process

The architecture testing process follows a bidirectional verification approach to ensure both disassembly and assembly work correctly.

```mermaid
sequenceDiagram
    participant TC as "Test Case"
    participant DIS as "Disassembler"
    participant ASM as "Assembler"
    participant VAL as "Validator"
    
    TC->>DIS: Provide Hex Code
    DIS->>VAL: Generate Assembly
    VAL->>VAL: Compare with Expected Assembly
    
    TC->>ASM: Provide Assembly
    ASM->>VAL: Generate Hex Code
    VAL->>VAL: Compare with Expected Hex
```

### Disassembly Testing

The disassembly test process takes the hexadecimal machine code from each test case, passes it to the corresponding architecture's disassembler, and verifies that the resulting assembly instruction matches the expected string.

```python
# Disassembly test pattern
b = h2i((hex_string))
mn = mn_arch.dis(b, mode)
assert(str(mn) == expected_assembly)
```

### Assembly Testing

The assembly test performs the reverse operation, taking the assembly instruction string and using the assembler to generate machine code, then verifying it matches the expected hexadecimal representation.

```python
# Assembly test pattern
l = mn_arch.fromstring(assembly_string, loc_db, mode)
a = mn_arch.asm(l)
assert(expected_hex in a)
```

### HTML Representation Testing

Architecture tests also verify the HTML representation functionality, which is used for displaying instructions in web interfaces or documentation.

```python
# HTML representation test
l.to_html()
```

Sources: [test/arch/x86/arch.py:254-269](test/arch/x86/arch.py:254-269), [test/arch/arm/arch.py:725-742](test/arch/arm/arch.py:725-742), [test/arch/mips32/arch.py:262-277](test/arch/mips32/arch.py:262-277)

## Performance Testing

Architecture tests include performance evaluation to ensure efficient disassembly and assembly operations, which is crucial for analyzing large binaries.

```mermaid
graph TD
    subgraph "Performance Testing"
        GenTest["Generate Test Data"]
        CreateStream["Create Binary Stream"]
        DisassLoop["Disassemble in Loop"]
        MeasureTime["Measure Performance"]
        Report["Report Instructions per Second"]
        
        GenTest --> CreateStream
        CreateStream --> DisassLoop
        DisassLoop --> MeasureTime
        MeasureTime --> Report
    end
```

The performance testing follows these steps:

1. Collect machine code from all test cases
2. Create a binary stream with this data (duplicated to ensure sufficient size)
3. Disassemble instructions in a loop, tracking the number processed
4. Calculate and report the instructions processed per second

For example:

```python
# Performance test pattern
o = b""
for s, l in reg_tests_arch:
    b = h2i((l))
    o += b

while len(o) < 1000:
    o += o
bs = bin_stream_str(o)
off = 0
instr_num = 0
ts = time.time()
while off < bs.getlen():
    mn = mn_arch.dis(bs, mode, off)
    instr_num += 1
    off += mn.l
print('instr per sec:', instr_num // (time.time() - ts))
```

Some architecture tests also include profiling to identify performance bottlenecks:

```python
import cProfile
cProfile.run(r'mn_arch.dis("\xe1\xa0\xa0\x06", "l")')
```

Sources: [test/arch/x86/arch.py:746-765](test/arch/x86/arch.py:746-765), [test/arch/arm/arch.py:747-787](test/arch/arm/arch.py:747-787), [test/arch/sh4/arch.py:412-432](test/arch/sh4/arch.py:412-432)

## Architecture-Specific Testing Components

Different architectures in Miasm require specific testing considerations due to their unique features and instruction sets.

### X86 Architecture Testing

X86 testing handles multiple modes (16-bit, 32-bit, 64-bit) and complex addressing modes. It includes extensive testing of:

- MMX/SSE instructions
- Different operand sizes
- Address prefixes
- REX prefixes in x86-64
- FPU operations

```mermaid
graph TD
    subgraph "X86 Testing Components"
        X86Test["X86 Architecture Tests"]
        Mode16["16-bit Mode Tests"]
        Mode32["32-bit Mode Tests"]
        Mode64["64-bit Mode Tests"]
        RegTest["Register Tests"]
        MemTest["Memory Operand Tests"]
        ImmTest["Immediate Operand Tests"]
        PrefixTest["Prefix Tests"]
        
        X86Test --> Mode16
        X86Test --> Mode32
        X86Test --> Mode64
        X86Test --> RegTest
        X86Test --> MemTest
        X86Test --> ImmTest
        X86Test --> PrefixTest
    end
```

Sources: [test/arch/x86/arch.py:31-614](test/arch/x86/arch.py:31-614)

### ARM Architecture Testing

ARM testing deals with both ARM and Thumb instruction sets, conditional execution, and different addressing modes:

- ARM mode instructions
- Thumb mode instructions
- Conditional execution
- VFP/NEON instructions
- Specific ARM addressing modes

```mermaid
graph TD
    subgraph "ARM Testing Components"
        ARMTest["ARM Architecture Tests"]
        ARMMode["ARM Mode Tests"]
        ThumbMode["Thumb Mode Tests"]
        CondExec["Conditional Execution Tests"]
        AddrMode["Addressing Mode Tests"]
        Barrel["Barrel Shifter Tests"]
        
        ARMTest --> ARMMode
        ARMTest --> ThumbMode
        ARMTest --> CondExec
        ARMTest --> AddrMode
        ARMTest --> Barrel
    end
```

Sources: [test/arch/arm/arch.py:19-240](test/arch/arm/arch.py:19-240), [test/arch/arm/arch.py:271-722](test/arch/arm/arch.py:271-722)

### MIPS Architecture Testing

MIPS testing focuses on:

- Register-based operations
- Load/store instructions
- Branch delay slots
- Coprocessor instructions

Sources: [test/arch/mips32/arch.py:11-254](test/arch/mips32/arch.py:11-254)

### Other Architectures

Similar testing patterns are applied to other supported architectures like MSP430 and SH4, with test cases specifically designed to cover their unique features.

Sources: [test/arch/msp430/arch.py:19-87](test/arch/msp430/arch.py:19-87), [test/arch/sh4/arch.py:14-390](test/arch/sh4/arch.py:14-390)

## Integration with Miasm Core

Architecture testing is tightly integrated with Miasm's core components to ensure that changes to the core don't break architecture-specific functionality.

```mermaid
graph TD
    subgraph "Miasm Core Integration"
        CoreExpr["Expression System"]
        CoreIR["IR System"]
        CoreSem["Semantic System"]
        
        ArchTest["Architecture Tests"]
        ArchImpl["Architecture Implementation"]
        
        ArchTest -- "Validates" --> ArchImpl
        ArchImpl -- "Uses" --> CoreExpr
        ArchImpl -- "Uses" --> CoreIR
        ArchImpl -- "Uses" --> CoreSem
    end
```

The key components being tested include:

1. **Disassembler** (`mn_arch.dis`): Converts binary to assembly
2. **Assembler** (`mn_arch.asm`): Converts assembly to binary
3. **Location Database** (`LocationDB`): Manages symbolic addresses
4. **Machine Representation** (`mn_arch`): Defines architecture-specific behavior

Sources: [test/arch/x86/arch.py:6-13](test/arch/x86/arch.py:6-13), [test/arch/arm/arch.py:4-10](test/arch/arm/arch.py:4-10), [test/arch/mips32/arch.py:5-9](test/arch/mips32/arch.py:5-9)

## Extending Architecture Tests

To add new test cases or support new architectures, follow these guidelines:

1. Create a test file in the `test/arch/` directory for the new architecture
2. Define test cases as tuples with architecture mode, assembly string, and hex representation
3. Implement test execution following the established pattern
4. Include performance testing to ensure efficiency

New test cases should cover:
- Core instruction set
- Common instruction variants
- Edge cases and special instructions
- Different addressing modes
- Different operand types (registers, memory, immediates)

### Adding New Architecture Support

When adding support for a new architecture, testing should validate:

1. Correct disassembly of all instructions
2. Accurate assembly of instructions back to machine code
3. Proper semantic interpretation
4. Handling of architecture-specific features

## Conclusion

Architecture testing is essential for ensuring Miasm can correctly handle multiple CPU architectures, which is fundamental to its reverse engineering capabilities. Through comprehensive test cases and a consistent testing methodology, Miasm maintains accurate disassembly, assembly, and semantic interpretation across diverse instruction sets.