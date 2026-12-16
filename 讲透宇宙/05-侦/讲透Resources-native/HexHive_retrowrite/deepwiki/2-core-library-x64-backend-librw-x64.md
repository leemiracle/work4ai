<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 2 Core Library: x64 Backend (librw_x64) · fetched 2026-11-16 -->

# Core Library: x64 Backend (librw_x64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/__init__.py](librw_x64/__init__.py)
- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)

</details>



The `librw_x64` library is the core backend responsible for the static rewriting of x86_64 ELF binaries. It implements a multi-stage pipeline that transforms a compiled binary into a symbolic assembly representation, allowing for arbitrary instrumentation before re-assembling the result.

The backend is designed to handle Position Independent Executables (PIE) and provides robust support for complex x64 features, including RIP-relative addressing, jump tables, and C++ exception handling metadata.

### System Architecture Overview

The following diagram illustrates the flow of data from a raw ELF binary through the `librw_x64` components to produce an instrumented assembly file.

**Diagram: x64 Rewriting Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["ELF Binary (PIE)"]
        ASM["Instrumented Assembly (.s)"]
    end

    subgraph "Code Entity Space: librw_x64"
        Loader["Loader (loader.py)"]
        Cont["Container (container.py)"]
        RW["Rewriter (rw.py)"]
        Sym["Symbolizer (rw.py)"]
        Analysis["Analysis Passes (analysis/)"]
    end

    Binary --> Loader
    Loader -->|"instantiates"| Cont
    Cont --> RW
    RW -->|"calls"| Sym
    Sym -->|"populates"| Cont
    Analysis -->|"annotates"| Cont
    RW -->|"dump()"| ASM
```
**Sources:** [librw_x64/loader.py:17-21](), [librw_x64/rw.py:23-59](), [librw_x64/rw.py:74-80]()

---

### x64 Loader and ELF Parsing
The `Loader` class in `librw_x64/loader.py` is the entry point for the backend. It uses `pyelftools` to parse the ELF structure and extract necessary metadata. Its primary responsibilities include:
*   **Validation:** Ensuring the binary is a Position Independent Executable (PIE) via `is_pie()`.
*   **Function Discovery:** Populating the `Container` with `Function` objects by parsing the symbol table and `.init_array`.
*   **Data Extraction:** Loading sections like `.data`, `.rodata`, and `.bss` into `DataSection` objects.
*   **Relocation Mapping:** Extracting relocation entries to assist the symbolization process.

For details, see [x64 Loader and ELF Parsing](#2.1).

**Sources:** [librw_x64/loader.py:23-26](), [librw_x64/loader.py:46-57](), [librw_x64/loader.py:99-141]()

---

### x64 Container: IR Data Structures
The `Container` serves as the Intermediate Representation (IR) for the binary. It acts as a centralized repository for all discovered functions, data sections, and relocations. Key classes include:
*   `Function`: Stores a collection of `InstructionWrapper` objects (the instruction cache).
*   `InstructionWrapper`: A wrapper around Capstone-disassembled instructions that supports instrumentation hooks.
*   `DataSection`: Manages raw bytes and `DataCell` objects for global variables.
*   `InstrumentedInstruction`: A specialized class used to inject new assembly snippets into the instruction stream.

For details, see [x64 Container: IR Data Structures](#2.2).

**Sources:** [librw_x64/container.py:24-45](), [librw_x64/container.py:135-162](), [librw_x64/container.py:226-235]()

---

### x64 Rewriter and Symbolizer
The `Rewriter` and `Symbolizer` classes in `librw_x64/rw.py` perform the "heavy lifting" of transformation. 
*   **Symbolization:** This process converts hardcoded memory addresses (e.g., in jump instructions or RIP-relative loads) into symbolic labels. This is critical because instrumentation changes the size of functions, making original offsets invalid.
*   **Complex Metadata:** The rewriter handles C++ exception structures via `LSDATable` and recovers `.eh_frame` information to ensure that stack unwinding still works after rewriting.
*   **Emission:** The `dump()` method iterates through the `Container` and serializes the IR back into a GNU Assembler compatible `.s` file.

For details, see [x64 Rewriter and Symbolizer](#2.3).

**Sources:** [librw_x64/rw.py:74-80](), [librw_x64/rw.py:81-105](), [librw_x64/rw.py:113-130]()

---

### x64 Static Analysis Passes
Before instrumentation occurs, `librw_x64` performs static analysis to provide context to instrumentation tools. These passes are stored in `librw_x64/analysis/`.
*   **RegisterAnalysis:** Determines which registers are "free" (dead) at specific points in a function, allowing instrumentation to avoid unnecessary spills to the stack.
*   **StackFrameAnalysis:** Detects leaf functions and analyzes stack usage to help tools like BASan (Binary AddressSanitizer) manage redzones and stack poisoning safely.

For details, see [x64 Static Analysis Passes](#2.4).

**Sources:** [librw_x64/container.py:154-155](), [rwtools_x64/asan/snippets.py:101-103]()

---

### x64 Kernel Rewriting (KRetrowrite)
The x64 backend includes specialized modules for rewriting Linux Kernel Modules (`.ko` files). Because kernel modules are relocatable objects (`ET_REL`) rather than standard executables, they require different loading and symbolization logic.
*   `kloader.py`: Handles the specific ELF structure of kernel modules.
*   `kcontainer.py`: Manages kernel-specific IR, including section-relative addressing.
*   `krw.py`: Provides the interface for kernel-level instrumentation like KASan.

For details, see [x64 Kernel Rewriting (KRetrowrite): kloader, kcontainer, krw, cftool](#2.5).

**Sources:** [librw_x64/loader.py:26](), [librw_x64/rw.py:59-64]()

---

### Component Interaction
The following table summarizes how the core classes interact during a standard rewriting session:

| Phase | Class | Primary Method | Output/Effect |
| :--- | :--- | :--- | :--- |
| **Loading** | `Loader` | `load_functions()` | Populates `Container.functions` |
| **Disassembly** | `Function` | `disasm()` | Populates `Function.cache` with `InstructionWrapper` |
| **Symbolization** | `Symbolizer` | `symbolize_text_section()` | Converts immediates/offsets to labels |
| **Analysis** | `RegisterAnalysis` | `analyze()` | Fills `Function.analysis` data |
| **Instrumentation** | `Instrumenter` | `instrument()` | Adds `InstrumentedInstruction` to `Function.cache` |
| **Emission** | `Rewriter` | `dump()` | Writes final `.s` file to disk |

**Sources:** [librw_x64/loader.py:46](), [librw_x64/container.py:178](), [librw_x64/rw.py:74](), [librw_x64/rw.py:81]()

---

