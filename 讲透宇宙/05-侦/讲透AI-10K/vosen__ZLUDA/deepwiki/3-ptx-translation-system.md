<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 3 PTX Translation System · fetched 2026-11-19 -->

# PTX Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)

</details>



The PTX Translation System is ZLUDA's compilation pipeline that translates NVIDIA's PTX (Parallel Thread Execution) assembly language into AMD GPU-compatible LLVM IR and machine code. This system forms the core translation layer that enables CUDA applications to run on AMD hardware.

For information about the broader runtime system that loads and executes compiled PTX modules, see [Core Runtime Implementation](#5). For details on specific library implementations that use PTX, see [Library Emulation](#6).

## System Architecture

The PTX translation pipeline consists of four major components: parsing, transformation passes, LLVM code generation, and runtime library linkage.

```mermaid
graph TB
    subgraph "Input"
        PTXSource["PTX Source Code<br/>.ptx text or embedded"]
    end
    
    subgraph "Parser (ptx_parser crate)"
        Lexer["Token::lexer()<br/>logos-based tokenizer"]
        Parser["module parser<br/>winnow combinators"]
        AST["ast::Module<br/>Statement, Instruction"]
    end
    
    subgraph "Transformation Pipeline (ptx crate)"
        Pass1["normalize_identifiers"]
        Pass2["replace_known_functions"]
        Pass3["normalize_predicates"]
        Pass4["resolve_function_pointers"]
        Pass5["fix_special_registers"]
        Pass6["expand_operands"]
        Pass7["insert_post_saturation"]
        Pass8["deparamize_functions"]
        Pass9["replace_instructions_with_functions_fp_required"]
        Pass10["normalize_basic_blocks"]
        Pass11["remove_unreachable_basic_blocks"]
        Pass12["instruction_mode_to_global_mode"]
        Pass13["insert_explicit_load_store"]
        Pass14["insert_implicit_conversions"]
        Pass15["replace_instructions_with_functions"]
        Pass16["hoist_globals"]
    end
    
    subgraph "LLVM Backend"
        Emit["llvm::emit::run()<br/>ModuleEmitContext"]
        Attributes["llvm::attributes::run()"]
        Link["Link zluda_ptx_impl.bc"]
    end
    
    subgraph "Output"
        Module["Module<br/>llvm_ir + attributes_ir"]
        Binary["AMD GPU Binary<br/>ELF/code object"]
    end
    
    PTXSource --> Lexer
    Lexer --> Parser
    Parser --> AST
    
    AST --> Pass1 --> Pass2 --> Pass3 --> Pass4
    Pass4 --> Pass5 --> Pass6 --> Pass7 --> Pass8
    Pass8 --> Pass9 --> Pass10 --> Pass11 --> Pass12
    Pass12 --> Pass13 --> Pass14 --> Pass15 --> Pass16
    
    Pass16 --> Emit
    Pass16 --> Attributes
    Emit --> Link
    Attributes --> Link
    Link --> Module
    Module --> Binary
```

**Sources:** [ptx/src/pass/mod.rs:60-111]()

The pipeline is orchestrated by the `to_llvm_module` function which applies each transformation pass in sequence, with optional callbacks after each pass for debugging and profiling.

## Parser Implementation (ptx_parser)

The parser transforms raw PTX text into a typed Abstract Syntax Tree using a two-stage process: lexical analysis followed by syntax analysis. For details, see [PTX Parser and AST](#3.1).

### Lexer (Token Generation)

The lexer uses the `logos` crate to generate efficient tokenization code from token definitions. Key token types include:

| Token Type | Example | Purpose |
|------------|---------|---------|
| `Token::DotVersion` | `.version` | Directive keywords |
| `Token::Ident(&str)` | `%r0`, `func` | Identifiers |
| `Token::Decimal(&str)` | `42`, `0123` | Numeric literals |
| `Token::Hex(&str)` | `0x2A`, `0x2AU` | Hex literals |
| `Token::F32Hex(&str)` | `0f3F800000` | Float as hex bits |
| `Token::F64(&str)` | `3.14` | Float literals |

**Sources:** [ptx_parser/src/lib.rs:155-209]()

### Parser (AST Construction)

The parser uses `winnow` parser combinators to build the AST incrementally. The core data structure is `PtxParser`:

```mermaid
graph TB
    PtxParser["PtxParser<br/>Stateful&lt;tokens, PtxParserState&gt;"]
    State["PtxParserState<br/>- text: &str<br/>- errors: Vec&lt;PtxError&gt;<br/>- function_declarations: FxHashMap"]
    
    Combinators["Parser Combinators"]
    module["module parser"]
    directive["directive parser"]
    function["function parser"]
    instruction["instruction parser"]
    
    PtxParser --> State
    PtxParser --> Combinators
    Combinators --> module
    module --> directive
    directive --> function
    function --> instruction
```

**Sources:** [ptx_parser/src/lib.rs:108-122](), [ptx_parser/src/lib.rs:152-153]()

### AST Structure

The core AST types are organized hierarchically in `ptx_parser/src/ast.rs`. The `Instruction` enum is generated by a macro that provides automatic visitor support for traversing and transforming operands.

**Sources:** [ptx_parser/src/ast.rs:14-19](), [ptx_parser/src/ast.rs:21-34]()

## Transformation Passes

The transformation pipeline applies 16 sequential passes to normalize, optimize, and prepare PTX code for LLVM emission. Each pass operates on `Vec<Directive2<ast::Instruction<SpirvWord>, SpirvWord>>`. For a deep dive, see [Compiler Passes and Transformations](#3.2).

### Pass Execution Order

| Order | Pass Name | Primary Function |
|-------|-----------|------------------|
| 1 | `normalize_identifiers` | Convert string identifiers to numeric `SpirvWord` IDs |
| 5 | `fix_special_registers` | Replace special registers (`%tid`, `%ntid`, etc.) with calls |
| 7 | `insert_post_saturation` | Split saturating operations into operation + saturate |
| 12 | `instruction_mode_to_global_mode` | Compute global FP modes via control flow analysis |
| 15 | `replace_instructions_with_functions` | Replace complex instructions with runtime calls |

**Sources:** [ptx/src/pass/mod.rs:68-100](), [ptx/src/pass/insert_post_saturation.rs:4-7](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-118]()

### Key Pass: instruction_mode_to_global_mode

This pass computes global floating-point modes (denormal handling, rounding) via control flow analysis. PTX allows per-instruction modes, but LLVM/AMDGPU prefer global modes. It uses the **HiGHS** linear programming solver to minimize mode switches.

**Sources:** [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:11](), [ptx/Cargo.toml:22]()

### Key Pass: replace_instructions_with_functions

Certain PTX instructions (like `shfl.sync`) have no direct LLVM equivalent and are replaced with calls to the ZLUDA runtime library (`zluda_ptx_impl.bc`).

**Sources:** [ptx/src/pass/replace_instructions_with_functions.rs:105-175]()

## LLVM Code Generation

The LLVM backend transforms the normalized PTX AST into LLVM IR. For details, see [LLVM Code Generation](#3.3).

### Module Emission Context

```mermaid
graph TB
    ModuleEmitContext["ModuleEmitContext (ptx/src/pass/llvm/emit.rs)"]
    ModuleEmitContext --> EmitGlobal["emit_global()"]
    ModuleEmitContext --> EmitMethod["emit_method()"]
    
    EmitMethod --> MethodEmitContext["MethodEmitContext"]
    MethodEmitContext --> EmitStatement["emit_statement()"]
    EmitStatement --> EmitInstruction["emit_instruction()"]
```

**Sources:** [ptx/src/pass/llvm/emit.rs:86-107](), [ptx/src/pass/llvm/emit.rs:117-120]()

### Raw LLVM C API Usage

ZLUDA uses raw LLVM-C bindings (via `llvm_zluda`) rather than safe wrappers like Inkwell to avoid the overhead of complex type-checking logic for instruction builders.

**Sources:** [ptx/src/pass/llvm/emit.rs:1-19]()

## PTX Runtime Library (zluda_ptx_impl)

The runtime library, written in C++/HIP, provides implementations for special registers and complex instructions. For details, see [PTX Runtime Implementation](#3.4).

### Key Runtime Functions

Special register implementations use HIP/AMDGPU intrinsics:

| PTX Register | Runtime Function | HIP/AMDGPU Implementation |
|--------------|------------------|-------------------|
| `%tid` | `__zluda_ptx_impl_sreg_tid` | `__ockl_get_local_id` |
| `%laneid` | `__zluda_ptx_impl_sreg_laneid` | `__lane_id()` |
| `activemask` | `__zluda_ptx_impl_activemask` | `__builtin_amdgcn_read_exec_lo()` |

**Sources:** [ptx/lib/zluda_ptx_impl.cpp:92-101](), [ptx/lib/zluda_ptx_impl.cpp:121-124]()

## Testing Framework

ZLUDA includes a robust testing framework using the `test_ptx!` macro to compare ZLUDA/AMDGPU output against NVIDIA/CUDA baselines. For details, see [PTX Testing Framework](#3.5).

```mermaid
graph LR
    subgraph "Test Execution (ptx/src/test/spirv_run/mod.rs)"
        test_ptx["test_ptx! macro"]
        AMDGPU["[name]_amdgpu"]
        CUDA["[name]_cuda"]
        LLVM["[name]_llvm"]
    end
    
    test_ptx --> AMDGPU
    test_ptx --> CUDA
    test_ptx --> LLVM
    
    AMDGPU -->|test_hip_assert| HIP["HIP Runtime"]
    CUDA -->|test_cuda_assert| NV["CUDA Runtime"]
    LLVM -->|test_llvm_assert| IR["LLVM IR Comparison"]
```

**Sources:** [ptx/src/test/spirv_run/mod.rs:35-58]()

---

