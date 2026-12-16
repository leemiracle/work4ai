<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Architecture Backends · fetched 2026-11-17 -->

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)

</details>



## Purpose and Scope

This page documents Cranelift's multi-target architecture backend system. Architecture backends are responsible for translating target-independent Cranelift IR into target-specific machine code for various CPU architectures (x64, AArch64, s390x, RISC-V, Pulley). This page covers the common backend interface (`TargetIsa` trait), the shared structure that all backends follow, and how backends integrate with the compilation pipeline.

For detailed information about specific backend implementations, see:
- x64 backend: [x64 Backend](#4.1.5.1)
- AArch64 backend: [AArch64 Backend](#4.1.5.2)
- Other backends (s390x, RISC-V, Pulley): [Other Architecture Backends](#4.1.5.3)

For information about register allocation and code emission infrastructure used by all backends, see [Register Allocation](#4.1.3) and [Code Emission and Optimization](#4.1.4).

---

## Backend Architecture Overview

Each Cranelift backend implements a common pipeline that transforms Cranelift IR into machine code. All backends share the same high-level structure:

Title: Backend Pipeline Structure
```mermaid
graph TB
    subgraph "Cranelift IR Layer"
        IR["Cranelift IR<br/>(target-independent)"]
    end
    
    subgraph "Backend Interface"
        TargetIsa["TargetIsa trait<br/>Backend abstraction"]
        LowerBackend["LowerBackend trait<br/>IR lowering interface"]
    end
    
    subgraph "Backend Implementation"
        Lowering["Instruction Lowering<br/>IR → MInst<br/>(lower.rs, lower.isle)"]
        InstDef["Instruction Definitions<br/>MInst enum<br/>(inst/mod.rs, inst.isle)"]
        Emission["Code Emission<br/>MInst → bytes<br/>(inst/emit.rs)"]
        ABI["ABI Implementation<br/>calling conventions<br/>(abi.rs)"]
    end
    
    subgraph "Output"
        MachCode["Machine Code<br/>(bytes + relocations)"]
    end
    
    IR --> TargetIsa
    TargetIsa --> LowerBackend
    LowerBackend --> Lowering
    Lowering --> InstDef
    InstDef --> Emission
    TargetIsa --> ABI
    Emission --> MachCode
```

Each backend follows this pattern:
1. **Lowering**: Convert Cranelift IR instructions to target-specific machine instructions (`MInst`) via the `LowerBackend` trait [cranelift/codegen/src/machinst/lower.rs:119-151]().
2. **Register Allocation**: Assign physical registers (handled by `regalloc2`, shared across backends) [cranelift/codegen/src/machinst/compile.rs:51-73]().
3. **Emission**: Encode machine instructions as bytes using a `MachBuffer` [cranelift/codegen/src/machinst/buffer.rs:1-108]().
4. **ABI**: Handle calling conventions and stack frames via the `ABIMachineSpec` [cranelift/codegen/src/machinst/mod.rs:48-51]().

Sources: [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/machinst/compile.rs:51-73](), [cranelift/codegen/src/machinst/buffer.rs:1-108](), [cranelift/codegen/src/machinst/mod.rs:16-45](), [cranelift/codegen/src/machinst/mod.rs:48-51]()

---

## The TargetIsa Trait

The `TargetIsa` trait serves as the primary interface for all architecture backends. It defines the contract that each backend must implement to participate in the `cranelift-codegen` pipeline [cranelift/codegen/src/isa/mod.rs:3-6]().

Title: Backend Trait Hierarchy and Code Entities
```mermaid
graph LR
    subgraph "Backend Implementations"
        X64["X64Backend<br/>[isa/x64/mod.rs]"]
        AArch64["AArch64Backend<br/>[isa/aarch64/mod.rs]"]
        S390x["S390xBackend<br/>[isa/s390x/mod.rs]"]
        RISCV["Riscv64Backend<br/>[isa/riscv64/mod.rs]"]
        Pulley32["Pulley32Backend<br/>[isa/pulley32/mod.rs]"]
        Pulley64["Pulley64Backend<br/>[isa/pulley64/mod.rs]"]
    end
    
    subgraph "Trait Interfaces"
        TargetIsa["TargetIsa trait<br/>[isa/mod.rs]"]
        LowerBackend["LowerBackend trait<br/>[machinst/lower.rs]"]
        ABIMachineSpec["ABIMachineSpec trait<br/>[machinst/mod.rs]"]
    end
    
    X64 -.->|implements| TargetIsa
    AArch64 -.->|implements| TargetIsa
    S390x -.->|implements| TargetIsa
    RISCV -.->|implements| TargetIsa
    Pulley32 -.->|implements| TargetIsa
    Pulley64 -.->|implements| TargetIsa
    
    X64 -.->|implements| LowerBackend
    AArch64 -.->|implements| LowerBackend
    S390x -.->|implements| LowerBackend
    RISCV -.->|implements| LowerBackend
    Pulley32 -.->|implements| LowerBackend
    Pulley64 -.->|implements| LowerBackend
    
    X64 -->|uses| ABIMachineSpec
    AArch64 -->|uses| ABIMachineSpec
    S390x -->|uses| ABIMachineSpec
    RISCV -->|uses| ABIMachineSpec
    Pulley32 -->|uses| ABIMachineSpec
    Pulley64 -->|uses| ABIMachineSpec
```

The `LowerBackend` trait defines the core lowering interface that each backend must implement [cranelift/codegen/src/machinst/lower.rs:119-151]():

| Method | Purpose |
|--------|---------|
| `lower()` | Lower a single Cranelift IR instruction to target-specific `MInst` [cranelift/codegen/src/machinst/lower.rs:132-132]() |
| `lower_branch()` | Lower branching instructions with target labels [cranelift/codegen/src/machinst/lower.rs:138-143]() |
| `maybe_pinned_reg()` | Return the fixed register for `get_pinned_reg` [cranelift/codegen/src/machinst/lower.rs:148-150]() |

Sources: [cranelift/codegen/src/isa/mod.rs:3-6](), [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/isa/x64/mod.rs:75-75](), [cranelift/codegen/src/isa/aarch64/mod.rs:67-67](), [cranelift/codegen/src/machinst/mod.rs:48-51]()

---

## Backend Component Structure

All backends follow a consistent directory and module structure, leveraging the `VCode` and `MachInst` abstractions [cranelift/codegen/src/machinst/mod.rs:1-15]().

Title: Backend Directory Structure to Code Mapping
```mermaid
graph TB
    subgraph "cranelift/codegen/src/isa/ARCH/"
        ModRS["mod.rs<br/>Backend registration<br/>TargetIsa impl"]
        Settings["settings.rs<br/>ISA-specific flags"]
        
        subgraph "inst/"
            InstMod["inst/mod.rs<br/>MInst enum definition<br/>MachInst impl"]
            InstEmit["inst/emit.rs<br/>Binary encoding<br/>MachInstEmit impl"]
        end
        
        subgraph "Lowering"
            LowerRS["lower.rs<br/>Lowering helpers"]
            LowerISLE["lower.isle<br/>ISLE rules"]
        end
        
        ABIRS["abi.rs<br/>ABIMachineSpec impl"]
    end
    
    ModRS --> Settings
    ModRS --> InstMod
    ModRS --> LowerRS
    ModRS --> ABIRS
    
    InstMod --> InstEmit
    LowerRS --> LowerISLE
```

### Key Components

**Instruction Definitions (`inst/mod.rs`)**
Each backend defines its machine instruction type which must implement the `MachInst` trait [cranelift/codegen/src/machinst/mod.rs:89-173](). This includes methods for operand collection, move detection, and terminator classification [cranelift/codegen/src/machinst/mod.rs:96-103]().

**VCode Container (`vcode.rs`)**
The `VCode` struct acts as the container for lowered machine instructions before and after register allocation [cranelift/codegen/src/machinst/vcode.rs:91-180](). It stores instructions, operands, and block relationships [cranelift/codegen/src/machinst/vcode.rs:96-155]().

**Binary Emission (`buffer.rs`)**
The `MachBuffer` handles final binary emission, resolving labels, and inserting constant pool islands or veneers for out-of-range jumps [cranelift/codegen/src/machinst/buffer.rs:1-15]().

Sources: [cranelift/codegen/src/machinst/mod.rs:89-173](), [cranelift/codegen/src/machinst/vcode.rs:91-180](), [cranelift/codegen/src/machinst/buffer.rs:1-15](), [cranelift/codegen/src/isa/x64/mod.rs:33-38]()

---

## ISLE-Based Instruction Selection

Modern Cranelift backends use ISLE (Instruction Selection Logic Engine) to express lowering rules. The lowering driver in `machinst/lower.rs` manages the correspondence between IR `Value` and virtual registers (`VReg`) [cranelift/codegen/src/machinst/lower.rs:155-170]().

The lowering process is driven by `compile::compile`, which initializes the `Lower` context and calls the backend's `lower` implementation [cranelift/codegen/src/machinst/compile.rs:24-41]().

Sources: [cranelift/codegen/src/machinst/lower.rs:155-170](), [cranelift/codegen/src/machinst/compile.rs:24-41]()

---

## Supported Architecture Targets

Cranelift currently supports the following backend targets, resolved via `isa::lookup` [cranelift/codegen/src/isa/mod.rs:108-124]():

| Architecture | Implementation | Name | Page Size (Log2) |
|-------------|----------------|------|------------------|
| **x86_64** | `X64Backend` [cranelift/codegen/src/isa/x64/mod.rs:34]() | "x64" | 12 [cranelift/codegen/src/isa/x64/mod.rs:153]() |
| **AArch64** | `AArch64Backend` [cranelift/codegen/src/isa/aarch64/mod.rs:32]() | "aarch64" | 14 (Darwin) / 16 (Other) [cranelift/codegen/src/isa/aarch64/mod.rs:177-185]() |
| **s390x** | `S390xBackend` [cranelift/codegen/src/isa/s390x/mod.rs:30]() | "s390x" | 12 [cranelift/codegen/src/isa/s390x/mod.rs:158]() |
| **RISC-V 64** | `Riscv64Backend` [cranelift/codegen/src/isa/riscv64/mod.rs:31]() | "riscv64" | 12 [cranelift/codegen/src/isa/riscv64/mod.rs:159]() |
| **Pulley32** | `Pulley32Backend` [cranelift/codegen/src/isa/pulley32/mod.rs:30]() | "pulley32" | 12 [cranelift/codegen/src/isa/pulley32/mod.rs:159]() |
| **Pulley64** | `Pulley64Backend` [cranelift/codegen/src/isa/pulley64/mod.rs:30]() | "pulley64" | 12 [cranelift/codegen/src/isa/pulley64/mod.rs:159]() |

For details on specific implementations, see:
- [x64 Backend](#4.1.5.1) — Instruction encoding and x64-specific rules.
- [AArch64 Backend](#4.1.5.2) — Register usage and architectural features.
- [Other Architecture Backends](#4.1.5.3) — s390x, RISC-V, and Pulley characteristics.

Sources: [cranelift/codegen/src/isa/mod.rs:108-124](), [cranelift/codegen/src/isa/x64/mod.rs:118-156](), [cranelift/codegen/src/isa/aarch64/mod.rs:94-186](), [cranelift/codegen/src/isa/s390x/mod.rs:94-161](), [cranelift/codegen/src/isa/riscv64/mod.rs:94-162](), [cranelift/codegen/src/isa/pulley32/mod.rs:94-162](), [cranelift/codegen/src/isa/pulley64/mod.rs:94-162]()

---

