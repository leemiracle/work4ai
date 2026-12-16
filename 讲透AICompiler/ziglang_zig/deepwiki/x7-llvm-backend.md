<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page LLVM Backend · fetched 2026-11-17 -->

# LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [src/Air.zig](src/Air.zig)
- [src/InternPool.zig](src/InternPool.zig)
- [src/Sema.zig](src/Sema.zig)
- [src/Type.zig](src/Type.zig)
- [src/Value.zig](src/Value.zig)
- [src/Zcu.zig](src/Zcu.zig)
- [src/Zcu/PerThread.zig](src/Zcu/PerThread.zig)
- [src/codegen.zig](src/codegen.zig)
- [src/codegen/c.zig](src/codegen/c.zig)
- [src/codegen/c/Type.zig](src/codegen/c/Type.zig)
- [src/codegen/llvm.zig](src/codegen/llvm.zig)
- [src/codegen/llvm/bindings.zig](src/codegen/llvm/bindings.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [src/zig_llvm.cpp](src/zig_llvm.cpp)
- [src/zig_llvm.h](src/zig_llvm.h)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)

</details>



## Purpose and Scope

The LLVM Backend transforms Zig's Analyzed Intermediate Representation (AIR) into machine code using the LLVM compiler infrastructure. This backend provides mature, production-quality code generation for all LLVM-supported target architectures with comprehensive optimization support.

This document covers the LLVM backend implementation, including AIR-to-LLVM-IR translation, type lowering, the C++ wrapper layer, and integration with LLVM's optimization and code emission facilities. For information about other backends (self-hosted x86_64, aarch64, etc.), see [Self-Hosted Backends](#2.6.2). For the C backend which generates portable C code, see [C Backend](#2.6.3).

## Architecture Overview

The LLVM backend sits in the compilation pipeline between semantic analysis and linking. It is selected when `use_llvm` is true in the compilation configuration and when the target has LLVM support.

```mermaid
graph TB
    subgraph "Semantic Analysis"
        AIR["AIR Instructions<br/>(Analyzed IR)"]
        LIVENESS["Liveness Analysis"]
    end
    
    subgraph "LLVM Backend Entry"
        CODEGEN_DISPATCH["codegen.generateFunction()"]
        LLVM_GEN["llvm.generate()"]
    end
    
    subgraph "LLVM Object State"
        OBJECT["Object<br/>builder: Builder<br/>type_map: TypeMap<br/>nav_map: NavMap<br/>debug_*"]
        BUILDER["Builder<br/>(LLVM IR Builder)"]
    end
    
    subgraph "C++ Wrapper Layer"
        ZIG_LLVM_CPP["zig_llvm.cpp<br/>C++ API Isolation"]
        LLVM_LIB["LLVM Libraries<br/>(libLLVM)"]
    end
    
    subgraph "LLVM Pipeline"
        MODULE["LLVMModule"]
        PASSES["Optimization Passes<br/>PassBuilder<br/>ModulePassManager"]
        CODEGEN_LLVM["LLVM CodeGen<br/>TargetMachine"]
        OBJ_FILE["Object File<br/>(.o)"]
    end
    
    AIR --> CODEGEN_DISPATCH
    LIVENESS --> CODEGEN_DISPATCH
    CODEGEN_DISPATCH --> LLVM_GEN
    
    LLVM_GEN --> OBJECT
    OBJECT --> BUILDER
    BUILDER --> ZIG_LLVM_CPP
    ZIG_LLVM_CPP --> LLVM_LIB
    
    LLVM_LIB --> MODULE
    MODULE --> PASSES
    PASSES --> CODEGEN_LLVM
    CODEGEN_LLVM --> OBJ_FILE
    
    style OBJECT fill:#f9f,stroke:#333,stroke-width:2px
    style ZIG_LLVM_CPP fill:#ff9,stroke:#333,stroke-width:2px
```

**Diagram: LLVM Backend Compilation Flow**

Sources: [src/codegen.zig:136-167](), [src/codegen/llvm.zig:1-40](), [src/zig_llvm.cpp:225-378]()

## Core Components

### Object Structure

The `Object` type in `codegen/llvm.zig` is the central data structure for LLVM code generation. It maintains all state needed to generate LLVM IR for a compilation unit.

