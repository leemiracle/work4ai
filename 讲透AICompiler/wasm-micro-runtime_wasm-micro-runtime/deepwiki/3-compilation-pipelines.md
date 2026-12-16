<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 3 Compilation Pipelines · fetched 2026-11-17 -->

# Compilation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/compilation/aot_compiler.c](core/iwasm/compilation/aot_compiler.c)
- [core/iwasm/compilation/aot_compiler.h](core/iwasm/compilation/aot_compiler.h)
- [core/iwasm/compilation/aot_emit_aot_file.c](core/iwasm/compilation/aot_emit_aot_file.c)
- [core/iwasm/compilation/aot_emit_control.c](core/iwasm/compilation/aot_emit_control.c)
- [core/iwasm/compilation/aot_emit_function.c](core/iwasm/compilation/aot_emit_function.c)
- [core/iwasm/compilation/aot_emit_memory.c](core/iwasm/compilation/aot_emit_memory.c)
- [core/iwasm/compilation/aot_llvm.c](core/iwasm/compilation/aot_llvm.c)
- [core/iwasm/compilation/aot_llvm.h](core/iwasm/compilation/aot_llvm.h)
- [core/iwasm/compilation/aot_llvm_extra.cpp](core/iwasm/compilation/aot_llvm_extra.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.cpp](core/iwasm/compilation/aot_llvm_extra2.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.h](core/iwasm/compilation/aot_llvm_extra2.h)
- [core/iwasm/compilation/aot_orc_extra.cpp](core/iwasm/compilation/aot_orc_extra.cpp)
- [core/iwasm/compilation/aot_orc_extra.h](core/iwasm/compilation/aot_orc_extra.h)
- [core/iwasm/compilation/aot_orc_extra2.cpp](core/iwasm/compilation/aot_orc_extra2.cpp)
- [core/iwasm/include/aot_export.h](core/iwasm/include/aot_export.h)
- [wamr-compiler/main.c](wamr-compiler/main.c)

</details>



The compilation pipelines subsystem in WAMR provides Ahead-Of-Time (AOT) compilation via `wamrc` and LLVM, as well as runtime Just-In-Time (JIT) compilation capabilities. These pipelines translate WebAssembly bytecode into optimized native machine code for various target architectures. The compilation workflow is coordinated via public header definitions in `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:1-110]() and compiler implementation logic in `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-189]().

Title: WAMR Compilation Architecture and Code Entity Flow
```mermaid
graph TD
    A["WasmFile"] --> B["wamr-compiler/main.c"]
    B --> C["aot_create_comp_context"]
    C --> D["core/iwasm/compilation/aot_compiler.c"]
    D --> E["aot_apply_llvm_new_pass_manager"]
    E --> F["core/iwasm/compilation/aot_emit_aot_file.c"]
    F --> G["AOTFile"]
```
Sources: `wamr-compiler/main.c` [wamr-compiler/main.c:1-148](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-35](), `core/iwasm/compilation/aot_llvm_extra.cpp` [core/iwasm/compilation/aot_llvm_extra.cpp:191-209](), `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:33-110]().

---

## 3.1. wamrc AOT Compiler and LLVM Backend

The `wamrc` compiler tool acts as the primary offline translation utility, parsing command-line flags (such as target architecture, optimization levels, and code models) in `wamr-compiler/main.c` [wamr-compiler/main.c:110-148]() and initializing compiler contexts (`AOTCompContext`). It leverages the LLVM C/C++ APIs via helper integrations like `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:134-179]() to set up target machines, emit LLVM IR modules, apply optimization pass pipelines (`aot_apply_llvm_new_pass_manager`), and serialize compiled object code into WAMR AOT binary files (`.aot`) using `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85]().

For details, see [wamrc AOT Compiler and LLVM Backend](#3.1).

Sources: `wamr-compiler/main.c` [wamr-compiler/main.c:1-148](), `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:1-196](), `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85]().

---

## 3.2. SIMD and Numeric Emission

To support comprehensive WebAssembly instruction sets across diverse hardware, the compilation subsystem lowers Wasm numeric operations, type conversions, floating-point math, comparisons, and 128-bit SIMD vector instructions into corresponding LLVM IR operations. Lowering modules in `core/iwasm/compilation/simd/` handle lane accesses, bitmask extracts, bit shifts, reductions, and saturating arithmetic, falling back to runtime runtime intrinsics (`aot_intrinsic.h`) when direct hardware translation is unavailable or complex.

For details, see [SIMD and Numeric Emission](#3.2).

Title: LLVM IR Generation Flow and Object Emission
```mermaid
graph TD
    A["aot_compile_wasm"] --> B["wasm_type_to_llvm_type"]
    B --> C["AOTFuncContext"]
    C --> D["LLVMCreateTargetMachineWithOpts"]
    D --> E["aot_emit_object_file"]
```
Sources: `core/iwasm/compilation/aot_llvm.c` [core/iwasm/compilation/aot_llvm.c:28-79](), `core/iwasm/compilation/aot_llvm.h` [core/iwasm/compilation/aot_llvm.h:227-250](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:53-92](), `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:134-179]().

Sources: `core/iwasm/compilation/aot_llvm.c` [core/iwasm/compilation/aot_llvm.c:28-79](), `core/iwasm/compilation/aot_llvm.h` [core/iwasm/compilation/aot_llvm.h:1-240](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-35](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:1-110]().

---

## 3.3. Fast JIT Engine

In addition to offline AOT compilation, WAMR features lightweight runtime JIT execution pipelines. The Fast JIT engine uses a dedicated `fast-jit` intermediate representation and frontend emitters to translate Wasm bytecode blocks into native machine instructions (primarily optimized for x86-64 targets) dynamically at runtime. This enables multi-tier execution models where frequently executed functions are promoted from the interpreter to JIT-compiled native code.

For details, see [Fast JIT Engine](#3.3).

Sources: `core/iwasm/compilation/aot_compiler.h` [core/iwasm/compilation/aot_compiler.h:1-260]().

---

## 3.4. Debug Info and DWARF

For developer troubleshooting and source-level debugging of compiled WebAssembly modules, the AOT compilation pipeline extracts DWARF debugging information. Using components like `dwarf_extractor`, the compiler maps native instruction offsets back to original WebAssembly source locations, line numbers, and variable scopes, embedding this metadata into the AOT output for consumption by debuggers and profiling tools.

For details, see [Debug Info and DWARF](#3.4).

Sources: `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:40-44](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:37-39]().

---

