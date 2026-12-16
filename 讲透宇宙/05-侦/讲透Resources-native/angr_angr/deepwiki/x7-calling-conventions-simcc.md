<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Calling Conventions (SimCC) · fetched 2026-11-16 -->

# Calling Conventions (SimCC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/calling_convention/calling_convention.py](angr/analyses/calling_convention/calling_convention.py)
- [angr/analyses/calling_convention/fact_collector.py](angr/analyses/calling_convention/fact_collector.py)
- [angr/analyses/calling_convention/utils.py](angr/analyses/calling_convention/utils.py)
- [angr/analyses/complete_calling_conventions.py](angr/analyses/complete_calling_conventions.py)
- [angr/analyses/decompiler/optimization_passes/ret_addr_save_simplifier.py](angr/analyses/decompiler/optimization_passes/ret_addr_save_simplifier.py)
- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/mcp/__init__.py](angr/mcp/__init__.py)
- [angr/mcp/__main__.py](angr/mcp/__main__.py)
- [angr/mcp/errors.py](angr/mcp/errors.py)
- [angr/mcp/serializers.py](angr/mcp/serializers.py)
- [angr/mcp/server.py](angr/mcp/server.py)
- [angr/mcp/session.py](angr/mcp/session.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/mp.py](angr/utils/mp.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/analyses/decompiler/test_x86_callee_cleanup.py](tests/analyses/decompiler/test_x86_callee_cleanup.py)
- [tests/analyses/test_calling_convention_analysis.py](tests/analyses/test_calling_convention_analysis.py)
- [tests/analyses/test_fact_collector.py](tests/analyses/test_fact_collector.py)
- [tests/knowledge_plugins/functions/test_function_manager_lmdb.py](tests/knowledge_plugins/functions/test_function_manager_lmdb.py)
- [tests/mcp/__init__.py](tests/mcp/__init__.py)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_cli.py](tests/mcp/test_cli.py)
- [tests/mcp/test_serializers.py](tests/mcp/test_serializers.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)
- [tests/mcp/test_session.py](tests/mcp/test_session.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_types.py](tests/types/test_types.py)
- [tests/utils/test_mp_stdio.py](tests/utils/test_mp_stdio.py)

</details>



## Purpose and Scope

This page documents angr's calling convention system, which models how function arguments and return values are passed between functions on different architectures. Calling conventions specify which registers and stack locations are used for parameters, return values, and preserved state during function calls.

The `SimCC` (Simulated Calling Convention) system provides an abstract interface for extracting arguments from program states and setting up function call sites. It works closely with the type system ([4.3.1](4.3.1)) to determine how different data types are laid out in registers and memory.

For information about library function modeling that uses calling conventions, see [SimProcedures](4.3.3).

## Architecture Overview

The calling convention system consists of three main components:

1.  **SimCC classes** - Platform-specific calling convention implementations.
2.  **SimFunctionArgument classes** - Abstract storage locations for arguments.
3.  **ArgSession** - State machine for laying out arguments into storage locations.

### Calling Convention Component Model

The following diagram maps the logical components of the calling convention system to the specific classes and methods implemented in `angr/calling_conventions.py`.

