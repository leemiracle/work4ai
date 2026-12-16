<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 2 Python Toolchain · fetched 2026-11-16 -->

# Python Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/01-xbe-parsing.md](docs/pipeline/01-xbe-parsing.md)
- [tools/README.md](tools/README.md)
- [tools/__init__.py](tools/__init__.py)

</details>



The **Python Toolchain** is a multi-stage pipeline designed to transform an opaque Xbox Executable (XBE) into human-readable, compilable C source code. This pipeline performs the heavy lifting of static analysis, function boundary detection, library identification, and instruction-level translation.

The toolchain is implemented as a series of Python modules located in the `tools/` directory [tools/__init__.py:1-7](). Each stage consumes the output of the previous stage, refining the metadata until the final C code is generated.

### Pipeline Architecture

The following diagram illustrates the data flow from the raw `default.xbe` through the five primary stages of the toolchain.

**Toolchain Pipeline Flow**
```mermaid
graph TD
    XBE["default.xbe"] --> P["1. xbe_parser"]
    P -- "Section Map & Kernel Thunks" --> D["2. disasm"]
    D -- "functions.json & xrefs.json" --> F["3. func_id"]
    F -- "Classified Function DB" --> R["4. recomp"]
    R -- "gen/*.c & gen/*.h" --> C["Compilable C Source"]
    
    G["5. Ghidra Integration"] -. "Symbol Names" .-> F
    G -. "Symbol Names" .-> R
```
*Sources: [tools/README.md:13-53]()*

---

### 1. XBE Parsing
The first stage, `tools.xbe_parser`, extracts structural metadata from the XBE file. It handles the decryption of header fields and maps the internal sections (e.g., `.text`, `.data`, `.rdata`) to their intended virtual addresses (VA) in the Xbox memory map [tools/README.md:57-73]().

*   **Key Responsibilities:**
    *   Decoding the entry point and kernel thunk table using XOR keys (`0xA8FC57AB` for retail) [docs/pipeline/01-xbe-parsing.md:75-94]().
    *   Extracting the XDK version and statically linked library stamps [tools/README.md:68-73]().
    *   Identifying the BSS region by comparing Raw Size vs. Virtual Size in the section table [docs/pipeline/01-xbe-parsing.md:135-136]().

For details, see [XBE Parsing](#2.1).

---

### 2. Disassembly Engine
The `tools.disasm` module performs static analysis on the executable sections identified by the parser. It uses the Capstone engine to convert raw bytes into x86 instructions and attempts to reconstruct the program's control flow [tools/README.md:92-106]().

*   **Key Responsibilities:**
    *   **Linear Sweep:** Identifying function prologues (e.g., `push ebp; mov ebp, esp`) [tools/README.md:108-108]().
    *   **Recursive Descent:** Following `call` and `jmp` targets to discover code unreachable by linear sweep [tools/README.md:109-109]().
    *   **Cross-Reference Tracking:** Building a comprehensive call graph (`xrefs.json`) [tools/README.md:110-117]().

For details, see [Disassembly Engine](#2.2).

---

### 3. Function Identification
The `tools.func_id` stage classifies the thousands of detected functions into logical categories. This is critical for the recompilation process, as library functions (like CRT or RenderWare) can often be handled differently than core game logic [tools/README.md:128-134]().

*   **Key Strategies:**
    *   **Signature Matching:** Identifying C Runtime (CRT) and XDK library functions [tools/README.md:146-147]().
    *   **Vtable Scanning:** Associating functions with C++ classes by analyzing virtual method tables [tools/README.md:149-149]().
    *   **Label Propagation:** Using known entry points to infer the names of child functions [tools/README.md:142-152]().

For details, see [Function Identification](#2.3).

---

### 4. x86-to-C Lifting
The core of the toolchain is `tools.recomp`. This module translates x86 machine code into equivalent C statements that operate on a virtual register state (e.g., `g_eax`, `g_esp`) [tools/README.md:167-174]().

*   **Key Responsibilities:**
    *   **Basic Block Construction:** Breaking functions into blocks terminated by control flow instructions.
    *   **Instruction Translation:** Mapping x86 opcodes to C macros (e.g., `push ebp` becomes `PUSH32(esp, g_seh_ebp)`) [tools/README.md:194-201]().
    *   **ICALL Emission:** Generating indirect call dispatchers for targets that cannot be determined statically [tools/README.md:123-125]().

For details, see [x86-to-C Lifting](#2.4).

---

### 5. Ghidra Integration
While the pipeline is automated, complex games require manual reverse engineering. The `tools/ghidra_naming` workflow allows developers to export symbol names and function boundaries from Ghidra and re-inject them into the Python toolchain [tools/README.md:213-218]().

*   **Key Responsibilities:**
    *   Exporting `.json` symbol maps from Ghidra projects.
    *   Overriding automated names in `functions.json` with descriptive, manually-vetted names.
    *   Seeding the disassembler with known function starts that automated analysis missed.

For details, see [Ghidra Integration and Naming Tools](#2.5).

---

### 6. XMV Video Demuxer
The `tools.xmv` module is a specialized utility for handling Xbox Media Video files. These are often stored in dedicated sections of the XBE or as external assets [tools/README.md:219-222]().

*   **Key Responsibilities:**
    *   Parsing XMV container headers.
    *   Demuxing video and audio streams for playback in the recompiled engine.

For details, see [XMV Video Demuxer](#2.6).

---

### Toolchain Data Entities

The following diagram maps the logical stages of the toolchain to the specific Python modules and data structures used in the codebase.

**Toolchain Code Association**
```mermaid
graph LR
    subgraph "Logic (Python Modules)"
        XBEP["tools.xbe_parser"]
        DIS["tools.disasm"]
        FID["tools.func_id"]
        REC["tools.recomp"]
    end

    subgraph "Data Entities (Code Objects)"
        HDR["XbeHeader"]
        SEC["XbeSection"]
        FNC["FunctionDatabase"]
        INST["InstructionTranslator"]
    end

    XBEP --> HDR
    XBEP --> SEC
    DIS --> FNC
    FID --> FNC
    REC --> INST
```
*Sources: [tools/__init__.py:1-7](), [tools/README.md:57-190]()*

### Summary of Output Artifacts

| Artifact | Generated By | Description |
| :--- | :--- | :--- |
| `functions.json` | `tools.disasm` | List of all detected function boundaries and metadata [tools/README.md:116-116](). |
| `xrefs.json` | `tools.disasm` | Global cross-reference map for calls and data access [tools/README.md:117-117](). |
| `recomp_*.c` | `tools.recomp` | The actual lifted C source code [tools/README.md:187-187](). |
| `recomp_dispatch.c`| `tools.recomp` | Binary-search table for resolving runtime indirect calls [tools/README.md:188-188](). |

*Sources: [tools/README.md:113-120](), [tools/README.md:184-191]()*

---