```mermaid
graph TB
    subgraph "Object Core State"
        OBJECT["Object"]
        GPA["gpa: Allocator"]
        BUILDER["builder: Builder"]
        TARGET["target: *std.Target"]
    end
    
    subgraph "Type System"
        TYPE_MAP["type_map: TypeMap<br/>InternPool.Index → Builder.Type"]
        STRUCT_FIELD_MAP["struct_field_map<br/>ZigStructField → llvm_field_index"]
    end
    
    subgraph "Symbol Tables"
        NAV_MAP["nav_map<br/>Nav.Index → Global.Index"]
        UAV_MAP["uav_map<br/>Index → Global.Index"]
        ENUM_TAG_NAME["enum_tag_name_map<br/>enum_type → tag_name_fn"]
        NAMED_ENUM["named_enum_map<br/>enum_type → is_named_fn"]
    end
    
    subgraph "Debug Information"
        DEBUG_CU["debug_compile_unit"]
        DEBUG_FILE_MAP["debug_file_map<br/>File.Index → Metadata"]
        DEBUG_TYPE_MAP["debug_type_map<br/>Index → Metadata"]
        DEBUG_GLOBALS["debug_globals: []Metadata"]
        DEBUG_ENUMS["debug_enums: []Metadata"]
    end
    
    subgraph "Special Values"
        ERROR_NAME_TABLE["error_name_table<br/>Variable.Index"]
        NULL_OPT_USIZE["null_opt_usize<br/>Constant"]
        USED["used: []Constant<br/>@llvm.used values"]
    end
    
    OBJECT --> GPA
    OBJECT --> BUILDER
    OBJECT --> TARGET
    OBJECT --> TYPE_MAP
    OBJECT --> STRUCT_FIELD_MAP
    OBJECT --> NAV_MAP
    OBJECT --> UAV_MAP
    OBJECT --> ENUM_TAG_NAME
    OBJECT --> NAMED_ENUM
    OBJECT --> DEBUG_CU
    OBJECT --> DEBUG_FILE_MAP
    OBJECT --> DEBUG_TYPE_MAP
    OBJECT --> DEBUG_GLOBALS
    OBJECT --> DEBUG_ENUMS
    OBJECT --> ERROR_NAME_TABLE
    OBJECT --> NULL_OPT_USIZE
    OBJECT --> USED
```

**Diagram: Object Structure and Key Components**

The `Object.create()` function initializes this structure, setting up the LLVM builder, target triple, data layout, and debug compilation unit if not stripping debug information.

Sources: [src/codegen/llvm.zig:516-674](), [src/codegen/llvm.zig:584-673]()

### Builder API

The `Builder` type (from `std.zig.llvm.Builder`) provides a high-level interface to LLVM IR construction. It wraps LLVM's C API and provides type-safe operations for:

- Creating basic blocks and functions
- Emitting instructions (add, load, store, call, etc.)
- Building types (struct, array, vector, pointer)
- Managing metadata for debug information
- Defining global variables and constants

Sources: [src/codegen/llvm.zig:9](), [src/codegen/llvm.zig:518]()

## AIR to LLVM IR Translation

The core of the LLVM backend is the translation from AIR instructions to LLVM IR. Each AIR instruction is lowered to one or more LLVM instructions.

```mermaid
graph LR
    subgraph "AIR Instructions"
        AIR_ADD["add"]
        AIR_SUB["sub"]
        AIR_LOAD["load"]
        AIR_STORE["store"]
        AIR_CALL["call"]
        AIR_RET["ret"]
        AIR_ALLOC["alloc"]
        AIR_BLOCK["block"]
    end
    
    subgraph "DGLLVMFunction"
        DG["DGLLVMFunction<br/>object: *Object<br/>air: Air<br/>liveness: Liveness<br/>gpa: Allocator"]
        CONTEXT["context: Builder.Context"]
        BLOCKS["blocks: []Block"]
        ARGS["args: []Value"]
    end
    
    subgraph "LLVM IR Generation"
        LLVM_ADD["Builder.buildAdd()"]
        LLVM_SUB["Builder.buildSub()"]
        LLVM_LOAD["Builder.buildLoad()"]
        LLVM_STORE["Builder.buildStore()"]
        LLVM_CALL["Builder.buildCall()"]
        LLVM_RET["Builder.buildRet()"]
        LLVM_ALLOCA["Builder.buildAlloca()"]
        LLVM_BR["Builder.buildBr()"]
    end
    
    AIR_ADD --> DG
    AIR_SUB --> DG
    AIR_LOAD --> DG
    AIR_STORE --> DG
    AIR_CALL --> DG
    AIR_RET --> DG
    AIR_ALLOC --> DG
    AIR_BLOCK --> DG
    
    DG --> LLVM_ADD
    DG --> LLVM_SUB
    DG --> LLVM_LOAD
    DG --> LLVM_STORE
    DG --> LLVM_CALL
    DG --> LLVM_RET
    DG --> LLVM_ALLOCA
    DG --> LLVM_BR
```

**Diagram: AIR to LLVM IR Translation Path**

The `airXxx` methods in `codegen/llvm.zig` implement each AIR instruction. For example:

| AIR Instruction | Implementation Method | LLVM Operation |
|-----------------|----------------------|----------------|
| `add` | `airAdd()` | `buildAdd()` or `buildFAdd()` |
| `sub` | `airSub()` | `buildSub()` or `buildFSub()` |
| `mul` | `airMul()` | `buildMul()` or `buildFMul()` |
| `load` | `airLoad()` | `buildLoad()` |
| `store` | `airStore()` | `buildStore()` |
| `call` | `airCall()` | `buildCall()` |
| `ret` | `airRet()` | `buildRet()` |
| `alloc` | `airAlloc()` | `buildAlloca()` |

