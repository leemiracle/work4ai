<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



The **MCPx64dbg** plugin uses a CMake-based build system designed to handle the unique requirements of x64dbg plugin development, specifically the need to produce synchronized 32-bit (`.dp32`) and 64-bit (`.dp64`) binaries and manage the external x64dbg Plugin SDK.

The system is structured as a **Superbuild**, where a top-level CMake configuration orchestrates multiple sub-builds for different CPU architectures. It also includes automated logic to verify, fetch, and link against the x64dbg SDK and Windows networking libraries.

### Build Architecture Overview

The following diagram illustrates how the `CMakeLists.txt` transforms the source code into architecture-specific plugin files.

**Figure 1: Build Process Flow**
```mermaid
graph TD
    subgraph "Input Space"
        SRC["src/*.cpp"]
        SDK_ZIP["x64dbg-pluginsdk.zip"]
    end

    subgraph "Code Entity Space (CMakeLists.txt)"
        SB["Superbuild Logic [line 13-42]"]
        P32["plugin32 (ExternalProject)"]
        P64["plugin64 (ExternalProject)"]
        SDK_CHK["SDK Validation [line 59-118]"]
        TGT["add_library(MCPx64dbg SHARED) [line 129]"]
    end

    subgraph "Output Space"
        DP32["MCPx64dbg.dp32 (x86)"]
        DP64["MCPx64dbg.dp64 (x64)"]
    end

    SRC --> SB
    SB --> P32
    SB --> P64
    P32 --> SDK_CHK
    P64 --> SDK_CHK
    SDK_CHK --> TGT
    TGT --> DP32
    TGT --> DP64
```
**Sources:** [CMakeLists.txt:13-42](), [CMakeLists.txt:59-118](), [CMakeLists.txt:129-135]()

---

### Superbuild and Architecture Targets

To simplify development, the project provides a `BUILD_BOTH_ARCHES` option [CMakeLists.txt:7-7](). When enabled on MSVC, CMake configures a "Superbuild" using the `ExternalProject` module. This allows a single `cmake --build . --target all_plugins` command to trigger two separate compilation passes: one for `Win32` and one for `x64`.

The system automatically detects the target architecture using `CMAKE_SIZEOF_VOID_P` [CMakeLists.txt:44-54]() to set the correct file extensions (`.dp32` or `.dp64`) and architecture-specific preprocessor definitions like `_WIN64` or `_WIN32` [CMakeLists.txt:137-141]().

For details, see [CMake Superbuild and Architecture Targets](#3.1).

---

### SDK Dependency Management

The plugin depends on the `x64dbg-pluginsdk`. The build system implements a strict validation pipeline to ensure the SDK is present in the `deps/` directory [CMakeLists.txt:56-56](). 

A key feature of this system is the **Stub Detection Logic**. It checks the file size of the import libraries (e.g., `x64dbg.lib`); if a library is smaller than 20 KB, the system identifies it as a "runtime stub" and triggers an error or an automatic download if `X64DBG_DOWNLOAD_SDK` is enabled [CMakeLists.txt:85-90]().

**Figure 2: Dependency Resolution Logic**
```mermaid
graph TD
    START["CMake Configure"] --> CHECK_HDR["Check deps/bridgemain.h [line 60]"]
    CHECK_HDR -- "Missing" --> DL_OPT{"X64DBG_DOWNLOAD_SDK?"}
    DL_OPT -- "ON" --> FETCH["Download Pinned SDK URL [line 10-11]"]
    DL_OPT -- "OFF" --> FATAL["FATAL_ERROR: SDK Missing"]
    
    CHECK_HDR -- "Exists" --> SIZE_CHK["Check x64dbg.lib size > 20KB [line 87]"]
    SIZE_CHK -- "Too Small" --> DL_OPT
    SIZE_CHK -- "Valid" --> LINK["Link ws2_32 & winhttp [line 161]"]
```
**Sources:** [CMakeLists.txt:10-11](), [CMakeLists.txt:60-63](), [CMakeLists.txt:87-90](), [CMakeLists.txt:161-161]()

The plugin also links against standard Windows networking libraries (`ws2_32` and `winhttp`) to support its internal HTTP server [CMakeLists.txt:161-161]().

For details, see [SDK Dependency Management](#3.2).

---

### Summary of Build Targets

| Target | Description | Output |
| :--- | :--- | :--- |
| `plugin32` | Compiles the 32-bit version of the plugin using `Win32` platform. | `MCPx64dbg.dp32` |
| `plugin64` | Compiles the 64-bit version of the plugin using `x64` platform. | `MCPx64dbg.dp64` |
| `all_plugins` | A meta-target that builds both `plugin32` and `plugin64`. | Both `.dp32` & `.dp64` |
| `MCPx64dbg` | The primary shared library target defined in the architecture-specific sub-build. | N/A |

**Sources:** [CMakeLists.txt:17-37](), [CMakeLists.txt:129-135]()

---

