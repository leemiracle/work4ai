<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ghidra_scripts/aotopsy_apply.py](ghidra_scripts/aotopsy_apply.py)
- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)

</details>


This page provides definitions for codebase-specific terms used within AOTopsy, explaining their meaning, implementation details, and relevance to the project.

## AOT Snapshot
An AOT (Ahead-Of-Time) snapshot in Dart/Flutter refers to the pre-compiled binary output of a Dart application. Instead of compiling Dart code at runtime (JIT), AOT compilation translates Dart source code into native machine code during the build process. AOTopsy specifically analyzes the `libapp.so` file, which is the AOT snapshot containing the compiled Dart code within a Flutter release APK. This snapshot includes not only machine code but also metadata about Dart objects, classes, and functions.

Sources:
* [README.md:7-7]()
* [README.md:125-126]()

## Cluster Alloc/Fill
The process of parsing the Dart AOT snapshot involves two main phases: "alloc" and "fill".
*   **Cluster Alloc (Object Census)**: This initial phase involves identifying and allocating space for all objects within the snapshot. It's an "object census" where the size and type of each object are determined, but their actual field values are not yet populated. This phase is crucial for understanding the layout and extent of the object graph.
*   **Cluster Fill (Field Values, Names, Strings)**: After allocation, the "fill" phase populates the allocated objects with their actual data. This includes setting field values, recovering names for functions and classes, and extracting string literals. This two-phase approach allows for handling complex object interdependencies where an object's size might depend on other objects that are not yet fully parsed.

Sources:
* [README.md:68-70]()
* [README.md:87-87]()

## CID Table
The CID (Class ID) table is a crucial component within the Dart AOT snapshot that maps integer identifiers to Dart classes. Each Dart class has a unique Class ID, which is used internally by the Dart VM and the compiled code to refer to class types. AOTopsy uses the CID table to resolve class types during analysis, enabling accurate type inference and reconstruction of class structures.

Sources:
* [README.md:60-60]()

## Object Pool
The object pool is a region within the Dart AOT snapshot that stores various Dart objects, including constants, literals (like strings and numbers), and references to other objects. Compiled Dart code often accesses these objects via indices into the object pool. AOTopsy's disassembler and decompiler must correctly resolve these pool indices to understand the operands of instructions and reconstruct meaningful pseudocode.

Sources:
* [internal/decompiler/lift.go:35-37]()
* [internal/decompiler/lift.go:71-72]()
* [CHANGELOG.md:65-66]()

## THR/PP/HEAP_BASE Registers
These are special-purpose registers used by the Dart VM's generated AOT code, particularly on ARM64.
*   **THR (Thread Register)**: Typically `x28` on ARM64. This register holds a pointer to the current `Thread` object, which contains VM-internal state, including the stack pointer, object allocation information, and references to important VM objects. Accessing fields relative to `THR` is common for VM operations.
*   **PP (Object Pool Pointer)**: Typically `x27` on ARM64. This register holds a pointer to the object pool. Instructions often load values from the object pool using an offset from `PP`.
*   **HEAP_BASE**: This register (often `x26` on ARM64) points to the base address of the Dart heap. It's used in conjunction with compressed pointers to calculate the full 64-bit address of an object from its 32-bit compressed representation.

AOTopsy models these registers to correctly interpret memory accesses and data flow within the compiled code.

Sources:
* [internal/decompiler/lift.go:67-68]()
* [ghidra_scripts/aotopsy_apply.py:85-85]()

## `__dartcall`
`__dartcall` is a calling convention used by AOTopsy in its Ghidra integration. It's a custom calling convention defined to accurately model how Dart functions pass arguments and return values in the compiled AOT snapshot. Ghidra's default calling conventions might not perfectly match Dart's, so `__dartcall` helps Ghidra's decompiler produce more accurate pseudocode and function signatures. This involves specifying which registers are used for arguments, return values, and which are preserved across calls.

Sources:
* [ghidra_scripts/aotopsy_apply.py:104-106]()

## LiftState
`LiftState` is a core data structure in AOTopsy's decompiler, specifically within `internal/decompiler/lift.go`. It represents the symbolic execution state of a function during the lifting process (translation from machine code to an intermediate representation). It tracks:
*   `Regs`: A map from register names to their current symbolic expression as a string.
*   `Locals`: A map from frame-relative byte offsets to local variable names.
*   `RegClass`: A map from register names to the Dart Class ID of the object they currently hold, used for type inference.
*   `Spills`: A list of temporary variable declarations (`var _tN = <expr>;`) generated when an expression becomes too long to be directly forwarded.