Sources: [src/codegen/llvm.zig:1300-3000]() (various `air*` functions)

## Type Lowering System

Zig types must be lowered to LLVM types. The `Object.type_map` maintains a cache of this mapping to avoid recomputing type representations.

```mermaid
graph TB
    subgraph "Zig Type System"
        ZIG_INT["Integer Types<br/>i8, u32, i128, etc."]
        ZIG_FLOAT["Float Types<br/>f16, f32, f64, f128"]
        ZIG_STRUCT["Struct Types<br/>packed, extern, normal"]
        ZIG_ARRAY["Array Types<br/>[N]T"]
        ZIG_PTR["Pointer Types<br/>*T, [*]T, []T"]
        ZIG_OPTIONAL["Optional Types<br/>?T"]
        ZIG_ERROR_UNION["Error Union<br/>E!T"]
        ZIG_ENUM["Enum Types"]
        ZIG_UNION["Union Types<br/>tagged, untagged"]
    end
    
    subgraph "Type Lowering"
        LOWER_TYPE["lowerType(ty)"]
        TYPE_MAP_LOOKUP["type_map.get(ty)"]
        COMPUTE_LLVM["computeLLVMType()"]
        TYPE_MAP_INSERT["type_map.put()"]
    end
    
    subgraph "LLVM Type System"
        LLVM_INT["IntType<br/>i1, i8, i16, i32, i64, i128"]
        LLVM_FLOAT["FloatType<br/>half, float, double, fp128"]
        LLVM_STRUCT["StructType<br/>named or literal"]
        LLVM_ARRAY["ArrayType<br/>[N x T]"]
        LLVM_PTR["PointerType<br/>ptr (opaque)"]
        LLVM_AGGREGATE["Aggregate<br/>{T1, T2, ...}"]
    end
    
    ZIG_INT --> LOWER_TYPE
    ZIG_FLOAT --> LOWER_TYPE
    ZIG_STRUCT --> LOWER_TYPE
    ZIG_ARRAY --> LOWER_TYPE
    ZIG_PTR --> LOWER_TYPE
    ZIG_OPTIONAL --> LOWER_TYPE
    ZIG_ERROR_UNION --> LOWER_TYPE
    ZIG_ENUM --> LOWER_TYPE
    ZIG_UNION --> LOWER_TYPE
    
    LOWER_TYPE --> TYPE_MAP_LOOKUP
    TYPE_MAP_LOOKUP -->|cache miss| COMPUTE_LLVM
    TYPE_MAP_LOOKUP -->|cache hit| LLVM_INT
    
    COMPUTE_LLVM --> TYPE_MAP_INSERT
    TYPE_MAP_INSERT --> LLVM_INT
    TYPE_MAP_INSERT --> LLVM_FLOAT
    TYPE_MAP_INSERT --> LLVM_STRUCT
    TYPE_MAP_INSERT --> LLVM_ARRAY
    TYPE_MAP_INSERT --> LLVM_PTR
    TYPE_MAP_INSERT --> LLVM_AGGREGATE
```

**Diagram: Type Lowering Process**

Key type lowering rules:

- **Integers**: Map directly to LLVM integer types (`i8`, `i32`, etc.). Large integers use LLVM's arbitrary precision integers.
- **Floats**: Map to LLVM floating-point types (`half`, `float`, `double`, `fp128`). `f80` is represented as `x86_fp80` on x86_64.
- **Structs**: Lowered to LLVM struct types. Packed structs use bitfields. Extern structs match C ABI layout.
- **Arrays**: Become LLVM array types `[N x T]`.
- **Pointers**: All pointer types lower to LLVM opaque pointers (`ptr`) in modern LLVM.
- **Optionals**: If pointer-like, use null representation. Otherwise, use `{payload, bool}` struct.
- **Error Unions**: Represented as `{error_int, payload}` or just `error_int` if payload is zero-sized.
- **Enums**: Lower to their integer tag type.
- **Unions**: Complex layout depending on whether tagged/untagged, packed/unpacked.

Sources: [src/codegen/llvm.zig:2000-3500]() (type lowering functions)

## Function Code Generation

Function code generation is the heart of the LLVM backend. The `DGLLVMFunction` type manages the state for lowering a single function's AIR to LLVM IR.

