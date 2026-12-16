# Page: RetroWrite Overview

# RetroWrite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [demos/kernel_demo/README_FUZZ.md](demos/kernel_demo/README_FUZZ.md)
- [demos/user_demo/Makefile](demos/user_demo/Makefile)
- [retrowrite](retrowrite)

</details>



RetroWrite is a static binary rewriter for x64 and AArch64 architectures that transforms COTS (Commercial Off-The-Shelf) binaries into reassemblable assembly [README.md:3-6](). It achieves this through **symbolization**, a technique that converts absolute memory references into symbolic labels, allowing for the insertion of instrumentation without the overhead associated with dynamic binary translation or the need for original source code [README.md:4-6]().

## Core Goals and Capabilities

The primary goal of RetroWrite is to enable high-performance binary-only security applications, such as **AddressSanitizer (ASan)** and **AFL-based fuzzing** [README.md:62-63](). 

### Feature Support Matrix
RetroWrite's two backends differ in their feature sets and supported binary types [README.md:8-9]():

| Feature | x64 Backend | AArch64 Backend |
| :--- | :--- | :--- |
| **Stripped Binaries** | No (WIP) | Yes [README.md:57]() |
| **Non-PIE Binaries** | No | Yes [README.md:58]() |
| **Kernel Modules** | Yes (KRetrowrite) | No [README.md:61]() |
| **Zero Overhead** | Yes | Yes [README.md:60]() |
| **ASan Support** | Yes | Yes [README.md:63]() |

Sources: [README.md:53-65]()

## Key Concepts

### 1. Symbolization
The core of the RetroWrite pipeline is the conversion of a binary's fixed addresses into a "symbolized" assembly format. This process identifies jump targets, function entry points, and data references, replacing them with labels that an assembler (like `gcc` or `clang`) can relocate [README.md:4-6]().

### 2. Binary Rewriting Pipeline
The rewriting process follows a structured path:
1.  **Loading**: Parsing the ELF header and extracting sections/relocations.
2.  **Symbolization**: Converting raw addresses into symbolic IR.
3.  **Analysis**: Performing static analysis (e.g., register liveness) to find "safe" slots for instrumentation.
4.  **Instrumentation**: Injecting code snippets (e.g., ASan checks).
5.  **Assembly**: Emitting and compiling the new assembly file.

### 3. Instrumentation & Analysis
RetroWrite uses static analysis passes to ensure instrumentation does not corrupt the program state. For example, `RegisterAnalysis` finds free registers to avoid unnecessary stack spilling [retrowrite:41-51]().

## System Orchestration

The `retrowrite` entry-point script acts as the primary orchestrator. It parses CLI arguments, detects the target architecture from the input ELF, and dispatches tasks to the appropriate backend (`librw_x64` or `librw_arm64`) [retrowrite:161-200]().

### Workflow: Binary to Instrumented Assembly
The following diagram illustrates how the top-level script interacts with the core library components to produce symbolized output.

**Pipeline Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User CLI Command"]
    end

    subgraph "Code Entity Space"
        CLI["retrowrite (Entry Point)"]
        Loader["loader.py (librw_*)"]
        RW["rw.py (librw_*)"]
        Analysis["analysis/ (librw_*)"]
        Instr["instrument.py (rwtools_*)"]
        
        User -->|"--asan bin outfile"| CLI
        CLI -->|"[retrowrite:164]"| Loader
        Loader -->| "Populates Container" | RW
        RW -->| "Symbolizes" | Analysis
        Analysis -->| "RegisterAnalysis.analyze" | Instr
        Instr -->| "do_instrument" | RW
        RW -->| "dump()" | Out[".s Assembly File"]
    end
```
Sources: [retrowrite:1-13](), [retrowrite:41-58](), [retrowrite:161-200]()

### Subsystem Relationships
RetroWrite separates the rewriting logic (backends) from the instrumentation logic (tools). This allows the same instrumentation logic (like ASan) to be applied across different architectures with minimal changes to the core symbolizer.

**Backend and Tooling Interaction**
```mermaid
graph LR
    subgraph "Architecture Backends"
        X64["librw_x64"]
        ARM64["librw_arm64"]
    end

    subgraph "Instrumentation Tools"
        ASan["rwtools_x64/asan"]
        AFL["rwtools_arm64/coverage"]
        Kasan["rwtools_x64/kasan"]
    end

    subgraph "Kernel Support"
        KRetro["KRetrowrite (kloader.py)"]
        CF["cftool (Go-based)"]
    end

    X64 --- ASan
    X64 --- Kasan
    ARM64 --- ASan
    ARM64 --- AFL
    KRetro --- CF
    Kasan --- KRetro
```
Sources: [README.md:92-104](), [retrowrite:60-82](), [retrowrite:184-187]()

## Child Pages

For more detailed information on specific components of RetroWrite, please refer to the following pages:

*   **[Getting Started: Installation and CLI Usage](#1.1)**: Details on setting up dependencies like `pyelftools` and `capstone`, and using the `retrowrite` command-line flags.
*   **[Architecture Selection and Pipeline Orchestration](#1.2)**: Deep dive into how the main script detects architectures and manages the `analysis_cache` [retrowrite:14-38]() to speed up repeated runs.

Sources: [retrowrite:14-38](), [README.md:34-40](), [README.md:67-89]()

---

# Page: Getting Started: Installation and CLI Usage

# Getting Started: Installation and CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [demos/kernel_demo/README_FUZZ.md](demos/kernel_demo/README_FUZZ.md)
- [demos/user_demo/Makefile](demos/user_demo/Makefile)
- [retrowrite](retrowrite)

</details>



RetroWrite is a static binary rewriter for x64 and AArch64 that utilizes symbolization (reassemblable assembly) to instrument binaries without source code [README.md:1-6](). This page provides the technical details for setting up the environment and utilizing the primary command-line interface.

## General Setup and Dependencies

RetroWrite is implemented in Python 3.6 [README.md:36-36](). It relies on several core dependencies for ELF parsing and instruction disassembly.

### System Requirements
* **Python 3.6+**: The core logic is written in Python.
* **Capstone Engine**: Used for multi-architecture disassembly.
* **pyelftools**: Used for parsing ELF structures and relocations [README.md:36-36]().
* **GCC/Clang**: Required for the assembly and linking stage of the rewritten `.s` files [retrowrite:90-98]().

### Installation Steps
It is recommended to use a virtual environment to manage dependencies and avoid conflicts with system packages [README.md:41-43]().

1. **Clone the repository and submodules**:
   ```bash
   git clone --recursive https://github.com/HexHive/retrowrite.git
   cd retrowrite
   ```
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Installing from `requirements.txt` is preferred over distribution package managers to ensure compatibility with the specific versions of Capstone and pyelftools required [README.md:41-43]().*

### Code Entity Mapping: Dependency Flow
The following diagram illustrates how the `retrowrite` entry point interacts with external libraries and system tools.

**Diagram: RetroWrite Dependency and Tool Integration**
```mermaid
graph TD
    subgraph "Python Space"
        RW_ENTRY["retrowrite (CLI)"]
        PYELF["pyelftools (ELFFile)"]
        CAPSTONE["capstone (Disassembler)"]
    end

    subgraph "System Binaries"
        GCC["gcc / clang / g++"]
        CFTOOL["cftool (Go-based)"]
    end

    RW_ENTRY --> PYELF
    RW_ENTRY --> CAPSTONE
    RW_ENTRY -- "subprocess.check_call" --> CFTOOL
    RW_ENTRY -- "subprocess.check_output" --> GCC
```
Sources: [retrowrite:11-12](), [retrowrite:68-68](), [retrowrite:135-135](), [README.md:36-40]()

---

## Command Line Interface (CLI)

The `retrowrite` script is the unified entry point for both x64 and AArch64 rewriting pipelines.

### Positional Arguments
1. `bin`: The path to the input ELF binary [retrowrite:164-164]().
2. `outfile`: The path for the generated symbolized assembly (`.s`) file [retrowrite:165-165]().

### Primary Flags and Options

| Flag | Description | Implementation Detail |
| :--- | :--- | :--- |
| `-a`, `--assemble` | Automatically invokes the system compiler to turn the `.s` output into a final binary [retrowrite:167-168](). | Calls `assemble()` function [retrowrite:84-158](). |
| `-A`, `--asan` | Enables Binary AddressSanitizer (BASan) instrumentation [retrowrite:170-171](). | Invokes `asan()` wrapper [retrowrite:52-58](). |
| `-m`, `--module` | Loads a custom instrumentation pass from `rwtools_x64` or `rwtools_arm64` [retrowrite:173-174](). | Uses `importlib` to load modules [retrowrite:10-10](). |
| `-k`, `--kernel` | Enables kernel module rewriting mode (x64 only) [retrowrite:184-185](). | Changes loader to handle `ET_REL` files. |
| `--kcov` | Instruments kernel modules with kcov coverage [retrowrite:186-187](). | Specific to x64 KRetrowrite. |
| `-c`, `--cache` | Saves/loads register analysis results to a `.analysis_cache` file [retrowrite:188-189](). | Calls `load_analysis_cache` / `save_analysis_cache` [retrowrite:14-39](). |
| `--ignore-no-pie` | Forces processing of non-Position Independent Executables [retrowrite:190-190](). | Bypasses `is_pie()` safety checks. |

### The Assembly Pipeline (`--assemble`)
When the `-a` flag is used, RetroWrite parses metadata comments embedded at the end of the generated assembly file to reconstruct the original linking environment [retrowrite:86-91]().

**Data Flow in `assemble()`:**
1. **Metadata Extraction**: Reads the last 4096 bytes of the `.s` file to find `DEPENDENCY:`, `LIB_PATH:`, `CC:`, and `SECTION:` tags [retrowrite:88-101]().
2. **Flag Construction**: 
    * Converts dependencies into `-l:` flags [retrowrite:112-113]().
    * Maps section addresses to `--section-start` linker flags to preserve memory layout [retrowrite:117-118]().
    * Detects if the binary should be `-pie` or `-no-pie` based on `NOPIE` metadata [retrowrite:127-127]().
3. **Execution**: Executes the final command string via `subprocess.check_output` [retrowrite:132-135]().

Sources: [retrowrite:84-135](), [retrowrite:161-200]()

---

## Quick-Start Walkthroughs

### x64 Target: BASan Instrumentation
To instrument a userspace x64 binary with AddressSanitizer:

1. **Symbolize and Instrument**:
   ```bash
   retrowrite --asan /bin/ls ls_asan.s
   ```
   *Note: The binary must be a Position Independent Executable (PIE) and not stripped for x64 [README.md:141-142]().*

2. **Assemble and Link**:
   ```bash
   gcc ls_asan.s -lasan -o ls_asan
   ```
   If you encounter an undefined reference to `__asan_init_v4`, use `sed` to patch the assembly to `__asan_init` [README.md:157-159]().

### AArch64 Target: BASan with Auto-Assembly
AArch64 instrumentation often requires complex linker flags (e.g., `-march=armv8.1-a+crc+crypto+sve`) which are handled automatically by the `-a` flag [retrowrite:124-124]().

1. **Full Pipeline**:
   ```bash
   retrowrite --asan -a /path/to/aarch64_bin aarch64_asan_bin
   ```
   This command performs loading, symbolization, ASan instrumentation, and invokes the compiler to produce the final `aarch64_asan_bin` executable [README.md:161-166]().

### Kernel Module (KRetrowrite)
Rewriting kernel modules (`.ko` files) involves an external tool called `cftool` for register liveness analysis [retrowrite:68-68]().

1. **Instrumenting a Module**:
   ```bash
   retrowrite --kernel --asan demo_module.ko demo_module_asan.s
   ```
2. **Workflow Detail**:
   * The `asank()` function dumps control-flow information to a temporary file [retrowrite:63-65]().
   * `cftool` is called to analyze registers [retrowrite:68-68]().
   * Results are loaded back into the function analysis objects [retrowrite:72-81]().

**Diagram: KRetrowrite Analysis Flow**
```mermaid
graph LR
    subgraph "retrowrite (Python)"
        K_RW["asank()"]
        LOADER["loader.container"]
    end

    subgraph "External Tooling"
        CF_FILE["Temporary CF Info"]
        REGS_FILE["Temporary Regs JSON"]
        CFTOOL_BIN["cftool (Go)"]
    end

    K_RW -- "dump_cf_info()" --> CF_FILE
    CF_FILE --> CFTOOL_BIN
    CFTOOL_BIN -- "Register Analysis" --> REGS_FILE
    REGS_FILE -- "json.load()" --> K_RW
    K_RW -- "Update fn.analysis" --> LOADER
```
Sources: [retrowrite:60-82](), [demos/kernel_demo/README_FUZZ.md:32-38]()

---

# Page: Architecture Selection and Pipeline Orchestration

# Architecture Selection and Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [demos/kernel_demo/README_FUZZ.md](demos/kernel_demo/README_FUZZ.md)
- [demos/user_demo/Makefile](demos/user_demo/Makefile)
- [retrowrite](retrowrite)

</details>



The `retrowrite` entry-point script acts as the central coordinator for the binary rewriting pipeline. It handles target architecture detection, backend selection (x64 vs. AArch64), and manages the sequential execution of loading, analysis, symbolization, instrumentation, and re-assembly.

## Architecture Detection and Backend Selection

When a binary is passed to the `retrowrite` script, it first opens the file using `ELFFile` to inspect the ELF header [retrowrite:210-213](). The script identifies the target architecture by checking the `e_machine` field:
* **EM_X86_64**: Selects the `librw_x64` backend [retrowrite:215-217]().
* **EM_AARCH64**: Selects the `librw_arm64` backend [retrowrite:222-224]().

If the architecture is unsupported, the script terminates with an error [retrowrite:228-230]().

### Backend Dispatch Logic
The script uses dynamic imports and conditional logic to load the appropriate modules based on the detected architecture. For x64, it imports components from `librw_x64` and `rwtools_x64` [retrowrite:233-242](), while for AArch64 it utilizes `librw_arm64` and `rwtools_arm64` [retrowrite:256-263]().

### Pipeline Orchestration Diagram
The following diagram illustrates the flow from initial binary input to the final instrumented assembly or binary output.

**Figure 1: Retrowrite Pipeline Flow**
```mermaid
graph TD
    subgraph "Entry Point [retrowrite]"
        START["Binary Input"] --> ELF_HDR["ELF Header Detection"]
        ELF_HDR -- "EM_X86_64" --> X64_PATH["librw_x64 Backend"]
        ELF_HDR -- "EM_AARCH64" --> ARM_PATH["librw_arm64 Backend"]
    end

    subgraph "x64 Pipeline [librw_x64]"
        X64_PATH --> X64_LOAD["Loader.load()"]
        X64_LOAD --> X64_SYM["Rewriter.symbolize()"]
        X64_SYM --> X64_ANA["RegisterAnalysis / StackFrameAnalysis"]
        X64_ANA --> X64_INST["Instrument.do_instrument()"]
        X64_INST --> X64_DUMP["Rewriter.dump()"]
    end

    subgraph "AArch64 Pipeline [librw_arm64]"
        ARM_PATH --> ARM_LOAD["Loader.load()"]
        ARM_LOAD --> ARM_SYM["Rewriter.symbolize()"]
        ARM_SYM --> ARM_INST["Instrument.do_instrument()"]
        ARM_INST --> ARM_DUMP["Rewriter.dump()"]
    end

    X64_DUMP --> ASM_OUT["ASM Output (.s)"]
    ARM_DUMP --> ASM_OUT
    
    ASM_OUT --> ASSEMBLE_CHECK{"--assemble?"}
    ASSEMBLE_CHECK -- "Yes" --> GCC_LINK["assemble() function"]
    GCC_LINK --> BIN_OUT["Instrumented Binary"]
```
**Sources:** [retrowrite:210-230](), [retrowrite:233-263](), [retrowrite:273-301]().

## Pipeline Stages

The rewriting process is divided into several discrete stages orchestrated by the main script:

1.  **Loading**: The `Loader` class (either `librw_x64.loader` or `librw_arm64.loader`) parses the ELF file, identifies functions, and populates the `Container` IR [retrowrite:244](), [retrowrite:265]().
2.  **Symbolization**: The `Rewriter` class (e.g., `librw_x64.rw.Rewriter`) transforms raw addresses and offsets into symbolic labels, enabling the binary to be reassembled [retrowrite:246](), [retrowrite:267]().
3.  **Analysis**: For instrumentation passes like ASan, static analysis is performed to determine register liveness and stack frame layouts [retrowrite:41-51]().
4.  **Instrumentation**: The selected instrumentation module (e.g., `rwtools_x64.asan.instrument.Instrument`) modifies the IR to insert checks or coverage tracking [retrowrite:55-56]().
5.  **Assembly Emission**: The `dump()` method of the rewriter serializes the `Container` back into a reassemblable `.s` file [retrowrite:253](), [retrowrite:270]().
6.  **Re-assembly (Optional)**: If the `-a` or `--assemble` flag is provided, the `assemble()` function is called to invoke the system compiler (GCC/Clang) to produce the final executable [retrowrite:84-158]().

**Sources:** [retrowrite:41-58](), [retrowrite:84-158](), [retrowrite:244-270]().

## Analysis Cache Mechanism

To speed up the rewriting process, particularly for the computationally expensive `RegisterAnalysis` required by ASan, RetroWrite implements a JSON-based analysis cache [retrowrite:189]().

*   **Cache Loading**: The `load_analysis_cache` function reads a `.analysis_cache` file and populates the `analysis` dictionary of each function in the `Container` [retrowrite:14-26]().
*   **Cache Saving**: After analysis is complete, `save_analysis_cache` extracts the "free_registers" data from the IR and persists it to disk [retrowrite:28-38]().
*   **Orchestration**: The `analyze_registers` function checks for the `--cache` flag. It attempts to load existing data; if the cache is missing or disabled, it runs the full `RegisterAnalysis.analyze()` and then saves the results [retrowrite:41-50]().

**Sources:** [retrowrite:14-51](), [retrowrite:188-189]().

## Kernel Orchestration (KRetrowrite)

For x64 kernel modules, the orchestration changes to accommodate the `cftool` external dependency [retrowrite:184-185]().

The `asank` function handles this specific pipeline:
1.  It performs `StackFrameAnalysis` on the module [retrowrite:61]().
2.  It dumps control-flow information to a temporary file using `rw.dump_cf_info()` [retrowrite:65]().
3.  It invokes the Go-based `cftool` via a subprocess to perform register liveness analysis [retrowrite:68]().
4.  It parses the resulting JSON from `cftool` and updates the function analysis structures in the loader's container [retrowrite:70-81]().

**Sources:** [retrowrite:60-82](), [retrowrite:184-185]().

## Assembly and Linking Logic

The `assemble()` function in the main script automates the complex task of linking the generated assembly [retrowrite:84](). It performs several key tasks:

| Feature | Implementation |
| :--- | :--- |
| **Dependency Tracking** | Reads `DEPENDENCY:` and `LIB_PATH:` comments from the end of the generated `.s` file [retrowrite:93-96](). |
| **Section Alignment** | Extracts `SECTION:` metadata to ensure the new binary preserves specific section start addresses via `-Wl,--section-start` [retrowrite:99-101](), [retrowrite:117-118](). |
| **PIE/Shared Support** | Detects if the target should be built as `-pie`, `-no-pie`, or `-shared` based on metadata [retrowrite:127-128](). |
| **Compiler Invocation** | Constructs a command line for the compiler (defaulting to `g++`) including necessary flags like `-nostartfiles` and architecture-specific extensions [retrowrite:132-135](). |

**Sources:** [retrowrite:84-158]().

---

# Page: Core Library: x64 Backend (librw_x64)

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

# Page: x64 Loader and ELF Parsing

# x64 Loader and ELF Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/disasm.py](librw_x64/disasm.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)

</details>



The x64 Loader is the entry point for the `librw_x64` backend, responsible for transforming a physical ELF binary into the `Container` intermediate representation. It handles binary validation, section extraction, and the initial discovery of functions and data structures.

## Binary Validation and Metadata

Before processing, the loader performs checks to ensure the binary is compatible with the RetroWrite rewriting pipeline. RetroWrite primarily targets **Position Independent Executables (PIE)** to facilitate the movement of code and data during instrumentation.

### PIE and Stripped Checks
*   **`is_pie()`**: Validates that the ELF type is `ET_DYN` and the base load address is `0` `[librw_x64/loader.py:23-26]()`, `[librw_x64/loader.py:41-44]()`.
*   **`is_stripped()`**: Checks for the existence of the `.symtab` section. If missing, or if the `main` symbol cannot be resolved, the binary is flagged as stripped `[librw_x64/loader.py:28-39]()`.

## Function Discovery and Loading

Function loading is driven by a provided list of function symbols (typically derived from the symbol table). The loader extracts raw bytes from the `.text` section and populates `Function` objects within the `Container`.

### The `load_functions` Pipeline
1.  **Text Extraction**: The loader locates the `.text` section and its base address `[librw_x64/loader.py:47-49]()`.
2.  **Function Creation**: For each entry in the function list, it slices the `.text` data and creates a `Function` object, replacing `@` in names with `_` for assembly compatibility `[librw_x64/loader.py:50-57]()`.
3.  **`.init_array` Recovery**: The loader specifically parses `.init_array` to ensure initialization functions are captured. If a pointer in `.init_array` points to a location not yet identified as a function, the loader attempts to "discover" it by calculating the size based on the distance to the next known function `[librw_x64/loader.py:59-83]()`.

### Data Flow: ELF to Container IR
The following diagram illustrates how the `Loader` class maps ELF structures to the `librw_x64` internal IR.

**Loader Entity Mapping**
```mermaid
graph TD
    subgraph "ELF Binary (Disk)"
        ELF_H["ELF Header"]
        SEC_TEXT[".text section"]
        SEC_DATA[".data / .rodata"]
        SYM_TAB[".symtab"]
    end

    subgraph "librw_x64 Code Entities"
        L["Loader (loader.py)"]
        C["Container (container.py)"]
        F["Function (container.py)"]
        DS["DataSection (container.py)"]
    end

    L -- "is_pie()" --> ELF_H
    L -- "load_functions()" --> SEC_TEXT
    L -- "get_symbol_by_name()" --> SYM_TAB
    F -- "disasm()" --> C
    L -- "add_function()" --> C
    L -- "add_section()" --> C
    SEC_DATA -- "load_data_sections()" --> DS
```
Sources: `[librw_x64/loader.py:17-21]()`, `[librw_x64/loader.py:46-57]()`, `[librw_x64/container.py:24-45]()`, `[librw_x64/container.py:135-143]()`.

## Data Section Loading

The loader iterates through a list of required data sections (e.g., `.rodata`, `.data`, `.bss`, `.init_array`) to populate the `Container`'s `DataSection` objects.

*   **Standard Sections**: Sections like `.data` and `.rodata` are loaded as raw bytes. If the actual data length is less than the section size (common in `.bss`), it is padded with null bytes `[librw_x64/loader.py:132-135]()`.
*   **`.init_array` Filtering**: During loading, the loader identifies pointers to `frame_dummy`. In many modern GCC binaries, these are stripped out to prevent unnecessary symbolization issues during relocation processing `[librw_x64/loader.py:123-125]()`.
*   **PLT and GOT Handling**: The loader identifies the `.plt`, `.plt.sec`, and `.plt.got` sections. It stores their base addresses and sizes in the `Container` and uses `disasm_bytes` to parse PLT entries for symbolization later `[librw_x64/loader.py:143-155]()`.

Sources: `[librw_x64/loader.py:99-141]()`, `[librw_x64/loader.py:143-160]()`.

## Relocation Extraction

Relocations are critical for the symbolization process. The loader extracts them from sections like `.rela.text`, `.rela.dyn`, and `.rela.plt`.

| Relocation Section | Target/Usage |
| :--- | :--- |
| `.rela.text` | Used to symbolize immediate values and offsets within code `[librw_x64/loader.py:161-165]()`. |
| `.rela.dyn` | Global variables and dynamic symbols `[librw_x64/loader.py:161-165]()`. |
| `.rela.plt` | External function calls via the Procedure Linkage Table `[librw_x64/loader.py:161-165]()`. |

The extracted relocations are stored in the `Container.relocations` dictionary, indexed by the section name they apply to `[librw_x64/container.py:109-110]()`.

### Loading Process Sequence
The following diagram describes the operational sequence of the `Loader` when initializing the rewriting environment.

**x64 Loading Sequence**
```mermaid
sequenceDiagram
    participant CLI as "retrowrite CLI"
    participant L as "Loader"
    participant ELF as "pyelftools (ELFFile)"
    participant C as "Container"

    CLI->>L: __init__(filename)
    L->>ELF: open(filename)
    L->>C: __init__()
    CLI->>L: is_pie()
    L->>ELF: iter_segments()
    CLI->>L: load_functions(fnlist)
    L->>ELF: get_section_by_name(".text")
    L->>C: add_function(Function)
    CLI->>L: load_data_sections(seclist)
    L->>ELF: get_section_by_name(".data/.rodata")
    L->>C: add_section(DataSection)
    CLI->>C: add_relocations(relocs)
