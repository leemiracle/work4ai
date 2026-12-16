<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 6 Compiler Framework · fetched 2026-11-16 -->

# Compiler Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/vm/interface.cpp](VTIL-Architecture/vm/interface.cpp)
- [VTIL-Architecture/vm/interface.hpp](VTIL-Architecture/vm/interface.hpp)
- [VTIL-Architecture/vm/lambda.hpp](VTIL-Architecture/vm/lambda.hpp)
- [VTIL-Architecture/vm/symbolic.hpp](VTIL-Architecture/vm/symbolic.hpp)
- [VTIL-Compiler/common/apply_all.hpp](VTIL-Compiler/common/apply_all.hpp)
- [VTIL-Compiler/common/auxiliaries.cpp](VTIL-Compiler/common/auxiliaries.cpp)
- [VTIL-Compiler/common/auxiliaries.hpp](VTIL-Compiler/common/auxiliaries.hpp)
- [VTIL-Compiler/common/interface.hpp](VTIL-Compiler/common/interface.hpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp)
- [VTIL-Compiler/optimizer/branch_correction_pass.cpp](VTIL-Compiler/optimizer/branch_correction_pass.cpp)
- [VTIL-Compiler/optimizer/stack_propagation_pass.cpp](VTIL-Compiler/optimizer/stack_propagation_pass.cpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp)
- [VTIL-Compiler/validation/pass_validation.cpp](VTIL-Compiler/validation/pass_validation.cpp)
- [VTIL-Tests/dummy.cpp](VTIL-Tests/dummy.cpp)

</details>



The VTIL Compiler Framework provides a comprehensive optimization and analysis system for VTIL intermediate representation. It implements a pass-based architecture where individual optimization transformations can be composed, orchestrated, and applied to VTIL routines. The framework includes a virtual machine interface for symbolic execution, enabling sophisticated program analysis and automatic instruction sequence simplification.

