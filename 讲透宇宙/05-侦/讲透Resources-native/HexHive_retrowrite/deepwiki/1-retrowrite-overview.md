<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 1 RetroWrite Overview · fetched 2026-11-16 -->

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