```
Sources: `[librw_x64/loader.py:18-21]()`, `[librw_x64/loader.py:46-57]()`, `[librw_x64/loader.py:99-103]()`, `[librw_x64/container.py:109-110]()`.

---

# Page: x64 Container: IR Data Structures

# x64 Container: IR Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)

</details>



This page details the Intermediate Representation (IR) used by the x64 backend of RetroWrite. The IR is designed to be a "symbolized" representation of the binary, allowing for arbitrary instrumentation and transformation before being serialized back into assembly. The primary data structures are defined in `librw_x64/container.py`.

## The Container Architecture

The `Container` class serves as the root object for a rewritten binary. It maintains the global state, including functions, data sections, relocations, and external imports.

### Key Components
*   **Functions**: A dictionary mapping start addresses to `Function` objects [librw_x64/container.py:26-27]().
*   **Sections**: A dictionary of `DataSection` objects representing the binary's data segments [librw_x64/container.py:28]().
*   **Relocations**: A mapping of section names to lists of relocation entries [librw_x64/container.py:30]().
*   **PLT/GOT Information**: Tracks Procedure Linkage Table (PLT) and Global Offset Table (GOT) bases and entries for resolving external calls [librw_x64/container.py:34-40]().

### Data Flow: Container Initialization
The `Loader` populates the `Container` during the initial phase of rewriting.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `add_function` | Adds a `Function` object and handles name collisions by appending the address [librw_x64/container.py:46-55](). | `librw_x64/container.py` |
| `add_section` | Registers a `DataSection` [librw_x64/container.py:56-57](). | `librw_x64/container.py` |
| `add_globals` | Maps global symbols to their respective data sections [librw_x64/container.py:59-80](). | `librw_x64/container.py` |
| `attach_loader` | Links the container back to the ELF loader for metadata access [librw_x64/container.py:96-97](). | `librw_x64/container.py` |

**Sources:** [librw_x64/container.py:24-133](), [librw_x64/loader.py:21-21]()

## Function and Instruction IR

The `Function` class represents a disassembled function. It contains a "cache" of `InstructionWrapper` objects, which is the sequence of instructions that will be modified or emitted.

### Function Structure
A `Function` object tracks:
*   **Instruction Cache**: A list of `InstructionWrapper` or `InstrumentedInstruction` objects [librw_x64/container.py:138]().
*   **Analysis Results**: A dictionary (`self.analysis`) used by static analysis passes (e.g., register liveness) to store metadata [librw_x64/container.py:155]().
*   **Control Flow**: Basic block starts (`bbstarts`) and successor information (`nexts`) [librw_x64/container.py:142-150]().

### Instruction Wrappers
RetroWrite uses two primary classes for instructions:
1.  **`InstructionWrapper`**: A thin wrapper around a Capstone-disassembled instruction [librw_x64/container.py:328]().
2.  **`InstrumentedInstruction`**: A special wrapper used to inject arbitrary assembly code into the instruction stream [librw_x64/container.py:346]().

### Code Entity Relationship: Instruction Hierarchy
Title: Instruction IR Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Disassembled Instruction"]
        B["Instrumentation Code"]
        C["Symbolic Label"]
    end

    subgraph "Code Entity Space"
        A --- D["InstructionWrapper"]
        B --- E["InstrumentedInstruction"]
        D --- F["self.mnemonic / self.op_str"]
        E --- G["self.code"]
        H["Function.cache"] --- D
        H --- E
    end
    
    Sources["Sources: librw_x64/container.py:138, 328-360"]
```

**Sources:** [librw_x64/container.py:135-200](), [librw_x64/container.py:328-360]()

## Data Sections and Data Cells

Data sections (like `.data` or `.rodata`) are broken down into `DataCell` objects. This allows RetroWrite to symbolize specific pointers within a data blob while keeping the rest as raw bytes.

### DataSection Class
The `DataSection` manages the layout of a section. When `load()` is called, it iterates through the raw bytes and creates `DataCell` objects [librw_x64/container.py:269-286]().

### DataCell Class
A `DataCell` represents a unit of data, which can be:
*   **Raw Bytes**: Emitted using `.byte` [librw_x64/container.py:321]().
*   **Symbolic Reference**: A pointer that has been symbolized, emitted as a label [librw_x64/container.py:324]().

### Code Entity Relationship: Data Representation
Title: Data Section IR Structure
```mermaid
graph TD
    subgraph "librw_x64/container.py"
        DS["DataSection"]
        DC["DataCell"]
        SZ["SzPfx"]
    end

    DS -- "contains" --> DC
    DC -- "uses" --> SZ
    
    DS -- "add_global()" --> G["Global Symbol"]
    DS -- "add_reloc()" --> R["Relocation"]
    
    DC -- "render via" --> S["__str__"]
    S -- "outputs" --> ASM[".byte / .quad / label"]
end

Sources["Sources: librw_x64/container.py:10-22, 252-326"]
```

**Sources:** [librw_x64/container.py:10-22](), [librw_x64/container.py:252-326]()

## Instrumentation Hooks

The IR supports "Before" and "After" hooks on instructions. Instrumentation passes (like ASan) use these to insert code without manually rebuilding the instruction list.

### Hook Implementation
*   **`before` / `after`**: Every `InstructionWrapper` has `before` and `after` lists [librw_x64/container.py:334-335]().
*   **Insertion**: When an instrumentation pass wants to add code, it appends an `InstrumentedInstruction` to these lists [librw_x64/container.py:356-360]().
*   **Serialization**: During `Function.__str__`, the container iterates through the `cache` and renders `before` hooks, then the instruction itself, then `after` hooks [librw_x64/container.py:230-244]().

**Sources:** [librw_x64/container.py:226-248](), [librw_x64/container.py:334-360]()

## Assembly Serialization (`__str__`)

The final stage of the RetroWrite pipeline is converting the IR back into a `.s` file. This is handled by the `__str__` methods of the IR classes.

| Class | Serialization Logic |
| :--- | :--- |
| `Container` | Not directly serialized; the `Rewriter.dump()` method orchestrates the output [librw_x64/rw.py:81-106](). |
| `Function` | Emits `.globl`/`.local`, `.type`, labels, and iterates through the instruction cache [librw_x64/container.py:201-250](). |
| `DataSection` | Emits `.section` headers, alignment, and iterates through `DataCell` objects [librw_x64/container.py:288-305](). |
| `InstructionWrapper` | Emits the mnemonic and operands, preceded by any `before` hooks and followed by `after` hooks [librw_x64/container.py:337-344](). |
| `DataCell` | Emits the appropriate assembly directive (e.g., `.quad`, `.byte`) based on the data size [librw_x64/container.py:318-326](). |

**Sources:** [librw_x64/container.py:201-250](), [librw_x64/container.py:288-305](), [librw_x64/container.py:337-344](), [librw_x64/rw.py:81-106]()

---

# Page: x64 Rewriter and Symbolizer

# x64 Rewriter and Symbolizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/disasm.py](librw_x64/disasm.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)

</details>



The x64 Rewriter and Symbolizer are the core components of the `librw_x64` backend responsible for elevating a raw binary into a symbolic assembly representation. This process involves transforming absolute addresses, RIP-relative offsets, and control-flow targets into relocatable labels that can be manipulated by instrumentation passes and subsequently re-assembled.

## Symbolization Overview

The symbolization process is orchestrated by the `Rewriter` class and executed by the `Symbolizer` class. It converts raw immediate values and memory displacements into symbolic references by cross-referencing them with ELF relocation entries, function boundaries, and data section definitions.

### Symbolization Pipeline
1.  **Text Section Symbolization**: Iterates through instructions in all functions to identify memory accesses and branch targets.
2.  **Data Section Symbolization**: Scans data sections (e.g., `.data`, `.rodata`) for pointers that require symbolization.
3.  **Control-Flow Recovery**: Identifies basic block boundaries and switch table targets.
4.  **Exception Handling Recovery**: Reconstructs `.eh_frame` and `.gcc_except_table` (LSDA) to maintain C++ exception metadata.

### Data Flow: Raw Binary to Symbolic Assembly
The following diagram illustrates how the `Symbolizer` transforms raw instruction data into the symbolic IR stored in the `Container`.

**Title: Symbolization Data Flow**
```mermaid
graph TD
    subgraph "Loader Space"
        ELF[".elf file"] -- "ELFFile" --> LDR["Loader"]
        LDR -- "Function(bytes)" --> FN["Function Object"]
    end

    subgraph "Symbolization Space"
        FN -- "disasm()" --> IW["InstructionWrapper"]
        SYM["Symbolizer"] -- "symbolize_text_section()" --> IW
        REL["Relocations"] -- "match address" --> SYM
        
        IW -- "RIP-relative" --> RIP["RIP-Relative Target"]
        IW -- "Immediate" --> IMM["Immediate Value"]
        
        SYM -- "resolve" --> LBL["Symbolic Label"]
        LBL -- "update" --> IW
    end

    subgraph "Output Space"
        IW -- "dump()" --> ASM[".s Assembly File"]
    end
```
Sources: [librw_x64/rw.py:74-80](), [librw_x64/loader.py:46-57](), [librw_x64/container.py:178-181]()

## Key Implementation Details

### RIP-Relative Memory Access
On x86_64, many memory accesses use RIP-relative addressing. The `Symbolizer` calculates the absolute target address by adding the instruction's length and the displacement to the current RIP [librw_x64/rw.py:10-11](). If the target falls within a known data section or function, it is replaced with a label [librw_x64/container.py:112-117]().

### Control-Flow Symbolization
The rewriter distinguishes between different types of jumps and calls:
*   **Direct Jumps/Calls**: Targets are converted to function names or local basic block labels (e.g., `.L_addr`) [librw_x64/rw.py:9]().
*   **Switch Tables (Jumptables)**: The rewriter attempts to recover switch tables by identifying `jmp` instructions that use a scaled index (e.g., `jmpq *.L_table(,%rax,8)`).

### Exception Handling and LSDA
For C++ binaries, preserving the exception handling metadata is critical. 
*   **`recover_ehframe`**: Reconstructs Call Frame Information (CFI) by parsing the `.eh_frame` section [librw_x64/rw.py:79]().
*   **`LSDATable`**: This class parses the Language Specific Data Area (LSDA) typically found in `.gcc_except_table` [librw_x64/rw.py:113-130](). It handles `DW_EH_encoding_flags` to decode type tables and call-site filters [librw_x64/rw.py:133-160]().

### The dump() Pipeline
The final stage of the rewriter is the `dump()` method, which serializes the `Container` IR back into AT&T syntax assembly.

**Title: Assembly Emission Pipeline**
```mermaid
graph TD
    RW["Rewriter.dump()"] --> SEC["Data Sections"]
    RW --> TXT["Text Section"]
    
    subgraph "Section Serialization"
        SEC -- "DataSection.__str__" --> DS_ASM[".data / .rodata labels"]
        TXT -- "Function.__str__" --> FN_ASM["Function Labels"]
    end
    
    FN_ASM --> CFI[".cfi_startproc"]
    FN_ASM --> INST["InstructionWrapper.__str__"]
    INST --> INSTR_ASM["Instrumented Instructions"]
    
    DS_ASM --> OUTFD["Output File (.s)"]
    INSTR_ASM --> OUTFD
    CFI --> OUTFD
```
Sources: [librw_x64/rw.py:81-105](), [librw_x64/container.py:201-222]()

## Core Classes and Roles

| Class | File | Role |
| :--- | :--- | :--- |
| `Rewriter` | `librw_x64/rw.py` | High-level orchestrator for symbolization and assembly emission [librw_x64/rw.py:23](). |
| `Symbolizer` | `librw_x64/rw.py` | Performs the heavy lifting of mapping addresses to symbols in text and data [librw_x64/rw.py:75](). |
| `LSDATable` | `librw_x64/rw.py` | Decodes GCC-specific exception handling tables for C++ support [librw_x64/rw.py:113](). |
| `Container` | `librw_x64/container.py` | Holds the IR, including functions, sections, and relocations [librw_x64/container.py:24](). |
| `InstructionWrapper` | `librw_x64/container.py` | Wraps Capstone instructions and manages symbolic operand strings [librw_x64/container.py:226](). |

## Handling Special Sections
The rewriter treats certain GCC-internal functions and sections as "opaque" to avoid breaking the runtime:
*   **`GCC_FUNCTIONS`**: Functions like `_start`, `frame_dummy`, and `__libc_csu_init` are skipped during disassembly and symbolization to prevent re-instrumentation of the entry point and CRT objects [librw_x64/rw.py:24-55]().
*   **`.init_array`**: Pointers in this section are symbolized to ensure that constructors are correctly called in the rewritten binary [librw_x64/loader.py:105-129]().

Sources: [librw_x64/rw.py:1-130](), [librw_x64/loader.py:1-160](), [librw_x64/container.py:1-230]()

---

# Page: x64 Static Analysis Passes

# x64 Static Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/analysis/__init__.py](librw_x64/analysis/__init__.py)
- [librw_x64/analysis/kregister.py](librw_x64/analysis/kregister.py)
- [librw_x64/analysis/kstackframe.py](librw_x64/analysis/kstackframe.py)
- [librw_x64/analysis/register.py](librw_x64/analysis/register.py)
- [librw_x64/analysis/stackframe.py](librw_x64/analysis/stackframe.py)

</details>



Static analysis in RetroWrite's x64 backend is responsible for extracting semantic information from the binary IR that is necessary for safe and efficient instrumentation. These passes operate on the `Container` and `Function` abstractions, populating an `analysis` dictionary within each function to guide subsequent transformation passes.

## Overview of Analysis Architecture

The analysis passes are located in `librw_x64/analysis/`. They typically implement a static `analyze(container)` method that iterates through all discovered functions. Results are stored in `function.analysis`, allowing instrumentation tools (like ASan) to query properties such as register liveness or stack frame characteristics [librw_x64/analysis/register.py:120-125](), [librw_x64/analysis/stackframe.py:45-49]().

### Analysis Data Flow
The following diagram illustrates how analysis results are generated and consumed within the `librw_x64` pipeline.

**Analysis Result Propagation**
```mermaid
graph TD
    subgraph "Librw_x64 Analysis"
        A["RegisterAnalysis.analyze(container)"] --> B["Register Liveness Map"]
        C["StackFrameAnalysis.analyze(container)"] --> D["Leaf Function Detection"]
    end

    B --> E["Function.analysis['free_registers']"]
    D --> F["Function.analysis['is_leaf']"]

    subgraph "Instrumentation (e.g., rwtools_x64/asan)"
        E --> G["instrument_instruction()"]
        F --> H["instrument_stack()"]
        G --> I["Select free register for shadow check"]
        H --> J["Adjust redzone for leaf functions"]
    end
```
Sources: [librw_x64/analysis/register.py:120-125](), [librw_x64/analysis/stackframe.py:18-21]()

---

## Register Liveness Analysis

The `RegisterAnalysis` class performs backward data-flow analysis to determine which general-purpose registers are "free" (not live) at any given instruction index. This is critical for instrumentation passes that need to inject code without clobbering application state.

### Implementation Details
- **Register Pool**: The analysis tracks all general-purpose registers defined in `ArchAMD64`, excluding `rip` and `rsp` [librw_x64/analysis/register.py:34-50](). It also includes a "fake" register for `rflags` to track flag liveness [librw_x64/analysis/register.py:47-48]().
- **Sub-register Mapping**: To handle x64's register aliasing (e.g., `eax` vs `rax`), the analyzer maintains a `closure_list` that maps sub-registers to their full 64-bit parents [librw_x64/analysis/register.py:52-86]().
- **Fixed Constraints**: 
    - At function returns (`ret`), all caller-saved and callee-saved registers are marked as "used" to ensure safety [librw_x64/analysis/register.py:27-29]().
    - At `call` sites, the analysis assumes registers defined by the calling convention are used [librw_x64/analysis/register.py:30-32]().

### Algorithm
The `analyze_function` method uses a fixed-point iteration (up to 8192 iterations) to propagate liveness information across the function's control flow graph [librw_x64/analysis/register.py:127-134]().

**Register Analysis Logic**
```mermaid
graph TD
    ENTRY["analyze_instruction(idx)"] --> NEXTS["Get next_of(idx)"]
    NEXTS --> REGS["Identify reg_reads() and reg_writes()"]
    REGS --> CLOSURE["Compute sub-register closures"]
    CLOSURE --> PROP["Update used_regs[idx] = reg_uses ∪ (used_regs[next] - reg_writes)"]
    PROP --> CHANGE{"Set Changed?"}
    CHANGE -- "Yes" --> ENTRY
    CHANGE -- "No" --> FIN["finalize(): free_regs = reg_pool - used_regs"]
```
Sources: [librw_x64/analysis/register.py:136-158](), [librw_x64/analysis/register.py:166-169]()

---

## Stack Frame Analysis

The `StackFrameAnalysis` class identifies specific properties of a function's stack usage. Its primary role in the current implementation is "Leaf Function Detection."

### Leaf Function Detection
A function is marked as a "leaf" function if it accesses the stack below the current stack pointer (`rsp`) with a negative displacement [librw_x64/analysis/kstackframe.py:30-43](). This typically indicates the function does not allocate its own stack frame (via `sub rsp, X`) but utilizes the x86-64 "Red Zone" (the 128 bytes below the stack pointer).

- **Key**: `is_leaf` [librw_x64/analysis/stackframe.py:12]()
- **Logic**: It iterates through `function.cache`, inspects instruction memory operands via `get_mem_access_op()`, and checks if `mem.base == X86_REG_RSP` and `mem.disp < 0` [librw_x64/analysis/stackframe.py:31-38]().

Sources: [librw_x64/analysis/stackframe.py:10-43]()

---

## Kernel-Specific Variants

RetroWrite provides kernel-specific versions of these analyses (`kregister.py` and `kstackframe.py`) to handle the nuances of kernel module rewriting.

| Feature | Userspace (`register.py`) | Kernel (`kregister.py`) |
| :--- | :--- | :--- |
| **Iteration** | Iterates over `container.functions.items()` [librw_x64/analysis/register.py:121]() | Iterates over `container.iter_functions()` [librw_x64/analysis/kregister.py:121]() |
| **Storage** | Uses `function.start` (address) as key [librw_x64/analysis/stackframe.py:40]() | Uses `function.name` as key for symbol-heavy kernel modules [librw_x64/analysis/kstackframe.py:40]() |
| **Calling Convention** | Standard SysV ABI [librw_x64/analysis/register.py:27-32]() | Kernel-specific register usage (though largely similar) [librw_x64/analysis/kregister.py:27-32]() |

Sources: [librw_x64/analysis/kregister.py:1-169](), [librw_x64/analysis/kstackframe.py:1-49]()

---

## Summary of Analysis Keys

Instrumentation passes retrieve analysis results from the `fn.analysis` dictionary using the following keys:

| Key | Class | Value Type | Description |
| :--- | :--- | :--- | :--- |
| `free_registers` | `RegisterAnalysis` | `dict[int, set]` | Maps instruction index to a set of available register names [librw_x64/analysis/register.py:125](). |
| `is_leaf` | `StackFrameAnalysis` | `bool` | `True` if the function uses the Red Zone without a stack frame [librw_x64/analysis/stackframe.py:41](). |

Sources: [librw_x64/analysis/register.py:12](), [librw_x64/analysis/stackframe.py:11-12]()

---

# Page: x64 Kernel Rewriting (KRetrowrite): kloader, kcontainer, krw, cftool

# x64 Kernel Rewriting (KRetrowrite): kloader, kcontainer, krw, cftool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/cftool/main.go](librw_x64/cftool/main.go)
- [librw_x64/kcontainer.py](librw_x64/kcontainer.py)
- [librw_x64/kloader.py](librw_x64/kloader.py)
- [librw_x64/krw.py](librw_x64/krw.py)

</details>



The kernel-specific backend for RetroWrite, referred to as **KRetrowrite**, provides the necessary infrastructure to handle Linux kernel modules (LKM). Unlike standard userspace ELF binaries, kernel modules are typically relocatable files (`ET_REL`) that require specialized handling of section-relative addresses, module-specific symbols (like `init_module`), and a distinct static analysis pipeline using a Go-based tool for register liveness.

## Kernel Loader (kloader.py)

The `Loader` class in `librw_x64/kloader.py` is responsible for parsing kernel modules and preparing the `Container` for rewriting.

### Key Characteristics
*   **ET_REL Support**: Unlike the standard x64 loader which focuses on `ET_DYN` (PIE), `kloader` specifically validates that the module is of type `ET_REL` [librw_x64/kloader.py:22-23]().
*   **Module Validation**: It checks if a module is stripped by looking for the mandatory `init_module` symbol in the `.symtab` section [librw_x64/kloader.py:25-36]().
*   **Section Management**: It loads data sections and handles special cases like `.init_array`, which requires skipping the first 8 bytes in certain kernel module configurations [librw_x64/kloader.py:65-70]().

### Relocation Handling
The loader extracts relocations from `.rela` sections. It maps relocation addresses to specific `Address` objects (Section + Offset) rather than absolute virtual addresses, which is essential for kernel modules that are not yet linked into the kernel address space [librw_x64/kloader.py:152-157]().

Sources: [librw_x64/kloader.py:15-165]()

## Kernel Container (kcontainer.py)

The kernel container provides an Intermediate Representation (IR) that uses a section-relative addressing scheme.

### Address Representation
The `Address` class is a `namedtuple` containing a `section` and an `offset` [librw_x64/kcontainer.py:41](). This differs from userspace RetroWrite, which often relies on absolute virtual addresses. The `__str__` implementation converts these to assembly labels by sanitizing section names (e.g., replacing hyphens with underscores) [librw_x64/kcontainer.py:47-48]().

### Container and Function IR
*   **Container**: Uses an `IntervalTree` to map offsets within specific sections to `Function` objects [librw_x64/kcontainer.py:62](). This optimizes the `function_of_address` lookup [librw_x64/kcontainer.py:130-139]().
*   **Function**: Stores the raw bytes, disassembled `InstructionWrapper` objects, and analysis results [librw_x64/kcontainer.py:176-194]().
*   **DataSection**: Manages the data bytes and a list of `DataCell` objects. It supports "symbolizing" data by replacing raw bytes with symbolic references based on relocations [librw_x64/kcontainer.py:348-380]().

### Natural Language to Code Entity: Container Structure
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Section-Relative Pointer** | `Address(section, offset)` | [librw_x64/kcontainer.py:41]() |
| **Function IR** | `class Function` | [librw_x64/kcontainer.py:176]() |
| **Global Object** | `class DataSection` | [librw_x64/kcontainer.py:313]() |
| **Instruction Metadata** | `class InstructionWrapper` | [librw_x64/kcontainer.py:419]() |

Sources: [librw_x64/kcontainer.py:41-419]()

## Kernel Rewriter and Symbolizer (krw.py)

The `Rewriter` in `krw.py` orchestrates the transformation of the kernel module into an assembly file.

### Symbolization Pipeline
The `Symbolizer` class iterates through code and data sections to replace hardcoded offsets and immediate values with symbolic labels.
1.  **Data Symbolization**: Replaces bytes in data sections that have associated relocations with assembly directives like `.quad <label>` [librw_x64/krw.py:121-134]().
2.  **Code Symbolization**: Processes instructions. If an instruction has a relocation at its offset, the `apply_code_relocation` method replaces the displacement or immediate value in the instruction's operand string with the symbol name [librw_x64/krw.py:169-210]().

### Control Flow Export
A unique feature of `krw.py` is `dump_cf_info`. This function exports the control flow graph (CFG), register read/write sets, and successors for every instruction into a JSON format [librw_x64/krw.py:65-96](). This JSON file is the primary input for the `cftool` static analysis engine.

