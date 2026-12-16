<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 4 Symbolic Execution System · fetched 2026-11-16 -->

# Symbolic Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/symex/pointer.cpp](VTIL-Architecture/symex/pointer.cpp)
- [VTIL-Architecture/symex/pointer.hpp](VTIL-Architecture/symex/pointer.hpp)
- [VTIL-Architecture/symex/variable.cpp](VTIL-Architecture/symex/variable.cpp)
- [VTIL-Architecture/symex/variable.hpp](VTIL-Architecture/symex/variable.hpp)
- [VTIL-Architecture/trace/cached_tracer.cpp](VTIL-Architecture/trace/cached_tracer.cpp)
- [VTIL-Architecture/trace/cached_tracer.hpp](VTIL-Architecture/trace/cached_tracer.hpp)
- [VTIL-Architecture/trace/tracer.cpp](VTIL-Architecture/trace/tracer.cpp)
- [VTIL-Architecture/trace/tracer.hpp](VTIL-Architecture/trace/tracer.hpp)
- [VTIL-Compiler/optimizer/mov_propagation_pass.cpp](VTIL-Compiler/optimizer/mov_propagation_pass.cpp)
- [VTIL-SymEx/expressions/expression.cpp](VTIL-SymEx/expressions/expression.cpp)
- [VTIL-SymEx/expressions/expression.hpp](VTIL-SymEx/expressions/expression.hpp)

</details>



The Symbolic Execution System is VTIL-Core's foundation for program analysis and optimization. It provides symbolic representations of program state, including registers, memory locations, and arithmetic expressions, along with mechanisms to trace their values across instruction sequences and basic blocks.

