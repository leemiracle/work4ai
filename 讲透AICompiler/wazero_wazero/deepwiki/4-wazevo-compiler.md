<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 4 Wazevo Compiler · fetched 2026-11-17 -->

# Wazevo Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/backend_test.go](internal/engine/wazevo/backend/backend_test.go)
- [internal/engine/wazevo/backend/isa/arm64/instr.go](internal/engine/wazevo/backend/isa/arm64/instr.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go](internal/engine/wazevo/backend/isa/arm64/lower_instr.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/frontend_test.go](internal/engine/wazevo/frontend/frontend_test.go)
- [internal/engine/wazevo/frontend/lower.go](internal/engine/wazevo/frontend/lower.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/ssa/instructions.go](internal/engine/wazevo/ssa/instructions.go)
- [internal/engine/wazevo/testcases/testcases.go](internal/engine/wazevo/testcases/testcases.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)

</details>



## Purpose and Scope

The Wazevo compiler is wazero's high-performance ahead-of-time (AOT) compilation engine that translates WebAssembly (Wasm) bytecode into native machine code targeting ARM64 and AMD64 architectures. This page presents an architectural overview of Wazevo, including its major components, compilation stages, and its integration with the wazero runtime system.

Wazevo achieves significant speedups over interpretation by using a multi-stage compilation model: WebAssembly bytecode is lowered to a Static Single Assignment (SSA) intermediate representation, optimized through various passes, then transformed into architecture-specific machine instructions with register allocation and finally encoded into executable memory.

