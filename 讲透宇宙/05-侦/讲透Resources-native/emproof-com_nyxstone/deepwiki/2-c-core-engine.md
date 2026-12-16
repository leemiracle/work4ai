<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · page 2 C++ Core Engine · fetched 2026-11-16 -->

# C++ Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/nyxstone.h](include/nyxstone.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



The C++ Core Engine provides the foundational LLVM MC-based assembler and disassembler library for Nyxstone. Located in `include/` and `src/`, this core component abstracts away the complexities and stateful behaviors of LLVM's Machine Code (MC) layer, providing clean, thread-safe APIs for assembling assembly strings into raw bytes or rich instruction metadata, and disassembling raw binary buffers back into readable assembly.

This page serves as a high-level architectural overview of the C++ core library. For in-depth technical details, consult the child pages:
- [Public API: Nyxstone and NyxstoneBuilder](#2.1)
- [Assembly Pipeline](#2.2)
- [Disassembly Pipeline](#2.3)

---

## Core Components and Architecture

The core C++ library bridges high-level architecture specifications with LLVM's internal target registry and MC parser/assembler infrastructure. The engine initialization is managed by `NyxstoneBuilder`, which configures target features, CPU parameters, and instruction formatting styles before producing a thread-safe `Nyxstone` engine instance [src/nyxstone.cpp:51-171]().

```mermaid
graph TD
    UserConfig["User Configuration"] -->|configure| Builder["NyxstoneBuilder\n(src/nyxstone.cpp)"]
    Builder -->|initializes| TargetReg["llvm::TargetRegistry"]
    TargetReg -->|creates| Engine["Nyxstone Engine\n(include/nyxstone.h)"]
    Engine -->|uses| Streamer["ELFStreamerWrapper\n(src/ELFStreamerWrapper.h)"]
    Engine -->|uses| TextObj["TextOnlyObjectFileInfo\n(include/nyxstone.h)"]

    style Builder fill:none,stroke:#000,stroke-width:1px
    style Engine fill:none,stroke:#000,stroke-width:1px
    style Streamer fill:none,stroke:#000,stroke-width:1px
    style TextObj fill:none,stroke:#000,stroke-width:1px
```
*Sources: [include/nyxstone.h:23-37](), [src/nyxstone.cpp:51-171]()*

---

## Sub-Topics and Child Pages

### 1. Public API and Configuration
The public interface centers around `NyxstoneBuilder`, which uses a fluent builder pattern to set target triples, CPU variants, feature flags, and integer/immediate bases (`NyxstoneBuilder::IntegerBase`). Upon calling `build()`, it constructs the necessary LLVM register, assembler, and subtarget information, returning a `tl::expected<std::unique_ptr<Nyxstone>, std::string>` container to manage errors safely without exceptions [include/nyxstone.h:43-150](), [src/nyxstone.cpp:51-171]().

For details, see [Public API: Nyxstone and NyxstoneBuilder](#2.1).

*Sources: [include/nyxstone.h:43-150](), [src/nyxstone.cpp:51-171]()*

### 2. Assembly Pipeline
The assembly pipeline (`assemble_impl`) coordinates parsing, layout calculation, and byte emission. To optimize overhead, Nyxstone bypasses standard LLVM object file initializations via `TextOnlyObjectFileInfo`, registering only the `.text` section [include/nyxstone.h:23-37](). It captures output through a specialized MCELFStreamer subclass (`ELFStreamerWrapper`) which isolates instruction text and handles architecture-specific quirks [src/nyxstone.cpp:1-42]().

```mermaid
graph TD
    Input["Assembly String"] --> Parser["llvm::MCAsmParser"]
    Parser --> Streamer["ELFStreamerWrapper\n(src/ELFStreamerWrapper.h)"]
    Streamer --> Assembler["llvm::MCAssembler"]
    Assembler --> Backend["llvm::MCAsmBackend"]
    Backend --> Output["Assembled Bytes / Relocations"]

    style Parser fill:none,stroke:#000,stroke-width:1px
    style Streamer fill:none,stroke:#000,stroke-width:1px
    style Assembler fill:none,stroke:#000,stroke-width:1px
    style Backend fill:none,stroke:#000,stroke-width:1px
```
*Sources: [include/nyxstone.h:23-37](), [src/nyxstone.cpp:1-42]*

For details, see [Assembly Pipeline](#2.2), which includes:
- [ELFStreamerWrapper](#2.2.1) — Custom streamer capturing instruction text and restricting section switches.
- [Fixups, Relocations and Target Quirks](#2.2.2) — Handling AArch64 `adrp` page fixups, ARM Thumb `bkpt` prepending, and vendored LLVM target headers under `src/Target`.

*Sources: [src/nyxstone.cpp:1-42]()*, [src/ELFStreamerWrapper.h]()

### 3. Disassembly Pipeline
The disassembly pipeline utilizes `llvm::MCDisassembler` to translate raw byte vectors back into detailed instruction structures and assembly strings [include/nyxstone.h:122-150](). To prevent mutable state leakage (such as ARM Thumb `ITSTATE` flags persisting across distinct instruction boundaries), the disassembler is instantiated per-call rather than cached globally [src/nyxstone.cpp:152-161]().

For details, see [Disassembly Pipeline](#2.3).

*Sources: [include/nyxstone.h:122-150](), [src/nyxstone.cpp:152-161]()*

---

