<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 7 CI/CD and Project Infrastructure · fetched 2026-11-16 -->

# CI/CD and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.gitignore](.gitignore)
- [librecomp/src/extensions.cpp](librecomp/src/extensions.cpp)
- [thirdparty/json/json.hpp](thirdparty/json/json.hpp)
- [ultramodern/CMakeLists.txt](ultramodern/CMakeLists.txt)
- [ultramodern/include/ultramodern/extensions.h](ultramodern/include/ultramodern/extensions.h)
- [ultramodern/src/extensions.cpp](ultramodern/src/extensions.cpp)

</details>



This section covers the foundational infrastructure of the N64ModernRuntime project, including the automated validation pipelines, the cross-platform build matrix, and the extension mechanisms used to provide additional runtime capabilities beyond standard libultra emulation.

## CI/CD and Validation Workflow

The project utilizes GitHub Actions for continuous integration, defined in the `validate` workflow [ .github/workflows/validate.yml:1-128](). This workflow ensures that every push to the `main` branch and every pull request maintains compatibility across Windows, Linux, and macOS platforms.

### Build Matrix and Environment

The validation suite runs on a matrix covering multiple architectures and build configurations to ensure runtime stability across different hardware targets.

| Platform | Architectures | Compilers | Build Types |
| :--- | :--- | :--- | :--- |
| **Linux** (Ubuntu 22.04) | x64, arm64 | Clang-15 / LLVM | Debug, Release |
| **Windows** (Latest) | x64 | clang-cl (MSVC Dev Cmd) | Debug, Release |
| **macOS** (15) | x64, arm64 | Apple Clang | Debug, Release |

The workflow utilizes `ccache` to accelerate build times across repeated runs [ .github/workflows/validate.yml:25-28]() and relies on `ninja` as the primary build generator [ .github/workflows/validate.yml:37]().

### Workflow Execution Flow

```mermaid
graph TD
    subgraph "GitHub Actions: validate"
        A["Checkout Submodules"] --> B["Install Dependencies"]
        B --> C["Generate CMake Project"]
        C --> D["Build ultramodern (Static Lib)"]
        D --> E["Build librecomp (Static Lib)"]
    end

    subgraph "Linux/macOS Tools"
        B1["ninja-build"]
        B2["clang-15"]
    end

    subgraph "Windows Tools"
        W1["choco install ninja"]
        W2["msvc-dev-cmd"]
        W3["clang-cl"]
    end

    B --- B1
    B --- B2
    B --- W1
    B --- W2
    B --- W3
```
Sources: [ .github/workflows/validate.yml:13-128]()

## Project Infrastructure and Build System

The project is structured into two primary libraries: `ultramodern` (the OS emulation layer) and `librecomp` (the recompiled code bridge). The build system is managed via CMake, requiring C++20 [ ultramodern/CMakeLists.txt:4-5]().

### CMake Targets
*   **ultramodern**: Compiled as a static library containing the core OS reimplementation, including audio, input, and scheduling [ ultramodern/CMakeLists.txt:8-24]().
*   **librecomp**: Compiled as a static library that depends on `ultramodern` to bridge recompiled MIPS code to the modern runtime.

For details on the specific CMake variables and submodule requirements, see [Build System and CMake Structure](#7.1).

## Extensions Mechanism

The runtime provides an extension mechanism to support features that do not exist in the original N64 hardware or libultra, but are necessary for modern rendering and debugging. These are primarily defined in `ultramodern/src/extensions.cpp` and exposed to recompiled code via `librecomp/src/extensions.cpp`.

### Displaylist Events
The most prominent extension is the `osExQueueDisplaylistEvent` system. This allows a game or mod to receive asynchronous notifications about the status of a displaylist without needing to manually patch the game's internal scheduler [ ultramodern/include/ultramodern/extensions.h:33]().

The system tracks three specific event types:
1.  **SUBMITTED**: The DL has been sent to the renderer [ ultramodern/include/ultramodern/extensions.h:20]().
2.  **PARSED**: The renderer has finished reading all data (vertices, textures) associated with the DL [ ultramodern/include/ultramodern/extensions.h:23]().
3.  **COMPLETED**: The rendering pass for the DL is finished [ ultramodern/include/ultramodern/extensions.h:26]().

### Code Entity Mapping: Extensions

```mermaid
graph LR
    subgraph "MIPS / Recompiled Space"
        M1["osExQueueDisplaylistEvent (MIPS)"]
    end

    subgraph "librecomp Bridge"
        B1["osExQueueDisplaylistEvent_recomp"]
    end

    subgraph "ultramodern Runtime"
        U1["osExQueueDisplaylistEvent (C)"]
        U2["extension_state"]
        U3["dispatch_displaylist_events"]
        U4["enqueue_external_message_src"]
    end

    M1 --> B1
    B1 --> U1
    U1 --> U2
    U3 --> U4
    U2 -.-> U3
```
Sources: [ ultramodern/src/extensions.cpp:14-48](), [ librecomp/src/extensions.cpp:5-11]()

For details on how these extensions interact with the error handling system and message boxes, see [Extensions and Error Handling](#7.2).

## Child Pages
- [Build System and CMake Structure](#7.1) — Detailed CMake layout, compiler flags, and target definitions.
- [Extensions and Error Handling](#7.2) — Detailed implementation of the extension system and runtime error reporting.

---

