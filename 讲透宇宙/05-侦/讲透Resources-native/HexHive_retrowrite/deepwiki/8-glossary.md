<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [demos/kernel_demo/README_FUZZ.md](demos/kernel_demo/README_FUZZ.md)
- [demos/user_demo/Makefile](demos/user_demo/Makefile)
- [librw_arm64/container.py](librw_arm64/container.py)
- [librw_arm64/loader.py](librw_arm64/loader.py)
- [librw_arm64/rw.py](librw_arm64/rw.py)
- [librw_arm64/util/logging.py](librw_arm64/util/logging.py)
- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [requirements.txt](requirements.txt)
- [retrowrite](retrowrite)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)
- [rwtools_arm64/android_sancov/instrument.py](rwtools_arm64/android_sancov/instrument.py)
- [rwtools_arm64/asan_trampoline/asantool.py](rwtools_arm64/asan_trampoline/asantool.py)
- [rwtools_arm64/asan_trampoline/instrument.py](rwtools_arm64/asan_trampoline/instrument.py)
- [rwtools_arm64/asan_trampoline/snippets.py](rwtools_arm64/asan_trampoline/snippets.py)
- [rwtools_arm64/counter/instrument.py](rwtools_arm64/counter/instrument.py)
- [rwtools_arm64/coverage/instrument.py](rwtools_arm64/coverage/instrument.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)
- [tests/sqlite_testsuite/clone_and_test_sqlite.sh](tests/sqlite_testsuite/clone_and_test_sqlite.sh)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used in RetroWrite. It includes technical details on implementation and data flow, mapping natural language concepts to specific code entities.

---

## Core Concepts

### Symbolization (Reassemblable Assembly)
The process of converting a raw binary back into an assembly format that can be modified and re-assembled. Unlike standard disassembly, symbolization involves replacing hardcoded memory addresses (e.g., `0x401234`) with symbolic labels (e.g., `label_0x401234`) so that the assembler can recalculate offsets after instrumentation is added.

*   **Implementation**: Handled by the `Symbolizer` class in both backends.
*   **x64 Logic**: Uses relocation tables (`.rela.text`, `.rela.dyn`) and RIP-relative addressing to identify pointer targets [librw_x64/rw.py:1-50]().
*   **AArch64 Logic**: Adjusts `ADRP`/`ADD` pairs and handles "data-in-text" scenarios where constants are interleaved with instructions [librw_arm64/rw.py:160-167]().

### Analysis Cache
A performance optimization that stores the results of expensive static analysis passes (like register liveness) into a `.analysis_cache` JSON file. This allows subsequent rewriting runs to skip re-analysis if the binary hasn't changed.

*   **Key Functions**: `load_analysis_cache` [retrowrite:14-27]() and `save_analysis_cache` [retrowrite:28-39]().
*   **Data Structure**: A nested dictionary mapping function addresses to their analysis results (e.g., `free_registers`) [retrowrite:31-35]().

### Instrumentation Pass
A modular transformation applied to the symbolized IR before it is emitted as assembly. RetroWrite supports passes for AddressSanitizer (ASan), AFL coverage, and kernel-specific monitoring.

*   **Base Class**: Typically defined as `Instrument` in various tool directories.
*   **Entry Point**: The `--module` or `-m` flag in the CLI [retrowrite:173-175]().

---

## Architecture-Specific Terms

### Traitor Sections (AArch64)
Sections that are frequently modified or relocated by the linker in ways that break the exact virtual layout replication required by RetroWrite. To prevent this, RetroWrite renames these sections (e.g., `.got` becomes `.fake.got`) to bypass standard linker behavior.

*   **Definition**: `TRAITOR_SECS` set in [librw_arm64/container.py:17-29]().
*   **Impacted Sections**: `.got`, `.bss`, `.data`, `.rodata`, `.init_array`, etc.

### Filler Functions
On AArch64, when dealing with stripped binaries, RetroWrite may find gaps between recovered functions. It creates "filler" functions to ensure the entire executable section is covered and reassemblable.

