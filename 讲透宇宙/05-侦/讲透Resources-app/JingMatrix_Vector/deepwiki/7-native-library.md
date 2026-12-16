<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 7 Native Library · fetched 2026-11-16 -->

# Native Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [native/CMakeLists.txt](native/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)

</details>



This page covers the structure, modules, and build configuration of the native C++ static library (`libnative.a`) located in the `native/` directory. It is the low-level core engine that a Zygisk consumer links against to gain hooking and injection capabilities.

For the high-level multi-layer architecture and how this library fits into the overall framework, see [Architecture](#2). For details on the external C++ libraries this library depends on, see [Native Dependencies](#10.1). For build system specifics, see [CMake Build](#11.2).

---

## Role and Design Philosophy

`libnative.a` is a **static library** — it is not a standalone executable or loadable `.so`. It is compiled once and linked into a consumer's shared object (e.g., a Zygisk module `.so`) at build time, with no runtime dependency on a separate file being present on the device.

The library's design follows **Inversion of Control**: the library defines the injection lifecycle and provides the tools, but the consumer decides *when* and *where* injection occurs. This is enforced through the `core::Context` abstract base class (`[native/include/core/context.h:34-76]()`), which the consumer must implement. 

Sources: [native/CMakeLists.txt:10-10](), [native/include/core/context.h:34-76]()

---

## Module Structure

The library is organized into modules under `native/src/`, each with a distinct responsibility:

- **Core Module**: Managed via `core::Context` (`[native/include/core/context.h:34-76]()`), `ConfigBridge`, and native API hooks. Handles framework initialization, memory mapping via `PreloadedDex`, and `DexPathList` privilege elevation (`[native/src/core/context.cpp:36-105]()`).
- **JNI Bridges**: Exposes native performance and ART hooking primitives to Java through `HookBridge`, `ResourcesHook`, and JNI registration macros (`[native/include/jni/jni_bridge.h:93-122]()`).
- **ELF Symbol Resolution**: Implements `ElfImage` for parsing ELF headers, symbol tables, and `.gnu_debugdata` sections using `xz-embedded`.
- **Common & Framework**: Provides type-safe formatted logging macros (`common/logging.h`), config constants, and Android internal structure definitions (`framework/android_types.h`).

```mermaid
graph TD
    Consumer["ZygiskModule\n(implements Context)"]

    subgraph libnative["libnative.a"]
        subgraph core_mod["core/"]
            Context["Context\n(abstract base class)"]
            ConfigBridge["ConfigBridge\n(singleton config cache)"]
            NativeAPI["native_api\n(hooks do_dlopen)"]
        end

        subgraph jni_mod["jni/"]
            HookBridge["HookBridge\n(ART method hooking)"]
            ResourcesHook["ResourcesHook\n(binary XML intercept)"]
        end

        subgraph elf_mod["elf/"]
            ElfImage["ElfImage\n(in-memory ELF parser)"]
        end

        subgraph support["common/ + framework/"]
            Common["Logging & config constants"]
            Framework["Android internal structures"]
        end
    end

    Consumer -->|"implements"| Context
    Context -->|"drives lifecycle of"| jni_mod
    jni_mod -->|"resolves symbols via"| ElfImage
    NativeAPI -->|"registers via"| jni_mod
    jni_mod -->|"uses"| Common
    ResourcesHook -->|"uses struct defs from"| Framework
```

Sources: [native/CMakeLists.txt:9-10](), [native/include/core/context.h:34-76](), [native/src/core/context.cpp:36-105]()

---

## Build Configuration and Dependencies

The library is defined in `[native/CMakeLists.txt:1-49]()` and uses **C++23** as the language standard.

### Include Directories and Flags
- **`PUBLIC` include path**: `native/include/` is propagated to all targets linking against `libnative.a` (`[native/CMakeLists.txt:25-25]()`).
- **`PRIVATE` include paths**: `native/src/` and `external/xz-embedded/linux/include` (`[native/CMakeLists.txt:29-29]`).
- **Compiler Warnings**: Enables `-Wpedantic` while suppressing specific C++/GNU extension warnings (`[native/CMakeLists.txt:12-20]()`).

### Link Dependencies
- **Public Dependencies**: `dobby_static`, `lsplant_static`, `xz_static`, `log`, and `fmt-header-only` are propagated to consumers (`[native/CMakeLists.txt:39-45]()`).
- **Private Dependencies**: `dex_builder_static` is used strictly internally (`[native/CMakeLists.txt:47-49]()`).

```mermaid
graph LR
    ZygiskSO["zygisk_module.so\n(consumer)"]

    subgraph libnative_a["libnative.a"]
        NativeLib["native\n(static library)"]
    end

    subgraph public_deps["PUBLIC dependencies"]
        dobby["dobby_static"]
        lsplant["lsplant_static"]
        xz["xz_static"]
        log["log"]
        fmt["fmt-header-only"]
    end

    ZygiskSO -->|"links"| NativeLib
    NativeLib -->|"PUBLIC"| dobby
    NativeLib -->|"PUBLIC"| lsplant
    NativeLib -->|"PUBLIC"| xz
    NativeLib -->|"PUBLIC"| log
    NativeLib -->|"PUBLIC"| fmt
```

Sources: [native/CMakeLists.txt:1-49]()

---

## Subsystem Child Pages

Detailed technical specifications for each subsystem are covered in the following child pages:

- [Core Module](#7.1) — `core::Context` abstract class and lifecycle methods (`LoadDex`, `SetupEntryClass`), `PreloadedDex` RAII wrapper, `DexPathList` traversal and `MakeDexFileTrusted`, `ConfigBridge` obfuscation map, and `native_api` `do_dlopen` hooking.
- [JNI Bridges](#7.2) — `native/src/jni`: `HookBridge` (thread-safe ART method hook map, backups, exception handling), `ResourcesHook` (binary XML rewriting via `libandroidfw` internals), and the `VECTOR_NATIVE_METHOD` registration macros in `jni_bridge.h` (`[native/include/jni/jni_bridge.h:93-122]()`).
- [ELF Symbol Resolution and Common Utilities](#7.3) — `elf/ElfImage` symbol resolution (GNU hash, ELF hash, linear scan, `.gnu_debugdata` via `xz-embedded`), plus `common/logging.h` `fmt`-based macros, config constants, and `framework/android_types.h`.

Sources: [native/include/core/context.h:34-145](), [native/include/jni/jni_bridge.h:1-124]()

---