```mermaid
graph TB
    subgraph "Function Entry"
        GENERATE["generate(lf, pt, src_loc,<br/>func_index, air, liveness)"]
        CREATE_FN["createFunction()"]
        PARAMS["genFunctionParams()"]
    end
    
    subgraph "Basic Block Setup"
        ENTRY_BB["entry_bb: BasicBlock"]
        ALLOCA_BB["alloca_bb: BasicBlock<br/>(for allocas)"]
        USER_BB["First user block"]
    end
    
    subgraph "Instruction Lowering"
        GEN_BODY["genBody(air.instructions)"]
        AIR_INST["for each AIR inst"]
        RESOLVE_INST["resolveInst(ref)"]
        AIR_FN["airXxx() methods"]
        LLVM_BUILD["Builder operations"]
    end
    
    subgraph "Value Tracking"
        VALUE_MAP["value_map<br/>Air.Inst.Ref → Value"]
        LLVM_VALUES["LLVM Values<br/>(SSA form)"]
    end
    
    subgraph "Debug Info"
        DEBUG_SCOPE["createDebugScope()"]
        DEBUG_VARS["dbg.declare for locals"]
        DEBUG_LOCS["setDebugLocation()"]
    end
    
    subgraph "Function Completion"
        VERIFY["verifyFunction()"]
        RETURN["Return Function.Index"]
    end
    
    GENERATE --> CREATE_FN
    CREATE_FN --> PARAMS
    PARAMS --> ENTRY_BB
    ENTRY_BB --> ALLOCA_BB
    ALLOCA_BB --> USER_BB
    
    USER_BB --> GEN_BODY
    GEN_BODY --> AIR_INST
    AIR_INST --> RESOLVE_INST
    RESOLVE_INST --> VALUE_MAP
    AIR_INST --> AIR_FN
    AIR_FN --> LLVM_BUILD
    LLVM_BUILD --> LLVM_VALUES
    LLVM_VALUES --> VALUE_MAP
    
    CREATE_FN --> DEBUG_SCOPE
    AIR_FN --> DEBUG_VARS
    AIR_FN --> DEBUG_LOCS
    
    GEN_BODY --> VERIFY
    VERIFY --> RETURN
```

**Diagram: Function Code Generation Flow**

The function generation process:

1. **Function Declaration**: Create LLVM function with proper signature and linkage
2. **Parameter Setup**: Create LLVM parameters with correct types and attributes
3. **Block Creation**: Set up entry block and allocas block (for better optimization)
4. **Body Generation**: Walk AIR instructions in order, lowering each to LLVM IR
5. **Value Resolution**: Map AIR refs to LLVM values via `value_map`
6. **Debug Information**: Emit debug metadata for variables, scopes, and source locations
7. **Verification**: Run LLVM's function verifier to catch errors

Sources: [src/codegen/llvm.zig:1100-1300](), [src/codegen/llvm.zig:3500-4000]()

## C++ Wrapper Layer

To isolate C++ from the Zig codebase, all LLVM C++ API interaction goes through `zig_llvm.cpp`. This provides a C interface that Zig can call.

```mermaid
graph TB
    subgraph "Zig Side"
        LLVM_ZIG["codegen/llvm.zig<br/>Zig backend logic"]
        BINDINGS_ZIG["codegen/llvm/bindings.zig<br/>Zig wrapper types"]
        EXTERN_FN["extern fn calls"]
    end
    
    subgraph "C Interface Layer"
        ZIG_LLVM_H["zig_llvm.h<br/>C function declarations"]
        TYPES_H["C struct definitions<br/>ZigLLVMEmitOptions<br/>ZigLLVMCoverageOptions"]
    end
    
    subgraph "C++ Implementation"
        ZIG_LLVM_CPP["zig_llvm.cpp<br/>C++ API wrapper"]
        TARGET_MACHINE["ZigLLVMCreateTargetMachine"]
        EMIT_FILE["ZigLLVMTargetMachineEmitToFile"]
        OPTIMIZER["Pass pipeline setup"]
    end
    
    subgraph "LLVM C++ APIs"
        LLVM_TARGET["llvm::Target"]
        LLVM_TARGET_MACHINE["llvm::TargetMachine"]
        LLVM_MODULE["llvm::Module"]
        LLVM_PASS_BUILDER["llvm::PassBuilder"]
        LLVM_PASS_MANAGER["llvm::ModulePassManager"]
    end
    
    LLVM_ZIG --> BINDINGS_ZIG
    BINDINGS_ZIG --> EXTERN_FN
    EXTERN_FN --> ZIG_LLVM_H
    ZIG_LLVM_H --> TYPES_H
    
    TYPES_H --> ZIG_LLVM_CPP
    ZIG_LLVM_CPP --> TARGET_MACHINE
    ZIG_LLVM_CPP --> EMIT_FILE
    ZIG_LLVM_CPP --> OPTIMIZER
    
    TARGET_MACHINE --> LLVM_TARGET
    TARGET_MACHINE --> LLVM_TARGET_MACHINE
    EMIT_FILE --> LLVM_MODULE
    OPTIMIZER --> LLVM_PASS_BUILDER
    OPTIMIZER --> LLVM_PASS_MANAGER
```

**Diagram: C++ Wrapper Layer Architecture**

Key C++ wrapper functions:

| C Function | Purpose | LLVM C++ APIs Used |
|------------|---------|-------------------|
| `ZigLLVMCreateTargetMachine` | Create target machine with options | `Target::createTargetMachine()` |
| `ZigLLVMTargetMachineEmitToFile` | Run optimization and emit object file | `PassBuilder`, `ModulePassManager`, `TargetMachine::addPassesToEmitFile()` |
| `ZigLLVMSetOptBisectLimit` | Set optimization bisection limit | `OptBisect::setLimit()` |