*   **Logic**: Located in `load_functions` within the AArch64 loader [librw_arm64/loader.py:149-159]().
*   **Naming**: Prefixed with `filler_` followed by the hex address [librw_arm64/loader.py:155]().

### Data-in-Text Support
A feature for AArch64 that allows the rewriter to handle binaries where data constants are stored within the `.text` section. It utilizes a custom SIGSEGV handler to catch reads to executable-only pages and redirect them to a shadowed data copy.

*   **CLI Flag**: `-d` or `--data-text` [retrowrite:176-177]().
*   **Implementation**: `install_segfault_handler` in [librw_arm64/rw.py:168-189]().

---

## System Mapping Diagrams

### Pipeline Orchestration Flow
The following diagram maps the high-level rewriting pipeline to the specific classes and functions in the `retrowrite` entry point and the backends.

```mermaid
graph TD
    A["CLI Entry (retrowrite)"] --> B["ELF Detection (ELFFile)"]
    B --> C["Loader Selection (librw_arch.loader.Loader)"]
    C --> D["Container Initialization (Container)"]
    D --> E["Function Recovery (load_functions)"]
    E --> F["Symbolization (Rewriter.symbolize)"]
    F --> G["Instrumentation (Instrument.do_instrument)"]
    G --> H["Assembly Emission (Rewriter.dump / Container.__str__)"]
    
    subgraph "Natural Language to Code Mapping"
    B --- [retrowrite:11]
    C --- [librw_arm64/loader.py:18]
    D --- [librw_arm64/container.py:83]
    E --- [librw_arm64/loader.py:94]
    F --- [librw_arm64/rw.py:160]
    G --- [rwtools_arm64/coverage/instrument.py:54]
    end
```
**Sources**: [retrowrite:1-180](), [librw_arm64/loader.py:1-100](), [librw_arm64/rw.py:145-167]()

### IR Data Structures (The Container)
This diagram shows how the `Container` class organizes the binary's components into an Internal Representation (IR) used by instrumentation passes.

```mermaid
classDiagram
    class Container {
        +dict functions
        +dict datasections
        +list symbols
        +add_function(Function)
        +add_data_section(Section)
    }
    class Function {
        +str name
        +int start
        +list cache
        +dict analysis
        +disasm()
    }
    class InstructionWrapper {
        +str mnemonic
        +str op_str
        +list before
        +list after
        +instrument_before(InstrumentedInstruction)
    }
    class DataSection {
        +str name
        +bytearray bytes
        +list cache
    }

    Container *-- Function : contains
    Container *-- DataSection : contains
    Function *-- InstructionWrapper : instruction cache
    InstructionWrapper o-- InstrumentedInstruction : hooks
```
**Sources**: [librw_arm64/container.py:83-152](), [librw_x64/container.py:13-50]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Instruction Cache** | A list of `InstructionWrapper` objects within a `Function` representing the sequence of instructions. | [librw_arm64/container.py:107-111]() |
| **InstrumentedInstruction** | A wrapper for assembly snippets to be injected before or after an existing instruction. | [librw_arm64/container.py:24]() |
| **Relocation-based Symbolization** | Using ELF relocation entries to identify that a specific immediate value is actually a pointer to a symbol. | [librw_x64/loader.py:11-13]() |
| **Liveness Analysis** | Determining which registers are "free" (not containing useful values) at a specific program point. | [retrowrite:41-51]() |
| **PIE Validation** | Ensuring the input binary is a Position Independent Executable, a requirement for reliable rewriting. | [librw_arm64/loader.py:50-53]() |
| **Section Renaming** | The process of renaming standard sections to `.fake.*` to prevent linker interference. | [librw_arm64/container.py:17-29]() |
| **Redzone** | A buffer area (usually 128 bytes) on the stack used by x64 leaf functions that instrumentation must preserve. | [rwtools_x64/asan/instrument.py]() |

**Sources**: [librw_arm64/container.py:1-120](), [retrowrite:41-51](), [librw_arm64/loader.py:50-53]()