```mermaid
graph TB
    subgraph "SimCC_Base_Architecture" [angr/calling_conventions.py]
        SimCC["SimCC (Base Class)"]
        Properties["Properties:<br/>ARG_REGS, FP_ARG_REGS<br/>RETURN_VAL, RETURN_ADDR<br/>STACKARG_SP_DIFF"]
        Methods["Methods:<br/>arg_session()<br/>next_arg()<br/>return_val()<br/>setup_callsite()"]
    end
    
    subgraph "Platform_Implementations" [angr/calling_conventions.py]
        SysVAMD64["SimCCSystemVAMD64<br/>(x64 Linux/BSD)"]
        MicrosoftAMD64["SimCCMicrosoftAMD64<br/>(x64 Windows)"]
        RISCV64["SimCCRISCV64<br/>(RISC-V 64-bit)"]
        x86Cdecl["SimCCCdecl<br/>(x86 32-bit)"]
        ARM["SimCCARM<br/>(ARM variants)"]
        Custom["SimCCUsercall<br/>(Custom conventions)"]
    end
    
    subgraph "Argument_Layout_Engine" [angr/calling_conventions.py]
        ArgSession["ArgSession (State Machine)"]
        IntIter["int_iter<br/>(Integer arg positions)"]
        FPIter["fp_iter<br/>(FP arg positions)"]
        MemIter["both_iter<br/>(Memory arg positions)"]
    end
    
    subgraph "Storage_Representation" [angr/calling_conventions.py]
        SimFuncArg["SimFunctionArgument"]
        SimRegArg["SimRegArg"]
        SimStackArg["SimStackArg"]
        SimComboArg["SimComboArg"]
        SimStructArg["SimStructArg"]
        SimRefArg["SimReferenceArgument"]
    end
    
    SimCC --> Properties
    SimCC --> Methods
    SimCC --> SysVAMD64
    SimCC --> MicrosoftAMD64
    SimCC --> RISCV64
    SimCC --> x86Cdecl
    SimCC --> ARM
    SimCC --> Custom
    
    Methods --> ArgSession
    ArgSession --> IntIter
    ArgSession --> FPIter
    ArgSession --> MemIter
    
    IntIter --> SimFuncArg
    FPIter --> SimFuncArg
    MemIter --> SimFuncArg
    
    SimFuncArg --> SimRegArg
    SimFuncArg --> SimStackArg
    SimFuncArg --> SimComboArg
    SimFuncArg --> SimStructArg
    SimFuncArg --> SimRefArg
```

**Sources:** [angr/calling_conventions.py:617-826](), [angr/calling_conventions.py:251-566](), [angr/calling_conventions.py:568-615]()

## SimCC Base Class

The `SimCC` class ([angr/calling_conventions.py:617-826]()) provides the abstract interface that all platform-specific calling conventions implement. A calling convention instance operates on a specific architecture and describes where arguments and return values are stored.

### Key Class Attributes

Each `SimCC` subclass defines these class-level attributes to specify the calling convention:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `ARG_REGS` | `list[str]` | Register names for integer/pointer arguments, in order. |
| `FP_ARG_REGS` | `list[str]` | Register names for floating-point arguments, in order. |
| `STACKARG_SP_BUFF` | `int` | Bytes between stack pointer and stack arguments. |
| `STACKARG_SP_DIFF` | `int` | Bytes reserved for return address on stack. |
| `CALLER_SAVED_REGS` | `list[str]` | Registers not preserved across calls. |
| `RETURN_ADDR` | `SimFunctionArgument` | Where return address is stored. |
| `RETURN_VAL` | `SimFunctionArgument` | Where return value is stored. |
| `OVERFLOW_RETURN_VAL` | `SimFunctionArgument` | Second location for large return values. |
| `FP_RETURN_VAL` | `SimFunctionArgument` | Where FP return values are stored. |
| `CALLEE_CLEANUP` | `bool` | Whether callee deallocates stack arguments. |
| `STACK_ALIGNMENT` | `int` | Required stack alignment before call. |

**Sources:** [angr/calling_conventions.py:637-664]()

### Core Methods

The following diagram illustrates the data flow when interacting with a `SimCC` instance to analyze or prepare function calls.

```mermaid
graph LR
    subgraph "Argument_Layout_Logic"
        arg_session["arg_session(ret_ty)<br/>Create ArgSession"]
        next_arg["next_arg(session, arg_type)<br/>Allocate location"]
        arg_locs["arg_locs(prototype)<br/>Map all arguments"]
    end
    
    subgraph "State_Modification"
        get_args["get_args(state, prototype)<br/>Read from registers/memory"]
        setup_callsite["setup_callsite(state, ret_addr, args)<br/>Initialize call frame"]
        set_return_val["set_return_val(state, val, ty)<br/>Write result"]
    end
    
    subgraph "ABI_Rules"
        return_val["return_val(ty)<br/>Determine return loc"]
        is_fp_arg["is_fp_arg(arg)<br/>Check floating-point"]
        return_in_implicit_outparam["return_in_implicit_outparam(ty)<br/>Check pass-by-pointer"]
    end
    
    arg_session --> next_arg
    next_arg --> arg_locs
    arg_locs --> get_args
    setup_callsite --> next_arg
    return_val --> set_return_val
```