Crucially, `LiftState` is described as a "string-rewriting system, not an AST-based one," meaning it manipulates pseudocode expression fragments as strings rather than a structured Abstract Syntax Tree. This design choice impacts how expressions are built and optimized.

Sources:
* [internal/decompiler/lift.go:11-48]()
* [internal/decompiler/lift.go:80-92]()

## RegClass
`RegClass` is a field within the `LiftState` struct in `internal/decompiler/lift.go`. It's a map that associates a register name with the Dart Class ID (`int`) of the object it currently holds. This information is vital for type inference during decompilation. AOTopsy maintains `RegClass` conservatively:
*   It's cleared before any instruction that writes to a register.
*   It's only re-established by explicit typing events, such as an allocation call or a move from another typed register.
This conservative approach prevents the fabrication of incorrect field names, adhering to AOTopsy's "no guessing" principle.

Sources:
* [internal/decompiler/lift.go:28-34]()
* [internal/decompiler/lift.go:75-76]()
* [internal/decompiler/lift.go:100-102]()

## SLEB128
SLEB128 (Signed Little-Endian Base 128) is a variable-length encoding scheme for signed integers. It's used in the Dart AOT snapshot, particularly for encoding `PcDescriptors` data. Each byte in an SLEB128 sequence uses 7 bits for data and 1 bit to indicate if more bytes follow. The final byte's 6th bit determines the sign, which must be sign-extended. AOTopsy implements `readSLEB128` in `internal/cluster/pcdescriptors.go` to decode these values.

Sources:
* [internal/cluster/pcdescriptors.go:81-115]()
* [internal/cluster/pcdescriptors.go:138-139]()

## PcDescriptors
`PcDescriptors` are metadata associated with compiled Dart code, providing information about specific program counter (PC) offsets within a function. They are crucial for understanding the runtime behavior of the code, especially for exception handling and deoptimization. Each `PcDescriptorEntry` includes:
*   `PCOffset`: The offset from the code's payload start.
*   `Kind`: The type of descriptor (e.g., `PcDeopt`, `PcIcCall`, `PcRuntimeCall`).
*   `TryIndex`: An index into the `ExceptionHandlerInfo.Handlers` table, indicating if the PC is within a `try` block.
*   `YieldIndex`: Related to asynchronous operations.

AOTopsy decodes `PcDescriptors` from the snapshot to recover `try` regions and other important code annotations. The encoding uses SLEB128 for delta-encoded PC offsets and packed metadata.

Sources:
* [internal/cluster/pcdescriptors.go:11-73]()
* [internal/cluster/pcdescriptors.go:133-173]()

## TryRegion
A `TryRegion` refers to a block of code protected by a `try-catch` statement in Dart. In the compiled AOT snapshot, the boundaries of these regions are not explicitly stored in a simple table. Instead, `PcDescriptors` are the primary mechanism for identifying which `try` block is active at a given PC offset. A `PcDescriptorEntry` contains a `TryIndex` that points to an entry in the `ExceptionHandlerInfo.Handlers` table. AOTopsy uses this information to reconstruct the `try-catch` structure during decompilation.

Sources:
* [internal/cluster/pcdescriptors.go:13-16]()
* [internal/cluster/pcdescriptors.go:70-70]()

## CompressedStackMaps
`CompressedStackMaps` are data structures within the Dart AOT snapshot that describe the layout of the stack at specific program counter (PC) locations. They indicate which stack slots hold live Dart objects (pointers) and which hold primitive values. This information is essential for garbage collection and debugging. AOTopsy decodes these maps to understand stack usage and object references, which can inform type inference and variable recovery.

Sources:
* No direct citation for `CompressedStackMaps` definition, but `PcDescriptors` are related to stack information.

## SSA Phi Induction Local
In Static Single Assignment (SSA) form, a "phi function" (`φ`) is used at control flow merge points (e.g., after an `if-else` statement or at the beginning of a loop) to combine values from different incoming paths into a single variable. An "induction local" refers to a variable whose value changes predictably within a loop, often incrementing or decrementing.

A "SSA phi induction local" would be a variable whose loop-variant behavior is captured by a phi function in SSA form. AOTopsy's decompiler uses SSA for its intermediate representation, and correctly identifying and handling phi functions, especially for induction variables, is critical for accurate loop structuring and variable recovery. The `CHANGELOG.md` mentions issues with "invented loops" and the use of dominator analysis to correctly identify back edges, which is directly related to phi function placement and loop induction.