Sources: [src/zig_llvm.cpp:80-164](), [src/zig_llvm.cpp:225-378](), [src/zig_llvm.h:1-150](), [src/codegen/llvm/bindings.zig:1-250]()

## Optimization Pipeline

After LLVM IR is generated, `ZigLLVMTargetMachineEmitToFile` runs LLVM's optimization passes and emits machine code.

```mermaid
graph TB
    subgraph "Emit Entry"
        EMIT_OPTIONS["ZigLLVMEmitOptions<br/>optimization level<br/>debug mode<br/>sanitizers<br/>output files"]
        EMIT_FN["ZigLLVMTargetMachineEmitToFile"]
    end
    
    subgraph "Pipeline Configuration"
        PIPELINE_OPTS["PipelineTuningOptions<br/>LoopUnrolling<br/>SLPVectorization<br/>LoopVectorization"]
        PASS_BUILDER["PassBuilder<br/>(target machine, opts)"]
    end
    
    subgraph "Analysis Managers"
        LOOP_AM["LoopAnalysisManager"]
        FUNCTION_AM["FunctionAnalysisManager"]
        CGSCC_AM["CGSCCAnalysisManager"]
        MODULE_AM["ModuleAnalysisManager"]
    end
    
    subgraph "Pass Registration"
        REGISTER_ANALYSES["registerXxxAnalyses()"]
        CROSS_REGISTER["crossRegisterProxies()"]
        REGISTER_CALLBACKS["registerPipelineEPCallback()"]
    end
    
    subgraph "Optimization Passes"
        VERIFIER_PASS["VerifierPass<br/>(assertions)"]
        DISCRIMINATOR["AddDiscriminatorsPass"]
        OPTIMIZER_EARLY["Early optimization EPs"]
        OPTIMIZER_LATE["Late optimization EPs"]
        SANITIZER_PASSES["SanitizerCoveragePass<br/>ThreadSanitizerPass"]
    end
    
    subgraph "Code Generation"
        MODULE_PM["ModulePassManager<br/>(runs all passes)"]
        TARGET_CODEGEN["TargetMachine codegen"]
        OUTPUT_FILES["Output files<br/>.o, .s, .bc, .ll"]
    end
    
    EMIT_OPTIONS --> EMIT_FN
    EMIT_FN --> PIPELINE_OPTS
    PIPELINE_OPTS --> PASS_BUILDER
    
    PASS_BUILDER --> LOOP_AM
    PASS_BUILDER --> FUNCTION_AM
    PASS_BUILDER --> CGSCC_AM
    PASS_BUILDER --> MODULE_AM
    
    PASS_BUILDER --> REGISTER_ANALYSES
    REGISTER_ANALYSES --> CROSS_REGISTER
    CROSS_REGISTER --> REGISTER_CALLBACKS
    
    REGISTER_CALLBACKS --> VERIFIER_PASS
    REGISTER_CALLBACKS --> DISCRIMINATOR
    REGISTER_CALLBACKS --> OPTIMIZER_EARLY
    REGISTER_CALLBACKS --> OPTIMIZER_LATE
    REGISTER_CALLBACKS --> SANITIZER_PASSES
    
    VERIFIER_PASS --> MODULE_PM
    DISCRIMINATOR --> MODULE_PM
    OPTIMIZER_EARLY --> MODULE_PM
    OPTIMIZER_LATE --> MODULE_PM
    SANITIZER_PASSES --> MODULE_PM
    
    MODULE_PM --> TARGET_CODEGEN
    TARGET_CODEGEN --> OUTPUT_FILES
```

**Diagram: LLVM Optimization and Emission Pipeline**

The optimization pipeline is configured based on compilation settings:

- **Debug Mode**: Minimal optimization, verifier passes enabled
- **Release Modes**: Full optimization with loop unrolling, vectorization, inlining
- **Sanitizers**: Thread sanitizer and coverage instrumentation added at appropriate extension points
- **LTO**: Thin or full LTO passes added for link-time optimization

Extension points (EPs) allow custom pass insertion:
- `PipelineStartEP`: Verifier and discriminators
- `OptimizerEarlyEP`: Early sanitizer instrumentation (debug mode)
- `OptimizerLastEP`: Late sanitizer instrumentation (release mode), final verifier

Sources: [src/zig_llvm.cpp:284-378]()

## Target Configuration

The LLVM backend must configure the target triple, data layout, CPU features, and ABI to match Zig's target specification.

