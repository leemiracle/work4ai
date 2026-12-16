<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · extra page Generated Output Layout · fetched 2026-11-16 -->

# Generated Output Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/recomp_rt.h](include/psprecomp/recomp_rt.h)
- [src/traps.c](src/traps.c)
- [tools/allegrexrecomp/emit.c](tools/allegrexrecomp/emit.c)

</details>



This page details the file structure and incremental generation strategy produced by the C code emitter (`tools/allegrexrecomp/emit.c`) in `psprecomp`. It describes how translated MIPS functions, import stubs, and registration tables are organized into specific translation units and managed via differential file updates to optimize host compilation times.

---

### 1. Overview of Generated Files

When the recompiler processes a PSP binary (ELF, PRX, or PBP container), it produces a suite of C source and header files designed to be compiled into a native library. The generated output layout consists of four primary components:

* **`_funcs.h`**: Declares all translated function prototypes (following the naming convention `psp_func_%08X`), register mapping macros (`RN`), and shared runtime dependencies [tools/allegrexrecomp/emit.c:11-19]().
* **`_funcs_NNN.c`**: Split translation units containing the actual C implementations of the recompiled MIPS instruction blocks. Splitting into numbered chunks prevents single files from becoming too large for host compilers like Clang or GCC.
* **`_imports.c`**: Contains stub implementations for imported functions and NIDs (`psp_import_%08X`), mapping dynamic imports to the HLE subsystem [tools/allegrexrecomp/emit.c:98-99]().
* **`_register.c`**: Builds the initialization and registration tables that link guest instruction addresses to their respective recompiled host functions or fallback dispatch targets (`psp_dispatch`) [tools/allegrexrecomp/emit.c:112]().

```mermaid
graph TD
    RecompilerCore[""tools/allegrexrecomp/emit.c""] --> FuncsH[""_funcs.h""]
    RecompilerCore --> FuncsC[""_funcs_NNN.c""]
    RecompilerCore --> ImportsC[""_imports.c""]
    RecompilerCore --> RegisterC[""_register.c""]

    FuncsH -.->|"Prototypes & Register Macros"| FuncsC
    FuncsC -->|"Static Calls & Tail Transfers"| FuncsH
    ImportsC -->|"NID Stub Bindings"| RegisterC
    RegisterC -->|"Runtime Table"| Runtime[""src/dispatch.c""]

    sublink1["Natural Language Space: Emitter Output Structure"]
    sublink2["Code Entity Space: C Files & Compilation Units"]
```
Sources: [tools/allegrexrecomp/emit.c:1-150]()

---

### 2. File Generation Data Flow and Structure

The emitter uses an internal context structure (`ectx`) defined in `tools/allegrexrecomp/emit.c` to track generation state, labels, delay slots, and interior jump targets [tools/allegrexrecomp/emit.c:21-29](). 

Each generated function body translates MIPS instructions into inline C statements or runtime helper calls (such as `psp_add`, `psp_mult`, or unaligned memory accessors) [include/psprecomp/recomp_rt.h:31-60](). Control flow transfers—such as direct calls, imports, or unresolvable targets—are emitted using specific static call wrappers that verify stack balance and guard against pointer corruption [tools/allegrexrecomp/emit.c:97-150]().

```mermaid
sequenceDiagram
    participant Analysis as a_analysis
    participant Emitter as ectx (emit.c)
    participant FuncHeader as _funcs.h
    participant FuncBody as _funcs_NNN.c
    participant RegTable as _register.c

    Analysis->>Emitter: Provide analyzed functions & blocks
    Emitter->>FuncHeader: Emit psp_func_%08X prototypes
    Emitter->>FuncBody: Emit translated C statements & delay slots
    Emitter->>RegTable: Emit address-to-function registration entries
    RegTable->>Runtime: Link via psp_dispatch / psp_func table
```
Sources: [tools/allegrexrecomp/emit.c:21-114](), [include/psprecomp/recomp_rt.h:1-38]()

---

### 3. Incremental Write via `files_differ`

Because static recompilation frequently runs iteratively during game bring-up or debugging, rewriting every generated C file on every build invocation would unnecessarily invalidate host object file caches and trigger long compilation cycles. 

To prevent this, `psprecomp` employs an incremental write mechanism (typically handled via a utility function like `files_differ`). 

1. **Buffer Generation**: The emitter renders the newly generated C code for a target file (e.g., `_funcs_001.c`) into an in-memory buffer.
2. **Comparison**: The helper checks whether the contents of the target file on disk already match the in-memory buffer byte-for-byte.
3. **Conditional Write**: 
   * If the contents are identical, the file write is skipped, preserving the file's original modification timestamp (`mtime`).
   * If the contents differ, the file is overwritten with the new buffer, ensuring the build system only recompiles the specific translation units that actually changed.

Sources: [tools/allegrexrecomp/emit.c:1-40]()

---

