<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [include/anvill/Passes/BranchRecovery.h](include/anvill/Passes/BranchRecovery.h)
- [include/anvill/Passes/RemoveUnusedBranchHints.h](include/anvill/Passes/RemoveUnusedBranchHints.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [lib/Passes/TransformRemillJumpIntrinsics.cpp](lib/Passes/TransformRemillJumpIntrinsics.cpp)

</details>



This page covers advanced implementation details and specialized features of Anvill for users who need a deep understanding of its internals. Topics include the type encoding scheme used for specification serialization, custom LLVM transformation passes, and stack frame recovery techniques.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#4). For details on the Python frontend's type system, see [Type System](#5.1). For details on the C++ backend lifting system, see [Lifting System](#6.2).

## Overview

Anvill implements several sophisticated subsystems that enable accurate binary-to-LLVM lifting and optimization:

- **Type Encoding Scheme**: A compact ASCII format for representing recursive types in JSON specifications
- **Custom LLVM Passes**: Specialized transformations for lifted code that standard LLVM passes cannot handle
- **Stack Frame Recovery**: Techniques for reconstructing high-level stack frame structure from low-level memory operations

These advanced features distinguish Anvill from simpler lifting tools and enable it to produce more readable, analyzable LLVM IR.

## Type Encoding System

Anvill uses a custom ASCII-based encoding to represent types as strings in JSON specifications. This encoding supports recursive type definitions (e.g., linked lists, trees) while remaining compact and human-readable.

### Encoding Format

The type encoding uses single-character codes for fundamental types, with special syntax for composite types:

| Category | Syntax | Example | Meaning |
|----------|--------|---------|---------|
| Fundamental | Single character | `i` | `int32_t` |
| Pointer | `*` | `*i` | Pointer to `int32_t` |
| Vector | `<type x count>` | `<Bx8>` | Vector of 8 `uint8_t` |
| Array | `[type x count]` | `[ix4]` | Array of 4 `int32_t` |
| Structure | `{types...}` | `{ii}` | Struct with two integers |
| Function | `(params...return)` | `(iii)` | Function taking int, returning int |
| Identified | `=N{...}` and `%N` | `=0{*%0i}` | Recursive structure (linked list) |

### Identified Structures for Recursion

The encoding supports recursive types through identified structures using `=N` for definition and `%N` for reference:

```
=0{*%0i}
```

This represents a linked list node: a structure identified as `0` containing a pointer to itself (`*%0`) and an integer (`i`).

```mermaid
graph LR
    subgraph "Python Layer"
        Type[Type Classes<br/>IntegerType<br/>PointerType<br/>StructureType]
        Serialize["serialize() method"]
    end
    
    subgraph "Serialization Boundary"
        TypeString["Type String Encoding<br/>'i', '*i', '=0{*%0i}'"]
    end
    
    subgraph "C++ Layer"
        Parser["Type Parser<br/>anvill/Type.h"]
        LLVMType["llvm::Type*<br/>llvm::FunctionType*"]
    end
    
    Type --> Serialize
    Serialize --> TypeString
    TypeString --> Parser
    Parser --> LLVMType
    
    style TypeString fill:#f9f9f9
```

**Sources:** [docs/TypeEncoding.md:1-138]()

For complete details on the type encoding format including endianness, fundamental types, and complex examples, see [Type Encoding Scheme](#7.1).

## Custom LLVM Transformation Passes

Anvill implements numerous custom LLVM passes to transform lifted code into more readable and analyzable form. These passes address patterns specific to binary lifting that standard LLVM optimizations cannot handle.

### Pass Categories

The custom passes fall into several categories:

**Control Flow Recovery**
- `TransformRemillJumpIntrinsics`: Converts `__remill_jump` intrinsics to `__remill_function_return` when the target is a return address
- `BranchRecovery`: Recovers high-level branch conditions from flag computations
- `RemoveRemillFunctionReturns`: Simplifies function return sequences
- `LowerSwitchIntrinsics`: Converts switch table intrinsics to LLVM switch instructions

**Memory and Address Operations**
- `ConvertAddressesToEntityUses`: Replaces constant addresses with direct references to functions/variables
- `LowerRemillMemoryAccessIntrinsics`: Simplifies memory access intrinsics
- `ConvertMasksToCasts`: Converts truncating masks to explicit casts

**Stack Frame Recovery**
- `SplitStackFrameAtReturnAddress`: Splits stack allocations at return address boundaries
- `RecoverBasicStackFrame`: Reconstructs local variables and parameters from stack operations
- `RemoveStackPointerCExprs`: Simplifies stack pointer calculations

**Cleanup and Simplification**
- `RemoveUnusedBranchHints`: Removes unused branch hint intrinsics
- `LowerRemillUndefinedIntrinsics`: Converts undefined value intrinsics to LLVM `undef`
- `RemoveErrorIntrinsics`: Removes error handling intrinsics
- `SpreadPCMetadata`: Propagates program counter metadata for debugging

### Pass Orchestration

The optimization pipeline in `OptimizeModule` applies passes in three phases:

```mermaid
graph TB
    subgraph "Phase 1: Preparation"
        MAT["materializeAll<br/>Remove lazy loaded code"]
        CLEANUP["Remove llvm.used<br/>Remove llvm.compiler.used"]
        ESCAPE["Remove __anvill_memory_escape"]
    end
    
    subgraph "Phase 2: Main Optimization"
        GLOBAL["GlobalOptPass<br/>GlobalDCEPass"]
        STD["Standard Passes<br/>DCEPass, SCCPPass<br/>SROAPass, EarlyCSEPass<br/>BDCEPass, SimplifyCFGPass"]
        CUSTOM1["Custom Anvill Passes<br/>RemoveUnusedFPClassification<br/>RemoveDelaySlotIntrinsics<br/>LowerRemillMemoryAccessIntrinsics"]
        STACK["Stack Frame Recovery<br/>RemoveStackPointerCExprs<br/>RecoverBasicStackFrame<br/>SplitStackFrameAtReturnAddress"]
        XREF["Cross-Reference Resolution<br/>ConvertAddressesToEntityUses<br/>BranchRecovery"]
        SWITCH["LowerSwitchIntrinsics"]
    end
    
    subgraph "Phase 3: Finalization"
        JUMPS["TransformRemillJumpIntrinsics"]
        RETURNS["RemoveRemillFunctionReturns"]
        UNDEF["LowerRemillUndefinedIntrinsics"]
        HINTS["RemoveFailedBranchHints"]
        GVN["NewGVNPass"]
        METADATA["SpreadPCMetadata"]
    end
    
    MAT --> CLEANUP
    CLEANUP --> ESCAPE
    ESCAPE --> GLOBAL
    GLOBAL --> STD
    STD --> CUSTOM1
    CUSTOM1 --> STACK
    STACK --> XREF
    XREF --> SWITCH
    SWITCH --> JUMPS
    JUMPS --> RETURNS
    RETURNS --> UNDEF
    UNDEF --> HINTS
    HINTS --> GVN
    GVN --> METADATA
    
    style STACK fill:#f9f9f9
    style XREF fill:#f9f9f9
    style JUMPS fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:105-273]()

### TransformRemillJumpIntrinsics Example

This pass illustrates the sophistication of Anvill's custom transformations. It identifies when `__remill_jump` intrinsics actually represent function returns (rather than arbitrary jumps) by analyzing whether the target address is derived from a return address:

```mermaid
graph TB
    subgraph "Detection Logic"
        CALL["CallBase to __remill_jump"]
        TARGET["Extract PC argument"]
        QUERY["QueryReturnAddress"]
        CHECK{"Is Return Address?"}
    end
    
    subgraph "Analysis Methods"
        RA["IsReturnAddress<br/>Direct llvm.returnaddress"]
        PTOI["PtrToIntOperator<br/>Cast from __anvill_ra"]
        XREF["CrossReferenceFolder<br/>Magic return address value"]
    end
    
    subgraph "Transformation"
        REPLACE["Replace with<br/>__remill_function_return"]
        UNDEF["Set state pointer to undef"]
        DELETE["Delete if no other uses"]
    end
    
    CALL --> TARGET
    TARGET --> QUERY
    QUERY --> CHECK
    CHECK -->|Yes| REPLACE
    CHECK -->|No| SKIP["Keep as __remill_jump"]
    
    QUERY --> RA
    QUERY --> PTOI
    QUERY --> XREF
    
    REPLACE --> UNDEF
    UNDEF --> DELETE
    
    style CHECK fill:#f9f9f9
```

**Sources:** [lib/Passes/TransformRemillJumpIntrinsics.cpp:86-212]()

For detailed documentation of each custom pass, see [Custom LLVM Passes](#7.2).

## Stack Frame Recovery

Stack frame recovery reconstructs high-level abstractions (local variables, parameters, return addresses) from low-level `alloca` instructions and memory operations in lifted code. This is one of Anvill's most complex transformations.

### The Challenge

Lifted code initially represents the entire stack as a single large `alloca` instruction of a structure type. All stack accesses are `getelementptr` operations with constant or variable offsets. The goal is to split this into semantically meaningful pieces.

### Two-Phase Approach

**Phase 1: SplitStackFrameAtReturnAddress**

This pass identifies where the return address is stored on the stack and splits the monolithic stack frame into three separate allocations:

1. **Above return address**: Function parameters (if stack grows down) or local variables (if stack grows up)
2. **At return address**: The return address storage location itself
3. **Below return address**: Local variables (if stack grows down) or parameters (if stack grows up)

```mermaid
graph TB
    subgraph "Input: Monolithic Stack"
        ALLOCA["alloca Stack<br/>Large structure type"]
        USES["All uses are GEPs<br/>with constant/variable offsets"]
    end
    
    subgraph "Analysis"
        FIND["FindFixedOffsetUses<br/>Track all uses and offsets"]
        STORE["FindReturnAddressStore<br/>Locate return address"]
        CLASSIFY["Classify uses:<br/>above, at, or below RA"]
    end
    
    subgraph "Output: Split Allocations"
        ABOVE["alloca parameters<br/>(stack grows down)<br/>or alloca locals<br/>(stack grows up)"]
        AT["alloca return_address_loc"]
        BELOW["alloca locals<br/>(stack grows down)<br/>or alloca parameters<br/>(stack grows up)"]
    end
    
    subgraph "Substitution"
        DEMAND["DemandedOffset<br/>Create GEPs to correct offsets"]
        SUBST["SubstituteUse<br/>Replace uses with new allocas"]
    end
    
    ALLOCA --> FIND
    FIND --> STORE
    STORE --> CLASSIFY
    CLASSIFY --> ABOVE
    CLASSIFY --> AT
    CLASSIFY --> BELOW
    
    ABOVE --> DEMAND
    AT --> DEMAND
    BELOW --> DEMAND
    DEMAND --> SUBST
    
    style CLASSIFY fill:#f9f9f9
    style DEMAND fill:#f9f9f9
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:30-641]()

**Phase 2: RecoverBasicStackFrame**

After splitting, this pass (detailed in [Stack Frame Recovery](#7.3)) further refines the allocations, attempting to identify individual local variables and promote them to registers via SROA.

### Architecture-Specific Behavior

The passes respect the `StackFrameRecoveryOptions` configuration, which includes:

- `stack_grows_down`: Whether the stack grows toward lower addresses (x86, ARM) or higher addresses (rare)
- `stack_offset_metadata_name`: Name for annotating instructions with stack offsets
- Architecture-specific return address conventions

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:486-641]()

For complete details on stack frame recovery algorithms and options, see [Stack Frame Recovery](#7.3).

## Roundtrip Testing Methodology

Anvill validates its correctness using roundtrip testing: source code is compiled, decompiled to LLVM IR, recompiled, and the behavior of the original and roundtripped binaries is compared.

### Roundtrip Workflow

```mermaid
graph LR
    subgraph "Original Compilation"
        SRC["Source Code<br/>.c file"]
        CLANG1["clang compile"]
        BIN1["Binary<br/>executable"]
        OUT1["Execution Output<br/>stdout, stderr, retcode"]
    end
    
    subgraph "Decompilation"
        SPEC["anvill spec generation<br/>python -m anvill"]
        JSON["Specification JSON"]
        DECOMP["anvill-decompile-spec"]
        BC["LLVM Bitcode<br/>.bc file"]
    end
    
    subgraph "Recompilation"
        CLANG2["clang compile<br/>-Wno-everything"]
        BIN2["Rebuilt Binary<br/>executable"]
        OUT2["Execution Output<br/>stdout, stderr, retcode"]
    end
    
    subgraph "Validation"
        CMP["Compare Outputs<br/>assertEqual"]
    end
    
    SRC --> CLANG1
    CLANG1 --> BIN1
    BIN1 --> OUT1
    BIN1 --> SPEC
    SPEC --> JSON
    JSON --> DECOMP
    DECOMP --> BC
    BC --> CLANG2
    CLANG2 --> BIN2
    BIN2 --> OUT2
    OUT1 --> CMP
    OUT2 --> CMP
    
    style CMP fill:#f9f9f9
```

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:106-142]()

### Test Execution

The roundtrip test harness:

1. Compiles the original source with `clang` ([bin/Decompile/tests/scripts/roundtrip.py:58-73]())
2. Executes the compiled binary and captures output ([bin/Decompile/tests/scripts/roundtrip.py:116-117]())
3. Generates a specification using `python -m anvill` ([bin/Decompile/tests/scripts/roundtrip.py:75-88]())
4. Decompiles to LLVM bitcode using `anvill-decompile-spec` ([bin/Decompile/tests/scripts/roundtrip.py:91-103]())
5. Recompiles the bitcode with `clang -Wno-everything` ([bin/Decompile/tests/scripts/roundtrip.py:126-129]())
6. Executes the rebuilt binary and captures output
7. Asserts that stdout, stderr, and return code match ([bin/Decompile/tests/scripts/roundtrip.py:136-141]())

This methodology provides strong evidence that Anvill preserves program semantics through the lifting process.

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:1-177]()

## Summary

The advanced topics covered in this section represent the core innovations in Anvill:

- **Type Encoding** enables compact, recursive type specifications
- **Custom LLVM Passes** implement binary-lifting-specific transformations
- **Stack Frame Recovery** reconstructs high-level abstractions from memory operations
- **Roundtrip Testing** validates semantic preservation

These features work together to enable Anvill to produce high-quality, analyzable LLVM IR from binary code.

For implementation details on each topic, see the child pages: [Type Encoding Scheme](#7.1), [Custom LLVM Passes](#7.2), and [Stack Frame Recovery](#7.3).

---