```mermaid
graph LR
    subgraph "Zig Target Spec"
        ZIG_TARGET["std.Target<br/>cpu.arch<br/>os.tag<br/>abi<br/>cpu.features"]
    end
    
    subgraph "LLVM Target String"
        TARGET_TRIPLE["targetTriple()<br/>arch-vendor-os-abi"]
        DATA_LAYOUT["dataLayout()<br/>endian, pointer size,<br/>alignment specs"]
        CPU_FEATURES["CPU + Features<br/>target_cpu<br/>+feature1,-feature2"]
    end
    
    subgraph "LLVM Target Machine"
        GET_TARGET["LLVMGetTargetFromTriple"]
        CREATE_TM["ZigLLVMCreateTargetMachine"]
        TARGET_MACHINE["LLVMTargetMachine<br/>optimization level<br/>reloc model<br/>code model"]
    end
    
    subgraph "Configuration Options"
        FLOAT_ABI["FloatABI<br/>soft, hard, default"]
        FUNCTION_SECTIONS["FunctionSections<br/>DataSections"]
        EMULATED_TLS["EmulatedTLS"]
        ABI_NAME["ABIName<br/>(MCOptions)"]
    end
    
    ZIG_TARGET --> TARGET_TRIPLE
    ZIG_TARGET --> DATA_LAYOUT
    ZIG_TARGET --> CPU_FEATURES
    
    TARGET_TRIPLE --> GET_TARGET
    GET_TARGET --> CREATE_TM
    CPU_FEATURES --> CREATE_TM
    DATA_LAYOUT --> CREATE_TM
    
    FLOAT_ABI --> CREATE_TM
    FUNCTION_SECTIONS --> CREATE_TM
    EMULATED_TLS --> CREATE_TM
    ABI_NAME --> CREATE_TM
    
    CREATE_TM --> TARGET_MACHINE
```

**Diagram: Target Configuration Flow**

### Target Triple Format

The target triple is constructed by `targetTriple()` in the format:
```
<arch>[sub-arch]-<vendor>-<os>[version]-<abi>[version]
```

Examples:
- `x86_64-unknown-linux-gnu`
- `aarch64-apple-macosx13.0.0`
- `wasm32-unknown-wasi`
- `riscv64-unknown-none-elf`

### Data Layout Specification

The data layout string specifies target properties:
- Endianness: `e` (little) or `E` (big)
- Pointer size and alignment: `p:64:64` (64-bit pointers, 64-bit aligned)
- Integer alignments: `i64:64` (64-bit ints are 64-bit aligned)
- Native integer widths: `n32:64` (32 and 64-bit operations are native)
- Stack alignment: `S128` (stack is 128-bit aligned)

Sources: [src/codegen/llvm.zig:55-321](), [src/codegen/llvm.zig:333-490]()

## Symbol Resolution

The LLVM backend maintains mappings from Zig semantic constructs to LLVM globals and functions.

```mermaid
graph TB
    subgraph "Zig Symbol Space"
        NAV["InternPool.Nav<br/>(Named Value)"]
        UAV["InternPool.Index<br/>(Unnamed Anonymous Value)"]
        FUNC["Function"]
        GLOBAL_VAR["Global Variable"]
        ENUM_TYPE["Enum Type"]
    end
    
    subgraph "Symbol Maps in Object"
        NAV_MAP["nav_map<br/>Nav.Index → Global.Index"]
        UAV_MAP["uav_map<br/>Index → Global.Index"]
        ENUM_TAG_MAP["enum_tag_name_map<br/>enum_type → tag_name_fn"]
        NAMED_ENUM_MAP["named_enum_map<br/>enum_type → is_named_fn"]
    end
    
    subgraph "LLVM Symbol Space"
        LLVM_FUNCTION["Builder.Function<br/>LLVM function"]
        LLVM_GLOBAL["Builder.Global<br/>LLVM global variable"]
        LLVM_CONSTANT["Builder.Constant<br/>LLVM constant"]
    end
    
    subgraph "Special Tables"
        ERROR_TABLE["error_name_table<br/>Global error set names"]
        USED_LIST["used: []Constant<br/>@llvm.used array"]
    end
    
    NAV --> NAV_MAP
    UAV --> UAV_MAP
    ENUM_TYPE --> ENUM_TAG_MAP
    ENUM_TYPE --> NAMED_ENUM_MAP
    
    NAV_MAP --> LLVM_FUNCTION
    NAV_MAP --> LLVM_GLOBAL
    UAV_MAP --> LLVM_GLOBAL
    UAV_MAP --> LLVM_CONSTANT
    
    ENUM_TAG_MAP --> LLVM_FUNCTION
    NAMED_ENUM_MAP --> LLVM_FUNCTION
    
    ERROR_TABLE --> LLVM_GLOBAL
    USED_LIST --> LLVM_CONSTANT
```

**Diagram: Symbol Resolution Maps**

Key symbol resolution functions:

| Function | Purpose |
|----------|---------|
| `resolveNav()` | Get or create LLVM global for a Nav |
| `resolveUav()` | Get or create LLVM constant for unnamed value |
| `genErrorNameTable()` | Generate global error name table |
| `genTagNameFunction()` | Generate enum tag name function |

The `@llvm.used` array prevents the linker from removing symbols that appear unused but are actually used through reflection or runtime mechanisms.

Sources: [src/codegen/llvm.zig:534-546](), [src/codegen/llvm.zig:693-742]()

## Debug Information Generation