Sources:
* [CHANGELOG.md:98-102]()

## Type Lattice
A "type lattice" is a mathematical structure used in static analysis, particularly type inference. It defines a partial order of types, where `Bottom` represents the most specific type (e.g., `null`) and `Top` represents the most general type (e.g., `dynamic` or `Object`). During type inference, AOTopsy propagates types through the control flow graph. When multiple paths merge, the type at the merge point is the "least upper bound" (LUB) of the incoming types in the lattice. For example, if one path produces an `int` and another a `double`, their LUB might be `num`. If types are incompatible, the LUB might be `dynamic` (or `Top`). This allows AOTopsy to track types even when precise information is unavailable, adhering to its "no guessing" principle by defaulting to `Top` for unknown types.

Sources:
* [README.md:76-76]()
* [CHANGELOG.md:77-79]()

## Write-Barrier Elision
Write barriers are mechanisms used in garbage-collected languages like Dart to track modifications to objects, particularly when a "young" object (in a generational garbage collector) is stored into an "old" object. This tracking is necessary to ensure that the garbage collector correctly identifies all live objects. "Write-barrier elision" is an optimization where the compiler determines that a write barrier is not necessary for a particular memory write, thus avoiding the overhead of the barrier. This can happen if the compiler knows that the target object is also young, or if the stored object is a primitive. AOTopsy's analysis might implicitly observe the effects of write-barrier elision by seeing direct memory writes without associated barrier calls.

Sources:
* No direct citation for `write-barrier elision` in the provided text.

## Hard AOT Floors
"Hard AOT floors" refer to fundamental limitations or challenges in analyzing Dart AOT snapshots that are difficult or impossible to overcome with static analysis alone. These are areas where the information required for perfect reconstruction is simply not present in the compiled binary, or where the complexity of reconstruction is prohibitively high. Examples might include:
*   Loss of certain high-level semantic information during compilation.
*   Aggressive optimizations that obscure original source constructs.
*   Dynamic features of Dart that are hard to resolve statically.

AOTopsy acknowledges these floors by adhering to an "honesty" principle, meaning it will not guess or fabricate information it cannot confidently recover.

Sources:
* [README.md:34-35]()

## Signal
In AOTopsy, a "signal" refers to a behavioral classification or pattern detected within the analyzed Dart code. These signals are identified by keyword matching or other heuristic analysis to highlight potentially interesting or sensitive functionalities. Examples include:
*   `Crypto`: Functions related to cryptographic operations.
*   `Network`: Functions involved in network communication.
*   `Gambling`, `SIM`, `Location`, `WebView`, `Blockchain`: Other categories of interest.

AOTopsy's `internal/signal` package is responsible for this classification, which helps in quickly identifying areas of concern or specific functionalities within a large codebase.

Sources:
* [README.md:19-19]()
* [README.md:77-77]()
* [ghidra_scripts/aotopsy_apply.py:8-8]()

## Evidence
"Evidence" in the context of AOTopsy's signal classification refers to the specific pieces of information (e.g., string literals, function calls, API usage) that contribute to a behavioral signal. When AOTopsy identifies a signal (e.g., "Crypto"), the "evidence" would be the particular string constant or function name that triggered that classification. This allows for traceability and verification of the detected signals.

Sources:
* No direct citation for `evidence` definition, but it's implied by the "signal classification" context.

## Golden Gate
A "golden gate" refers to a quality assurance mechanism where the output of AOTopsy is compared against a "golden record" or "ground truth." This is a known, correct output for a specific input. If the current output deviates from the golden record beyond a defined threshold, the "gate" fails, indicating a regression or an issue. AOTopsy uses golden gates in its test suite, for example, to ensure name recovery accuracy and decompiler syntax validity.

Sources:
* [README.md:32-32]()
* [README.md:38-38]()

## Symtab Differential
The "symtab differential" is a benchmark used by AOTopsy to measure the accuracy of its name recovery. It compares the function names recovered by AOTopsy against the `.symtab` (symbol table) section of the original ELF binary, which serves as the external ground truth. The "differential" refers to the difference or discrepancy between AOTopsy's recovered names and the ground truth. A low differential indicates high accuracy. This benchmark is run locally due to the non-redistributable nature of the ground-truth builds.

Sources:
* [README.md:32-32]()
* [README.md:36-37]()