**Sources:** [angr/calling_conventions.py:718-951]()

## Platform-Specific Implementations

angr includes calling convention implementations for multiple architectures. Each subclass specializes the base `SimCC` class with platform-specific register assignments and rules.

### System V AMD64 (Linux/BSD x86-64)

`SimCCSystemVAMD64` ([angr/calling_conventions.py:1046-1402]()) implements the System V ABI:

*   **Integer arguments:** `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`, then stack.
*   **FP arguments:** `xmm0` through `xmm7`, then stack.
*   **Return value:** `rax` (with `rdx` for 128-bit returns).
*   **Special handling:** Aggregates are flattened and distributed across registers according to classification rules in the `_flatten()` method.

**Sources:** [angr/calling_conventions.py:1046-1402]()

### Microsoft AMD64 (Windows x64)

`SimCCMicrosoftAMD64` ([angr/calling_conventions.py:1405-1593]()) implements the Windows x64 calling convention:

*   **Integer arguments:** `rcx`, `rdx`, `r8`, `r9`, then stack.
*   **FP arguments:** `xmm0` through `xmm3`, then stack.
*   **Shadow space:** First 4 arguments have shadow space on stack.
*   **Struct handling:** Structs larger than 8 bytes or of non-power-of-2 size are passed by implicit reference via `SimReferenceArgument`.

**Sources:** [angr/calling_conventions.py:1405-1593]()

### RISC-V 64

`SimCCRISCV64` ([angr/calling_conventions.py:2070-2423]()) implements the RISC-V calling convention:

*   **Integer arguments:** `a0` through `a7`, then stack.
*   **FP arguments:** `fa0` through `fa7`, then stack.
*   **Return value:** `a0` and `a1` for integers, `fa0` for floats.
*   **Struct flattening:** Small structs are flattened and distributed across integer and FP registers.

**Sources:** [angr/calling_conventions.py:2070-2423]()

## Argument Storage Locations (SimFunctionArgument)

The `SimFunctionArgument` class hierarchy ([angr/calling_conventions.py:251-566]()) represents abstract storage locations. These classes handle reading and writing argument values to/from execution states.

*   **SimRegArg** ([angr/calling_conventions.py:303-363]()): Represents an argument stored in a register. Properties include `reg_name`, `size`, and `reg_offset`.
*   **SimStackArg** ([angr/calling_conventions.py:365-410]()): Represents an argument stored on the stack relative to the stack pointer.
*   **SimComboArg** ([angr/calling_conventions.py:412-443]()): Represents an argument spanning multiple locations (e.g., a 128-bit value in two 64-bit registers).
*   **SimStructArg** ([angr/calling_conventions.py:445-522]()): Represents a struct argument where fields are mapped to specific locations based on the `SimStruct` layout.
*   **SimReferenceArgument** ([angr/calling_conventions.py:542-566]()): Represents an argument passed by reference (via a pointer). It contains a `ptr_loc` and a `main_loc`.

**Sources:** [angr/calling_conventions.py:251-566]()

## Calling Convention Analysis

angr can automatically recover calling conventions for functions in a binary using static analysis.

### CallingConventionAnalysis

`CallingConventionAnalysis` ([angr/analyses/calling_convention/calling_convention.py:85-171]()) is the primary analysis for guessing a function's prototype and convention. It combines information from:
1.  **Call sites**: Analyzing how a function is called by other functions.
2.  **Function body**: Analyzing which registers and stack slots are read before being written (indicating parameters).

The analysis can be configured with parameters such as `analyze_callsites` to enable call site analysis, `input_args` and `retval_size` for providing initial hints, and `collect_facts` to control the fact collection process.
`CallingConventionAnalysis` also handles special cases like C++ `this` pointers for member functions, identified by `SimTypeCppFunction` ([angr/sim_type.py:2290-2300]()).