For detailed exploration of individual compilation stages and backend implementations, consult the respective child pages such as [Compilation Pipeline](#4.1) and [ARM64 Backend](#4.5).

Sources: [internal/engine/wazevo/engine.go:1-131](), [internal/engine/wazevo/frontend/lower.go:17-177](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124]()

---

## Architecture Overview

The Wazevo compiler and runtime system are composed of distinct layers that separate concerns such as runtime management, compilation, and architecture-specific machine code generation. The following diagram outlines the core components and their relationships:

```mermaid
graph TB
    subgraph "Runtime Layer"
        Engine["engine<br/>(wazevo.engine)"]
        Store["wasm.Store<br/>(module registry)"]
    end
    
    subgraph "Compiled Module"
        CompiledModule["compiledModule<br/>(wazevo.compiledModule)"]
        Executables["executables<br/>(machine code + metadata)"]
        FunctionOffsets["functionOffsets []int"]
        SourceMap["sourceMap<br/>(debug info)"]
    end
    
    subgraph "Compilation Components"
        Frontend["frontend.Compiler<br/>(Wasm → SSA)"]
        SSABuilder["ssa.Builder<br/>(IR construction)"]
        Backend["backend.Compiler<br/>(SSA → Machine)"]
        Machine["backend.Machine<br/>(ISA-specific)"]
    end
    
    subgraph "Machine Implementations"
        ARM64["arm64.machine"]
        AMD64["amd64.machine"]
    end
    
    subgraph "Instance Layer"
        ModuleEngine["moduleEngine<br/>(wazevo.moduleEngine)"]
        CallEngine["callEngine<br/>(wazevo.callEngine)"]
        ExecCtx["executionContext<br/>(wazevoapi.ExecutionContext)"]
    end
    
    Engine --> CompiledModule
    CompiledModule --> Executables
    CompiledModule --> FunctionOffsets
    CompiledModule --> SourceMap
    
    Engine --> Frontend
    Frontend --> SSABuilder
    Engine --> Backend
    Backend --> Machine
    
    Machine --> ARM64
    Machine --> AMD64
    
    Store --> ModuleEngine
    ModuleEngine --> CompiledModule
    ModuleEngine --> CallEngine
    CallEngine --> ExecCtx
    CallEngine --> Executables
    
    style Engine fill:#e1f5ff
    style CompiledModule fill:#c8e6c9
    style Frontend fill:#fff4e1
    style CallEngine fill:#ffe1e1
```

### Layered Breakdown

| Layer                  | Key Types                                 | Responsibilities                                     |
|------------------------|-------------------------------------------|----------------------------------------------------|
| **Engine Layer**       | `engine`, `compiledModule`                 | Module compilation, caching, lifecycle management  |
| **Compilation Layer**  | `frontend.Compiler`, `ssa.Builder`, `backend.Compiler`, `backend.Machine` | Multi-stage compilation from Wasm to machine code |
| **ISA Backends**       | `arm64.machine`, `amd64.machine`           | Architecture-specific instruction selection & encoding |
| **Execution Layer**    | `moduleEngine`, `callEngine`, `executionContext` | Running compiled code, stack handling, host interop |

This modular architecture enables clean separation between platform-agnostic compilation logic and ISA-specific lowering, while tightly integrating with the runtime and instance layers for function execution.

Sources: [internal/engine/wazevo/engine.go:27-103](), [internal/engine/wazevo/module_engine.go:13-43](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Compilation Flow

The compilation process from Wasm bytecode to native executable involves several stages as illustrated below:

```mermaid
graph LR
    subgraph "Input"
        WasmModule["wasm.Module<br/>(validated Wasm bytecode)"]
    end
    
    subgraph "Stage 1: Frontend"
        FrontendInit["frontend.Compiler.Init()"]
        LowerToSSA["frontend.Compiler.LowerToSSA()"]
        SSAOutput["ssa.Builder<br/>(SSA IR)"]
    end
    
    subgraph "Stage 2: Optimization"
        RunPasses["ssa.Builder.RunPasses()"]
        DCE["Dead Code Elimination"]
        PHI["Redundant PHI Removal"]
        Layout["Block Layout Optimization"]
    end
    
    subgraph "Stage 3: Backend"
        BackendInit["backend.Compiler.Init()"]
        LowerSSA["machine.LowerInstr() (ISA lowering)"]
        RegAlloc["Register Allocation"]
        Finalize["machine.Encode() (machine code emission)"]
    end
    
    subgraph "Output"
        Executable["[]byte<br/>(RX executable memory)"]
        Relocations["Relocation Info"]
    end
    
    WasmModule --> FrontendInit
    FrontendInit --> LowerToSSA
    LowerToSSA --> SSAOutput
    
    SSAOutput --> RunPasses
    RunPasses --> DCE
    DCE --> PHI
    PHI --> Layout
    
    Layout --> BackendInit
    BackendInit --> LowerSSA
    LowerSSA --> RegAlloc
    RegAlloc --> Finalize
    
    Finalize --> Executable
    Finalize --> Relocations
    
    style SSAOutput fill:#fff4e1
    style RegAlloc fill:#ffe1e1
    style Executable fill:#c8e6c9
```

### Stage Summaries

- **Frontend: WebAssembly to SSA**  
  The frontend component (`frontend.Compiler`) parses and validates Wasm bytecode. It then lowers Wasm instructions into an SSA-based intermediate representation (`ssa.Builder`) where operations are explicit and control flow is formed by basic blocks.

- **Optimization Passes**  
  The SSA IR undergoes several optimization passes to remove dead instructions, eliminate redundant PHI-nodes, and optimize basic block layout for performance.

- **Backend: SSA to Machine Code**  
  The backend compiler (`backend.Compiler`) lowers SSA instructions to machine-specific instructions using the `backend.Machine` abstraction for instruction selection. Register allocation assigns physical registers, and the backend encodes machine instructions into executable memory.

This pipeline enables high-performance native code generation while maintaining modularity through SSA and separation of frontend/backend responsibilities.

Sources: [internal/engine/wazevo/engine.go:216-381](), [internal/engine/wazevo/engine.go:475-510]()

---

## Key Components

### Engine and Module Management

The `engine` struct implements the `wasm.Engine` interface and orchestrates module compilation and caching:

```go
type engine struct {
    compiledModules map[wasm.ModuleID]*compiledModuleWithCount
    sortedCompiledModules []*compiledModule
    sharedFunctions *sharedFunctions
    machine backend.Machine
    be backend.Compiler
    // ...
}
```

- **Module Caching:** Compiled modules are cached keyed by their `ModuleID`, with reference counting for reuse.
- **Shared Functions:** Built-in runtime functions (e.g., memory grow, table grow) are compiled once and shared across modules.
- **Backend Machine:** The selected architecture backend (`arm64.machine` or `amd64.machine`) performs instruction selection and encoding.

The `compiledModule` encapsulates a fully compiled WebAssembly module:

```go
type compiledModule struct {
    *executables
    functionOffsets []int
    offsets wazevoapi.ModuleContextOffsetData
    sourceMap sourceMap
}
```

Key contents include:
- **executable:** The raw bytes of the machine code.
- **functionOffsets:** Byte offsets to each function's machine code within the executable.
- **entryPreambles:** Signature-based function entry code.
- **sourceMap:** Mapping from machine code back to Wasm source offsets for debugging.

Sources: [internal/engine/wazevo/engine.go:32-48](), [internal/engine/wazevo/engine.go:79-96]()

### Compilation Components

The compilation pipeline uses:

| Component      | Type                    | Role                              |
|----------------|-------------------------|----------------------------------|
| Frontend       | `frontend.Compiler`     | Lowers Wasm bytecode to SSA IR   |
| SSA Builder    | `ssa.Builder`           | SSA IR construction and optimization |
| Backend        | `backend.Compiler`      | Lowers SSA IR to machine instructions |

The frontend maintains a `loweringState` to track value stacks and control flow frames while converting Wasm to SSA:

```go
type loweringState struct {
    values           []ssa.Value      // Virtual Wasm operand stack
    controlFrames    []controlFrame   // Block/loop/if nesting control flow states
    unreachable      bool             // If currently in unreachable code region
    pc               int              // Current bytecode offset
}
```

Sources: [internal/engine/wazevo/frontend/frontend.go:13-31](), [internal/engine/wazevo/frontend/lower.go:17-177]()

### Execution Context and Call Engine

Wazevo's `executionContext` bridges Go code and native Wasm calls, storing information like exit codes, stack pointers, and function trampolines:

```go
type executionContext struct {
    exitCode wazevoapi.ExitCode
    callerModuleContextPtr *byte
    originalFramePointer uintptr
    originalStackPointer uintptr
    goReturnAddress uintptr
    stackBottomPtr *byte
    goCallReturnAddress *byte
    stackPointerBeforeGoCall *byte
    // ...
}
```

The `callEngine` wraps individual functions and manages stack frame allocation, execution, and host interop:

```go
type callEngine struct {
    stack              []byte           // Function call stack frame
    stackTop           uintptr          // Aligned stack pointer top
    executable         *byte            // Function entry native pointer
    preambleExecutable *byte            // Entry preamble for this function signature
    parent             *moduleEngine    // Owning module engine
    indexInModule      wasm.Index       // Function index within module
}
```

Sources: [internal/engine/wazevo/wazevoapi/api.go:23-75](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Compilation Process Detail

### Module Compilation Entry Point

Module compilation is initiated through `engine.CompileModule()`, summarized below:

```mermaid
flowchart TD
    Start["engine.CompileModule()"] --> CheckCache["Check compiledModules cache"]
    CheckCache -->|Cache hit| Return["Return cached module"]
    CheckCache -->|Cache miss| IsHost{"module.IsHostModule?"}
    
    IsHost -->|Yes| CompileHost["compileHostModule()"]
    IsHost -->|No| CompileWasm["compileModule()"]
    
    CompileWasm --> CreateFE["Create frontend.Compiler"]
    CreateFE --> CreateBE["Create backend.Compiler + machine"]
    CreateBE --> CompileFuncs["Compile each function"]
    
    CompileFuncs --> Allocate["Allocate executable memory (platform.MmapCodeSegment)"]
    Allocate --> Resolve["Resolve relocations"]
    Resolve --> MprotectRX["Set RX permissions (platform.MprotectRX)"]
    MprotectRX --> Cache["Cache compiled module"]
    Cache --> Return
    
    CompileHost --> Return
    
    style CompileWasm fill:#fff4e1
    style Allocate fill:#c8e6c9
    style MprotectRX fill:#c8e6c9
```

Per-function compilation involves:
- Lowering Wasm to SSA (frontend)
- SSA optimizations
- Lowering SSA to machine code (backend)
- Register allocation
- Encoding and finalizing machine code

Sources: [internal/engine/wazevo/engine.go:133-178](), [internal/engine/wazevo/engine.go:216-381]()

### Function Relocation and Trampolines

Relocation info tracks call sites inside compiled functions and their targets. The `engineRelocator` records this information and resolves it after code emission:

```go
type engineRelocator struct {
    bodies [][]byte                 // Machine code for each function
    refToBinaryOffset []int          // Maps function indices to code offsets
    rels []backend.RelocationInfo    // Pending relocations (call instruction sites)
    callTrampolineIslandOffsets []int // Offsets for trampoline islands
}
```

To handle calls beyond the immediate branch range, Wazevo inserts "call trampoline islands" at intervals. This enables calls to jump to trampolines which eventually jump to the final target, avoiding branch range limitations.

Key steps:
- Compile functions with placeholder call offsets
- Layout functions sequentially in executable memory with padding
- Insert trampoline islands at fixed intervals per `machine.CallTrampolineIslandInfo()`
- Patch call sites with correct PC-relative offsets referencing trampolines or functions

Sources: [internal/engine/wazevo/engine.go:395-473]()

### Parallel Compilation

Wazevo optionally compiles functions in parallel when multiple workers are requested:

```go
compiledFuncs := make([]compiledFunc, len(module.CodeSection))
var count atomic.Uint32
ctx, cancel := context.WithCancelCause(ctx)
var wg sync.WaitGroup

for w := 0; w < workers; w++ {
    go func() {
        machine := newMachine()
        ssaBuilder := ssa.NewBuilder()
        be := backend.NewCompiler(ctx, machine, ssaBuilder)
        fe := frontend.NewFrontendCompiler(...)
        for {
            i := int(count.Add(1)) - 1
            if i >= len(module.CodeSection) {
                break
            }
            compiledFuncs[i] = compileLocalWasmFunction(ctx, i, fe, be, machine, module)
        }
    }()
}
wg.Wait()
```

Functions are compiled in any order; results are sorted before relocation to ensure deterministic code layout. This yields significant speedups for large Wasm modules.

Sources: [internal/engine/wazevo/engine.go:272-349]()

---

## Memory Layout

The compiled executable memory consists of:

| Section           | Description                               | Alignment      |
|-------------------|-------------------------------------------|----------------|
| **Function Code** | Machine code for each Wasm local function | 16-byte aligned |
| **Padding**       | Added to meet alignment constraints       | -              |
| **Trampoline Islands** | Call trampolines for targets beyond direct branch reach | -        |

Entry preambles are separately stored and contain prologue code for each Wasm function signature (e.g., stack setup, argument marshalling).

The `sourceMap` bridges executable offsets back to original Wasm bytecode offsets, enabling runtime stack traces with source-level debugging:

```go
type sourceMap struct {
    executableOffsets []uintptr  // Sorted addresses in the machine code
    wasmBinaryOffsets []uint64   // Corresponding offsets in Wasm binary
}
```

Sources: [internal/engine/wazevo/engine.go:105-113](), [internal/engine/wazevo/engine.go:180-214](), [internal/engine/wazevo/engine.go:423-447]()

---

## Platform Support and Detection

Wazevo supports a subset of platforms known to have tested compiler backends and runtime support:

- **ARM64:** macOS (Apple Silicon), Linux GNU/Linux
- **AMD64:** macOS, Linux, Windows

It relies on the `backend.Machine` interface to abstract ISA-specific details:

```go
type Machine interface {
    LowerSingleBranch(br *ssa.Instruction)
    LowerConditionalBranch(b *ssa.Instruction)
    LowerInstr(instr *ssa.Instruction)
    Encode(ctx context.Context) error
    // ... register allocation support, ABI info, etc.
}
```

Implementations include:
- ARM64 Backend: `arm64.machine` [internal/engine/wazevo/backend/isa/arm64/machine.go]()
- AMD64 Backend: `amd64.machine` (not shown here)

Platform-specific optimization includes instruction selection patterns, addressing modes, conditional instructions, and SIMD vector instruction mappings.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124](), [internal/engine/wazevo/backend/isa/arm64/machine.go (not shown)]()

---

## Integration with wazero Runtime

Wazevo compiles modules and integrates seamlessly with the wazero runtime via the `wasm.Engine` interface:

```mermaid
graph TB
    subgraph "wazero Runtime"
        WazeroRuntime["wazero.Runtime"]
        CompileModule["CompileModule()"]
        InstantiateModule["InstantiateModule()"]
    end
    
    subgraph "Engine Layer"
        EngineInterface["wasm.Engine interface"]
        WazevoEngine["engine (wazevo)"]
        InterpEngine["engine (interpreter)"]
    end
    
    subgraph "Compiled Assets"
        CompiledMod["wasm.CompiledModule"]
        WazevoCompiled["compiledModule"]
    end
    
    subgraph "Instance Layer"
        ModInst["wasm.ModuleInstance"]
        ModEngine["wasm.ModuleEngine"]
        WazevoModEngine["moduleEngine"]
    end
    
    WazeroRuntime --> CompileModule
    CompileModule --> EngineInterface
    EngineInterface --> WazevoEngine
    EngineInterface --> InterpEngine
    
    WazevoEngine --> WazevoCompiled
    WazevoCompiled --> CompiledMod
    
    WazeroRuntime --> InstantiateModule
    InstantiateModule --> ModInst
    ModInst --> ModEngine
    ModEngine --> WazevoModEngine
    WazevoModEngine --> WazevoCompiled
    
    style WazevoEngine fill:#c8e6c9
    style WazevoCompiled fill:#c8e6c9
    style WazevoModEngine fill:#c8e6c9
```

- **CompileModule:** The wazero runtime dispatches module compilation to Wazevo's `engine.CompileModule`, which either loads cached compiled modules or compiles afresh.
- **NewModuleEngine:** Instantiate per-instance state with `moduleEngine` that uses compiled machine code.
- **CallEngine:** Wraps individual functions for execution, handling stack frames and invoking entry preambles and machine code.

This integration enables efficient use of compiled Wasm code while maintaining compatibility with wazero's overall runtime lifecycle and host function calling conventions.

Sources: [internal/engine/wazevo/engine.go:116-131](), [internal/engine/wazevo/module_engine.go:13-43](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Sub-Pages

For comprehensive exploration and technical details of the Wazevo compiler subsystems, refer to the child pages:

- [Compilation Pipeline](#4.1) — Overview of the multi-stage compilation process.
- [Frontend: WebAssembly to SSA](#4.2) — Parsing and lowering Wasm bytecode into SSA IR.
- [SSA Construction and Optimization](#4.3) — SSA IR design and optimization passes.
- [Backend Architecture](#4.4) — Backend abstractions and the `Machine` interface.
- [ARM64 Backend](#4.5) — ARM64-specific instruction selection and encoding.
- [AMD64 Backend](#4.6) — AMD64-specific lowering and binary encoding.
- [Register Allocation](#4.7) — Generic register allocator and spilling strategy.
- [Execution Context and Native Interop](#4.8) — Stack management, calling conventions, and runtime interop.

---

# Summary

The Wazevo compiler is a modular ahead-of-time Wasm compilation engine optimized for speed and platform-specific code generation. It lowers validated Wasm bytecode into efficient SSA IR, applies optimizations, targets multiple ISAs through backend abstractions, and integrates tightly with the wazero runtime for seamless execution. This architecture maximizes performance while preserving portability and debuggability.

---

**Sources**:  
- internal/engine/wazevo/engine.go:1-131, 27-103, 116-131, 133-178, 216-381, 395-473  
- internal/engine/wazevo/frontend/lower.go:17-177  
- internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124  
- internal/engine/wazevo/ssa/instructions.go:1-179  
- internal/engine/wazevo/call_engine.go:20-52  
- internal/engine/wazevo/module_engine.go:13-43

---

