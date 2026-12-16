<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 4 Decompilation Pipeline · fetched 2026-11-16 -->

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



## Purpose and Scope

This document describes the end-to-end decompilation workflow in Anvill, from binary input to optimized LLVM IR output. The pipeline consists of five distinct stages that transform binary code into readable, optimized LLVM bitcode. For details on the Python frontend that generates specifications, see [Python Frontend](#5). For details on the C++ backend implementation, see [C++ Backend](#6).

## Pipeline Overview

The Anvill decompilation pipeline processes binary code through five sequential stages:

| Stage | Input | Output | Primary Components |
|-------|-------|--------|-------------------|
| 1. Specification Generation | Binary executable | JSON/Protobuf specification | Python frontend, Binary Ninja/IDA Pro integration |
| 2. Entity Resolution | JSON specification | Internal data structures | `Specification`, `TypeDictionary`, `FunctionDecl`, `VariableDecl` |
| 3. LLVM IR Lifting | Parsed entities, Provider system | Raw LLVM IR | `FunctionLifter`, `ValueLifter`, Remill instruction semantics |
| 4. Optimization | Raw LLVM IR | Optimized LLVM IR | `OptimizeModule`, custom passes, standard LLVM passes |
| 5. Output Generation | Optimized LLVM IR | Bitcode (.bc) or IR (.ll) files | LLVM Module serialization |

```mermaid
flowchart TB
    subgraph "Stage 1: Specification Generation"
        BIN["Binary Executable<br/>(ELF/PE/Mach-O)"]
        DISASM["Disassembler<br/>(Binary Ninja or IDA Pro)"]
        EXTRACT["Metadata Extraction<br/>BNFunction::visit()<br/>IDAFunction::visit()"]
        SPEC["JSON Specification<br/>specification.pb"]
        
        BIN --> DISASM
        DISASM --> EXTRACT
        EXTRACT --> SPEC
    end
    
    subgraph "Stage 2: Entity Resolution"
        PARSE["Specification::DecodeFromPB()"]
        TYPES["TypeDictionary<br/>TypeTranslator"]
        FUNCS["FunctionDecl Map<br/>address_to_function"]
        VARS["VariableDecl Map<br/>address_to_var"]
        MEM["Memory Map<br/>address -> byte, perms"]
        
        SPEC --> PARSE
        PARSE --> TYPES
        PARSE --> FUNCS
        PARSE --> VARS
        PARSE --> MEM
    end
    
    subgraph "Stage 3: LLVM IR Lifting"
        PROVIDERS["Provider System<br/>TypeProvider<br/>MemoryProvider<br/>ControlFlowProvider"]
        LIFTER["EntityLifter<br/>FunctionLifter::LiftFunction()"]
        DECODE["Remill Instruction Decode<br/>DecodeInstructionInto()"]
        SEMANTIC["Lift Semantics<br/>VisitInstruction()"]
        CFG["Build Control Flow<br/>GetOrCreateBlock()"]
        RAW_IR["Raw LLVM IR<br/>llvm::Module"]
        
        TYPES --> PROVIDERS
        FUNCS --> LIFTER
        VARS --> LIFTER
        MEM --> PROVIDERS
        PROVIDERS --> LIFTER
        LIFTER --> DECODE
        DECODE --> SEMANTIC
        SEMANTIC --> CFG
        CFG --> RAW_IR
    end
    
    subgraph "Stage 4: Optimization"
        OPT["OptimizeModule()"]
        PHASE1["Phase 1: Preparation<br/>GlobalOpt, GlobalDCE"]
        PHASE2["Phase 2: Main Optimization<br/>SCCP, SROA, Stack Frame Recovery<br/>ConvertAddressesToEntityUses"]
        PHASE3["Phase 3: Finalization<br/>TransformRemillJumpIntrinsics<br/>NewGVN"]
        OPT_IR["Optimized LLVM IR"]
        
        RAW_IR --> OPT
        OPT --> PHASE1
        PHASE1 --> PHASE2
        PHASE2 --> PHASE3
        PHASE3 --> OPT_IR
    end
    
    subgraph "Stage 5: Output"
        BC["Bitcode File<br/>(.bc)"]
        LL["IR Text File<br/>(.ll)"]
        
        OPT_IR --> BC
        OPT_IR --> LL
    end
```

**Diagram: Five-Stage Decompilation Pipeline**

Sources: [bin/Decompile/Main.cpp:79-276](), [lib/Specification.cpp:40-241](), [lib/Lifters/FunctionLifter.cpp:155-188](), [lib/Optimize.cpp:105-273]()

## Stage 1: Specification Generation

The specification generation stage extracts semantic information from a binary executable using a disassembler frontend. Anvill supports two primary frontends:

- **Binary Ninja**: Uses `BNFunction`, `BNVariable`, and `BNProgram` classes
- **IDA Pro**: Uses `IDAFunction`, `IDAVariable`, and `IDAProgram` classes

These frontends analyze the binary to extract:
- Function boundaries and types
- Variable locations and types  
- Memory layout and permissions
- Control flow information (jump targets, call sites)
- Symbol names and cross-references

The extracted information is serialized into a JSON or Protobuf specification document. For complete details on this stage, see [Specification Generation](#4.1).

```mermaid
flowchart LR
    BIN["Binary"]
    BV["BinaryView<br/>(Binary Ninja)"]
    BNFUNC["BNFunction"]
    EXTRACT["visit()<br/>_fill_bytes()<br/>_visit_calls()"]
    SPEC["Specification<br/>(Python)"]
    JSON["specification.pb<br/>(Protobuf)"]
    
    BIN --> BV
    BV --> BNFUNC
    BNFUNC --> EXTRACT
    EXTRACT --> SPEC
    SPEC --> JSON
```

**Diagram: Binary Ninja Specification Generation Flow**

Sources: [python/anvill/binja/bnfunction.py:73-379](), [docs/SpecificationFormat.md:1-483]()

## Stage 2: Specification Parsing and Entity Resolution

The specification parsing stage transforms the JSON/Protobuf specification into internal C++ data structures. The `Specification::DecodeFromPB()` method orchestrates this process:

```mermaid
flowchart TB
    PB["Protobuf String"]
    DECODE["Specification::DecodeFromPB()"]
    ARCH["remill::Arch<br/>(x86, AMD64, AArch64, etc.)"]
    IMPL["SpecificationImpl"]
    
    subgraph "Entity Parsing"
        PARSE["ParseSpecification()"]
        TRANS["ProtobufTranslator"]
        TYPEMAP["DecodeTypeMap()"]
        FUNCMAP["DecodeFunction()"]
        VARMAP["DecodeGlobalVar()"]
        CFMAP["DecodeCallsite()"]
    end
    
    subgraph "Data Structures"
        TD["TypeDictionary<br/>type_dictionary"]
        TT["TypeTranslator<br/>type_translator"]
        FUNCS["vector<FunctionDeclPtr><br/>functions"]
        VARS["vector<VariableDeclPtr><br/>variables"]
        CS["vector<CallSiteDeclPtr><br/>call_sites"]
        MEM["map<address, byte, perms><br/>memory"]
        SYM["multimap<address, name><br/>symbols"]
        CFO["unordered_map<address, override><br/>control_flow_overrides"]
    end
    
    PB --> DECODE
    DECODE --> ARCH
    ARCH --> IMPL
    IMPL --> PARSE
    PARSE --> TRANS
    TRANS --> TYPEMAP
    TRANS --> FUNCMAP
    TRANS --> VARMAP
    TRANS --> CFMAP
    
    TYPEMAP --> TD
    TYPEMAP --> TT
    FUNCMAP --> FUNCS
    VARMAP --> VARS
    CFMAP --> CS
    PARSE --> MEM
    PARSE --> SYM
    PARSE --> CFO
```

**Diagram: Specification Parsing and Data Structure Creation**

The key data structures created during this stage:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `type_dictionary` | `TypeDictionary` | Maps type IDs to `llvm::Type*` representations |
| `functions` | `vector<FunctionDeclPtr>` | Sorted list of function declarations |
| `variables` | `vector<VariableDeclPtr>` | Sorted list of global variable declarations |
| `call_sites` | `vector<CallSiteDeclPtr>` | Sorted list of call site declarations |
| `memory` | `map<uint64_t, pair<uint8_t, BytePermission>>` | Byte-level memory map with permissions |
| `symbols` | `multimap<uint64_t, string>` | Address-to-symbol name mappings |
| `control_flow_overrides` | `unordered_map<uint64_t, ControlFlowOverride>` | Jump tables, calls, returns |

For details on the specification format, see [Specification Format](#4.2).

Sources: [lib/Specification.cpp:243-373](), [lib/Specification.h:28-88](), [include/anvill/Specification.h:90-174]()

## Stage 3: LLVM IR Lifting

The lifting stage converts binary instructions into LLVM IR using the parsed specification and the Remill instruction semantics library. The `EntityLifter` orchestrates this process, delegating to `FunctionLifter` for code and `ValueLifter` for data.

### Lifting Architecture

```mermaid
flowchart TB
    subgraph "Configuration"
        OPTS["LifterOptions<br/>arch, module, providers"]
        TP["TypeProvider<br/>TryGetFunctionType()"]
        MP["MemoryProvider<br/>Query(address)"]
        CFP["ControlFlowProvider<br/>GetControlFlowOverride()"]
    end
    
    subgraph "Entity Lifting"
        EL["EntityLifter<br/>LiftEntity()"]
        FL["FunctionLifter<br/>LiftFunction()"]
        VL["ValueLifter<br/>LiftVariable()"]
    end
    
    subgraph "Instruction Processing"
        DECODE["DecodeInstructionInto()<br/>Remill::DecodeInstruction()"]
        VISIT["VisitInstruction()<br/>VisitInstructions()"]
        SEMANTIC["Lift Semantics<br/>inst.GetLifter()->LiftIntoBlock()"]
    end
    
    subgraph "Control Flow Construction"
        BLOCK["GetOrCreateBlock()"]
        WORKLIST["edge_work_list<br/>set<from_addr, to_addr>"]
        BRANCH["BranchToInst()"]
        CALL["CallFunction()"]
        RET["VisitFunctionReturn()"]
    end
    
    subgraph "Output"
        NATIVE["Native Function<br/>llvm::Function"]
        LIFTED["Lifted Function<br/>3-arg Remill form"]
        INLINE["Inline Semantics<br/>RecursivelyInline()"]
        FINAL["Final LLVM IR"]
    end
    
    OPTS --> EL
    TP --> OPTS
    MP --> OPTS
    CFP --> OPTS
    
    EL --> FL
    EL --> VL
    
    FL --> DECODE
    DECODE --> VISIT
    VISIT --> SEMANTIC
    VISIT --> BLOCK
    BLOCK --> WORKLIST
    BLOCK --> BRANCH
    VISIT --> CALL
    VISIT --> RET
    
    FL --> NATIVE
    FL --> LIFTED
    LIFTED --> INLINE
    INLINE --> FINAL
```

**Diagram: LLVM IR Lifting Architecture**

### Instruction Lifting Process

The `FunctionLifter` processes instructions using a worklist algorithm:

1. **Initialize**: Start with function entry address in `edge_work_list`
2. **Decode**: Call `DecodeInstructionInto()` to decode instruction bytes
3. **Lift Semantics**: Call Remill's `LiftIntoBlock()` to generate IR
4. **Process Control Flow**: Based on instruction category, call appropriate `Visit*()` method:
   - `VisitNormal()` - straight-line execution
   - `VisitDirectJump()` - direct branches with known target
   - `VisitIndirectJump()` - computed jumps (may use jump table analysis)
   - `VisitDirectFunctionCall()` / `VisitIndirectFunctionCall()` - function calls
   - `VisitFunctionReturn()` - returns
   - `VisitConditionalInstruction()` - conditional branches
5. **Create Successors**: Add successor addresses to worklist
6. **Repeat**: Continue until worklist is empty

The key distinction in Anvill's lifting approach is the use of **provider interfaces** to decouple data sources from lifting logic. See [Provider System](#6.1) for details.

For complete details on the lifting process, see [LLVM IR Lifting](#4.3).

Sources: [lib/Lifters/FunctionLifter.cpp:153-473](), [lib/Lifters/FunctionLifter.h:52-473]()

### Control Flow Handling

Different instruction categories require different control flow handling:

| Instruction Category | Handler Method | Control Flow Action |
|---------------------|----------------|---------------------|
| Normal | `VisitNormal()` | Branch to `inst.next_pc` |
| Direct Jump | `VisitDirectJump()` | Branch to `inst.branch_taken_pc` |
| Indirect Jump | `VisitIndirectJump()` | Tail-call `__remill_jump` or switch statement for jump tables |
| Direct Call | `VisitDirectFunctionCall()` | Call target function, branch to return address |
| Indirect Call | `VisitIndirectFunctionCall()` | Call via `CallCallableDecl()`, branch to return address |
| Conditional Branch | `VisitConditionalInstruction()` | Create taken/not-taken blocks, branch on condition |
| Function Return | `VisitFunctionReturn()` | Tail-call `__remill_function_return` |
| Error | `VisitError()` | Tail-call `__remill_error` |
| Invalid | `VisitInvalid()` | Tail-call `__remill_error` |

Sources: [lib/Lifters/FunctionLifter.cpp:248-841](), [lib/Lifters/FunctionLifter.h:248-398]()

## Stage 4: Optimization Pipeline

The optimization stage transforms raw lifted IR into readable, optimized code. The `OptimizeModule()` function in [lib/Optimize.cpp:105-273]() implements a three-phase optimization strategy:

### Phase 1: Preparation

Cleanup and preparation passes that set up the module for optimization:

- `llvm::GlobalOptPass` - optimize global variables
- `llvm::GlobalDCEPass` - remove unused globals
- `llvm::StripDeadDebugInfoPass` - remove unused debug metadata
- Remove `llvm.used` and `llvm.compiler.used` metadata
- Remove `__anvill_memory_escape` function calls

### Phase 2: Main Optimization

The core optimization phase applies both standard LLVM passes and custom Anvill transformations:

**Standard LLVM Passes:**
- `llvm::DCEPass` - dead code elimination
- `llvm::SCCPPass` - sparse conditional constant propagation
- `llvm::SROAPass` - scalar replacement of aggregates
- `llvm::EarlyCSEPass` - common subexpression elimination
- `llvm::BDCEPass` - bit-tracking dead code elimination
- `llvm::SimplifyCFGPass` - control flow graph simplification
- `llvm::InstCombinePass` - instruction combining

**Custom Anvill Passes:**
- `AddSinkSelectionsIntoBranchTargets()` - sink select operations into branch targets
- `AddRemoveUnusedFPClassificationCalls()` - remove unused floating-point classification intrinsics
- `AddRemoveDelaySlotIntrinsics()` - remove delay slot markers
- `AddRemoveErrorIntrinsics()` - remove error intrinsics
- `AddLowerRemillMemoryAccessIntrinsics()` - lower Remill memory access intrinsics
- `AddRemoveCompilerBarriers()` - remove compiler barriers
- `AddLowerTypeHintIntrinsics()` - lower type hint intrinsics
- `AddConvertMasksToCasts()` - convert bitwise masks to cast operations
- `AddRemoveTrivialPhisAndSelects()` - simplify phi nodes and selects
- `AddRemoveStackPointerCExprs()` - remove constant expressions involving stack pointer
- `AddRecoverBasicStackFrame()` - recover stack frame structure
- `AddSplitStackFrameAtReturnAddress()` - split stack frame at return address
- `AddCombineAdjacentShifts()` - combine adjacent shift operations
- `AddConvertAddressesToEntityUses()` - convert raw addresses to references to lifted entities
- `AddBranchRecovery()` - recover branch conditions
- `AddLowerSwitchIntrinsics()` - lower `__anvill_switch` intrinsics to switch statements

### Phase 3: Finalization

Final cleanup and polishing passes:

- `AddTransformRemillJumpIntrinsics()` - transform Remill jump intrinsics
- `AddRemoveRemillFunctionReturns()` - remove Remill function return markers
- `AddConvertSymbolicReturnAddressToConcreteReturnAddress()` - convert symbolic return addresses
- `AddLowerRemillUndefinedIntrinsics()` - lower undefined value intrinsics
- `AddRemoveFailedBranchHints()` - remove failed branch hints
- `llvm::NewGVNPass` - global value numbering
- `AddSpreadPCMetadata()` - propagate program counter metadata
- `CodeQualityStatCollector()` - collect code quality statistics
- `AddConvertXorsToCmps()` - convert XOR patterns to comparisons
- `llvm::DCEPass` - final dead code elimination

```mermaid
flowchart TB
    RAW["Raw Lifted IR<br/>Remill intrinsics<br/>State structure<br/>Memory pointer"]
    
    subgraph "Phase 1: Preparation"
        GLOBAL["Global Optimization<br/>GlobalOptPass<br/>GlobalDCEPass"]
        CLEANUP["Metadata Cleanup<br/>Remove llvm.used<br/>Remove __anvill_memory_escape"]
    end
    
    subgraph "Phase 2: Main Optimization"
        STD["Standard LLVM Passes<br/>DCE, SCCP, SROA<br/>EarlyCSE, BDCE<br/>SimplifyCFG, InstCombine"]
        ANVILL["Anvill Custom Passes<br/>Stack Frame Recovery<br/>Address to Entity Conversion<br/>Branch Recovery<br/>Lower Intrinsics"]
    end
    
    subgraph "Phase 3: Finalization"
        REMILL["Remill Cleanup<br/>TransformRemillJumpIntrinsics<br/>RemoveRemillFunctionReturns<br/>LowerRemillUndefinedIntrinsics"]
        FINAL["Final Passes<br/>NewGVN<br/>Spread PC Metadata<br/>Convert XORs to CMPs"]
    end
    
    OPT["Optimized LLVM IR<br/>Readable code<br/>Reduced complexity<br/>Recovered high-level constructs"]
    
    RAW --> GLOBAL
    GLOBAL --> CLEANUP
    CLEANUP --> STD
    STD --> ANVILL
    ANVILL --> REMILL
    REMILL --> FINAL
    FINAL --> OPT
```

**Diagram: Three-Phase Optimization Pipeline**

For complete details on the optimization process, see [Optimization Pipeline](#4.4).

Sources: [lib/Optimize.cpp:105-273](), [include/anvill/Optimize.h]()

## Stage 5: Output Generation

The final stage serializes the optimized LLVM module to disk. The `anvill-decompile-spec` tool supports two output formats:

- **LLVM Bitcode** (`.bc`): Binary format via `remill::StoreModuleToFile()`
- **LLVM IR Text** (`.ll`): Human-readable format via `remill::StoreModuleIRToFile()`

Additionally, if enabled, the tool can emit decompilation statistics in JSON format via `llvm::PrintStatisticsJSON()`.

Sources: [bin/Decompile/Main.cpp:262-273]()

## End-to-End Example

The following example shows a complete decompilation workflow for a simple binary:

### Command-Line Invocation

```bash
anvill-decompile-spec \
  --spec function_spec.json \
  --bc_out lifted.bc \
  --ir_out lifted.ll \
  --stats_out stats.json
```

### Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        BIN["binary.exe"]
        BINJA["Binary Ninja<br/>Analysis"]
    end
    
    subgraph "Stage 1"
        PY["Python Frontend<br/>BNProgram.proto()"]
        SPEC["function_spec.json<br/>{arch, functions, memory}"]
    end
    
    subgraph "Stages 2-3"
        MAIN["Main::main()<br/>anvill-decompile-spec"]
        PARSE["Specification::DecodeFromPB()"]
        LIFTER["EntityLifter<br/>LiftEntity()"]
        MODULE["llvm::Module<br/>'lifted_code'"]
    end
    
    subgraph "Stage 4"
        OPT["OptimizeModule()"]
        OPT_MODULE["Optimized Module"]
    end
    
    subgraph "Stage 5"
        BC["lifted.bc<br/>(bitcode)"]
        LL["lifted.ll<br/>(text IR)"]
        STATS["stats.json<br/>(statistics)"]
    end
    
    BIN --> BINJA
    BINJA --> PY
    PY --> SPEC
    SPEC --> MAIN
    MAIN --> PARSE
    PARSE --> LIFTER
    LIFTER --> MODULE
    MODULE --> OPT
    OPT --> OPT_MODULE
    OPT_MODULE --> BC
    OPT_MODULE --> LL
    OPT_MODULE --> STATS
```

**Diagram: End-to-End Decompilation Example**

### Key Code Paths

1. **Specification Loading**: [bin/Decompile/Main.cpp:97-119]()
2. **Provider Setup**: [bin/Decompile/Main.cpp:122-159]()
3. **Entity Lifting Loop**: [bin/Decompile/Main.cpp:208-238]()
4. **Optimization**: [bin/Decompile/Main.cpp:244]()
5. **Output**: [bin/Decompile/Main.cpp:262-273]()

Sources: [bin/Decompile/Main.cpp:79-276]()

---