For detailed information about individual optimization algorithms, see [Optimization Passes](#6.1). For guidance on creating custom passes, see [Pass Interface and Framework](#6.2). For the symbolic execution system used by many passes, see [Virtual Machine Interface](#6.3).

## Architecture Overview

The compiler framework is built around three core abstractions: the pass interface system for organizing transformations, the virtual machine interface for symbolic execution and analysis, and a collection of optimization passes that implement specific transformations.

### Pass-Based Architecture

The framework implements a pass-based compilation model where each optimization is encapsulated in a `pass_interface` that can be applied to basic blocks or entire routines. Passes can be combined using various combinators to create complex optimization pipelines.

```mermaid
graph TD
    subgraph "Pass Interface System"
        PI["pass_interface&lt;execution_order&gt;"]
        CP["combine_pass&lt;T1, T2, ...&gt;"]
        EP["exhaust_pass&lt;T1, T2, ...&gt;"]
        CONDP["conditional_pass&lt;T1, T2, ...&gt;"]
        SP["specialize_pass&lt;local, cross&gt;"]
    end
    
    subgraph "Individual Passes"
        SRP["symbolic_rewrite_pass"]
        BCP["branch_correction_pass"]
        SPP["stack_propagation_pass"]
        DCEP["dead_code_elimination_pass"]
        MPP["mov_propagation_pass"]
    end
    
    subgraph "Collective Passes"
        CLP["collective_local_pass"]
        CCP["collective_cross_pass"]
        CCPP["collective_propagation_pass"]
    end
    
    PI --> CP
    PI --> EP
    PI --> CONDP
    PI --> SP
    
    SRP --> PI
    BCP --> PI
    SPP --> PI
    DCEP --> PI
    MPP --> PI
    
    CP --> CLP
    EP --> CCP
    CONDP --> CCPP
    
    style PI fill:#e1f5fe
    style CLP fill:#f3e5f5
    style SRP fill:#fff3e0
```

*Sources: [VTIL-Compiler/common/interface.hpp:203-226](), [VTIL-Compiler/common/apply_all.hpp:48-141]()*

### Virtual Machine Integration

The compiler framework leverages symbolic virtual machines to perform analysis and optimization. The `vm_interface` provides a foundation for executing VTIL instructions symbolically, while specialized implementations like `symbolic_vm` and `lambda_vm` enable different analysis scenarios.

```mermaid
graph LR
    subgraph "VM Interface Hierarchy"
        VMI["vm_interface"]
        SVM["symbolic_vm"]
        LVM["lambda_vm&lt;vm_base&gt;"]
    end
    
    subgraph "VM Operations"
        RR["read_register()"]
        WR["write_register()"]
        RM["read_memory()"]
        WM["write_memory()"]
        EX["execute()"]
        RUN["run()"]
    end
    
    subgraph "Pass Integration"
        SRW["symbolic_rewrite_pass"]
        TRACER["cached_tracer"]
        AUX["auxiliaries"]
    end
    
    VMI --> SVM
    VMI --> LVM
    SVM --> LVM
    
    VMI --> RR
    VMI --> WR
    VMI --> RM
    VMI --> WM
    VMI --> EX
    VMI --> RUN
    
    SVM --> SRW
    LVM --> SRW
    SVM --> TRACER
    TRACER --> AUX
    
    style VMI fill:#e1f5fe
    style SRW fill:#f3e5f5
```

*Sources: [VTIL-Architecture/vm/interface.hpp:47-74](), [VTIL-Architecture/vm/symbolic.hpp:38-94](), [VTIL-Architecture/vm/lambda.hpp:50-96]()*

## Pass Interface System

The `pass_interface` template class provides the foundation for all optimization passes. It defines a standard interface with `pass()` for single basic block optimization and `xpass()` for whole-routine optimization. The template parameter specifies the execution order strategy.

### Execution Orders

The framework supports multiple execution strategies for applying passes:

| Execution Order | Description | Use Case |
|-----------------|-------------|----------|
| `execution_order::serial` | Sequential block processing | Simple transformations |
| `execution_order::parallel` | Concurrent block processing | Independent optimizations |
| `execution_order::serial_df` | Depth-first traversal | Data flow analysis |
| `execution_order::serial_bf` | Breadth-first traversal | Control flow analysis |

### Pass Combinators

The framework provides several combinators for composing passes:

- `combine_pass<T1, T2, ...>` - Applies passes sequentially
- `exhaust_pass<T1, T2, ...>` - Repeats passes until no changes occur  
- `conditional_pass<T1, T2, ...>` - Applies subsequent passes only if first pass modifies code
- `specialize_pass<local, cross>` - Uses different passes for local vs cross-block analysis

*Sources: [VTIL-Compiler/common/interface.hpp:52-66](), [VTIL-Compiler/common/interface.hpp:230-314]()*

## Virtual Machine Interface

The virtual machine interface enables symbolic execution of VTIL instructions for analysis and optimization. The base `vm_interface` class defines the contract for reading and writing registers and memory symbolically.

### Symbolic VM

The `symbolic_vm` implementation maintains symbolic state using `symbolic::context` for registers and `symbolic::memory` for memory locations. It can execute VTIL instructions symbolically, tracking the effects on program state.

### Lambda VM

The `lambda_vm` template provides a flexible way to intercept and customize VM operations through lambda hooks. This enables passes to inject custom behavior during symbolic execution.

```mermaid
graph TD
    subgraph "VM Interface Contract"
        RR["read_register(register_desc)"]
        WR["write_register(register_desc, expression)"]
        RM["read_memory(pointer, size)"]
        WM["write_memory(pointer, value, size)"]
        EX["execute(instruction)"]
    end
    
    subgraph "Symbolic VM Implementation"
        CTX["symbolic::context register_state"]
        MEM["symbolic::memory memory_state"]
        REF["il_const_iterator reference_iterator"]
    end
    
    subgraph "Lambda VM Hooks"
        HRR["hooks.read_register"]
        HWR["hooks.write_register"]
        HRM["hooks.read_memory"]
        HWM["hooks.write_memory"]
        HEX["hooks.execute"]
    end
    
    RR --> CTX
    WR --> CTX
    RM --> MEM
    WM --> MEM
    
    HRR --> RR
    HWR --> WR
    HRM --> RM
    HWM --> WM
    HEX --> EX
    
    style CTX fill:#e1f5fe
    style HEX fill:#f3e5f5
```

*Sources: [VTIL-Architecture/vm/interface.hpp:47-74](), [VTIL-Architecture/vm/symbolic.hpp:38-94](), [VTIL-Architecture/vm/lambda.hpp:50-96]()*

## Core Optimization Passes

The framework includes numerous optimization passes that implement common compiler transformations:

### Symbolic Rewrite Pass

The `symbolic_rewrite_pass` uses a `lambda_vm<symbolic_vm>` to execute instruction sequences symbolically and replace them with simpler equivalents. It processes basic blocks by running instructions in the symbolic VM until hitting a barrier (branching, volatile operations), then translating the resulting symbolic state back to VTIL instructions.

### Branch Correction Pass  

The `branch_correction_pass` analyzes branch instructions using symbolic tracing to determine actual targets and conditions. It can convert indirect jumps to direct jumps when targets are constant, and convert `jmp` instructions to `js` (conditional jumps) when the symbolic analysis reveals hidden conditions.

### Stack Propagation Pass

The `stack_propagation_pass` replaces stack memory loads with direct register or immediate operands when the stack values can be determined statically. It uses a specialized `lazy_tracer` that bypasses register tracing except for stack pointer and memory base registers.

*Sources: [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp:35-302](), [VTIL-Compiler/optimizer/branch_correction_pass.cpp:38-274](), [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:74-246]()*

## Auxiliary Analysis Functions

The framework provides auxiliary functions in the `vtil::optimizer::aux` namespace for common analysis tasks:

- `is_used()` - Determines if a symbolic variable's value is read by subsequent instructions
- `is_alive()` - Checks if a variable's value is preserved until a target instruction  
- `analyze_branch()` - Extracts symbolic information about branch targets and conditions
- `revive_register()` - Creates temporary registers to preserve values that would otherwise be overwritten

These functions support the optimization passes by providing reusable analysis capabilities.

*Sources: [VTIL-Compiler/common/auxiliaries.hpp:59-87](), [VTIL-Compiler/common/auxiliaries.cpp:36-562]()*

## Collective Pass Orchestration

The framework defines several pre-composed pass combinations for common optimization scenarios:

```mermaid
graph TD
    subgraph "Collective Passes"
        CLP["collective_local_pass"]
        CCP["collective_cross_pass"]
        CPP["collective_propagation_pass"]
        FULL["collective_pass"]
    end
    
    subgraph "Local Pass Components"
        SPP1["stack_pinning_pass"]
        IRSP1["istack_ref_substitution_pass"]
        SPP2["stack_propagation_pass"]
        SRP1["symbolic_rewrite_pass&lt;true&gt;"]
    end
    
    subgraph "Cross Pass Components"
        SPP3["stack_pinning_pass"]
        IRSP2["istack_ref_substitution_pass"]
        BEP["bblock_extension_pass"]
        DCEP["dead_code_elimination_pass"]
        BCP["branch_correction_pass"]
    end
    
    CLP --> SPP1
    CLP --> IRSP1
    CLP --> SPP2
    CLP --> SRP1
    
    CCP --> SPP3
    CCP --> IRSP2
    CCP --> BEP
    CCP --> DCEP
    CCP --> BCP
    
    FULL --> CLP
    FULL --> CCP
    FULL --> CPP
    
    style CLP fill:#e1f5fe
    style CCP fill:#f3e5f5
    style FULL fill:#fff3e0
```

The `apply_all` constant provides a convenient entry point for applying the complete optimization pipeline to a routine.

*Sources: [VTIL-Compiler/common/apply_all.hpp:117-141]()*

---

