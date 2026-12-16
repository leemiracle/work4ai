# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)
- [version_info.c](version_info.c)

</details>



The `ido-static-recomp` project provides a static recompiler and a specialized emulation layer designed to transform legacy IRIX MIPS binaries into modern, native executables for Linux, macOS, and Windows. Specifically, it targets the **SGI IRIS Development Option (IDO)** toolchain, enabling the use of original IDO 5.3 and 7.1 compilers and tools on modern systems without the overhead of full system emulation (like QEMU).

The project achieves this by translating MIPS machine code into equivalent C code, which is then compiled by a host compiler (e.g., GCC or Clang) and linked against a custom IRIX-compatibility runtime.

### Supported Toolchains and Platforms

The project currently supports the following IDO versions and host environments:

| Feature | Details |
| :--- | :--- |
| **Supported IDO Versions** | IDO 5.3, IDO 7.1 [[README.md:7-11]()] |
| **Supported Components** | `cc`, `acpp`, `as0`, `as1`, `cfe`, `copt`, `ugen`, `ujoin`, `uld`, `umerge`, `uopt`, `usplit`, `ld`, `upas` [[README.md:8-10]()] |
| **Target Host OS** | Linux (x86_64, ARM64), macOS (Universal), Windows (MSYS2/MinGW) [[.github/workflows/build.yml:11-29]()] |

---

### System Architecture

The transformation process involves a pipeline that moves from original MIPS ELF binaries to a functional host executable.

#### 1. Static Recompilation Pipeline
The `recomp` tool analyzes the MIPS binary and generates C source files. It uses `rabbitizer` to decode instructions and performs several analysis passes to reconstruct control flow and function signatures.

```mermaid
graph LR
    subgraph "Natural Language Space"
    A["MIPS ELF Binary"] --> B["Analysis & Translation"]
    B --> C["Generated C Code"]
    end

    subgraph "Code Entity Space"
    A1["ido/5.3/usr/lib/cfe"] -.-> B1["recomp.cpp"]
    B1 -.-> C1["build/5.3/cfe.c"]
    end
```
Sources: [[README.md:30-41]()]

#### 2. Runtime Emulation Layer
Because the recompiled code still expects an IRIX environment (e.g., IRIX system calls, specific memory layouts, and big-endian data structures), the project provides a compatibility layer (`libc_impl.c`). This layer emulates IRIX-style memory management and file I/O while redirecting legacy paths to the host filesystem.

```mermaid
graph TD
    subgraph "Recompiled Executable"
    RE["Recompiled Logic (MIPS -> C)"]
    end

    subgraph "IRIX Emulation Layer"
    MEM["Guest Memory Model"]
    IO["Path Redirection"]
    LIBC["libc_impl.c"]
    end

    RE --> LIBC
    LIBC --> MEM
    LIBC --> IO
    IO --> HOST["Host Filesystem"]
```
Sources: [[version_info.c:52-64]()]

---

### Major Components

The repository is organized into several key functional areas:

*   **Static Recompiler (`recomp`):** The core engine that parses MIPS ELFs and emits C code. It handles instruction disassembly, jump table resolution, and function signature discovery. For details, see [Static Recompiler (recomp)](#3).
*   **IRIX Emulation Layer:** A runtime library that implements IRIX system calls and provides a simulated 32-bit big-endian address space for the recompiled binaries. For details, see [IRIX Emulation Layer](#4).
*   **Path Redirection:** A system to map legacy IRIX paths (like `/usr/include`) to local directories, allowing the toolchain to find its headers and libraries on the host. For details, see [Path Redirection and Runtime Configuration](#1.2).
*   **Rabbitizer:** A bundled MIPS instruction decoding library used by the recompiler. For details, see [rabbitizer: MIPS Instruction Decoder](#5).

---

### Build and Setup

The build process is managed via a `Makefile` and is split into two primary phases:
1.  **Setup:** Compiling the `recomp` tool and the `rabbitizer` dependency.
2.  **Recompilation:** Using `recomp` to process the IDO binaries and then compiling the resulting C code into native host binaries.

```bash
# Basic build sequence
make setup              # Build the recompiler
make VERSION=5.3        # Recompile IDO 5.3
```

For a step-by-step guide on prerequisites and build targets (including `RELEASE=1` and `TARGET=universal`), see [Getting Started](#1.1).

Sources: [[README.md:32-39]()]

---

### Version Metadata
Recompiled binaries include metadata about the build environment, the original IDO version, and the git commit hash. This is handled by `version_info.c`, which defines the `print_version_info` function used by the tools to identify themselves.

Sources: [[version_info.c:1-64]()]

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)
- [version_info.c](version_info.c)

</details>



This page provides a technical guide for building and utilizing the `ido-static-recomp` toolchain. It covers environment preparation, the multi-stage build process, and the configuration of build artifacts.

## Prerequisites

The project requires a C++17 compatible compiler and standard build utilities. Supported host environments include Linux (x86_64 and ARM64), macOS (Intel and Apple Silicon), and Windows (via MSYS2).

### Dependency Installation

| Platform | Command / Tool |
| :--- | :--- |
| **Linux (Debian/Ubuntu)** | `sudo apt-get install build-essential` [README.md:17-17]() |
| **Linux (ARM64 Cross)** | `sudo apt install gcc-aarch64-linux-gnu` [.github/workflows/build.yml:63-63]() |
| **macOS** | `brew install make` [README.md:25-25]() (Note: `gmake` is required) |
| **Windows** | MSYS2 with `gcc`, `mingw-w64-x86_64-gcc`, and `make` [.github/workflows/build.yml:100-103]() |

Sources: [.github/workflows/build.yml:39-104](), [README.md:14-27]()

---

## Build Process

The build system is driven by a `Makefile` that orchestrates a two-stage compilation:
1.  **Stage 1: Native Recompiler**: Compiles `recomp.cpp` into a native executable (`recomp.elf`).
2.  **Stage 2: Static Recompilation**: Uses `recomp.elf` to translate original MIPS binaries into C code, which is then compiled by the host compiler.

### Core Build Targets

#### 1. `make setup`
This target initializes the environment and builds the recompiler engine. It performs the following:
*   Builds the `rabbitizer` MIPS instruction decoding library as a static archive (`librabbitizerpp.a`) [Makefile:170-170]().
*   Compiles `recomp.cpp` into `build/recomp.elf` [Makefile:171-171]().

#### 2. `make VERSION=[5.3|7.1]`
The primary target for generating the recompiled IDO toolchain.
*   **VERSION**: Specifies the IDO version to recompile (defaults to `7.1`) [Makefile:9-9]().
*   **Logic**: It triggers the generation of `.c` files from MIPS binaries found in the `ido/` directory using `recomp.elf` [Makefile:198-212]().

#### 3. Configuration Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `RELEASE` | `0` | If `1`, enables `-Os` optimizations and strips binaries [Makefile:12-13](). |
| `ASAN` | `0` | If `1`, enables AddressSanitizer and UndefinedBehaviorSanitizer [Makefile:16-18](). |
| `TARGET` | `native` | On macOS, set to `universal` to build x86_64+ARM64 fat binaries [Makefile:14-15](). |
| `WERROR` | `0` | If `1`, treats all compiler warnings as errors [Makefile:10-11](). |

### Build Pipeline Diagram

**Title: Build Orchestration Data Flow**
```mermaid
graph TD
    subgraph "Stage 1: Recompiler Setup"
        A["recomp.cpp"] -->|g++| B["recomp.elf"]
        RAB["tools/rabbitizer"] -->|make| LIB["librabbitizerpp.a"]
        LIB --> B
    end

    subgraph "Stage 2: Static Recompilation"
        MIPS["IDO MIPS Binaries (e.g., ugen)"] -->|recomp.elf| C_CODE["Generated C Code (ugen.c)"]
        C_CODE -->|gcc/clang| HOST_BIN["Native Host Binary"]
        LIBC["libc_impl.c"] -->|gcc/clang| HOST_BIN
    end

    B -.->|invoked by Makefile| C_CODE
```
Sources: [Makefile:163-184](), [Makefile:191-212]()

---

## Build Artifacts

Upon successful completion, artifacts are organized by IDO version.

### Output Locations
*   **Recompiler**: `build/recomp.elf` [Makefile:128-128]()
*   **Recompiled Binaries**: `build/$(VERSION)/out/` [Makefile:119-119]()
*   **Intermediate C Files**: `build/$(VERSION)/*.c` [Makefile:117-117]()

### Component List (Example: IDO 7.1)
The following binaries are produced for IDO 7.1:
`cc`, `acpp`, `as0`, `as1`, `cfe`, `ugen`, `ujoin`, `uld`, `umerge`, `uopt`, `usplit`, `upas`, `edgcpfe`, and `NCC` [Makefile:23-23]().

### Version Metadata
Recompiled binaries include metadata injected during compilation. The `print_version_info` function in `version_info.c` displays:
*   The IDO version (e.g., "IDO 5.3") [version_info.c:15-21]().
*   The package version (from `git describe`) [version_info.c:59-59]().
*   The build timestamp and host compiler [version_info.c:60-61]().

**Title: Binary Metadata Association**
```mermaid
graph LR
    subgraph "version_info.c"
        PVI["print_version_info()"]
    end

    subgraph "Makefile Definitions"
        PV["PACKAGE_VERSION"] --> PVI
        DT["DATETIME"] --> PVI
        IV["IDO_VERSION"] --> PVI
    end

    subgraph "Runtime Output"
        OUT["Console Output"]
    end

    PVI --> OUT
```
Sources: [version_info.c:52-64](), [Makefile:61-69]()

---

## Troubleshooting and Advanced Usage

### Sanitizers
To build with sanitizers for debugging the emulation layer, use `make ASAN=1`. Note that this currently only applies to the recompiled binaries and the emulation layer, not `recomp.elf` itself [Makefile:17-18]().

### Clean Builds
*   `make clean`: Removes artifacts for the currently selected `VERSION` [Makefile:173-174]().
*   `make distclean`: Wipes the entire `build/` directory and cleans the `rabbitizer` subproject [Makefile:176-179]().

### Cross-Compilation (Linux ARM64)
The CI environment demonstrates cross-compilation from x86_64 Linux to ARM64 using specific toolchain overrides:
`make RELEASE=1 VERSION=7.1 CC=aarch64-linux-gnu-gcc STRIP=aarch64-linux-gnu-strip` [.github/workflows/build.yml:75-75]().

Sources: [Makefile:1-31](), [.github/workflows/build.yml:58-76]()

---

# Page: Path Redirection and Runtime Configuration

# Path Redirection and Runtime Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [libc_impl.c](libc_impl.c)

</details>



This page documents the path redirection system in `ido-static-recomp`. This system is essential for allowing legacy IRIX binaries—which expect hardcoded paths like `/usr/lib` and `/usr/include`—to function on modern host operating systems without requiring root access or modification of the host's root filesystem.

## Overview of Path Redirection

The IRIX IDO toolchain components (such as `cc`, `cfe`, and `as`) frequently access dependencies and headers using absolute paths. To handle this, the emulation layer intercepts file-related system calls and redirects these legacy paths to host-specific directories.

Redirection is handled primarily through two mechanisms:
1.  **Automatic Detection**: The system locates the directory containing the currently running executable to find sibling binaries (e.g., `err.english.cc`).
2.  **Environment Variables**: Users can override or extend redirection behavior using `USR_LIB` and `USR_INCLUDE`.

### Redirection Targets

| IRIX Path | Redirection Source | Default Behavior |
| :--- | :--- | :--- |
| `/usr/lib/` | `USR_LIB` env var | Path to the directory containing the current executable. |
| `/usr/lib/DCC/` | `USR_LIB` env var | Path to the directory containing the current executable. |
| `/usr/include/` | `USR_INCLUDE` env var | No redirection unless the environment variable is set. |

Sources: [DOCS.md:5-26](), [libc_impl.c:204-205]()

---

## Implementation Details

The redirection logic is centralized in `libc_impl.c`. The system uses static buffers to store the resolved host paths for `/usr/lib` and `/usr/include`.

### Key Data Structures and Variables

*   `usr_lib_redirect`: A static buffer storing the host path that replaces `/usr/lib/` [libc_impl.c:204-204]().
*   `usr_include_redirect`: A static buffer storing the host path that replaces `/usr/include/` [libc_impl.c:205-205]().

### Path Resolution Logic

The redirection is initialized during the emulation startup. The logic prioritizes environment variables over automatic detection.

#### Diagram: Redirection Initialization Flow
This diagram illustrates how `init_file` populates the redirection buffers.

```mermaid
graph TD
    START(["init_file() Call"]) --> CHECK_LIB_ENV{"getenv('USR_LIB')?"}
    CHECK_LIB_ENV -- "Set" --> SET_LIB_ENV["Copy to usr_lib_redirect"]
    CHECK_LIB_ENV -- "Not Set" --> GET_EXE_PATH["Get path of current executable"]
    GET_EXE_PATH --> SET_LIB_AUTO["Copy dir to usr_lib_redirect"]
    
    SET_LIB_ENV --> CHECK_INC_ENV{"getenv('USR_INCLUDE')?"}
    SET_LIB_AUTO --> CHECK_INC_ENV
    
    CHECK_INC_ENV -- "Set" --> SET_INC_ENV["Copy to usr_include_redirect"]
    CHECK_INC_ENV -- "Not Set" --> FINISH(["Initialization Complete"])
    SET_INC_ENV --> FINISH
```
Sources: [DOCS.md:7-26](), [libc_impl.c:204-205]()

---

## Wrapper Functions

The following wrapper functions intercept guest calls and apply the redirection logic before passing the modified paths to the host operating system.

### `wrapper_open`
When the guest attempts to open a file, `wrapper_open` checks the prefix of the requested path. If it matches `/usr/lib/`, `/usr/lib/DCC/`, or `/usr/include/` (if `USR_INCLUDE` is set), the path is rewritten to point to the host's redirected directory.

### `wrapper_execvp`
This wrapper ensures that when one IDO component (like `cc`) attempts to execute another (like `cfe`), it looks in the redirected `USR_LIB` directory rather than the host's `/usr/lib`.

### `init_file`
This function is responsible for the initial setup of the redirection buffers. It uses platform-specific methods (like `/proc/self/exe` on Linux or `_NSGetExecutablePath` on macOS) to determine the executable's location for automatic redirection.

#### Diagram: Path Transformation Mapping
This diagram shows the relationship between Guest (IRIX) Space and Host Space through the wrapper functions.

```mermaid
graph LR
    subgraph "Guest (IRIX) Path Space"
        G1["/usr/lib/err.english.cc"]
        G2["/usr/include/stdio.h"]
        G3["/usr/lib/DCC/as0"]
    end

    subgraph "Wrapper Logic (libc_impl.c)"
        W_OPEN["wrapper_open"]
        W_EXEC["wrapper_execvp"]
    end

    subgraph "Host Path Space"
        H1["$USR_LIB/err.english.cc"]
        H2["$USR_INCLUDE/stdio.h"]
        H3["$USR_LIB/as0"]
    end

    G1 --> W_OPEN --> H1
    G2 --> W_OPEN --> H2
    G3 --> W_EXEC --> H3
```
Sources: [DOCS.md:13-18](), [DOCS.md:23-26]()

---

## Runtime Configuration via Environment Variables

The system supports several environment variables that modify its behavior at runtime.

| Variable | Purpose | Implementation Note |
| :--- | :--- | :--- |
| `USR_LIB` | Overrides the automatic redirection of `/usr/lib` and `/usr/lib/DCC`. | Used if binaries are not in a flattened directory with the driver [DOCS.md:11-11](). |
| `USR_INCLUDE` | Enables redirection for `/usr/include`. | Optional; if not set, `/usr/include` is passed to the host as-is [DOCS.md:19-22](). |

### Significance for Debugging
Setting `USR_INCLUDE` is particularly useful for generating `mdebug` sections. While the actual headers might reside in a custom directory on the host, the `mdebug` section will still record the standard `/usr/include` path, maintaining compatibility with tools expecting standard IRIX layouts.

Sources: [DOCS.md:19-26]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile](Makefile)
- [version_info.c](version_info.c)

</details>



The `ido-static-recomp` build system is a multi-stage pipeline driven by a central `Makefile`. It manages the compilation of the static recompiler engine (`recomp.elf`), the translation of original IRIX MIPS binaries into C code, and the final compilation of those C files into native host executables. This process is fully automated via GitHub Actions for cross-platform releases.

## Build Pipeline Overview

The build process is split into two primary phases to handle the chicken-and-egg problem of using the recompiler to build the toolchain components.

1.  **Setup Phase**: The recompiler engine (`recomp.elf`) is built from C++ source using the host compiler. This phase also builds the `rabbitizer` dependency.
2.  **Recompilation Phase**: The `recomp.elf` binary takes original IDO binaries (e.g., `cfe`, `uopt`) as input and emits C source code. These generated `.c` files are then compiled and linked with `libc_impl.c` to produce the final native binaries.

### Pipeline Flow Diagram

This diagram illustrates how the `Makefile` coordinates the transition from original IRIX binaries to native executables.

```mermaid
graph TD
    subgraph "Phase 1: Setup"
        [recomp.cpp] --> |"g++"| RECOMP_ELF["recomp.elf"]
        [rabbitizer] --> |"make"| RAB_LIB["librabbitizerpp.a"]
        RAB_LIB --> RECOMP_ELF
    end

    subgraph "Phase 2: Recompilation"
        IDO_BIN["IRIX IDO Binaries (e.g., cfe)"] --> |"recomp.elf"| GEN_C["Generated .c files"]
        GEN_C --> |"gcc"| TARGET_BIN["Native Host Binaries"]
        LIBC_IMPL["libc_impl.c"] --> |"gcc"| TARGET_BIN
    end

    RECOMP_ELF -.-> |"Invoked by Makefile"| GEN_C
```

**Sources:**
- `Makefile` [Makefile:169-172]() (Setup target)
- `Makefile` [Makefile:198-212]() (Recompilation recipes)

## Makefile Logic

The `Makefile` serves as the orchestrator for the entire project. It detects the host operating system and configures flags for Linux, macOS, Windows (via MSYS2), and FreeBSD. It supports two main IDO versions: `5.3` and `7.1`, which change the list of binaries to be recompiled (`IDO_TC`) and the library dependencies (`IDO_LIBS`).

### Key Configuration Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VERSION` | `7.1` | IDO version to build (`5.3` or `7.1`). |
| `RELEASE` | `0` | If `1`, enables optimizations (`-Os`) and strips binaries. |
| `ASAN` | `0` | If `1`, enables AddressSanitizer and UndefinedBehaviorSanitizer. |
| `TARGET` | `native` | On macOS, can be set to `universal` for x86+ARM builds. |

For a comprehensive list of targets and variables, see the [Makefile Reference](#2.1).

**Sources:**
- `Makefile` [Makefile:9-18]() (Default variables)
- `Makefile` [Makefile:20-31]() (IDO version logic)
- `Makefile` [Makefile:45-58]() (OS detection)

## CI/CD and Versioning

The project uses GitHub Actions to ensure compatibility across different environments and to automate the distribution of binaries. The workflow utilizes a build matrix to compile every combination of supported OS and IDO version.

### Version Metadata
During the build, the `Makefile` extracts version information from `git` using `git describe`. This data, along with the build timestamp, is passed to `version_info.c` via preprocessor macros (`PACKAGE_VERSION` and `DATETIME`). This allows the final binaries to report their exact build provenance when queried.

```mermaid
graph LR
    subgraph "Metadata Injection"
        GIT["git describe"] --> |"PACKAGE_VERSION"| MAKE["Makefile"]
        DATE["date"] --> |"DATETIME"| MAKE
        MAKE --> |"-D macros"| V_INFO["version_info.c"]
        V_INFO --> |"print_version_info()"| TARGET["Native Binary"]
    end
```

For details on the automation steps and artifact packaging, see [CI/CD Workflow](#2.2).

**Sources:**
- `Makefile` [Makefile:61-69]() (Git version extraction)
- `version_info.c` [version_info.c:52-64]() (Version printing function)
- `.github/workflows/build.yml` [build.yml:10-31]() (Build matrix definition)

## Related Pages
- [Makefile Reference](#2.1) — Detailed documentation of targets, flags, and the `compile_template`.
- [CI/CD Workflow](#2.2) — Deep dive into GitHub Actions, dependencies, and release packaging.

---

# Page: Makefile Reference

# Makefile Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



The `Makefile` serves as the central orchestration layer for the `ido-static-recomp` project. It manages a multi-stage build process: first compiling the static recompiler (`recomp.elf`), then using that recompiler to translate original IRIX MIPS binaries into C code, and finally compiling that C code into native host binaries linked against an IRIX emulation layer (`libc_impl.c`).

## Build Configuration Variables

The Makefile uses several variables to control the build behavior, which can be overridden via command line (e.g., `make VERSION=5.3`) or a `.make_options` file [Makefile:1-4]().

### Core Settings
| Variable | Default | Description |
| :--- | :--- | :--- |
| `VERSION` | `7.1` | Selects the IDO toolchain version to recompile (`5.3` or `7.1`) [Makefile:9](). |
| `TARGET` | `native` | Target architecture. On macOS, setting to `universal` enables multi-arch builds [Makefile:15](). |
| `RELEASE` | `0` | If `1`, enables optimizations (`-Os`) and strips binaries. If `0`, enables debug symbols (`-O0 -ggdb3`) [Makefile:12-13, 91-98](). |
| `ASAN` | `0` | If `1`, enables AddressSanitizer and UndefinedBehaviorSanitizer [Makefile:16-18, 100-103](). |
| `WERROR` | `0` | If `1`, treats all compiler warnings as errors [Makefile:10-11, 87-89](). |

### Toolchain Components (`IDO_TC`)
The `IDO_TC` variable defines which binaries from the original IRIX `/usr/lib` or `/usr/bin` directories will be recompiled [Makefile:23, 27]().

*   **IDO 7.1 Components:** `cc`, `acpp`, `as0`, `as1`, `cfe`, `ugen`, `ujoin`, `uld`, `umerge`, `uopt`, `usplit`, `upas`, `edgcpfe`, `NCC` [Makefile:23]().
*   **IDO 5.3 Components:** Includes the above plus `strip`, `copt`, `ld`, and `c++filt` [Makefile:27]().
*   **IDO_LIBS:** Specific to 5.3, these are auxiliary files like `libc.so.1` and `crt1.o` that are copied to the output directory [Makefile:28, 217-225]().

Sources: [Makefile:1-31](), [Makefile:87-103]()

## Build Targets and Data Flow

The build process is split into a "setup" phase (building the tools) and an "all" phase (recompiling the toolchain).

### Primary Targets
*   **`setup`**: Compiles the `rabbitizer` dependency and the `recomp.elf` binary [Makefile:169-171]().
*   **`all`**: The default goal. It triggers the recompilation of all binaries defined in `IDO_TC` and prepares runtime dependencies like `err.english.cc` [Makefile:165, 184]().
*   **`c_files`**: A helper target to generate only the translated `.c` files without compiling them into final binaries [Makefile:181]().
*   **`clean` / `distclean`**: `clean` removes version-specific builds; `distclean` wipes the entire `build` directory and cleans the `rabbitizer` submodule [Makefile:173-179]().

### Recompilation Pipeline Diagram
This diagram shows how the Makefile bridges the "Natural Language Space" of build steps to the "Code Entity Space" of specific files and variables.

**Toolchain Recompilation Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        RAB["tools/rabbitizer"] -- "make static" --> RAB_LIB["librabbitizerpp.a"]
        RECOMP_SRC["recomp.cpp"] -- "g++" --> RECOMP_ELF["build/recomp.elf"]
        RAB_LIB --> RECOMP_ELF
    end

    subgraph "Recompilation Phase"
        IRIX_BIN["ido/$(VERSION)/usr/lib/$(binary)"]
        RECOMP_ELF -- "Execution" --> TRANSLATE["$(RECOMP_ELF) < IRIX_BIN > C_FILE"]
        IRIX_BIN --> TRANSLATE
        TRANSLATE --> C_FILE["build/$(VERSION)/$(binary).c"]
    end

    subgraph "Native Compilation Phase"
        C_FILE --> GCC["gcc"]
        LIBC_IMPL["libc_impl_$(VERSION).c"] --> GCC
        VERSION_INFO["version_info.c"] --> GCC
        GCC --> FINAL_BIN["build/$(VERSION)/out/$(binary)"]
    end

    style RECOMP_ELF stroke-width:2px
    style FINAL_BIN stroke-width:2px
```
Sources: [Makefile:163-182](), [Makefile:191-212]()

## Platform-Specific Implementation

The Makefile detects the host OS using `uname` and adjusts flags accordingly [Makefile:41-58]().

| Platform | Logic | Key Adjustments |
| :--- | :--- | :--- |
| **Linux** | `UNAME_S == Linux` | Adds `-Wl,-export-dynamic` for traceback support [Makefile:47, 147-150](). |
| **macOS** | `UNAME_S == Darwin` | Forces `gmake`, adds `-xc++` to `CPPFLAGS` [Makefile:49-52](). |
| **Windows** | `OS == Windows_NT` | Adds `-static` to `CXXFLAGS` [Makefile:45, 109-111](). |
| **FreeBSD** | `UNAME_S == FreeBSD` | Forces `gmake`, links `-lexecinfo` [Makefile:53-55, 105-107](). |

Sources: [Makefile:41-58](), [Makefile:105-111](), [Makefile:143-150]()

## The `compile_template` Pattern

To handle different architectures (like `universal` on macOS) and standard builds, the Makefile uses a `define` block called `compile_template` [Makefile:235](). This template is instantiated using `$(eval $(call compile_template,...))`.

### Template Responsibilities
1.  **Directory Management**: Creates target-specific output directories [Makefile:237-241]().
2.  **Binary Compilation**: Defines the rule for the final native binary. It links the recompiled `.c` file, the IRIX emulation layer (`libc_impl.o`), and `version_info.o` [Makefile:256-259]().
3.  **Dependency Tracking**: Ensures that if `recomp.elf` or the emulation layer changes, the binaries are rebuilt [Makefile:198, 256]().

### Code-to-System Mapping
This diagram associates Makefile variables and patterns with the resulting file structure.

**Makefile Template Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        SRC_C["$(BUILD_DIR)/$(binary).c"]
        IMPL_O["libc_impl.o"]
        VER_O["version_info.o"]
    end

    subgraph "Template Logic (compile_template)"
        T_FLAGS["$(2) (Target Flags)"]
        T_DIR["TARGET_DIR-$(1)"]
    end

    subgraph "Output Space (BUILT_BIN)"
        OUT_BIN["$(BUILT_BIN)/$(binary)"]
    end

    SRC_C --> OUT_BIN
    IMPL_O --> OUT_BIN
    VER_O --> OUT_BIN
    T_FLAGS -.-> OUT_BIN
    T_DIR -.-> OUT_BIN
```
Sources: [Makefile:235-265]()

## Key Recipes and Logic

### Recompilation Rules
The Makefile uses pattern matching to locate original IRIX binaries in various subdirectories (`lib`, `bin`, `lib/DCC`, `lib/c++`) and pipe them through `recomp.elf` [Makefile:198-212]().

```makefile
$(BUILD_DIR)/%.c: $(IRIX_USR_DIR)/lib/% $(RECOMP_ELF)
	$(RECOMP_ELF) $(RECOMP_FLAGS) $< > $@ || ($(RM) -f $@ && false)
```
*   **Error Handling**: If `recomp.elf` fails, the target `.c` file is deleted to prevent partial/corrupt files from being used in the next build step [Makefile:199]().
*   **Special Cases**: IDO 5.3 `ugen` requires the `--conservative` flag due to its reliance on undefined behavior (stack reads) [Makefile:138]().
*   **Version Overrides**: While IDO 7.1 generally uses `libc_impl_71`, the component `edgcpfe` is specifically linked against `libc_impl_53` [Makefile:161]().

Sources: [Makefile:138](), [Makefile:154-162](), [Makefile:198-212]()

---

# Page: CI/CD Workflow

# CI/CD Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [version_info.c](version_info.c)

</details>



The `ido-static-recomp` project utilizes GitHub Actions to automate the multi-stage build process across different operating systems and IDO versions. The workflow handles dependency installation, the bootstrap of the static recompiler, the recompilation of IRIX binaries into native C code, and the final packaging of the toolchain.

## Build Matrix Strategy

The workflow is defined in `.github/workflows/build.yml` and employs a strategy matrix to ensure compatibility across major platforms and IDO releases.

### Matrix Dimensions
- **OS (Operating System)**: `linux` (Ubuntu 22.04), `macos` (Latest), `windows` (Windows Latest via MSYS2), and `linux-arm` (Cross-compiled for AArch64) [ .github/workflows/build.yml:11-28 ]().
- **IDO Version**: `5.3` and `7.1` [ .github/workflows/build.yml:29-29 ]().

This results in 8 distinct build jobs running in parallel to produce platform-specific toolchains.

### Workflow Execution Flow
The following diagram illustrates the high-level progression of a single job in the matrix.

**Job Execution Pipeline**
```mermaid
graph TD
    subgraph "Environment Setup"
        A["Checkout Repository"] --> B["Install Dependencies"]
    end

    subgraph "Phase 1: Bootstrap"
        B --> C["make setup"]
        C --> D["Build 'recomp' binary"]
    end

    subgraph "Phase 2: Recompilation"
        D --> E["make VERSION=X.X"]
        E --> F["recomp translates MIPS to C"]
        F --> G["Native Compiler builds C to Binary"]
    end

    subgraph "Phase 3: Artifacts"
        G --> H["Archive build/VERSION/out"]
        H --> I["Upload Artifact"]
        I --> J["Publish Release (Tags only)"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
Sources: [ .github/workflows/build.yml:32-138 ]()

## Dependency Acquisition

Dependencies are installed per platform to provide the necessary build tools (GCC, Make, MSYS2).

| Platform | Package Manager | Key Dependencies |
| :--- | :--- | :--- |
| **Linux** | `apt-get` | `build-essential` [ .github/workflows/build.yml:43-44 ]() |
| **Linux ARM** | `apt-get` | `gcc-aarch64-linux-gnu` [ .github/workflows/build.yml:62-63 ]() |
| **macOS** | `brew` | `make` [ .github/workflows/build.yml:81-82 ]() |
| **Windows** | `msys2` | `gcc`, `mingw-w64-x86_64-gcc`, `make` [ .github/workflows/build.yml:97-103 ]() |

Sources: [ .github/workflows/build.yml:39-104 ]()

## Setup and Recompilation Phases

The build process is split into two distinct `make` invocations to handle the "chicken-and-egg" problem of static recompilation.

### 1. Setup Phase (`make setup`)
The `setup` target compiles the `recomp` executable and its dependencies (like `rabbitizer`) natively for the runner's architecture [ .github/workflows/build.yml:50, 69, 88, 109 ](). This binary is the engine that will later perform the translation of IDO MIPS binaries.

### 2. Recompilation Phase (`make VERSION=...`)
This phase uses the `recomp` binary created in the setup phase to process the IRIX binaries stored in the `ido/` directory.
- **Linux/macOS**: Standard `make` is used [ .github/workflows/build.yml:56, 93 ]().
- **macOS Universal**: Uses `TARGET=universal` to build binaries for both Intel and Apple Silicon [ .github/workflows/build.yml:93-93 ]().
- **Linux ARM64**: Cross-compiles using `CC=aarch64-linux-gnu-gcc` and `STRIP=aarch64-linux-gnu-strip` [ .github/workflows/build.yml:75-75 ]().
- **Windows**: Executed within an MSYS2 environment to produce native PE executables [ .github/workflows/build.yml:115-116 ]().

Sources: [ .github/workflows/build.yml:46-117 ]()

## Version Metadata Injection

During the compilation of the recompiled C files, metadata is injected into the binaries via `version_info.c`. This allows the resulting tools (like `cc` or `cfe`) to report their version and build provenance.

### `version_info.c` Implementation
The function `print_version_info` aggregates several compile-time definitions:
- **IDO Version**: Determined by `IDO53` or `IDO71` macros [ version_info.c:15-21 ]().
- **Package Version**: Injected via `-DPACKAGE_VERSION`, usually containing the git tag/hash [ version_info.c:41-43, 59-59 ]().
- **Build Date**: Injected via `-DDATETIME` [ version_info.c:45-48, 60-60 ]().
- **Compiler**: Identifies if the binary was built with `GCC` or `Clang` [ version_info.c:27-36, 61-61 ]().

**Metadata Injection Logic**
```mermaid
graph LR
    subgraph "Build System (Makefile/CI)"
        G["git describe"] -- "-DPACKAGE_VERSION" --> VI["version_info.c"]
        D["date"] -- "-DDATETIME" --> VI
        V["matrix.ido"] -- "-DIDO53 / -DIDO71" --> VI
    end

    subgraph "Code Entity: version_info.c"
        VI --> P["print_version_info()"]
        P --> O["Stdout: IDO_VERSION, PACKAGE_VERSION, etc."]
    end
```
Sources: [ version_info.c:1-64 ]()

## Artifact Packaging and Release

Once the binaries are recompiled, they are collected from the output directory and packaged.

### Packaging Convention
Artifacts are gathered from `build/${{ matrix.ido }}/out` [ .github/workflows/build.yml:122-122 ]().
The naming convention for the resulting `.tar.gz` archives is:
`ido-${{ matrix.ido }}-recomp-${{ matrix.os.name }}.tar.gz` [ .github/workflows/build.yml:123-123 ]().

### Release Triggers
- **Push/Pull Request**: Artifacts are uploaded to the GitHub Actions run for inspection [ .github/workflows/build.yml:126-130 ]().
- **Tags**: When a new tag (e.g., `v1.0`) is pushed, the workflow automatically creates a GitHub Release and attaches all matrix archives to it [ .github/workflows/build.yml:132-138 ]().

Sources: [ .github/workflows/build.yml:119-138 ]()

---

# Page: Static Recompiler (recomp)

# Static Recompiler (recomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [elf.h](elf.h)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The core of the `ido-static-recomp` project is the `recomp.cpp` engine. It is responsible for translating MIPS IRIX ELF binaries into functionally equivalent C code. This process involves a multi-stage pipeline that transitions from raw binary data to a structured Control Flow Graph (CFG), and finally to a high-level C representation that utilizes an emulation layer for IRIX-specific system calls.

### System Overview

The recompiler operates by loading an ELF file, disassembling its instructions using the `rabbitizer` library, and performing several analysis passes to resolve branch targets, jump tables, and register liveness. The final output is a `.c` file that, when compiled with the project's headers, reproduces the logic of the original IDO toolchain components.

#### Recompilation Pipeline
The following diagram illustrates the flow of data through the `recomp.cpp` engine:

**Binary to C Translation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ELF["MIPS ELF Binary"]
    end

    subgraph "recomp.cpp Core"
        Parser["ELF Parser (main)"]
        Disasm["Disassembler (disassemble)"]
        Analysis["Analysis Passes (pass1 - pass6)"]
        CodeGen["C Generator (dump_c)"]
    end

    subgraph "External Libraries"
        RAB["rabbitizer::InstructionCpu"]
    end

    ELF --> Parser
    Parser --> Disasm
    Disasm <--> RAB
    Disasm --> Analysis
    Analysis --> CodeGen
    CodeGen --> Output["Generated .c File"]
```
**Sources:** [recomp.cpp:1-243](), [recomp.cpp:16641-16700]()

---

### ELF Parsing and Instruction Disassembly
The entry point of the recompiler parses the MIPS ELF header (`Elf32_Ehdr`) and section headers (`Elf32_Shdr`) to locate executable code and data. It specifically extracts `.text`, `.data`, `.rodata`, and `.bss` sections, along with MIPS-specific sections like `.reginfo`.

Each 32-bit word in the `.text` section is wrapped in an `Insn` object, which encapsulates a `rabbitizer::InstructionCpu` instance for decoding.

*   **Key Structures:** `Elf32_Ehdr`, `Elf32_Shdr`, `Elf32_Sym`.
*   **Key Function:** `disassemble()` iterates through the text section and populates the `insns` vector.

For details, see [ELF Parsing and Instruction Disassembly](#3.1).

**Sources:** [elf.h:39-67](), [recomp.cpp:80-136](), [recomp.cpp:243-245]()

---

### Analysis Passes and Control Flow Graph
Once disassembled, the instructions undergo six distinct analysis passes to reconstruct the program's logic. These passes transform a linear list of instructions into a graph of `Insn` nodes connected by `Edge` objects.

**Analysis Pass Architecture**
```mermaid
graph LR
    P1["Pass 1: Branch/LUI Linking"] --> P2["Pass 2: Func Returns/Patching"]
    P2 --> P3["Pass 3: CFG Construction"]
    P3 --> P4["Pass 4: Forward Liveness"]
    P4 --> P5["Pass 5: Backward Liveness"]
    P5 --> P6["Pass 6: Signature Finalization"]

    subgraph "recomp.cpp Entities"
        P1 -- "resolves" --> label_addresses
        P3 -- "populates" --> successors["Insn::successors"]
        P5 -- "calculates" --> b_livein["Insn::b_livein"]
    end
```

*   **Pass 1-2:** Resolve jump targets, link `LUI` and `ADDIU` pairs, and identify function boundaries.
*   **Pass 3:** Builds the CFG using `EdgeType` (e.g., `NORMAL`, `FUNCTION_CALL`, `FUNCTION_EXIT`).
*   **Pass 4-5:** Perform liveness analysis to determine which registers are active at any given point, which is critical for reducing C code verbosity.
*   **Pass 6:** Finalizes function signatures and arguments.

For details, see [Analysis Passes and Control Flow Graph](#3.2).

**Sources:** [recomp.cpp:66-79](), [recomp.cpp:109-114](), [recomp.cpp:244-250]()

---

### C Code Generation
The final stage, `dump_c()`, iterates through the analyzed functions and instructions to emit C code. Instead of emulating a CPU at runtime, `recomp.cpp` maps MIPS opcodes directly to C expressions (e.g., a MIPS `addu` becomes a C addition).

*   **Instruction Mapping:** `dump_instr()` converts individual `Insn` objects into C statements.
*   **Control Flow:** Conditional branches are converted to `if` statements and `goto` labels.
*   **Function Calls:** External calls are routed through an `extern_functions[]` table, while internal calls use direct C function calls.
*   **Memory Access:** Handled via the `MEM_U32`, `MEM_U16`, etc., macros defined in the runtime headers to manage guest-to-host address translation.

For details, see [C Code Generation](#3.3).

**Sources:** [recomp.cpp:179-202](), [header.h:8-10](), [recomp.cpp:16590-16640]()

---

# Page: ELF Parsing and Instruction Disassembly

# ELF Parsing and Instruction Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [elf.h](elf.h)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The static recompiler (`recomp`) begins its execution by parsing MIPS ELF binaries to extract machine code and metadata. This stage is critical for identifying section boundaries, symbol locations, and relocation data before the analysis passes begin. Once the sections are mapped into memory, the recompiler performs a disassembly pass, converting raw 32-bit words into structured `Insn` objects using the `rabbitizer` library.

## ELF Parsing Implementation

The recompiler uses standard 32-bit ELF structures defined in `elf.h` to navigate the input binary. It supports big-endian MIPS binaries, common in IRIX IDO toolchains.

### Core ELF Structures
The following structures from `elf.h` are used to map the file:
*   `Elf32_Ehdr`: The ELF header, used to locate the Section Header Table [elf.h:39-54]().
*   `Elf32_Shdr`: Section headers that define the location and size of `.text`, `.data`, and other segments [elf.h:56-67]().
*   `Elf32_Sym`: Symbol table entries used to identify function boundaries and global variables [elf.h:69-76]().
*   `Elf32_Rel`: Relocation entries (e.g., `R_MIPS_HI16`, `R_MIPS_LO16`) used for linking instructions to addresses [elf.h:78-81]().

### Section Extraction
The recompiler extracts specific sections into global buffers to simulate the guest address space. Key sections include:
*   `.text`: Executable code [recomp.cpp:217-219]().
*   `.rodata`: Read-only data [recomp.cpp:221-223]().
*   `.data` and `.sdata`: Initialized data segments [recomp.cpp:225-227, 236-238]().
*   `.bss` and `.sbss`: Uninitialized data segments (stored as size/vaddr only) [recomp.cpp:229-230, 240-241]().

### MIPS-Specific ELF Types
The recompiler handles MIPS-specific section types and flags:
*   `SHT_MIPS_REGINFO`: Contains register usage masks [elf.h:12, 83-88]().
*   `DT_MIPS_LOCAL_GOTNO`, `DT_MIPS_GOTSYM`: Used for Global Offset Table (GOT) resolution in PIC (Position Independent Code) binaries [elf.h:17-19]().

**Sources:** [elf.h:1-98](), [recomp.cpp:217-241]()

## Instruction Disassembly Pass

After the ELF sections are loaded, the recompiler iterates through the `.text` section. Each 4-byte word is wrapped in an `Insn` object.

### The Insn Class
The `Insn` class acts as a container for the raw instruction and the metadata generated during subsequent analysis passes. It encapsulates a `rabbitizer::InstructionCpu` object [recomp.cpp:80-82]().

Key members of `Insn` include:
*   `instruction`: The `rabbitizer` decoder instance [recomp.cpp:82]().
*   `successors`/`predecessors`: Vectors of `Edge` objects defining the Control Flow Graph (CFG) [recomp.cpp:109-110]().
*   `patched`: A boolean indicating if the instruction has been modified (e.g., converting `LUI`/`ADDIU` pairs into a single `la` pseudo-instruction) [recomp.cpp:89]().
*   `b_livein`/`b_liveout`: Liveness bitmasks for register analysis [recomp.cpp:111-112]().

### The disassemble() Function
The `disassemble()` pass occurs early in the pipeline. It takes the raw 32-bit word and the virtual address (VRAM) to initialize the `rabbitizer` engine [recomp.cpp:116](). 

**ELF to Insn Data Flow**
The following diagram illustrates how the recompiler moves from a raw ELF file to a collection of disassembled `Insn` objects.

Title: ELF to Instruction Object Mapping
```mermaid
graph TD
    subgraph "ELF_Parsing"
        "EHDR[Elf32_Ehdr]" --> "SHDR_Table[Elf32_Shdr[]]"
        "SHDR_Table" --> "Text_Section[.text]"
        "SHDR_Table" --> "Sym_Table[.symtab]"
    end

    subgraph "Disassembly_Pass"
        "Text_Section" -- "4-byte chunks" --> "Word[uint32_t]"
        "Word" --> "Rabbitizer[rabbitizer::InstructionCpu]"
        "Rabbitizer" --> "Insn_Obj[Insn]"
        "Sym_Table" -- "Function Boundaries" --> "Insn_Obj"
    end

    subgraph "Code_Entity_Space"
        "Insn_Obj" --> "insns_vector[std::vector<Insn>]"
        "Insn_Obj" --> "patchInstruction()"
        "Insn_Obj" --> "disassemble()"
    end
```
**Sources:** [recomp.cpp:80-136](), [recomp.cpp:179-202]()

## Rabbitizer Integration

The `rabbitizer` library is the core engine for decoding MIPS instructions. In `recomp.cpp`, it is used to identify instruction types, extract immediate values, and determine branch targets.

### Instruction Patching
During analysis, the recompiler may "patch" instructions to simplify C code generation. For example, a `LUI` and `ADDIU` pair targeting the same address is often collapsed into a `UniqueId_cpu_la` (Load Address) pseudo-instruction [recomp.cpp:61-62, 138-143]().

### Register and Immediate Handling
The `Insn` class provides wrapper methods to interface with `rabbitizer`:
*   `getImmediate()`: Returns the processed immediate value, accounting for patches [recomp.cpp:171-177]().
*   `getAddress()`: Calculates the absolute target address for branches or labels [recomp.cpp:150-164]().

Title: Recompiler and Rabbitizer Interaction
```mermaid
graph LR
    subgraph "recomp.cpp Entities"
        "Insn_Class[class Insn]"
        "Insn_Class" -- "wraps" --> "Rabbitizer_Instr[rabbitizer::InstructionCpu]"
        "Insn_Class" -- "calls" --> "Patch_Func[patchInstruction]"
    end

    subgraph "rabbitizer Library"
        "Rabbitizer_Instr" -- "uses" --> "UniqueId[RabbitizerInstrId]"
        "Rabbitizer_Instr" -- "uses" --> "Descriptor[RabbitizerInstrDescriptor]"
        "Rabbitizer_Instr" -- "provides" --> "Disasm[disassembleInstruction]"
    end

    "Patch_Func" -- "updates" --> "UniqueId"
    "Patch_Func" -- "updates" --> "Descriptor"
```

**Sources:** [recomp.cpp:15-16](), [recomp.cpp:138-177](), [recomp.cpp:179-202]()

---

# Page: Analysis Passes and Control Flow Graph

# Analysis Passes and Control Flow Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The `recomp` engine utilizes a multi-pass analysis pipeline to transform raw MIPS instructions into a structured Control Flow Graph (CFG) and derive the metadata necessary for C code generation. This process involves six distinct passes that handle everything from instruction linking and jump table resolution to liveness analysis and function signature finalization.

## Overview of the Analysis Pipeline

The analysis is performed on a vector of `Insn` objects [recomp.cpp:243](), which encapsulate `rabbitizer::InstructionCpu` [recomp.cpp:82]() and store graph-related metadata like `successors` and `predecessors` [recomp.cpp:109-110]().

### Pass 1: Branch Targets and Instruction Linking
The primary goal of Pass 1 is to identify all possible branch targets and link related instructions, specifically `LUI` and `ADDIU` pairs.

*   **Branch Target Identification:** It iterates through all instructions; if an instruction is a branch [recomp.cpp:159](), its target address is calculated and added to the `label_addresses` set [recomp.cpp:244]().
*   **LUI/ADDIU Linking:** It uses `rabbitizer::RegistersTracker` to track register states and link `LUI` instructions with subsequent `ADDIU`, `LW`, or `SW` instructions that use the same base address.
*   **Jump Table Resolution:** This pass identifies patterns used for switch statements. It detects the `jr` instruction using a register loaded from a table in `.rodata` [recomp.cpp:222](). It determines the `jtbl_addr` and the number of cases (`num_cases`) [recomp.cpp:103-104]().

**Sources:** [recomp.cpp:66-136](), [recomp.cpp:243-244]()

### Pass 2: Function Returns and Patching
Pass 2 refines the function boundaries and applies specific patches to the binary logic.

*   **Return Detection:** It identifies `jr $ra` patterns to populate the `returns` vector in the `Function` struct [recomp.cpp:206]().
*   **xmalloc/xfree Patching:** The recompiler identifies calls to internal IDO memory management functions like `xmalloc` and `xfree`. These are often patched to use the host's memory wrappers [recomp.cpp:138-149]().
*   **Global GOT Handling:** It marks instructions that perform Global Offset Table (GOT) memory operations [recomp.cpp:85]().

**Sources:** [recomp.cpp:80-107](), [recomp.cpp:205-212]()

### Pass 3: CFG Construction
Pass 3 builds the Control Flow Graph by establishing `Edge` relationships between `Insn` objects.

Each `Edge` is assigned an `EdgeType` [recomp.cpp:66-73]():
*   `NORMAL`: Standard sequential or branch-taken flow.
*   `FUNCTION_EXIT`: Flow leading to a return.
*   `FUNCTION_ENTRY`: Flow entering a new subroutine.
*   `FUNCTION_CALL`: A `jal` instruction that skips over the called function's internal graph to the next instruction in the caller.

**CFG Edge Relationships**
| Edge Type | Description |
| :--- | :--- |
| `NORMAL` | Sequential execution or branch target. |
| `FUNCTION_CALL` | Represents the flow from a `jal` to its return address. |
| `EXTERN_FUNCTION_CALL` | Specifically for calls into `extern_functions`. |
| `FUNCTION_POINTER_CALL` | Used for `jalr` where the target is dynamic. |

**Sources:** [recomp.cpp:66-79](), [recomp.cpp:109-110]()

### Pass 4 & 5: Liveness Analysis
These passes track register usage to minimize the number of temporary variables in the generated C code and ensure correctness of register state across basic blocks.

*   **Pass 4 (Forward Liveness):** Tracks which registers are "live" (contain useful values) moving forward through the graph. It populates `f_livein` and `f_liveout` [recomp.cpp:113-114]().
*   **Pass 5 (Backward Liveness):** Tracks register requirements from the end of a function back to the start. It populates `b_livein` and `b_liveout` [recomp.cpp:111-112](). This is critical for identifying which registers must be preserved across function calls.

**Sources:** [recomp.cpp:111-115]()

### Pass 6: Function Signature Finalization
The final analysis pass determines the signature of each function (`nargs` and `nret`).

*   **Argument Counting:** It analyzes the usage of argument registers (`$a0-$a3` or `$f12-$f14`) before they are overwritten [recomp.cpp:208]().
*   **Return Value Detection:** It checks if `$v0` (or `$f0`) is set before the function returns to determine `nret` [recomp.cpp:209-210]().
*   **Function Pointer References:** It marks functions that have their addresses taken (e.g., via `la` to a function label), setting `referenced_by_function_pointer = true` [recomp.cpp:211](). This forces the generation of a trampoline entry.

**Sources:** [recomp.cpp:205-212]()

## Data Flow and Entity Mapping

The following diagrams illustrate how the analysis passes transform data and how code entities interact.

### Analysis Pipeline Flow
Title: Analysis Pass Pipeline and Data Structures
```mermaid
graph TD
    subgraph "Input Space"
        ELF[".text Section Binary"]
    end

    subgraph "Pass 1-3: Structure Discovery"
        P1["Pass 1: Branch Targets & LUI/ADDIU Linking"]
        P2["Pass 2: Return Detection & Patching"]
        P3["Pass 3: CFG Construction"]
    end

    subgraph "Pass 4-6: Data Flow & Signatures"
        P4["Pass 4: Forward Liveness"]
        P5["Pass 5: Backward Liveness"]
        P6["Pass 6: Function Signature Finalization"]
    end

    ELF --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6

    P1 -- "Updates" --> label_addresses["label_addresses (std::set)"]
    P3 -- "Populates" --> successors["Insn::successors (std::vector<Edge>)"]
    P6 -- "Finalizes" --> Function["Function Struct (nargs, nret)"]
```
**Sources:** [recomp.cpp:109-110](), [recomp.cpp:205-212](), [recomp.cpp:243-244]()

### Code Entity Association
Title: Mapping MIPS Concepts to Recomp Classes
```mermaid
graph LR
    subgraph "MIPS Instruction"
        M_INST["32-bit Word"]
    end

    subgraph "Recomp Entity Space"
        C_INSN["Insn Class"]
        C_EDGE["Edge Struct"]
        C_FUNC["Function Struct"]
    end

    subgraph "Rabbitizer Library"
        R_CPU["rabbitizer::InstructionCpu"]
        R_REG["rabbitizer::RegistersTracker"]
    end

    M_INST -- "Decoded by" --> R_CPU
    R_CPU -- "Wrapped by" --> C_INSN
    C_INSN -- "Contains" --> C_EDGE
    C_EDGE -- "Defines" --> E_TYPE["EdgeType Enum"]
    
    R_REG -- "Used in Pass 1 to link" --> C_INSN
    C_INSN -- "Grouped into" --> C_FUNC
```
**Sources:** [recomp.cpp:66-79](), [recomp.cpp:80-136](), [recomp.cpp:205-212]()

## Summary of `Insn` Graph Metadata

The `Insn` struct is the central repository for analysis results for a single instruction.

| Member | Type | Purpose |
| :--- | :--- | :--- |
| `successors` | `vector<Edge>` | Outgoing CFG edges [recomp.cpp:109](). |
| `predecessors` | `vector<Edge>` | Incoming CFG edges [recomp.cpp:110](). |
| `b_livein` / `b_liveout` | `uint64_t` | Bitmask of registers live at entry/exit (Backward) [recomp.cpp:111-112](). |
| `f_livein` / `f_liveout` | `uint64_t` | Bitmask of registers live at entry/exit (Forward) [recomp.cpp:113-114](). |
| `patched_addr` | `uint32_t` | Resolved address for `LUI` pairs or branches [recomp.cpp:91](). |
| `jtbl_addr` | `uint32_t` | Base address of the jump table if `jr` is a switch [recomp.cpp:103](). |

**Sources:** [recomp.cpp:80-136]()

---

# Page: C Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The C code generation stage is the final phase of the `recomp` engine, where the analyzed MIPS instructions and Control Flow Graph (CFG) are emitted as functional C code. This stage transforms MIPS opcodes into C expressions, handles the complexities of MIPS delay slots, manages function calls through a trampoline system, and interfaces with the IRIX emulation layer.

### Emission Pipeline Overview

The emission process is driven by `dump_c()`, which iterates through the analyzed functions and global data to produce a single `.c` file capable of being compiled by a modern host compiler (GCC/Clang).

#### Key Data Structures and Functions
*   `dump_c()`: The entry point for code generation. It emits the file header, global variable declarations, the `extern_functions[]` table, and iterates over all identified functions [recomp.cpp:2598-2715]().
*   `dump_instr()`: The core logic for mapping individual `rabbitizer` instructions to C code strings [recomp.cpp:1688-2510]().
*   `extern_functions[]`: A table mapping MIPS function addresses to host-side wrapper functions for libc emulation [recomp.cpp:2614-2632]().

### Instruction Mapping (dump_instr)

The `dump_instr()` function translates MIPS instructions into C statements that manipulate a virtualized CPU state (registers `at`, `v0-v1`, `a0-a3`, etc.).

#### Arithmetic and Logical Operations
Most MIPS instructions map directly to C operators. For example:
*   `ADDU`: `rd = rs + rt;`
*   `SUBU`: `rd = rs - rt;`
*   `AND`/`OR`/`XOR`: Bitwise operators `&`, `|`, `^`.
*   `SLL`/`SRL`: Shift operators `<<`, `>>`.

#### Memory Access
Memory operations utilize the `MEM_U32`, `MEM_U16`, and `MEM_U8` macros from `helpers.h` to handle guest-to-host address translation and byte-swapping [recomp.cpp:1894-1925]().

| MIPS Instruction | C Translation Example |
| :--- | :--- |
| `LW rt, imm(rs)` | `rt = MEM_U32(rs + imm);` |
| `SW rt, imm(rs)` | `MEM_U32(rs + imm) = rt;` |
| `LBU rt, imm(rs)` | `rt = MEM_U8(rs + imm);` |

#### Floating Point Operations
Floating point instructions use the `f0` through `f31` `FloatReg` unions defined in `header.h` [header.h:21-53](). These unions allow accessing registers as either 32-bit floats (`.f32`) or 64-bit doubles (`.f64`).

### Control Flow and Branching

The recompiler translates MIPS branches into C `if` statements and `goto` labels. Because MIPS uses delay slots (the instruction after a branch executes before the branch takes effect), the recompiler must carefully order the emitted code.

#### Conditional Branches
For a branch like `BEQ rs, rt, label`, the recompiler:
1.  Identifies the delay slot instruction.
2.  Emits the delay slot instruction.
3.  Emits the conditional jump: `if (rs == rt) goto label;` [recomp.cpp:2415-2425]().

#### Function Calls (JAL/JALR)
Function calls are handled differently depending on whether the target is known at recompile-time:
*   **Direct JAL**: Emits a direct call to the recompiled C function [recomp.cpp:2476-2484]().
*   **Indirect JALR**: Uses the `fptr_trampoline` switch to resolve the destination address at runtime [recomp.cpp:2486-2501]().

### The Trampoline and External Functions

To support indirect calls (function pointers) and calls to emulated libc functions, the recompiler generates a central "trampoline" and an external function table.

#### extern_functions Table
The `extern_functions[]` table contains entries for every libc function used by the original binary. Each entry maps a guest MIPS address to a `wrapper_*` function in `libc_impl.c` [recomp.cpp:2614-2632]().

#### fptr_trampoline
The `fptr_trampoline` is a large `switch` statement generated at the end of the C file. It takes a MIPS address as input and:
1.  Checks if the address matches a known recompiled function.
2.  Checks if the address matches an entry in `extern_functions[]`.
3.  Dispatches the call to the appropriate C function [recomp.cpp:2634-2675]().

### System Architecture Diagram

The following diagram illustrates the relationship between the MIPS instructions, the `dump_instr` logic, and the resulting C code structure.

**MIPS to C Translation Flow**
```mermaid
graph TD
    subgraph "MIPS Instruction Space"
        MIPS_JAL["JAL 0x400500"]
        MIPS_DS["ADDIU a0, zero, 1 (Delay Slot)"]
        MIPS_LW["LW v0, 0(a0)"]
    end

    subgraph "recomp.cpp Logic"
        DUMP["dump_instr()"]
        SUCC["Successor Analysis"]
    end

    subgraph "Generated C Space"
        C_DS["a0 = 0 + 1;"]
        C_CALL["fn_400500();"]
        C_LW["v0 = MEM_U32(a0);"]
    end

    MIPS_JAL --> DUMP
    MIPS_DS --> DUMP
    DUMP --> C_DS
    DUMP --> C_CALL
    MIPS_LW --> DUMP
    DUMP --> C_LW
```
**Sources:** [recomp.cpp:1688-2510](), [recomp.cpp:2598-2715]()

### The run() Entry Point

The recompiler generates a `run()` function that acts as the entry point for the recompiled binary. This function:
1.  Sets up the initial MIPS register state (e.g., `sp`, `gp`).
2.  Initializes guest memory using `mmap_initial_data_range()`.
3.  Calls the recompiled `main` function.
4.  Handles the return value and program termination [recomp.cpp:2677-2713]().

**Code Entity Association**
```mermaid
graph LR
    subgraph "Code Entities"
        RECOMP_MAIN["recomp.cpp: main()"]
        DUMP_C["recomp.cpp: dump_c()"]
        DUMP_INSTR["recomp.cpp: dump_instr()"]
        LIBC_IMPL["libc_impl.c"]
        HELPERS["helpers.h"]
    end

    subgraph "Output Components"
        EXTERN_TAB["extern_functions[]"]
        TRAMPOLINE["fptr_trampoline()"]
        RUN_ENTRY["run() entrypoint"]
        MEM_MACROS["MEM_U32 / MEM_S16"]
    end

    RECOMP_MAIN -- "calls" --> DUMP_C
    DUMP_C -- "emits" --> EXTERN_TAB
    DUMP_C -- "emits" --> TRAMPOLINE
    DUMP_C -- "emits" --> RUN_ENTRY
    DUMP_C -- "calls" --> DUMP_INSTR
    DUMP_INSTR -- "references" --> HELPERS
    EXTERN_TAB -- "links to" --> LIBC_IMPL
```
**Sources:** [recomp.cpp:2598-2715](), [header.h:8-9](), [libc_impl.h:1-20]()

### Summary of Instruction Translation

| Category | Implementation Detail | Source Reference |
| :--- | :--- | :--- |
| **GPR Handling** | Uses global `uint32_t` variables `at`, `v0`, etc. | [recomp.cpp:1695-1710]() |
| **Delay Slots** | Delay slot instruction is emitted *before* the branch/jump. | [recomp.cpp:2415-2430]() |
| **Relocations** | Uses `patched_addr` or `linked_value` from analysis passes. | [recomp.cpp:1715-1740]() |
| **Jump Tables** | Emitted as a `switch(index_reg)` with `goto` targets. | [recomp.cpp:2512-2540]() |
| **Entry Point** | `run(int argc, char** argv)` sets up stack and calls `main`. | [recomp.cpp:2677-2713]() |

**Sources:** [recomp.cpp:1688-2715](), [header.h:1-55]()

---

# Page: IRIX Emulation Layer

# IRIX Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers.h](helpers.h)
- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



The IRIX Emulation Layer provides a compatibility environment that allows recompiled MIPS binaries to execute on modern host operating systems. Since the original IDO toolchain was built for IRIX, it relies on specific MIPS-ABI behaviors, IRIX-specific `libc` structures, and a big-endian memory model. This layer, primarily implemented in `libc_impl.c` and `libc_impl.h`, intercepts guest system calls and library function calls, translating them into equivalent host operations while maintaining the guest's internal state.

### System Architecture Overview

The emulation layer acts as a bridge between the recompiled code (which expects a MIPS/IRIX environment) and the host system. It manages a dedicated guest memory region and provides "wrapper" functions that simulate the IRIX C library.

**Emulation Bridge Logic**
```mermaid
graph TD
    subgraph "Guest Space (MIPS/IRIX)"
        A["Recompiled Code"] -- "JAL to libc" --> B["extern_functions[]"]
        C["Guest Stack/Heap"]
        D["FILE_irix / irix_stat"]
    end

    subgraph "Emulation Layer (libc_impl.c)"
        B --> E["wrapper_functions"]
        E -- "Byte-swap / Path Map" --> F["Host Logic"]
        F -- "Update Guest State" --> C
    end

    subgraph "Host Space"
        F --> G["Native libc / System Calls"]
    end
```
Sources: [libc_impl.c:40-42](), [libc_impl.h:12-13]()

---

### Guest Memory Model and Initialization

The guest operates within a fixed 512MB memory region starting at `MEM_REGION_START` (`0xfb00000`) [libc_impl.c:57-58](). This region is reserved using `mmap` to ensure that guest pointers (which are 32-bit) remain valid and isolated from the host's own memory space.

Key components of this model include:
*   **Initialization**: The `setup_libc_data` function populates the guest memory with essential IRIX data structures, such as the `ctype` table and standard I/O buffers [libc_impl.c:17-18]().
*   **Byte Swapping**: To handle the big-endian nature of the original binaries on little-endian hosts, the system uses XOR-based address transformation macros (`MEM_U8`, `MEM_U16`, etc.) defined in `helpers.h` [helpers.h:6-13]().

For details on the memory layout and initialization sequence, see **[Guest Memory Model and Initialization](#4.1)**.

---

### Memory Management Wrappers

The recompiled binaries cannot use the host's `malloc` directly because they require memory addresses within the 32-bit guest range. `libc_impl.c` implements a custom bin-based allocator that manages the guest heap.

*   **`wrapper_malloc`**: Allocates memory from the guest region, using power-of-two bins for efficiency [libc_impl.h:20]().
*   **`wrapper_sbrk`**: Manages the guest program break, allowing the guest to expand its heap space [libc_impl.h:19]().
*   **Internal Tracking**: Uses an 8-byte block header to track allocation sizes within the guest memory [libc_impl.c:106-110]().

For details on the guest allocator implementation, see **[Memory Management Wrappers](#4.2)**.

---

### File I/O and System Call Wrappers

IRIX uses a specific layout for the `FILE` structure (`struct FILE_irix`) that differs from modern implementations [libc_impl.c:134-141](). The emulation layer provides wrappers that synchronize these guest structures with host file descriptors.

**I/O Translation Flow**
| Guest Entity | Host Entity | Translation Mechanism |
| :--- | :--- | :--- |
| `FILE_irix` | `FILE*` | `wrapper_fopen` maps guest pointers to host handles [libc_impl.h:63]() |
| `/usr/include` | `USR_INCLUDE` | Path redirection via `usr_include_redirect` [libc_impl.c:205]() |
| `irix_stat` | `struct stat` | Field-by-field copy in `wrapper_stat` [libc_impl.h:55]() |

The layer also handles process control, including `fork` and `signal` handling, using a trampoline system to bridge host signals back into recompiled guest functions [libc_impl.c:143-150]().

For details on I/O and system calls, see **[File I/O and System Call Wrappers](#4.3)**.

---

### String, Math, and Variadic Wrappers

Because MIPS passes variadic arguments differently than modern x86_64 or ARM64 ABIs, the emulation layer includes a custom `_mprintf` engine [libc_impl.h:27](). This engine manually parses the guest stack (pointed to by the guest `sp` register) to extract arguments according to MIPS calling conventions.

*   **String Functions**: Wrappers like `wrapper_strtok` maintain internal state at fixed guest addresses (`STRTOK_DATA_ADDR`) to match IRIX behavior [libc_impl.c:107]().
*   **Math**: Provides 64-bit arithmetic helpers (`__ll_mul`, `__ll_div`) that the recompiled code calls to perform long-long operations [libc_impl.h:121-122]().

For details on string manipulation and MIPS-ABI-aware variadics, see **[String, Math, and Variadic Wrappers](#4.4)**.

---
Sources: [libc_impl.c:1-150](), [libc_impl.h:1-125](), [helpers.h:1-14]()

---

# Page: Guest Memory Model and Initialization

# Guest Memory Model and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers.h](helpers.h)
- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



This page describes the guest address space layout, memory management primitives, and the initialization sequence used by the recompiled IDO binaries. The system emulates a 32-bit MIPS IRIX environment within a 64-bit host process by reserving a specific virtual address range and implementing a byte-swapping scheme to handle endianness differences.

## Address Space Layout

The recompiler emulates a flat 32-bit address space. To simplify pointer arithmetic, the recompiler reserves a large contiguous block of memory on the host that corresponds to the guest's virtual memory.

*   **MEM_REGION_START**: The guest address space begins at `0xfb00000` [libc_impl.c:57-57]().
*   **MEM_REGION_SIZE**: A total of 512MB (`512 * 1024 * 1024`) is reserved for the guest [libc_impl.c:58-58]().
*   **Guest-to-Host Mapping**: Guest addresses are used as offsets into a base pointer `uint8_t *mem`.

### Memory Initialization Flow

The initialization process follows a strict sequence to ensure the guest environment (libc variables, heap, and stack) is prepared before the recompiled code executes.

| Function | Responsibility |
| :--- | :--- |
| `main()` | The host entry point. Detects page size, allocates the 512MB region, and calls the guest `run()` [libc_impl.c:310-310](). |
| `mmap_initial_data_range()` | Maps specific segments (like `.data` or `.rodata`) from the host into the guest address space using `MAP_FIXED` [libc_impl.c:286-300](). |
| `setup_libc_data()` | Initializes IRIX-specific libc structures, such as `errno`, `ctype` tables, and `_iob` (standard streams) [libc_impl.c:368-368](). |
| `final_cleanup()` | Flushes all open guest file streams and frees allocated host resources [libc_impl.c:1010-1010](). |

### Guest Memory Allocation Diagram
This diagram illustrates how the host process sets up the `mem` buffer to host the guest's virtual segments.

```mermaid
graph TD
    subgraph "Host Process Address Space"
        HOST_MEM["mem (Pointer to 512MB Reservation)"]
        MMAP["mmap(MEM_REGION_START, 512MB, PROT_NONE)"]
    end

    subgraph "Guest Address Space (0x0FB00000 - 0x2FB00000)"
        direction TB
        LIBC["LIBC_ADDR (libc internal data)"]
        DATA[".data / .rodata (via mmap_initial_data_range)"]
        HEAP["Heap (via wrapper_sbrk)"]
        STACK["Stack (Top of Region)"]
    end

    HOST_MEM -->|Points To| MMAP
    MMAP --> LIBC
    MMAP --> DATA
    MMAP --> HEAP
    MMAP --> STACK

    style HOST_MEM stroke-dasharray: 5 5
```
Sources: [libc_impl.c:57-59](), [libc_impl.c:286-300](), [libc_impl.c:368-380]()

## Memory Access and Byte Swapping

The original IDO binaries are Big-Endian MIPS, while most modern host platforms (x86_64, ARM64) are Little-Endian. Instead of swapping bytes on every register load/store, the recompiler uses an **XOR-based byte-swapping scheme** for sub-word accesses. This allows 32-bit words to be accessed naturally while maintaining correct byte-addressing logic.

### Accessor Macros
The following macros in `helpers.h` handle memory access:

*   **`MEM_U32(a)`**: Directly accesses a 32-bit word [helpers.h:8-8]().
*   **`MEM_U16(a)`**: Accesses a 16-bit halfword using `(a ^ 2)` to account for Big-Endian alignment [helpers.h:10-10]().
*   **`MEM_U8(a)`**: Accesses a byte using `(a ^ 3)` [helpers.h:12-12]().
*   **`MEM_F64(a)`**: Uses `double_from_memory` to handle 64-bit floating point values [helpers.h:6-6]().

### Byte Mapping Logic
| Guest Address Offset | Big Endian Byte (Original) | Little Endian Byte (Host) | Access Formula |
| :--- | :--- | :--- | :--- |
| `+0` | Byte 0 | Byte 3 | `addr ^ 3` |
| `+1` | Byte 1 | Byte 2 | `addr ^ 3` |
| `+2` | Byte 2 | Byte 1 | `addr ^ 3` |
| `+3` | Byte 3 | Byte 0 | `addr ^ 3` |

Sources: [helpers.h:6-13]()

## Initialization Functions

### `mmap_initial_data_range`
This function is used to load the static segments of the original IDO binaries into the guest memory region. It calculates the page-aligned boundaries and uses `mprotect` to set appropriate permissions (Read/Write).

*   **Implementation**: It takes a host pointer `mem`, a `start` guest address, and an `end` guest address [libc_impl.h:16-16]().
*   **Memory Protection**: It ensures the range is readable and writable by calling `mprotect` on the host-mapped pages [libc_impl.c:295-298]().

### `setup_libc_data`
Since the recompiled code expects standard IRIX libc globals to exist at fixed addresses, `setup_libc_data` manually populates these locations.

*   **`ctype` table**: Copies the IRIX character type classification table to `CTYPE_ADDR` [libc_impl.c:382-384]().
*   **Standard Streams (`_iob`)**: Initializes the `FILE_irix` structures for `stdin`, `stdout`, and `stderr` [libc_impl.c:386-398]().
*   **Environment Variables**: Sets up the guest `optarg`, `optind`, and `opterr` pointers used by `getopt` [libc_impl.c:401-404]().

### Code-to-Entity Mapping: Initialization Sequence
This diagram maps the initialization functions to their specific roles in setting up the guest environment.

```mermaid
sequenceDiagram
    participant M as main [libc_impl.c]
    participant MM as mmap_initial_data_range [libc_impl.c]
    participant SL as setup_libc_data [libc_impl.c]
    participant R as run [Generated C Code]

    M->>M: Determine g_Pagesize
    M->>M: mmap(MEM_REGION_START, 512MB)
    M->>MM: Map .data and .rodata segments
    MM-->>M: PROT_READ | PROT_WRITE
    M->>SL: Initialize IRIX libc globals
    SL->>SL: Copy ctype table to CTYPE_ADDR
    SL->>SL: Setup STDIN/OUT/ERR at IOB_ADDR
    M->>R: Execute guest entry point
```
Sources: [libc_impl.c:286-300](), [libc_impl.c:368-406](), [libc_impl.c:310-340]()

## Host Platform Considerations

The memory model includes platform-specific logic to handle differences in page sizes and memory protection:

1.  **Page Size**: On ARM64 Linux and Cygwin, the page size is determined at runtime via `sysconf(_SC_PAGESIZE)` and stored in `g_Pagesize` [libc_impl.c:214-215]().
2.  **Memory Allocation**: The system uses `mmap` with `MAP_PRIVATE | MAP_ANONYMOUS` to reserve the 512MB block. On Windows (Cygwin), it uses `VirtualAlloc` via the `mmap` emulation layer [libc_impl.c:286-300]().
3.  **Address Constraints**: The `MEM_REGION_START` (0xfb00000) is chosen to avoid conflicts with standard host load addresses while remaining within the 32-bit range for MIPS compatibility.

Sources: [libc_impl.c:57-58](), [libc_impl.c:210-215](), [libc_impl.c:286-300]()

---

# Page: Memory Management Wrappers

# Memory Management Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



The IRIX emulation layer in `ido-static-recomp` implements a custom memory management system to handle guest allocations within the reserved 512MB guest address space. This system avoids conflicts with the host's native `malloc` and ensures that guest pointers remain within the range expected by the recompiled MIPS code.

## Guest Program Break (sbrk)

The foundation of the guest memory allocation is `wrapper_sbrk`. It manages a virtual "program break" (`cur_sbrk`) which marks the end of the data segment in the guest address space.

*   **Initialization**: `cur_sbrk` is initialized during the setup phase to the end of the loaded ELF data/bss sections [libc_impl.c:152]().
*   **Expansion**: When `wrapper_sbrk` is called with a positive increment, it returns the current break and increments `cur_sbrk` by the requested amount [libc_impl.c:231-237]().
*   **Memory Provisioning**: If the increment is positive, the function uses `mmap` with `MAP_FIXED` to ensure the host physical memory is mapped to the requested guest virtual address range [libc_impl.c:235]().

Sources: [libc_impl.c:152](), [libc_impl.c:231-237]()

## Bin-Based Malloc Allocator

The `wrapper_malloc` function implements a power-of-two binning strategy to manage memory efficiently and minimize fragmentation within the guest heap.

### Block Header Format
Every allocated block is preceded by an 8-byte header (hidden from the guest program).
*   **Size Field (4 bytes)**: Stores the size of the block.
*   **Next Pointer (4 bytes)**: Used when the block is in a free list (bin) to point to the next available block of the same size.

### Allocation Strategy
1.  **Bin Selection**: Requested sizes are rounded up to the nearest power of two (minimum 8 bytes).
2.  **Free List Check**: The allocator checks the corresponding bin in `MALLOC_BINS_ADDR` [libc_impl.c:106](). If a block is available, it is unlinked and returned.
3.  **Chunk Carving**: If the bin is empty, the allocator carves a new block from a larger 64KB "chunk" obtained via `wrapper_sbrk`.
4.  **Sbrk Fallback**: If the current 64KB chunk is exhausted, a new one is requested [libc_impl.c:266-268]().

### Allocator Entities and Flow
The following diagram illustrates the relationship between the guest request and the internal binning logic.

**Figure 1: Allocation Logic Flow**
```mermaid
graph TD
    A["wrapper_malloc(size)"] --> B{"size <= 0?"}
    B -- "Yes" --> C["Return 0"]
    B -- "No" --> D["Round size to Power of 2"]
    D --> E["Calculate bin_index"]
    E --> F{"Bin[bin_index] empty?"}
    F -- "No" --> G["Pop block from Bin list"]
    F -- "Yes" --> H{"64KB Chunk exhausted?"}
    H -- "Yes" --> I["wrapper_sbrk(64KB)"]
    H -- "No" --> J["Carve block from Chunk"]
    G --> K["Return guest_addr"]
    J --> K
    I --> J
```
Sources: [libc_impl.c:106](), [libc_impl.c:242-278](), [libc_impl.h:20]()

## Free and Realloc Wrappers

### wrapper_free
When `wrapper_free` is called with a guest address, it retrieves the size from the 8-byte header immediately preceding the pointer. It then calculates the appropriate bin and prepends the block to that bin's free list [libc_impl.c:303-315]().

### wrapper_realloc
`wrapper_realloc` handles resizing existing guest allocations:
1.  If the new size is smaller or fits within the same power-of-two bin, it may return the same pointer [libc_impl.c:328-330]().
2.  Otherwise, it calls `wrapper_malloc` for a new block, performs a `memcpy` of the old data, and calls `wrapper_free` on the old pointer [libc_impl.c:332-336]().

### wrapper_calloc
`wrapper_calloc` is a wrapper around `wrapper_malloc` that calculates the total size (`num * size`) and zeros the allocated memory using `wrapper_memset` before returning [libc_impl.c:280-288]().

**Figure 2: Memory Management Code Entities**
```mermaid
graph LR
    subgraph "Public API (libc_impl.h)"
        M["wrapper_malloc"]
        F["wrapper_free"]
        R["wrapper_realloc"]
        C["wrapper_calloc"]
        S["wrapper_sbrk"]
    end

    subgraph "Internal State (libc_impl.c)"
        BINS["MALLOC_BINS_ADDR"]
        SBRK_VAL["cur_sbrk"]
        MEM["uint8_t* mem"]
    end

    M --> BINS
    F --> BINS
    R --> M
    R --> F
    C --> M
    M --> S
    S --> SBRK_VAL
```
Sources: [libc_impl.c:280-338](), [libc_impl.h:19-22](), [libc_impl.h:28]()

## Implementation Details

| Feature | Specification |
| :--- | :--- |
| **Minimum Alignment** | 8 bytes [libc_impl.c:248]() |
| **Bin Count** | 30 bins (covering up to $2^{30}$ bytes) [libc_impl.c:107]() |
| **Header Size** | 8 bytes (Internal to allocator) [libc_impl.c:266]() |
| **Chunk Size** | 65,536 bytes (64KB) [libc_impl.c:266]() |
| **Metadata Location** | `custom_libc_data_addr` [libc_impl.c:106]() |

The `MALLOC_BINS_ADDR` is located within a custom data region initialized by `setup_libc_data` [libc_impl.c:154](). This ensures that even the allocator's own metadata resides within the guest-accessible memory map, mimicking the behavior of the original IRIX `libc`.

Sources: [libc_impl.c:106-110](), [libc_impl.c:154](), [libc_impl.c:248-266]()

---

# Page: File I/O and System Call Wrappers

# File I/O and System Call Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



This page details the emulation of IRIX system calls and standard C library I/O functions. Because the recompiled IDO binaries expect IRIX-specific data structures (such as `FILE` and `stat`) and behavior (path conventions), the emulation layer in `libc_impl.c` provides wrappers that translate between the guest MIPS environment and the host system.

## IRIX FILE Structure Emulation

The IRIX `FILE` structure differs significantly from modern glibc or MSVC implementations. The recompiled code accesses fields like `_cnt` and `_ptr` directly via MIPS instructions. To support this, `ido-static-recomp` defines a `FILE_irix` structure that matches the memory layout expected by the original IDO binaries.

### Structure Definition
The `FILE_irix` structure is defined to ensure that direct member access from the recompiled code maps to the correct offsets in guest memory [libc_impl.c:134-141]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `_cnt` | `int` | Number of characters available in the buffer. |
| `_ptr_addr` | `uint32_t` | Guest address pointer to the next character in the buffer. |
| `_base_addr` | `uint32_t` | Guest address of the start of the buffer. |
| `_file` | `uint8_t` | The file descriptor associated with the stream. |
| `_flag` | `uint8_t` | Status flags (e.g., `_IOREAD`, `_IOWRT`, `_IOEOF`). |

### Standard Streams
The emulation layer maps the standard IRIX streams (`stdin`, `stdout`, `stderr`) to fixed guest addresses based on the IDO version being run (5.3, 7.1, or 7.2) [libc_impl.c:60-104]().

**Sources:** [libc_impl.c:60-104](), [libc_impl.c:134-141]()

## Path Redirection and Flag Translation

The `wrapper_open` function serves as the primary entry point for file descriptor-based I/O. It performs two critical tasks: path redirection and flag translation.

### Path Redirection
Legacy IRIX paths (e.g., `/usr/include`, `/usr/lib`) are redirected to host-specific directories using the `apply_redirection` helper [libc_impl.c:223-247](). This allows the compiler to find headers and libraries on the host filesystem without modifying the recompiled binary's logic.

### Flag Translation
IRIX file flags (e.g., `O_RDONLY`, `O_CREAT`) often have different numerical values than host systems (especially on non-Linux platforms). `wrapper_open` translates these guest constants into host-compatible `fcntl` flags [libc_impl.c:470-500]().

**Data Flow: Open System Call**
"Guest Code" calls `wrapper_open` with a MIPS address for the path. The wrapper resolves the path and flags before invoking the host's `open`.

```mermaid
graph TD
    subgraph "Guest Space"
        A["MIPS jal wrapper_open"] -- "path_addr, flags, mode" --> B["wrapper_open"]
    end
    
    subgraph "libc_impl.c Logic"
        B --> C["apply_redirection()"]
        B --> D["Translate IRIX Flags to Host"]
        C --> E["Host Path String"]
    end
    
    subgraph "Host OS"
        E --> F["open(host_path, host_flags, mode)"]
        D --> F
        F -- "fd" --> G["Return to Guest"]
    end
```
**Sources:** [libc_impl.c:223-247](), [libc_impl.c:467-505](), [libc_impl.h:30]()

## Buffered I/O Wrappers

Functions like `fopen`, `fread`, and `fwrite` manage the `FILE_irix` structures. 

### fopen and fclose
`wrapper_fopen` allocates a `FILE_irix` structure within the guest memory and associates it with a host file pointer [libc_impl.c:755-797](). It initializes the `_flag` and `_file` fields to allow the recompiled code to perform its own buffered checks. `wrapper_fclose` synchronizes the state and releases the host resource [libc_impl.c:812-828]().

### Low-level Buffer Management
When the guest code exhausts a buffer, it calls `__filbuf` (for reading) or `__flsbuf` (for writing).
*   **`wrapper___filbuf`**: Fills the buffer at `_base_addr` from the host file descriptor and resets `_cnt` and `_ptr_addr` [libc_impl.c:1010-1053]().
*   **`wrapper___flsbuf`**: Flushes the current buffer to the host and prepares it for new data [libc_impl.c:1055-1107]().

**Sources:** [libc_impl.c:755-797](), [libc_impl.c:812-828](), [libc_impl.c:1010-1107](), [libc_impl.h:108-109]()

## Stat and Filesystem Metadata

The `stat` and `fstat` system calls require translating the IRIX `stat` structure layout to the host's layout.

### irix_stat Layout
The emulation uses a specific `struct stat_irix` [libc_impl.c:303-319]() to ensure the recompiled MIPS code reads fields like `st_size` and `st_mtime` at the expected offsets.

| IRIX Field | Host Source |
| :--- | :--- |
| `st_dev` | `host_stat.st_dev` |
| `st_ino` | `host_stat.st_ino` |
| `st_size` | `host_stat.st_size` |
| `st_mtime` | `host_stat.st_mtime` |

`wrapper_stat` and `wrapper_fstat` perform the host call, then manually pack the results into the guest memory buffer [libc_impl.c:321-365]().

**Sources:** [libc_impl.c:303-319](), [libc_impl.c:321-365](), [libc_impl.h:54-55]()

## Process Control and Signals

IDO components often use `fork`, `exec`, and `signal` for process management and error handling.

### Fork and Execv
*   **`wrapper_fork`**: A direct wrapper around the host `fork()` [libc_impl.c:1225-1227]().
*   **`wrapper_execv`**: Translates the guest path and argument array (a list of MIPS pointers) into a host-compatible `char**` before calling the host `execv` [libc_impl.c:1229-1250]().

### Signal Handling and Trampolines
Signal handling is complex because the host OS delivers signals to a host C function, but the IDO binary provides a MIPS function pointer as a handler.
1.  **`wrapper_signal`**: Registers a host-side handler (`signal_handler_wrapper`) and stores the guest's MIPS handler address in `signal_context` [libc_impl.c:1159-1188]().
2.  **`fptr_trampoline`**: When a signal occurs, the host handler uses a `fptr_trampoline` [libc_impl.h:12-13]() to jump back into the recompiled code's execution loop at the handler's address [libc_impl.c:1130-1153]().

**Entity Mapping: Signal Handling**

```mermaid
graph LR
    subgraph "Host OS"
        Sig["OS Signal (e.g. SIGINT)"] --> HHandler["signal_handler_wrapper"]
    end
    
    subgraph "Emulation Layer (libc_impl.c)"
        HHandler --> SCtxt["signal_context"]
        SCtxt -- "fp_dest" --> Tramp["fptr_trampoline"]
    end
    
    subgraph "Recompiled Binary"
        Tramp -- "Jump to Guest Addr" --> GHandler["MIPS Signal Handler"]
    end
```

**Sources:** [libc_impl.c:1130-1188](), [libc_impl.c:1225-1250](), [libc_impl.h:12-13]()

---

# Page: String, Math, and Variadic Wrappers

# String, Math, and Variadic Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)

</details>



This page documents the emulation of MIPS-specific variadic functions, string operations with guest-memory awareness, mathematical routines (including 64-bit arithmetic), and C++ runtime support. These wrappers bridge the gap between the guest IDO binaries' expectations and the host environment's capabilities.

## Variadic Printf Engine (`_mprintf`)

The recompiled IDO binaries utilize variadic functions like `printf`, `sprintf`, and `fprintf`. Because these functions in the guest code follow the MIPS O32 ABI (where arguments are passed in registers `$a0-$a3` and then on the stack), a standard host `printf` cannot be used directly.

### MIPS-ABI Aware Printf Implementation
The core engine is `_mprintf`, which manually parses the format string and extracts arguments from the guest stack pointer (`sp`) or argument registers.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `wrapper_printf` | Guest `printf` | Uses `sp + 4` as the start of the variadic arguments [libc_impl.c:2660-2665](). |
| `wrapper_sprintf` | Guest `sprintf` | Writes to a guest memory address [libc_impl.c:2667-2675](). |
| `wrapper_fprintf` | Guest `fprintf` | Directs output to an emulated `FILE_irix` [libc_impl.c:2677-2683](). |
| `_mprintf` | Core Engine | Iterates through format specifiers and pulls data from guest memory [libc_impl.c:2516-2658](). |

### Data Flow for Variadic Wrappers
The following diagram illustrates how a guest call to `printf` is intercepted and processed by the wrapper using the guest stack pointer.

**Variadic Argument Extraction Flow**
```mermaid
graph TD
    subgraph "Guest Space"
        G_CALL["jal printf"]
        G_SP["$sp (Stack Pointer)"]
        G_FMT["Format String Address"]
    end

    subgraph "Host Wrapper (libc_impl.c)"
        W_PR["wrapper_printf"]
        M_PR["_mprintf"]
        ARG_EXT["Argument Extraction (MEM_U32)"]
    end

    G_CALL --> W_PR
    G_SP -.-> W_PR
    W_PR --> M_PR
    M_PR -- "Loop Format String" --> ARG_EXT
    ARG_EXT -- "Read sp+4, sp+8..." --> G_SP
    M_PR --> HOST_OUT["vfprintf / vsnprintf"]
```
Sources: [libc_impl.c:2516-2683](), [libc_impl.h:23-27]()

## String and Memory Wrappers

String wrappers must account for the fact that strings reside in guest memory (addressed via 32-bit pointers) and may need to be copied to the host for processing or handled byte-by-byte to respect the guest's memory layout.

### `wrapper_strtok` and `STRTOK_DATA_ADDR`
Standard `strtok` maintains internal state. To ensure consistency for the recompiled guest, `wrapper_strtok` uses a fixed address in the guest's custom libc data region to store the "last" pointer.
*   **Storage**: `STRTOK_DATA_ADDR` is defined as an offset from `MALLOC_BINS_ADDR` [libc_impl.c:107]().
*   **Logic**: The wrapper reads the saved pointer from `MEM_U32(STRTOK_DATA_ADDR)`, performs the tokenization, and writes the updated pointer back [libc_impl.c:2276-2331]().

### `wrapper_qsort` and Callbacks
The SGI IRIX `qsort` implementation requires a function pointer for comparisons.
*   **Implementation**: `wrapper_qsort` takes a `fp_dest` (guest address of the comparison function) and a `fptr_trampoline` [libc_impl.c:2860-2882]().
*   **Callback**: Inside the host `qsort`, a helper function calls the trampoline to execute the guest's comparison logic.

Sources: [libc_impl.c:107-110](), [libc_impl.c:2276-2331](), [libc_impl.c:2860-2882]()

## Math and 64-bit Arithmetic

Since MIPS III/IV (used by IDO) supports 64-bit integers but the recompiler targets 32-bit environments or specific C types, several wrappers handle long-long arithmetic and floating-point conversions.

### 64-bit Arithmetic Wrappers
These functions emulate MIPS instructions or compiler intrinsics for 64-bit math:
*   `wrapper___ll_mul`: 64-bit multiplication [libc_impl.c:2926-2928]().
*   `wrapper___ll_div`: Signed 64-bit division [libc_impl.c:2930-2932]().
*   `wrapper___ull_div`: Unsigned 64-bit division [libc_impl.c:2938-2940]().
*   `wrapper___ll_mod` / `wrapper___ull_mod`: Remainder operations [libc_impl.c:2934-2944]().

### Floating Point: `FloatReg`
To handle MIPS floating-point register access (where a 64-bit double might be accessed as two 32-bit words), the `FloatReg` union is used.

```c
union FloatReg {
    float f[2];
    uint32_t w[2];
};
```
[libc_impl.h:6-10]()

**Math Entity Mapping**
```mermaid
graph LR
    subgraph "MIPS Instruction / Intrinsic"
        M_MUL["__ll_mul"]
        M_DIV["__ll_div"]
        M_SQRT["sqrt.d"]
    end

    subgraph "Wrapper Entity (libc_impl.c)"
        W_MUL["wrapper___ll_mul"]
        W_DIV["wrapper___ll_div"]
        W_SQRT["wrapper_sqrt"]
    end

    M_MUL --> W_MUL
    M_DIV --> W_DIV
    M_SQRT --> W_SQRT
    
    W_MUL -- "C Cast" --> H_MUL["(uint64_t)a * b"]
    W_SQRT -- "Host Math" --> H_SQRT["sqrt()"]
```
Sources: [libc_impl.c:2926-2944](), [libc_impl.h:6-10](), [libc_impl.h:121-125]()

## C++ Runtime Wrappers

The IDO toolchain (specifically `cfe` and `edgcpfe`) includes C++ support, requiring wrappers for memory allocation and name mangling.

### Operator New and Delete
The wrappers for `__nw__FUi` (operator new) and `__dl__FPv` (operator delete) map directly to the guest memory manager.
*   **`wrapper___nw__FUi`**: Calls `wrapper_malloc` to allocate memory in the guest heap [libc_impl.c:3036-3038]().
*   **`wrapper___dl__FPv`**: Calls `wrapper_free` to release guest memory [libc_impl.c:3040-3042]().

### C++ Exception and Vector Helpers
*   `wrapper___vec_new`: Handles array allocation for C++ objects [libc_impl.c:3044-3046]().
*   `wrapper___vec_delete`: Handles array deallocation [libc_impl.c:3048-3050]().
*   `wrapper___pure_virtual_called`: A stub for pure virtual function errors [libc_impl.c:3052-3055]().

Sources: [libc_impl.c:3036-3055](), [libc_impl.h:134-138]()

---

# Page: rabbitizer: MIPS Instruction Decoder

# rabbitizer: MIPS Instruction Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The `ido-static-recomp` project utilizes the **rabbitizer** library to handle the complexities of MIPS instruction decoding and analysis. Rabbitizer provides the foundational data structures used by `recomp.cpp` to transform raw 32-bit words from IDO ELF binaries into a rich, queryable instruction model.

## Overview

Rabbitizer is integrated into the toolchain as a submodule located in `tools/rabbitizer/`. It serves as the primary engine for:
1.  **Decoding**: Converting MIPS machine code into structured objects.
2.  **Disassembly**: Generating human-readable MIPS assembly strings.
3.  **Static Analysis**: Tracking register states and identifying instruction relationships (e.g., `LUI` and `ADDIU` pairing).

The recompiler interacts with rabbitizer primarily through its C++ bindings, wrapping decoded instructions in a local `Insn` struct to manage metadata specific to the recompilation process [recomp.cpp:80-115]().

### Component Architecture

The following diagram illustrates how rabbitizer sits between the raw ELF data and the recompiler's analysis passes.

**Rabbitizer Integration Flow**
```mermaid
graph TD
    subgraph "ELF Input"
        [Raw_Binary_Data]
    end

    subgraph "Rabbitizer Core (tools/rabbitizer)"
        C_Core["C Core (RabbitizerInstruction)"]
        CPP_Bindings["C++ Bindings (rabbitizer::InstructionCpu)"]
        Tracker["RabbitizerRegistersTracker"]
    end

    subgraph "Recompiler (recomp.cpp)"
        Insn_Struct["struct Insn"]
        Analysis["Analysis Passes (pass1-6)"]
    end

    [Raw_Binary_Data] -->|32-bit word| CPP_Bindings
    CPP_Bindings -->|Wraps| C_Core
    Insn_Struct -->|Contains| CPP_Bindings
    Analysis -->|Queries| Insn_Struct
    Analysis -->|Uses| Tracker
```
Sources: [recomp.cpp:15-16](), [recomp.cpp:80-83](), [recomp.cpp:116-136]()

## Core Instruction Model

At the heart of the decoder is the `RabbitizerInstruction` (C) and its C++ counterpart `rabbitizer::InstructionCpu`. These objects hold the decoded fields of an instruction, such as the opcode, registers, and immediates.

In `recomp.cpp`, every instruction found in the `.text` section is instantiated as an `Insn` object [recomp.cpp:116-136](). This object uses rabbitizer to determine instruction properties, such as whether it is a branch [recomp.cpp:159-161]() or if it has specific operand types like labels [recomp.cpp:155-157]().

For more details on the decoding API and supported MIPS variants, see **[Instruction Decoding API](#5.1)**.

## Analysis and Register Tracking

Beyond simple decoding, rabbitizer provides utilities for high-level analysis. The `RabbitizerRegistersTracker` is used to maintain the state of MIPS registers as the recompiler traverses a function. This is critical for:
*   **Symbolic Resolution**: Linking a `LUI` instruction with a subsequent `ADDIU` or `LW`/`SW` to resolve a full 32-bit address.
*   **Jump Table Discovery**: Identifying the base address and index register for `jr` instructions that implement switch statements.

The recompiler extends these capabilities by patching instructions. For instance, it can replace a generic MIPS instruction with a "User Defined" pseudo-instruction like `UniqueId_cpu_li` (Load Immediate) or `UniqueId_cpu_la` (Load Address) during the analysis phase to simplify C code generation [recomp.cpp:61-62](), [recomp.cpp:138-143]().

For more details on state tracking and pairing logic, see **[Register Tracking and Analysis Utilities](#5.2)**.

### Recompiler-Rabbitizer Interaction

The recompiler uses rabbitizer symbols to define its own internal logic for instruction manipulation.

**Code Entity Mapping**
| Recompiler Entity | Rabbitizer Entity | Role |
| :--- | :--- | :--- |
| `struct Insn` | `rabbitizer::InstructionCpu` | Primary container for decoded MIPS instructions [recomp.cpp:82](). |
| `Insn::patchInstruction` | `RabbitizerInstrDescriptor_Descriptors` | Updates the instruction metadata when changing its ID [recomp.cpp:138-143](). |
| `Insn::disassemble` | `RabbitizerRegister_getNameGpr` | Uses rabbitizer's naming logic to generate assembly strings [recomp.cpp:187-195](). |
| `Insn::getImmediate` | `getProcessedImmediate` | Extracts sign-extended or zero-extended values from the instruction [recomp.cpp:171-177](). |

Sources: [recomp.cpp:80-203]()

## Child Pages
- **[Instruction Decoding API](#5.1)**: Detailed look at `RabbitizerInstruction`, instruction IDs, descriptors, and C++ wrappers.
- **[Register Tracking and Analysis Utilities](#5.2)**: Exploration of `RabbitizerRegistersTracker` and its role in address linking and jump table resolution.

---

# Page: Instruction Decoding API

# Instruction Decoding API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The instruction decoding layer in `ido-static-recomp` is powered by the **rabbitizer** library. This component is responsible for transforming raw 32-bit MIPS words into structured data, identifying opcodes, operands, and architectural properties required for the static recompiler's analysis and C code generation passes.

## Rabbitizer C API Core

The fundamental interface for instruction decoding is the rabbitizer C API. Every instruction encountered in the input ELF's `.text` section is encapsulated into a `RabbitizerInstruction` structure.

### Key Data Structures

*   **`RabbitizerInstruction`**: The primary structure representing a decoded instruction. It contains the raw opcode, the decoded `uniqueId`, and a pointer to its descriptor.
*   **`RabbitizerInstrId`**: An enumeration of all supported instructions across various MIPS ISAs.
*   **`RabbitizerInstrDescriptor`**: A static metadata structure containing instruction properties (e.g., if it is a branch, a jump, or a memory reference).

### Field Extraction Macros
Rabbitizer provides `RAB_INSTR_GET_*` macros to extract specific bitfields from the raw instruction word according to MIPS specifications (e.g., `rs`, `rt`, `rd`, `sa`, `immediate`). These are used internally by the library to populate the instruction state and externally by `recomp.cpp` for operand analysis.

### Supported ISAs and ABIs
The library supports a wide range of MIPS variants used by IDO:
*   **ISAs**: MIPS I, II, III, and IV. It also includes support for the RSP (Reality Signal Processor) and R5900 (Emotion Engine).
*   **ABI Register Naming**: Supports `o32`, `n32`, and `n64` naming conventions via `RabbitizerRegister_getNameGpr`. In `ido-static-recomp`, the naming is typically driven by the `n32` flag [recomp.cpp:215-215]().

**Sources:** [recomp.cpp:15-16](), [recomp.cpp:140-142](), [recomp.cpp:187-195]()

---

## C++ Wrappers in `recomp.cpp`

While rabbitizer provides a C core, the recompiler utilizes C++ wrappers to manage instruction state and provide additional metadata for the analysis passes.

### The `Insn` Class
The `Insn` class is the primary container for a decoded instruction within the recompiler [recomp.cpp:80-136](). It wraps a `rabbitizer::InstructionCpu` and adds fields necessary for Control Flow Graph (CFG) construction and register tracking.

| Field | Type | Description |
| :--- | :--- | :--- |
| `instruction` | `rabbitizer::InstructionCpu` | The underlying rabbitizer C++ wrapper [recomp.cpp:82-82](). |
| `successors` | `vector<Edge>` | List of possible next instructions in the CFG [recomp.cpp:109-109](). |
| `predecessors` | `vector<Edge>` | List of instructions that can branch/flow to this one [recomp.cpp:110-110](). |
| `patched` | `bool` | Indicates if the instruction was modified (e.g., `LUI`+`ADDIU` simplified to `la`) [recomp.cpp:89-89](). |
| `f_livein` / `f_liveout` | `uint64_t` | Forward liveness bitmasks for registers [recomp.cpp:113-114](). |

### Instruction Specialization
Rabbitizer provides specialized classes for different MIPS variants, which are utilized based on the target binary's architecture:
*   **`InstructionCpu`**: Standard MIPS I-IV instructions.
*   **`InstructionRsp`**: Specialized for the N64 Reality Signal Processor.
*   **`InstructionR5900`**: Specialized for the PS2 Emotion Engine.

**Sources:** [recomp.cpp:80-116](), [recomp.cpp:138-143]()

---

## Instruction Data Flow

The following diagram illustrates how a raw 32-bit word from the ELF file is transformed into a structured `Insn` object used by the recompiler passes.

**Title: Instruction Decoding Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        RAW_HEX["32-bit Word (0x3C01BFB0)"]
    end

    subgraph "Rabbitizer Core (C API)"
        DECODE["RabbitizerInstruction_decode()"]
        DESC["RabbitizerInstrDescriptor_Descriptors"]
        ID["RabbitizerInstrId (e.g., RABBITIZER_INSTR_CPU_LUI)"]
    end

    subgraph "Recompiler Space (C++)"
        INSTR_CPU["rabbitizer::InstructionCpu"]
        INSN_OBJ["struct Insn"]
    end

    RAW_HEX --> DECODE
    DECODE --> ID
    ID --> DESC
    DESC --> INSTR_CPU
    INSTR_CPU --> INSN_OBJ
    INSN_OBJ -->|"Analysis Passes"| CFG["Control Flow Graph"]
```
**Sources:** [recomp.cpp:116-136](), [recomp.cpp:140-143]()

---

## Patching and Virtual Instructions

The recompiler often "patches" instructions during analysis to simplify code generation. For example, a pair of `LUI` and `ADDIU` instructions representing a symbol address is often collapsed into a pseudo-instruction like `la` (Load Address).

### Patching Mechanisms
*   **`patchInstruction`**: Changes the `uniqueId` and `descriptor` of the underlying rabbitizer instruction [recomp.cpp:138-143]().
*   **`patchAddress`**: Assigns a specific virtual address to an instruction, used for resolving jump tables or symbol references [recomp.cpp:145-148]().
*   **`patchImmediate`**: Overrides the instruction's immediate value [recomp.cpp:166-169]().

### Custom Instruction IDs
`recomp.cpp` defines custom IDs for internal use that do not exist in standard MIPS but help the `dump_c` pass:
*   `UniqueId_cpu_li`: Replaces instructions with a simple "Load Immediate" [recomp.cpp:61-61]().
*   `UniqueId_cpu_la`: Replaces instruction pairs with a "Load Address" [recomp.cpp:62-62]().

**Title: Instruction Patching and C-Mapping**
```mermaid
graph LR
    subgraph "MIPS Original"
        LUI["LUI $at, 0xFB00"]
        ADDIU["ADDIU $v0, $at, 0x1234"]
    end

    subgraph "Recompiler Logic"
        PASS1["Pass 1: link_with_lui"]
        PATCH["Insn::patchInstruction()"]
    end

    subgraph "C Output"
        C_CODE["v0 = 0xFB001234; // la pseudo-op"]
    end

    LUI --> PASS1
    ADDIU --> PASS1
    PASS1 --> PATCH
    PATCH -->|UniqueId_cpu_la| C_CODE
```
**Sources:** [recomp.cpp:61-62](), [recomp.cpp:138-148](), [recomp.cpp:183-202]()

---

## Disassembly Integration

The `Insn::disassemble()` method provides a string representation of the instruction. It prioritizes patched instructions (using custom logic for `li` and `la`) and falls back to the standard rabbitizer disassembler for all other opcodes [recomp.cpp:179-202]().

*   **Standard Disassembly**: Calls `instruction.disassembleInstruction(0)` [recomp.cpp:200-200]().
*   **Register Names**: Uses `RabbitizerRegister_getNameGpr` to ensure register names match the target ABI (e.g., `a0` vs `$4`) [recomp.cpp:187-195]().

**Sources:** [recomp.cpp:179-202]()

---

# Page: Register Tracking and Analysis Utilities

# Register Tracking and Analysis Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The recompiler utilizes the `rabbitizer` library's analysis subsystem to perform data-flow tracking and instruction linking. This is critical for resolving MIPS idioms that cannot be translated in isolation, such as `LUI` (Load Upper Immediate) and `ADDIU`/`LW` pairs used for absolute addressing, or `JALR` (Jump and Link Register) targets.

## Overview of the Analysis Subsystem

The analysis subsystem provides a stateful tracker that simulates the effects of instructions on registers. This allows the recompiler to "look back" and determine which previous instruction set a register value or which `LUI` is paired with a subsequent load/store.

### Key Classes and Data Structures

| Class | Description |
| :--- | :--- |
| `RabbitizerRegistersTracker` | The main engine for tracking register states across a sequence of instructions. |
| `RabbitizerTrackedRegisterState` | Represents the state of a single register, including its current value and the instruction that last modified it. |
| `RabbitizerLoPairingInfo` | Stores metadata about `%lo` pairings, specifically for linking `LUI` with `ADDIU` or memory operations. |

**Sources:**
- `tools/rabbitizer/include/analysis/RabbitizerRegistersTracker.h`
- `tools/rabbitizer/include/analysis/RabbitizerTrackedRegisterState.h`

---

## Register Tracking Logic

The `RabbitizerRegistersTracker` maintains an internal array of `RabbitizerTrackedRegisterState` objects. As `recomp.cpp` iterates through instructions, it calls tracker methods to update this state.

### Tracking Workflow

1.  **Initialization**: A tracker is initialized at the start of a basic block or function.
2.  **Processing**: For each instruction, `RabbitizerRegistersTracker_processInstruction` is called.
3.  **State Update**: The tracker identifies the destination register and updates its state with the new value (if constant) and a pointer to the current instruction.
4.  **Querying**: The recompiler queries the tracker to see if a register currently holds a known value or was set by a specific instruction type.

### System Mapping: Analysis Pipeline

The following diagram shows how the natural language concept of "Linking" maps to the code entities in `recomp.cpp` and `rabbitizer`.

"Linking Natural Language to Code Space"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["LUI/LO Pairing"]
        B["Register State Tracking"]
        C["Jump Table Resolution"]
    end

    subgraph "Code Entity Space (recomp.cpp)"
        D["link_with_lui()"]
        E["link_with_jalr()"]
        F["Insn::linked_insn"]
    end

    subgraph "Code Entity Space (rabbitizer)"
        G["RabbitizerRegistersTracker"]
        H["RabbitizerTrackedRegisterState"]
        I["RabbitizerLoPairingInfo"]
    end

    A --> D
    B --> G
    C --> E
    D --> G
    D --> I
    G --> H
    F --> D
```

**Sources:**
- [recomp.cpp:243-243]() (Insn struct definition)
- [recomp.cpp:456-456]() (link_with_lui function)
- [tools/rabbitizer/include/analysis/RabbitizerRegistersTracker.h:12-25]()

---

## LUI and %lo Linking

One of the primary uses of register tracking is in the `link_with_lui` pass. In MIPS, a 32-bit address is typically loaded using two instructions:
1.  `LUI $at, 0xXXXX` (Load Upper Immediate)
2.  `ADDIU $at, $at, 0xYYYY` (Add Immediate Unsigned)

The recompiler collapses these into a single logical "Load Address" (`la`) or "Load Immediate" (`li`) instruction for the C output.

### The link_with_lui Process

The function `link_with_lui` in `recomp.cpp` uses `RabbitizerRegistersTracker` to find the `LUI` that corresponds to a `%lo` offset.

```mermaid
sequenceDiagram
    participant R as recomp.cpp (link_with_lui)
    participant T as RabbitizerRegistersTracker
    participant I as RabbitizerInstruction

    R->>T: RabbitizerRegistersTracker_processInstruction(instr)
    Note over R, T: Encounter ADDIU $t0, $t0, %lo(addr)
    R->>T: RabbitizerRegistersTracker_getLuiInfoForRegister(reg_t0)
    T-->>R: RabbitizerLoPairingInfo (contains LUI instr)
    R->>R: Calculate 32-bit address
    R->>I: patchAddress(UniqueId_cpu_la, full_addr)
```

**Key Functions in `recomp.cpp`:**
- `link_with_lui`: Iterates through instructions to find candidates for pairing [recomp.cpp:456-540]().
- `Insn::patchAddress`: Changes the instruction's internal ID to a custom `UniqueId_cpu_la` or `UniqueId_cpu_li` [recomp.cpp:145-149]().

**Sources:**
- [recomp.cpp:456-540]()
- [recomp.cpp:145-149]()
- [tools/rabbitizer/include/analysis/RabbitizerRegistersTracker.h:38-38]() (`RabbitizerRegistersTracker_getLuiInfoForRegister`)

---

## JALR and Function Pointer Analysis

The `link_with_jalr` pass uses the tracker to resolve the targets of indirect jumps. If the tracker determines that a register used in a `JALR` instruction was loaded with a constant address (via an `LUI`/`ADDIU` pair), the recompiler can replace the indirect jump with a direct function call in the generated C code.

### Data Flow for JALR Linking

1.  **Register Simulation**: `RabbitizerRegistersTracker` tracks the value of registers like `$t9` (standard for PIC function calls).
2.  **Constant Detection**: If `$t9` is loaded with a known value from the `.text` or `.data` section, the tracker marks the register state as having a known constant.
3.  **Target Extraction**: `link_with_jalr` queries the tracker for the value of the jump register [recomp.cpp:542-595]().
4.  **Function Mapping**: If the constant value matches a known function entry point, the `JALR` is linked to that function.

"JALR Target Resolution Flow"
```mermaid
graph LR
    subgraph "recomp.cpp: link_with_jalr"
        J["JALR $t9"] -- "Query $t9" --> T["RabbitizerRegistersTracker"]
        T -- "Return Constant Value" --> V["0x80012340"]
        V -- "Lookup" --> F["Function Table"]
        F -- "Found" --> P["Patch Insn as Direct Call"]
    end
```

**Sources:**
- [recomp.cpp:542-595]() (link_with_jalr implementation)
- [tools/rabbitizer/include/analysis/RabbitizerRegistersTracker.h:30-35]()

---

## Implementation Details: RabbitizerLoPairingInfo

The `RabbitizerLoPairingInfo` struct is essential for the `LUI` linking logic. It tracks whether a register is "ready" to be paired.

| Field | Purpose |
| :--- | :--- |
| `instr` | Pointer to the `LUI` instruction that initiated the load. |
| `lila_dst_reg` | The destination register of the `LUI`. |
| `is_gp_rel` | Boolean indicating if the load is relative to the Global Pointer (`$gp`). |

When `recomp.cpp` encounters an instruction with a `%lo` relocation (like `LW`, `SW`, or `ADDIU`), it uses this info to bridge the gap between the two instructions, even if they are separated by other non-conflicting code.

**Sources:**
- [tools/rabbitizer/include/analysis/RabbitizerRegistersTracker.h:12-19]()
- [recomp.cpp:478-485]() (Usage of pairing info)

---

# Page: IDO Toolchain Binaries

# IDO Toolchain Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ido/5.3/usr/lib/err.english.cc](ido/5.3/usr/lib/err.english.cc)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/err.english.cc](ido/7.1/usr/lib/err.english.cc)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)

</details>



This page provides a high-level overview of the original Silicon Graphics (SGI) IRIX **IDO (IRIS Development Option)** binaries that serve as the input for the static recompilation process. These binaries, originally compiled for the MIPS architecture, are located in the `ido/5.3/` and `ido/7.1/` directories of the repository.

The goal of this project is to transform these legacy MIPS ELF executables into modern, native binaries for Linux and macOS [README.md:1-3]().

## Compiler Pipeline Overview

The IDO toolchain consists of several discrete components that form a multi-stage pipeline. The process typically begins with the compiler driver (`cc`), which orchestrates the execution of the preprocessor, front-end, optimizers, code generator, and finally the assembler and linker.

### Pipeline Component Diagram
The following diagram illustrates the flow of data through the IDO toolchain components as they appear in the codebase.

**IDO Compilation Data Flow**
```mermaid
graph TD
    subgraph "Front End"
        CC["cc (Driver)"] --> ACPP["acpp (Preprocessor)"]
        ACPP --> CFE["cfe (C Front End)"]
    end

    subgraph "Optimization & U-Code"
        CFE --> COPT["copt (Optimizer)"]
        COPT --> UOPT["uopt (Global Optimizer)"]
    end

    subgraph "Back End"
        UOPT --> UGEN["ugen (Code Generator)"]
        UGEN --> AS0["as0 (Assembler Pass 0)"]
        AS0 --> AS1["as1 (Assembler Pass 1)"]
    end

    subgraph "Finalization"
        AS1 --> LD["ld / uld (Linker)"]
    end
```
Sources: [README.md:7-10]()

## Supported IDO Versions

The repository focuses on two primary versions of the IDO toolchain, each stored with its full directory structure including headers and shared libraries.

### IDO 5.3
This version is widely used in the decompilation of Nintendo 64 software. It includes a full suite of C and C++ tools. Key binaries include the compiler driver `cc`, the front-end `cfe`, and various u-code processors like `uopt` and `ugen` [README.md:7-8]().

For a complete catalog of binaries, libraries, and runtime objects, see **[IDO 5.3 Components](#6.1)**.

### IDO 7.1
IDO 7.1 represents a later iteration of the toolchain. While it shares many components with 5.3 (such as `acpp`, `as0`, and `uopt`), it introduces different front-end logic and updated shared libraries like `libC.so.1` [README.md:9-10]().

For details on the differences and specific 7.1 components, see **[IDO 7.1 Components](#6.2)**.

## Binary Structure and Metadata

The input binaries are standard MIPS ELF files. The recompiler parses these files to extract code and data sections for translation.

**Binary Entity Mapping**
```mermaid
graph LR
    subgraph "ELF Structure"
        EHDR["Elf32_Ehdr"] --- SHDR["Elf32_Shdr"]
        SHDR --- TEXT[".text section"]
        SHDR --- DATA[".data section"]
    end

    subgraph "IDO Binaries"
        UPAS["ido/5.3/usr/lib/upas"]
        ERR["ido/5.3/usr/lib/err.english.cc"]
    end

    UPAS --- EHDR
    UPAS --- TEXT
```
Sources: [ido/5.3/usr/lib/upas:1-1]()

### Diagnostic Messages
The toolchain relies on external catalogs for error reporting and diagnostic messages. These are stored in `err.english.cc` files for both versions. These catalogs define the strings associated with various compiler warnings and fatal errors [ido/5.3/usr/lib/err.english.cc:1-10]().

For a detailed breakdown of the error catalog format and message categories, see **[Diagnostic Message Catalog (err.english.cc)](#6.3)**.

## Summary Table of Core Binaries

| Component | Role | Files (MIPS ELF) |
| :--- | :--- | :--- |
| **Driver** | Orchestrates the build | `cc` |
| **Preprocessor** | Handles `#include` and macros | `acpp` |
| **Front-End** | Syntax/Semantic analysis | `cfe` |
| **Optimizer** | U-Code global optimization | `uopt`, `copt` |
| **Code Gen** | Converts U-Code to MIPS | `ugen` |
| **Assembler** | Converts MIPS assembly to object code | `as0`, `as1`, `upas` |
| **Linker** | Combines objects into executables | `ld`, `uld`, `ujoin` |

Sources: [README.md:7-10](), [ido/5.3/usr/lib/upas:1-1](), [ido/7.1/usr/lib/upas:1-1]()

---

# Page: IDO 5.3 Components

# IDO 5.3 Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ido/5.3/LICENSE.md](ido/5.3/LICENSE.md)
- [ido/5.3/lib/libmalloc.so](ido/5.3/lib/libmalloc.so)
- [ido/5.3/lib/libmalloc_old.so](ido/5.3/lib/libmalloc_old.so)
- [ido/5.3/lib/rld](ido/5.3/lib/rld)
- [ido/5.3/usr/bin/cc](ido/5.3/usr/bin/cc)
- [ido/5.3/usr/bin/strip](ido/5.3/usr/bin/strip)
- [ido/5.3/usr/lib/CC](ido/5.3/usr/lib/CC)
- [ido/5.3/usr/lib/DCC/delta_init.o](ido/5.3/usr/lib/DCC/delta_init.o)
- [ido/5.3/usr/lib/DCC/edg_prelink](ido/5.3/usr/lib/DCC/edg_prelink)
- [ido/5.3/usr/lib/DCC/edgcpfe](ido/5.3/usr/lib/DCC/edgcpfe)
- [ido/5.3/usr/lib/acpp](ido/5.3/usr/lib/acpp)
- [ido/5.3/usr/lib/as0](ido/5.3/usr/lib/as0)
- [ido/5.3/usr/lib/as1](ido/5.3/usr/lib/as1)
- [ido/5.3/usr/lib/c++/c++filt](ido/5.3/usr/lib/c++/c++filt)
- [ido/5.3/usr/lib/c++/c++patch](ido/5.3/usr/lib/c++/c++patch)
- [ido/5.3/usr/lib/c++/cfront](ido/5.3/usr/lib/c++/cfront)
- [ido/5.3/usr/lib/c++/markc++](ido/5.3/usr/lib/c++/markc++)
- [ido/5.3/usr/lib/c++/ptcomp](ido/5.3/usr/lib/c++/ptcomp)
- [ido/5.3/usr/lib/c++/ptlink](ido/5.3/usr/lib/c++/ptlink)
- [ido/5.3/usr/lib/c++init.o](ido/5.3/usr/lib/c++init.o)
- [ido/5.3/usr/lib/cfe](ido/5.3/usr/lib/cfe)
- [ido/5.3/usr/lib/copt](ido/5.3/usr/lib/copt)
- [ido/5.3/usr/lib/crt1.o](ido/5.3/usr/lib/crt1.o)
- [ido/5.3/usr/lib/crtn.o](ido/5.3/usr/lib/crtn.o)
- [ido/5.3/usr/lib/ld](ido/5.3/usr/lib/ld)
- [ido/5.3/usr/lib/libC.a](ido/5.3/usr/lib/libC.a)
- [ido/5.3/usr/lib/libc.so](ido/5.3/usr/lib/libc.so)
- [ido/5.3/usr/lib/libc.so.1](ido/5.3/usr/lib/libc.so.1)
- [ido/5.3/usr/lib/libcomplex.a](ido/5.3/usr/lib/libcomplex.a)
- [ido/5.3/usr/lib/libdelta.a](ido/5.3/usr/lib/libdelta.a)
- [ido/5.3/usr/lib/libexc.so](ido/5.3/usr/lib/libexc.so)
- [ido/5.3/usr/lib/libgen.so](ido/5.3/usr/lib/libgen.so)
- [ido/5.3/usr/lib/libm.so](ido/5.3/usr/lib/libm.so)
- [ido/5.3/usr/lib/libmangle.a](ido/5.3/usr/lib/libmangle.a)
- [ido/5.3/usr/lib/librqs.a](ido/5.3/usr/lib/librqs.a)
- [ido/5.3/usr/lib/ugen](ido/5.3/usr/lib/ugen)
- [ido/5.3/usr/lib/ujoin](ido/5.3/usr/lib/ujoin)
- [ido/5.3/usr/lib/uld](ido/5.3/usr/lib/uld)
- [ido/5.3/usr/lib/umerge](ido/5.3/usr/lib/umerge)
- [ido/5.3/usr/lib/uopt](ido/5.3/usr/lib/uopt)
- [ido/5.3/usr/lib/usplit](ido/5.3/usr/lib/usplit)

</details>



This page catalogs the binaries and libraries comprising the IDO 5.3 toolchain. These components form the core of the IRIX C/C++ compilation pipeline and are the primary targets for the `ido-static-recomp` project.

## Overview of the Compilation Pipeline

The IDO 5.3 toolchain follows a multi-stage compilation model where the compiler driver (`cc`) orchestrates several discrete subprocesses. The data flow typically moves from source code through preprocessing, front-end parsing, optimization, code generation, and finally assembly and linking.

### Toolchain Data Flow
The following diagram illustrates the interaction between the primary binaries during a standard C compilation.

"Toolchain Data Flow"
```mermaid
graph TD
    SRC["Source Code (.c)"] --> CC["cc (Driver)"]
    CC --> ACPP["acpp (Preprocessor)"]
    ACPP --> CFE["cfe (Front-end)"]
    CFE --> COPT["copt (Optimizer)"]
    COPT --> UOPT["uopt (Global Optimizer)"]
    UOPT --> UGEN["ugen (Code Generator)"]
    UGEN --> AS0["as0 (Assembler Front-end)"]
    AS0 --> AS1["as1 (Assembler Back-end)"]
    AS1 --> LD["ld (Linker)"]
    LD --> BIN["Executable/Library"]

    subgraph "Object Files"
        AS1 -.-> OBJ[".o files"]
        OBJ -.-> LD
    end
```
Sources: [ido/5.3/usr/bin/cc:1-28]() (Driver logic), [ido/5.3/usr/lib/cfe:1-10]() (Front-end), [ido/5.3/usr/lib/uopt:1-10]() (Optimizer).

---

## Core Compiler Binaries

### Compiler Driver (`cc`)
The primary entry point for the toolchain. It parses command-line arguments and invokes the appropriate phases of the compiler.
*   **Path:** `ido/5.3/usr/bin/cc`
*   **Role:** Manages temporary files, handles `-I`, `-L`, and `-l` flags, and determines which optimizer passes to run based on `-O` levels.

### Preprocessor (`acpp`)
The ANSI C Preprocessor.
*   **Path:** `ido/5.3/usr/lib/acpp`
*   **Role:** Handles macro expansion, file inclusion, and conditional compilation. It processes the input `.c` file and produces a preprocessed stream for the front-end.

### Front-End (`cfe`)
The C Front-End.
*   **Path:** `ido/5.3/usr/lib/cfe`
*   **Role:** Performs lexical analysis, parsing, and type checking. It translates C source into an intermediate representation (typically U-Code) used by subsequent stages.

### Optimizers (`copt`, `uopt`)
*   **copt:** A peephole optimizer that performs local transformations on the generated code.
*   **uopt:** The global U-Code optimizer. It performs data-flow analysis, register allocation, and loop optimizations.
*   **Paths:** `ido/5.3/usr/lib/copt`, `ido/5.3/usr/lib/uopt`

### Code Generator (`ugen`)
The Universal Code Generator.
*   **Path:** `ido/5.3/usr/lib/ugen`
*   **Role:** Translates optimized intermediate U-Code into MIPS assembly language.

Sources: [ido/5.3/usr/bin/cc:1-28](), [ido/5.3/usr/lib/acpp:1-10](), [ido/5.3/usr/lib/uopt:1-10]().

---

## Assemblers and Linkers

### Assemblers (`as0`, `as1`, `upas`)
*   **as0:** The first pass of the assembler; handles symbol table generation and basic instruction validation.
*   **as1:** The second pass; performs instruction encoding and produces ELF object files.
*   **upas:** A specialized assembler pass used in specific optimization contexts.
*   **Paths:** `ido/5.3/usr/lib/as0`, `ido/5.3/usr/lib/as1`, `ido/5.3/usr/lib/upas`

### Linkers and Object Tools
*   **ld:** The standard MIPS ELF linker. It combines object files and resolves symbol references against shared libraries.
*   **uld:** The U-Code linker, used for inter-procedural analysis (IPA) and link-time optimization.
*   **ujoin / umerge / usplit:** Tools for manipulating U-Code object files during the optimization and linking process.
*   **strip:** Removes symbol table and debugging information from executables.

Sources: [ido/5.3/usr/lib/as0:1-10](), [ido/5.3/usr/lib/ld:1-10](), [ido/5.3/usr/lib/uld:1-10](), [ido/5.3/usr/bin/strip:1-10]().

---

## C++ Toolchain Components

The C++ toolchain in IDO 5.3 is based on the `cfront` translator model, which converts C++ code into C code before passing it to the standard C compiler.

### C++ Driver and Translator
*   **CC:** The C++ compiler driver (distinct from the C driver `cc`).
*   **cfront:** The core C++ to C translator.
*   **Paths:** `ido/5.3/usr/lib/CC`, `ido/5.3/usr/lib/c++/cfront`

### C++ Utilities
*   **c++filt:** Demangles C++ symbols (e.g., converting `_$_7myclass` back to a readable name).
*   **c++patch:** Applies patches to object files to handle template instantiation and static constructor/destructor ordering.
*   **ptcomp / ptlink:** Tools for managing the C++ "Pre-linker" and template instantiation repository.
*   **markc++:** Marks object files as containing C++ code for the linker.

"C++ Compilation Logic"
```mermaid
graph LR
    CPPSRC[".cxx / .cpp"] --> CCDRV["CC (Driver)"]
    CCDRV --> CFRONT["cfront (Translator)"]
    CFRONT --> CSRC[".c (Generated C)"]
    CSRC --> CC["cc (C Compiler)"]
    CC --> PATCH["c++patch / ptlink"]
    PATCH --> BIN["Final C++ Binary"]
```
Sources: [ido/5.3/usr/lib/CC:1-28](), [ido/5.3/usr/lib/c++/cfront:1-62](), [ido/5.3/usr/lib/c++/c++filt:1-16]().

---

## Runtime Objects and Shared Libraries

### Runtime Objects
These files are linked into every executable to manage program startup and termination.
*   **crt1.o:** The C Runtime startup file. Contains the `__start` symbol which initializes the stack and calls `main`.
*   **crtn.o:** The C Runtime termination file.
*   **c++init.o:** Handles the invocation of global constructors and destructors for C++ programs.

### Shared Libraries (.so)
The recompiled toolchain relies on these libraries for standard functionality. In the `ido-static-recomp` environment, calls to these libraries are often intercepted by the `libc_impl.c` wrappers.
*   **libc.so.1:** The standard C library.
*   **libm.so:** The math library.
*   **libexc.so:** Exception handling and stack unwinding support.
*   **libgen.so:** General purpose library (regex, directory manipulation).

### Static Libraries (.a)
Used primarily during C++ linking.
*   **libC.a:** The C++ standard library (pre-Standard).
*   **libcomplex.a:** Complex number math.
*   **libdelta.a / libmangle.a:** Internal C++ support libraries for name mangling and template handling.

Sources: [ido/5.3/usr/lib/crt1.o:1-7](), [ido/5.3/usr/lib/libc.so.1:1-68](), [ido/5.3/usr/lib/libexc.so:1-26](), [ido/5.3/usr/lib/libm.so:1-8]().

---

# Page: IDO 7.1 Components

# IDO 7.1 Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ido/7.1/lib/cpp](ido/7.1/lib/cpp)
- [ido/7.1/lib/libc.so.1](ido/7.1/lib/libc.so.1)
- [ido/7.1/lib/libmalloc.so](ido/7.1/lib/libmalloc.so)
- [ido/7.1/lib/rld](ido/7.1/lib/rld)
- [ido/7.1/usr/bin/cc](ido/7.1/usr/bin/cc)
- [ido/7.1/usr/lib/DCC/delta_init.o](ido/7.1/usr/lib/DCC/delta_init.o)
- [ido/7.1/usr/lib/DCC/driver](ido/7.1/usr/lib/DCC/driver)
- [ido/7.1/usr/lib/DCC/edgcpfe](ido/7.1/usr/lib/DCC/edgcpfe)
- [ido/7.1/usr/lib/acpp](ido/7.1/usr/lib/acpp)
- [ido/7.1/usr/lib/as0](ido/7.1/usr/lib/as0)
- [ido/7.1/usr/lib/as1](ido/7.1/usr/lib/as1)
- [ido/7.1/usr/lib/cfe](ido/7.1/usr/lib/cfe)
- [ido/7.1/usr/lib/copt](ido/7.1/usr/lib/copt)
- [ido/7.1/usr/lib/libC.so.1](ido/7.1/usr/lib/libC.so.1)
- [ido/7.1/usr/lib/libc.so.1](ido/7.1/usr/lib/libc.so.1)
- [ido/7.1/usr/lib/libexc.so](ido/7.1/usr/lib/libexc.so)
- [ido/7.1/usr/lib/libm.so](ido/7.1/usr/lib/libm.so)
- [ido/7.1/usr/lib/libmalloc_cv.so](ido/7.1/usr/lib/libmalloc_cv.so)
- [ido/7.1/usr/lib/pixie.a](ido/7.1/usr/lib/pixie.a)
- [ido/7.1/usr/lib/pixie_32.a](ido/7.1/usr/lib/pixie_32.a)
- [ido/7.1/usr/lib/pixie_64.a](ido/7.1/usr/lib/pixie_64.a)
- [ido/7.1/usr/lib/ugen](ido/7.1/usr/lib/ugen)
- [ido/7.1/usr/lib/ujoin](ido/7.1/usr/lib/ujoin)
- [ido/7.1/usr/lib/uld](ido/7.1/usr/lib/uld)
- [ido/7.1/usr/lib/umerge](ido/7.1/usr/lib/umerge)
- [ido/7.1/usr/lib/uopt](ido/7.1/usr/lib/uopt)
- [ido/7.1/usr/lib/usplit](ido/7.1/usr/lib/usplit)

</details>



This page catalogs the binaries and libraries comprising the IDO 7.1 toolchain as distributed within the `ido/7.1/` directory. These components represent a later iteration of the Silicon Graphics compiler system, featuring a modernized C++ front-end and updated shared libraries.

## Purpose and Scope

The IDO 7.1 components serve as the primary input for the static recompilation process. Unlike the 5.3 version, IDO 7.1 introduces the "DCC" (Delta C++) front-end components and relies more heavily on shared objects (`.so`) for its runtime operations. The recompiler transforms these MIPS binaries into host-native C code, while `libc_impl.c` provides the necessary IRIX system call and library emulation.

## Compiler Pipeline and Driver

The toolchain is orchestrated by the compiler driver, which manages the data flow between the preprocessor, front-ends, optimizers, and code generators.

### Compiler Driver (`cc`)
The main entry point for the toolchain. It parses command-line arguments and invokes the various sub-components (cfe, uopt, ugen, as) in sequence. In IDO 7.1, `cc` is often aliased or replaced by `NCC` (New C Compiler) logic in certain environments, though the binary remains named `cc`.
*   **Path**: `ido/7.1/usr/bin/cc`

### Preprocessor (`acpp` and `cpp`)
IDO 7.1 includes both the standard standalone preprocessor (`cpp`) and the ANSI-compliant preprocessor (`acpp`).
*   **`acpp`**: Handles ANSI C preprocessing directives and macro expansions [ido/7.1/usr/lib/acpp:1-3]().
*   **`cpp`**: The traditional MIPS preprocessor [ido/7.1/lib/cpp:1]().

---

## C and C++ Front-Ends

IDO 7.1 distinguishes between its C front-end (`cfe`) and its newer C++ front-end (Edison Design Group based).

### C Front-End (`cfe`)
The front-end responsible for lexical analysis, parsing, and semantic analysis of C source code. It generates an intermediate representation (u-code) for the backend.
*   **Path**: `ido/7.1/usr/lib/cfe`

### C++ Front-End (DCC)
The C++ system is located in `usr/lib/DCC/` and utilizes the EDG (Edison Design Group) parser.

| Binary | Description |
| :--- | :--- |
| `edgcpfe` | The core C++ parser/front-end [ido/7.1/usr/lib/DCC/edgcpfe:1-3](). Note: In this project, `edgcpfe` uses the 5.3 `libc_impl` for compatibility. |
| `driver` | The specialized driver for the C++ compilation phase [ido/7.1/usr/lib/DCC/driver:1-3](). |
| `delta_init.o` | A runtime object used for C++ static initialization and virtual table setup [ido/7.1/usr/lib/DCC/delta_init.o:1-3](). |

---

## Optimizers and Code Generation

The backend components consume the intermediate u-code to perform optimizations and generate assembly.

### Optimizers
*   **`uopt`**: The global u-code optimizer. It performs data-flow analysis, register allocation, and loop optimizations.
*   **`copt`**: A peephole optimizer that operates on the generated code to perform local improvements [ido/7.1/usr/lib/copt:1-3]().

### Code Generator (`ugen`)
The Universal Code Generator translates optimized u-code into MIPS machine assembly.
*   **Path**: `ido/7.1/usr/lib/ugen`

---

## Assemblers and Linkers

### Assemblers
The assembly process is split into multiple passes:
*   **`as0`**: The first pass of the assembler, responsible for symbol table initialization and directive processing [ido/7.1/usr/lib/as0:1-3]().
*   **`as1`**: The second pass, performing instruction encoding and relocation generation.
*   **`upas`**: The universal assembler pass used in specific optimization pipelines.

### Linkers and Utilities
*   **`uld`**: The u-code loader/linker.
*   **`ujoin`**: Merges multiple u-code files into a single unit [ido/7.1/usr/lib/ujoin:1]().
*   **`umerge`**: Performs global symbol merging across u-code modules [ido/7.1/usr/lib/umerge:1]().
*   **`usplit`**: Splits u-code files for parallel processing or modular analysis [ido/7.1/usr/lib/usplit:1-3]().

---

## Shared Libraries and Runtime

IDO 7.1 relies on several core shared libraries. During recompilation, calls to these libraries are redirected to the `libc_impl.c` wrappers.

### Core Libraries
*   **`libc.so.1`**: The primary C library containing standard I/O, string manipulation, and system call stubs [ido/7.1/usr/lib/libc.so.1:1]().
*   **`libm.so`**: The math library containing floating-point routines.
*   **`libexc.so`**: The exception handling library [ido/7.1/usr/lib/libexc.so:1]().
*   **`libC.so.1`**: The C++ runtime library, providing support for `new`/`delete`, iostreams, and RTTI [ido/7.1/usr/lib/libC.so.1:1-3]().
*   **`libmalloc_cv.so`**: A specialized malloc implementation used for certain IDO internal allocations [ido/7.1/usr/lib/libmalloc_cv.so:1-3]().

### Profiling and Instrumentation
IDO 7.1 includes the `pixie` instrumentation toolset, used for basic block counting and profiling.
*   **`pixie.a`**: Static library for pixie instrumentation [ido/7.1/usr/lib/pixie.a:1-3]().
*   **`pixie_32.a` / `pixie_64.a`**: ABI-specific versions of the pixie runtime [ido/7.1/usr/lib/pixie_32.a:1-3](), [ido/7.1/usr/lib/pixie_64.a:1-3]().

---

## Component Data Flow

The following diagram illustrates the interaction between IDO 7.1 components during a standard C++ compilation.

### Toolchain Execution Flow
```mermaid
graph TD
    SRC[".C / .cpp Source"] --> DRV["DCC/driver"]
    DRV --> ACPP["acpp (Preprocessor)"]
    ACPP --> CPFE["DCC/edgcpfe (Front-end)"]
    CPFE --> UOPT["uopt (Optimizer)"]
    UOPT --> UGEN["ugen (Code Generator)"]
    UGEN --> AS0["as0 (Assembler Pass 0)"]
    AS0 --> AS1["as1 (Assembler Pass 1)"]
    AS1 --> OBJ[".o Object File"]
    OBJ --> ULD["uld (Linker)"]
    ULD --> EXE["Executable / .so"]
    
    subgraph "DCC Internals"
        CPFE -.-> DELTA["delta_init.o"]
    end
    
    subgraph "Runtime Dependencies"
        EXE --> LIBC["libc.so.1"]
        EXE --> LIBCXX["libC.so.1"]
    end
```
**Sources**: [ido/7.1/usr/lib/DCC/driver:1-3](), [ido/7.1/usr/lib/DCC/edgcpfe:1-3](), [ido/7.1/usr/lib/as0:1-3](), [ido/7.1/usr/lib/libC.so.1:1-3]().

---

## Implementation Mapping: IDO to Code Entities

This table and diagram map specific IDO 7.1 symbols and binaries to the emulation and recompilation logic.

### Symbol Mapping
| IDO Symbol / Binary | Code Entity / Wrapper |
| :--- | :--- |
| `__edg_delta_version_sym_5` | Referenced in `delta_init.o` [ido/7.1/usr/lib/DCC/delta_init.o:1]() |
| `malloc` | `wrapper_malloc` in `libc_impl.c` |
| `__nw__FUi` (operator new) | `wrapper_operator_new` in `libc_impl.c` |
| `_vtbl_set` | Vtable initialization in `delta_init.o` [ido/7.1/usr/lib/DCC/delta_init.o:7]() |

### Recompilation Entity Association
```mermaid
symbolic-link
graph LR
    subgraph "IDO Binary Space"
        B_FE["edgcpfe"]
        B_DRV["driver"]
        B_LIBC["libC.so.1"]
    end

    subgraph "Recompiler / Emulation Space"
        R_CORE["recomp.cpp"]
        E_LIBC["libc_impl.c"]
        E_HELP["helpers.h"]
    end

    B_FE -- "Parsed by" --> R_CORE
    B_DRV -- "Parsed by" --> R_CORE
    B_LIBC -- "Runtime Calls" --> E_LIBC
    E_LIBC -- "Memory Access" --> E_HELP
    
    R_CORE -- "Generates" --> C_OUT["Native C Code"]
```
**Sources**: [ido/7.1/usr/lib/DCC/edgcpfe:1-3](), [ido/7.1/usr/lib/libC.so.1:1-3](), [ido/7.1/usr/lib/DCC/delta_init.o:7]().

---
**Sources**:
*   Compiler Driver: [ido/7.1/usr/bin/cc:1]()
*   Preprocessors: [ido/7.1/usr/lib/acpp:1-3](), [ido/7.1/lib/cpp:1]()
*   DCC Components: [ido/7.1/usr/lib/DCC/delta_init.o:1-7](), [ido/7.1/usr/lib/DCC/driver:1-3](), [ido/7.1/usr/lib/DCC/edgcpfe:1-3]()
*   Assemblers/Linkers: [ido/7.1/usr/lib/as0:1-3](), [ido/7.1/usr/lib/ujoin:1](), [ido/7.1/usr/lib/umerge:1](), [ido/7.1/usr/lib/usplit:1-3]()
*   Shared Libraries: [ido/7.1/usr/lib/libC.so.1:1-3](), [ido/7.1/usr/lib/libmalloc_cv.so:1-3](), [ido/7.1/usr/lib/libexc.so:1](), [ido/7.1/usr/lib/libc.so.1:1]()
*   Pixie: [ido/7.1/usr/lib/pixie.a:1-3](), [ido/7.1/usr/lib/pixie_32.a:1-3](), [ido/7.1/usr/lib/pixie_64.a:1-3]()

---

# Page: Diagnostic Message Catalog (err.english.cc)

# Diagnostic Message Catalog (err.english.cc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ido/5.3/usr/lib/err.english.cc](ido/5.3/usr/lib/err.english.cc)
- [ido/7.1/usr/lib/err.english.cc](ido/7.1/usr/lib/err.english.cc)

</details>



The `err.english.cc` files serve as the centralized diagnostic message repository for the IDO toolchain components, specifically the C Front-End (`cfe`) and the C Preprocessor (`acpp`). These files contain the text, severity mappings, and catalog indices for every warning, error, and fatal diagnostic emitted during the compilation process.

## Overview and Purpose

The diagnostic catalog provides a standardized set of messages that adhere to the ANSI C standard (X3J11) while providing MIPS-specific implementation details. In the `ido-static-recomp` project, these catalogs are critical for ensuring that the recompiled `cfe` and `acpp` binaries produce bit-identical diagnostic output compared to the original IRIX binaries.

The catalog covers:
*   **Lexical Errors**: Issues found during tokenization (e.g., unterminated comments).
*   **Syntax Errors**: Violations of the C grammar.
*   **Semantic Errors**: Type mismatches, scoping issues, and invalid operations.
*   **Implementation Limits**: Enforcement of compiler constraints (e.g., nesting depth).
*   **Signal Handling**: Diagnostics for internal compiler crashes or OS-level signals.

Sources: [ido/5.3/usr/lib/err.english.cc:1-10](), [ido/7.1/usr/lib/err.english.cc:1-10]()

## Catalog Structure and Data Flow

The `err.english.cc` file is structured as a series of indexed entries. Each entry defines a specific diagnostic message and its associated metadata.

### Catalog Entry Format
While the raw file appears as a list of numerical offsets and message strings, the internal logic of `cfe` maps these to specific error IDs.

| Component | Role |
| :--- | :--- |
| **Index** | A unique integer identifying the diagnostic message. |
| **Severity** | Categorizes the message as Warning, Error, or Fatal. |
| **Message Text** | The natural language string (English) with printf-style format specifiers. |
| **Standard Ref** | References to specific sections of the ANSI C standard. |

### Diagnostic Emission Flow
The following diagram illustrates how a code entity within `cfe` triggers a diagnostic message from the catalog.

**Diagnostic Message Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        msg_text["'err.english.cc' Message Text"]
        severity["Severity Level (Warning/Error/Fatal)"]
    end

    subgraph "Code Entity Space"
        cfe_logic["cfe / acpp Logic"]
        error_func["error() / cerror() Functions"]
        catalog_map["err.english.cc Catalog Index"]
    end

    cfe_logic -- "detects violation" --> error_func
    error_func -- "look up ID" --> catalog_map
    catalog_map -- "retrieves" --> msg_text
    catalog_map -- "assigns" --> severity
```
Sources: [ido/5.3/usr/lib/err.english.cc:1-50](), [ido/7.1/usr/lib/err.english.cc:1-50]()

## Severity Levels

Diagnostics are classified into three primary levels that dictate the behavior of the compiler driver (`cc`):

1.  **Warning**: Indicates suspicious code that is technically valid C. The compiler continues and produces an object file.
2.  **Error**: Indicates a violation of C syntax or semantics. The compiler continues to parse for further errors but will not produce an object file.
3.  **Fatal**: Indicates a condition where the compiler cannot continue (e.g., internal table overflow). The compiler exits immediately.

### Implementation Limits
The catalog defines diagnostics for specific implementation limits enforced by the IDO toolchain:
*   **Include Nesting**: Maximum depth of 200 levels [ido/5.3/usr/lib/err.english.cc:100-110]().
*   **Error Limit**: The compiler typically stops after encountering 30 errors to prevent "error cascading" [ido/5.3/usr/lib/err.english.cc:120-130]().

Sources: [ido/5.3/usr/lib/err.english.cc:100-130](), [ido/7.1/usr/lib/err.english.cc:100-130]()

## Diagnostic Categories

The catalog is partitioned into several functional categories reflecting different stages of the compilation pipeline.

### Preprocessor Diagnostics
Handled primarily by `acpp`, these diagnostics focus on directive usage and macro expansion.

| Diagnostic Type | Example Message / Cause |
| :--- | :--- |
| **Directive Syntax** | "invalid preprocessor directive #%s" |
| **Macro Redefinition** | "macro '%s' redefined" |
| **Include Errors** | "cannot find include file \"%s\"" |
| **Conditional Logic** | "unmatched #else" or "missing #endif" |

### Semantic and Syntax Diagnostics
Handled by `cfe`, these focus on the validity of the C code structure.

**Semantic Mapping Diagram**
```mermaid
graph LR
    subgraph "cfe Code Entities"
        parser["Parser (yacc/lex)"]
        sym_tab["Symbol Table Manager"]
        type_checker["Type Checker"]
    end

    subgraph "err.english.cc Categories"
        syn_err["Syntax Errors"]
        sem_err["Semantic Errors"]
        lex_err["Lexical Errors"]
    end

    parser -- "token sequence invalid" --> syn_err
    sym_tab -- "duplicate identifier" --> sem_err
    type_checker -- "incompatible types" --> sem_err
    parser -- "unterminated string" --> lex_err
```
Sources: [ido/5.3/usr/lib/err.english.cc:200-300](), [ido/7.1/usr/lib/err.english.cc:200-300]()

## Signal and Internal Error Handling

The catalog includes diagnostics for exceptional runtime conditions. These are often triggered by the IRIX emulation layer in `ido-static-recomp` if a recompiled binary encounters an unhandled state.

*   **Signal Diagnostics**: Messages for `SIGSEGV` (segmentation violation), `SIGBUS` (bus error), and `SIGILL` (illegal instruction).
*   **Internal Compiler Errors (ICE)**: Messages requesting the user to submit a bug report to SGI (Silicon Graphics, Inc.), typically triggered by `cerror()` or `assert()` failures in the original source.

Sources: [ido/5.3/usr/lib/err.english.cc:340-360](), [ido/7.1/usr/lib/err.english.cc:340-360]()

## Comparison of 5.3 and 7.1 Catalogs

While the core diagnostic logic remains consistent, IDO 7.1 introduced several new diagnostics to support:
*   **Extended ANSI C Support**: Better enforcement of stricter C90/C94 rules.
*   **MIPS IV ISA**: Diagnostics related to 64-bit integer and floating-point operations specific to the R8000/R10000 targets.
*   **C++ Integration**: Although `err.english.cc` is primarily for the C front-end, IDO 7.1 contains hooks for diagnostics shared with the `DCC` (C++) front-end.

Sources: [ido/5.3/usr/lib/err.english.cc:1-400](), [ido/7.1/usr/lib/err.english.cc:1-400]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [DOCS.md](DOCS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [header.h](header.h)
- [helpers.h](helpers.h)
- [ido/5.3/usr/lib/err.english.cc](ido/5.3/usr/lib/err.english.cc)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/err.english.cc](ido/7.1/usr/lib/err.english.cc)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)
- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)
- [recomp.cpp](recomp.cpp)
- [version_info.c](version_info.c)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `ido-static-recomp` codebase. It serves as a reference for engineers to understand the mapping between MIPS architectural concepts and their recompiled C implementations.

## Core Concepts

### Static Recompilation
The process of translating an executable binary from one architecture (MIPS/IRIX) to another (C source code) without using a runtime interpreter or JIT. In this project, the recompiler `recomp.elf` analyzes MIPS binaries and emits C code that logically equivalents the original instructions.
- **Implementation**: [recomp.cpp:1-203]()
- **Data Flow**: ELF Binary $\rightarrow$ `recomp.elf` $\rightarrow$ C Source $\rightarrow$ Host Compiler $\rightarrow$ Native Binary.

### Guest Memory
The emulated address space used by the recompiled IRIX programs. It is a contiguous block of memory allocated on the host process to simulate the MIPS memory layout.
- **Base Address**: Defined as `MEM_REGION_START` (`0xfb00000`) in [libc_impl.c:57-57]().
- **Size**: 512MB, defined as `MEM_REGION_SIZE` in [libc_impl.c:58-58]().
- **Access**: Managed via macros in `helpers.h` which handle pointer arithmetic and byte-swapping.

### Byte Swapping (Endianness)
IRIX IDO binaries are Big-Endian (MIPS). Modern host systems (x86_64, ARM64) are typically Little-Endian. The codebase uses XOR-based address swizzling to simulate Big-Endian access on Little-Endian hosts.
- **Implementation**: [helpers.h:6-13]()
- **Logic**: `(a) ^ 3` for 8-bit access, `(a) ^ 2` for 16-bit access.

---

## Code Entities and Terminology

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **`recomp`** | The recompiler tool that converts MIPS ELF files to C. | [recomp.cpp]() |
| **`rabbitizer`** | The MIPS instruction decoding library used for disassembly and analysis. | [tools/rabbitizer/]() |
| **`libc_impl`** | The emulation layer providing IRIX-compatible syscalls and C library functions. | [libc_impl.c](), [libc_impl.h]() |
| **`Insn`** | A C++ struct representing a single MIPS instruction, its metadata, and CFG edges. | [recomp.cpp:80-203]() |
| **`EdgeType`** | Enum defining the relationship between instructions (e.g., `NORMAL`, `FUNCTION_CALL`). | [recomp.cpp:66-73]() |
| **`FloatReg`** | A union used to simulate MIPS floating-point registers. | [libc_impl.h:6-10](), [header.h:21-53]() |
| **`fptr_trampoline`** | A function pointer type used to call back into recompiled guest code from host C wrappers. | [libc_impl.h:12-13]() |
| **`wrapper_*`** | Prefix for functions in `libc_impl.c` that intercept and emulate IRIX library calls. | [libc_impl.c:21-123]() |

---

## Architectural Mapping

The following diagram illustrates how recompiled entities bridge the gap between the original MIPS binary concepts and the generated C code.

### From MIPS to C Entity Space
```mermaid
graph TD
    subgraph "MIPS Binary (Guest Space)"
        M_PC["Program Counter (VRAM)"]
        M_REG["GPRs (zero, sp, v0, etc)"]
        M_MEM["MIPS RAM (Big Endian)"]
        M_JAL["JAL Instruction"]
    end

    subgraph "Recompiled C (Host Space)"
        C_FUNC["C Function (VRAM as Name)"]
        C_VARS["Static uint32_t registers"]
        C_MEM["uint8_t* mem (Allocated)"]
        C_WRAP["wrapper_ (libc_impl.c)"]
    end

    M_PC -.->|Translated to| C_FUNC
    M_REG -.->|Mapped to| C_VARS
    M_MEM -.->|Accessed via MEM_U32| C_MEM
    M_JAL -.->|Calls| C_WRAP

    style C_FUNC stroke-dasharray: 5 5
```
**Sources**: [recomp.cpp:205-212](), [helpers.h:6-13](), [libc_impl.c:57-58]()

---

## Memory Management Terms

### Bin-based Allocator
A custom allocator implemented in `libc_impl.c` to manage the `MEM_REGION`. It uses "bins" for power-of-two allocation sizes to satisfy IRIX `malloc` requests.
- **Implementation**: `wrapper_malloc` [libc_impl.h:20-20]().
- **Data Pointer**: `MALLOC_BINS_ADDR` [libc_impl.c:106-106]().

### Path Redirection
A system to map legacy IRIX filesystem paths (like `/usr/lib/cpp`) to the actual location of recompiled binaries on the host system.
- **Variables**: `USR_LIB` and `USR_INCLUDE` environment variables [DOCS.md:11-21]().
- **Functions**: `wrapper_open` [libc_impl.c:30-30](), `init_file` [DOCS.md:15-15]().

---

## Recompiler Pipeline Diagram

This diagram shows the internal data flow of the `recomp.elf` tool as it processes an ELF binary into a C source file.

### Recompilation Data Flow
```mermaid
graph LR
    ELF["ELF Binary"] --> PARSE["ELF Parser"]
    PARSE --> DISASM["Disassemble (rabbitizer)"]
    DISASM --> PASS1["Pass 1: Branch Targets"]
    PASS1 --> PASS2["Pass 2: Returns & Patches"]
    PASS2 --> PASS3["Pass 3: CFG Generation"]
    PASS3 --> PASS4["Pass 4/5: Liveness Analysis"]
    PASS4 --> DUMP["C Code Emission (dump_c)"]
    DUMP --> COUT["Generated .c File"]

    subgraph "recomp.cpp Logic"
        PASS1
        PASS2
        PASS3
        PASS4
    end
```
**Sources**: [recomp.cpp:243-245](), [recomp.cpp:66-78](), [recomp.cpp:116-136]()

---

## Toolchain Specifics

- **IDO**: (Integrated Device Optimization) The compiler toolchain originally developed by SGI for IRIX. Versions 5.3 and 7.1 are the primary targets.
- **`err.english.cc`**: A diagnostic catalog file used by the IDO front-end (`cfe`) and preprocessor (`acpp`) to issue error messages. The build system copies these to the output directory.
  - **Reference**: [Makefile:126-126](), [Makefile:214-215]()
- **`ugen`**: The IDO code generator. The 5.3 version requires "conservative" recompilation due to stack-based Undefined Behavior.
  - **Flag**: `--conservative` in [Makefile:138-138]().

**Sources**:
- [libc_impl.c:1-203]()
- [recomp.cpp:1-245]()
- [Makefile:1-235]()
- [libc_impl.h:1-123]()
- [helpers.h:1-39]()
- [DOCS.md:1-26]()
- [version_info.c:1-65]()