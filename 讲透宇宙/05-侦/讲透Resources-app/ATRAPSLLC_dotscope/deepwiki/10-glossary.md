<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/research/netreactor/necrobit.md](docs/research/netreactor/necrobit.md)
- [docs/research/netreactor/virtualization.md](docs/research/netreactor/virtualization.md)
- [dotscope-cli/Cargo.toml](dotscope-cli/Cargo.toml)
- [dotscope/Cargo.toml](dotscope/Cargo.toml)
- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/cilassembly/cleanup/analysis.rs](dotscope/src/cilassembly/cleanup/analysis.rs)
- [dotscope/src/cilassembly/cleanup/executor.rs](dotscope/src/cilassembly/cleanup/executor.rs)
- [dotscope/src/cilassembly/cleanup/orphans.rs](dotscope/src/cilassembly/cleanup/orphans.rs)
- [dotscope/src/cilassembly/cleanup/references.rs](dotscope/src/cilassembly/cleanup/references.rs)
- [dotscope/src/cilassembly/cleanup/utils.rs](dotscope/src/cilassembly/cleanup/utils.rs)
- [dotscope/src/cilassembly/writer/context.rs](dotscope/src/cilassembly/writer/context.rs)
- [dotscope/src/cilassembly/writer/fields.rs](dotscope/src/cilassembly/writer/fields.rs)
- [dotscope/src/cilassembly/writer/fixups.rs](dotscope/src/cilassembly/writer/fixups.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/src/deobfuscation/cleanup.rs](dotscope/src/deobfuscation/cleanup.rs)
- [dotscope/src/deobfuscation/techniques/detection.rs](dotscope/src/deobfuscation/techniques/detection.rs)
- [dotscope/src/deobfuscation/techniques/mod.rs](dotscope/src/deobfuscation/techniques/mod.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs](dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs)
- [dotscope/src/emulation/engine/interpreter/handlers.rs](dotscope/src/emulation/engine/interpreter/handlers.rs)
- [dotscope/src/emulation/engine/resolution.rs](dotscope/src/emulation/engine/resolution.rs)
- [dotscope/src/emulation/mod.rs](dotscope/src/emulation/mod.rs)
- [dotscope/src/emulation/process/builder.rs](dotscope/src/emulation/process/builder.rs)
- [dotscope/src/emulation/process/config.rs](dotscope/src/emulation/process/config.rs)
- [dotscope/src/emulation/runtime/hook/types.rs](dotscope/src/emulation/runtime/hook/types.rs)
- [dotscope/src/emulation/runtime/state.rs](dotscope/src/emulation/runtime/state.rs)
- [dotscope/src/emulation/thread/scheduler.rs](dotscope/src/emulation/thread/scheduler.rs)
- [dotscope/src/emulation/value/emvalue.rs](dotscope/src/emulation/value/emvalue.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This wiki page defines core terminology, architectural abstractions, data structures, and domain-specific concepts used across the `dotscope` workspace. It serves as a definitive reference for developers and reverse engineers navigating the codebase, linking natural language domain concepts directly to their concrete Rust implementations, classes, functions, and configuration parameters.

---

## 1. Architectural and Core Abstraction Terms

### CilAssemblyView
`CilAssemblyView` is the low-level, zero-copy, memory-mapped representation of a .NET PE assembly. It provides direct, read-only access to raw ECMA-335 metadata tables, streams, heaps, and PE headers without parsing the entire file into a high-level object graph [README.md:44]().

### CilObject
`CilObject` represents the high-level resolved object graph of an assembly. It builds upon `CilAssemblyView` to resolve type definitions, method signatures, member references, imports, exports, and metadata cross-references into an ergonomic, navigable API [README.md:70]().

### CilAssembly
`CilAssembly` is the mutable assembly container used for modification, transformation, and round-trip rewriting. It wraps a `CilAssemblyView` and tracks metadata table edits, heap additions, method injections, and bytecode transformations prior to PE regeneration [README.md:98]().

### Token and RID (Row ID)
A metadata `Token` is a 32-bit integer identifier composed of a high-byte table identifier (`TableId`) and a lower 24-bit Row Index (`RID`). It uniquely references a specific row within an ECMA-335 metadata table.

### MSRV (Minimum Supported Rust Version)
The minimum Rust compiler version required to build the `dotscope` workspace. It is explicitly pinned in the workspace manifest (`Cargo.toml`) at version `1.95` [Cargo.toml:8]().

### CilFlavor
An enumeration and classification representing target CLI platform characteristics, pointer sizes (`PointerSize`), and execution environment constraints used during emulation and type resolution [dotscope/src/emulation/handlers.rs:21]().

```mermaid
graph TD
    NaturalLanguage["Assembly Tiers"] --> Raw["CilAssemblyView"]
    NaturalLanguage --> Resolved["CilObject"]
    NaturalLanguage --> Mutable["CilAssembly"]
    
    Raw -->|Memory Mapped| PE["PE File / Bytes"]
    Resolved -->|Type Resolution| Metadata["ECMA-335 Metadata"]
    Mutable -->|Change Tracking| Writer["PE Writer Engine"]

    subCode1["[README.md:44]"]
    subCode2["[README.md:70]"]
    subCode3["[README.md:98]"]
```
*Sources: [README.md:44-98](), [Cargo.toml:8](), [dotscope/src/emulation/handlers.rs:21]()*

---

## 2. Metadata, Heaps, and Storage Terms

### Heaps (#US, #Blob, #Strings, #GUID)
The four ECMA-335 metadata heaps embedded within a .NET PE file:
* `#US` (User Strings): Stores literal UTF-16 strings referenced by `ldstr` instructions.
* `#Blob`: Stores binary large objects such as method signatures, field signatures, and custom attribute arguments.
* `#Strings`: Stores UTF-8 null-terminated identifier strings (namespace, type, and member names).
* `#GUID`: Stores 128-bit GUIDs used for module and assembly identification.

### WriteContext
`WriteContext` manages the streaming generation state during assembly re-assembly and PE writing. It coordinates heap streaming, deduplication, section table rebuilding, and metadata layout [dotscope/src/cilassembly/writer/context.rs:1]().

### Placeholder RVA
A temporary Relative Virtual Address (RVA) assigned to PE sections, method bodies, or data directories during preliminary code generation passes before final section sizing, alignment, and fixup resolution take place [dotscope/src/cilassembly/writer/fixups.rs:1]().

```mermaid
graph TD
    HeapConcept["Metadata Heap Types"] --> US["#US Heap"]
    HeapConcept --> Blob["#Blob Heap"]
    HeapConcept --> Strings["#Strings Heap"]
    HeapConcept --> Guid["#GUID Heap"]

    US -->|User Literals| Write["WriteContext"]
    Blob -->|Signatures| Write
    Strings -->|Identifiers| Write
    Guid -->|Identifiers| Write

    Write -->|Placeholder RVA| Fixup["Fixup & Checksum"]

    subCode1["[dotscope/src/cilassembly/writer/context.rs:1]"]
    subCode2["[dotscope/src/cilassembly/writer/fixups.rs:1]"]
```
*Sources: [dotscope/src/cilassembly/writer/context.rs:1](), [dotscope/src/cilassembly/writer/fixups.rs:1]()*

---

## 3. Static Analysis and SSA Terms

### SSA (Static Single Assignment)
An intermediate representation form where every variable is assigned exactly once. In `dotscope`, CIL bytecode is lifted into SSA via `SsaConverter`, enabling advanced dataflow and optimization passes [dotscope/src/analysis/ssa/converter.rs:1]().

### Phi ($\phi$) Node
A pseudo-instruction placed at control-flow merge points in SSA form that selects a value based on which predecessor basic block was executed [dotscope/src/analysis/ssa/converter.rs:31]().

### SCCP (Sparse Conditional Constant Propagation)
An optimization pass that simultaneously propagates constants and determines dead code paths across the control flow graph [CHANGELOG.md:28]().

### CFG (Control Flow Graph) and BlockRole
A directed graph representing all paths that might be traversed through a method during its execution. `BlockRole` classifies basic blocks into functional categories (e.g., entry, exit, loop header, dispatch, or exception handler) [dotscope/src/analysis/ssa/converter.rs:24]().

### TypeProvider
A trait implemented by analysis drivers to supply and resolve types for variables during SSA construction and expression lifting [dotscope/src/analysis/ssa/converter.rs:177]().

```mermaid
graph TD
    Analysis["Static Analysis Pipeline"] --> Cfg["ControlFlowGraph"]
    Cfg --> Ssa["SsaConverter"]
    Ssa --> Phi["Phi Nodes"]
    Ssa --> Sccp["SCCP Optimization"]
    Ssa --> Tp["TypeProvider"]

    subCode1["[dotscope/src/analysis/ssa/converter.rs:24-177]"]
    subCode2["[CHANGELOG.md:28]"]
```
*Sources: [dotscope/src/analysis/ssa/converter.rs:24-177](), [CHANGELOG.md:28]*

---

## 4. Emulation and Execution Terms

### EmValue
The unified value representation used by the CIL interpreter (`Interpreter`) to model primitive integers, floating-point numbers, object references, managed pointers (`ManagedPointer`), and symbolic expressions [dotscope/src/emulation/value/emvalue.rs:1](), [dotscope/src/emulation/engine/interpreter/handlers.rs:16]().

### AddressSpace
The memory model abstraction representing virtual address spaces, supporting copy-on-write process forking, memory protections, unmanaged allocations, and PE image mapping [dotscope/src/emulation/memory/address.rs:1]().

### ManagedHeap
The runtime managed memory allocator managing object instances, arrays, strings, and garbage collection structures within the emulation environment.

### HookManager
A subsystem managing over 600 Base Class Library (BCL) method hooks (`System`, `Text`, `IO`, `Reflection`, `Crypto`), determining execution priority and interception results [dotscope/src/emulation/runtime/hook/types.rs:1]().

### P/Invoke (Platform Invoke)
The mechanism allowing managed CIL code to call unmanaged native functions, supported by a runtime native function registry and Windows API stubs.

```mermaid
graph TD
    Emulation["Emulation Engine"] --> EV["EmValue"]
    Emulation --> AS["AddressSpace"]
    Emulation --> MH["ManagedHeap"]
    Emulation --> HM["HookManager"]
    Emulation --> PI["P/Invoke Registry"]

    EV -->|Primitives & Pointers| Interpret["Interpreter Dispatch Loop"]
    AS -->|Memory Mapping| Interpret
    HM -->|BCL Interception| Interpret

    subCode1["[dotscope/src/emulation/value/emvalue.rs:1]"]
    subCode2["[dotscope/src/emulation/engine/interpreter/handlers.rs:16]"]
    subCode3["[dotscope/src/emulation/runtime/hook/types.rs:1]"]
```
*Sources: [dotscope/src/emulation/value/emvalue.rs:1](), [dotscope/src/emulation/engine/interpreter/handlers.rs:16](), [dotscope/src/emulation/runtime/hook/types.rs:1]()*

---

## 5. Obfuscation and Deobfuscation Terms

### NecroBit
An advanced .NET Reactor protection mechanism involving method virtualization, instruction byte encryption, and custom bytecode interpreters. `dotscope` includes dedicated analysis and neutralization support for NecroBit [docs/research/netreactor/necrobit.md:1](), [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1]().

### CFF (Control Flow Flattening) and Unflattening
An obfuscation technique that breaks natural basic block nesting and replaces control flow with a giant switch statement inside a loop. Unflattening reverses this transformation by recovering dominance and edge relations.

### Opaque Fields
Extra fields injected into type definitions by obfuscators that hold dummy values, decryption states, or jump table keys.

### CleanupRequest
A structured request object submitted to the cleanup engine (`execute_cleanup`) specifying metadata tokens (types, methods, fields, attributes) scheduled for removal or neutralization [dotscope/src/cilassembly/cleanup/executor.rs:80](), [dotscope/src/deobfuscation/cleanup.rs:16]().

```mermaid
graph TD
    Deobfuscation["Deobfuscation Engine"] --> Necro["NecroBit Handling"]
    Deobfuscation --> Cff["Control Flow Unflattening"]
    Deobfuscation --> Opaque["Opaque Field Resolution"]
    Deobfuscation --> Cleanup["CleanupRequest"]

    Cleanup -->|Type & Member Deletion| Exec["execute_cleanup"]
    Exec -->|Orphan Cascade| Writer["PE Writer"]

    subCode1["[dotscope/src/cilassembly/cleanup/executor.rs:80]"]
    subCode2["[dotscope/src/deobfuscation/cleanup.rs:16]"]
    subCode3["[docs/research/netreactor/necrobit.md:1]"]
```
*Sources: [dotscope/src/cilassembly/cleanup/executor.rs:80](), [dotscope/src/deobfuscation/cleanup.rs:16](), [docs/research/netreactor/necrobit.md:1]()*

---

## 6. Testing, Fuzzing, and Quality Engineering Terms

### Fuzz Corpus
A specialized collection of malformed, edge-case, and adversarial .NET assemblies used by `cargo-fuzz` targets to stress-test the metadata parser, instruction decoder, and emulation engine against crashes and infinite loops [dotscope/Cargo.toml:17]().

```mermaid
graph TD
    Quality["Quality & Hardening"] --> Fuzz["Fuzz Corpus"]
    Quality --> Lints["Clippy Lints (no unwrap/panic)"]
    Quality --> CI["GitHub Actions CI"]

    Fuzz -->|Adversarial Input| Parser["PE & Metadata Parser"]
    Lints -->|Memory Safety| Parser

    subCode1["[dotscope/Cargo.toml:17]"]
    subCode2["[dotscope/Cargo.toml:28]"]
```
*Sources: [dotscope/Cargo.toml:17-42]*