## `flutter_meta.json`
`flutter_meta.json` is a JSON file generated by AOTopsy that contains comprehensive metadata about the analyzed Flutter application's AOT snapshot. This file serves as a structured output for various downstream tools and integrations. It includes information such as:
*   Function addresses and names.
*   Class structures (field names, offsets).
*   Call graph edges.
*   String references.
*   Behavioral signals.

This file is particularly important for integrations with tools like Ghidra and IDA Pro, where it's consumed by scripts to apply the recovered information to the disassembler's database.

Sources:
* [ghidra_scripts/aotopsy_apply.py:4-4]()
* [ghidra_scripts/aotopsy_apply.py:48-53]()
* [ghidra_scripts/aotopsy_apply.py:74-77]()

## SARIF
SARIF (Static Analysis Results Interchange Format) is a standardized JSON-based format for exchanging results from static analysis tools. AOTopsy supports exporting its analysis results in SARIF format, making it compatible with various security tools, IDEs, and CI/CD pipelines that consume SARIF reports. This allows for integration into broader security and quality assurance workflows.

Sources:
* No direct citation for `SARIF` definition, but it's mentioned as an export format.

## Spills
In the context of AOTopsy's decompiler, "spills" refer to temporary variables generated during the lifting process (`LiftState`). When a symbolic expression for a register or stack slot becomes too long or complex to be directly substituted, AOTopsy "spills" it into a new, named temporary variable (e.g., `_t1`, `_t2`). These temporary variables are then declared in the emitted pseudocode. This mechanism helps manage expression complexity and ensures that the generated pseudocode remains readable. The `LiftState` struct contains a `Spills` field to hold these declarations.

Sources:
* [internal/decompiler/lift.go:39-47]()
* [internal/decompiler/lift.go:55-63]()

## Sentinels
A "sentinel" is a special value used to mark the end of a data structure or to indicate a specific condition. In AOTopsy's context, sentinels are used in various data structures parsed from the Dart snapshot. For example, `InvalidTryIndex` and `InvalidYieldIndex` are sentinels in `PcDescriptors` that indicate a PC offset is not within a `try` block or does not have an associated yield point, respectively. These values are often encoded specially (e.g., biased by +1) to optimize their representation in the binary.

Sources:
* [internal/cluster/pcdescriptors.go:60-65]()
* [internal/cluster/pcdescriptors.go:128-129]()

## Diagram: AOTopsy's Ghidra Integration Workflow
```mermaid
graph TD
    A[aotopsy meta] --> B{flutter_meta.json};
    B --> C[analyzeHeadless];
    C -- "-preScript aotopsy_prescript.py" --> D[Ghidra Pre-Script];
    D -- "Sets up DartThread struct, __dartcall" --> E[Ghidra Auto-Analysis];
    E -- "-postScript aotopsy_apply.py" --> F[Ghidra Post-Script];
    F -- "Reads flutter_meta.json" --> G[Apply Function Names];
    F --> H[Apply Class Structures];
    F --> I[Apply EOL Comments];
    F --> J[Export Decompiled Code];
    G --> K[Ghidra Project];
    H --> K;
    I --> K;
    J --> L[Decompiled .c files];
```
Sources:
* [ghidra_scripts/aotopsy_apply.py:10-15]()
* [ghidra_scripts/aotopsy_apply.py:80-89]()
* [ghidra_scripts/aotopsy_apply.py:116-136]()
* [ghidra_scripts/aotopsy_apply.py:138-181]()

## Diagram: LiftState and its Components
```mermaid
classDiagram
    class LiftState {
        +map~string, string~ Regs
        +map~int64, string~ Locals
        +map~string, int~ RegClass
        +string[2] LastCmp
        +bool HasCmp
        +PoolLookup Pool
        +[]string Spills
        +*int spillSeq
        +AttachSpillSink(*int)
        +TakeSpills() []string
        +Clone() *LiftState
        +MergeJoin(*LiftState, *LiftState) *LiftState
    }
    class PoolLookup {
        <<interface>>
    }

    LiftState --> Regs : "register name -> expr string"
    LiftState --> Locals : "frame-offset -> local var name"
    LiftState --> RegClass : "register name -> Dart Class ID"
    LiftState --> Pool : "resolves object-pool index"
    LiftState --> Spills : "temporary declarations"
    LiftState --> spillSeq : "sequence for temporaries"
```
Sources:
* [internal/decompiler/lift.go:11-48]()
* [internal/decompiler/lift.go:55-63]()
* [internal/decompiler/lift.go:75-77]()
* [internal/decompiler/lift.go:80-92]()
* [internal/decompiler/lift.go:126-133]()