When not stripping debug information, the LLVM backend emits DWARF debug metadata alongside the IR.

```mermaid
graph TB
    subgraph "Debug Context Setup"
        DEBUG_CU["debug_compile_unit<br/>DICompileUnit"]
        DEBUG_FILE["debug_file_map<br/>File → DIFile"]
        DEBUG_TYPE["debug_type_map<br/>Type → DIType"]
    end
    
    subgraph "Debug Metadata Creation"
        CREATE_FILE["debugFile(filename, dir)"]
        CREATE_TYPE["debugType(ty)"]
        CREATE_SCOPE["debugScope(nav)"]
        CREATE_SUBPROGRAM["debugSubprogram(func)"]
    end
    
    subgraph "Variable Debug Info"
        DEBUG_VAR["debugLocalVariable(name, ty)"]
        DEBUG_DECLARE["dbg.declare(alloca, var_info)"]
        DEBUG_VALUE["dbg.value(value, var_info)"]
    end
    
    subgraph "Source Location Tracking"
        DEBUG_LOC["setDebugLocation(line, col)"]
        SCOPE_STACK["Lexical scope stack"]
    end
    
    subgraph "DWARF Emission"
        DEBUG_GLOBALS_FWD["debug_globals_fwd_ref"]
        DEBUG_ENUMS_FWD["debug_enums_fwd_ref"]
        DEBUG_GLOBALS_LIST["debug_globals: []Metadata"]
        DEBUG_ENUMS_LIST["debug_enums: []Metadata"]
        FINALIZE["finalizeDebugInfo()"]
    end
    
    DEBUG_CU --> CREATE_FILE
    CREATE_FILE --> DEBUG_FILE
    
    DEBUG_FILE --> CREATE_TYPE
    CREATE_TYPE --> DEBUG_TYPE
    
    DEBUG_FILE --> CREATE_SCOPE
    CREATE_SCOPE --> CREATE_SUBPROGRAM
    
    CREATE_SUBPROGRAM --> DEBUG_VAR
    DEBUG_VAR --> DEBUG_DECLARE
    DEBUG_VAR --> DEBUG_VALUE
    
    CREATE_SUBPROGRAM --> DEBUG_LOC
    DEBUG_LOC --> SCOPE_STACK
    
    DEBUG_TYPE --> DEBUG_GLOBALS_FWD
    DEBUG_TYPE --> DEBUG_ENUMS_FWD
    DEBUG_GLOBALS_FWD --> DEBUG_GLOBALS_LIST
    DEBUG_ENUMS_FWD --> DEBUG_ENUMS_LIST
    DEBUG_GLOBALS_LIST --> FINALIZE
    DEBUG_ENUMS_LIST --> FINALIZE
```

**Diagram: Debug Information Generation Flow**

Debug metadata is created using LLVM's DIBuilder API:

- **Compile Unit**: Top-level debug context with producer string (zig version), language (DW_LANG_C99), and file
- **Files**: Each source file gets a DIFile with absolute path
- **Types**: DITypes represent Zig types in DWARF
- **Functions**: DISubprograms describe functions with parameter and local variable info
- **Scopes**: Lexical scopes for blocks and nested functions
- **Locations**: Line/column info attached to instructions

The forward references (`debug_globals_fwd_ref`, `debug_enums_fwd_ref`) are resolved at the end of compilation to populate the compile unit's global variable and enum lists.

Sources: [src/codegen/llvm.zig:600-648](), [src/codegen/llvm.zig:520-532]()

## Integration with Compilation Pipeline

The LLVM backend integrates with the broader Zig compilation system through well-defined interfaces.

```mermaid
graph TB
    subgraph "Compilation Object"
        COMP["Compilation<br/>config.use_llvm = true"]
        ZCU["Zcu<br/>llvm_object: ?LlvmObject"]
    end
    
    subgraph "Backend Selection"
        TARGET_UTIL["target_util.zigBackend()"]
        CHECK_LLVM["hasLlvmSupport(target)"]
        USE_LLVM_FLAG["config.use_llvm"]
    end
    
    subgraph "Object Creation"
        LLVM_CREATE["LlvmObject.create(arena, comp)"]
        BUILDER_INIT["Builder.init()"]
        DEBUG_SETUP["Setup debug compile unit"]
    end
    
    subgraph "Code Generation"
        CODEGEN_GENERATE["codegen.generateFunction()"]
        LLVM_GENERATE["llvm.generate()"]
        DG_FUNCTION["DGLLVMFunction.gen()"]
    end
    
    subgraph "Optimization & Emission"
        UPDATE_ZCU["Zcu.updateZcuModule()"]
        FLUSH_EMISSIONS["flushEmissions()"]
        EMIT_TO_FILE["ZigLLVMTargetMachineEmitToFile"]
        WRITE_OBJ["Write object file"]
    end
    
    subgraph "Linking"
        LINK_FILE["link.File.flush()"]
        LLD_LINK["LLD linking"]
        FINAL_BINARY["Final executable/library"]
    end
    
    COMP --> ZCU
    COMP --> TARGET_UTIL
    TARGET_UTIL --> CHECK_LLVM
    TARGET_UTIL --> USE_LLVM_FLAG
    
    CHECK_LLVM -->|supported| LLVM_CREATE
    USE_LLVM_FLAG -->|true| LLVM_CREATE
    LLVM_CREATE --> BUILDER_INIT
    BUILDER_INIT --> DEBUG_SETUP
    DEBUG_SETUP --> ZCU
    
    ZCU --> CODEGEN_GENERATE
    CODEGEN_GENERATE --> LLVM_GENERATE
    LLVM_GENERATE --> DG_FUNCTION
    
    DG_FUNCTION --> UPDATE_ZCU
    UPDATE_ZCU --> FLUSH_EMISSIONS
    FLUSH_EMISSIONS --> EMIT_TO_FILE
    EMIT_TO_FILE --> WRITE_OBJ
    
    WRITE_OBJ --> LINK_FILE
    LINK_FILE --> LLD_LINK
    LLD_LINK --> FINAL_BINARY
```

