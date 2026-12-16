<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [docs/REWRITE_BASELINE.md](docs/REWRITE_BASELINE.md)
- [docs/SCOPE.md](docs/SCOPE.md)
- [icpped_rust/src/lib.rs](icpped_rust/src/lib.rs)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/semantics/Semantics_Helpers.ipp](lifter/semantics/Semantics_Helpers.ipp)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Mergen lifting engine. It serves as a technical reference for onboarding engineers to understand the mapping between binary analysis theory and the specific implementation in Mergen.

## System Abstractions

### Lifter (Concolic vs. Symbolic)
The **Lifter** is the primary engine responsible for converting x86-64 machine code into LLVM IR. Mergen utilizes a template-based architecture to support different lifting strategies.

*   **lifterConcolic**: The standard lifting implementation used for most deobfuscation tasks. It combines concrete execution state (where known) with symbolic lifting of instructions [lifter/core/LifterClass_Concolic.hpp:1-10]().
*   **lifterSymbolic**: A variant designed for pure symbolic execution and path exploration [lifter/core/LifterClass_Symbolic.hpp:1-10]().
*   **lifterClassBase**: The CRTP (Curiously Recurring Template Pattern) base class that defines the lifting interface and common logic [lifter/core/LifterClass.hpp:226-235]().

### Instruction Semantics
The logic defining how an x86 instruction maps to LLVM IR. These are implemented as "handlers" within the `lifterClass`.
*   **Opcodes Macro System**: Mergen uses a macro-based definition file `x86_64_opcodes.x` to register handlers and link them to the disassembler mnemonics [lifter/core/Semantics.h:1-20]().
*   **Semantic Helpers**: Common operations like flag computation (Carry, Overflow, etc.) are abstracted into helper functions to ensure consistency across different arithmetic instructions [lifter/semantics/Semantics_Helpers.ipp:182-185]().

### Memory Model
Mergen uses a byte-level memory tracking system to handle the complexities of obfuscated code, such as overlapping memory writes or partial reads.
*   **GEPTracker**: A utility that tracks `GetElementPtr` (GEP) instructions and associates them with specific memory offsets to optimize redundant loads and stores [lifter/memory/GEPTracker.h:1-20]().
*   **Memory Policy**: A configuration set that determines whether a specific memory range (e.g., `.text` section vs. `.data` section) should be treated as **CONCRETE** (read-only, fixed values) or **SYMBOLIC** (mutable, tracked via IR) [lifter/memory/MemoryPolicy.hpp:1-15]().

## Domain Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Lifting** | The process of translating low-level binary instructions into a higher-level intermediate representation (LLVM IR). | [lifter/core/Lifter.cpp:1-50]() |
| **PData** | Windows PE Exception Directory (`.pdata`). Mergen uses this to identify function boundaries and configure the **Outline Policy**. | [lifter/core/LifterStages.hpp:108-115]() |
| **LazyValue** | A wrapper class used to defer the computation of LLVM values (like CPU flags) until they are actually consumed by a subsequent instruction, reducing IR bloat. | [lifter/core/LifterClass.hpp:192-210]() |
| **Speculative Inlining** | A mechanism where the lifter attempts to inline function calls even when the target is not explicitly known, based on heuristics or path solving. | [lifter/core/LifterClass.hpp:7-10]() |
| **Oracle Vector** | A JSON-based test fixture containing instruction bytes, initial register state, and the expected resulting state (including flags) used for semantic validation. | [docs/REWRITE_BASELINE.md:26-30]() |

## Technical Concepts Mapping

The following diagram bridges the gap between high-level deobfuscation concepts and the specific classes/files in the Mergen codebase.

### Data Flow: Binary to IR
"This diagram shows how a raw byte stream from a PE file is transformed into an optimized LLVM Module."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Binary File (PE)"]
        B["Instruction Stream"]
        C["Semantic Logic"]
        D["Optimized IR"]
    end

    subgraph "Code Entity Space"
        A1["FileReader.hpp"]
        A2["RuntimeImageContext.hpp"]
        B1["CommonDisassembler.hpp"]
        B2["MergenDisassembledInstruction"]
        C1["lifterClassBase"]
        C2["Semantics.ipp"]
        D1["MergenPB.hpp"]
        D2["CustomPasses.hpp"]
    end

    A -- "Parsed by" --> A1
    A1 -- "Contextualized by" --> A2
    A2 -- "Feeds" --> B1
    B1 -- "Produces" --> B2
    B2 -- "Lifted by" --> C1
    C1 -- "Uses" --> C2
    C2 -- "Emits to" --> D1
    D1 -- "Refined by" --> D2
    D2 -- "Result" --> D
```
**Sources:** [lifter/core/LifterStages.hpp:14-17](), [lifter/core/LifterClass.hpp:226-235](), [lifter/disasm/CommonDisassembler.hpp:1-20](), [lifter/core/MergenPB.hpp:1-10]().

### Control Flow Resolution
"This diagram illustrates how Mergen resolves branches and handles unvisited blocks during the lifting process."

```mermaid
graph TD
    subgraph "Control Flow Concepts"
        Start["Entry Point"]
        Work["Worklist"]
        Solver["Path Solver"]
        Block["Basic Block"]
    end

    subgraph "Code Entities"
        E1["LifterApplication::run"]
        E2["lifter->unvisitedBlocks"]
        E3["PathSolver::solvePath"]
        E4["BBInfo"]
        E5["lifter->bb"]
    end

    Start --> E1
    E1 -- "Maintains" --> E2
    E2 -- "Pops" --> E4
    E4 -- "Initializes" --> E5
    E5 -- "Analyzed by" --> E3
    E3 -- "Discovers new" --> E4
    E4 -- "Pushed to" --> E2
```
**Sources:** [lifter/core/LifterClass.hpp:155-162](), [lifter/core/LifterStages.hpp:149-151](), [lifter/analysis/PathSolver.h:1-20](), [lifter/core/LifterApplication.hpp:1-30]().

## Abbreviations

*   **ABI**: Application Binary Interface. Handled by `AbiCallContract.hpp` [lifter/core/AbiCallContract.hpp:1-10]().
*   **CRTP**: Curiously Recurring Template Pattern. Used in `lifterClassBase` [lifter/core/LifterClass.hpp:226]().
*   **GPR**: General Purpose Register. Canonical ordering defined in `Semantics_Helpers.ipp` [lifter/semantics/Semantics_Helpers.ipp:7-12]().
*   **GEP**: GetElementPtr (LLVM Instruction). Tracked by `GEPTracker` [lifter/memory/GEPTracker.h:1-5]().
*   **IAT**: Import Address Table. Parsed during lifter initialization to map calls to named functions [lifter/core/LifterStages.hpp:59-65]().
*   **RVA**: Relative Virtual Address. Converted to file offsets via `linux-pe` [lifter/core/LifterStages.hpp:38-40]().
*   **VMP**: VMProtect. A target protector for which Mergen has specific lifting logic [docs/SCOPE.md:31-39]().

**Sources:** [lifter/core/LifterClass.hpp:226-235](), [lifter/core/LifterStages.hpp:1-152](), [lifter/semantics/Semantics_Helpers.ipp:1-15](), [docs/SCOPE.md:1-44]().