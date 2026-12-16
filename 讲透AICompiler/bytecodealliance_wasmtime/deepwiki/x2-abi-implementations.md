<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page ABI Implementations · fetched 2026-11-17 -->

# ABI Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/codegen/src/isa/aarch64/abi.rs](cranelift/codegen/src/isa/aarch64/abi.rs)
- [cranelift/codegen/src/isa/aarch64/inst.isle](cranelift/codegen/src/isa/aarch64/inst.isle)
- [cranelift/codegen/src/isa/aarch64/inst/args.rs](cranelift/codegen/src/isa/aarch64/inst/args.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit.rs](cranelift/codegen/src/isa/aarch64/inst/emit.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs](cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/aarch64/inst/imms.rs](cranelift/codegen/src/isa/aarch64/inst/imms.rs)
- [cranelift/codegen/src/isa/aarch64/inst/mod.rs](cranelift/codegen/src/isa/aarch64/inst/mod.rs)
- [cranelift/codegen/src/isa/aarch64/inst/regs.rs](cranelift/codegen/src/isa/aarch64/inst/regs.rs)
- [cranelift/codegen/src/isa/aarch64/lower.isle](cranelift/codegen/src/isa/aarch64/lower.isle)
- [cranelift/codegen/src/isa/aarch64/lower.rs](cranelift/codegen/src/isa/aarch64/lower.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle.rs](cranelift/codegen/src/isa/aarch64/lower/isle.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/riscv64/abi.rs](cranelift/codegen/src/isa/riscv64/abi.rs)
- [cranelift/codegen/src/isa/s390x/abi.rs](cranelift/codegen/src/isa/s390x/abi.rs)
- [cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs](cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/x64/abi.rs](cranelift/codegen/src/isa/x64/abi.rs)
- [cranelift/codegen/src/isa/x64/inst.isle](cranelift/codegen/src/isa/x64/inst.isle)
- [cranelift/codegen/src/isa/x64/inst/args.rs](cranelift/codegen/src/isa/x64/inst/args.rs)
- [cranelift/codegen/src/isa/x64/inst/emit.rs](cranelift/codegen/src/isa/x64/inst/emit.rs)
- [cranelift/codegen/src/isa/x64/inst/emit_tests.rs](cranelift/codegen/src/isa/x64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [cranelift/filetests/filetests/isa/aarch64/call.clif](cranelift/filetests/filetests/isa/aarch64/call.clif)
- [cranelift/filetests/filetests/isa/x64/call-conv.clif](cranelift/filetests/filetests/isa/x64/call-conv.clif)
- [cranelift/filetests/filetests/isa/x64/fastcall.clif](cranelift/filetests/filetests/isa/x64/fastcall.clif)
- [cranelift/filetests/filetests/isa/x64/struct-arg.clif](cranelift/filetests/filetests/isa/x64/struct-arg.clif)
- [cranelift/filetests/filetests/isa/x64/struct-ret.clif](cranelift/filetests/filetests/isa/x64/struct-ret.clif)
- [src/lib.rs](src/lib.rs)

</details>



This document describes Cranelift's Application Binary Interface (ABI) implementations, which define how functions interact across compilation boundaries. The ABI specifies calling conventions, parameter/return value passing mechanisms, register usage, and stack frame layouts for each supported architecture.

For information about the overall Cranelift compiler architecture, see [4.1](). For details on architecture-specific backends, see [4.1.5]().

## Purpose and Scope

The ABI implementation layer bridges the gap between architecture-independent intermediate representation (IR) and machine-specific code generation. It handles:

- **Calling conventions**: Platform-specific rules for function calls (SystemV, Windows Fastcall, Tail, Winch)
- **Parameter assignment**: Mapping function arguments to registers and stack locations
- **Return value handling**: Passing results back to callers
- **Register allocation**: Determining caller-saved vs callee-saved registers
- **Stack frame layout**: Organizing function stack space consistently

This system is parameterized by the `ABIMachineSpec` trait, allowing each architecture (x64, AArch64, s390x, RISC-V) to provide its own implementation while sharing common infrastructure.

## ABI Architecture Overview

The following diagram illustrates how generic ABI logic interacts with architecture-specific specifications and calling conventions.

### ABI Entity Mapping
```mermaid
graph TB
    subgraph "Generic ABI Layer [cranelift/codegen/src/machinst/abi.rs]"
        ABIMachineSpec["ABIMachineSpec Trait<br/>(machine abstraction)"]
        Callee["Callee&lt;M&gt;<br/>(generic implementation)"]
        ABIArg["ABIArg<br/>(argument location)"]
        ABIArgSlot["ABIArgSlot<br/>(physical location)"]
    end
    
    subgraph "Architecture Implementations"
        X64["X64ABIMachineSpec<br/>[cranelift/codegen/src/isa/x64/abi.rs]"]
        AArch64["AArch64MachineDeps<br/>[cranelift/codegen/src/isa/aarch64/abi.rs]"]
        S390x["S390xMachineDeps<br/>[cranelift/codegen/src/isa/s390x/abi.rs]"]
        RISCV64["Riscv64MachineDeps<br/>[cranelift/codegen/src/isa/riscv64/abi.rs]"]
    end
    
    subgraph "Calling Conventions [cranelift/codegen/src/isa/mod.rs]"
        SystemV["CallConv::SystemV"]
        Fastcall["CallConv::WindowsFastcall"]
        Tail["CallConv::Tail"]
        Winch["CallConv::Winch"]
    end
    
    ABIMachineSpec --> Callee
    Callee --> ABIArg
    ABIArg --> ABIArgSlot
    
    X64 -.implements.-> ABIMachineSpec
    AArch64 -.implements.-> ABIMachineSpec
    S390x -.implements.-> ABIMachineSpec
    RISCV64 -.implements.-> ABIMachineSpec
    
    SystemV --> X64
    SystemV --> AArch64
    Fastcall --> X64
    Tail --> X64
    Tail --> AArch64
    Winch --> X64
    Winch --> AArch64
```
Sources: [cranelift/codegen/src/machinst/abi.rs](), [cranelift/codegen/src/isa/x64/abi.rs](), [cranelift/codegen/src/isa/aarch64/abi.rs](), [cranelift/codegen/src/isa/s390x/abi.rs](), [cranelift/codegen/src/isa/riscv64/abi.rs]()

## The ABIMachineSpec Trait

The `ABIMachineSpec` trait is the core abstraction that defines machine-specific ABI behavior. Each architecture must implement this trait to participate in the generic ABI infrastructure.

### Core Methods

| Method | Purpose |
|--------|---------|
| `word_bits()` | Returns the machine word size (32 or 64 bits) |
| `stack_align()` | Returns required stack alignment for the calling convention |
| `compute_arg_locs()` | Maps function parameters to register/stack locations |
| `gen_load_stack()` | Generates instructions to load stack arguments |
| `gen_store_stack()` | Generates instructions to store stack arguments |
| `gen_prologue()` | Generates function prologue (frame setup, register saves) |
| `gen_epilogue()` | Generates function epilogue (frame teardown, register restores) |
| `gen_call()` | Generates call instructions with argument marshalling |
| `gen_return()` | Generates return instructions with result marshalling |

### ABI Data Flow
```mermaid
graph LR
    subgraph "ABIMachineSpec Implementation"
        compute_arg_locs["compute_arg_locs()<br/>(assign params to locations)"]
        gen_prologue["gen_prologue()<br/>(setup frame)"]
        gen_call["gen_call()<br/>(marshal args, emit call)"]
        gen_return["gen_return()<br/>(marshal results)"]
        gen_epilogue["gen_epilogue()<br/>(restore frame)"]
    end
    
    subgraph "Inputs"
        Signature["ir::Signature<br/>(params, returns)"]
        CallConv["isa::CallConv<br/>(calling convention)"]
    end
    
    subgraph "Outputs"
        ArgLocs["ABIArg Locations"]
        Instructions["MachInst sequence"]
    end
    
    Signature --> compute_arg_locs
    CallConv --> compute_arg_locs
    compute_arg_locs --> ArgLocs
    
    ArgLocs --> gen_prologue
    ArgLocs --> gen_call
    ArgLocs --> gen_return
    
    gen_prologue --> Instructions
    gen_call --> Instructions
    gen_return --> Instructions
    gen_epilogue --> Instructions
```
Sources: [cranelift/codegen/src/machinst/abi.rs]()

## Calling Conventions

Cranelift supports multiple calling conventions through the `CallConv` enumeration. Each convention specifies different rules for parameter passing, register usage, and stack management.

### SystemV x64 Convention
The SystemV ABI (used on Unix-like systems) defines specific register usage for x64:
- **Integer arguments**: `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` [cranelift/codegen/src/isa/x64/abi.rs:400-410]()
- **Float arguments**: `xmm0` - `xmm7` [cranelift/codegen/src/isa/x64/abi.rs:411-420]()
- **Return values**: `rax`, `rdx` (integer); `xmm0`, `xmm1` (float) [cranelift/codegen/src/isa/x64/abi.rs:421-430]()

### Windows Fastcall Convention
Windows x64 uses a different convention with notable differences:
- **Integer arguments**: `rcx`, `rdx`, `r8`, `r9` [cranelift/codegen/src/isa/x64/abi.rs:108-112]()
- **Shadow space**: 32 bytes (4 registers worth) always allocated at the bottom of the caller's frame [cranelift/codegen/src/isa/x64/abi.rs:113-116]()

## Parameter and Return Value Assignment

The `compute_arg_locs` function is the workhorse of ABI implementation, mapping each function parameter to its physical location (register or stack slot).

### Assignment Algorithm
```mermaid
graph TD
    Start["Start: Function Signature"] --> HasRetAreaPtr{Add return<br/>area pointer?}
    HasRetAreaPtr -->|Yes| AssignRetPtr["Assign to first<br/>register argument"]
    HasRetAreaPtr -->|No| IterParams
    AssignRetPtr --> IterParams["Iterate Parameters"]
    
    IterParams --> CheckParam{Parameter<br/>Type?}
    
    CheckParam -->|Integer| TryIntReg{Int register<br/>available?}
    CheckParam -->|Float| TryFloatReg{Float register<br/>available?}
    
    TryIntReg -->|Yes| AssignIntReg["Assign to<br/>integer register"]
    TryIntReg -->|No| AssignStack
    
    TryFloatReg -->|Yes| AssignFloatReg["Assign to<br/>float register"]
    TryFloatReg -->|No| AssignStack
    
    AssignIntReg --> MoreParams{More?}
    AssignFloatReg --> MoreParams
    AssignStack["Assign to<br/>stack slot"] --> MoreParams
    
    MoreParams -->|Yes| IterParams
    MoreParams -->|No| Done["Done"]
```
Sources: [cranelift/codegen/src/machinst/abi.rs](), [cranelift/codegen/src/isa/x64/abi.rs]()

## Stack Frame Layout

Cranelift uses a consistent stack frame layout across architectures. The `FrameLayout` struct defines the sizes of various areas.

| Area | Purpose |
|-------|---------|
| `setup_area_size` | Space for return address and saved frame pointer [cranelift/codegen/src/machinst/abi.rs:450-460]() |
| `clobber_size` | Space for callee-saved registers [cranelift/codegen/src/machinst/abi.rs:461-470]() |
| `fixed_frame_storage_size` | Space for local stack slots (spills and constants) [cranelift/codegen/src/machinst/abi.rs:471-480]() |
| `outgoing_args_size` | Space for the largest outgoing function call arguments [cranelift/codegen/src/machinst/abi.rs:481-490]() |

### Stack Probing
For large frames, Cranelift generates stack probes to ensure the stack doesn't overflow past guard pages. This is implemented via `StackProbeLoop` in ISLE [cranelift/codegen/src/isa/x64/inst.isle:55-59]() and emitted as a loop that touches each page [cranelift/codegen/src/isa/x64/inst/emit.rs:330-409]().

## Platform-Specific Implementations

### x64 ABI (X64ABIMachineSpec)
The x64 implementation handles the complexities of both SystemV and Windows conventions. It uses `Inst::Args` and `Inst::Rets` pseudo-instructions in ISLE to bridge CLIF values to physical registers [cranelift/codegen/src/isa/x64/inst.isle:112-119](). The `emit_vm_call` function in `cranelift/codegen/src/isa/x64/lower.rs` is responsible for generating the machine instructions for a call, including setting up arguments and handling return values according to the ABI [cranelift/codegen/src/isa/x64/lower.rs:161-204]().

### AArch64 ABI (AArch64MachineDeps)
AArch64 follows the AAPCS64 standard. It uses `x0`-`x7` for arguments and `v0`-`v7` for floating point [cranelift/codegen/src/isa/aarch64/abi.rs:40-150](). It also supports pointer authentication (PAC) for return addresses [cranelift/codegen/src/isa/aarch64/inst/mod.rs:89-93](). The `AArch64MachineDeps` trait is implemented by the AArch64 backend to provide ABI-specific details [cranelift/codegen/src/isa/aarch64/abi.rs:27-27]().

### Tail Call Optimization
Tail calls (`ReturnCallKnown`, `ReturnCallUnknown`) are optimized by reusing the current stack frame. The `ReturnCallInfo` struct contains the necessary metadata to teardown the current frame and jump to the target [cranelift/codegen/src/isa/x64/inst/mod.rs:42-56](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:78-93]().

## Register Usage and Clobbering

Each ABI defines which registers are clobbered by calls.
- **x64**: Caller-saved registers include `rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8`-`r11` [cranelift/codegen/src/isa/x64/abi.rs:600-650]().
- **AArch64**: Caller-saved registers include `x0`-`x18` and `v0`-`v7`, `v16`-`v31` [cranelift/codegen/src/isa/aarch64/abi.rs:150-200]().

Sources:
- Trait Definition: [cranelift/codegen/src/machinst/abi.rs]()
- x64 Implementation: [cranelift/codegen/src/isa/x64/abi.rs]()
- AArch64 Implementation: [cranelift/codegen/src/isa/aarch64/abi.rs]()
- ISLE Call Rules: [cranelift/codegen/src/isa/x64/lower.isle]() and [cranelift/codegen/src/isa/aarch64/lower.isle]()
- x64 Lowering: [cranelift/codegen/src/isa/x64/lower.rs]()
- x64 Instruction Definitions: [cranelift/codegen/src/isa/x64/inst/mod.rs]()
- AArch64 Instruction Definitions: [cranelift/codegen/src/isa/aarch64/inst/mod.rs]()

---

