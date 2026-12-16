<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 2 The Recompiler · fetched 2026-11-16 -->

# The Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope

The recompiler subsystem is responsible for statically translating SNES ROM binaries into C source code translation units. Building on the `v2` architecture, it parses bank configurations, decodes 65816 assembly streams while tracking processor register widths (`M` and `X`), constructs control flow graphs (CFGs), lowers instructions into intermediate representation (IR), and emits optimized C functions that mutate a shared `CpuState` structure [recompiler/v2/codegen.py:1-14, recompiler/v2/decoder.py:1-28, recompiler/v2/cfg_loader.py:1-40]. 

This page provides a high-level overview of the translation pipeline. For in-depth technical details, consult the child pages linked below.

```mermaid
graph TD
    subgraph "Ingest & Setup"
        A["RomLoad[snes65816.load_rom]"] --> B["BankCfg[v2.cfg_loader.load_bank_cfg]"]
    end
    subgraph "Pipeline"
        B --> C["Decoder[v2.decoder.decode_function]"]
        C --> D["CfgBuilder[v2.cfg.build_cfg]"]
        D --> E["Lowering[v2.lowering.lower]"]
        E --> F["Codegen[v2.codegen.emit_block]"]
        F --> G["BankEmit[v2.emit_bank.emit_bank]"]
    end
    subgraph "Output"
        G --> H["TranslationUnits[v2.translation_units.write_bank_translation_units]"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

Sources: [recompiler/v2/codegen.py:1-14](), [recompiler/v2/decoder.py:1-28](), [recompiler/v2/cfg_loader.py:1-40](), [recompiler/snes65816.py:100-107]()

---

## 2.1 Decoding, CFG and IR Lowering

The frontend of the translation pipeline ingests raw ROM bytes and converts them into structured representations. Unlike legacy `v1` architectures that treated register widths as linear scalars, the `v2` decoder relies on worklist-driven state tracking keyed by `DecodeKey(pc, m, x)` [recompiler/v2/decoder.py:1-18]. This ensures that control flow convergence paths with differing `M` or `X` widths correctly spawn distinct instruction streams rather than overwriting register states.

Following decoding, control flow graphs (`V2CFG`) are constructed from basic blocks, and instructions are lowered into typed IR blocks (`IRBlock`, `IROp`) [recompiler/v2/emit_function.py:32-53]. Width tracking ensures that immediate operands and register operations correctly reflect current CPU flags.

For details, see [Decoding, CFG and IR Lowering](#2.1).

Sources: [recompiler/v2/decoder.py:1-18](), [recompiler/v2/emit_function.py:32-53]()

---

## 2.2 C Code Emission

Once instructions are lowered into IR, the emission stage transforms them into valid C source files. The emission driver processes functions and banks, mapping IR operations directly to memory reads and writes against the `CpuState *cpu` pointer [recompiler/v2/codegen.py:1-14, recompiler/v2/emit_bank.py:1-17].

```mermaid
graph TD
    subgraph "Emission Pipeline"
        I["BankEntry[v2.emit_bank.BankEntry]"] --> J["EmitFunction[v2.emit_function.emit_function]"]
        J --> K["EmitOp[v2.codegen.emit_op]"]
        K --> L["CpuStateMutation[CpuState *cpu]"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

It manages translation unit sharding, link closure, and dispatches through table lookups, ensuring that generated code maintains strict compatibility with the runtime environment [tools/v2_regen.py:13-21].

For details, see [C Code Emission](#2.2).

Sources: [tools/v2_regen.py:13-21](), [recompiler/v2/codegen.py:1-14](), [recompiler/v2/emit_bank.py:1-17]()

---

## 2.3 Bank Configs, Analysis and Ingest Tools

ROM recompilation relies on configuration metadata and analysis tools to govern pipeline behavior. Bank configuration files (`.cfg`) specify function entry points, data regions, override flags, and forced interpreter boundaries (`force_lle`) [recompiler/v2/cfg_loader.py:57-93].

The analysis phase incorporates program profiling, CFG auditing, and cycle modeling (`snes_cycles`) to compute static instruction costs and dynamic runtime charges [recompiler/v2/emit_function.py:61-82]. Disassembly ingest tools bridge raw ROM analysis with structured project configurations.

For details, see [Bank Configs, Analysis and Ingest Tools](#2.3).

Sources: [recompiler/v2/cfg_loader.py:57-93](), [recompiler/v2/emit_function.py:61-82]()

---

## 2.4 Rust Analyzer (recompiler-rs)

In addition to the Python-based pipeline, the repository features a native high-performance analyzer crate (`recompiler-rs`). Located alongside the core tooling, it provides parallelized ROM parsing, instruction decoding (`rom.rs`, `decoder.rs`), and CFG construction (`cfg.rs`) implemented in Rust.

The `analyze` binary serves as a high-speed verification and program analysis counterpart to the Python pipeline, enabling rapid iteration on large-scale ROM structures and cross-validation of control-flow graphs.

For details, see [Rust Analyzer (recompiler-rs)](#2.4).

Sources: [tests/v2/run_tests.py:65-66]()

---