**Sources:** [angr/analyses/calling_convention/calling_convention.py:85-171](), [angr/sim_type.py:2290-2300]()

### CompleteCallingConventionsAnalysis

`CompleteCallingConventionsAnalysis` ([angr/analyses/complete_calling_conventions.py:49-131]()) performs full-binary analysis. It can operate in several modes:
*   `FAST`: Uses `FactCollector` to collect basic register/stack usage.
*   `FASTISH`: Includes additional introspection for pointer arguments.
*   `VARIABLES`: Uses the `VariableManager` and variable recovery results for higher precision.

This analysis can be run with multiprocessing workers (`workers` parameter) for improved performance across many functions. It also supports prioritizing certain functions (`prioritize_func_addrs`) and skipping functions that already have signatures or exceed certain size limits (`max_function_blocks`, `max_function_size`).

**Sources:** [angr/analyses/complete_calling_conventions.py:35-48](), [angr/analyses/calling_convention/calling_convention.py:85-171](), [angr/analyses/complete_calling_conventions.py:49-131]()

### Fact Collection

The `FactCollector` ([angr/analyses/calling_convention/fact_collector.py:41-128]()) uses a lightweight VEX engine (`SimEngineFactCollectorVEX`) to track register and stack accesses without full symbolic execution. It identifies:
*   Registers read before being written.
*   Stack offsets read before being written.
*   Callee-saved registers (registers saved to the stack and restored).
*   Pointer argument dereferences, which helps in identifying arguments that are pointers to structures or arrays.

The `SimEngineFactCollectorVEX` ([angr/analyses/calling_convention/fact_collector.py:149-192]()) is a specialized `SimEngineNostmtVEX` that tracks `tmps`, `simple_stack`, `simple_regs`, `callee_stored_regs`, `reg_reads`, `reg_writes`, `stack_reads`, `stack_writes`, and `pointer_arg_derefs` within a `FactCollectorState` ([angr/analyses/calling_convention/fact_collector.py:59-144]()). This allows it to efficiently gather information about how a function uses its inputs and outputs.

**Sources:** [angr/analyses/calling_convention/fact_collector.py:41-128](), [angr/analyses/calling_convention/fact_collector.py:149-192](), [angr/analyses/calling_convention/fact_collector.py:59-144]()

## Helper Utilities

### refine_locs_with_struct_type

`refine_locs_with_struct_type()` ([angr/calling_conventions.py:130-198]()) refines a list of generic word-sized locations into a structured `SimStructArg` or `SimArrayArg` based on a specific `SimType`. This is crucial for correctly modeling how aggregate types (structs, arrays) are passed, especially when they are broken down into smaller register or stack components. It handles `SimTypeReg`, `SimTypeNum`, `SimTypeFloat`, `SimTypeFixedSizeArray`, and `SimStruct` types.

**Sources:** [angr/calling_conventions.py:130-198]()

### is_sane_register_variable

`is_sane_register_variable()` ([angr/analyses/calling_convention/utils.py:12-63]()) provides architecture-specific filters to distinguish actual argument registers from internal VEX registers (like `cc_dep`). This utility helps prevent false positives during argument identification by filtering out registers that are not typically used for passing arguments according to the ABI. It includes specific checks for AARCH64, AMD64, ARM, MIPS, PPC32, X86, and RISCV64 architectures.

**Sources:** [angr/analyses/calling_convention/utils.py:12-63]()

### merge_overlapping_register_spans

`merge_overlapping_register_spans()` ([angr/analyses/calling_convention/utils.py:73-109]()) merges register reads that belong to the same base register into a single span. This is important for accurately representing arguments that might be accessed in parts (e.g., a 32-bit argument accessed as two 16-bit halves) but should be considered a single logical argument. It handles cases where a named register covers the reads or keeps the widest read if no such register exists, while leaving floating-point and vector registers untouched.

**Sources:** [angr/analyses/calling_convention/utils.py:73-109]()

---