Sources: [librw_x64/krw.py:15-210]()

## Go-based Analysis Tool (cftool)

`cftool` is a high-performance static analysis engine written in Go. It performs data-flow analysis to determine register liveness, which is critical for instrumentation passes that need to "steal" registers without corrupting kernel state.

### Register Liveness Analysis
The tool uses a bitset representation (`RegisterSet`) for x64 registers to maximize efficiency [librw_x64/cftool/main.go:17]().
*   **Successor Logic**: It handles standard successors (instruction indices) and special cases like `ret` (uses callee-saved registers), `call` (uses caller-saved registers), and `undef` [librw_x64/cftool/main.go:216-227]().
*   **Fixed-Point Iteration**: The `analyzeFunction` function performs a backward data-flow analysis until the `usedRegs` set stabilizes or hits `maxIterations` [librw_x64/cftool/main.go:195-241]().

### Integration Workflow
The workflow between the Python backend and the Go tool is as follows:

```mermaid
graph TD
    subgraph "Python (krw.py)"
        A["Rewriter.dump_cf_info()"] -- "JSON CFG" --> B["temp_cf.json"]
    end
    
    subgraph "Go (cftool/main.go)"
        B -- "Unmarshal" --> C["analyzeFunction()"]
        C -- "Backward Dataflow" --> D["AnalysisResult"]
        D -- "Marshal" --> E["analysis_results.json"]
    end
    
    subgraph "Python (kcontainer.py)"
        E -- "Load results" --> F["Function.analysis['free_regs']"]
    end
```

### Natural Language to Code Entity: cftool Logic
| Logic Component | Code Entity | File |
| :--- | :--- | :--- |
| **Register Bitset** | `type RegisterSet uint32` | [librw_x64/cftool/main.go:17]() |
| **Instruction Successors** | `InstructionInfo.Successors` | [librw_x64/cftool/main.go:53]() |
| **Liveness Update** | `analyzeInstruction()` | [librw_x64/cftool/main.go:195]() |
| **Analysis Loop** | `analyzeFunction()` | [librw_x64/cftool/main.go:241]() |

Sources: [librw_x64/cftool/main.go:1-241]()

## Data Flow Diagram

The following diagram illustrates the flow of a kernel module through the KRetrowrite components.

```mermaid
sequenceDiagram
    participant KLoader as kloader.py
    participant KContainer as kcontainer.py
    participant KRW as krw.py
    participant CFTool as cftool (Go)

    KLoader->>KLoader: is_pie() & is_stripped() check
    KLoader->>KContainer: Initialize Container & load sections
    KLoader->>KContainer: add_function() for each symtab entry
    KRW->>KContainer: disasm() all functions
    KRW->>KRW: symbolize() using relocations
    KRW->>CFTool: dump_cf_info(json_file)
    CFTool->>CFTool: analyzeFunction() [Liveness Analysis]
    CFTool->>KRW: Return register liveness JSON
    KRW->>KRW: dump() to .s assembly file
```

Sources: [librw_x64/kloader.py:15-53](), [librw_x64/krw.py:65-118](), [librw_x64/cftool/main.go:241]()

---

# Page: Core Library: AArch64 Backend (librw_arm64)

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

# Page: AArch64 Loader: ELF Parsing and Function Recovery

# AArch64 Loader: ELF Parsing and Function Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/analysis/__init__.py](librw_arm64/analysis/__init__.py)
- [librw_arm64/disasm.py](librw_arm64/disasm.py)
- [librw_arm64/loader.py](librw_arm64/loader.py)
- [requirements.txt](requirements.txt)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)

</details>



The AArch64 Loader is responsible for ingesting ELF binaries, extracting metadata, and recovering the functional structure of the program to populate the `Container` IR. Unlike the x64 loader, the AArch64 implementation includes specialized logic for handling stripped binaries, Go-specific structures, and "data-in-text" scenarios common in ARM architectures.

## Overview of the Loading Process

The loading process is orchestrated by the `Loader` class in `librw_arm64/loader.py`. It initializes the environment by opening the ELF file, parsing dependencies, and identifying symbols before proceeding to function and section recovery.

### Data Flow and Entity Mapping
The following diagram illustrates how the `Loader` transforms raw ELF data into the `Container` IR.

**AArch64 Loader Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space (ELF File)"
        ELF[".elf Binary"]
        SYMTAB[".symtab / .dynsym"]
        TEXT[".text / .init / .fini"]
        RELA[".rela.dyn / .rela.plt"]
        EH[".eh_frame / DWARF"]
        GOPC[".gopclntab"]
     graph end

    subgraph "Code Entity Space (librw_arm64/loader.py)"
        L[Loader Class]
        L_LS["load_symbols()"]
        L_LF["load_functions()"]
        L_LRS["load_relocations()"]
        L_LDS["load_sections()"]
        
        L -- "Uses" --> L_LS
        L -- "Uses" --> L_LF
        L -- "Uses" --> L_LRS
        L -- "Uses" --> L_LDS
    graph end

    subgraph "IR Space (librw_arm64/container.py)"
        C[Container]
        FN[Function]
        SEC[Section]
        REL[Relocation]
        
        L_LF -- "Instantiates" --> FN
        L_LDS -- "Instantiates" --> SEC
        L_LRS -- "Maps to" --> REL
        FN -- "Added to" --> C
        SEC -- "Added to" --> C
    graph end

    ELF --> L
    SYMTAB --> L_LS
    TEXT --> L_LF
    EH --> L_LF
    GOPC --> L_LF
    RELA --> L_LRS
```
**Sources:** `librw_arm64/loader.py:18-26`(), `librw_arm64/container.py:12-13`()

---

## Function Discovery Strategies

The AArch64 backend employs a multi-strategy approach to recover function boundaries, which is critical for rewriting stripped binaries where symbol tables are missing.

### 1. Symbol Table Recovery
If the binary is not stripped, the loader iterates through `SymbolTableSection` entries. It filters symbols by length and applies name sanitization to ensure compatibility with assembly emission [librw_arm64/loader.py:55-70]().

### 2. DWARF and .eh_frame Parsing
For stripped binaries, the loader attempts to recover function boundaries using Exception Handling (EH) frames.
- **Implementation:** `extract_functions_eh_frame()` [librw_arm64/loader.py:72-86]().
- **Logic:** It parses `FDE` (Frame Description Entry) objects from DWARF info to extract `initial_location` (start address) and `address_range` (size) [librw_arm64/loader.py:77-83]().

### 3. Go Binary Support (`.gopclntab`)
RetroWrite detects Go binaries and leverages the `.gopclntab` section to recover function names and boundaries even in stripped Go executables [librw_arm64/loader.py:29-30]().

### 4. Ghidra Headless Integration
As a fallback or alternative, the loader can invoke Ghidra in headless mode to perform deep static analysis for function identification [librw_arm64/loader.py:94-96]().

### 5. Filler Function Generation
In stripped binaries, gaps often exist between identified functions (e.g., due to alignment or unrecognized code). The loader generates `filler_` functions to ensure the entire executable section is accounted for.
- **Mechanism:** If `faddr + size != next_addr`, a new `Function` object prefixed with `filler_` is created to encapsulate the missing bytes [librw_arm64/loader.py:149-156]().

**Sources:** `librw_arm64/loader.py:28-37`(), `librw_arm64/loader.py:72-86`(), `librw_arm64/loader.py:117-159`()

---

## Binary Type Detection Logic

The loader implements specific checks to determine the binary's properties, which dictate the rewriting strategy.

| Check | Function | Logic |
| :--- | :--- | :--- |
| **Stripped** | `is_stripped()` | Returns `True` if `.symtab` is missing and it is not a Go binary [librw_arm64/loader.py:28-37](). |
| **PIE** | `is_pie()` | Checks if `e_type` is `ET_DYN` and the base address of the first `PT_LOAD` segment is `0` [librw_arm64/loader.py:50-53](). |
| **Library** | `is_library()` | Returns `True` if the symbol `main` is absent from the symbol table [librw_arm64/loader.py:39-48](). |
| **Go Binary** | `is_go_binary()` | (Internal check used by `is_stripped`) Detects Go-specific sections [librw_arm64/loader.py:29](). |

**Sources:** `librw_arm64/loader.py:28-54`()

---

## Section Loading and BSS Padding

The `load_sections()` method populates the `Container` with `Section` objects representing the ELF's segments.

### Implementation Details
- **Section Filtering:** The loader iterates over all ELF sections, skipping those with no size or those specifically marked for exclusion [librw_arm64/loader.py:160-167]().
- **BSS Handling:** For `.bss` and similar zero-initialized sections, the loader ensures padding is correctly handled so that the rewritten binary maintains correct memory offsets.
- **Relocation Mapping:** Relocations from `.rela.dyn` and `.rela.plt` are parsed and mapped to their respective sections in the container, allowing the rewriter to later symbolize these addresses.

**Loading Logic Flow**
```mermaid
sequenceDiagram
    participant L as Loader
    participant E as ELFFile
    participant C as Container
    participant S as Section

    L->>E: iter_sections()
    loop For each ELF Section
        E-->>L: section_metadata
        L->>L: Check SH_FLAGS (Alloc/Exec)
        L->>S: Create Section(name, addr, size, bytes)
        alt is Code Section
            L->>C: add_code_section(S)
        else is Data Section
            L->>C: add_data_section(S)
        end
    end
```
**Sources:** `librw_arm64/loader.py:160-167`(), `librw_arm64/container.py:12`()

---

## Name Sanitization
To ensure that symbols can be safely used as labels in an assembly file, the `sanitize_symbol_name` function replaces illegal characters (such as `!`, `?`, `[`, `]`, `-`, etc.) with underscores `_` [librw_arm64/loader.py:88-91](). This is particularly important for C++ mangled names or Go symbols that contain periods and slashes.

**Sources:** `librw_arm64/loader.py:88-91`()

---

# Page: AArch64 Container: IR Data Structures

# AArch64 Container: IR Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/container.py](librw_arm64/container.py)
- [librw_arm64/util/arm_util.py](librw_arm64/util/arm_util.py)
- [librw_arm64/util/logging.py](librw_arm64/util/logging.py)

</details>



This page provides a detailed technical overview of the Intermediate Representation (IR) used by the RetroWrite AArch64 backend, primarily implemented in `librw_arm64/container.py`. Unlike the x64 backend, the AArch64 container must account for fixed-width 4-byte instructions, frequent "data-in-text" (literal pools), and specific branch constraints such as the limited range of conditional jumps (`tbz`, `cbz`).

## Core IR Hierarchy

The IR is structured hierarchically, starting from a global `Container` that holds sections, which in turn contain functions or raw data.

### The Container Class
The `Container` class is the top-level object representing the entire binary's rewritten state. It manages the collection of functions, data sections, and global metadata like PLT entries and relocations.

*   **Function Management**: Functions are stored in a dictionary keyed by their starting virtual address `[librw_arm64/container.py:85-86]()`.
*   **Section Mapping**: It distinguishes between `datasections` and `codesections` `[librw_arm64/container.py:87-88]()`.
*   **Relocations**: It maintains a mapping of addresses to relocations to facilitate symbolization during the rewriting phase `[librw_arm64/container.py:90]()`.

### The Function Class
The `Function` class represents a discrete unit of executable code.
*   **Instruction Cache**: Instructions are stored in `self.cache`, which is an ordered list of `InstructionWrapper` or `InstrumentedInstruction` objects `[librw_arm64/container.py:270]()`.
*   **Analysis Storage**: Results from register liveness or stack frame analysis are stored in `self.analysis` `[librw_arm64/container.py:276]()`.
*   **Literal Pools**: AArch64 often embeds data within code sections. The `Function` class tracks these via `self.literals` `[librw_arm64/container.py:273]()`.

### Entity Relationship Diagram

The following diagram illustrates the relationship between the primary IR classes and how they map to the underlying binary concepts.

"AArch64 IR Entity Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        C["Container Class"]
        F["Function Class"]
        S["Section Class"]
        IW["InstructionWrapper"]
        II["InstrumentedInstruction"]
        DC["DataCell"]
    end

    subgraph "Binary Space"
        ELF["ELF Binary"]
        SEC[".text / .data / .rodata"]
        SYM["Symbol Table Entry"]
        POOL["Literal Pool (.ltorg)"]
        OP["4-byte Opcode"]
    end

    C -->|manages| S
    C -->|contains| F
    S -->|contains| DC
    F -->|cache| IW
    F -->|cache| II
    F -->|manages| POOL
    
    C -.->|represents| ELF
    S -.->|represents| SEC
    F -.->|represents| SYM
    IW -.->|wraps| OP
    DC -.->|represents| POOL
```
Sources: `[librw_arm64/container.py:83-106]()`, `[librw_arm64/container.py:262-284]()`, `[librw_arm64/container.py:533-545]()`

---

## AArch64 Specific Concerns

### Instruction Handling
AArch64 instructions are strictly 4 bytes wide. The `disasm_bytes` utility ensures that even if Capstone fails to decode an instruction, a "fake" NOP is generated with the original bytes preserved as a comment to maintain alignment and offset integrity `[librw_arm64/container.py:48-66]()`.

### Traitor Sections and Renaming
To prevent the system linker from modifying carefully reconstructed memory layouts during the final assembly phase, RetroWrite identifies "Traitor Sections." These are sections like `.got`, `.bss`, and `.rodata` that the linker might merge or shift `[librw_arm64/container.py:17-29]()`. 
RetroWrite renames these to `.fake.*` (e.g., `.fake.got`) to ensure the reassembled binary maintains the exact virtual address layout of the original `[librw_arm64/container.py:653-654]()`.

### Branch Fix-ups and Short Jumps
AArch64 features specialized branch instructions with limited immediate ranges:
*   `tbz` / `tbnz`: Test bit and branch.
*   `cbz` / `cbnz`: Compare and branch on zero.

When instrumentation adds new instructions, these jumps may exceed their maximum offset. RetroWrite handles this by detecting out-of-range branches and converting them into a sequence of a conditional branch with a reversed condition that jumps over an unconditional long branch.

### Literal Pools (.ltorg)
AArch64 code frequently uses PC-relative loads (`LDR Wn, label`) to load constants from "literal pools" located at the end of functions. 
*   The `Function` class manages these via the `add_literal` method `[librw_arm64/container.py:421-424]()`.
*   During emission, these are flushed using the `.ltorg` directive, which instructs the assembler to dump the accumulated literal pool at that position `[librw_arm64/container.py:481]()`.

---

## Data Structures for Instrumentation

### InstructionWrapper vs InstrumentedInstruction
RetroWrite distinguishes between original instructions and those added during instrumentation.

| Class | Purpose | Key Features |
| :--- | :--- | :--- |
| `InstructionWrapper` | Wraps a single Capstone-disassembled instruction. | Stores original mnemonic, op_str, and address `[librw_arm64/container.py:674-681]()`. |
| `InstrumentedInstruction` | Represents code added by RetroWrite. | Does not have an original address; used for snippets like ASan checks `[librw_arm64/container.py:814-817]()`. |

### Jumptables
Jumptables (switch statements) are represented by the `Jumptable` class. Because AArch64 jumptables are often implemented as an array of offsets relative to the table base, the container must track the base address and the individual `DataCell` entries `[librw_arm64/container.py:603-611]()`.

### IR Data Flow: Loading to Assembly
The following diagram traces how a raw instruction is transformed through the IR into final assembly.

"AArch64 IR Data Flow"
```mermaid
flowchart LR
    subgraph "Loader Phase"
        B["Raw Bytes"] --> D["disasm_bytes()"]
        D --> IW["InstructionWrapper"]
    end

    subgraph "Instrumentation Phase"
        IW --> P["Pass (e.g., ASan)"]
        P --> II["InstrumentedInstruction"]
        P --> F["Function.cache"]
    end

    subgraph "Emission Phase"
        F --> AS["__str__ / dump()"]
        AS --> S["Assembly (.s)"]
    end

    style II stroke-dasharray: 5 5
```
Sources: `[librw_arm64/container.py:48-66]()`, `[librw_arm64/container.py:441-503]()`, `[librw_arm64/container.py:674-700]()`

---

## Call Emulation (Go and No-Exception Mode)
For certain targets like Go binaries or environments where standard exception handling is bypassed, RetroWrite can use `emulate_calls`. 
This mechanism replaces standard `bl` (Branch with Link) instructions with a manual calculation of the return address (saved into `x30`) followed by a simple `b` (Branch). This is often used in conjunction with `thefix` instrumentation pass to maintain control flow integrity in non-standard ABIs.

## CFI Directives
To support debugging and stack unwinding in the rewritten binary, the `Function` class tracks Call Frame Information (CFI).
*   `self.cfi` stores a list of CFI directives (e.g., `.cfi_startproc`, `.cfi_def_cfa`) `[librw_arm64/container.py:271]()`.
*   These are emitted at the beginning and end of the function's assembly output to ensure the resulting binary remains compatible with debuggers and exception handlers `[librw_arm64/container.py:443-447]()`.

Sources:
- `librw_arm64/container.py:17-44` (Traitor and No-Flag sections)
- `librw_arm64/container.py:83-166` (Container implementation)
- `librw_arm64/container.py:262-503` (Function implementation and emission)
- `librw_arm64/container.py:674-812` (InstructionWrapper)
- `librw_arm64/util/arm_util.py:7-12` (Register classifications)

---

# Page: AArch64 Rewriter and Symbolizer

# AArch64 Rewriter and Symbolizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/rw.py](librw_arm64/rw.py)
- [rwtools_arm64/asan/instrument.py](rwtools_arm64/asan/instrument.py)
- [rwtools_arm64/data_in_text/segfault_handler.s](rwtools_arm64/data_in_text/segfault_handler.s)
- [segfault_handler_source.c](segfault_handler_source.c)
- [setup.py](setup.py)
- [tests/sqlite_testsuite/clone_and_test_sqlite.sh](tests/sqlite_testsuite/clone_and_test_sqlite.sh)

</details>



The AArch64 Rewriter and Symbolizer is the core engine of the `librw_arm64` backend. It is responsible for transforming raw disassembled instructions into a symbolic representation that can be instrumented and reassembled. This process involves complex handling of AArch64-specific features such as PC-relative addressing (`ADRP`/`ADD`), literal pools, and data embedded within code sections.

## Rewriter Architecture and Pipeline

The `Rewriter` class in `librw_arm64/rw.py` manages the transformation lifecycle. It takes a `Container` object (populated by the loader), performs disassembly, symbolizes memory accesses and control flow, and finally emits assembly code.

### Pipeline Flow
1.  **Disassembly**: Iterates through discovered functions and uses Capstone to generate instruction objects `[librw_arm64/rw.py:154-159]()`.
2.  **Symbolization**: Converts immediate offsets and absolute addresses into symbolic labels `[librw_arm64/rw.py:160-166]()`.
3.  **Instrumentation**: External passes (like ASan) insert new `InstrumentedInstruction` objects into the function's instruction cache.
4.  **Emission**: The `dump()` method serializes the container back to an assembly file `[librw_arm64/rw.py:192-200]()`.

### Rewriter Configuration and Pipeline
The following diagram illustrates the relationship between the `Rewriter` class and the transformation pipeline.

| Configuration Flag | Purpose |
| :--- | :--- |
| `detect_and_symbolize_switch_tables` | Enables data-flow analysis to recover jump tables `[librw_arm64/rw.py:41]()`. |
| `emulate_calls` | Replaces `BL` with `PUSH`+`JMP` logic to support stack unwinding `[librw_arm64/rw.py:52]()`. |
| `data_text_support` | Injects a signal handler to catch reads from executable-only pages `[librw_arm64/rw.py:62]()`. |
| `no_exceptions` | Disables DWARF CFI recovery to avoid linking errors `[librw_arm64/rw.py:71]()`. |

```mermaid
graph TD
    subgraph "librw_arm64/rw.py"
        RW["Rewriter Class"]
        SYM["Symbolizer Class"]
        DUMP["Rewriter.dump()"]
    end

    subgraph "librw_arm64/container.py"
        CONT["Container"]
        FN["Function"]
        SEC["Section"]
    end

    CONT --> RW
    RW -->|Iterates| FN
    FN -->|Calls| DIS["Function.disasm()"]
    RW -->|Calls| SYM
    SYM -->|Updates| FN
    SYM -->|Updates| SEC
    RW --> DUMP
    DUMP -->|"Assembly Output (.s)"| OUT[File]
```
Sources: `[librw_arm64/rw.py:34-166]()`, `[librw_arm64/container.py:1-50]()`

## Global Access Adjustment (ADRP/ADD)

AArch64 uses the `ADRP` (Address Page) and `ADD` (Page Offset) instruction pair to access global variables. Since rewriting changes the layout of the binary, these offsets must be symbolized.

The `Symbolizer` identifies `ADRP` instructions and calculates the target page. It then looks for subsequent `ADD` or `LDR`/`STR` instructions that use the same register to determine the exact symbol being accessed. These are replaced with symbolic references (e.g., `adrp x0, label` and `add x0, x0, :lo12:label`) in the assembly output.

Sources: `[librw_arm64/rw.py:165-166]()`, `[librw_arm64/util/arm_util.py:23-24]()`

## Switch Table Detection and Emulation

Switch tables (jump tables) in AArch64 are often implemented as arrays of offsets or absolute addresses.

### Switch Table Recovery
If `detect_and_symbolize_switch_tables` is enabled, the rewriter uses `resolve_register_value` from the emulation engine to track register state `[librw_arm64/rw.py:41]()`.
*   **Emulation**: The `librw_arm64/emulation.py` module provides `Expr` and `Path` classes to symbolically evaluate instruction effects `[librw_arm64/emulation.py:25]()`.
*   **Resolution**: When an indirect jump (`br xN`) is encountered, the rewriter attempts to trace `xN` back to a memory load from a data section.

### Call Emulation
When `emulate_calls` is set to `True`, `BL` (Branch with Link) instructions are transformed. This is critical for Go binaries and C++ exception handling where the return address on the stack must point to a "landing pad" in a known section to satisfy stack unwinding metadata `[librw_arm64/rw.py:52-53]()`.

Sources: `[librw_arm64/rw.py:36-53]()`, `[librw_arm64/emulation.py:25]()`

## Data-in-Text and Segfault Handler

Some AArch64 binaries contain read-only data (literal pools) inside the `.text` section. When RetroWrite instruments code, the original offsets are invalidated.

### Segfault Handler Injection
To support "Data-in-Text", RetroWrite can inject a custom `SIGSEGV` handler `[librw_arm64/rw.py:168-188]()`.
1.  **XOM Mapping**: The original text sections are mapped as Execute-Only (XOM) or non-readable.
2.  **Handler**: The handler is defined in `rwtools_arm64/data_in_text/segfault_handler.s`.
3.  **Decoding**: When a load instruction (`LDR`) attempts to read from the text section, it triggers a `SIGSEGV`. The handler catches the signal, decodes the instruction bytes to identify the target register, and redirects the read to a "shadow" copy of the original data `[segfault_handler_source.c:15-27]()`.

```mermaid
sequenceDiagram
    participant CPU
    participant Handler as "segfault_handler.s"
    participant Data as ".fake.text (Shadow)"

    CPU->>CPU: Execute LDR from .text
    Note over CPU: Access Violation (No Read Perm)
    CPU->>Handler: Trigger SIGSEGV
    Handler->>Handler: Decode Instruction (LDR x0, [PC, #offset])
    Handler->>Data: Read original data from Shadow
    Handler->>CPU: Update context->regs[x0]
    Handler->>CPU: Update context->pc += 4
    Handler->>CPU: sigreturn
```
Sources: `[librw_arm64/rw.py:59-67]()`, `[segfault_handler_source.c:9-27]()`, `[librw_arm64/rw.py:168-190]()`

## Exception Handling and DWARF Recovery

RetroWrite must preserve C++ exception handling by recovering and updating the `.eh_frame` and `.gcc_except_table` (LSDA).

### LSDA and Landing Pads
*   **LSDATable**: The `Symbolizer` parses the Language Specific Data Area (LSDA) to identify landing pads (exception handlers) `[librw_arm64/rw.py:47]()`.
*   **Fake Sections**: Landing pads are often generated in sections prefixed with `.fake.*` (e.g., `.fake.eh_frame`) to prevent the linker from merging them incorrectly with the new instrumented code `[librw_arm64/container.py:24]()`.

