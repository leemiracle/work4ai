<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 5 Vendored Dependencies and Shared Utilities · fetched 2026-11-16 -->

# Vendored Dependencies and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/art/runtime/mirror/art_method-inl.h](android/art/runtime/mirror/art_method-inl.h)
- [android/art/runtime/mirror/art_method.h](android/art/runtime/mirror/art_method.h)
- [common/globals.h](common/globals.h)
- [common/libffi/src/arm/ffi.c](common/libffi/src/arm/ffi.c)
- [common/libffi/src/arm/ffitarget.h](common/libffi/src/arm/ffitarget.h)
- [common/libffi/src/arm/sysv.S](common/libffi/src/arm/sysv.S)

</details>



ProbeDroid relies on several vendored third-party subtrees and a robust common helper layer to bridge the gap between user-space native injection and private Android Runtime (ART) internals. These components provide platform-independent type definitions, foreign function interface capabilities for arbitrary method re-invocations, and structural layouts of ART runtime objects essential for method interception.

## Overview of Dependencies and Shared Utilities

The dependency architecture is partitioned into three principal segments:
1. **AOSP ART Runtime Headers (`android/art/runtime/`)**: Provides structural headers for `ArtMethod` and mirror objects, allowing the native engine to manipulate quick code entrypoints and resolve private runtime states.
2. **libffi Integration (`common/libffi/`)**: Delivers foreign function interface primitives (`ffi_call`, `ffi_prep_cif`) to marshal arguments and re-invoke original instrumented methods across ARM and x86 architectures.
3. **Common Utilities (`common/`)**: Establishes global configuration constants (`[common/globals.h:1-64]()`), IPC symbols, logging macros, and RAII wrappers used across launcher and engine modules.

```mermaid
graph TD
    ProbeCore["ProbeDroid Native Engine"] --> ArtHeaders["AOSP ART Headers\nandroid/art/runtime/mirror/art_method.h"]
    ProbeCore --> Libffi["libffi Subtree\ncommon/libffi/src/ffi.c"]
    ProbeCore --> CommonUtils["Common Utilities\ncommon/globals.h"]

    ArtHeaders --> ArtMethodCode["ArtMethod::GetEntryPointFromQuickCompiledCode\n[android/art/runtime/mirror/art_method-inl.h:27-30]()"]
    Libffi --> FfiCallCode["ffi_call\n[common/libffi/src/arm/ffi.c:154-192]()"]
    CommonUtils --> GlobalsCode["Globals & IPC Keys\n[common/globals.h:50-54]()"]
```
Sources: `common/globals.h:1-64()`, `common/libffi/src/arm/ffi.c:1-241()`, `android/art/runtime/mirror/art_method.h:1-89()`

---

## 5.1. AOSP ART Runtime Headers

To interact with Android 5.0's internal ART structures without relying on unstable platform symbols, ProbeDroid vendors specific ART runtime headers under `android/art/runtime/`. These headers define memory layouts for `ArtMethod`, mirror objects (`Object`, `String`, `Array`), indirect reference tables (`IndirectReferenceTable`), and JNI extension structures (`JNIEnvExt`).

For full details on private ART state manipulation, quick code entrypoint rewriting, and memory layout definitions, see [AOSP ART Runtime Headers](#5.1).

Sources: `android/art/runtime/mirror/art_method.h:1-89()`, `android/art/runtime/mirror/art_method-inl.h:1-39()`

---

## 5.2. libffi Integration

Because intercepted Java methods can feature arbitrary parameter counts and signatures, the native engine utilizes a vendored copy of `libffi` located in `common/libffi/`. This subtree supplies architecture-specific assembly routines (`[common/libffi/src/arm/sysv.S:1-270]()`) and C support layers (`[common/libffi/src/arm/ffi.c:1-241]()`) to construct call interface descriptions (`ffi_cif`) and execute foreign function calls (`ffi_call`).

```mermaid
graph TD
    MarshallingYard["MarshallingYard::Launch"] --> PrepCif["ffi_prep_cif"]
    PrepCif --> MachDep["ffi_prep_cif_machdep\n[common/libffi/src/arm/ffi.c:111-149]()"]
    MachDep --> FfiCall["ffi_call\n[common/libffi/src/arm/ffi.c:154-192]()"]
    FfiCall --> SysvCall["ffi_call_SYSV\n[common/libffi/src/arm/sysv.S:145-223]()"]
    SysvCall --> OriginMethod["Original ART Method Execution"]
```
Sources: `common/libffi/src/arm/ffi.c:1-241()`, `common/libffi/src/arm/sysv.S:1-270()`

For details on directory layouts (`include/`, `linux-arm/`, `linux-x86/`, `src/`), per-architecture configurations, and invocation mechanics, see [libffi Integration](#5.2).

Sources: `common/libffi/src/arm/ffi.c:1-241()`, `common/libffi/src/arm/sysv.S:1-270()`

---

## 5.3. Common Utilities

The `common/` directory provides shared constants, status codes, IPC keys (`[common/globals.h:50-54]()`), and helper wrappers used across both the process launcher and the native instrumentation engine. Key elements include global page and buffer configurations (`[common/globals.h:31-48]()`), procedure success/failure enumerations (`[common/globals.h:59-63]()`), logging macros, string formatting utilities, and RAII dynamic library loaders (`scoped_dl`).

For details on global definitions, logging and exception macros (`SYSERR`, `FINAL`), UTF conversion helpers, and RAII wrappers, see [Common Utilities](#5.3).

Sources: `common/globals.h:1-64()`

---

