<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 10 External Dependencies · fetched 2026-11-16 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)

</details>



This page provides an overview of all external dependencies used by Vector, how they are managed as Git submodules, and how they are categorized into native C++ and Java/Kotlin integrations.

For detailed information on native libraries and their build configurations, see [Native Dependencies](#10.1). For details on Java-side utilities and manifest parsing, see [Java Dependencies: Commons Lang and AXML](#10.2).

---

## Submodule Strategy

All external dependencies are tracked as **Git submodules** declared in [.gitmodules:1-27](). This ensures that the framework is pinned to specific, verified commits of its dependencies, providing reproducible builds. 

The submodule roots are:

| Submodule Path | Remote URL |
|---|---|
| `external/lsplant` | `https://github.com/JingMatrix/LSPlant.git` [.gitmodules:1-3]() |
| `external/dobby` | `https://github.com/JingMatrix/Dobby.git` [.gitmodules:4-6]() |
| `external/fmt` | `https://github.com/fmtlib/fmt.git` [.gitmodules:7-9]() |
| `external/xz-embedded` | `https://github.com/tukaani-project/xz-embedded.git` [.gitmodules:10-12]() |
| `external/lsplt` | `https://github.com/JingMatrix/LSPlt` [.gitmodules:13-15]() |
| `services/libxposed` | `https://github.com/JingMatrix/libxposed-service.git` [.gitmodules:16-18]() |
| `xposed/libxposed` | `https://github.com/JingMatrix/libxposed-api.git` [.gitmodules:19-21]() |
| `external/apache/commons-lang` | `https://github.com/apache/commons-lang.git` [.gitmodules:22-24]() |
| `external/axml/manifest-editor` | `https://github.com/JingMatrix/ManifestEditor.git` [.gitmodules:25-27]() |

Vector often uses forks under the `JingMatrix` organization to maintain specific patches or compatibility fixes required for the ART hooking environment.

Sources: [.gitmodules:1-27]()

---

## Dependency Categories

Dependencies are broadly categorized by the build system that consumes them: CMake for native C++ components and Gradle for Java/Kotlin components.

**Dependency Integration Architecture**

```mermaid
graph TD
    subgraph "external/ (Git Submodules)"
        subgraph "Native C++ (CMake)"
            dobby["external/dobby\n(Inline Hooking)"]
            fmt["external/fmt\n(Logging)"]
            lsplant["external/lsplant\n(ART Hooking)"]
            lsplt["external/lsplt\n(PLT Hooking)"]
            xz["external/xz-embedded\n(ELF Decompression)"]
        end
        subgraph "Java / Android (Gradle)"
            apache["external/apache/commons-lang\n(Reflection Utils)"]
            axml["external/axml/manifest-editor\n(AXML Parser)"]
            libx_api["xposed/libxposed\n(Modern API)"]
            libx_svc["services/libxposed\n(Service API)"]
        end
    end

    libnative["native/libnative.a\n(C++ Core)"]
    javaLayer["Xposed / Legacy Layer\n(Java/Kotlin)"]

    dobby --> libnative
    fmt --> libnative
    lsplant --> libnative
    xz --> libnative
    
    apache --> javaLayer
    axml --> javaLayer
    libx_api --> javaLayer
    libx_svc --> javaLayer
```

Sources: [.gitmodules:1-27](), [external/CMakeLists.txt:23-25]()

---

## Native C++ Dependencies

The native dependencies are integrated via `external/CMakeLists.txt`. These libraries provide the low-level primitives for method interception, binary parsing, and diagnostic logging.

*   **LSPlant** (`external/lsplant`): The primary ART hooking engine for Java methods [.gitmodules:1-3](), [external/CMakeLists.txt:25-25]().
*   **Dobby** (`external/dobby`): Backend for inline hooking used for native function redirection [.gitmodules:4-6](), [external/CMakeLists.txt:23-23]().
*   **fmt** (`external/fmt`): Type-safe logging. Configured with `FMT_USE_LOCALE=0` and float support disabled for performance [.gitmodules:7-9](), [external/CMakeLists.txt:31-31]().
*   **xz-embedded** (`external/xz-embedded`): Compiled as `xz_static` with `CRC64` enabled to decompress `.gnu_debugdata` in the ELF parser [.gitmodules:10-12](), [external/CMakeLists.txt:15-16]().
*   **LSPlt** (`external/lsplt`): Used for PLT (Procedure Linkage Table) hooking, primarily in the `dex2oat` wrapper [.gitmodules:13-15]().

For details on configuration and build targets, see [Native Dependencies](#10.1).

**Native Code Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        HookBridge["jni::HookBridge"]
        ElfImage["elf::ElfImage"]
        LogMacros["LOGV / LOGD / LOGI"]
    end

    subgraph "Dependency Space"
        LSPlant["lsplant_static"]
        Dobby["dobby"]
        Fmt["fmt-header-only"]
        XZ["xz_static"]
    end

    HookBridge --> LSPlant
    HookBridge --> Dobby
    ElfImage --> XZ
    LogMacros --> Fmt
```

Sources: [external/CMakeLists.txt:7-31](), [.gitmodules:1-15]()

---

## Java and Android Dependencies

The Java-side dependencies are wrapped in Gradle modules to provide the necessary utilities for the Xposed API implementation.

*   **Apache Commons Lang Integration**: Located in `external/apache`, this module wraps the `commons-lang` submodule [.gitmodules:22-24](). It uses build-time code generation to produce "X" versions of utility classes (e.g., `ClassUtilsX`, `SerializationUtilsX`, `MemberUtilsX`) backing `XposedHelpers`. For details, see [Java Dependencies: Commons Lang and AXML](#10.2).
*   **AXML Manifest Editor**: Located in `external/axml`, this module wraps the `manifest-editor` submodule [.gitmodules:25-27](). It allows Vector to parse and modify binary `AndroidManifest.xml` files from modules. For details, see [Java Dependencies: Commons Lang and AXML](#10.2).
*   **libxposed**: Integrated via `xposed/libxposed` and `services/libxposed`, these provide the modern API definitions and service interfaces for the framework [.gitmodules:16-21]().

Sources: [.gitmodules:16-27](), [README.md:87-92]()

---