### DWARF CFI Recovery
The rewriter uses `pyelftools` to parse Call Frame Information (CFI) `[librw_arm64/rw.py:15-20]()`. It attempts to reconstruct `.cfi_*` directives for each function to ensure that the debugger and unwinder can still traverse the stack despite the inserted instrumentation instructions.

Sources: `[librw_arm64/rw.py:15-20]()`, `[librw_arm64/rw.py:43-48]()`, `[librw_arm64/container.py:24]()`

## Emission Pipeline (dump)

The `dump()` method is the final stage of the rewriter. It produces a `.s` file that is compatible with standard assemblers like `as` or `gcc`.

### Pipeline Metadata
The output includes:
*   **Section Headers**: Correct alignment and flags for every section in the `Container`.
*   **Global/Weak Labels**: Exported symbols for functions and data.
*   **Linker Metadata**: Comments containing original relocation information to assist the linker.
*   **Literal Pools**: `.ltorg` directives are placed at the end of functions to ensure PC-relative loads remain reachable `[librw_arm64/container.py:24]()`.

Sources: `[librw_arm64/rw.py:192-200]()`, `[librw_arm64/container.py:1-30]()`

---

# Page: AArch64 Static Analysis and Emulation

# AArch64 Static Analysis and Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/analysis/register.py](librw_arm64/analysis/register.py)
- [librw_arm64/analysis/stackframe.py](librw_arm64/analysis/stackframe.py)
- [librw_arm64/container.py](librw_arm64/container.py)
- [librw_arm64/emulation.py](librw_arm64/emulation.py)
- [librw_arm64/tests/arm_asan.py](librw_arm64/tests/arm_asan.py)
- [librw_arm64/tests/arm_coreutils.py](librw_arm64/tests/arm_coreutils.py)
- [librw_arm64/tests/arm_opcode.py](librw_arm64/tests/arm_opcode.py)
- [librw_arm64/util/arm_util.py](librw_arm64/util/arm_util.py)
- [librw_arm64/util/logging.py](librw_arm64/util/logging.py)

</details>



This section covers the static analysis passes and symbolic emulation engine used by the AArch64 backend to support binary rewriting. These components are responsible for determining register liveness, identifying function properties, and resolving symbolic register values required for complex symbolization tasks like switch table recovery.

## Register Liveness Analysis

The `RegisterAnalysis` class in `librw_arm64/analysis/register.py` performs a data-flow analysis to identify "free" registers at any given point in a function [librw_arm64/analysis/register.py:17-18](). This is critical for instrumentation passes (like ASan) that need to inject code without clobbering registers currently in use.

### Register Pool and Calling Convention
The analysis initializes a pool of general-purpose registers based on the `ArchAArch64` definition [librw_arm64/analysis/register.py:42-49](). It specifically excludes registers that cannot be safely used as scratch space:
*   **xsp**: The stack pointer [librw_arm64/analysis/register.py:51]().
*   **x30**: The Link Register (LR) [librw_arm64/analysis/register.py:52]().
*   **x19-x29**: Callee-saved registers that must be preserved across calls [librw_arm64/analysis/register.py:60-61]().
*   **x16-x18**: Excluded to be safe due to their roles in the AArch64 ABI (IP0, IP1, and Platform Register) [librw_arm64/analysis/register.py:58-61]().

### Analysis Implementation
The analysis is performed using a breadth-first search on the function's Control Flow Graph (CFG) [librw_arm64/analysis/register.py:160-162](). It iterates until the set of used registers reaches a fixed point [librw_arm64/analysis/register.py:150-152]().

**Data Flow in Register Analysis**
```mermaid
graph TD
    subgraph "librw_arm64/analysis/register.py"
        RA_INIT["RegisterAnalysis._init_reg_pool()"] --> RA_ANALYZE["analyze_function()"]
        RA_ANALYZE --> RA_INSTR["analyze_instruction()"]
        RA_INSTR --> GET_USAGE["get_reg_usage()"]
        GET_USAGE --> CACHE_USAGE["cached_reg_usage"]
    end
    
    subgraph "librw_arm64/container.py"
        FN_CACHE["Function.cache"] -- "InstructionWrapper" --> RA_INSTR
    end
    
    RA_INSTR -- "Updates" --> FREE_REGS["RegisterAnalysis.free_regs"]
    FREE_REGS -- "Stored in" --> FN_ANALYSIS["Function.analysis['free_registers']"]
```
Sources: [librw_arm64/analysis/register.py:17-143](), [librw_arm64/container.py:200-201]()

## Stack Frame Analysis

The `StackFrameAnalysis` pass in `librw_arm64/analysis/stackframe.py` is primarily used for **Leaf Function Detection** [librw_arm64/analysis/stackframe.py:10-12]().

A function is marked as a leaf function (`is_leaf = True`) if it contains no branch-and-link (`bl` or `blr`) instructions, or if those instructions only target the function's own start address (recursion) [librw_arm64/analysis/stackframe.py:30-37](). This information is consumed by `RegisterAnalysis` and instrumentation passes to optimize register saving strategies.

Sources: [librw_arm64/analysis/stackframe.py:1-47]()

## Symbolic Emulation

The `librw_arm64/emulation.py` module provides a lightweight symbolic execution engine. It is used to resolve register values at specific points in the code, which is essential for identifying the targets of indirect jumps (switch tables) during the symbolization phase.

### Key Components
*   **Expr Class**: Represents a symbolic expression (e.g., `(x0 + 8)`). It supports recursive simplification of arithmetic operations like addition, subtraction, and bitwise shifts [librw_arm64/emulation.py:8-66]().
*   **Path Class**: Represents a specific execution path through a function. It maintains a `reg_pool` of registers being tracked and an `Expr` representing the value of the target register [librw_arm64/emulation.py:80-87]().

### Emulation Logic
The `Path.emulate()` function processes instructions and updates the symbolic state. It handles:
1.  **Arithmetic**: `add`, `sub`, `and`, `asr`, etc., are converted into `Expr` operations [librw_arm64/emulation.py:140-182]().
2.  **Address Calculation**: `adr` and `adrp` instructions resolve to immediate values [librw_arm64/emulation.py:151-154]().
3.  **Stack Access**: It tracks `ldr`/`str` and `ldp`/`stp` instructions that access the stack frame (relative to `x29`) to resolve values spilled to the stack [librw_arm64/emulation.py:109-124]().

**Symbolic Resolution Flow**
| Class/Method | Role | File:Line |
| :--- | :--- | :--- |
| `Expr.simplify()` | Performs constant folding on symbolic expressions | [librw_arm64/emulation.py:33-67]() |
| `Path.emulate()` | Updates symbolic register state based on instruction semantics | [librw_arm64/emulation.py:93-182]() |
| `is_stackframe_mov()` | Identifies if an instruction is a load/store to the stack | [librw_arm64/util/arm_util.py:69-75]() |

Sources: [librw_arm64/emulation.py:1-182](), [librw_arm64/util/arm_util.py:69-75]()

## Utility Helpers

The AArch64 backend relies on several utility modules for architecture-specific logic and system-wide logging.

### Architecture Utilities (`arm_util.py`)
Provides constants and functions for AArch64 register and instruction properties:
*   **Register Groups**: Definitions for `clobbered_registers`, `non_clobbered_registers`, and `argument_registers` [librw_arm64/util/arm_util.py:8-12]().
*   **Size Detection**: `get_reg_size_arm` and `get_access_size_arm` determine the operand size (1, 2, 4, 8, or 16 bytes) based on register names or instruction mnemonics [librw_arm64/util/arm_util.py:15-45]().
*   **Instruction Classification**: `_is_jump_conditional` identifies conditional branch patterns like `b.eq`, `cbz`, or `tbz` [librw_arm64/util/arm_util.py:56-57]().

### Logging (`logging.py`)
A simple colored logging utility used throughout the `librw_arm64` package. It provides `debug()`, `info()`, and `critical()` functions [librw_arm64/util/logging.py:11-21]().

**System Utility Map**
```mermaid
graph LR
    subgraph "librw_arm64/util/"
        UTIL["arm_util.py"]
        LOG["logging.py"]
    end
    
    subgraph "Analysis Subsystem"
        REG["analysis/register.py"]
        STK["analysis/stackframe.py"]
        EMU["emulation.py"]
    end
    
    UTIL -- "get_access_size_arm()" --> EMU
    UTIL -- "non_clobbered_registers" --> REG
    LOG -- "debug/info" --> REG
    LOG -- "debug/info" --> STK
    LOG -- "debug/info" --> EMU
```
Sources: [librw_arm64/util/arm_util.py:1-75](), [librw_arm64/util/logging.py:1-21]()

---

# Page: Instrumentation Passes: x64 (rwtools_x64)

# Instrumentation Passes: x64 (rwtools_x64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_x64/__init__.py](rwtools_x64/__init__.py)
- [rwtools_x64/asan/__init__.py](rwtools_x64/asan/__init__.py)

</details>



The `rwtools_x64` package contains the instrumentation logic for the x86_64 architecture. These passes consume the symbolized Intermediate Representation (IR) provided by `librw_x64` and inject new security or analysis logic before the binary is re-assembled.

The instrumentation pipeline typically follows a pattern where a tool-specific entry point (e.g., `asantool.py`) initializes the rewriting engine, applies a series of transformations to the `Function` and `InstructionWrapper` objects, and then emits the modified assembly.

## Instrumentation Architecture

Instrumentation in RetroWrite x64 is implemented as modular passes that interact with the `librw_x64` container. Each pass iterates through the `Container`'s functions and instructions, using the analysis results (such as register liveness) to safely inject code.

### Pipeline Overview

The following diagram illustrates how different x64 instrumentation tools plug into the core rewriting pipeline.

**Diagram: x64 Instrumentation Plugin Architecture**
```mermaid
graph TD
    subgraph "Core Pipeline (librw_x64)"
        Loader["Loader.load()"] --> Symbolizer["Rewriter.symbolize()"]
        Symbolizer --> Container["Container IR"]
        Container --> Analysis["Analysis (Register/Stack)"]
        Analysis --> Instrument["Instrumentation Hook"]
        Instrument --> Assembler["Rewriter.dump()"]
    end

    subgraph "x64 Instrumentation Tools (rwtools_x64)"
        ASan["BASan (asan/instrument.py)"] -.-> Instrument
        KASan["KASan (kasan/instrument.py)"] -.-> Instrument
        Kcov["Kcov (kcov/instrument.py)"] -.-> Instrument
        JumpAround["JumpAround (jumparound/instrument.py)"] -.-> Instrument
    end

    subgraph "Code Entities"
        librw_x64_rw["librw_x64/rw.py"]
        librw_x64_analysis["librw_x64/analysis/"]
        rwtools_x64_asan["rwtools_x64/asan/instrument.py"]
    end

    ASan --- rwtools_x64_asan
    Analysis --- librw_x64_analysis
    Symbolizer --- librw_x64_rw
```
**Sources:** [librw_x64/rw.py:1-10](), [rwtools_x64/asan/instrument.py:1-20]()

---

## x64 Binary AddressSanitizer (BASan)

The **Binary AddressSanitizer (BASan)** is the primary instrumentation pass for detecting memory errors in userspace binaries. It implements a shadow memory architecture similar to LLVM's ASan but operates entirely at the binary level.

Key components include:
*   **Shadow Memory Mapping:** Translating application addresses to shadow offsets using `ASAN_SHADOW_OFF`.
*   **Redzone Insertion:** Modifying stack frames and global variables to include "poisoned" zones.
*   **Memory Access Checks:** Injecting checks before `load` and `store` instructions, utilizing register spilling when free registers are unavailable.
*   **Runtime Integration:** Linking the final rewritten binary against `libasan`.