**Diagram: LLVM Backend Integration with Compilation Pipeline**

Key integration points:

1. **Backend Selection**: `target_util.zigBackend()` determines whether to use LLVM based on target support and `use_llvm` flag
2. **Object Initialization**: `LlvmObject.create()` is called once per compilation to set up the LLVM module
3. **Function Generation**: Each function's AIR is lowered to LLVM IR via `codegen.generateFunction()`
4. **Module Finalization**: After all functions are generated, `updateZcuModule()` resolves forward references
5. **Emission**: `flushEmissions()` triggers LLVM optimization and object file generation
6. **Linking**: Generated object files are passed to the linker (LLD or system linker)

Sources: [src/codegen.zig:67-86](), [src/codegen/llvm.zig:584-673](), [src/Zcu.zig:60-62]()

## Feature Legalization

Some Zig IR features are not supported by LLVM and must be legalized (expanded into equivalent supported operations) before reaching the backend.

```mermaid
graph LR
    subgraph "Zig AIR Features"
        PACKED_LOAD["packed_load"]
        PACKED_STORE["packed_store"]
        INT_FROM_FLOAT["int_from_float_safe"]
        SAFE_ARITH["add_safe, sub_safe, mul_safe"]
    end
    
    subgraph "Legalization"
        LEGALIZE_FEATURES["legalizeFeatures()"]
        FEATURE_SET["Air.Legalize.Features"]
        EXPAND_FLAGS["expand_packed_load<br/>expand_int_from_float_safe<br/>expand_add_safe"]
    end
    
    subgraph "Legalized AIR"
        SHIFT_AND_MASK["Shift + mask operations"]
        RUNTIME_CHECKS["Overflow detection + trap"]
        NATIVE_OPS["Native LLVM operations"]
    end
    
    PACKED_LOAD --> LEGALIZE_FEATURES
    PACKED_STORE --> LEGALIZE_FEATURES
    INT_FROM_FLOAT --> LEGALIZE_FEATURES
    SAFE_ARITH --> LEGALIZE_FEATURES
    
    LEGALIZE_FEATURES --> FEATURE_SET
    FEATURE_SET --> EXPAND_FLAGS
    
    EXPAND_FLAGS --> SHIFT_AND_MASK
    EXPAND_FLAGS --> RUNTIME_CHECKS
    EXPAND_FLAGS --> NATIVE_OPS
```

**Diagram: Feature Legalization for LLVM**

The `legalizeFeatures()` function returns a set of flags indicating which AIR features need expansion:

- `expand_int_from_float_safe`: Convert float-to-int with overflow checking into sequence of comparisons
- `expand_int_from_float_optimized_safe`: Similar, but allows optimized float operations
- `expand_packed_load`: Expand packed struct loads into shift/mask operations
- `expand_packed_store`: Expand packed struct stores into read-modify-write sequences

Sources: [src/codegen/llvm.zig:40-45](), [src/codegen.zig:67-86]()

## Summary

The LLVM backend is a mature, feature-complete code generation backend that leverages LLVM's extensive optimization and target support infrastructure. Key characteristics:

- **Isolation**: C++ is isolated in `zig_llvm.cpp`; the rest of the compiler remains C++-free
- **Type Safety**: Zig wrapper types in `bindings.zig` provide type-safe access to LLVM C API
- **Performance**: Full LLVM optimization pipeline with configurable passes
- **Target Coverage**: Supports all LLVM-supported architectures (x86, ARM, RISC-V, WebAssembly, etc.)
- **Debug Information**: Complete DWARF debug info generation
- **ABI Compliance**: Correct target configuration ensures ABI compatibility

The backend transforms AIR to LLVM IR, which is then optimized and lowered to machine code by LLVM's battle-tested code generation infrastructure.

Sources: [src/codegen/llvm.zig:1-50](), [src/zig_llvm.cpp:1-80](), [src/codegen.zig:50-65]()

---

