<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 3 Core Library: AArch64 Backend (librw_arm64) · fetched 2026-11-16 -->

# Core Library: AArch64 Backend (librw_arm64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/container.py](librw_arm64/container.py)
- [librw_arm64/loader.py](librw_arm64/loader.py)
- [librw_arm64/util/logging.py](librw_arm64/util/logging.py)
- [requirements.txt](requirements.txt)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)

</details>



The `librw_arm64` library is the core backend responsible for rewriting AArch64 binaries. While it shares a conceptual lineage with the x64 backend, it introduces specialized logic to handle AArch64-specific architectural constraints, such as fixed-length 4-byte instructions, PC-relative literal pools, and data-in-text. It also features robust support for stripped binaries and Go binaries.

### Architectural Overview

The AArch64 backend operates by disassembling an ELF binary into an Intermediate Representation (IR) composed of functions, basic blocks, and instructions. This IR is then symbolized—replacing hardcoded memory addresses with symbolic labels—to allow the insertion of instrumentation code without breaking control flow or data references.

The following diagram illustrates the relationship between the primary classes in the `librw_arm64` namespace and their roles in the transformation pipeline.

**Diagram: librw_arm64 Core Entity Relationships**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Loader["Loader (loader.py)"]
        Container["Container (container.py)"]
        Rewriter["Rewriter (rw.py)"]
        Function["Function (container.py)"]
        Section["Section (container.py)"]
        Instr["InstructionWrapper (container.py)"]
    end

    Loader -- "initializes" --> Container
    Loader -- "parses ELF to create" --> Section
    Loader -- "recovers" --> Function
    Container -- "holds" --> Section
    Container -- "holds" --> Function
    Function -- "contains cache of" --> Instr
    Rewriter -- "transforms" --> Container
    Rewriter -- "emits assembly via" --> Function
```
Sources: [librw_arm64/loader.py:18-26](), [librw_arm64/container.py:83-119](), [librw_arm64/container.py:284-300]()

---

### AArch64 Loader and Function Recovery
The `Loader` class handles the initial ingestion of the ELF file. Unlike the x64 backend, the AArch64 loader is designed to handle stripped binaries where the `.symtab` is missing. It employs multiple strategies for function discovery:
*   **Symbol Table**: Standard recovery using ELF symbols.
*   **Dwarf/EH Frame**: Parsing `.eh_frame` to find function boundaries via FDE entries [librw_arm64/loader.py:72-84]().
*   **Go Support**: Recovery of functions from the `.gopclntab` section in Go binaries [librw_arm64/loader.py:29-30]().
*   **Filler Functions**: In stripped binaries, gaps between identified functions are filled with `filler_` functions to ensure the entire executable section is accounted for [librw_arm64/loader.py:149-159]().

For details, see [AArch64 Loader: ELF Parsing and Function Recovery](#3.1).

### AArch64 Container: IR Data Structures
The `Container` serves as the central repository for the binary's state. It manages `Section` objects and `Function` objects. AArch64-specific implementation details include:
*   **Fixed Instruction Size**: A constant `INSTR_SIZE = 4` is used for all disassembling offsets [librw_arm64/container.py:11]().
*   **Traitor Sections**: Sections like `.got`, `.data`, and `.bss` are renamed to `.fake.*` to prevent the linker from disrupting the carefully replicated virtual layout [librw_arm64/container.py:17-29]().
*   **Literal Pools**: Management of `.ltorg` directives to handle PC-relative data loading.
*   **Instruction Wrapping**: The `InstructionWrapper` class encapsulates Capstone instructions and manages `instrument_before` and `instrument_after` hooks for instrumentation passes.

For details, see [AArch64 Container: IR Data Structures](#3.2).

### AArch64 Rewriter and Symbolizer
The `Rewriter` (in `rw.py`) performs the heavy lifting of symbolization. It identifies `ADRP` and `ADD/LDR` pairs used for global variable access and converts them into symbolic references. 
*   **Data-in-Text**: AArch64 often mixes data (literal pools) within code sections. The rewriter supports a specialized segfault handler mechanism to catch and emulate accesses to these regions if they are moved [librw_arm64/rw.py:1-20]().
*   **Switch Tables**: Recovery of jump tables by emulating register values to resolve target addresses.
*   **Assembly Emission**: The `dump()` method produces the final `.s` file, including necessary `.align` directives and CFI (Control Flow Integrity) metadata.

For details, see [AArch64 Rewriter and Symbolizer](#3.3).

### Static Analysis and Emulation
To support complex instrumentation (like ASan), the backend includes analysis passes:
*   **Register Analysis**: Determines "free" registers at any given point in a function by analyzing the AArch64 calling convention and liveness [librw_arm64/analysis/register.py:1-10]().
*   **Stack Frame Analysis**: Identifies leaf functions and stack layout to safely insert redzones.
*   **Symbolic Emulation**: The `emulation.py` module provides a lightweight symbolic execution engine (using `Expr` objects) to resolve register values for switch table and pointer analysis.

For details, see [AArch64 Static Analysis and Emulation](#3.4).

---

### Backend Components Mapping

The following table maps the logical responsibilities of the backend to their respective implementation files.

| Component | Responsibility | Primary File |
| :--- | :--- | :--- |
| **ELF Parsing** | Loading headers, sections, and relocations. | [librw_arm64/loader.py]() |
| **IR Management** | Maintaining the `Container`, `Function`, and `Section` hierarchy. | [librw_arm64/container.py]() |
| **Symbolization** | Converting absolute addresses to labels (ADRP/ADD). | [librw_arm64/rw.py]() |
| **Liveness Analysis** | Identifying registers available for instrumentation. | [librw_arm64/analysis/register.py]() |
| **Value Resolution** | Symbolic emulation for jump table targets. | [librw_arm64/emulation.py]() |
| **Utilities** | AArch64 register maps and instruction helpers. | [librw_arm64/util/arm_util.py]() |

**Diagram: Rewriting Pipeline Flow**
```mermaid
sequenceDiagram
    participant B as Binary (ELF)
    participant L as Loader
    participant C as Container
    participant R as Rewriter
    participant A as Analysis
    participant S as Assembly (.s)

    B->>L: Ingest
    L->>L: recover_functions()
    L->>C: populate(sections, functions)
    C->>A: analyze(liveness, stack)
    A->>C: update_fn_analysis()
    C->>R: symbolize()
    R->>R: resolve_global_accesses()
    R->>S: dump()
```
Sources: [librw_arm64/loader.py:94-115](), [librw_arm64/rw.py:25-50](), [librw_arm64/container.py:441-455]()

---

