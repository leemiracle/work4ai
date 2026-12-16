<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 1 Overview · fetched 2026-11-16 -->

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

