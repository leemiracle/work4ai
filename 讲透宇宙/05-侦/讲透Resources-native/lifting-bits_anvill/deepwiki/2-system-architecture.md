<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/type.py](python/anvill/type.py)

</details>



## Purpose and Scope

This document describes Anvill's overall system architecture, including the separation between its Python frontend and C++ backend layers, the specification-based approach to decompilation, and how major subsystems interact. For details on specific subsystems, see:
- Specification generation from binaries: [Specification Generation](#4.1)
- LLVM IR lifting process: [LLVM IR Lifting](#4.3)
- Optimization passes: [Optimization Pipeline](#4.4)
- Provider pattern details: [Provider System](#6.1)

---

## Two-Layer Architecture

Anvill employs a **specification-based decompilation model** with clear separation between frontend and backend:

| Layer | Language | Purpose | Key Output |
|-------|----------|---------|------------|
| **Frontend** | Python | Binary analysis and metadata extraction | JSON/Protobuf specification |
| **Backend** | C++ | LLVM IR generation and optimization | Optimized bitcode |

The layers communicate exclusively through a serialized specification format, enabling:
- Language isolation (Python analysis complexity vs C++ performance)
- Pluggable analysis frontends (Binary Ninja, IDA Pro, Ghidra)
- Offline processing (specification can be edited, versioned, shared)
- Independent testing and development

**Sources:** [bin/Decompile/Main.cpp:79-276](), [python/anvill/__init__.py:1-22](), [lib/Specification.cpp:1-497]()

---

## Core Component Architecture

```mermaid
graph TB
    subgraph "Python Frontend (python/anvill/)"
        Spec["Specification<br/>(program.py)"]
        Func["Function<br/>(function.py)"]
        Var["Variable<br/>(variable.py)"]
        Type["Type hierarchy<br/>(type.py)"]
        Arch["Arch hierarchy<br/>(arch.py)"]
        Loc["Location<br/>(loc.py)"]
        
        BNProg["BNProgram<br/>(binja/)"]
        IDAProg["IDAProgram<br/>(ida/)"]
    end
    
    subgraph "Serialization Boundary"
        JSON["JSON/Protobuf<br/>specification.pb"]
    end
    
    subgraph "C++ Backend (lib/, include/anvill/)"
        SpecImpl["SpecificationImpl<br/>(Specification.cpp)"]
        
        subgraph "Providers"
            TypeProv["SpecificationTypeProvider<br/>(Providers.h:219-244)"]
            MemProv["SpecificationMemoryProvider<br/>(Providers.h:315-328)"]
            CFProv["SpecificationControlFlowProvider<br/>(Providers.h:354-364)"]
        end
        
        subgraph "Declarations"
            FuncDecl["FunctionDecl<br/>(Declarations.h:185-216)"]
            VarDecl["VariableDecl<br/>(Declarations.h:80-96)"]
            CallableDecl["CallableDecl<br/>(Declarations.h:99-169)"]
        end
        
        subgraph "Lifters"
            EntLifter["EntityLifter<br/>(Lifters.h)"]
            FuncLifter["FunctionLifter"]
            ValLifter["ValueLifter<br/>(ValueLifter.cpp)"]
        end
        
        OptMod["OptimizeModule<br/>(Optimize.cpp:105-273)"]
    end
    
    subgraph "Output"
        LLVM_IR["LLVM IR/Bitcode"]
    end
    
    BNProg --> Spec
    IDAProg --> Spec
    Spec --> Func
    Spec --> Var
    Func --> Type
    Func --> Loc
    Func --> Arch
    Var --> Type
    
    Spec -->|"proto() method"| JSON
    
    JSON -->|"DecodeFromPB"| SpecImpl
    
    SpecImpl --> TypeProv
    SpecImpl --> MemProv
    SpecImpl --> CFProv
    SpecImpl --> FuncDecl
    SpecImpl --> VarDecl
    
    TypeProv --> EntLifter
    MemProv --> EntLifter
    CFProv --> EntLifter
    FuncDecl --> EntLifter
    VarDecl --> EntLifter
    
    EntLifter --> FuncLifter
    EntLifter --> ValLifter
    
    FuncLifter --> OptMod
    ValLifter --> OptMod
    
    OptMod --> LLVM_IR
```

**Component Diagram: Core Classes and Their Relationships**

This diagram shows the primary classes involved in specification generation, parsing, and lifting, using actual class names from the codebase.

**Sources:** [python/anvill/program.py](), [python/anvill/function.py:18-126](), [lib/Specification.cpp:33-241](), [include/anvill/Providers.h:37-364](), [include/anvill/Declarations.h:44-233](), [lib/Optimize.cpp:105-273]()

---

## Python Frontend Layer

The Python layer integrates with reverse engineering platforms to extract program semantics into a structured specification.

### Key Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `Specification` | [python/anvill/program.py]() | Central data model managing functions, variables, symbols, memory |
| `Function` | [python/anvill/function.py:18-126]() | Abstract base class representing a function with parameters, returns, type |
| `Variable` | [python/anvill/variable.py]() | Abstract base class representing a global variable |
| `Type` | [python/anvill/type.py:16-598]() | Abstract base class for type system (integers, pointers, structures, etc.) |
| `Arch` | [python/anvill/arch.py:17-55]() | Abstract architecture providing register families, pointer size, stack details |
| `Location` | [python/anvill/loc.py:15-104]() | Represents value location (register or memory offset) |

### Platform Integrations

Concrete implementations for each platform:

```mermaid
graph LR
    Function["Function (ABC)"]
    Variable["Variable (ABC)"]
    
    BNFunction["BNFunction<br/>(binja/bnfunction.py:73-98)"]
    BNVariable["BNVariable<br/>(binja/)"]
    
    IDAFunction["IDAFunction<br/>(ida/)"]
    IDAVariable["IDAVariable<br/>(ida/)"]
    
    Function -.->|implements| BNFunction
    Function -.->|implements| IDAFunction
    Variable -.->|implements| BNVariable
    Variable -.->|implements| IDAVariable
```

**Platform Integration Class Hierarchy**

**Sources:** [python/anvill/function.py:18-126](), [python/anvill/binja/bnfunction.py:73-98](), [python/anvill/__init__.py:12-21]()

---

## C++ Backend Layer

The C++ layer parses specifications, lifts binary code to LLVM IR using Remill, and applies optimization passes.

### Main Entry Point

The `anvill-decompile-spec` tool ([bin/Decompile/Main.cpp:79-276]()) orchestrates the process:

1. **Parse specification** ([line 113-121]()): `Specification::DecodeFromPB()`
2. **Create providers** ([line 122-160]()): `SpecificationTypeProvider`, `SpecificationMemoryProvider`, `SpecificationControlFlowProvider`
3. **Initialize lifter** ([line 175]()): `EntityLifter(options)`
4. **Lift entities** ([line 208-238]()):
   - Functions: `lifter.LiftEntity(*decl)` or `lifter.DeclareEntity(*decl)`
   - Variables: `lifter.LiftEntity(*decl)`
5. **Optimize** ([line 244]()): `OptimizeModule(lifter, module)`
6. **Write output** ([line 262-273]()): LLVM IR or bitcode

**Sources:** [bin/Decompile/Main.cpp:79-276]()

### Specification Parsing

```mermaid
graph TB
    PB["Protobuf Binary<br/>(specification.pb)"]
    
    DecodeFromPB["Specification::DecodeFromPB<br/>(Specification.cpp:318-344)"]
    
    SpecImpl["SpecificationImpl<br/>(Specification.h:28-88)"]
    
    ParseSpec["ParseSpecification<br/>(Specification.cpp:41-241)"]
    
    subgraph "Parsed Data Structures"
        FuncMap["address_to_function<br/>unordered_map&lt;uint64_t, FunctionDecl*&gt;"]
        VarMap["address_to_var<br/>unordered_map&lt;uint64_t, VariableDecl*&gt;"]
        CallSiteMap["loc_to_call_site<br/>map&lt;pair&lt;uint64_t,uint64_t&gt;, CallSiteDecl*&gt;"]
        MemMap["memory<br/>map&lt;uint64_t, pair&lt;uint8_t, BytePermission&gt;&gt;"]
        SymMap["symbols<br/>multimap&lt;uint64_t, string&gt;"]
        CFMap["control_flow_overrides<br/>unordered_map&lt;uint64_t, ControlFlowOverride&gt;"]
    end
    
    PB --> DecodeFromPB
    DecodeFromPB --> SpecImpl
    SpecImpl --> ParseSpec
    ParseSpec --> FuncMap
    ParseSpec --> VarMap
    ParseSpec --> CallSiteMap
    ParseSpec --> MemMap
    ParseSpec --> SymMap
    ParseSpec --> CFMap
```

**Specification Parsing Data Structures**

The `SpecificationImpl` class ([lib/Specification.h:28-88]()) maintains several maps for efficient lookup during lifting:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `address_to_function` | `unordered_map<uint64_t, FunctionDecl*>` | Lookup function declarations by address |
| `address_to_var` | `unordered_map<uint64_t, VariableDecl*>` | Lookup variable declarations by address |
| `loc_to_call_site` | `map<pair<uint64_t,uint64_t>, CallSiteDecl*>` | Call-site specific declarations |
| `memory` | `map<uint64_t, pair<uint8_t, BytePermission>>` | Memory bytes and permissions |
| `symbols` | `multimap<uint64_t, string>` | Address-to-name mappings |
| `control_flow_overrides` | `unordered_map<uint64_t, ControlFlowOverride>` | CFG corrections |

**Sources:** [lib/Specification.h:28-88](), [lib/Specification.cpp:41-241]()

---

## Provider Architecture

Anvill uses the **Provider pattern** for dependency injection, decoupling data sources from lifting logic. This allows the lifting system to query type information, memory bytes, and control flow overrides without knowing where the data originates.

```mermaid
graph TB
    subgraph "Abstract Interfaces"
        TP["TypeProvider<br/>(Providers.h:37-93)"]
        MP["MemoryProvider<br/>(Providers.h:267-304)"]
        CFP["ControlFlowProvider<br/>(Providers.h:330-345)"]
    end
    
    subgraph "Concrete Implementations"
        SpecTP["SpecificationTypeProvider<br/>(Providers.h:219-244)"]
        SpecMP["SpecificationMemoryProvider<br/>(Providers.h:315-328)"]
        SpecCFP["SpecificationControlFlowProvider<br/>(Providers.h:354-364)"]
        
        NullTP["NullTypeProvider<br/>(Providers.h:128-138)"]
        NullMP["NullMemoryProvider<br/>(Providers.h:306-312)"]
        NullCFP["NullControlFlowProvider<br/>(Providers.h:347-352)"]
        
        ProxyTP["ProxyTypeProvider<br/>(Providers.h:142-184)"]
        DefaultCCTP["DefaultCallableTypeProvider<br/>(Providers.h:193-216)"]
    end
    
    subgraph "Consumer"
        LifterOpts["LifterOptions<br/>(Lifters.h:152-200)"]
        EntityLifter["EntityLifter"]
    end
    
    TP -.->|implements| SpecTP
    TP -.->|implements| NullTP
    TP -.->|implements| ProxyTP
    ProxyTP -.->|delegates to| TP
    DefaultCCTP -.->|extends| ProxyTP
    
    MP -.->|implements| SpecMP
    MP -.->|implements| NullMP
    
    CFP -.->|implements| SpecCFP
    CFP -.->|implements| NullCFP
    
    SpecTP --> LifterOpts
    SpecMP --> LifterOpts
    SpecCFP --> LifterOpts
    
    LifterOpts --> EntityLifter
```

**Provider Pattern Architecture with Concrete Class Names**

### Provider Interfaces

**`TypeProvider`** ([include/anvill/Providers.h:37-93]())
- `TryGetFunctionType(uint64_t address)`: Query function type at address
- `TryGetCalledFunctionType(...)`: Query call-site specific type
- `TryGetVariableType(uint64_t address)`: Query variable type
- `QueryRegisterStateAtInstruction(...)`: Query register types at instruction

**`MemoryProvider`** ([include/anvill/Providers.h:267-304]())
- `Query(uint64_t address)`: Returns `tuple<uint8_t, ByteAvailability, BytePermission>`

**`ControlFlowProvider`** ([include/anvill/Providers.h:330-345]())
- `GetControlFlowOverride(uint64_t addr)`: Returns override specification for address

### Concrete Implementations

| Implementation | Wraps | Purpose |
|----------------|-------|---------|
| `SpecificationTypeProvider` | `Specification` | Queries parsed specification data |
| `SpecificationMemoryProvider` | `Specification` | Queries memory map from specification |
| `SpecificationControlFlowProvider` | `Specification` | Queries control flow overrides |
| `NullTypeProvider` | None | Returns `nullopt` (default when no data) |
| `ProxyTypeProvider` | Another `TypeProvider` | Delegates to wrapped provider |
| `DefaultCallableTypeProvider` | Another `TypeProvider` | Adds architecture-specific defaults |

**Sources:** [include/anvill/Providers.h:37-364](), [lib/Providers/TypeProvider.cpp:25-302](), [lib/Providers/ControlFlowProvider.cpp:1-32]()

---

## Lifting Pipeline

The lifting process transforms binary code into LLVM IR through several stages coordinated by the `EntityLifter` class.

```mermaid
graph TB
    FuncDecl["FunctionDecl"]
    VarDecl["VariableDecl"]
    
    subgraph "EntityLifter"
        LiftFunc["LiftEntity(FunctionDecl)<br/>returns llvm::Function*"]
        LiftVar["LiftEntity(VariableDecl)<br/>returns llvm::Constant*"]
        DeclareFunc["DeclareEntity(FunctionDecl)<br/>returns llvm::Function*"]
    end
    
    subgraph "FunctionLifter"
        DeclareFunction["DeclareFunction<br/>(creates llvm::Function)"]
        LiftInstructions["LiftInstructions<br/>(decodes and lifts via Remill)"]
        BuildCFG["Build Control Flow<br/>(creates basic blocks, edges)"]
        InlineSemantics["Inline Semantics<br/>(inlines Remill intrinsics)"]
    end
    
    subgraph "ValueLifter"
        LiftData["Lift(string_view data, llvm::Type*)<br/>(interprets bytes as constant)"]
        GetPointer["GetPointer(uint64_t ea)<br/>(resolves address to entity)"]
    end
    
    TypeProvider["TypeProvider"]
    MemoryProvider["MemoryProvider"]
    CFProvider["ControlFlowProvider"]
    
    FuncDecl --> LiftFunc
    VarDecl --> LiftVar
    FuncDecl --> DeclareFunc
    
    TypeProvider --> LiftFunc
    MemoryProvider --> LiftFunc
    CFProvider --> LiftFunc
    
    TypeProvider --> LiftVar
    MemoryProvider --> LiftVar
    
    LiftFunc --> DeclareFunction
    DeclareFunction --> LiftInstructions
    LiftInstructions --> BuildCFG
    BuildCFG --> InlineSemantics
    
    LiftVar --> LiftData
    LiftData --> GetPointer
```

**Lifting Pipeline: Entity Lifters and Their Methods**

### EntityLifter Methods

**`LiftEntity(const FunctionDecl &decl)`** ([lib/Lifters/EntityLifter.cpp]())
1. Calls `FunctionLifter::DeclareFunction()` to create `llvm::Function`
2. Calls `FunctionLifter::LiftInstructions()` to decode and lift code
3. Builds control flow graph with basic blocks and edges
4. Inlines Remill semantic functions into the native function

**`LiftEntity(const VariableDecl &decl)`** ([lib/Lifters/EntityLifter.cpp]())
1. Creates `llvm::GlobalVariable`
2. Queries `MemoryProvider` for bytes at variable address
3. Calls `ValueLifter::Lift()` to interpret bytes as `llvm::Constant`
4. Sets as initializer for global variable

### ValueLifter Implementation

**`ValueLifter::Lift(string_view data, llvm::Type *type)`** ([lib/Lifters/ValueLifter.cpp:240-364]())

Recursively interprets memory bytes based on LLVM type:

| Type | Method | Description |
|------|--------|-------------|
| `IntegerTyID` | `ConsumeBytesAsInt()` ([line 30-44]()) | Reads bytes as integer, handles endianness |
| `PointerTyID` | `GetPointer()` ([line 200-235]()) | Resolves address to entity reference |
| `StructTyID` | Recursive | Lifts each field at appropriate offset |
| `ArrayTyID` | Recursive | Lifts each element |
| `FixedVectorTyID` | Recursive | Lifts each vector element |
| `FloatTyID` | `ConsumeBytesAsInt()` + `bitsToFloat()` | Interprets as float |
| `DoubleTyID` | `ConsumeBytesAsInt()` + `bitsToDouble()` | Interprets as double |

**`GetPointer()`** ([line 200-235]()) handles pointer resolution:
1. Check if entity already exists at address
2. Query `TypeProvider` for function type → create function pointer
3. Query `TypeProvider` for variable type → create variable pointer
4. Return `nullptr` if address is not a known entity

**Sources:** [lib/Lifters/ValueLifter.cpp:1-395](), [lib/Lifters/EntityLifter.cpp]()

---

## Optimization Pipeline

The `OptimizeModule` function ([lib/Optimize.cpp:105-273]()) applies a comprehensive optimization strategy in three conceptual phases:

### Phase 1: Preparation ([line 105-135]())

```cpp
// Materialize lazy-loaded IR
module.materializeAll();

// Remove Remill metadata
if (auto used = module.getGlobalVariable("llvm.used"))
  used->eraseFromParent();
if (auto used = module.getGlobalVariable("llvm.compiler.used"))
  used->eraseFromParent();

// Remove memory escape calls
if (auto memory_escape = module.getFunction(kMemoryPointerEscapeFunction)) {
  for (auto call : remill::CallersOf(memory_escape))
    call->eraseFromParent();
  memory_escape->eraseFromParent();
}
```

### Phase 2: Main Optimization ([line 143-236]())

**Pass Pipeline:**

| Pass Category | Passes Applied | Purpose |
|---------------|----------------|---------|
| **Module-level** | `GlobalOptPass`, `GlobalDCEPass` | Remove dead globals, optimize global initializers |
| **Standard LLVM** | `DCEPass`, `SCCPPass`, `SROAPass`, `EarlyCSEPass`, `BDCEPass`, `SimplifyCFGPass`, `InstCombinePass` | Standard optimizations |
| **Remill Cleanup** | `RemoveUnusedFPClassificationCalls`, `RemoveDelaySlotIntrinsics`, `RemoveErrorIntrinsics`, `LowerRemillMemoryAccessIntrinsics`, `RemoveCompilerBarriers`, `LowerTypeHintIntrinsics` | Remove Remill helper functions |
| **Stack Recovery** | `RemoveStackPointerCExprs`, `RecoverBasicStackFrame`, `SplitStackFrameAtReturnAddress` | Reconstruct stack frame structure |
| **Entity Resolution** | `ConvertAddressesToEntityUses` ([line 229]()) | Replace constant addresses with entity references |
| **Control Flow** | `BranchRecovery`, `LowerSwitchIntrinsics` | Recover high-level control flow |

### Phase 3: Finalization ([line 239-254]())

**Pass Pipeline:**

| Pass | Purpose |
|------|---------|
| `TransformRemillJumpIntrinsics` | Convert Remill jump intrinsics to native branches |
| `RemoveRemillFunctionReturns` | Remove Remill return boilerplate |
| `ConvertSymbolicReturnAddressToConcreteReturnAddress` | Materialize return addresses |
| `LowerRemillUndefinedIntrinsics` | Lower undefined value intrinsics |
| `RemoveFailedBranchHints` | Clean up unused branch hints |
| `NewGVNPass` | Final value numbering pass |
| `SpreadPCMetadata` | Propagate PC annotations |
| `CodeQualityStatCollector` | Collect statistics |
| `ConvertXorsToCmps` | Convert XOR patterns to comparisons |
| `DCEPass` | Final dead code elimination |

**Sources:** [lib/Optimize.cpp:105-273]()

---

## Decompilation Pipeline Data Flow

```mermaid
flowchart LR
    Binary["Binary<br/>(ELF/PE/Mach-O)"]
    
    subgraph "Frontend: Specification Generation"
        Disasm["Disassembler<br/>(Binary Ninja/IDA)"]
        BNProg["BNProgram.get<br/>(binja/bnprogram.py)"]
        Proto["spec.proto()"]
    end
    
    subgraph "Serialization"
        JSON["specification.json/<br/>specification.pb"]
    end
    
    subgraph "Backend: Parsing"
        Decode["Specification::DecodeFromPB<br/>(Specification.cpp:318)"]
        Parse["ParseSpecification<br/>(Specification.cpp:41)"]
    end
    
    subgraph "Backend: Provider Creation"
        CreateTP["SpecificationTypeProvider<br/>(Providers.cpp:103)"]
        CreateMP["SpecificationMemoryProvider"]
        CreateCFP["SpecificationControlFlowProvider"]
    end
    
    subgraph "Backend: Lifting"
        InitLifter["EntityLifter(options)<br/>(bin/Decompile/Main.cpp:175)"]
        LiftLoop["For each function/variable:<br/>lifter.LiftEntity(*decl)<br/>(Main.cpp:208-238)"]
        FuncLifter["FunctionLifter::LiftInstructions"]
        ValLifter["ValueLifter::Lift"]
    end
    
    subgraph "Backend: Optimization"
        Opt["OptimizeModule<br/>(Optimize.cpp:105)"]
        Phase1["Preparation passes"]
        Phase2["Main optimization passes"]
        Phase3["Finalization passes"]
    end
    
    Output["LLVM IR/Bitcode<br/>(.ll/.bc)"]
    
    Binary --> Disasm
    Disasm --> BNProg
    BNProg --> Proto
    Proto --> JSON
    
    JSON --> Decode
    Decode --> Parse
    
    Parse --> CreateTP
    Parse --> CreateMP
    Parse --> CreateCFP
    
    CreateTP --> InitLifter
    CreateMP --> InitLifter
    CreateCFP --> InitLifter
    
    InitLifter --> LiftLoop
    LiftLoop --> FuncLifter
    LiftLoop --> ValLifter
    
    FuncLifter --> Opt
    ValLifter --> Opt
    
    Opt --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    Phase3 --> Output
```

**Complete Decompilation Pipeline with Method and Function Names**

This diagram traces the complete flow from binary input to LLVM IR output, showing the specific methods and functions called at each stage.

**Sources:** [bin/Decompile/Main.cpp:79-276](), [python/anvill/binja/bnprogram.py](), [lib/Specification.cpp:318-373](), [lib/Optimize.cpp:105-273]()

---

## Key Data Structures

### FunctionDecl ([include/anvill/Declarations.h:185-216]())

```cpp
struct FunctionDecl : public CallableDecl {
  uint64_t address;                  // Function entry point
  uint64_t num_bytes_in_redzone;     // Redzone size
  bool lift_as_decl;                 // Lift as declaration only
  bool is_extern;                    // External function
  unordered_map<string, uint64_t> context_assignments;  // Entry context (e.g., ARM Thumb bit)
};
```

### CallableDecl ([include/anvill/Declarations.h:99-169]())

```cpp
struct CallableDecl {
  const remill::Arch *arch;
  shared_ptr<FunctionType> spec_type;
  llvm::FunctionType *type;
  
  ValueDecl return_address;          // Location of return address on entry
  const remill::Register *return_stack_pointer;
  int64_t return_stack_pointer_offset;
  
  vector<ParameterDecl> params;      // Parameter locations and types
  vector<ValueDecl> returns;         // Return value locations and types
  
  bool is_noreturn;
  bool is_variadic;
  llvm::CallingConv::ID calling_convention;
};
```

### VariableDecl ([include/anvill/Declarations.h:80-96]())

```cpp
struct VariableDecl {
  llvm::Type *type;
  TypeSpec spec_type;
  uint64_t address;
};
```

### ValueDecl ([include/anvill/Declarations.h:59-68]())

```cpp
struct ValueDecl {
  const remill::Register *reg;      // If in register
  const remill::Register *mem_reg;  // If in memory: base register
  int64_t mem_offset;                // If in memory: offset from base
  TypeSpec spec_type;
  llvm::Type *type;
};
```

**Sources:** [include/anvill/Declarations.h:59-216]()

---

## LifterOptions Configuration

The `LifterOptions` class ([include/anvill/Lifters.h:152-200]()) configures the lifting process:

```cpp
class LifterOptions {
public:
  const remill::Arch *arch;
  llvm::Module *module;
  const TypeProvider &type_provider;
  const ControlFlowProvider &control_flow_provider;
  const MemoryProvider &memory_provider;
  
  // State structure initialization
  StateStructureInitializationProcedure state_struct_init_procedure;
  
  // Stack frame recovery options
  StackFrameRecoveryOptions stack_frame_recovery_options;
  
  // Metadata names
  const char *pc_metadata_name;           // Annotate instructions with PC
  const char *entity_metadata_name;       // Annotate resolved entities
  
  // Control flags
  bool should_remove_anvill_pc;           // Remove __anvill_pc symbol
};
```

The `StackFrameRecoveryOptions` structure ([include/anvill/Lifters.h:100-149]()) controls stack frame analysis:

```cpp
class StackFrameRecoveryOptions {
public:
  StackFrameStructureInitializationProcedure stack_frame_struct_init_procedure;
  
  uint64_t stack_frame_lower_padding;     // Redzone size
  uint64_t stack_frame_higher_padding;    // Caller frame padding
  uint64_t max_stack_frame_size;          // Maximum frame size to consider
  unsigned stack_frame_word_size;         // Word size (0 = pointer size)
  
  const char *stack_offset_metadata_name; // Metadata for stack offsets
  
  bool stack_grows_down;                  // Stack growth direction
  bool stack_pointer_is_negative;         // SP sign (user vs kernel mode)
};
```

**Sources:** [include/anvill/Lifters.h:100-200]()

---