This system enables sophisticated analysis capabilities such as constant propagation, dead code elimination, and variable dependency tracking. For information about how symbolic expressions are simplified and optimized, see [Expression Simplification](#5). For details about how symbolic execution integrates with compiler optimization passes, see [Compiler Framework](#6).

## Core Architecture

The symbolic execution system consists of four primary components that work together to model program behavior symbolically:

```mermaid
graph TB
    subgraph "Symbolic Execution Core"
        EXP["expression<br/>• Constants & Variables<br/>• Mathematical Operations<br/>• Expression Trees"]
        VAR["variable<br/>• Register Variables<br/>• Memory Variables<br/>• Program Point Binding"]
        PTR["pointer<br/>• Memory Addresses<br/>• Overlap Detection<br/>• Restricted Bases"]
        TRACE["tracer/cached_tracer<br/>• Forward/Backward Tracing<br/>• Cross-block Analysis<br/>• Variable Dependencies"]
    end
    
    subgraph "Integration Layer"
        ARCH["VTIL Architecture<br/>• instruction<br/>• basic_block<br/>• register_desc"]
        SIMPL["Expression Simplifier<br/>• Directive System<br/>• Pattern Matching"]
        OPT["Optimization Passes<br/>• mov_propagation_pass<br/>• dead_code_elimination"]
    end
    
    VAR --> EXP
    PTR --> VAR
    VAR --> TRACE
    EXP --> TRACE
    
    ARCH --> VAR
    ARCH --> TRACE
    EXP --> SIMPL
    TRACE --> OPT
    SIMPL --> OPT

    style EXP fill:#e1f5fe
    style TRACE fill:#f3e5f5
```

Sources: [VTIL-SymEx/expressions/expression.hpp:47-517](), [VTIL-Architecture/symex/variable.hpp:42-242](), [VTIL-Architecture/symex/pointer.hpp:37-105](), [VTIL-Architecture/trace/tracer.hpp:39-78]()

## Expression System

The `expression` class represents symbolic mathematical expressions as trees, supporting constants, variables, and operations. Expressions maintain partial knowledge about their values through bit vectors and provide evaluation capabilities.

### Expression Structure

```mermaid
graph TD
    subgraph "Expression Types"
        CONST["Constant Expression<br/>value: bit_vector<br/>size: bitcnt_t"]
        VAR_EXP["Variable Expression<br/>uid: unique_identifier<br/>size: bitcnt_t"]
        OP_EXP["Operation Expression<br/>op: operator_id<br/>lhs: expression_reference<br/>rhs: expression_reference"]
    end
    
    subgraph "Expression Properties"
        HASH["hash_value<br/>• Cached hash for performance<br/>• Used by simplifier cache"]
        SIG["expression_signature<br/>• Pattern matching<br/>• Optimization hints"]
        COMPLEX["complexity<br/>• Inverse reward function<br/>• Guides simplification"]
        DEPTH["depth<br/>• Tree depth counter<br/>• Performance optimization"]
    end
    
    subgraph "Expression Operations"
        UPDATE["update()<br/>• Recalculate properties<br/>• Propagate changes"]
        SIMPLIFY["simplify()<br/>• Invoke simplifier<br/>• Pattern matching"]
        RESIZE["resize()<br/>• Bit width conversion<br/>• Sign extension"]
        EQUALS["equals()/is_identical()<br/>• Equivalence checking<br/>• Identity comparison"]
    end
    
    VAR_EXP --> HASH
    CONST --> HASH
    OP_EXP --> HASH
    OP_EXP --> SIG
    OP_EXP --> COMPLEX
    OP_EXP --> DEPTH
    
    HASH --> UPDATE
    SIG --> SIMPLIFY
    COMPLEX --> SIMPLIFY
```

Sources: [VTIL-SymEx/expressions/expression.hpp:180-517](), [VTIL-SymEx/expressions/expression.cpp:34-1043]()

### Expression Reference System

The `expression_reference` class provides efficient reference-counted access to expressions with copy-on-write semantics, enabling transformation operations without unnecessary copying.

| Method | Purpose |
|--------|---------|
| `simplify()` | Apply simplification rules |
| `resize()` | Change bit width with sign handling |
| `transform()` | Apply transformations to expression tree |
| `make_lazy()` | Defer simplification for performance |

Sources: [VTIL-SymEx/expressions/expression.hpp:78-176](), [VTIL-SymEx/expressions/expression.cpp:974-1008]()

## Variable System

The `variable` class represents program variables at specific execution points, supporting both register and memory variables with precise access tracking capabilities.

### Variable Types and Binding

```mermaid
graph LR
    subgraph "Variable Binding"
        ITER["il_const_iterator<br/>• Program point<br/>• Basic block position<br/>• Instruction index"]
        VAR["variable<br/>• Descriptor<br/>• Access tracking<br/>• SSA properties"]
    end
    
    subgraph "Variable Types"
        REG["Register Variable<br/>register_desc<br/>• Physical/Virtual<br/>• Bit offset/count<br/>• Flags"]
        MEM["Memory Variable<br/>memory_t<br/>• pointer base<br/>• bit_count<br/>• Address expression"]
    end
    
    subgraph "Access Analysis"
        READ["read_by()<br/>• Instruction reads<br/>• Access details<br/>• Cross-block analysis"]
        WRITE["written_by()<br/>• Instruction writes<br/>• Partial writes<br/>• Access patterns"]
        ACCESS["accessed_by()<br/>• Combined access<br/>• Unknown detection<br/>• Call analysis"]
    end
    
    ITER --> VAR
    VAR --> REG
    VAR --> MEM
    
    VAR --> READ
    VAR --> WRITE
    VAR --> ACCESS
    
    style VAR fill:#e1f5fe
    style ACCESS fill:#f3e5f5
```

Sources: [VTIL-Architecture/symex/variable.hpp:118-242](), [VTIL-Architecture/symex/variable.cpp:32-698]()

### Access Details Structure

The `access_details` structure provides precise information about how instructions interact with variables:

| Field | Description |
|-------|-------------|
| `bit_offset` | Relative offset within variable (bits) |
| `bit_count` | Number of bits accessed |
| `read` | Whether instruction reads the variable |
| `write` | Whether instruction writes the variable |
| `unknown` | Whether access pattern is unknown |

Sources: [VTIL-Architecture/symex/variable.hpp:54-114]()

## Pointer System

The `pointer` class represents symbolic memory addresses with overlap detection and restricted base tracking for security-sensitive pointer analysis.

### Pointer Analysis Features

```mermaid
graph TB
    subgraph "Pointer Construction"
        BASE_EXP["Base Expression<br/>• Symbolic address<br/>• Mathematical operations<br/>• Variable references"]
        PTR["pointer<br/>• base: expression_reference<br/>• flags: register flags<br/>• xvalues: estimation"]
    end
    
    subgraph "Pointer Operations"
        OFFSET["Pointer Arithmetic<br/>operator+(intptr_t)<br/>operator-(intptr_t)<br/>Distance calculation"]
        OVERLAP["Overlap Analysis<br/>can_overlap()<br/>can_overlap_s()<br/>Security checks"]
        RESTRICT["Restricted Bases<br/>REG_SP, REG_IMGBASE<br/>User-expandable<br/>Security domains"]
    end
    
    BASE_EXP --> PTR
    PTR --> OFFSET
    PTR --> OVERLAP
    PTR --> RESTRICT
    
    style PTR fill:#e1f5fe
    style OVERLAP fill:#f3e5f5
```

Sources: [VTIL-Architecture/symex/pointer.hpp:37-105](), [VTIL-Architecture/symex/pointer.cpp:34-155]()

## Tracing System

The tracing system provides forward and backward symbolic execution capabilities, enabling analysis of variable values across instruction sequences and basic block boundaries.

### Tracer Architecture

```mermaid
graph TD
    subgraph "Base Tracer"
        TRACER["tracer<br/>• Basic implementation<br/>• Virtual interface<br/>• Lambda VM integration"]
        TRACE_VAR["trace(variable)<br/>• Single block tracing<br/>• Instruction simulation<br/>• Value propagation"]
        RTRACE_VAR["rtrace(variable)<br/>• Cross-block tracing<br/>• Path enumeration<br/>• Loop detection"]
    end
    
    subgraph "Cached Tracer"
        CACHE["cached_tracer<br/>• LRU caching<br/>• Thread-safe access<br/>• Performance optimization"]
        CACHE_MAP["cache: unordered_map<br/>• variable -> expression<br/>• Shared mutex<br/>• Cache invalidation"]
    end
    
    subgraph "Tracing Operations"
        EXP_TRACE["trace_exp()/rtrace_exp()<br/>• Expression tracing<br/>• Variable transformation<br/>• Batch processing"]
        PACK_TRACE["trace_p()/rtrace_p()<br/>• Packed tracing<br/>• Register optimization<br/>• Size reduction"]
    end
    
    TRACER --> TRACE_VAR
    TRACER --> RTRACE_VAR
    TRACER --> CACHE
    CACHE --> CACHE_MAP
    
    TRACE_VAR --> EXP_TRACE
    RTRACE_VAR --> EXP_TRACE
    EXP_TRACE --> PACK_TRACE
    
    style TRACER fill:#e1f5fe
    style CACHE fill:#f3e5f5
```

Sources: [VTIL-Architecture/trace/tracer.hpp:39-78](), [VTIL-Architecture/trace/tracer.cpp:33-563](), [VTIL-Architecture/trace/cached_tracer.hpp:37-88]()

### Tracing Process Flow

The tracing system follows a systematic approach to resolve variable values:

1. **Single Block Tracing** (`trace`): Analyzes variable definitions within a basic block by simulating instruction execution using a lambda virtual machine
2. **Cross-Block Tracing** (`rtrace`): Extends analysis across multiple blocks using path enumeration with loop detection and convergence analysis
3. **Partial Resolution**: Handles partial writes by combining multiple variable accesses to reconstruct complete values
4. **Expression Tracing**: Transforms entire expression trees by recursively tracing embedded variables

Sources: [VTIL-Architecture/trace/tracer.cpp:441-563]()

## Integration with Analysis

The symbolic execution system integrates deeply with VTIL's optimization framework, providing the foundation for various analysis passes.

### Usage in Optimization Passes

```mermaid
graph LR
    subgraph "Move Propagation Example"
        MOV_TRACER["mov_tracer<br/>• Extends cached_tracer<br/>• Restricts symbolic ops<br/>• Bypass mechanism"]
        MOV_PASS["mov_propagation_pass<br/>• Constant propagation<br/>• Register forwarding<br/>• Dead move elimination"]
    end
    
    subgraph "Analysis Operations"
        ALIVE["aux::is_alive()<br/>• Variable liveness<br/>• Usage analysis<br/>• Dead code detection"]
        ACCESS_CHECK["variable access methods<br/>• read_by/written_by<br/>• Instruction analysis<br/>• Memory disambiguation"]
    end
    
    MOV_TRACER --> MOV_PASS
    MOV_PASS --> ALIVE
    MOV_PASS --> ACCESS_CHECK
    
    style MOV_TRACER fill:#e1f5fe
    style ALIVE fill:#f3e5f5
```

Sources: [VTIL-Compiler/optimizer/mov_propagation_pass.cpp:34-195]()

### Memory and Register Analysis

The symbolic execution system provides comprehensive support for analyzing both register and memory operations:

| Analysis Type | Capabilities |
|---------------|-------------|
| **Register Analysis** | Bit-level precision, partial register tracking, calling convention support |
| **Memory Analysis** | Pointer aliasing, overlap detection, stack analysis, heap disambiguation |
| **Cross-Block Analysis** | Path-sensitive analysis, loop handling, convergence detection |
| **Access Patterns** | Read/write tracking, unknown access detection, external call modeling |

Sources: [VTIL-Architecture/symex/variable.cpp:181-413]()

---