For details, see [x64 Binary AddressSanitizer (BASan)](#4.1).

---

## x64 Kernel ASan (kasan) and kcov

RetroWrite provides specialized passes for Linux Kernel Modules (LKM). These passes are designed to work with the `kloader` and `krw` backends, which handle the specificities of kernel-space relocations and execution environments.

*   **KASan:** Implements kernel-level AddressSanitizer. It relies on the kernel's existing KASan shadow memory and reporting infrastructure but performs the instrumentation on the binary module itself.
*   **Kcov:** Injects coverage collection points using `__sanitizer_cov_trace_pc`. This allows kernel fuzzers like Syzkaller to track coverage within the instrumented module.

For details, see [x64 Kernel ASan (kasan) and kcov](#4.2).

---

## x64 JumpAround Obfuscation Pass

**JumpAround** is a security-through-obscurity pass that randomizes the instruction layout of a function to thwart static analysis and ROP gadget discovery.

The pass functions by:
1.  Identifying sequences of instructions within a `Function`.
2.  Using `random.shuffle` to reorder the instruction cache.
3.  Maintaining control flow integrity by inserting jumps and a stack-adjustment trampoline pattern (e.g., `leaq -0x2000(%rsp)`).
4.  Observing constraints to ensure the function remains functional (e.g., preserving the first and last instructions of a basic block).

For details, see [x64 JumpAround Obfuscation Pass](#4.3).

---

## Mapping Instrumentation to Code Entities

The following diagram maps high-level instrumentation concepts to the specific Python classes and methods within the `rwtools_x64` directory.

**Diagram: Instrumentation Logic Mapping**
```mermaid
graph LR
    subgraph "rwtools_x64 Logic"
        ASanInst["asan/instrument.py: Instrumenter"]
        ASanSnip["asan/snippets.py: ASAN_CHECK_MEM"]
        KasanTool["kasan/asantool.py: KAsanInstrument"]
        KcovInst["kcov/instrument.py: Kcov"]
        JumpInst["jumparound/instrument.py: JumpAround"]
    end

    subgraph "Instrumentation Actions"
        Check["Memory Access Check"]
        Poison["Stack Poisoning"]
        Trace["Coverage Tracing"]
        Shuffle["Instruction Shuffling"]
    end

    ASanInst --> Check
    ASanSnip --> Check
    ASanInst --> Poison
    KasanTool --> Check
    KcovInst --> Trace
    JumpInst --> Shuffle
```
**Sources:** [rwtools_x64/asan/instrument.py:1-50](), [rwtools_x64/jumparound/instrument.py:1-30](), [rwtools_x64/kcov/instrument.py:1-20]()

---

# Page: x64 Binary AddressSanitizer (BASan)

# x64 Binary AddressSanitizer (BASan)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_x64/container.py](librw_x64/container.py)
- [librw_x64/loader.py](librw_x64/loader.py)
- [librw_x64/rw.py](librw_x64/rw.py)
- [rwtools_x64/asan/instrument.py](rwtools_x64/asan/instrument.py)
- [rwtools_x64/asan/snippets.py](rwtools_x64/asan/snippets.py)

</details>



Binary AddressSanitizer (BASan) in RetroWrite is a post-processing instrumentation pass for x64 binaries that provides memory safety checks similar to LLVM's AddressSanitizer (ASan). It operates by symbolizing a binary and then injecting checks before memory accesses to verify that the target address is not "poisoned" in shadow memory.

## Shadow Memory Layout

BASan uses a shadow memory mapping where 8 bytes of application memory are mapped to 1 byte of shadow memory [rwtools_x64/asan/instrument.py:16-16](). The shadow offset used for x64 is `2147450880` (`0x7fff8000`), which is consistent with standard ASan implementations [rwtools_x64/asan/instrument.py:16-16]().

| Application Address Range | Shadow Address Range |
| :--- | :--- |
| `0x000000000000 - 0x7fffffffffff` | `(Addr >> 3) + 2147450880` |

### Shadow Value Semantics
- **0**: Memory is clean (fully accessible).
- **k (1-7)**: The first `k` bytes are accessible.
- **Negative/High Bit**: Memory is poisoned (e.g., `0xff` for stack redzones, `0xf1` for global redzones).

Sources: [rwtools_x64/asan/instrument.py:16-16](), [rwtools_x64/asan/snippets.py:33-40]()

## Memory Access Instrumentation

For every memory access (load or store) in the binary, BASan injects an instrumentation snippet that checks the shadow memory. The `Instrument` class determines the appropriate snippet based on the access size (1, 2, 4, or 8 bytes).

### Register Spilling and Liveness
To perform the check, BASan requires free registers. It uses `RegisterAnalysis` results to identify registers that are not live at the instrumentation point [rwtools_x64/asan/instrument.py:137-143]().
1. **Free Registers**: If registers are available, they are used directly.
2. **Spilling**: If no registers are free, BASan spills registers to the stack using `pushq`/`popq` [rwtools_x64/asan/instrument.py:178-186]().
3. **Flag Preservation**: The CPU flags (`rflags`) are preserved using `pushf`/`popf` or an optimized `lahf`/`sahf` sequence if a register is available [rwtools_x64/asan/snippets.py:60-80](), [rwtools_x64/asan/instrument.py:188-204]().

### Instrumentation Logic Flow
The following diagram illustrates the data flow for a memory check:

**BASan Memory Check Logic**
```mermaid
graph TD
    subgraph "Check Logic (snippets.py)"
        START["Memory Access (e.g., mov rax, [rbx])"] --> SAVE["Save Regs/Flags (MEM_REG_SAVE/MEM_FLAG_SAVE)"]
        SAVE --> CALC["Calculate Shadow Addr: (rbx >> 3) + 0x7fff8000"]
        CALC --> LOAD["Load Shadow Byte (MEM_LOAD_COMMON)"]
        LOAD --> TEST{"Shadow Byte == 0?"}
        TEST -- "Yes (Clean)" --> RESTORE["Restore Regs/Flags (MEM_REG_RESTORE)"]
        TEST -- "No (Partial/Poisoned)" --> SIZE_CHECK{"Check Access Size (MEM_LOAD_SZ)"}
        SIZE_CHECK -- "Safe" --> RESTORE
        SIZE_CHECK -- "Violation" --> REPORT["call __asan_report_loadN@PLT"]
        RESTORE --> ORIG["Original Instruction"]
    end
```
Sources: [rwtools_x64/asan/instrument.py:137-204](), [rwtools_x64/asan/snippets.py:33-50]()

## Stack and Global Instrumentation

### Stack Redzones
BASan modifies function prologues and epilogues to "poison" the areas around stack variables.
- **Redzone Insertion**: The stack frame is expanded to include redzones.
- **Poisoning**: In the prologue, redzone addresses are calculated and the corresponding shadow memory is marked with `0xff` using the `STACK_POISON_SLOT` snippet [rwtools_x64/asan/snippets.py:91-96]().
- **Unpoisoning**: In the epilogue, the shadow memory is cleared using `STACK_UNPOISON_SLOT` [rwtools_x64/asan/snippets.py:97-97]().

### Global Variable Poisoning
Global variables in data sections (e.g., `.data`, `.bss`) are padded with redzones. 
- The `Instrument` class iterates through globals and increases their size in the `Container` [rwtools_x64/asan/instrument.py:25-29]().
- A module constructor (`asan.module_ctor`) is injected into `.init_array` to register these globals with the ASan runtime at startup [rwtools_x64/asan/instrument.py:69-90]().

### Longjmp Handling
To prevent shadow memory corruption during non-local jumps, BASan injects the `LONGJMP_UNPOISON` snippet. This snippet iterates from the current stack pointer to the target stack pointer (stored in the `jmp_buf`) and unpoisons the shadow memory for all intermediate stack frames [rwtools_x64/asan/snippets.py:105-122]().

Sources: [rwtools_x64/asan/instrument.py:69-99](), [rwtools_x64/asan/snippets.py:91-122]()

## Implementation Components

The following diagram maps the BASan system concepts to the specific Python classes and snippets.

**BASan Code Entity Map**
```mermaid
graph LR
    subgraph "Orchestration"
        RW["Rewriter (librw_x64/rw.py)"] --> INST["Instrument (rwtools_x64/asan/instrument.py)"]
    end

    subgraph "Instrumentation Entities"
        INST --> S_INIT["instrument_init_array()"]
        INST --> S_MEM["get_mem_instrumentation()"]
        INST --> S_STACK["instrument_stack()"]
    end

    subgraph "Assembly Templates"
        S_MEM --> SNIP_C["MEM_LOAD_COMMON (snippets.py)"]
        S_MEM --> SNIP_R["MEM_REG_SAVE (snippets.py)"]
        S_STACK --> SNIP_P["STACK_POISON_SLOT (snippets.py)"]
        S_STACK --> SNIP_L["LONGJMP_UNPOISON (snippets.py)"]
    end

    subgraph "External Runtime"
        SNIP_C --> LASAN["libasan.so (__asan_report_load)"]
    end
```

### Key Functions and Constants
- `ASAN_SHADOW_OFF`: Constant `2147450880` used for shadow address calculation [rwtools_x64/asan/instrument.py:16-16]().
- `instrument_init_array()`: Injects `asan.module_ctor` into the `.init_array` section to initialize the ASan library [rwtools_x64/asan/instrument.py:69-74]().
- `get_mem_instrumentation()`: The core logic for selecting and formatting memory check snippets based on register availability and access size [rwtools_x64/asan/instrument.py:137-145]().
- `MEM_LOAD_COMMON`: The base assembly template for checking the shadow byte [rwtools_x64/asan/snippets.py:33-40]().

Sources: [rwtools_x64/asan/instrument.py:16-150](), [rwtools_x64/asan/snippets.py:1-122]()

## Linking and Execution
After instrumentation, the resulting assembly file is assembled and linked against the standard ASan library (`-lasan`).
- RetroWrite ensures that `__asan_init` (or `__asan_init_v4` depending on the distribution) is called before any other code [rwtools_x64/asan/snippets.py:8-10]().
- The instrumented binary requires `LD_PRELOAD` or explicit linking to `libasan.so` to provide the reporting functions (e.g., `__asan_report_load8`) and shadow memory management.

Sources: [rwtools_x64/asan/snippets.py:14-22](), [rwtools_x64/asan/instrument.py:70-83]()

---

# Page: x64 Kernel ASan (kasan) and kcov

# x64 Kernel ASan (kasan) and kcov

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_x64/kasan/__init__.py](rwtools_x64/kasan/__init__.py)
- [rwtools_x64/kasan/asantool.py](rwtools_x64/kasan/asantool.py)
- [rwtools_x64/kasan/instrument.py](rwtools_x64/kasan/instrument.py)

</details>



This page describes the instrumentation passes designed specifically for the Linux kernel environment. RetroWrite provides support for **Kernel AddressSanitizer (KASan)** and **KCOV** coverage instrumentation for x86_64 kernel modules. These passes integrate with the `kloader` and `krw` backends to handle the unique constraints of kernel-mode execution, such as fixed shadow memory offsets and register preservation requirements.

## Overview and Orchestration

The kernel instrumentation pipeline is orchestrated by `asantool.py`. Unlike userspace AddressSanitizer (BASan), the kernel version must account for the fact that kernel modules are typically relocatable files (`ET_REL`) and interact with a pre-existing KASan runtime within the kernel.

### Data Flow and Pipeline

The orchestration follows a specific sequence to ensure that register liveness analysis is accurate before instrumentation is injected:

1.  **Symbolization**: The `Loader` [rwtools_x64/kasan/asantool.py:30-46]() parses the kernel module, identifies functions, and symbolizes relocations.
2.  **Stack Analysis**: `StackFrameAnalysis` [rwtools_x64/kasan/asantool.py:51-51]() identifies leaf functions and stack layouts.
3.  **Control Flow Analysis**: The rewriter dumps control flow information [rwtools_x64/kasan/asantool.py:55-55]() which is consumed by the Go-based `cftool` [rwtools_x64/kasan/asantool.py:58-58]().
4.  **Liveness Integration**: The results from `cftool` (free registers at every instruction) are loaded into the function analysis dictionary [rwtools_x64/kasan/asantool.py:60-71]().
5.  **Instrumentation**: The `Instrument` class (KASan) and `KcovInstrument` class (KCOV) use the liveness data to inject snippets without corrupting active registers.

### Logic Flow Diagram

Title: Kernel Instrumentation Orchestration Flow
```mermaid
graph TD
    subgraph "Orchestration (asantool.py)"
        START["Input Binary"] --> LOAD["kloader.Loader"]
        LOAD --> SYM["rw.symbolize()"]
        SYM --> SFA["StackFrameAnalysis"]
        SFA --> CF["rw.dump_cf_info()"]
        CF --> CFTOOL["cftool (External)"]
        CFTOOL --> JSON["Load Analysis JSON"]
        JSON --> KASAN["Instrument (KASan)"]
        KASAN --> KCOV_CHECK{"--kcov?"}
        KCOV_CHECK -- Yes --> KCOV["KcovInstrument"]
        KCOV_CHECK -- No --> DUMP["rw.dump()"]
        KCOV --> DUMP
    end

    subgraph "Backends"
        LOAD --- KLOADER["librw.kloader"]
        KASAN --- INSTR["rwtools_x64.kasan.instrument"]
        KCOV --- KASAN_TOOL["rwtools_x64.kasan.asantool"]
    end
```
Sources: [rwtools_x64/kasan/asantool.py:29-73](), [rwtools_x64/kasan/asantool.py:124-144]()

---

## Kernel AddressSanitizer (KASan)

The KASan implementation in RetroWrite instruments memory accesses to check against a shadow memory map. In the kernel, the shadow offset is fixed.

### Implementation Details
*   **Shadow Memory**: The shadow offset is defined as `0xffffe00000000000` [rwtools_x64/kasan/instrument.py:16-16]().
*   **Memory Access Checks**: The pass handles different access sizes (1, 2, 4, 8 bytes) by selecting specific assembly snippets:
    *   `_access1`, `_access2`, `_access4`: Load shadow byte and compare against access size [rwtools_x64/kasan/instrument.py:103-124]().
    *   `_access8`: Optimized check comparing shadow byte directly to zero [rwtools_x64/kasan/instrument.py:125-136]().
*   **Redzone Insertion**: The pass inserts global redzones (default 64 bytes) [rwtools_x64/kasan/instrument.py:31-31]() and stack redzones (default 32 bytes) [rwtools_x64/kasan/instrument.py:30-30]().

### Register Preservation
To minimize overhead, the instrumenter uses the `free_registers` analysis [rwtools_x64/kasan/instrument.py:141-155](). It prioritizes using registers that are already "dead" at the current program point, avoiding unnecessary `push`/`pop` operations.

Sources: [rwtools_x64/kasan/instrument.py:16-155]()

---

## KCOV Coverage

KCOV instrumentation is used for kernel fuzzing (e.g., with Syzkaller). It injects calls to `__sanitizer_cov_trace_pc` at the start of every basic block.

### KcovInstrument Class
The `KcovInstrument` class [rwtools_x64/kasan/asantool.py:75-122]() iterates through all functions and basic block starts.

| Feature | Implementation |
| :--- | :--- |
| **Target Function** | `__sanitizer_cov_trace_pc` [rwtools_x64/kasan/asantool.py:110-110]() |
| **Trigger Point** | Basic block starts (`instr.address in fn.bbstarts`) [rwtools_x64/kasan/asantool.py:88-88]() |
| **Register Safety** | Saves all `CALLER_SAVED_REGS` that are not marked as free [rwtools_x64/kasan/asantool.py:93-96]() |
| **Stack Alignment** | Ensures `%rsp` is 16-byte aligned before `callq` [rwtools_x64/kasan/asantool.py:104-114]() |
| **Flags** | Preserves `rflags` using `pushfq`/`popfq` if not free [rwtools_x64/kasan/asantool.py:98-119]() |

### Code Entity Association

Title: KCOV Instrumentation Logic
```mermaid
graph LR
    subgraph "KcovInstrument (asantool.py)"
        DO["do_instrument()"] --> LOOP_FN["iter_functions()"]
        LOOP_FN --> LOOP_INSTR["enumerate(fn.cache)"]
        LOOP_INSTR --> IS_BB{"is bbstart?"}
        IS_BB -- Yes --> ANALYZE["Check fn.analysis['free_registers']"]
        ANALYZE --> GEN["Generate Snippet"]
        GEN --> INJECT["instr.instrument_before()"]
    end

    subgraph "Code Entities"
        CSR["CALLER_SAVED_REGS"]
        IINST["InstrumentedInstruction"]
        PC_CALL["__sanitizer_cov_trace_pc"]
    end

    GEN --- CSR
    GEN --- IINST
    GEN --- PC_CALL
```
Sources: [rwtools_x64/kasan/asantool.py:75-122]()

---

## Integration with Kernel Backend

The kernel passes rely on `librw.kloader` and `librw.kcontainer` to handle the specificities of kernel object files.

### Key Differences from Userspace
1.  **Section Handling**: `is_data_section` [rwtools_x64/kasan/asantool.py:16-27]() includes logic to treat certain code sections (like short trampolines) as data if they lack function relocations, preventing symbolization errors in edge cases.
2.  **Module Init/Deinit**: The KASan pass modifies `.init_array` and `.fini_array` (or creates `.fini_array` if missing) [rwtools_x64/kasan/instrument.py:72-85]() to inject `ASAN_INIT_FN` and `ASAN_DEINIT_FN`.
3.  **Kernel IR**: Uses `InstrumentedInstruction` from `librw.kcontainer` [rwtools_x64/kasan/asantool.py:12-12](), which supports the kernel-specific representation of addresses as (section, offset) pairs.

Sources: [rwtools_x64/kasan/asantool.py:16-48](), [rwtools_x64/kasan/instrument.py:72-102]()

---

# Page: x64 JumpAround Obfuscation Pass

# x64 JumpAround Obfuscation Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_x64/jumparound/__init__.py](rwtools_x64/jumparound/__init__.py)
- [rwtools_x64/jumparound/instrument.py](rwtools_x64/jumparound/instrument.py)

</details>



The **JumpAround** pass is an obfuscation tool within `rwtools_x64` designed to disrupt static and dynamic analysis by randomizing the physical order of instructions within a function. It breaks the linear flow of code while maintaining functional equivalence through a "trampoline" mechanism that utilizes stack adjustments and control-flow redirects.

### Purpose and Scope
The primary goal of this pass is to defeat signature-based detection and make manual reverse engineering more difficult by ensuring that instructions are no longer contiguous in the binary [rwtools_x64/jumparound/instrument.py:9-10](). It targets x64 functions within the `librw_x64` container and is implemented in the `Instrument` class [rwtools_x64/jumparound/instrument.py:13-16]().

---

### Obfuscation Mechanism

The obfuscation relies on a three-step process applied to each function:
1.  **Trampoline Injection**: Every instruction is wrapped with "before" and "after" snippets that handle control flow and stack alignment.
2.  **Stack-Adjustment Pattern**: A specific `leaq` pattern is used to simulate a "jump" via a `call` and subsequent stack correction.
3.  **Instruction Cache Shuffling**: The internal order of the instructions in the `Function` cache is randomized.

#### 1. Stack-Adjustment Trampoline
To move from instruction $A$ to instruction $B$ (which may now be far apart in the binary), the pass injects a specific sequence:

*   **After Instruction A**: It subtracts `0x2000` from `%rsp` and calls the label associated with Instruction B [rwtools_x64/jumparound/instrument.py:28-29]().
*   **Before Instruction B**: It jumps over a "fix-up" block. If reached via the `call` from Instruction A, it adds `0x2008` to `%rsp` (correcting the `0x2000` shift plus the 8 bytes pushed by the `call` instruction) [rwtools_x64/jumparound/instrument.py:36-39]().

#### 2. Constraints and Preservation
To maintain function integrity and entry/exit stability, the pass enforces several constraints:
*   **Minimum Size**: Only functions with 4 or more instructions are obfuscated [rwtools_x64/jumparound/instrument.py:21]().
*   **Anchor Preservation**: The first two and last two instructions of the function cache are preserved in their original positions to ensure standard entry (prologue) and exit (epilogue) behavior remains predictable for the linker and loader [rwtools_x64/jumparound/instrument.py:46-48]().

**Table: JumpAround Trampoline Logic**

| Component | Code Snippet | Purpose |
| :--- | :--- | :--- |
| **Post-Instruction** | `leaq -0x2000(%rsp), %rsp` | Prepare stack for non-linear jump. |
| **Post-Instruction** | `call .LCR{next_addr}` | Transfer control to the next logical instruction. |
| **Pre-Instruction** | `jmp .LCF{this_addr}` | Skip correction if entering normally (e.g., first instruction). |
| **Pre-Instruction** | `leaq 0x2008(%rsp), %rsp` | Correct stack pointer after the obfuscated `call`. |

Sources: [rwtools_x64/jumparound/instrument.py:19-49]()

---

### Data Flow and Implementation

The `do_instrument` method iterates through the `rewriter.container.functions` dictionary. It modifies the `InstructionWrapper` objects within the `fn.cache` by adding `InstrumentedInstruction` instances to their `before` and `after` hooks.

#### Logic Flow: Instruction Wrapping and Shuffling

The following diagram illustrates how the `Instrument` class transforms a standard instruction sequence into an obfuscated one.

**Diagram: JumpAround Transformation Flow**
```mermaid
graph TD
    subgraph "Function: do_instrument()"
        START["Iterate rewriter.container.functions"] --> SIZE_CHECK{"len(fn.cache) >= 4?"}
        SIZE_CHECK -- "No" --> NEXT_FN["Skip Function"]
        SIZE_CHECK -- "Yes" --> WRAP_LOOP["Loop: fn.cache (idx)"]
        
        subgraph "Instruction Wrapping"
            WRAP_LOOP --> IS_NOT_LAST{"idx < len-2?"}
            IS_NOT_LAST -- "Yes" --> INSTR_AFTER["Add instrument_after:<br/>leaq -0x2000(%rsp), %rsp<br/>call .LCR{next}"]
            IS_NOT_LAST -- "No" --> IS_NOT_FIRST{"idx > 0?"}
            
            INSTR_AFTER --> IS_NOT_FIRST
            IS_NOT_FIRST -- "Yes" --> INSTR_BEFORE["Add instrument_before:<br/>jmp .LCF{curr}<br/>.LCR{curr}: leaq 0x2008(%rsp), %rsp"]
            IS_NOT_FIRST -- "No" --> LOOP_END["Next Index"]
        end
        
        LOOP_END --> SHUFFLE["random.shuffle(fn.cache[2:-2])"]
        SHUFFLE --> FINISH["Obfuscation Complete"]
    end

    class START,WRAP_LOOP,SHUFFLE,INSTR_AFTER,INSTR_BEFORE codeEntity
```
Sources: [rwtools_x64/jumparound/instrument.py:19-49]()

---

### Code Entity Mapping

The pass interacts directly with the `librw_x64` IR (Intermediate Representation). The following diagram maps the obfuscation logic to the specific classes defined in the container.

**Diagram: Entity Association**
```mermaid
classDiagram
    class Instrument {
        +rewriter: Rewriter
        +do_instrument()
    }
    class Function {
        +cache: List~InstructionWrapper~
        +address: int
    }
    class InstructionWrapper {
        +address: int
        +instrument_before(InstrumentedInstruction)
        +instrument_after(InstrumentedInstruction)
    }
    class InstrumentedInstruction {
        +code: str
        +label: str
    }

    Instrument --> Function : "Iterates over"
    Function --> InstructionWrapper : "Contains"
    InstructionWrapper --> InstrumentedInstruction : "Stores snippets"
    
    note for Instrument "Uses random.shuffle on fn.cache"
    note for InstrumentedInstruction "Injected snippets use .LCR and .LCF labels"
```

| Entity | Role in JumpAround |
| :--- | :--- |
| `Instrument` | Main class implementing the `do_instrument` logic [rwtools_x64/jumparound/instrument.py:13](). |
| `fn.cache` | The list of instructions targeted for `random.shuffle` [rwtools_x64/jumparound/instrument.py:47-48](). |
| `instrument_after` | Hook used to inject the `call` to the next logical instruction [rwtools_x64/jumparound/instrument.py:32](). |
| `instrument_before` | Hook used to inject the stack-correction (`leaq 0x2008`) logic [rwtools_x64/jumparound/instrument.py:42](). |
| `enter_lbl` | Unique labels (e.g., `make_it_cursed_%x`) used to identify jump targets [rwtools_x64/jumparound/instrument.py:25,34](). |

Sources: [rwtools_x64/jumparound/instrument.py:7-48]()

---

# Page: Instrumentation Passes: AArch64 (rwtools_arm64)

# Instrumentation Passes: AArch64 (rwtools_arm64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/loader.py](librw_arm64/loader.py)
- [requirements.txt](requirements.txt)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)
- [rwtools_arm64/asan_trampoline/asantool.py](rwtools_arm64/asan_trampoline/asantool.py)
- [rwtools_arm64/asan_trampoline/instrument.py](rwtools_arm64/asan_trampoline/instrument.py)
- [rwtools_arm64/asan_trampoline/snippets.py](rwtools_arm64/asan_trampoline/snippets.py)
- [rwtools_arm64/counter/instrument.py](rwtools_arm64/counter/instrument.py)
- [rwtools_arm64/coverage/instrument.py](rwtools_arm64/coverage/instrument.py)

</details>



This page provides a high-level overview of the instrumentation passes available for the AArch64 architecture within the RetroWrite framework. These tools are located in the `rwtools_arm64/` directory and leverage the `librw_arm64` backend to modify binary behavior for analysis, debugging, and security research.

The instrumentation pipeline typically involves the `Loader` [librw_arm64/loader.py:18-19]() identifying functions and sections, followed by an `Instrument` class that injects `InstrumentedInstruction` objects into the function's instruction cache.

### Core Instrumentation Suites

The AArch64 backend supports several major instrumentation categories:

*   **Binary AddressSanitizer (BASan):** Implements memory safety checks by shadowing memory and validating accesses.
*   **AFL Coverage:** Injects trampolines and payloads to enable feedback-driven fuzzing with American Fuzzy Lop.
*   **Android-Specific Tools:** Specialized coverage and sanitization passes tailored for Android environments.
*   **Utility Passes:** Diagnostic tools for instruction counting and handling complex binary structures like data-in-text.

### System Architecture Overview

The following diagram illustrates the relationship between the instrumentation tools and the core rewriting engine.

**AArch64 Instrumentation Flow**
```mermaid
graph TD
    subgraph "librw_arm64 (Core)"
        L["Loader"]
        C["Container"]
        R["Rewriter"]
    end

    subgraph "rwtools_arm64 (Passes)"
        ASAN["asan_trampoline/instrument.py"]
        AFL["coverage/instrument.py"]
        CNT["counter/instrument.py"]
        FIX["thefix/instrument.py"]
    end

    L -->|"Function/Section List"| C
    C -->|"Instruction Cache"| ASAN
    C -->|"Instruction Cache"| AFL
    C -->|"Instruction Cache"| CNT
    
    ASAN -->|"InstrumentedInstruction"| C
    AFL -->|"InstrumentedInstruction"| C
    CNT -->|"InstrumentedInstruction"| C

    C --> R
    R -->|"Final Assembly"| OUT[".s File"]
```
Sources: [librw_arm64/loader.py:18-26](), [rwtools_arm64/asan_trampoline/asantool.py:13-56](), [rwtools_arm64/coverage/instrument.py:15-54]()

---

### AArch64 Binary AddressSanitizer (BASan)
The BASan implementation for AArch64 provides memory error detection by instrumenting loads and stores. It uses a shadow memory offset defined as `ASAN_SHADOW_OFF = 0x1000000000` [rwtools_arm64/asan_trampoline/instrument.py:19](). 

Key features include:
*   **Register Scarcity Handling:** Uses `stp` and `ldp` to spill and restore registers when not enough free registers are found via `RegisterAnalysis` [rwtools_arm64/asan_trampoline/instrument.py:130-143]().
*   **Flag Preservation:** Explicitly saves and restores the `nzcv` condition flags using `mrs` and `msr` [rwtools_arm64/asan_trampoline/instrument.py:146-148]().
*   **Complex Addressing:** Handles AArch64-specific modes like shifted registers in memory operands [rwtools_arm64/asan_trampoline/instrument.py:158-163]().

For details, see [AArch64 Binary AddressSanitizer (BASan)](#5.1).

### AArch64 AFL Coverage Instrumentation
This pass enables AFL fuzzing by injecting a "maybe_log" trampoline at branch targets. It supports both standard and persistent fuzzing modes.

*   **Trampoline Injection:** Injects code at conditional branches (`b.`, `cb`, `tb`) [rwtools_arm64/coverage/instrument.py:65-71]().
*   **Forkserver:** Injects a `.afl_sec` section containing the main AFL payload and forkserver logic [rwtools_arm64/coverage/instrument.py:78-82]().
*   **Persistent Mode:** Can hijack `_start` to wrap the target function in a fuzzing loop [rwtools_arm64/coverage/instrument.py:37-52]().

For details, see [AArch64 AFL Coverage Instrumentation](#5.2).

### AArch64 Android Coverage and Counter Passes
The `android_coverage` and `android_sancov` passes are specialized for mobile environments, often utilizing different syscall patterns for logging. The `counter` pass is a diagnostic tool that counts the execution of branch and link instructions.

*   **Counter Pass:** Tracks `bl`, `blr`, and `br` instructions [rwtools_arm64/counter/instrument.py:48-59]().
*   **Fini Hijack:** Injects a destructor into `.fini_array` to flush counts to `/tmp/countfile` upon program exit [rwtools_arm64/counter/instrument.py:112-114]().

For details, see [AArch64 Android Coverage (SanCov) and Counter Passes](#5.3).

### AArch64 Utility Passes: thefix and data_in_text
These passes address structural challenges in AArch64 binaries.

*   **thefix:** Converts call-type instructions to jumps with manual link register (`x30`) manipulation to bypass certain linker or instrumentation constraints.
*   **Data-in-Text:** Provides a runtime segfault handler to handle cases where data is embedded in executable sections, causing issues with XOM (Execute-Only Memory).

For details, see [AArch64 Utility Passes: thefix and data_in_text](#5.4).

---

### Code Entity Mapping

The following diagram maps the logical instrumentation concepts to the specific Python classes and methods that implement them.

**Instrumentation Logic Mapping**
```mermaid
classDiagram
    class Instrumenter {
        <<Interface>>
        do_instrument()
    }
    
    class ASan_Instrument {
        +get_mem_instrumentation()
        +instrument_init_array()
    }
    
    class AFL_Instrument {
        +instrument_persistent()
        +get_mem_instrumentation()
    }
    
    class Counter_Instrument {
        +count_x()
    }

    Instrumenter <|-- ASan_Instrument : rwtools_arm64/asan_trampoline/instrument.py
    Instrumenter <|-- AFL_Instrument : rwtools_arm64/coverage/instrument.py
    Instrumenter <|-- Counter_Instrument : rwtools_arm64/counter/instrument.py

    ASan_Instrument ..> snippets_py : Uses templates
    AFL_Instrument ..> main_payload_arm : Injects assembly
```
Sources: [rwtools_arm64/asan_trampoline/instrument.py:27-54](), [rwtools_arm64/coverage/instrument.py:15-54](), [rwtools_arm64/counter/instrument.py:10-44]()

---

# Page: AArch64 Binary AddressSanitizer (BASan)

# AArch64 Binary AddressSanitizer (BASan)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_arm64/asan/asantool.py](rwtools_arm64/asan/asantool.py)
- [rwtools_arm64/asan/instrument.py](rwtools_arm64/asan/instrument.py)
- [rwtools_arm64/asan/snippets.py](rwtools_arm64/asan/snippets.py)
- [rwtools_arm64/data_in_text/segfault_handler.s](rwtools_arm64/data_in_text/segfault_handler.s)
- [segfault_handler_source.c](segfault_handler_source.c)
- [setup.py](setup.py)

</details>



The AArch64 Binary AddressSanitizer (BASan) is a specialized instrumentation pass designed to detect memory safety violations (such as out-of-bounds accesses and use-after-frees) in AArch64 binaries. Unlike source-based ASan, BASan operates directly on the symbolized IR provided by `librw_arm64`. It implements shadow memory mapping, redzone insertion for stack and global variables, and complex register management to handle the architectural constraints of AArch64.

## Core Implementation and Orchestration

The BASan implementation is split between the orchestration logic in `asantool.py`, the instrumentation engine in `instrument.py`, and the assembly code templates in `snippets.py`.

### Orchestration Entry Point
The `asantool.py` script serves as the primary entry point for instrumenting a binary. It performs the following sequence:
1.  **Symbolization**: Uses `Loader` to extract functions, sections, and relocations [rwtools_arm64/asan/asantool.py:14-42]().
2.  **Analysis**: Executes `StackFrameAnalysis` and `RegisterAnalysis` to determine stack layouts and identify free registers available for instrumentation without clobbering application state [rwtools_arm64/asan/asantool.py:56-75]().
3.  **Instrumentation**: Initializes the `Instrument` class and invokes `do_instrument()` [rwtools_arm64/asan/asantool.py:109-110]().
4.  **Emission**: Dumps the transformed assembly to the output file [rwtools_arm64/asan/asantool.py:114]().

### Instrumentation Logic
The `Instrument` class in `rwtools_arm64/asan/instrument.py` handles the heavy lifting of modifying the binary IR. It defines the shadow memory offset used to map application memory to shadow bytes:
*   `ASAN_SHADOW_OFF = 0x1000000000` (64 GB) [rwtools_arm64/asan/instrument.py:19]().

### System Architecture Diagram
The following diagram illustrates the data flow from the raw binary through the analysis passes to the final instrumented assembly.

**BASan Instrumentation Pipeline**
```mermaid
graph TD
    subgraph "Orchestration (asantool.py)"
        A["Input Binary"] --> B["Loader (librw_arm64)"]
        B --> C["Rewriter.symbolize()"]
        C --> D["StackFrameAnalysis"]
        D --> E["RegisterAnalysis"]
        E --> F["Instrument.do_instrument()"]
        F --> G["Rewriter.dump()"]
        G --> H["Instrumented .s"]
    end

    subgraph "Instrumentation Engine (instrument.py)"
        F --> F1["instrument_globals()"]
        F --> F2["instrument_stack()"]
        F --> F3["get_mem_instrumentation()"]
        F3 --> F3a["Register Spilling (stp/ldp)"]
        F3 --> F3b["Shadow Map Check"]
        F3 --> F3c["NZCV Flag Preservation"]
    end

    subgraph "Payloads (snippets.py)"
        F3b --> S1["MEM_LOAD_X"]
        F3c --> S2["ASAN_REPORT"]
    end
```
Sources: [rwtools_arm64/asan/asantool.py:13-115](), [rwtools_arm64/asan/instrument.py:27-115](), [rwtools_arm64/asan/snippets.py:1-65]()

## Memory Access Instrumentation

BASan instruments memory instructions (`ldr`, `str`, etc.) by inserting a check before the access. This requires calculating the effective address, mapping it to the shadow region, and verifying the shadow byte.

### Register Scarcity and Spilling
AArch64 instrumentation requires several free registers (typically 5) to perform the shadow check. If `RegisterAnalysis` does not find enough free registers, BASan implements a spilling mechanism using `stp` (Store Pair) and `ldp` (Load Pair) to save and restore registers on the stack [rwtools_arm64/asan/instrument.py:144-157]().

*   **Pair Saving**: Uses `STACK_PAIR_REG_SAVE` (`stp {0}, {1}, [sp, -16]!`) [rwtools_arm64/asan/snippets.py:87]().
*   **Single Saving**: Uses `STACK_REG_SAVE` (`str {0}, [sp, -16]!`) [rwtools_arm64/asan/snippets.py:84]().

### Effective Address Calculation
For complex addressing modes (e.g., shifted registers or immediate offsets), BASan must calculate the final address into a register (`lexp`) before checking the shadow memory. This is handled by emitting instructions like `LSL` and `ADD` based on the instruction's operands [rwtools_arm64/asan/snippets.py:67-73]().

### NZCV Flag Preservation
Because the shadow check involves comparison (`cmp`) and conditional branches (`cbz`, `b.lt`), the processor's condition flags (`nzcv`) must be preserved if the original instruction or subsequent code depends on them. BASan saves the flags using `mrs {reg}, nzcv` and restores them via `msr nzcv, {reg}` [rwtools_arm64/asan/instrument.py:162-163]().

### Memory Check Logic
The shadow check varies based on the access size (1, 2, 4, 8, or 16 bytes). For an 8-byte access, the logic is:
1.  Shift the effective address right by 3 (`lsr`) to find the shadow index.
2.  Load the shadow byte from `[rbase + shadow_index]`.
3.  If the shadow byte is 0, the access is valid (`cbz`).
4.  Otherwise, trigger `__asan_report_load8_noabort` or similar [rwtools_arm64/asan/snippets.py:46-50]().

**Code Entity Mapping: Memory Instrumentation**
```mermaid
graph LR
    subgraph "instrument.py Logic"
        GMI["get_mem_instrumentation()"]
        REG["Register Selection"]
        SPILL["Register Spilling"]
    end

    subgraph "snippets.py Templates"
        ML8["MEM_LOAD_8"]
        ML4["MEM_LOAD_4"]
        REP["ASAN_REPORT"]
        SAV["STACK_PAIR_REG_SAVE"]
    end

    GMI --> REG
    GMI --> SPILL
    SPILL --> SAV
    GMI --> ML8
    GMI --> ML4
    ML8 -- "on failure" --> REP
```
Sources: [rwtools_arm64/asan/instrument.py:90-165](), [rwtools_arm64/asan/snippets.py:17-65](), [rwtools_arm64/asan/snippets.py:84-88]()

## Stack and Global Redzones

BASan protects against buffer overflows by surrounding variables with "redzones"—poisoned memory regions that trigger an ASan report if accessed.

### Stack Instrumentation
For functions with stack frames, BASan:
1.  Increases the stack frame size to accommodate redzones between local variables.
2.  Emits code to "poison" the redzones (writing non-zero values to shadow memory) upon function entry.
3.  "Unpoisons" the stack (writing zero to shadow memory) before function return.
4.  Handles leaf functions specially by adjusting `sp` by 256 bytes to avoid clobbering the redzone/ABI-reserved space [rwtools_arm64/asan/snippets.py:79-80]().

### Global Instrumentation
Global variables are instrumented by:
1.  Adding padding (redzones) between global symbols in data sections.
2.  Registering these globals with the ASan runtime during initialization.
3.  BASan uses `ASAN_INIT_FN` (`asan.module_ctor`) and `ASAN_DEINIT_FN` (`asan.module_dtor`) to manage the lifecycle of global poisoning [rwtools_arm64/asan/snippets.py:3-4]().

### Module Initialization
BASan injects a constructor into the `.init_array` section. This constructor calls `__asan_init` to initialize the ASan library [rwtools_arm64/asan/instrument.py:60-72]().

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Shadow Offset** | `ASAN_SHADOW_OFF` | `0x1000000000` |
| **Constructor** | `ASAN_INIT_FN` | Function added to `.init_array` |
| **Destructor** | `ASAN_DEINIT_FN` | Function added to `.fini_array` |
| **Spill Regs** | `asan_regs` | List of registers used for instrumentation |
| **Stack Adjust** | `LEAF_STACK_ADJUST` | `sub sp, sp, 256` for leaf functions |

Sources: [rwtools_arm64/asan/instrument.py:19-23](), [rwtools_arm64/asan/instrument.py:57-88](), [rwtools_arm64/asan/snippets.py:79-80](), [rwtools_arm64/asan/snippets.py:1-10]()

---

# Page: AArch64 AFL Coverage Instrumentation

# AArch64 AFL Coverage Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/loader.py](librw_arm64/loader.py)
- [requirements.txt](requirements.txt)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)
- [rwtools_arm64/asan_trampoline/asantool.py](rwtools_arm64/asan_trampoline/asantool.py)
- [rwtools_arm64/asan_trampoline/instrument.py](rwtools_arm64/asan_trampoline/instrument.py)
- [rwtools_arm64/asan_trampoline/snippets.py](rwtools_arm64/asan_trampoline/snippets.py)
- [rwtools_arm64/counter/instrument.py](rwtools_arm64/counter/instrument.py)
- [rwtools_arm64/coverage/instrument.py](rwtools_arm64/coverage/instrument.py)

</details>



This page details the implementation of AFL-compatible coverage instrumentation for AArch64 binaries. The instrumentation is designed to be compatible with the AFL/AFL++ forkserver and shared memory bitmap mechanisms. It supports standard branch-target coverage and an advanced persistent mode by hijacking the program entry point.

The implementation is primarily found in `rwtools_arm64/coverage/instrument.py` and `rwtools_arm64/android_coverage/instrument.py`.

## Overview and Purpose

The goal of this pass is to inject assembly "trampolines" at every basic block (specifically at branch targets) to log execution coverage into a shared memory region (`__afl_area_ptr`) managed by AFL. 

Key features include:
*   **Forkserver Initialization**: Injects code to initialize the AFL forkserver early in the execution (typically at the start of `main`).
*   **Trampoline Injection**: Instruments conditional and unconditional branches to update the AFL bitmap.
*   **Persistent Mode**: Optionally hijacks `_start` to wrap a target function in a fuzzing loop, significantly increasing performance.
*   **Payload Injection**: Appends a dedicated `.afl_sec` section containing the core AFL logic (`__afl_maybe_log`, `__afl_setup`, etc.).

## Instrumentation Logic

The `Instrument` class in `rwtools_arm64/coverage/instrument.py` orchestrates the process through the `do_instrument` method [rwtools_arm64/coverage/instrument.py:54-91]().

### Branch Target Instrumentation
The instrumenter iterates through all functions and instructions. It identifies branch instructions (e.g., `b.`, `cb`, `tb`, `cs`, `cc`) and injects a trampoline before the instruction following the branch [rwtools_arm64/coverage/instrument.py:65-76]().

### Forkserver and Main Initialization
To ensure the forkserver starts as early as possible without interfering with initialization routines, the instrumenter injects a call to `__afl_maybe_log` at the beginning of the `main` function [rwtools_arm64/coverage/instrument.py:58-62]().

### Code Entity Relationship Diagram

The following diagram shows how the Python instrumentation logic maps to the injected AArch64 assembly entities.

**Coverage Entity Mapping**
```mermaid
graph TD
    subgraph "Python Logic (instrument.py)"
        A["Instrument.do_instrument()"] -- "iterates" --> B["Function.cache"]
        A -- "creates" --> C[".afl_sec Section"]
        A -- "calls" --> D["get_mem_instrumentation()"]
    end

    subgraph "Injected Assembly (AArch64)"
        D -- "generates" --> E["trampoline_fmt_arm"]
        E -- "calls" --> F["__afl_maybe_log"]
        C -- "contains" --> F
        F -- "calls" --> G["__afl_setup"]
        F -- "calls" --> H["__afl_store"]
        G -- "opens" --> I["FORKSRV_FD (198)"]
    end

    B -- "branch target" --> E
```
Sources: [rwtools_arm64/coverage/instrument.py:54-91](), [rwtools_arm64/coverage/instrument.py:162-168](), [rwtools_arm64/coverage/instrument.py:100-102]()

## Assembly Payloads

### The Trampoline
The trampoline is a lightweight snippet injected at every instrumented location. It saves necessary registers, loads a random ID (the "location ID"), and calls the logging routine.

```assembly
// afl trampoline
stp x0, lr, [sp, #-16]!
mov x0, {random}
bl __afl_maybe_log
ldp x0, lr, [sp], #16
```
Sources: [rwtools_arm64/coverage/instrument.py:162-168]()

### Core Payloads (`.afl_sec`)
The `main_payload_arm` contains the logic for managing the AFL bitmap and communicating with the fuzzer [rwtools_arm64/coverage/instrument.py:172-220]():

1.  **`__afl_maybe_log`**: The entry point for every trampoline. It checks if the AFL area is initialized. If not, it calls `__afl_setup`.
2.  **`__afl_setup`**: Retrieves the shared memory ID from the environment variable `.AFL_SHM_ENV`, attaches the memory via `shmat`, and initializes the forkserver [rwtools_arm64/coverage/instrument.py:201-218]().
3.  **`__afl_store`**: Updates the shared memory bitmap using the formula: `bitmap[cur_loc ^ prev_loc]++`. It also handles the `prev_loc` update by shifting the current location ID [rwtools_arm64/coverage/instrument.py:215-218]().

## Forkserver Mechanism

The forkserver communicates with the AFL fuzzer using two file descriptors: `FORKSRV_FD` (198) and `FORKSRV_FD + 1` (199) [rwtools_arm64/coverage/instrument.py:100-103](). 

**Forkserver Communication Flow**
```mermaid
sequenceDiagram
    participant AFL as "AFL Fuzzer"
    participant FS as "Forkserver (__afl_setup)"
    participant Child as "Fuzzed Child Process"

    Note over FS: Injected in .afl_sec
    AFL->>FS: Write 4 bytes to FD 198 (Start)
    FS->>FS: fork()
    FS-->>Child: exec target
    FS->>AFL: Write Child PID to FD 199
    Child->>Child: Execute & Log Coverage
    Child->>AFL: Exit Status
    FS->>AFL: Write 4 bytes to FD 199 (Done)
```
Sources: [rwtools_arm64/coverage/instrument.py:78-80](), [rwtools_arm64/coverage/instrument.py:100-103]()

## Persistent Mode

Persistent mode allows fuzzing multiple inputs within a single process execution, avoiding `fork()` overhead. 

### Implementation
1.  **Hijacking `_start`**: The instrumenter searches for the `_start` function and replaces the standard call to `main` with a call to `__afl_persistent_instrumentation` [rwtools_arm64/coverage/instrument.py:37-52]().
2.  **Loop Injection**: It injects `persistent_payload` and `persistent_payload_loop` into the `.afl_sec` section [rwtools_arm64/coverage/instrument.py:85-91]().
3.  **Signal Handling**: Uses `SIGSTOP` (19) to synchronize with the fuzzer between iterations [rwtools_arm64/coverage/instrument.py:117-119]().

## Section Injection (`.afl_sec`)

The instrumentation pass creates a new `Section` named `.afl_sec` with a base address of `0x200000` [rwtools_arm64/coverage/instrument.py:79-82](). This section holds:
*   The `main_payload_arm` assembly logic.
*   Persistent mode payloads (if enabled).
*   Global variables for AFL state: `__afl_area_ptr`, `__afl_prev_loc`, and `__afl_setup_failure`.

The section is added to the container via `self.rewriter.container.add_data_section(afl_sec)` [rwtools_arm64/coverage/instrument.py:91](), ensuring it is emitted during the final assembly generation.

| Variable | Role |
| :--- | :--- |
| `__afl_area_ptr` | Pointer to the AFL shared memory bitmap. |
| `__afl_prev_loc` | Stores the ID of the previous basic block for edge coverage. |
| `__afl_setup_failure` | Flag to disable logging if SHM setup fails. |

Sources: [rwtools_arm64/coverage/instrument.py:78-91](), [rwtools_arm64/coverage/instrument.py:172-220]()

---

# Page: AArch64 Android Coverage (SanCov) and Counter Passes

# AArch64 Android Coverage (SanCov) and Counter Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_arm64/android_sancov/instrument.py](rwtools_arm64/android_sancov/instrument.py)
- [rwtools_arm64/asan_trampoline/asantool.py](rwtools_arm64/asan_trampoline/asantool.py)
- [rwtools_arm64/asan_trampoline/instrument.py](rwtools_arm64/asan_trampoline/instrument.py)
- [rwtools_arm64/asan_trampoline/snippets.py](rwtools_arm64/asan_trampoline/snippets.py)
- [rwtools_arm64/counter/instrument.py](rwtools_arm64/counter/instrument.py)
- [rwtools_arm64/coverage/instrument.py](rwtools_arm64/coverage/instrument.py)

</details>



This section details the instrumentation passes specifically designed for AArch64 Android environments and performance monitoring. These include a Sanitizer Coverage (SanCov) implementation for logging program counter (PC) values to disk, a block-level counter pass for profiling branch instructions, and specialized AddressSanitizer (ASan) variants.

## Android SanCov (PC Logging)

The `android_sancov` pass provides a lightweight mechanism for coverage collection on Android by logging the PC of executed basic blocks to a log file (`coverage.log`). Unlike AFL-based coverage, which uses a shared memory bitmap, this pass uses direct system calls to record execution flow.

### Implementation Details
The pass instruments branch targets to record execution. It targets conditional branches (`b.`, `cb`, `tb`), comparisons (`cs`, `cc`), and conditional negations/increments (`cin`, `cneg`) [rwtools_arm64/android_sancov/instrument.py:29-35](). 

Key features include:
*   **Instrumentation Site**: It instruments the instruction immediately following a branch [rwtools_arm64/android_sancov/instrument.py:36-40]().
*   **System Call Logging**: Instead of a library call, it uses the `write` (64) and `openat` (56) AArch64 syscalls directly via `svc` instructions [rwtools_arm64/android_sancov/instrument.py:106-125]().
*   **Singleton File Descriptor**: It implements a pattern to open the log file only once. The `setup_file` routine checks a global variable `myfile`; if zero, it opens `coverage.log` and stores the resulting FD [rwtools_arm64/android_sancov/instrument.py:114-134]().
*   **Data Section Injection**: A new section `.afl_sec` is injected at `0x200000` to house the assembly payloads for `write_pc` and `setup_file` [rwtools_arm64/android_sancov/instrument.py:42-45]().

### Data Flow: PC Logging
The following diagram illustrates how the instrumented code interacts with the injected syscall wrappers.

**Figure 1: Android SanCov Execution Flow**
```mermaid
graph TD
    subgraph "Original Code"
        A["Branch Instruction (e.g., b.ne)"] --> B["Next Instruction"]
    end

    subgraph "Injected Trampoline"
        B -- "instrument_before" --> C["Save GPRs + NZCV"]
        C --> D{"myfile == 0?"}
        D -- "Yes" --> E["bl setup_file"]
        D -- "No" --> F["bl write_pc"]
        E --> F
        F --> G["Restore GPRs + NZCV"]
    end

    subgraph "Syscall Payloads (.afl_sec)"
        E1["setup_file"] --> E2["svc 0x80 (openat)"]
        E2 --> E3["Store FD in myfile"]
        F1["write_pc"] --> F2["mov x8, 64 (write)"]
        F2 --> F3["svc 0x0"]
    end

    E -- "Calls" --> E1
    F -- "Calls" --> F1
```
Sources: [rwtools_arm64/android_sancov/instrument.py:48-135]()

## Counter Pass

The `counter` pass is designed to count the occurrences of specific branch instructions (`bl`, `blr`, `br`) during execution and flush the results to `/tmp/countfile` upon program termination.

### Technical Implementation
*   **Instruction Targeting**: The pass iterates through all functions and instruments every `br`, `bl`, and `blr` instruction [rwtools_arm64/counter/instrument.py:49-59]().
*   **Counter Storage**: It creates a `.counter` section containing three quad-word (64-bit) counters: `.counted0` (br), `.counted1` (bl), and `.counted2` (blr) [rwtools_arm64/counter/instrument.py:61-72]().
*   **Fini Hijack**: To ensure results are saved, the pass hijacks the `.fini_array` or the `.fini` section. It injects a payload that calls `fopen`, `fprintf`, and `exit` to write the counter values to disk [rwtools_arm64/counter/instrument.py:76-115]().

**Figure 2: Counter Pass Entity Mapping**
```mermaid
classDiagram
    class Instrument {
        +do_instrument()
        +count_x(instruction, x)
    }
    class Section_Counter {
        .counted0 (br)
        .counted1 (bl)
        .counted2 (blr)
    }
    class Section_Finiamola {
        +fopen("/tmp/countfile")
        +fprintf()
        +exit()
    }
    Instrument --|> Section_Counter : "Updates counters"
    Instrument --|> Section_Finiamola : "Injects flush logic"
    Section_Finiamola --* ".fini_array" : "Hijacks termination"
```
Sources: [rwtools_arm64/counter/instrument.py:10-116]()

## ASan Trampoline Variant

The `asan_trampoline` pass is a specialized version of the AddressSanitizer (BASan) for AArch64 that focuses on minimizing the overhead of register spills by using a trampoline-based approach and register liveness analysis.

### Orchestration and Analysis
The pass is orchestrated by `asantool.py`, which performs a standard symbolization and analysis pipeline:
1.  **Symbolization**: Uses `Loader` to extract functions, sections, and relocations [rwtools_arm64/asan_trampoline/asantool.py:14-49]().
2.  **Liveness Analysis**: Runs `StackFrameAnalysis` and `RegisterAnalysis` to identify free registers at every instruction offset [rwtools_arm64/asan_trampoline/asantool.py:56-75]().
3.  **Instrumentation**: The `Instrument` class uses the analysis results to select "free" registers for the ASan check, reducing the need to save/restore registers to the stack [rwtools_arm64/asan_trampoline/instrument.py:110-131]().

### Memory Access Check
The pass instruments memory accesses (loads/stores) by calculating the shadow memory address. It uses a fixed shadow offset of `0x1000000000` [rwtools_arm64/asan_trampoline/instrument.py:19]().

| Access Size | Logic Snippet | Description |
| :--- | :--- | :--- |
| 1, 2, 4 bytes | `MEM_LOAD_1/2/4` | Checks shadow byte and performs partial-byte comparison [rwtools_arm64/asan_trampoline/snippets.py:17-45]() |
| 8 bytes | `MEM_LOAD_8` | Direct check of shadow byte (must be 0) [rwtools_arm64/asan_trampoline/snippets.py:46-50]() |
| 16 bytes | `MEM_LOAD_16` | Checks two shadow bytes via `ldrsh` [rwtools_arm64/asan_trampoline/snippets.py:52-56]() |

If a check fails, the code branches to an ASan report label which calls `__asan_report_{type}{size}_noabort` [rwtools_arm64/asan_trampoline/snippets.py:62-65]().

Sources: [rwtools_arm64/asan_trampoline/asantool.py:1-115](), [rwtools_arm64/asan_trampoline/instrument.py:1-168](), [rwtools_arm64/asan_trampoline/snippets.py:1-189]()

---

# Page: AArch64 Utility Passes: thefix and data_in_text

# AArch64 Utility Passes: thefix and data_in_text

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_arm64/asan/instrument.py](rwtools_arm64/asan/instrument.py)
- [rwtools_arm64/data_in_text/segfault_handler.s](rwtools_arm64/data_in_text/segfault_handler.s)
- [rwtools_arm64/thefix/instrument.py](rwtools_arm64/thefix/instrument.py)
- [segfault_handler_source.c](segfault_handler_source.c)
- [setup.py](setup.py)

</details>



AArch64 binary rewriting presents unique challenges regarding call semantics and data-in-text access. The `thefix` pass and the `data_in_text` segfault handler provide specialized mechanisms to handle these edge cases, ensuring rewritten binaries maintain correct control flow and can handle memory accesses to executable-only (XOM) or non-readable text segments.

## Call Emulation: thefix

The `thefix` pass is a utility instrumentation designed to replace standard AArch64 call instructions (`bl`, `blr`) with branch instructions (`b`, `br`) while manually managing the link register (`x30`). This is particularly useful in environments where standard call semantics might be interfered with by other instrumentation or where explicit control over the return address is required.

### Implementation Details

The `Instrument` class in `thefix/instrument.py` iterates through all functions and their instruction caches. It identifies call-type instructions and transforms them:

1.  **Direct Calls (`bl`)**: Converted to `b` (branch).
2.  **Indirect Calls (`blr`)**: Converted to `br` (branch to register).

Before the branch occurs, the pass injects instrumentation to manually calculate the return address (the address of the next instruction, `instruction.address + 4`) and store it in `x30`.

### Data Flow for Call Emulation

| Original Instruction | Emulated Sequence |
| :--- | :--- |
| `bl <target>` | `adrp x30, (.fake.elf_header + <next_pc_page>)` <br> `add x30, x30, <next_pc_offset>` <br> `b <target>` |
| `blr <reg>` | `adrp x30, (.fake.elf_header + <next_pc_page>)` <br> `add x30, x30, <next_pc_offset>` <br> `br <reg>` |

The use of `.fake.elf_header` as a base allows the rewriter to calculate absolute addresses relative to the binary's load base in a PIE-compatible manner [rwtools_arm64/thefix/instrument.py:18-30]().

### Code Entity Map: thefix
The following diagram illustrates how the `thefix` pass interacts with the `librw_arm64` container to modify instructions.

Title: thefix Instrumentation Logic
```mermaid
graph TD
    subgraph "rwtools_arm64/thefix/instrument.py"
        A["Instrument.do_instrument()"] -- "Iterates" --> B["fn.cache"]
        B -- "Finds bl/blr" --> C["Instruction Transformation"]
    end

    subgraph "librw_arm64/container.py"
        D["InstructionWrapper"]
        E["InstrumentedInstruction"]
    end

    C -- "Sets mnemonic to 'b'/'br'" --> D
    C -- "Calls instrument_before()" --> D
    D -- "Appends" --> E
```
Sources: [rwtools_arm64/thefix/instrument.py:10-32](), [librw_arm64/container.py:1-16]()

---

## Data-in-Text: Segfault Handler

In AArch64, data is often embedded directly within code sections (e.g., literal pools). If a rewriter or a security policy (like Execute-Only Memory / XOM) prevents reading from the text segment, standard `ldr` instructions targeting these data-in-text locations will trigger a `SIGSEGV`.

RetroWrite provides a runtime segfault handler to catch these signals, decode the faulting instruction, and emulate the read operation.

### Signal Handler Mechanism

The handler is defined in `segfault_handler_source.c`. It uses the `ucontext_t` structure provided by the kernel during a signal to inspect the CPU state at the time of the fault [segfault_handler_source.c:9-14]().

1.  **Detection**: The handler is registered via `sigaction` with the `SA_SIGINFO` flag [segfault_handler_source.c:76-82]().
2.  **Instruction Decoding**: It reads the instruction bytes at the faulting `PC` [segfault_handler_source.c:16]().
3.  **Validation**: It checks if the instruction is a supported `ldr` variant using bitmasks:
    *   `ldr` (immediate, unsigned offset): `0x3fc00000` mask [segfault_handler_source.c:35-36]().
    *   `ldr` (literal): `0x3f000000` mask [segfault_handler_source.c:40-41]().
    *   `ldr` (register): `0x3f600000` mask [segfault_handler_source.c:44-45]().
4.  **Emulation**: It extracts the destination register index (`Rt`) from the bottom 5 bits of the instruction [segfault_handler_source.c:25]().
5.  **PC Redirection**: After emulating the load, it increments the `PC` in the context by 4 to skip the faulting instruction and resume execution [segfault_handler_source.c:27]().

### Integration via install_segfault_handler()

The rewriter injects the handler into the target binary by:
1.  Adding the handler's assembly (compiled from `segfault_handler.s` and `segfault_handler_source.c`) to the container.
2.  Modifying the entry point or `main` to call `register_handler()` before application logic executes [segfault_handler_source.c:84-86]().

### Code Entity Map: Segfault Handling
This diagram shows the relationship between the C handler and the AArch64 CPU context during a fault.

Title: Segfault Handler Data Flow
```mermaid
graph LR
    subgraph "Kernel / Signal Context"
        SIG["SIGSEGV"] --> UAC["ucontext_t"]
        UAC --> REGS["uc_mcontext.regs"]
        REGS --> PC["REG_PC (32)"]
    end

    subgraph "segfault_handler_source.c"
        H["handler(sig, info, uap)"]
        D["Instruction Decoder"]
        E["Register Emulator"]
    end

    UAC -- "Passed as void *uap" --> H
    H -- "Reads bytes at PC" --> D
    D -- "Extracts Rt" --> E
    E -- "Updates REGS[Rt]" --> REGS
    E -- "PC += 4" --> PC
```
Sources: [segfault_handler_source.c:7-27](), [segfault_handler_source.c:76-82]()

### Supported Load Instructions
The handler currently identifies the following AArch64 instruction patterns:

| Instruction Type | Mask | Expected Result |
| :--- | :--- | :--- |
| `ldr` (immediate) | `0x3fc00000` | `0x39400000` |
| `ldr` (literal) | `0x3f000000` | `0x18000000` |
| `ldr` (register) | `0x3f600000` | `0x38600000` |

*Note: Complex modes like pre-index, post-index, and `ldp` (Load Pair) are currently marked as TODO in the implementation [segfault_handler_source.c:51-59]().*

Sources: [segfault_handler_source.c:1-91](), [rwtools_arm64/thefix/instrument.py:1-32](), [rwtools_arm64/data_in_text/segfault_handler.s:1]()

---

# Page: Testing and Demos

# Testing and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/user_demo/README.md](demos/user_demo/README.md)
- [demos/user_demo/heap.c](demos/user_demo/heap.c)
- [demos/user_demo/stack.c](demos/user_demo/stack.c)
- [tests/integration/amd64_cpp/Makefile](tests/integration/amd64_cpp/Makefile)
- [tests/integration/amd64_cpp/shapes.cpp](tests/integration/amd64_cpp/shapes.cpp)

</details>



This section provides an overview of the testing infrastructure and demonstration programs used to validate RetroWrite's rewriting and instrumentation capabilities. The repository includes a variety of test suites ranging from simple C/C++ unit tests to complex kernel module fuzzing setups and full-scale integration benchmarks.

### Testing and Demo Overview

The testing ecosystem is designed to verify the correctness of the symbolization and rewriting pipeline across different languages (C, C++, Go) and environments (Userspace, Kernel).

```mermaid
graph TD
    subgraph "Test & Demo Infrastructure"
        A["retrowrite CLI"] --> B["Integration Tests"]
        A --> C["Userspace Demos"]
        A --> D["Kernel & Fuzzing Demos"]
    end

    subgraph "Code Entities"
        B --> B1["tests/integration/"]
        B --> B2["tests/coreutils_testsuite/"]
        C --> C1["demos/user_demo/"]
        C --> C2["demos/cpp_demo/"]
        D --> D1["demos/kernel_demo/"]
        D --> D2["demos/fuzzing/"]
    end

    B1 -.->|"validates"| L64["librw_x64"]
    B1 -.->|"validates"| L86["librw_arm64"]
    C1 -.->|"demonstrates"| ASAN["rwtools_x64/asan"]
```
Sources: [tests/integration/amd64_cpp/Makefile:29-34](), [demos/user_demo/README.md:1-18]()

---

## [Integration and Unit Tests](#6.1)

The `tests/` directory contains automated scripts and source files for validating core functionality. These tests ensure that rewritten binaries maintain functional parity with their original counterparts and that instrumentation (like ASan) correctly identifies bugs.

*   **C++ Integration**: Programs like `shapes.cpp` and `cppabi.cpp` test complex C++ features including inheritance, virtual tables, and exception handling [tests/integration/amd64_cpp/shapes.cpp:10-140]().
*   **Automated Suites**: Scripts such as `clone_and_test_coreutils.sh` and `clone_and_test_sqlite.sh` provide real-world validation by rewriting standard Linux utilities and libraries using the `retrowrite` CLI [tests/integration/amd64_cpp/Makefile:29-31]().
*   **Historical Evaluation**: The `old_evaluation` scripts provide analysis tools for benchmarking against datasets like Juliet or SPEC.

For details, see [Integration and Unit Tests](#6.1).

---

## [Demo Programs: Userspace](#6.2)

The `demos/` directory provides simple, human-readable examples of RetroWrite in action. These are categorized by the specific feature or language construct they demonstrate.

| Demo Category | Files | Purpose |
| :--- | :--- | :--- |
| **C Memory Safety** | `user_demo/heap.c`, `stack.c` | Demonstrates Heap/Stack Out-of-Bounds (OOB) and Use-After-Free (UAF) detection [demos/user_demo/heap.c:6-18](). |
| **C++ Vtables** | `cpp_demo/simple_inheritance.cpp` | Shows how virtual function calls are handled after rewriting. |
| **Exceptions** | `exception_demo/exception.cpp` | Validates LSDA and `.gcc_except_table` symbolization [tests/integration/amd64_cpp/shapes.cpp:261-280](). |
| **Full Output** | `throw_catch_demo/` | Provides a reference for the assembly generated when instrumenting C++ exceptions with ASan. |

For details, see [Demo Programs: Userspace](#6.2).

---

## [Demo Programs: Kernel Module and Fuzzing](#6.3)

RetroWrite supports kernel-level rewriting (KRetrowrite) and integration with fuzzing engines. These demos focus on the `instrument_module.sh` workflow and Syzkaller integration.

*   **Kernel Modules**: The `kernel_demo/` includes a `demo_module.c` that can be instrumented with KASan or KCov and loaded into a running kernel via `launch_vm.sh`.
*   **Fuzzing Integration**: The `fuzzing/` directory contains Docker-based setups for AFL and configuration files for fuzzing kernel filesystems (btrfs, ext4) using Syzkaller.

For details, see [Demo Programs: Kernel Module and Fuzzing](#6.3).

---

### System Component Mapping

The following diagram maps high-level demonstration goals to the specific code entities and scripts used to execute them.

```mermaid
graph LR
    subgraph "User Goals"
        G1["Test C++ Exceptions"]
        G2["Detect Heap Corruption"]
        G3["Fuzz Kernel Module"]
    end

    subgraph "Code Components"
        G1 --> C_SHAPES["tests/integration/amd64_cpp/shapes.cpp"]
        G2 --> C_HEAP["demos/user_demo/heap.c"]
        G3 --> S_KMOD["demos/kernel_demo/instrument_module.sh"]
    end

    C_SHAPES --> RW["retrowrite CLI"]
    C_HEAP --> RW
    S_KMOD --> KRW["krw.py / asantool.py"]
```
Sources: [tests/integration/amd64_cpp/shapes.cpp:220-256](), [demos/user_demo/heap.c:1-24](), [demos/user_demo/README.md:5-11]()

---

# Page: Integration and Unit Tests

# Integration and Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/rw.py](librw_arm64/rw.py)
- [tests/coreutils_testsuite/.gitignore](tests/coreutils_testsuite/.gitignore)
- [tests/coreutils_testsuite/clone_and_test_coreutils.sh](tests/coreutils_testsuite/clone_and_test_coreutils.sh)
- [tests/debian_packages/.gitignore](tests/debian_packages/.gitignore)
- [tests/debian_packages/ListPack](tests/debian_packages/ListPack)
- [tests/debian_packages/clone_packages.sh](tests/debian_packages/clone_packages.sh)
- [tests/debian_packages/test_rewrite.sh](tests/debian_packages/test_rewrite.sh)
- [tests/integration/amd64_cpp/Makefile](tests/integration/amd64_cpp/Makefile)
- [tests/integration/amd64_cpp/shapes.cpp](tests/integration/amd64_cpp/shapes.cpp)
- [tests/integration/amd64_cpp_simple/Makefile](tests/integration/amd64_cpp_simple/Makefile)
- [tests/integration/amd64_cpp_simple/cppabi.cpp](tests/integration/amd64_cpp_simple/cppabi.cpp)
- [tests/integration/amd64_cpp_simple/simple.cpp](tests/integration/amd64_cpp_simple/simple.cpp)
- [tests/old_evaluation/__init__.py](tests/old_evaluation/__init__.py)
- [tests/old_evaluation/analyze_afl_results.py](tests/old_evaluation/analyze_afl_results.py)
- [tests/sqlite_testsuite/clone_and_test_sqlite.sh](tests/sqlite_testsuite/clone_and_test_sqlite.sh)

</details>



The RetroWrite test suite comprises integration tests for C++ features, automated test suites for complex open-source projects (Coreutils, SQLite), and evaluation scripts for analyzing historical performance and security metrics. These tests ensure that the symbolization and rewriting pipeline maintains functional correctness across different compilers and instruction sets.

## C++ Integration Tests

The `tests/integration/` directory contains programs designed to exercise the most complex parts of the rewriting pipeline: C++ exception handling, virtual function tables (vtables), and multiple inheritance.

### amd64_cpp: Shape Hierarchy
This test uses a complex class hierarchy in `shapes.cpp` to validate:
*   **Virtual Method Tables:** Classes like `Shape`, `Circle`, and `Square` use virtual inheritance and overrides [tests/integration/amd64_cpp/shapes.cpp:84-140]().
*   **Exception Handling:** The `ShapeProgramError` class and deliberate errors (e.g., in `Pentagon::area()`) test the recovery of `.gcc_except_table` and LSDA [tests/integration/amd64_cpp/shapes.cpp:23-40](), [tests/integration/amd64_cpp/shapes.cpp:186-194]().
*   **Global Initializers:** The `early_init trigger` global object tests the handling of `.init_array` and constructors [tests/integration/amd64_cpp/shapes.cpp:282-289]().

### amd64_cpp_simple: ABI Validation
The `amd64_cpp_simple` suite focuses on low-level ABI compliance for exceptions. It includes a custom implementation of the C++ ABI (`cppabi.cpp`) to verify how RetroWrite interacts with the personality routine and unwinder [tests/integration/amd64_cpp_simple/cppabi.cpp:16-69]().

**Data Flow: C++ Rewriting Test**
The following diagram illustrates the flow from source code to a verified rewritten binary using the provided `Makefile` logic.

Title: C++ Rewriting Data Flow
```mermaid
graph TD
    subgraph "Source Space"
        CPP["shapes.cpp"]
    end

    subgraph "Build Space (Makefile)"
        OBJ["shapes.o"]
        ORIG["shapes (Binary)"]
    end

    subgraph "RetroWrite Pipeline"
        RW_BIN["retrowrite (CLI)"]
        ASM["shapes_rw.s"]
    end

    subgraph "Verification"
        REBUILT["rebuilt (Binary)"]
        EXEC["Execution & Exception Check"]
    end

    CPP -- "clang++ -c" --> OBJ
    OBJ -- "clang++ -pie" --> ORIG
    ORIG -- "retrowrite CLI" --> RW_BIN
    RW_BIN -- "Symbolization & Emission" --> ASM
    ASM -- "clang++" --> REBUILT
    REBUILT -- "./rebuilt" --> EXEC
```
Sources: [tests/integration/amd64_cpp/Makefile:18-34](), [tests/integration/amd64_cpp/shapes.cpp:1-40]()

---

## Automated Project Test Suites

RetroWrite includes scripts to clone, build, and test entire projects to ensure broad compatibility with various coding patterns and build systems.

### Coreutils Test Suite
The script `clone_and_test_coreutils.sh` automates the following process:
1.  Clones the GNU Coreutils repository [tests/coreutils_testsuite/clone_and_test_coreutils.sh:10-15]().
2.  Compiles the project to generate standard ELF executables [tests/coreutils_testsuite/clone_and_test_coreutils.sh:21-23]().
3.  Iterates through every executable in `src/`, symbolizing and rewriting them [tests/coreutils_testsuite/clone_and_test_coreutils.sh:25-35]().
4.  Runs the native `make check` suite against the **rewritten** binaries to verify functional parity [tests/coreutils_testsuite/clone_and_test_coreutils.sh:37]().

### SQLite TestSuite
Similar to Coreutils, `clone_and_test_sqlite.sh` targets the SQLite database engine. It rewrites key utilities including `sqlite3`, `testfixture`, and `sqldiff` [tests/sqlite_testsuite/clone_and_test_sqlite.sh:33-37](). It validates the rewriting by running the extensive TCL-based SQLite test suite [tests/sqlite_testsuite/clone_and_test_sqlite.sh:40]().

| Feature | Coreutils Test | SQLite Test |
| :--- | :--- | :--- |
| **Binary Type** | Standard CLI utilities | Database engine & test fixtures |
| **Verification** | `make check` | `make test` |
| **Special Handling** | `.fake.init_array` fix for `.so` [tests/coreutils_testsuite/clone_and_test_coreutils.sh:30-32]() | Standard CLI rewriting |

Sources: [tests/coreutils_testsuite/clone_and_test_coreutils.sh:1-38](), [tests/sqlite_testsuite/clone_and_test_sqlite.sh:1-41]()

---

## Evaluation and Analysis Scripts

The `tests/old_evaluation/` directory contains Python scripts used to analyze results from security research experiments (AFL fuzzing, Juliet suite, and SPEC benchmarks).

### AFL Result Analysis
`analyze_afl_results.py` processes fuzzer statistics to compare RetroWrite's performance against other instrumentation methods like `afl-gcc`, `qemu`, and `dyninst`.

*   **Data Extraction:** It extracts `fuzzer_stats` and `plot_data` from tarballs [tests/old_evaluation/analyze_afl_results.py:59-80]().
*   **Statistical Validation:** It computes p-values using the Mann-Whitney U test to determine if performance differences are statistically significant [tests/old_evaluation/analyze_afl_results.py:30-43]().
*   **Visualization:** Generates box plots comparing executions per second across systems [tests/old_evaluation/analyze_afl_results.py:166-215]().

Title: AFL Evaluation Data Flow
```mermaid
graph LR
    subgraph "Input Data"
        TAR["*.tar.gz (Fuzz Results)"]
    end

    subgraph "analyze_afl_results.py"
        JSON_GEN["results_to_json()"]
        CSV_GEN["results_to_csv()"]
        STATS["compute_p_values()"]
    end

    subgraph "Output Entities"
        TABLE["Execs Table (.tex/.csv)"]
        PLOT["Box Plot (PDF/PNG)"]
        MW["Mann-Whitney Results"]
    end

    TAR --> JSON_GEN
    JSON_GEN --> CSV_GEN
    CSV_GEN --> STATS
    CSV_GEN --> PLOT
    CSV_GEN --> TABLE
    STATS --> MW
```
Sources: [tests/old_evaluation/analyze_afl_results.py:46-165]()

---

## Debian Package Testing

The `tests/debian_packages/` directory contains infrastructure for large-scale testing across the Debian package repository.
*   **`ListPack`**: A comprehensive list of Debian packages to be tested [tests/debian_packages/ListPack:1-423]().
*   **`clone_packages.sh`**: Script to fetch package sources.
*   **`test_rewrite.sh`**: Orchestrates the downloading, extraction, and rewriting of binaries found within official `.deb` packages to ensure RetroWrite handles diverse, real-world ELF configurations.

Sources: [tests/debian_packages/ListPack:1-423](), [tests/debian_packages/.gitignore:1-6]()

---

# Page: Demo Programs: Userspace

# Demo Programs: Userspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/throw_catch_demo/Makefile](demos/throw_catch_demo/Makefile)
- [demos/throw_catch_demo/throw_catch.asan.s](demos/throw_catch_demo/throw_catch.asan.s)
- [demos/user_demo/README.md](demos/user_demo/README.md)
- [demos/user_demo/heap.c](demos/user_demo/heap.c)
- [demos/user_demo/stack.c](demos/user_demo/stack.c)

</details>



The RetroWrite repository includes a variety of userspace demonstration programs designed to showcase the rewriter's capabilities in handling C and C++ binaries. These demos specifically target AddressSanitizer (ASan) instrumentation, C++ vtable rewriting, and complex exception handling mechanisms like Language Specific Data Areas (LSDA).

## User Demos: Memory Safety (C)

The `user_demo/` directory contains fundamental test cases for memory corruption detection via binary rewriting. These programs are used to verify that RetroWrite can correctly instrument memory accesses to catch common bugs when linked against `libasan`.

### Heap Corruption (`heap.c`)
The `heap.c` program implements two common heap-based vulnerabilities:
1.  **Out-of-Bounds (OOB)**: Accesses `buf[SIZE]` where `buf` is allocated with `SIZE` bytes [demos/user_demo/heap.c:6-11]().
2.  **Use-After-Free (UAF)**: Writes to `buf[SIZE/2]` after `free(buf)` has been called [demos/user_demo/heap.c:13-18]().

### Stack Corruption (`stack.c`)
The `stack.c` program targets stack-based vulnerabilities:
1.  **Stack OOB**: Accesses an index beyond the stack-allocated array bounds [demos/user_demo/stack.c:6-10]().
2.  **Stack UAF**: Returns a pointer to a local stack buffer from `uafhelper` and subsequently writes to it in the caller [demos/user_demo/stack.c:12-21]().

### Execution Flow: Heap Test
The following diagram illustrates the workflow for testing heap vulnerabilities using the provided `Makefile`.

**Title: ASan Instrumentation Workflow for user_demo**
```mermaid
graph TD
    subgraph "Build Phase"
        A["heap.c"] -- "clang -fPIE" --> B["heap (Binary)"]
    end

    subgraph "RetroWrite Phase"
        B -- "retrowrite --asan" --> C["heap.s (Instrumented ASM)"]
        C -- "gcc -lasan" --> D["heap.asan (Final Binary)"]
    end

    subgraph "Validation Phase"
        D -- "run with arg '1'" --> E["ASan: heap-buffer-overflow"]
        D -- "run with arg '2'" --> F["ASan: heap-use-after-free"]
    end
```
Sources: [demos/user_demo/README.md:1-18](), [demos/user_demo/heap.c:26-39]()

## C++ Demos: Objects and Exceptions

RetroWrite provides specialized demos for C++ features, which require sophisticated handling of vtables, Run-Time Type Information (RTTI), and landing pads.

### Simple Inheritance and Vtables
The `cpp_demo/` and `shape_demo/` programs (e.g., `simple_inheritance.cpp`) demonstrate RetroWrite's ability to:
*   Identify and symbolize vtable structures in `.data.rel.ro` [demos/throw_catch_demo/throw_catch.asan.s:256-280]().
*   Maintain correct inheritance hierarchies when rewriting RTTI structures like `_ZTI` (Type Info) and `_ZTS` (Type Name Strings) [demos/throw_catch_demo/throw_catch.asan.s:210-251]().

### Exception Handling and LSDA
The `exception_demo/` and `throw_catch_demo/` test the preservation of the `.gcc_except_table`. This is critical for C++ `try/catch` blocks.

| Feature | Code Entity / Symbol | Description |
| :--- | :--- | :--- |
| **Personality Routine** | `__gxx_personality_v0` | Handles stack unwinding; referenced in `.cfi_personality` [demos/throw_catch_demo/throw_catch.asan.s:435](). |
| **LSDA Table** | `.LLSDA1220` | Language Specific Data Area containing the call-site table for exceptions [demos/throw_catch_demo/throw_catch.asan.s:436](). |
| **VTable** | `_ZTV9Rectangle` | Virtual method table for the `Rectangle` class [demos/throw_catch_demo/throw_catch.asan.s:258-260](). |
| **Type Info** | `_ZTI5Shape` | RTTI structure for the `Shape` base class [demos/throw_catch_demo/throw_catch.asan.s:281-287](). |

Sources: [demos/throw_catch_demo/throw_catch.asan.s:210-437](), [demos/throw_catch_demo/Makefile:1-15]()

## Analysis of `throw_catch.asan.s`

The `throw_catch.asan.s` file provides a reference for the assembly output produced by RetroWrite when instrumenting a C++ program with ASan.

### Data Flow for C++ Metadata
The diagram below shows how RetroWrite maps high-level C++ entities to the symbolized assembly sections found in the demo.

**Title: C++ Metadata Mapping in throw_catch.asan.s**
```mermaid
graph LR
    subgraph "Source Space (C++)"
        CLASS["class Rectangle : public Shape"]
        VIRT["virtual void draw()"]
        TRY["try { ... } catch (...)"]
    end

    subgraph "Assembly Space (throw_catch.asan.s)"
        ZTI["_ZTI9Rectangle (Type Info)"]
        ZTV["_ZTV9Rectangle (VTable)"]
        LSDA[".LLSDA (Exception Table)"]
        TEXT[".text (Instrumented Code)"]
    end

    CLASS --> ZTI
    CLASS --> ZTV
    VIRT --> ZTV
    TRY --> LSDA
    ZTV -.-> TEXT
    LSDA -.-> TEXT
```

### Key Implementation Details in Demo Assembly
*   **Symbolization of Constants**: Read-only strings used in `printf` or exceptions are converted into unique labels like `.LC2000` through `.LC2065` [demos/throw_catch_demo/throw_catch.asan.s:6-209]().
*   **Global Initializers**: The demo shows how `_GLOBAL__sub_I_throw_catch.cpp` is preserved to ensure C++ global constructors are executed [demos/throw_catch_demo/throw_catch.asan.s:410-427]().
*   **ASan Initialization**: The demo `Makefile` includes a `sed` command to reconcile version differences in the ASan API, changing `asan_init_v4` to `asan_init` to match the local environment's `libasan` [demos/throw_catch_demo/Makefile:12]().

Sources: [demos/throw_catch_demo/throw_catch.asan.s:1-437](), [demos/throw_catch_demo/Makefile:9-14]()

---

# Page: Demo Programs: Kernel Module and Fuzzing

# Demo Programs: Kernel Module and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/fuzzing/README.md](demos/fuzzing/README.md)
- [demos/fuzzing/docker/Dockerfile](demos/fuzzing/docker/Dockerfile)
- [demos/fuzzing/kernel/fuzz-module.sh](demos/fuzzing/kernel/fuzz-module.sh)
- [demos/kernel_demo/README.md](demos/kernel_demo/README.md)
- [demos/kernel_demo/demo_module.cfg](demos/kernel_demo/demo_module.cfg)
- [demos/kernel_demo/dev_demo.txt](demos/kernel_demo/dev_demo.txt)
- [demos/kernel_demo/instrument_module.sh](demos/kernel_demo/instrument_module.sh)
- [demos/kernel_demo/launch_vm.sh](demos/kernel_demo/launch_vm.sh)
- [demos/kernel_demo/module/Makefile](demos/kernel_demo/module/Makefile)
- [demos/kernel_demo/module/demo_module.c](demos/kernel_demo/module/demo_module.c)
- [demos/kernel_demo/setup.sh](demos/kernel_demo/setup.sh)

</details>



This page describes the demonstration environments for kernel module rewriting and automated fuzzing campaigns. These demos showcase the integration of **KRetrowrite** with kernel-level bug detection (KASan) and coverage-guided fuzzing (syzkaller/AFL).

## Kernel Module Demo

The `kernel_demo/` directory provides a complete environment to instrument an out-of-tree Linux kernel module with AddressSanitizer (ASan) and verify bug detection within a QEMU virtual machine.

### Target: `demo_module.c`
The demo module implements a character device `/dev/demo` [demos/kernel_demo/module/demo_module.c:19-21](). It contains a deliberate memory corruption bug in the `demo_write` function [demos/kernel_demo/module/demo_module.c:23-40]().

*   **Trigger**: Writing the string `"1337"` to the device [demos/kernel_demo/module/demo_module.c:31]().
*   **Vulnerability**: An out-of-bounds read occurs at `alloc[16]` on a buffer allocated with `kmalloc(16, ...)` [demos/kernel_demo/module/demo_module.c:25,32]().

### Instrumentation Workflow
The `instrument_module.sh` script automates the transformation from C source to an instrumented binary module (`.ko`).

1.  **Compilation**: The module is first compiled using the standard kernel build system to produce a `.ko` file [demos/kernel_demo/instrument_module.sh:29-31]().
2.  **Rewriting**: The script invokes `rwtools.kasan.asantool`, which uses the RetroWrite pipeline to symbolize the binary and inject KASan instrumentation [demos/kernel_demo/instrument_module.sh:43]().
3.  **Assembly**: The resulting assembly file (`_asan.S`) is assembled back into a kernel object using the system assembler `as` [demos/kernel_demo/instrument_module.sh:45]().

### Execution and Verification
The `launch_vm.sh` script boots a QEMU instance with a custom `initramfs` containing both the original and instrumented modules [demos/kernel_demo/launch_vm.sh:58-65]().

| Action | Result without RetroWrite | Result with RetroWrite (`_asan.ko`) |
| :--- | :--- | :--- |
| `echo 1234 > /dev/demo` | Normal execution (prints `41`) | Normal execution (prints `41`) |
| `echo 1337 > /dev/demo` | Prints `ffffffcc` (OOB read) | **KASAN: slab-out-of-bounds** report [demos/kernel_demo/README.md:61-63]() |

**Sources:** [demos/kernel_demo/module/demo_module.c:1-78](), [demos/kernel_demo/instrument_module.sh:1-48](), [demos/kernel_demo/launch_vm.sh:1-68](), [demos/kernel_demo/README.md:1-128]()

---

## Fuzzing Infrastructure

RetroWrite supports fuzzing both userspace binaries (via AFL) and kernel modules (via syzkaller).

### Userspace Fuzzing (AFL)
The `fuzzing/docker/` directory contains a Docker-based environment for scaling AFL campaigns.

*   **Environment**: The `Dockerfile` sets up a complete toolchain including AFL (patched for RetroWrite compatibility), Dyninst, and the RetroWrite Python environment [demos/fuzzing/docker/Dockerfile:28-86]().
*   **Orchestration**:
    *   `build.py`: Handles the compilation and instrumentation of targets defined in `build.yaml` [demos/fuzzing/docker/Dockerfile:75-77]().
    *   `fuzz.py`: Manages the execution of AFL instances using configurations from `fuzz-config.yaml` [demos/fuzzing/docker/Dockerfile:104-105]().

### Kernel Fuzzing (syzkaller)
The kernel fuzzing setup is designed to compare the performance and bug-finding capabilities of source-based KASan/KCOV against RetroWrite-instrumented binaries.

#### System Components and Data Flow
The following diagram illustrates how RetroWrite integrates into the syzkaller fuzzing loop for kernel modules.

**Kernel Fuzzing Data Flow**
```mermaid
graph TD
    subgraph "Host Development Environment"
        A["Plain Module (.ko)"] --> B["rwtools.kasan.asantool"]
        B --> C["Instrumented ASM (.S)"]
        C --> D["Instrumented Module (.ko)"]
    end

    subgraph "syzkaller Infrastructure"
        E["syz-manager"] -- "Deploys" --> F["QEMU VM 1"]
        E -- "Deploys" --> G["QEMU VM N"]
        H["Config (.cfg)"] -- "Configures" --> E
        I["Syzlang (.txt)"] -- "Defines Interface" --> E
    end

    D -- "Injected into" --> J["initramfs.cpio.gz"]
    J -- "Loaded by" --> F
    J -- "Loaded by" --> G

    F -- "Coverage/Crash" --> E
    G -- "Coverage/Crash" --> E
```
**Sources:** [demos/fuzzing/kernel/fuzz-module.sh:80-95](), [demos/kernel_demo/demo_module.cfg:1-28](), [demos/kernel_demo/dev_demo.txt:1-8]()

### Fuzzing Campaign Orchestration
The `fuzz-module.sh` script automates the comparison between "source" (compiled with `-fsanitize=kernel-address`) and "binary" (RetroWrite instrumented) modules.

1.  **Module Preparation**: It builds two versions of the target module: one with native KASan/KCOV and one plain version that is subsequently instrumented by RetroWrite using the `--kcov` flag [demos/fuzzing/kernel/fuzz-module.sh:65-87]().
2.  **Configuration Generation**: Uses `generate_config.py` to create syzkaller configuration files, specifying the kernel image, SSH keys, and the specific system calls to target [demos/fuzzing/kernel/fuzz-module.sh:123-133]().
3.  **Campaign Execution**: Launches `syz-manager` for a defined `CAMPAIGN_DURATION` (e.g., 3 hours) across multiple VMs [demos/fuzzing/kernel/fuzz-module.sh:10-14, 136-142]().

### Syzkaller Interface Definition
To fuzz a specific module like the `demo_module`, a syzlang file (`dev_demo.txt`) defines the interface:
*   **Resource**: `fd_demo` representing the file descriptor [demos/kernel_demo/dev_demo.txt:4]().
*   **Calls**: `openat$demo` and `write$demo` targeting the `/dev/demo` path [demos/kernel_demo/dev_demo.txt:6-7]().

**Sources:** [demos/fuzzing/kernel/fuzz-module.sh:1-182](), [demos/kernel_demo/dev_demo.txt:1-8](), [demos/kernel_demo/demo_module.cfg:1-28](), [demos/fuzzing/README.md:1-50]()

---

## Code-to-System Mapping

The following table maps the demo scripts to the underlying RetroWrite and third-party entities they interact with.

| Demo Script | RetroWrite Component | External Entity | Role |
| :--- | :--- | :--- | :--- |
| `instrument_module.sh` | `rwtools.kasan.asantool` [demos/kernel_demo/instrument_module.sh:43]() | `as` (Assembler) | Converts `.ko` to instrumented assembly and back. |
| `setup.sh` | `requirements.txt` [demos/kernel_demo/setup.sh:28]() | `cftool` (Go) | Sets up Python venv and builds the kernel control-flow tool. |
| `fuzz-module.sh` | `rwtools.kasan.asantool --kcov` [demos/fuzzing/kernel/fuzz-module.sh:87]() | `syz-manager` | Runs automated fuzzing comparison campaigns. |
| `launch_vm.sh` | N/A | `qemu-system-x86_64` [demos/kernel_demo/launch_vm.sh:58]() | Provides the runtime environment for kernel modules. |

**Sources:** [demos/kernel_demo/setup.sh:1-88](), [demos/kernel_demo/instrument_module.sh:1-48](), [demos/fuzzing/kernel/fuzz-module.sh:1-182]()

---

# Page: CI/CD and Integration Benchmarking

# CI/CD and Integration Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action.yml](.github/workflows/action.yml)
- [integration/git_hooks/action.yml](integration/git_hooks/action.yml)
- [integration/rewrite_all.sh](integration/rewrite_all.sh)
- [integration/run_test.py](integration/run_test.py)
- [integration/runner.sh](integration/runner.sh)

</details>



This section provides an overview of the continuous integration (CI) infrastructure and the performance benchmarking pipeline used to validate RetroWrite. The system is designed to automatically verify correctness and performance impact on a regular basis, specifically targeting AArch64 performance using the SPEC CPU 2017 suite.

## Continuous Integration Overview

RetroWrite utilizes GitHub Actions to manage its CI lifecycle. Unlike standard cloud-based runners, the project employs a `self-hosted` runner `[.github/workflows/action.yml:12-12]()` to accommodate the heavy resource requirements and long execution times associated with binary rewriting and benchmarking.

The CI workflow is configured with an exceptionally high timeout of 100 hours `[.github/workflows/action.yml:13-13]()` to ensure that full SPEC benchmark suites can complete. The primary entry point for the automation is `integration/runner.sh`, which is triggered on every push `[.github/workflows/action.yml:23-23]()`.

### Commit Gating
To prevent every minor commit from triggering a multi-day benchmarking run, the pipeline uses a gating mechanism based on commit messages. The runner checks for the keyword **"Experiment"** in the latest commit message; if absent, the benchmarking script exits early `[integration/runner.sh:27-27]()`.

For details on the CI configuration and git hooks, see [GitHub Actions CI Workflow](#7.1).

## SPEC CPU 2017 Benchmarking Pipeline

The benchmarking pipeline is a multi-stage process that automates the transformation of original binaries into instrumented versions, executes them within the SPEC environment, and visualizes the results.

### Pipeline Flow
The orchestration logic resides in `integration/runner.sh`, which performs the following high-level steps:
1.  **Environment Setup**: Installs system dependencies (e.g., `capstone`, `pyelftools`, `matplotlib`) and locates the SPEC installation via the `BENCHDIR` environment variable `[integration/runner.sh:24-35]()`.
2.  **Batch Rewriting**: Invokes `rewrite_all.sh` to apply specific instrumentation passes (e.g., ASan, counters) to a set of pre-compiled binaries `[integration/runner.sh:51-52]()`.
3.  **SPEC Integration**: Uses `run_test.py` to map rewritten binaries to their corresponding SPEC benchmark folders and generate the `runcpu` execution command `[integration/runner.sh:56-57]()`.
4.  **Execution**: Runs the benchmarks and collects performance data `[integration/runner.sh:60-68]()`.
5.  **Visualization**: Processes the raw SPEC results using `analyze_spec_results.py` to generate PDF plots comparing the rewritten binaries against baselines `[integration/runner.sh:71-74]()`.

### Notification System
The pipeline includes an optional Telegram notification feature. If bot keys are present in `~/.telegram_botkey`, the runner sends a message and the resulting performance plot directly to the developer upon completion `[integration/runner.sh:82-90]()`.

For detailed coverage of the benchmarking scripts and data formats, see [SPEC CPU 2017 Benchmarking Pipeline](#7.2).

## System Architecture: CI & Benchmarking

The following diagram illustrates the relationship between the GitHub Actions workflow, the integration scripts, and the external SPEC CPU 2017 environment.

### CI/CD Orchestration Flow
"
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        A[".github/workflows/action.yml"] -- "triggers" --> B["integration/runner.sh"]
    end

    subgraph "Local Execution Space (Self-Hosted)"
        B -- "calls" --> C["integration/rewrite_all.sh"]
        B -- "calls" --> D["integration/run_test.py"]
        B -- "calls" --> E["integration/analyze_spec_results.py"]
        
        C -- "executes" --> F["retrowrite CLI"]
        D -- "populates" --> G["SPEC BENCHDIR"]
    end

    subgraph "External Entities"
        G -- "executes" --> H["runcpu (SPEC 2017)"]
        H -- "outputs" --> I["result/*.txt"]
        I -- "consumed by" --> E
        B -- "notifies" --> J["Telegram API"]
    end
```
"
**Sources:** `[.github/workflows/action.yml:23-23]()`, `[integration/runner.sh:52-74]()`, `[integration/run_test.py:11-12]()`.

### Binary Transformation Pipeline
The following diagram bridges the high-level runner logic to the specific code entities responsible for binary preparation and mapping.

"
```mermaid
graph LR
    subgraph "rewrite_all.sh [Logic]"
        RA1["Loop ~/bins"]
        RA2["Apply --asan"]
        RA3["Apply -m counter"]
    end

    subgraph "run_test.py [Code Entities]"
        RT1["tests {dict}"]
        RT2["hashlib.md5"]
        RT3["PATH_TESTS"]
    end

    RA1 --> RA2
    RA1 --> RA3
    RA2 -- "Rewritten Binaries" --> RT1
    RA3 -- "Rewritten Binaries" --> RT1
    
    RT1 -- "maps to" --> RT3
    RT2 -- "verifies" --> RT3
```
"
**Sources:** `[integration/rewrite_all.sh:11-52]()`, `[integration/run_test.py:14-48]()`, `[integration/run_test.py:98-103]()`.

## Data and Artifacts
The pipeline produces several artifacts during execution:
| Artifact | Source / Location | Description |
| :--- | :--- | :--- |
| **Rewritten Binaries** | `bins_rw/` | Binaries processed by `retrowrite` during the CI run `[integration/rewrite_all.sh:9-9]()`. |
| **Execution Logs** | `$WORKDIR/log` | Standard output and error from the benchmarking process `[integration/runner.sh:39-39]()`. |
| **Performance Plots** | `plots/out.pdf` | Generated comparison graphs (e.g., Baseline vs. bASAN) `[integration/runner.sh:74-74]()`. |
| **SPEC Results** | `plots/bASAN.txt` | Aggregated raw text results from SPEC `runcpu` `[integration/runner.sh:68-68]()`. |

**Sources:** `[integration/runner.sh:1-101]()`, `[integration/rewrite_all.sh:1-53]()`.

---

# Page: GitHub Actions CI Workflow

# GitHub Actions CI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/action.yml](.github/workflows/action.yml)
- [integration/git_hooks/action.yml](integration/git_hooks/action.yml)
- [integration/git_hooks/commit-msg](integration/git_hooks/commit-msg)

</details>



The RetroWrite Continuous Integration (CI) infrastructure is designed to handle long-running performance evaluations, specifically targeting the SPEC CPU 2017 benchmark suite. Unlike standard CI pipelines that focus on unit tests, this workflow manages a heavy-duty rewriting and execution pipeline on self-hosted hardware.

## CI Configuration and Infrastructure

The primary CI configuration is defined in `.github/workflows/action.yml`. It is triggered on every `push` event to the repository [[.github/workflows/action.yml:4-6]]().

### Self-Hosted Runner and Timeouts
Due to the computational intensity of rewriting the entire SPEC CPU 2017 suite and executing the resulting binaries, the workflow utilizes a `self-hosted` runner [[.github/workflows/action.yml:12]](). 

The most notable configuration detail is the `timeout-minutes` setting, which is set to `360000` (equivalent to 100 hours) [[.github/workflows/action.yml:13]](). This extreme timeout is necessary because a full SPEC run, including instrumentation (e.g., ASan) and subsequent execution, can span several days.

### Execution Flow
The workflow consists of a single job named `build` with the following steps:
1.  **Checkout**: Uses `actions/checkout@v2` with a `fetch-depth` of 5 [[.github/workflows/action.yml:18-22]]().
2.  **Benchmark Execution**: Executes the core benchmarking script `bash integration/runner.sh` [[.github/workflows/action.yml:25]]().

Sources: [[.github/workflows/action.yml:1-33]](), [[integration/git_hooks/action.yml:1-33]]()

---

## Commit Message Gating (The 'Experiment' Keyword)

To prevent the 100-hour CI process from triggering on every minor documentation change or small bug fix, the project implements a gating mechanism via a git hook. This ensures that the heavy SPEC benchmark pipeline only runs when explicitly requested.

### `commit-msg` Hook Logic
The script `integration/git_hooks/commit-msg` is intended to be placed in the local `.git/hooks/` directory of a developer's environment [[integration/git_hooks/commit-msg:1-4]](). 

The hook performs the following checks:
1.  **Keyword Search**: It greps the commit message for the string `"^Experiment"` [[integration/git_hooks/commit-msg:6]]().
2.  **Warning/Bypass**: If the keyword is missing, it displays a warning that the CI will not run the benchmark for this commit [[integration/git_hooks/commit-msg:7-10]]().
3.  **Configuration Verification**: If the keyword is present, it extracts the current configuration from `integration/runner.sh` and `integration/run_test.py` to show the developer exactly what will be run [[integration/git_hooks/commit-msg:15-23]]().
4.  **Interactive Confirmation**: It prompts the user for confirmation (`y/n`) before allowing the commit to proceed [[integration/git_hooks/commit-msg:26-30]]().

### Natural Language to Code Mapping: CI Gating
The following diagram illustrates how the developer's intent (expressed in natural language within a commit message) interacts with the code entities to trigger the CI pipeline.

**CI Trigger Logic Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        A["git commit -m 'Experiment: test asan'"] --> B["integration/git_hooks/commit-msg"]
        B -- "grep '^Experiment'" --> C{"Keyword Found?"}
        C -- "Yes" --> D["Verify integration/runner.sh"]
        D --> E["Verify integration/run_test.py"]
        E --> F["User Confirmation (y/n)"]
        F -- "y" --> G["Commit Successful"]
    end

    subgraph "GitHub Actions Space"
        G -- "git push" --> H[".github/workflows/action.yml"]
        H --> I["runs-on: self-hosted"]
        I --> J["bash integration/runner.sh"]
    end

    C -- "No" --> K["Commit Allowed (CI Ignored)"]
```
Sources: [[integration/git_hooks/commit-msg:1-36]](), [[.github/workflows/action.yml:1-25]]()

---

## Integration Components

The CI workflow acts as an orchestrator for several internal scripts located in the `integration/` directory.

### Component Interaction
The workflow bridges the gap between the GitHub repository and the physical benchmarking machine.

| Component | File Path | Role in CI |
| :--- | :--- | :--- |
| **Workflow Config** | `.github/workflows/action.yml` | Entry point; defines timeout and runner type [[.github/workflows/action.yml:1-13]](). |
| **Git Hook** | `integration/git_hooks/commit-msg` | Local gatekeeper; ensures SPEC runs are intentional [[integration/git_hooks/commit-msg:6-12]](). |
| **Runner Script** | `integration/runner.sh` | Main execution script invoked by CI to start the benchmark [[.github/workflows/action.yml:25]](). |
| **Test Config** | `integration/run_test.py` | Configures specific `runcpu` parameters displayed by the hook [[integration/git_hooks/commit-msg:20-23]](). |

### Data Flow: CI Pipeline to Benchmark
This diagram shows the relationship between the CI YAML configuration and the underlying integration scripts.

**CI Orchestration Data Flow**
```mermaid
graph LR
    subgraph "GitHub Workflow Entity"
        W["action.yml"]
    end

    subgraph "Code Entity Space"
        R["integration/runner.sh"]
        T["integration/run_test.py"]
        H["integration/git_hooks/commit-msg"]
    end

    W -- "invokes" --> R
    H -- "inspects" --> R
    H -- "parses runcpu cmds" --> T
    R -- "orchestrates" --> T
```
Sources: [[.github/workflows/action.yml:25]](), [[integration/git_hooks/commit-msg:17-22]]()

---

# Page: SPEC CPU 2017 Benchmarking Pipeline

# SPEC CPU 2017 Benchmarking Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/plots/ARMore.txt](integration/plots/ARMore.txt)
- [integration/plots/ARMore_call_emulation.txt](integration/plots/ARMore_call_emulation.txt)
- [integration/plots/analyze_spec_results.py](integration/plots/analyze_spec_results.py)
- [integration/plots/baseline.txt](integration/plots/baseline.txt)
- [integration/plots/cloudlab_call_emulation.txt](integration/plots/cloudlab_call_emulation.txt)
- [integration/plots/cloudlab_symbolized.txt](integration/plots/cloudlab_symbolized.txt)
- [integration/plots/out.pdf.csv](integration/plots/out.pdf.csv)
- [integration/plots/out.pdf.pdf](integration/plots/out.pdf.pdf)
- [integration/rewrite_all.sh](integration/rewrite_all.sh)
- [integration/run_test.py](integration/run_test.py)
- [integration/runner.sh](integration/runner.sh)

</details>



This page details the automated pipeline used to evaluate RetroWrite's performance and correctness using the SPEC CPU 2017 benchmark suite. The pipeline handles environment provisioning, batch binary rewriting, SPEC test execution, and automated result visualization.

### Pipeline Architecture Overview

The benchmarking process is orchestrated through a series of shell and Python scripts located in the `integration/` directory. The flow starts with environment setup, proceeds to binary transformation, executes the benchmarks via the `runcpu` utility, and concludes with data analysis.

#### Data Flow and Orchestration
The following diagram illustrates the relationship between the various scripts and the data they consume or produce.

**Benchmarking Data Flow**
```mermaid
graph TD
    subgraph "Orchestration Layer"
        Runner["runner.sh"]
        RewriteAll["rewrite_all.sh"]
    end

    subgraph "Execution Layer"
        RunTest["run_test.py"]
        SPEC["SPEC runcpu"]
    end

    subgraph "Analysis Layer"
        Analyze["analyze_spec_results.py"]
        Plots["integration/plots/"]
    end

    Runner -->|"invokes"| RewriteAll
    RewriteAll -->|"produces"| BinsRW["bins_rw/ (Rewritten Binaries)"]
    BinsRW -->|"input to"| RunTest
    RunTest -->|"generates"| RunCmd["runcpu command"]
    RunCmd -->|"executes"| SPEC
    SPEC -->|"outputs"| ResultFiles["$BENCHDIR/result/*.txt"]
    ResultFiles -->|"processed by"| Analyze
    Analyze -->|"generates"| PDF["out.pdf"]
    PDF -->|"stored in"| Plots
```
Sources: [integration/runner.sh:50-74](), [integration/rewrite_all.sh:9-52](), [integration/run_test.py:78-115]()

---

### Environment Orchestration (`runner.sh`)

The `runner.sh` script serves as the entry point for the CI/CD pipeline. It is typically triggered by GitHub Actions when a commit message contains the "Experiment" keyword [integration/runner.sh:27-27]().

Key responsibilities include:
*   **Workspace Management**: Creates a unique `WORKDIR` based on the commit SHA and message [integration/runner.sh:21-23]().
*   **Dependency Installation**: Installs necessary system libraries (`libjpeg-dev`, `poppler-utils`, etc.) and Python packages (`matplotlib`, `pandas`, `capstone`) [integration/runner.sh:31-35]().
*   **Telegram Integration**: If bot keys are present in `~/.telegram_botkey`, it sends the final benchmark plot directly to the developer [integration/runner.sh:80-94]().
*   **Failure Recovery**: Implements a trap to archive the environment upon error for debugging [integration/runner.sh:41-43]().

Sources: [integration/runner.sh:1-101]()

---

### Batch Rewriting (`rewrite_all.sh`)

The `rewrite_all.sh` script automates the application of RetroWrite to a directory of baseline binaries (usually located in `~/bins`). It supports multiple instrumentation modes via the first command-line argument [integration/rewrite_all.sh:16-51]().

| Mode | Description | Command |
| :--- | :--- | :--- |
| `nothing` | Simple copy, used for baseline validation. | `cp ${binary_full} bins_rw/` |
| `asan` | Applies AddressSanitizer instrumentation. | `./retrowrite --asan ...` |
| `counter` | Applies the basic block counter instrumentation. | `./retrowrite -m counter ...` |
| `asan_trampoline` | Applies ASan with trampoline-based redirection. | `./retrowrite -m asan_trampoline ...` |
| (default) | Performs symbolization and re-assembly without instrumentation. | `./retrowrite ...` |

Sources: [integration/rewrite_all.sh:11-52]()

---

### SPEC Integration (`run_test.py`)

The `run_test.py` script bridges the gap between RetroWrite's output and the SPEC CPU 2017 directory structure. It maps short binary names to their full SPEC benchmark designations [integration/run_test.py:14-48]().

**Core Logic:**
1.  **Binary Mapping**: Uses the `tests` dictionary to find the target SPEC directory (e.g., `ldecod_r` maps to `525.x264_r`) [integration/run_test.py:27-40]().
2.  **Integrity Check**: Calculates the MD5 checksum of the rewritten binary for logging [integration/run_test.py:98-100]().
3.  **Deployment**: Clears the SPEC `run` directory and copies the rewritten binary into the SPEC `exe` folder, renaming it to the expected `_base.mytest-64` format [integration/run_test.py:102-103]().
4.  **Command Generation**: Outputs the exact `runcpu` command required to execute the suite using a specific configuration file (e.g., `counter.cfg`) [integration/run_test.py:115-115]().

**Binary-to-SPEC Mapping Entity Map**
```mermaid
classDiagram
    class run_test_py {
        +dict tests
        +cmd(text)
        +run(command)
    }
    class SPEC_Structure {
        +benchspec/CPU/
        +500.perlbench_r/exe/
        +525.x264_r/exe/
    }
    run_test_py --> SPEC_Structure : "Deploys to"
    run_test_py : "ldecod_r" --> "525.x264_r"
    run_test_py : "cpugcc_r" --> "502.gcc_r"
    run_test_py : "xz_r" --> "557.xz_r"
```
Sources: [integration/run_test.py:14-48](), [integration/run_test.py:102-103]()

---

### Results Analysis (`analyze_spec_results.py`)

Once `runcpu` completes, results are stored in text files (e.g., `CPU2017.001.txt`). The `analyze_spec_results.py` script parses these files to extract performance metrics and generate visualizations.

**Implementation Details:**
*   **Parsing**: The `results_to_csv` function scans SPEC output files for the results table (demarcated by `=======`), extracting the benchmark name and the "Rate" or "Run Time" value [integration/plots/analyze_spec_results.py:10-53]().
*   **Categorization**: It identifies benchmarks as C or C++ to assist in overhead analysis [integration/plots/analyze_spec_results.py:40-42]().
*   **Visualization**:
    *   Uses `seaborn` and `matplotlib` to create bar plots [integration/plots/analyze_spec_results.py:89-94]().
    *   Implements `height_limit` patching to handle outliers that would otherwise skew the plot scale [integration/plots/analyze_spec_results.py:86-106]().
    *   Calculates overhead percentages relative to a baseline or source-based ASan [integration/plots/analyze_spec_results.py:131-154]().

**Analysis Pipeline Entities**
```mermaid
graph LR
    subgraph "Data Parsing"
        Raw[".txt SPEC Results"] --> results_to_csv["results_to_csv()"]
        results_to_csv --> CSV["out.csv"]
    end

    subgraph "Reporting"
        CSV --> ascii_pp["ascii_pp()"]
        CSV --> to_latex["to_latex()"]
        CSV --> plot["plot()"]
    end

    plot --> PDF["out.pdf"]
    ascii_pp --> STDOUT["Console Table"]
```
Sources: [integration/plots/analyze_spec_results.py:10-113]()

---

### Benchmark Result Data (`integration/plots/`)

The repository includes historical benchmark data used for regression testing and comparison.

*   **Baseline Files**: `baseline.txt` contains raw SPEC performance without RetroWrite [integration/plots/baseline.txt:1-58]().
*   **Instrumentation Results**: Files like `ARMore_call_emulation.txt` and `cloud_symbolized.txt` provide performance data for specific RetroWrite features [integration/plots/ARMore_call_emulation.txt:32-51](), [integration/plots/cloudlab_symbolized.txt:32-58]().
*   **CSV Summaries**: `out.pdf.csv` provides a consolidated view of runtimes across multiple configurations (baseline vs. ARMore vs. Call Emulation) for quick comparison [integration/plots/out.pdf.csv:1-15]().

Sources: [integration/plots/baseline.txt](), [integration/plots/out.pdf.csv](), [integration/plots/ARMore_call_emulation.txt]()

---

# Page: Glossary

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