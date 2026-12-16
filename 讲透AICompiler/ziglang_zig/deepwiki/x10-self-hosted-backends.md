<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Self-Hosted Backends · fetched 2026-11-17 -->

# Self-Hosted Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [src/Air.zig](src/Air.zig)
- [src/Compilation.zig](src/Compilation.zig)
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
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)

</details>



## Purpose and Scope

Self-hosted backends generate machine code directly from AIR (Analyzed Intermediate Representation) without external dependencies like LLVM. Each backend produces a backend-specific MIR (Machine Intermediate Representation) which is then emitted as machine code for linking.

For information about the LLVM backend, see [LLVM Backend](#2.6.1). For information about C code generation, see [C Backend](#2.6.3). For the overall code generation phase, see [Code Generation](#2.6).

## Architecture Overview

Self-hosted backends implement a two-phase code generation process:

```mermaid
graph TB
    AIR["AIR<br/>(Analyzed IR)<br/>Type-checked instructions"]
    LIVENESS["Liveness Analysis<br/>Register allocation info"]
    
    CODEGEN["Backend CodeGen<br/>generateFunction()"]
    
    MIR_UNION["AnyMir Union"]
    
    MIR_X86["x86_64/Mir.zig"]
    MIR_AARCH64["aarch64/Mir.zig"]
    MIR_WASM["wasm/Mir.zig"]
    MIR_RISCV["riscv64/Mir.zig"]
    MIR_SPARC["sparc64/Mir.zig"]
    MIR_SPIRV["spirv/Mir.zig"]
    
    EMIT["Backend Emit<br/>emitFunction()"]
    
    MACHINE["Machine Code<br/>Written to buffer"]
    LINKER["Linker Integration<br/>link.File"]
    
    AIR --> CODEGEN
    LIVENESS --> CODEGEN
    
    CODEGEN --> MIR_UNION
    
    MIR_UNION --> MIR_X86
    MIR_UNION --> MIR_AARCH64
    MIR_UNION --> MIR_WASM
    MIR_UNION --> MIR_RISCV
    MIR_UNION --> MIR_SPARC
    MIR_UNION --> MIR_SPIRV
    
    MIR_X86 --> EMIT
    MIR_AARCH64 --> EMIT
    MIR_WASM --> EMIT
    MIR_RISCV --> EMIT
    MIR_SPARC --> EMIT
    MIR_SPIRV --> EMIT
    
    EMIT --> MACHINE
    MACHINE --> LINKER
    
    style CODEGEN fill:#ffe1e1
    style EMIT fill:#e1ffe1
    style MIR_UNION fill:#e1e1ff
```

**Phase 1 (Generate)**: `generateFunction()` converts AIR instructions to backend-specific MIR. This is a pure transformation process.

**Phase 2 (Emit)**: `emitFunction()` converts MIR to final machine code. This phase may query linker state for symbol addresses and relocations.

Sources: [src/codegen.zig:136-167](), [src/codegen.zig:172-196](), Diagram 5

## Supported Backends

| Backend | Architecture | Status | MIR Type |
|---------|-------------|--------|----------|
| x86_64 | x86-64, x86 (32-bit) | Active | `x86_64/Mir.zig` |
| aarch64 | ARM64 | Active | `aarch64/Mir.zig` |
| wasm | WebAssembly | Active | `wasm/Mir.zig` |
| riscv64 | RISC-V 64-bit | Active | `riscv64/Mir.zig` |
| sparc64 | SPARC 64-bit | Active | `sparc64/Mir.zig` |
| spirv | SPIR-V (GPU) | Active | `spirv/Mir.zig` |

Each backend is feature-gated through `dev.Feature` to allow conditional compilation based on environment capabilities.

Sources: [src/codegen.zig:32-48](), [src/codegen.zig:50-65]()

## Backend Selection and Dispatch

```mermaid
graph TB
    TARGET["Target<br/>CPU arch + OS + ABI"]
    
    BACKEND_QUERY["target_util.zigBackend()<br/>Determines backend"]
    
    CHECK["dev.check()<br/>Verify feature enabled"]
    
    DISPATCH["Backend Dispatch"]
    
    X86_IMPORT["importBackend(.stage2_x86_64)<br/>codegen/x86_64/CodeGen.zig"]
    AARCH64_IMPORT["importBackend(.stage2_aarch64)<br/>codegen/aarch64.zig"]
    WASM_IMPORT["importBackend(.stage2_wasm)<br/>codegen/wasm/CodeGen.zig"]
    RISCV_IMPORT["importBackend(.stage2_riscv64)<br/>codegen/riscv64/CodeGen.zig"]
    SPARC_IMPORT["importBackend(.stage2_sparc64)<br/>codegen/sparc64/CodeGen.zig"]
    SPIRV_IMPORT["importBackend(.stage2_spirv)<br/>codegen/spirv/CodeGen.zig"]
    
    CODEGEN_CALL["Backend.generate()<br/>Returns MIR"]
    
    TARGET --> BACKEND_QUERY
    BACKEND_QUERY --> CHECK
    CHECK --> DISPATCH
    
    DISPATCH --> X86_IMPORT
    DISPATCH --> AARCH64_IMPORT
    DISPATCH --> WASM_IMPORT
    DISPATCH --> RISCV_IMPORT
    DISPATCH --> SPARC_IMPORT
    DISPATCH --> SPIRV_IMPORT
    
    X86_IMPORT --> CODEGEN_CALL
    AARCH64_IMPORT --> CODEGEN_CALL
    WASM_IMPORT --> CODEGEN_CALL
    RISCV_IMPORT --> CODEGEN_CALL
    SPARC_IMPORT --> CODEGEN_CALL
    SPIRV_IMPORT --> CODEGEN_CALL
    
    style BACKEND_QUERY fill:#ffe1e1
    style DISPATCH fill:#e1ffe1
```

Backend selection occurs in `generateFunction` based on the compilation target. The comptime `inline` keyword enables backend dispatch without runtime overhead.

Sources: [src/codegen.zig:141-167](), [src/codegen.zig:50-65]()

## AnyMir Union Type

The `AnyMir` union encapsulates all backend-specific MIR types, enabling uniform handling across the compilation pipeline:

```mermaid
graph LR
    ANYMIR["AnyMir Union"]
    
    AARCH64_MIR["aarch64: aarch64/Mir.zig"]
    RISCV_MIR["riscv64: riscv64/Mir.zig"]
    SPARC_MIR["sparc64: sparc64/Mir.zig"]
    X86_MIR["x86_64: x86_64/Mir.zig"]
    WASM_MIR["wasm: wasm/Mir.zig"]
    C_MIR["c: codegen/c.zig/Mir"]
    
    ANYMIR --> AARCH64_MIR
    ANYMIR --> RISCV_MIR
    ANYMIR --> SPARC_MIR
    ANYMIR --> X86_MIR
    ANYMIR --> WASM_MIR
    ANYMIR --> C_MIR
    
    TAG["tag() function<br/>Returns active field name"]
    DEINIT["deinit()<br/>Cleans up resources"]
    
    ANYMIR --> TAG
    ANYMIR --> DEINIT
```

Each MIR variant is conditionally included based on `dev.env.supports()` checks. The active tag is determined by the backend in use.

Sources: [src/codegen.zig:98-134]()

## Code Generation Pipeline

### Generate Phase

The `generateFunction` process transforms AIR to MIR:

```mermaid
graph TB
    INPUT_AIR["Input: Air<br/>Semantic analysis output"]
    INPUT_LIVENESS["Input: Liveness<br/>Register allocation hints"]
    INPUT_FUNC["Input: func_index<br/>InternPool.Index"]
    
    FUNC_INFO["funcInfo(func_index)<br/>Get function metadata"]
    NAV["func.owner_nav<br/>Get navigation index"]
    TARGET["navFileScope().mod.resolved_target<br/>Get compilation target"]
    
    BACKEND_IMPORT["importBackend(backend)<br/>Get backend module"]
    
    GENERATE_CALL["Backend.generate()<br/>lf, pt, src_loc, func_index, air, liveness"]
    
    MIR_OUT["Backend-specific MIR"]
    UNION_INIT["@unionInit(AnyMir, tag, mir)<br/>Wrap in AnyMir"]
    
    RESULT["Return: AnyMir"]
    
    INPUT_AIR --> GENERATE_CALL
    INPUT_LIVENESS --> GENERATE_CALL
    INPUT_FUNC --> FUNC_INFO
    
    FUNC_INFO --> NAV
    NAV --> TARGET
    TARGET --> BACKEND_IMPORT
    
    BACKEND_IMPORT --> GENERATE_CALL
    GENERATE_CALL --> MIR_OUT
    MIR_OUT --> UNION_INIT
    UNION_INIT --> RESULT
    
    style GENERATE_CALL fill:#ffe1e1
    style UNION_INIT fill:#e1ffe1
```

Each backend implements a `generate` function with this signature:
```zig
pub fn generate(
    lf: *link.File,
    pt: Zcu.PerThread,
    src_loc: Zcu.LazySrcLoc,
    func_index: InternPool.Index,
    air: *const Air,
    liveness: *const ?Air.Liveness,
) CodeGenError!Mir
```

Sources: [src/codegen.zig:136-167]()

### Emit Phase

The `emitFunction` process converts MIR to machine code:

```mermaid
graph TB
    INPUT_MIR["Input: AnyMir<br/>Backend MIR"]
    INPUT_FUNC["Input: func_index"]
    INPUT_ATOM["Input: atom_index<br/>Linker atom reference"]
    
    BACKEND_SELECT["Select backend<br/>from target"]
    
    EMIT_DISPATCH["Dispatch to Backend.emit()"]
    
    X86_EMIT["x86_64/Emit.zig<br/>Instruction encoding"]
    AARCH64_EMIT["aarch64/Emit.zig<br/>Instruction encoding"]
    WASM_EMIT["wasm encode<br/>Binary format"]
    RISCV_EMIT["riscv64 encode"]
    SPARC_EMIT["sparc64 encode"]
    SPIRV_EMIT["spirv encode"]
    
    WRITER["Write to buffer<br/>std.Io.Writer"]
    DEBUG_OUT["Generate debug info<br/>link.File.DebugInfoOutput"]
    
    MACHINE_CODE["Machine code bytes<br/>Ready for linking"]
    
    INPUT_MIR --> BACKEND_SELECT
    INPUT_FUNC --> BACKEND_SELECT
    INPUT_ATOM --> BACKEND_SELECT
    
    BACKEND_SELECT --> EMIT_DISPATCH
    
    EMIT_DISPATCH --> X86_EMIT
    EMIT_DISPATCH --> AARCH64_EMIT
    EMIT_DISPATCH --> WASM_EMIT
    EMIT_DISPATCH --> RISCV_EMIT
    EMIT_DISPATCH --> SPARC_EMIT
    EMIT_DISPATCH --> SPIRV_EMIT
    
    X86_EMIT --> WRITER
    AARCH64_EMIT --> WRITER
    WASM_EMIT --> WRITER
    RISCV_EMIT --> WRITER
    SPARC_EMIT --> WRITER
    SPIRV_EMIT --> WRITER
    
    WRITER --> MACHINE_CODE
    EMIT_DISPATCH --> DEBUG_OUT
    DEBUG_OUT --> MACHINE_CODE
    
    style EMIT_DISPATCH fill:#ffe1e1
    style WRITER fill:#e1ffe1
```

Note: The C backend does not use `emitFunction` as the linker (`link.C`) directly consumes its MIR format.

Sources: [src/codegen.zig:172-196]()

## MIR Structure by Backend

Each backend defines its own MIR representation optimized for its instruction set:

### x86_64 MIR

The x86_64 backend stores instructions as a sequence of tagged encodings with operands:

| Component | Purpose |
|-----------|---------|
| Instructions list | Tagged instruction encodings |
| Frame data | Stack frame layout, spills |
| Relocs | Symbol relocations |
| Debug info | DWARF generation data |

Sources: [src/codegen/x86_64/Mir.zig]()

### AArch64 MIR

ARM64 MIR uses a similar structure but adapted for ARM instruction encoding:

| Component | Purpose |
|-----------|---------|
| Instructions | ARM instruction encodings |
| Extra data | Immediate values, memory operands |
| Frame info | Callee-saved registers, stack |

Sources: [src/codegen/aarch64/Mir.zig]()

### WebAssembly MIR

WebAssembly MIR is structured around Wasm's stack-based execution model:

| Component | Purpose |
|-----------|---------|
| Instructions | Wasm opcodes |
| Locals | Local variable declarations |
| Control flow | Block/loop/if structures |

Sources: [src/codegen/wasm/Mir.zig]()

### SPIR-V MIR

SPIR-V backend generates shader intermediate representation:

| Component | Purpose |
|-----------|---------|
| Instructions | SPIR-V instructions |
| Decorations | Variable/function attributes |
| Types | SPIR-V type system |

Sources: [src/codegen/spirv/Mir.zig]()

## Liveness Analysis Integration

Self-hosted backends may use liveness analysis to optimize register allocation:

```mermaid
graph LR
    AIR_INST["AIR Instructions"]
    LIVENESS["Air.Liveness<br/>isUnused(), operandDies()"]
    
    CODEGEN["Backend CodeGen"]
    
    REG_ALLOC["Register Allocator<br/>register_manager.zig"]
    SPILL_AVOID["Avoid unnecessary spills"]
    
    MIR_OUT["MIR with optimal<br/>register usage"]
    
    AIR_INST --> CODEGEN
    LIVENESS --> CODEGEN
    
    CODEGEN --> REG_ALLOC
    LIVENESS --> REG_ALLOC
    
    REG_ALLOC --> SPILL_AVOID
    SPILL_AVOID --> MIR_OUT
    
    style REG_ALLOC fill:#ffe1e1
```

The `wantsLiveness()` function determines whether a backend uses liveness analysis. Most backends use it; AArch64 currently does not.

Sources: [src/codegen.zig:88-95](), [src/register_manager.zig]()

## Feature Legalization

Before code generation, backends may request AIR transformations via `legalizeFeatures()`:

```mermaid
graph TB
    BACKEND["Backend"]
    
    LEGALIZE_QUERY["legalizeFeatures(target)<br/>Returns Features flags"]
    
    FLAGS["Air.Legalize.Features"]
    
    SAFE_OPS["Safe operations<br/>expand_add_safe,<br/>expand_mul_safe"]
    PACKED_OPS["Packed operations<br/>expand_packed_load,<br/>expand_packed_store"]
    INT_OPS["Integer operations<br/>expand_intcast_safe,<br/>expand_int_from_float_safe"]
    
    LEGALIZE_PASS["Air.Legalize pass<br/>Transforms AIR"]
    
    LEGAL_AIR["Legalized AIR<br/>Backend-compatible"]
    
    BACKEND --> LEGALIZE_QUERY
    LEGALIZE_QUERY --> FLAGS
    
    FLAGS --> SAFE_OPS
    FLAGS --> PACKED_OPS
    FLAGS --> INT_OPS
    
    SAFE_OPS --> LEGALIZE_PASS
    PACKED_OPS --> LEGALIZE_PASS
    INT_OPS --> LEGALIZE_PASS
    
    LEGALIZE_PASS --> LEGAL_AIR
    
    style LEGALIZE_PASS fill:#ffe1e1
```

For example, the C backend requests expansion of all packed struct operations since C has no native support for bit-packed structures.

Sources: [src/codegen.zig:67-86](), [src/codegen/c.zig:26-43]()

## Integration with Linker

Self-hosted backends integrate with format-specific linkers:

```mermaid
graph TB
    MIR["Backend MIR"]
    EMIT["emitFunction()"]
    
    CODE_BUF["Machine code buffer"]
    
    ELF_LINK["link/Elf.zig<br/>ELF linker"]
    MACHO_LINK["link/MachO.zig<br/>Mach-O linker"]
    COFF_LINK["link/Coff.zig<br/>COFF/PE linker"]
    WASM_LINK["link/Wasm.zig<br/>WebAssembly linker"]
    
    ATOM["Atom/Symbol<br/>Relocatable unit"]
    RELOCS["Relocations<br/>Symbol references"]
    
    SECTION["Output section<br/>.text, .rodata, .data"]
    
    OBJECT_FILE["Object file or<br/>executable"]
    
    MIR --> EMIT
    EMIT --> CODE_BUF
    
    CODE_BUF --> ELF_LINK
    CODE_BUF --> MACHO_LINK
    CODE_BUF --> COFF_LINK
    CODE_BUF --> WASM_LINK
    
    ELF_LINK --> ATOM
    MACHO_LINK --> ATOM
    COFF_LINK --> ATOM
    WASM_LINK --> ATOM
    
    ATOM --> RELOCS
    ATOM --> SECTION
    RELOCS --> SECTION
    
    SECTION --> OBJECT_FILE
    
    style EMIT fill:#ffe1e1
    style ATOM fill:#e1ffe1
```

Each linker provides backend-agnostic APIs for:
- Allocating atoms (relocatable code/data units)
- Registering relocations (symbol references)
- Writing machine code to sections
- Generating debug information

Sources: [src/link.zig](), [src/link/Elf.zig](), [src/link/MachO.zig](), [src/link/Coff.zig](), [src/link/Wasm.zig]()

## Debug Information Generation

Self-hosted backends coordinate with DWARF generation during emission:

```mermaid
graph LR
    EMIT["emitFunction()"]
    
    DEBUG_OUTPUT["link.File.DebugInfoOutput"]
    
    DWARF["link/Dwarf.zig"]
    
    DEBUG_INFO[".debug_info<br/>DIE entries"]
    DEBUG_LINE[".debug_line<br/>Line number program"]
    DEBUG_FRAME[".debug_frame<br/>Call frame info"]
    
    ADDR_MAP["PC → source location"]
    
    EMIT --> DEBUG_OUTPUT
    DEBUG_OUTPUT --> DWARF
    
    DWARF --> DEBUG_INFO
    DWARF --> DEBUG_LINE
    DWARF --> DEBUG_FRAME
    
    DEBUG_LINE --> ADDR_MAP
    DEBUG_FRAME --> ADDR_MAP
    
    style DWARF fill:#ffe1e1
```

The `debug_output` parameter to `emitFunction()` receives PC-to-source mappings during code emission for DWARF line number program generation.

Sources: [src/codegen.zig:172-196](), [src/link/Dwarf.zig]()

## Incremental Compilation Support

Self-hosted backends participate in incremental compilation through the ZigObject abstraction:

```mermaid
graph TB
    NAV["InternPool.Nav.Index<br/>Function declaration"]
    
    UPDATE_FUNC["updateFunc()<br/>Function changed"]
    
    ZIG_OBJECT["ZigObject<br/>In-memory incremental state"]
    
    ATOMS["atoms: ArrayList(Atom)<br/>Relocatable units"]
    RELOCS["relocs: ArrayList<br/>Symbol references"]
    NAVS_MAP["navs: HashMap<br/>Nav → Symbol mapping"]
    
    INVALIDATE["Mark atom dirty"]
    REGEN["Regenerate MIR<br/>generateFunction()"]
    REEMIT["Re-emit code<br/>emitFunction()"]
    
    PATCH["Patch output section"]
    
    NAV --> UPDATE_FUNC
    UPDATE_FUNC --> ZIG_OBJECT
    
    ZIG_OBJECT --> ATOMS
    ZIG_OBJECT --> RELOCS
    ZIG_OBJECT --> NAVS_MAP
    
    ATOMS --> INVALIDATE
    INVALIDATE --> REGEN
    REGEN --> REEMIT
    REEMIT --> PATCH
    
    style ZIG_OBJECT fill:#ffe1e1
    style REGEN fill:#e1ffe1
```

For ELF, this is `link/Elf/ZigObject.zig`. For Mach-O, it's part of `link/MachO.zig`. The ZigObject tracks which atoms need regeneration after source changes.

Sources: [src/link/Elf/ZigObject.zig:1-20](), [src/link/MachO.zig:234-252]()

## Backend-Specific Emit Files

Each backend has dedicated emit logic:

| Backend | Generate | Emit |
|---------|----------|------|
| x86_64 | `x86_64/CodeGen.zig` | `x86_64/Emit.zig` |
| aarch64 | `aarch64.zig` (CodeGen) | `aarch64.zig` (Emit) |
| wasm | `wasm/CodeGen.zig` | (inline in CodeGen) |
| riscv64 | `riscv64/CodeGen.zig` | (inline in CodeGen) |
| sparc64 | `sparc64/CodeGen.zig` | (inline in CodeGen) |
| spirv | `spirv/CodeGen.zig` | (inline in CodeGen) |

The separation between `CodeGen` and `Emit` modules varies by backend complexity. x86_64 separates them due to encoding complexity; others integrate emission into the code generation module.

Sources: [src/codegen/aarch64.zig](), [src/codegen/wasm/CodeGen.zig](), [src/codegen/x86_64/CodeGen.zig](), [src/codegen/riscv64/CodeGen.zig](), [src/codegen/sparc64/CodeGen.zig](), [src/codegen/spirv/CodeGen.zig]()

---

