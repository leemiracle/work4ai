<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · page 2 Recompiler Toolchain · fetched 2026-11-16 -->

# Recompiler Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CONTAINERS.md](docs/CONTAINERS.md)
- [docs/ORACLE.md](docs/ORACLE.md)
- [docs/RECOMPILER.md](docs/RECOMPILER.md)
- [tools/allegrexrecomp/main.c](tools/allegrexrecomp/main.c)

</details>



The purpose of this section is to provide an overview of the static analysis and recompilation pipeline located in `tools/allegrexrecomp/`. The toolkit ingests PSP distribution formats (such as disc images, containers, and encrypted PRX modules), unwraps them, decodes Allegrex MIPS instructions, discovers function boundaries, and emits human-readable C source code. 

For detailed technical specifications, consult the respective child pages linked below.

```
Title: "Static Pipeline Overview"
graph TD
    A["ContainerInput"] -->|iso_list / pbp_parse / psp_header_parse| B["ContainerPeeling"]
    B -->|elf_parse / psp_decrypt| C["InstructionDecoder"]
    C -->|a_decode / a_insn| D["FunctionAnalysis"]
    D -->|a_analyze / a_analysis| E["CCodeEmitter"]
    E -->|a_emit / psp_func_NNN| F["GeneratedCSource"]
```
Sources: [tools/allegrexrecomp/main.c:1-47](), [docs/RECOMPILER.md:1-35](), [docs/CONTAINERS.md:1-25]()

---

## 2.1 Container Peeling and Decryption

Retail PSP software is distributed across nested packaging layers, ranging from ISO9660 disc images and PBP application bundles to `~SCE` shims, `~PSP` encrypted module headers, and final ELF32 PRX binaries. The front-end toolchain handles format identification, traversal, and cryptographic peeling before any disassembly or recompilation can occur.

Key routines inspect headers like `PARAM.SFO` for metadata, parse `PT_LOAD` segments, and apply KIRK cryptographic routines using user-supplied keys to expose the raw MIPS executable payload.

For details, see [Container Peeling and Decryption](#2.1).

Sources: [tools/allegrexrecomp/main.c:50-166](), [docs/CONTAINERS.md:1-120]()

---

## 2.2 Instruction Decoder

At the core of the toolchain is `a_decode()`, a centralized instruction decoder defined in `tools/allegrexrecomp/decode.c` that parses Allegrex MIPS32r2, COP1 (FPU), and COP2 (VFPU) bit patterns. Shared across the disassembler, analyzer, code emitter, and interpreter oracle, the decoder yields a unified `a_insn` structure laden with control-flow and analysis flags (`is_branch`, `is_jump`, `is_call`, `is_indirect`, `is_return`, `is_likely`, and `has_delay_slot`).

Coverage reports (`allegrexrecomp cover`) analyze module decoding rates, validating both decoder completeness and successful container decryption via opcode frequency distributions.

For details, see [Instruction Decoder](#2.2).

Sources: [docs/RECOMPILER.md:5-65](), [docs/ARCHITECTURE.md:26-64]()

---

## 2.3 Function Discovery and Analysis

Because PSP binaries lack complete symbol tables, the toolkit must autonomously delineate function boundaries and basic blocks within raw `.text` segments. It does so through fixpoint discovery mechanisms—harvesting target pointers from symbol export tables, relocation entries, direct `jal` references, and scanning for `lui`/`addiu` register loading patterns.

The resulting topological maps populate internal `a_analysis` structures, categorizing instruction blocks, conditional branch targets, and jump table destinations.

For details, see [Function Discovery and Analysis](#2.3).

Sources: [docs/RECOMPILER.md:7-35]()

---

## 2.4 C Code Emitter

The final stage of the static pipeline is the C code emitter (`a_emit`), which translates discovered function routines into C translation units. Each routine is mapped to a C function (`psp_func_<addr>`), annotating every statement with its original disassembly address and opcode comments for developer legibility.

This section encompasses control-flow lowering, complex branch delay-slot management (including hoisted and duplicated slot semantics), interior label thunks, shadow stack tracking, and the modular file layout (`_funcs.h`, `_funcs_NNN.c`, `_imports.c`, and `_register.c`) optimized via incremental disk writes (`files_differ`).

For details, see [C Code Emitter](#2.4), [Control Flow, Delay Slots and Labels](#2.4.1), and [Generated Output Layout](#2.4.2).

Sources: [docs/RECOMPILER.md:67-127]()

---

```
Title: "Code Entity Architecture for Toolchain"
graph TD
    subgraph "CLI Frontend"
        Main[tools/allegrexrecomp/main.c]
    end
    subgraph "Core Tool Modules"
        Container[container.h]
        Decode[decode.h]
        Analyze[analyze.h]
        Emit[emit.h]
        Crypto[crypto/kirk.h]
    end
    Main --> Container
    Main --> Decode
    Main --> Analyze
    Main --> Emit
    Main --> Crypto
    Container --> Decode
    Decode --> Analyze
    Analyze --> Emit
```
Sources: [tools/allegrexrecomp/main.c:13-19]()

---

