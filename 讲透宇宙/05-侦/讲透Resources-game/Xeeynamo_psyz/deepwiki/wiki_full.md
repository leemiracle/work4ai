# Page: PSY-Z Overview

# PSY-Z Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PORTING_GUIDE.md](PORTING_GUIDE.md)
- [README.md](README.md)
- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/Makefile](psyz/Makefile)
- [psyz/README.md](psyz/README.md)
- [psyz/include/psyz.h](psyz/include/psyz.h)
- [psyz/include/psyz/types.h](psyz/include/psyz/types.h)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/test-clang.bat](psyz/test-clang.bat)
- [psyz/test.bat](psyz/test.bat)
- [psyz/tests/.gitignore](psyz/tests/.gitignore)

</details>



PSY-Z is a high-level porting library and SDK replacement for the PlayStation 1 **PSY-Q** runtime. Unlike an emulator, it allows PS1 source code to be compiled and run natively on modern platforms (Windows, Linux, macOS, PSP) by shimming hardware-specific calls with platform-native equivalents [README.md:3-9]().

## Purpose and Scope

The primary goal of PSY-Z is to facilitate the porting of PS1 games to modern systems while maintaining a single codebase that remains compatible with original hardware [README.md:5-8](). It provides:
*   **API Compatibility**: Drop-in replacements for `libgpu`, `libgte`, `libspu`, `libsnd`, and more [psyz/include/psyz.h:42-51]().
*   **Accuracy through Decompilation**: Utilizes matching decompiled code from PSY-Q 4.0 to ensure behavioral parity [README.md:23-26]().
*   **Platform Agnosticism**: A tiered architecture that separates PS1 logic from platform backends like SDL3 or PSP hardware [psyz/include/psyz.h:25-30]().

For detailed integration steps, see **[Getting Started & Porting Guide](#1.1)**.

---

## System Architecture

PSY-Z follows a four-tier execution model to bridge the gap between MIPS-based hardware expectations and modern architectures [psyz/include/psyz.h:25-30]().

### The Four-Tier Model
| Tier | Responsibility | Code Location |
| :--- | :--- | :--- |
| **1. Game Logic** | The original application code. | `samples/`, `tests/` |
| **2. PSY-Q APIs** | Decompiled original headers and matching C code. | `decomp/src/` |
| **3. Hardware Emulation** | Platform-agnostic logic (e.g., DMA, GPU Command FIFO). | `src/psyz/` |
| **4. Subsystem Backends** | Platform-specific drivers (SDL3, OpenGL, PSP GE). | `src/platform/`, `src/psp/` |

### Architecture Flow Diagram
The following diagram illustrates how a game call flows through the PSY-Z layers to reach the host hardware.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Game["Game Application"]
        API["PSY-Q API Layer"]
        HLE["Hardware Emulation"]
        Backend["Platform Backend"]
    end

    subgraph "Code Entity Space"
        Game -->|calls| libgpu["libgpu.h / prim.c"]
        libgpu -->|dispatches| Psyz_Gpu["Psyz_GpuExeque [src/psyz/libgpu.c]"]
        Psyz_Gpu -->|executes| DrawBackend["sdl3_gpu.c / psp_gpu.c"]
        
        Game -->|calls| libspu["libspu.h / s_ini.c"]
        libspu -->|interacts| SpuMem["Psyz_SpuMemWrite [src/psyz/psyz_spu.c]"]
        SpuMem -->|mixes| AudioBackend["sdl3_audio.c / psp_audio.c"]
    end

    style Game stroke-dasharray: 5 5
    style Backend stroke-width:4px
```
**Sources:** [psyz/include/psyz.h:25-30](), [psyz/src/psyz/libgpu.c:29](), [psyz/src/psyz/psyz_spu.c:166]()

---

## Core Components

### 1. Hardware Shims (`src/psyz`)
These files implement the "logic" of the PS1 hardware. For example, `src/psyz/libgpu.c` manages the command queue and VRAM state, while `src/psyz/psyz_spu.c` handles ADPCM decoding and voice mixing [psyz/CMakeLists.txt:29, 166]().

### 2. Decompiled PSY-Q (`decomp/src`)
To ensure high compatibility, PSY-Z links against original C code recovered from PSY-Q libraries. This includes complex systems like the `libsnd` sequencer and `libgs` 3D scene management [psyz/CMakeLists.txt:30-140]().

### 3. Platform Backends (`src/platform`)
Backends implement the actual rendering and audio output. 
*   **Desktop**: Uses SDL3 for input and audio, with choice of `sdl3_gpu` or `sdl3_gl` for rendering [psyz/CMakeLists.txt:152-158]().
*   **PSP**: Uses native Sony SDKs (`sceGu`, `sceAudio`) for maximum performance [psyz/CMakeLists.txt:189-198]().

---

## Repository & Build System Mapping

The repository is organized to separate original decompiled logic from the new porting layer.

```mermaid
graph LR
    Root["/ (Root)"]
    Root --> src["src/"]
    Root --> decomp["decomp/src/"]
    Root --> include["include/psyz/"]
    
    src --> psyz_core["psyz/ (Hardware Logic)"]
    src --> platform["platform/ (SDL3/OS Wrappers)"]
    src --> psp["psp/ (PSP Hardware)"]
    
    decomp --> libgpu_d["libgpu/ (Original C)"]
    decomp --> libsnd_d["libsnd/ (Original C)"]
    
    include --> headers["psyz.h, gpu.h, spu.h"]
```
**Sources:** [README.md:50-63](), [psyz/CMakeLists.txt:24-141]()

For details on the build process and CMake variables like `PSYZ_RENDERER`, see **[Repository Structure & Build System](#1.2)**.

---

## Supported Platforms

| Platform | Architecture | Backend |
| :--- | :--- | :--- |
| **Windows** | x86, x64, ARM64 | SDL3 + OpenGL/SDL3_GPU [README.md:17]() |
| **Linux** | i686, x86_64 | SDL3 + OpenGL/SDL3_GPU [README.md:15]() |
| **macOS** | ARM64 | SDL3 + SDL3_GPU (Metal) [psyz/CMakeLists.txt:185]() |
| **PSP** | MIPS | Native sceGE / sceAudio [psyz/CMakeLists.txt:190-196]() |

---

## Navigating the Wiki

This documentation is divided into the following major sections:

*   **[Getting Started & Porting Guide](#1.1)**: Essential for developers moving an existing PS1 project to PSY-Z. Covers `OT_TYPE`, `u_long` safety, and build setup.
*   **[Repository Structure & Build System](#1.2)**: Deep dive into the CMake targets, the `psyz_title` helper, and how the `decomp/` folder is integrated.
*   **Core Architecture**: (Section 2) Details on hardware emulation tiers and the BIOS shim.
*   **Subsystems**: Detailed breakdowns of **Graphics (3.x)**, **GTE (4.x)**, **Audio (5.x)**, and **CD-ROM (6.0)**.
*   **Testing**: (Section 9) Overview of the visual regression suite and PCM golden captures.

**Sources:** [README.md:30-34](), [PORTING_GUIDE.md:5-100](), [psyz/CMakeLists.txt:1-10]()

---

# Page: Getting Started & Porting Guide

# Getting Started & Porting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PORTING_GUIDE.md](PORTING_GUIDE.md)
- [README.md](README.md)
- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/Makefile](psyz/Makefile)
- [psyz/README.md](psyz/README.md)
- [psyz/include/psyz/platform.h](psyz/include/psyz/platform.h)
- [psyz/include/psyz/types.h](psyz/include/psyz/types.h)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/test-clang.bat](psyz/test-clang.bat)
- [psyz/test.bat](psyz/test.bat)
- [psyz/tests/.gitignore](psyz/tests/.gitignore)

</details>



The PSY-Z SDK is a drop-in replacement for the PlayStation 1 (PS1) PSY-Q runtime library. It allows software designed for the PS1 to be compiled and run natively on modern platforms (Linux, Windows, macOS, and PSP) without requiring a full emulator or static recompiler [README.md:1-9](). This guide details the integration process and the specific code modifications required to bridge the gap between 32-bit MIPS hardware and modern multi-architecture environments.

## Integration Methods

PSY-Z supports two primary integration paths: CMake for modern native applications and a Makefile-based approach for projects targeting both PS1 hardware and native ports simultaneously.

### CMake Integration
For native-only projects or modern toolchains, PSY-Z is integrated as a library dependency.

1.  **Add Subdirectory**: Include PSY-Z in your `CMakeLists.txt` using `add_subdirectory()` [PORTING_GUIDE.md:108-119]().
2.  **Define `__psyz`**: This macro is mandatory to enable PSY-Z specific type definitions and header overrides [PORTING_GUIDE.md:110-123]().
3.  **Link Library**: Link against the `psyz` target [PORTING_GUIDE.md:121]().

```cmake
add_subdirectory(path/to/psyz build)
add_executable(my_game main.c)
target_link_libraries(my_game PRIVATE psyz)
target_compile_definitions(my_game PRIVATE __psyz)
```
*Sources: [PORTING_GUIDE.md:104-125]()*

### Makefile Integration (Dual-Targeting)
To target both PS1 hardware (via PSY-Q/nugget) and PC (via PSY-Z), use the `psx.mk` helper included in the repository [PORTING_GUIDE.md:126-140]().

```makefile
TARGET = mygame
TYPE = ps-exe
SRCS = main.c
include path/to/psyz/psx.mk
```
*Sources: [PORTING_GUIDE.md:126-142]()*

---

## Required Code Modifications

Because modern platforms (especially 64-bit ones) differ significantly from the PS1's 32-bit fixed memory map, specific code changes are required for compatibility.

### 1. Ordered Table (OT) Types
In original PSY-Q code, Ordered Tables are declared as `u_long*`. In PSY-Z, `u_long` becomes 64-bit on 64-bit platforms [psyz/include/psyz/types.h:18-25](), but the internal logic of the GPU emulation requires a specific abstraction.
*   **Action**: Replace `u_long` with `OT_TYPE` for all OT declarations [PORTING_GUIDE.md:11-20]().

### 2. Custom GPU Primitives
If your code defines custom structures to match GPU hardware primitives (e.g., for custom packet types), the `tag` field must be updated.
*   **Action**: Replace `u_long tag` with `O_TAG tag` [PORTING_GUIDE.md:25-40]().

### 3. Pointer Safety (`u_long` vs `u32`)
On 64-bit systems, pointers are 8 bytes. Storing a pointer in a `u32` or `s32` will truncate the address, causing crashes [PORTING_GUIDE.md:43-47]().
*   **Action**: Use `u_long` for any variable that stores a memory address, as PSY-Z defines `u_long` to be pointer-aligned (`sizeof(u_long) == sizeof(void*)`) [psyz/include/psyz/types.h:57-59]().
*   **Action**: If `u_long` was used in original code to store a strictly 32-bit value (not an address), change it to `u32` or `unsigned int` to avoid unintended 64-bit expansion [PORTING_GUIDE.md:58-60]().

### 4. Header Include Order
To ensure PSY-Z overrides standard types and provides its abstraction layer, `psyz.h` must be included before other PS1 headers [PORTING_GUIDE.md:63-71]().

```c
#include <psyz.h>    // Must be first
#include <libgpu.h>
#include <libgte.h>
```
*Sources: [PORTING_GUIDE.md:9-71](), [psyz/include/psyz/types.h:1-61]()*

---

## Mapping Code Entities to Subsystems

The following diagram illustrates how PSY-Z maps PS1-specific concepts to modern platform implementations.

**System Mapping: PS1 Hardware to PSY-Z Code**
```mermaid
graph TD
    subgraph "PS1 Concept"
        A["Ordering Table (OT)"]
        B["GPU Primitives"]
        C["Memory Card"]
        D["GTE Math"]
    end

    subgraph "PSY-Z Code Entity"
        A1["OT_TYPE"]
        B1["O_TAG"]
        C1["bu00: / bu10:"]
        D1["GTE_USE_HW_SQRT"]
    end

    subgraph "Implementation File"
        A2["psyz/include/psyz/libgpu.h"]
        B2["psyz/include/psyz/libgpu.h"]
        C2["src/psyz/libcard.c"]
        D2["src/psyz/libgte_hw_sqrt.c"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
```
*Sources: [PORTING_GUIDE.md:9-41](), [psyz/src/psyz/libcard.c:49](), [psyz/CMakeLists.txt:144-150]()*

---

## Common Pitfalls & Platform Considerations

### Symbol Overlaps
On PS1, developers often declared multiple symbols that pointed to the same memory address (overlapping symbols). In a native C environment, this is undefined behavior and will cause the linker to create separate, non-overlapping memory regions [PORTING_GUIDE.md:78-87]().
*   **Solution**: Consolidate overlapping symbols into a single array or structure [PORTING_GUIDE.md:90-94]().

### Hardcoded Addresses
Accessing fixed addresses like `*(s32*)0x800A1234` is guaranteed to crash [PORTING_GUIDE.md:96-99](). All hardware registers must be accessed via the provided PSY-Z API (e.g., `Psyz_SpuWrite` or `Psyz_GteCommand`) [psyz/src/psyz/libsnd.c:21-25]().

### MSVC (Windows) Specifics
MSVC has stricter requirements than GCC/Clang:
*   **Anonymous Parameters**: Not allowed (e.g., `void func(int)` must be `void func(int x)`) [PORTING_GUIDE.md:168]().
*   **Zero-length Arrays**: Not supported; use a size of at least 1 [PORTING_GUIDE.md:169]().
*   **Long Type**: On MSVC, `long` is 32-bit even on 64-bit targets. PSY-Z handles this by defining `u_long` as `unsigned long long` on Win64 [psyz/include/psyz/types.h:18-20]().

### File System Incompatibilities
PS1 paths (e.g., `bu00:`) and flags (e.g., `O_CREAT`) are not POSIX-compatible.
*   **Translation**: PSY-Z uses `Psyz_AdjustPath` to map `bu00:` to local directories and provides `psyz_open` to translate flags like `FCREAT` [PORTING_GUIDE.md:144-160]().

**Data Flow: Path Translation**
```mermaid
sequenceDiagram
    participant G as Game Code
    participant P as Psyz_Subsystem
    participant OS as Host OS (Win/Unix)

    G->>P: open("bu00:save.dat", FCREAT)
    Note over P: Psyz_AdjustPath("bu00:save.dat")
    P->>OS: fopen("./bu00/save.dat", "wb")
    OS-->>P: File Handle
    P-->>G: PS1-style FD
```
*Sources: [PORTING_GUIDE.md:144-160](), [psyz/src/platform/psyz.c:25]()*

---

## Build System Configuration (CMake)

| Option | Description | Default |
| :--- | :--- | :--- |
| `GTE_USE_HW_SQRT` | Toggles between software lookup tables and C `sqrt()` [psyz/CMakeLists.txt:22]() | `OFF` |
| `PSYZ_RENDERER` | Selects `sdl3_gpu` or `sdl3_gl` backend [psyz/CMakeLists.txt:153]() | `sdl3_gpu` |
| `CMAKE_BUILD_TYPE` | Standard CMake build type (Debug/Release) [psyz/Makefile:2]() | `Release` |

*Sources: [psyz/CMakeLists.txt:22-159](), [psyz/Makefile:1-17]()*

---

# Page: Repository Structure & Build System

# Repository Structure & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/.gitignore](psyz/.gitignore)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/Makefile](psyz/Makefile)
- [psyz/README.md](psyz/README.md)
- [psyz/cmake/strip_file_prefix.cmake](psyz/cmake/strip_file_prefix.cmake)
- [psyz/cmake/title.cmake](psyz/cmake/title.cmake)
- [psyz/cmake/windows-x86_64.cmake](psyz/cmake/windows-x86_64.cmake)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/test-clang.bat](psyz/test-clang.bat)
- [psyz/test.bat](psyz/test.bat)
- [psyz/tests/.gitignore](psyz/tests/.gitignore)
- [samples/etc_pads/CMakeLists.txt](samples/etc_pads/CMakeLists.txt)
- [samples/gpu_balls/CMakeLists.txt](samples/gpu_balls/CMakeLists.txt)
- [samples/gpu_hello/CMakeLists.txt](samples/gpu_hello/CMakeLists.txt)
- [samples/gpu_shapes/CMakeLists.txt](samples/gpu_shapes/CMakeLists.txt)
- [samples/gpu_transp/CMakeLists.txt](samples/gpu_transp/CMakeLists.txt)

</details>



This section details the organization of the PSY-Z repository and its multi-target build system. The project is designed to bridge original PlayStation 1 source code with modern platforms (Windows, Linux, macOS, and PSP) by leveraging a hybrid architecture of decompiled PSY-Q libraries and modern subsystem implementations.

## Three-Folder Architecture

The repository is divided into three primary directories that separate platform-agnostic logic, platform-specific backends, and original library code.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `src/psyz` | **Emulation & Glue Layer**. Implements the high-level logic for PS1 subsystems (DMA, GPU command processing, SPU mixing) and bridges the `decomp` code to the `platform` backends. | `libgpu.c`, `libspu.c`, `dma.c`, `psyz_spu.c` |
| `src/platform` | **Backend Implementations**. Contains the code that interacts with the host OS and hardware APIs (SDL3, OpenGL, Win32/Unix file I/O). | `sdl3_gpu.c`, `sdl3_gl.c`, `plat_win.c`, `plat_unix.c` |
| `decomp/src` | **Original PSY-Q Code**. Contains C source files that match original Sony PSY-Q 4.0/4.7 binaries. These are compiled directly into PSY-Z to ensure 1:1 behavior for high-level APIs. | `libgte/sincos.c`, `libgpu/prim.c`, `libsnd/ssinit.c` |

### Code Flow Diagram
This diagram illustrates how a call from the game code traverses the three-folder architecture to reach the hardware.

```mermaid
graph TD
    subgraph "Game Space"
        GAME["Game Source Code"]
    end

    subgraph "decomp/src (PSY-Q Logic)"
        LIBGS["libgs.c / GsSortPoly"]
        LIBGTE["libgte.c / RotTransPers"]
    end

    subgraph "src/psyz (Subsystem Emulation)"
        PSYZ_GPU["libgpu.c / DrawOTag"]
        PSYZ_DMA["dma.c / Psyz_DmaExecute"]
    end

    subgraph "src/platform (Hardware Backend)"
        SDL3_GPU["sdl3_gpu.c / vram_render"]
        SDL3_GL["sdl3_gl.c / Draw_FlushBuffer"]
    end

    GAME --> LIBGS
    LIBGS --> PSYZ_GPU
    PSYZ_GPU --> PSYZ_DMA
    PSYZ_DMA --> SDL3_GPU
    PSYZ_DMA --> SDL3_GL
    GAME --> LIBGTE
```
**Sources:** [psyz/src/psyz/libgpu.c:29-36](), [psyz/src/psyz/dma.c:26-26](), [psyz/src/platform/sdl3_gpu.c:176-176](), [psyz/CMakeLists.txt:24-141]()

---

## CMake Build System

The primary build system is CMake, which handles dependency management (SDL3), source selection for different platforms, and feature toggles.

### Renderer Selection (`PSYZ_RENDERER`)
The `PSYZ_RENDERER` cache variable determines which graphics backend is compiled.
- `sdl3_gpu`: (Default) Uses the modern SDL3 GPU API. Recommended for macOS (Metal) and modern Windows/Linux.
- `sdl3_gl`: Uses an OpenGL 3.3 / GLES 3.0 backend.

**Sources:** [psyz/CMakeLists.txt:152-158]()

### GTE Square Root Toggle (`GTE_USE_HW_SQRT`)
The Geometry Transformation Engine (GTE) provides a hardware `sqrt` function. PSY-Z allows toggling between a lookup-table based software implementation and the host CPU's math library.
- `OFF` (Default): Uses `src/psyz/libgte_sw_sqrt.c`, which utilizes `../decomp/src/libgte/sqrtbl.c` to match PS1 accuracy.
- `ON`: Uses `src/psyz/libgte_hw_sqrt.c`, leveraging standard C `sqrtf()` for better performance.

**Sources:** [psyz/CMakeLists.txt:22-22](), [psyz/CMakeLists.txt:144-150]()

### The `psyz_title` Helper
A custom CMake function `psyz_title(<target> <title>)` is provided in `psyz/cmake/title.cmake`. It sets the user-visible name of the application across different platforms:
1. **SDL3**: Sets the window title via the `PSYZ_TITLE` preprocessor definition.
2. **PSP**: Configures the game title displayed in the XMB (Cross Media Bar).

**Sources:** [psyz/cmake/title.cmake:7-24](), [samples/gpu_hello/CMakeLists.txt:12-12]()

---

## Top-Level Makefile

A convenience `Makefile` is provided in the root directory to wrap common CMake commands and development tasks.

| Target | Description | Implementation Details |
| :--- | :--- | :--- |
| `all` | Compiles the library for the native host. | Invokes `cmake -B build/native` and `cmake --build`. |
| `test` | Runs the GoogleTest suite. | Builds two versions of tests: one with `sdl3-gpu` and `GTE_USE_HW_SQRT=ON`, and another with `sdl3-gl` and `GTE_USE_HW_SQRT=OFF`. |
| `test-psp-emu` | Runs tests in PPSSPP. | Uses `src/psp/psp.cmake` toolchain and `runner_psp.py`. |
| `format` | Enforces code style. | Uses `clang-format` on all `.c`, `.cpp`, and `.h` files. |
| `clean` | Removes build artifacts. | Deletes the `build/` and `tests/build/` directories. |

**Sources:** [psyz/Makefile:1-71]()

---

## Entity Mapping: Build to Code

The following diagram maps high-level build configuration entities to the specific files and symbols they control within the source tree.

```mermaid
graph LR
    subgraph "CMake Options"
        OPT_RENDERER["PSYZ_RENDERER"]
        OPT_SQRT["GTE_USE_HW_SQRT"]
    end

    subgraph "Code Entities"
        SRC_GL["src/platform/sdl3_gl.c"]
        SRC_GPU["src/platform/sdl3_gpu.c"]
        SRC_SW_SQRT["src/psyz/libgte_sw_sqrt.c"]
        SRC_HW_SQRT["src/psyz/libgte_hw_sqrt.c"]
        DEF_TITLE["PSYZ_TITLE (Macro)"]
    end

    OPT_RENDERER -- "sdl3_gl" --> SRC_GL
    OPT_RENDERER -- "sdl3_gpu" --> SRC_GPU
    OPT_SQRT -- "OFF" --> SRC_SW_SQRT
    OPT_SQRT -- "ON" --> SRC_HW_SQRT
    FUNC_TITLE["psyz_title()"] -- "sets" --> DEF_TITLE
```
**Sources:** [psyz/CMakeLists.txt:144-178](), [psyz/cmake/title.cmake:18-18]()

---
**Sources:**
- `psyz/CMakeLists.txt` [1-160]()
- `psyz/Makefile` [1-72]()
- `psyz/cmake/title.cmake` [1-25]()
- `psyz/src/psyz/libgpu.c` [24-40]()
- `psyz/src/psyz/libgte.c` [43-43]()
- `psyz/src/psyz/dma.c` [26-26]()

---

# Page: Core Architecture & Emulation Layer

# Core Architecture & Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/psyz.h](psyz/include/psyz.h)
- [psyz/include/psyz/audio.h](psyz/include/psyz/audio.h)
- [psyz/include/psyz/cd.h](psyz/include/psyz/cd.h)
- [psyz/include/psyz/dma.h](psyz/include/psyz/dma.h)
- [psyz/include/psyz/gpu.h](psyz/include/psyz/gpu.h)
- [psyz/include/psyz/input.h](psyz/include/psyz/input.h)
- [psyz/include/psyz/spu.h](psyz/include/psyz/spu.h)
- [psyz/include/psyz/timers.h](psyz/include/psyz/timers.h)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)

</details>



The PSY-Z core architecture is designed to bridge the gap between legacy PlayStation 1 (PS1) software and modern host platforms (PC, PSP, etc.) by providing a high-fidelity emulation of PS1 hardware registers and BIOS behaviors. It employs a multi-tiered execution model that allows decompiled PSY-Q library code to function as if it were running on original MIPS hardware.

### Execution Model

PSY-Z follows a four-tier execution model to translate game logic into host system calls. This structure ensures that the game code remains largely untouched, while the underlying hardware interactions are intercepted and emulated.

1.  **Game Layer**: The original C source code of the PS1 game.
2.  **PSY-Q API Layer**: Decompiled versions of original Sony libraries (e.g., `libgpu`, `libspu`, `libgte`). These libraries interact with what they believe are hardware registers.
3.  **Psyz_ Emulation Layer**: A platform-agnostic layer that emulates PS1 hardware components (DMA, SPU registers, GPU command FIFO). These functions use the `Psyz_` prefix.
4.  **Psyz_Subsystem Backends**: Platform-specific implementations (SDL3, PSP hardware) that perform the actual rendering, audio mixing, and file I/O. These use prefixes like `Psyz_Audio` or `Psyz_Video`.

Execution Flow Diagram:
```mermaid
graph TD
    subgraph ["Game Logic Space"]
        GAME["Game Code"]
    end

    subgraph ["PSY-Q Decomp Layer (decomp/src/)"]
        LIBSND["libsnd.h / libspu.h"]
        LIBGPU["libgpu.h"]
    end

    subgraph ["Hardware Emulation Layer (src/psyz/)"]
        PSYZ_SPU["Psyz_SpuWrite / Psyz_SpuRead"]
        PSYZ_GPU["Psyz_GpuWriteGP0 / Psyz_GpuExeque"]
        PSYZ_DMA["Psyz_DmaWrite"]
    end

    subgraph ["Platform Backend (src/platform/ / src/psp/)"]
        BACK_AUDIO["Psyz_Audio (SDL3 / sceAudio)"]
        BACK_VIDEO["Psyz_Video (OpenGL / SDL3_GPU / sceGu)"]
    end

    GAME --> LIBSND
    GAME --> LIBGPU
    LIBSND --> PSYZ_SPU
    LIBGPU --> PSYZ_GPU
    PSYZ_SPU --> BACK_AUDIO
    PSYZ_GPU --> BACK_VIDEO
    PSYZ_DMA -.-> PSYZ_GPU
    PSYZ_DMA -.-> PSYZ_SPU
```
Sources: [psyz/include/psyz.h:25-30](), [psyz/include/psyz.h:9-23]()

---

### Naming Conventions & Integration

PSY-Z strictly separates public-facing PS1 APIs from internal emulation logic using specific prefixes.

| Prefix | Scope | Description |
| :--- | :--- | :--- |
| `Psyz_` | Platform-Agnostic | Emulates PS1 hardware characteristics (e.g., `Psyz_SpuWrite`). [psyz/include/psyz.h:9-15]() |
| `Psyz_{Subsystem}` | Platform-Specific | Lowest abstraction layer; communicates with host drivers (e.g., `Psyz_AudioInit`). [psyz/include/psyz.h:17-23]() |
| `Psyz` | Types | Platform-agnostic type definitions. [psyz/include/psyz.h:9-9]() |

#### Code Integration Example: SPU Emulation
Decompiled libraries like `libsnd` are modified to use these emulation hooks instead of direct memory-mapped I/O (MMIO). For example, the `SPUW` (SPU Write) macro is redefined to call `Psyz_SpuWrite` when compiled for the PSY-Z environment.

```c
// Example of how decompiled code maps to emulation hooks
#ifdef __psyz
#define SPUW(field, val) Psyz_SpuWrite(offsetof(SPU_RXX, field), val)
#else
#define SPUW(field, val) _svm_sreg->field = (val)
#endif
```
Sources: [psyz/src/psyz/libsnd.c:21-31](), [decomp/src/libsnd/libsnd_private.h:188-203]()

---

### Core Subsystems

The emulation layer is divided into several specialized subsystems, each mimicking a specific piece of the PS1 architecture.

#### System & BIOS API (libapi / libetc)
This subsystem shims the PS1 BIOS. It handles VSync timing, event management (`OpenEvent`), and root counter (timer) emulation. It also provides the `Psyz_PadsGet` interface to poll host input devices and present them to the game in the standard 34-byte PS1 controller buffer format.
*   **Key Entities**: `Psyz_PadsGet`, `Psyz_RcntAdd`.
*   **For details, see [System & BIOS API (libapi / libetc)](#2.1)**.
Sources: [psyz/include/psyz/input.h:50-63](), [psyz/include/psyz/timers.h:22-22]()

#### DMA & Memory Card (libcard / dma)
Emulates the PS1 Direct Memory Access controller and the Memory Card interface. DMA transfers are intercepted via `Psyz_DmaWrite`, which routes data between subsystems (e.g., moving CD-ROM data to SPU RAM). The memory card layer handles filesystem path translation, mapping `bu00:` and `bu10:` to host directories.
*   **Key Entities**: `Psyz_DmaWrite`, `PsyzDmaChannel`.
*   **For details, see [DMA & Memory Card (libcard / dma)](#2.2)**.
Sources: [psyz/include/psyz/dma.h:18-38]()

#### Graphics & GPU (libgpu / libgs)
Intercepts GP0 and GP1 commands. Instead of writing to a physical GPU, `Psyz_GpuWriteGP0` buffers commands into a software queue that is eventually flushed to a modern rendering backend (OpenGL or SDL3 GPU).
*   **Key Entities**: `Psyz_GpuWriteGP0`, `Psyz_GpuExeque`, `Psyz_GpuDisplayCommand`.
*   **For details, see [Graphics Subsystem](#3)**.
Sources: [psyz/include/psyz/gpu.h:24-53]()

#### Audio & SPU (libspu / libsnd)
Provides a cycle-accurate 24-voice ADPCM SPU emulator. It manages a 512KB SPU RAM buffer and generates 44100Hz stereo PCM audio. The platform backend pulls these samples via `Psyz_SpuPullSamples` to feed the host's audio driver.
*   **Key Entities**: `Psyz_SpuWrite`, `Psyz_SpuPullSamples`, `Psyz_SpuFifoWriteBulk`.
*   **For details, see [Audio Subsystem](#5)**.
Sources: [psyz/include/psyz/spu.h:19-21](), [psyz/include/psyz/spu.h:47-47](), [psyz/include/psyz/spu.h:140-140]()

#### CD-ROM (libcd)
Simulates the CD-ROM drive, including CUE/BIN parsing and XA-ADPCM audio decoding. It allows the game to perform sector-based reads which are translated into host file offsets.
*   **Key Entities**: `Psyz_CdSetDiskPath`, `Psyz_CdPullSamples`.
*   **For details, see [CD-ROM Subsystem (libcd)](#6)**.
Sources: [psyz/include/psyz/cd.h:37-57]()

---

# Page: System & BIOS API (libapi / libetc)

# System & BIOS API (libapi / libetc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libapi/pad.c](decomp/src/libapi/pad.c)
- [decomp/src/libcard/init.c](decomp/src/libcard/init.c)
- [decomp/src/libetc/intr.c](decomp/src/libetc/intr.c)
- [decomp/src/libetc/pad.c](decomp/src/libetc/pad.c)
- [decomp/src/libsnd/ssstart.c](decomp/src/libsnd/ssstart.c)
- [decomp/src/libsnd/sstickcb.c](decomp/src/libsnd/sstickcb.c)
- [psyz/include/common.h](psyz/include/common.h)
- [psyz/include/kernel.h](psyz/include/kernel.h)
- [psyz/include/libapi.h](psyz/include/libapi.h)
- [psyz/include/libetc.h](psyz/include/libetc.h)
- [psyz/include/libgs.h](psyz/include/libgs.h)
- [psyz/include/libhmd.h](psyz/include/libhmd.h)
- [psyz/include/libmcrd.h](psyz/include/libmcrd.h)
- [psyz/include/mcgui.h](psyz/include/mcgui.h)
- [psyz/include/psyz/system.h](psyz/include/psyz/system.h)
- [psyz/src/platform/plat_unix.c](psyz/src/platform/plat_unix.c)
- [psyz/src/platform/plat_win.c](psyz/src/platform/plat_win.c)
- [psyz/src/psyz/libapi.c](psyz/src/psyz/libapi.c)
- [psyz/src/psyz/libcard.c](psyz/src/psyz/libcard.c)
- [psyz/src/psyz/libetc.c](psyz/src/psyz/libetc.c)
- [psyz/tests/test_libapi.cpp](psyz/tests/test_libapi.cpp)

</details>



The System and BIOS API layer in PSY-Z serves as a shim between the original PlayStation 1 BIOS calls and the host operating system. It emulates fundamental hardware behaviors such as vertical synchronization (VSync), event management, root counters, and peripheral I/O (Controllers and Filesystem).

## VSync Timing & Callbacks

The `VSync` function is the primary mechanism for frame synchronization. In PSY-Z, it bridges the game's execution loop with the platform's video backend.

*   **Implementation**: `VSync` calls `Psyz_VideoVSync` to wait for the host's vertical blanking period [psyz/src/psyz/libapi.c:51-69]().
*   **Callback Chain**: When a VSync occurs, the system triggers a sequence of callbacks:
    1.  **Input Polling**: `ReadPadsOnVsync()` is called to refresh controller states [psyz/src/psyz/libapi.c:61]().
    2.  **Internal PSY-Z Callback**: `g_PsyzVsyncCb` (registered via `Psyz_SetVSyncCb`) executes [psyz/src/psyz/libapi.c:62-64]().
    3.  **Game Callback**: `g_VsyncCallback` (registered via `VSyncCallback`) executes [psyz/src/psyz/libapi.c:65-67]().

### VSync Execution Flow
"VSync Lifecycle"
```mermaid
graph TD
    A["Game calls VSync(mode)"] --> B["Psyz_VideoVSync(mode)"]
    B --> C{"mode == 0?"}
    C -- "Yes" --> D["ReadPadsOnVsync()"]
    D --> E["Execute g_PsyzVsyncCb"]
    E --> F["Execute g_VsyncCallback"]
    F --> G["Return elapsed frames"]
    C -- "No" --> G
```
Sources: [psyz/src/psyz/libapi.c:37-69](), [psyz/include/libetc.h:76-110]()

## Event Management

PSY-Z shims the PS1 BIOS event system (`OpenEvent`, `TestEvent`, `EnableEvent`, etc.), which games use for asynchronous notifications (e.g., Memory Card I/O completion).

*   **Event Storage**: Events are stored in a static array of `struct EvCB` [psyz/src/psyz/libapi.c:162]().
*   **Allocation**: `GetFirstFreeEvent` performs an $O(1)$ optimistic search using `event_first_empty` before falling back to a linear search [psyz/src/psyz/libapi.c:163-179]().
*   **Emulated Behavior**: Since host I/O is typically synchronous or handled differently, many events (like `SwCARD` and `HwCARD`) are set to a "completed" status (`status = 1`) immediately upon opening to prevent games from hanging while waiting for hardware interrupts [psyz/src/psyz/libapi.c:198-232]().

Sources: [psyz/src/psyz/libapi.c:161-260](), [psyz/include/kernel.h:82-89]()

## Root Counter Emulation (RCnt)

The PS1 hardware contains root counters (timers). PSY-Z emulates `RCntCNT2` (System Clock / 8) and `RCntCNT3` (VSync-based) to support games that rely on hardware timers for logic or audio synchronization.

*   **RCntCNT2**: Emulated at a clock rate of 4,233,600 Hz [psyz/src/psyz/libetc.c:79]().
*   **RCntCNT3**: Linked to the video mode (50Hz for PAL, 60Hz for NTSC) [psyz/src/psyz/libetc.c:162]().
*   **Update Logic**: `Psyz_RcntAdd(n)` is called (typically by the SPU or Video pump) to advance counters by `n` samples. If a counter exceeds its target, the registered `handler` is executed [psyz/src/psyz/libetc.c:181-199]().

Sources: [psyz/src/psyz/libetc.c:79-109](), [psyz/src/psyz/libetc.c:150-199]()

## Controller Port Abstraction

PSY-Z abstracts the PS1 Serial I/O (SIO) controller interface into a platform-agnostic polling model.

| Entity | Role |
| :--- | :--- |
| `ControllerPort` | Internal struct storing the latest frame data and controller type [psyz/src/psyz/libapi.c:12-15](). |
| `PsyzControllerKind` | Enum defining pad types (Digital, Analog, etc.) [psyz/src/psyz/libapi.c:71-85](). |
| `InitPAD` | Registers user buffers for automatic updates during VSync [psyz/src/psyz/libapi.c:113-130](). |
| `PadRead` | Aggregates data from both ports into a single bitmask, handling D-Pad SOCD (Simultaneous Opposite Cardinal Direction) [psyz/src/psyz/libetc.c:29-46](). |
| `Psyz_PadsPoll` | Platform-specific function that fetches physical input (SDL3, PSP, etc.) [psyz/src/psyz/libapi.c:98](). |

### Input Data Flow
"Input Polling Lifecycle"
```mermaid
graph LR
    A["Platform (SDL3/PSP)"] -- "Psyz_PadsSet" --> B["ControllerPort.frame"]
    B -- "VSync / ReadPadsOnVsync" --> C["User Buffer (bufA/bufB)"]
    C -- "PadRead" --> D["UnpackPadBits"]
    D -- "SOCD Filtering" --> E["Game Logic (bitmask)"]
```
Sources: [psyz/src/psyz/libapi.c:37-44](), [psyz/src/psyz/libapi.c:87-111](), [psyz/src/psyz/libetc.c:11-46]()

## Filesystem & Path Translation

The PS1 uses specific device prefixes (e.g., `bu00:`, `cdrom:`). PSY-Z translates these to host-compatible paths using `Psyz_AdjustPath`.

### Path Adjustment Rules
1.  **Memory Cards**: `bu00:` and `bu10:` are mapped to local directories `bu00/` and `bu10/` [psyz/src/psyz/libcard.c:19-29]().
2.  **Truncation**: Filenames are truncated to 19 characters to ensure they fit within the `DIRENTRY.name[20]` buffer (including null terminator) [psyz/include/psyz/system.h:61-65]().
3.  **Custom Callbacks**: Developers can override path logic using `Psyz_AdjustPathCB` [psyz/include/psyz/system.h:87-88]().

### Platform Implementations
The filesystem shims (`psyz_open`, `psyz_read`, etc.) are implemented per-platform:
*   **Unix (`plat_unix.c`)**: Uses `scandir` and `alphasort` to emulate the PS1's alphabetical directory listing [psyz/src/platform/plat_unix.c:85-88]().
*   **Windows (`plat_win.c`)**: Uses `_findfirst`/`_findnext` and `qsort` for the same purpose [psyz/src/platform/plat_win.c:67-109]().

### Path Translation Mapping
"Path Translation Logic"
```mermaid
graph TD
    Start["Path: 'bu00:BASLUS-00000PSYZ01'"] --> CB{"Custom Callback?"}
    CB -- "Yes" --> Res["Use Callback Result"]
    CB -- "No" --> Internal["Internal Psyz_AdjustPath"]
    Internal --> Prefix{"Starts with 'buXX:'?"}
    Prefix -- "Yes" --> Map["Map to './buXX/' folder"]
    Prefix -- "No" --> Keep["Keep as is"]
    Map --> Trunc["Truncate filename to 19 chars"]
    Keep --> Trunc
    Trunc --> Final["Host Path: 'bu00/BASLUS-00000PSYZ0'"]
```
Sources: [psyz/src/psyz/libapi.c:228-240] (implied via `Psyz_AdjustPath`), [psyz/include/psyz/system.h:52-71](), [psyz/src/platform/plat_unix.c:112-126](), [psyz/tests/test_libapi.cpp:117-188]()

---

# Page: DMA & Memory Card (libcard / dma)

# DMA & Memory Card (libcard / dma)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/libapi.h](psyz/include/libapi.h)
- [psyz/include/memory.h](psyz/include/memory.h)
- [psyz/src/platform/plat_unix.c](psyz/src/platform/plat_unix.c)
- [psyz/src/platform/plat_win.c](psyz/src/platform/plat_win.c)
- [psyz/src/psyz/dma.c](psyz/src/psyz/dma.c)
- [psyz/src/psyz/libcard.c](psyz/src/psyz/libcard.c)
- [psyz/tests/expected/draw_disp_env_0.png](psyz/tests/expected/draw_disp_env_0.png)
- [psyz/tests/expected/draw_disp_env_1.png](psyz/tests/expected/draw_disp_env_1.png)
- [psyz/tests/expected/draw_disp_env_2.png](psyz/tests/expected/draw_disp_env_2.png)
- [psyz/tests/expected/draw_disp_env_3.png](psyz/tests/expected/draw_disp_env_3.png)
- [psyz/tests/test_libapi.cpp](psyz/tests/test_libapi.cpp)

</details>



This section describes the emulation of Direct Memory Access (DMA) and the Memory Card subsystem. It covers the abstraction of hardware DMA transfers into host-side memory operations and the mapping of the PlayStation memory card filesystem to native Unix and Windows directories.

## DMA Transfer Emulation

DMA emulation in PSY-Z is handled by the `Psyz_Dma` interface. While the original hardware uses a complex set of registers for multiple channels, PSY-Z abstracts these into a unified writer function that triggers immediate host-side transfers for supported channels.

### DMA Implementation Details
- **Synchronous Execution**: On PC/Host platforms, DMA transfers are treated as synchronous operations. The transfer completes before `Psyz_DmaWrite` returns [psyz/src/psyz/dma.c:31-33]().
- **SPU DMA (`DMA_CHANNEL_SPU`)**: This is the primary implemented channel. It handles data movement between host RAM and SPU RAM using `Psyz_SpuMemWrite` and `Psyz_SpuMemRead` [psyz/src/psyz/dma.c:26-30]().
- **Address Calculation**: The SPU DMA calculates the SPU internal address by reading the SPU register `0x1A6` and shifting it [psyz/src/psyz/dma.c:18](). It also supports a simulated backward direction if the control register specifies it [psyz/src/psyz/dma.c:23-25]().

### DMA Logic Flow
The following diagram illustrates how a DMA request is routed from the hardware-abstracted register write to the subsystem backend.

**DMA Transfer Control Flow**
```mermaid
graph TD
    A["Psyz_DmaWrite(ch, offset, value)"] --> B{ch == DMA_CHANNEL_SPU?}
    B -- "Yes" --> C["DmaSpu(offset, value)"]
    B -- "No" --> D["LOG_ONCE(Not Supported)"]
    
    C --> E{offset}
    E -- "0 (MADR)" --> F["Store _addr"]
    E -- "1 (BCR)" --> G["Calculate _len"]
    E -- "2 (CHCR)" --> H["Execute Transfer"]
    
    H --> I{"value & 1 (Direction)"}
    I -- "1 (To SPU)" --> J["Psyz_SpuMemWrite(spuAddr, memAddr, len)"]
    I -- "0 (From SPU)" --> K["Psyz_SpuMemRead(spuAddr, memAddr, len)"]
```
Sources: [psyz/src/psyz/dma.c:1-69]()

## Memory Card Emulation (libcard)

Memory card emulation provides a bridge between the BIOS-level `_card_*` functions and the host filesystem.

### Directory Mapping
PSY-Z maps the PlayStation virtual devices `bu00:` and `bu10:` to physical directories on the host machine.
- **bu00**: Maps to a local folder named `bu00` representing Memory Card Slot 1.
- **bu10**: Maps to a local folder named `bu10` representing Memory Card Slot 2.

The initialization function `_bu_init()` is responsible for creating these directories on the host filesystem if they do not exist [psyz/src/psyz/libcard.c:19-29]().

### Low-Level Card I/O
The `libcard` implementation provides several key functions for card management:
- **`_card_read` / `_card_write`**: Low-level block access (currently placeholder/stubbed in the `psyz` layer) [psyz/src/psyz/libcard.c:140-148]().
- **`_card_sector_write`**: A higher-level write routine that includes an XOR checksum retry loop. It attempts to write a block up to 8 times, verifying the checksum after each attempt by reading the data back [psyz/src/psyz/libcard.c:91-138]().
- **`validate_chan`**: Ensures that the provided channel (port and slot) is within the valid PS1 range (2 ports, 4 slots per port via MultiTap) [psyz/src/psyz/libcard.c:7-17]().

Sources: [psyz/src/psyz/libcard.c:1-148](), [psyz/include/libapi.h:13-210]()

## Filesystem & Directory Enumeration

PSY-Z emulates the `firstfile` and `nextfile` BIOS lifecycle by scanning host directories and translating the results into `DIRENTRY` structures.

### Platform-Specific Lifecycle
The implementation of directory scanning differs significantly between Unix and Windows backends to handle native API variations.

| Feature | Unix Backend (`plat_unix.c`) | Windows Backend (`plat_win.c`) |
| :--- | :--- | :--- |
| **Scanning API** | `scandir` [psyz/src/platform/plat_unix.c:87]() | `_findfirst` / `_findnext` [psyz/src/platform/plat_win.c:67-97]() |
| **Sorting** | `alphasort` [psyz/src/platform/plat_unix.c:88]() | `qsort` with `strcmp` [psyz/src/platform/plat_win.c:108-109]() |
| **Filtering** | Skips hidden files (`.`) and non-regular files [psyz/src/platform/plat_unix.c:50-58]() | Skips directories and hidden files [psyz/src/platform/plat_win.c:81]() |
| **Path Handling** | `Psyz_AdjustPath` [psyz/src/platform/plat_unix.c:114]() | `Psyz_AdjustPath` [psyz/src/platform/plat_win.c:145]() |

### Directory Enumeration Flow
The enumeration uses a singleton state `singleton_dir` to track the current search progress across calls to `nextfile`.

**Directory Enumeration Entity Map**
```mermaid
graph LR
    subgraph "BIOS API Space"
        FF["firstfile(path, entry)"]
        NF["nextfile(entry)"]
    end

    subgraph "Platform Implementation"
        MUF["my_firstfile"]
        MUN["my_nextfile"]
        SD["singleton_dir (DIRENTRY_RESERVED)"]
        PE["populate_entry"]
    end

    subgraph "Host OS"
        UX["scandir / alphasort (Unix)"]
        WIN["_findfirst / qsort (Win)"]
    end

    FF --> MUF
    NF --> MUN
    MUF --> SD
    MUF --> UX
    MUF --> WIN
    MUN --> SD
    SD --> PE
    PE --> FF
```

### Path Adjustment and Truncation
The `Psyz_AdjustPath` utility converts PlayStation-style paths (e.g., `bu00:BASLUS-00000`) into host-compatible paths. 
- **Truncation**: PS1 filenames are limited to approximately 20 characters. PSY-Z enforces truncation of long filenames during path adjustment to ensure compatibility with BIOS expectations [psyz/src/platform/plat_unix.c:31-35](), [psyz/tests/test_libapi.cpp:172-188]().
- **Mapping**: `bu00:` is converted to `bu00/` (Unix) or `bu00\` (Windows) [psyz/tests/test_libapi.cpp:117-125]().

Sources: [psyz/src/platform/plat_unix.c:1-140](), [psyz/src/platform/plat_win.c:1-170](), [psyz/tests/test_libapi.cpp:50-246]()

---

# Page: Graphics Subsystem

# Graphics Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libgpu/sys.c](decomp/src/libgpu/sys.c)
- [psyz/include/libgpu.h](psyz/include/libgpu.h)
- [psyz/include/libpress.h](psyz/include/libpress.h)
- [psyz/src/draw.h](psyz/src/draw.h)
- [psyz/src/psyz/libgpu.c](psyz/src/psyz/libgpu.c)
- [psyz/src/psyz/libgs.c](psyz/src/psyz/libgs.c)
- [psyz/src/psyz/libpress.c](psyz/src/psyz/libpress.c)
- [psyz/tests/expected/load_move_image_priority.png](psyz/tests/expected/load_move_image_priority.png)

</details>



The Graphics Subsystem in PSY-Z provides a multi-layered emulation of the PlayStation GPU hardware and its associated software libraries. It bridges the gap between legacy PSY-Q C code and modern rendering APIs like SDL3 GPU and OpenGL 3.3. The stack is designed to be modular, allowing high-level 3D scene management via `libgs` to decompose into low-level primitives in `libgpu`, which are then dispatched to platform-specific backends.

## Architecture Overview

The graphics stack follows a four-tier execution model. At the top, game code uses high-level 3D functions. These translate into GPU primitive packets, which are queued and eventually flushed to a hardware-accelerated backend that simulates the PlayStation's VRAM and rasterization behavior.

### High-Level 3D: libgs
The High-Level Graphics Library (`libgs`) manages 3D objects, coordinate systems, and light sources. It utilizes the Geometry Transformation Engine (GTE) for math and sorts primitives into a `GsOT` (Ordering Table) for depth-correct rendering.
For details, see [High-Level Graphics Library (libgs)](#3.2).

### Low-Level Primitives: libgpu
The GPU Command Layer (`libgpu`) is the core abstraction for the PlayStation's 2D/3D primitive model. It handles the management of the Ordering Table (OT), primitive structures (like `POLY_GT4`, `SPRITE`, `LINE_F2`), and VRAM transfer commands (`LoadImage`, `StoreImage`).
For details, see [GPU Command Layer (libgpu)](#3.1).

### Rendering Backends
PSY-Z supports two primary backends for translating PS1 draw commands into modern GPU instructions:
*   **SDL3 GPU**: A modern backend using the SDL3 GPU API for high-performance, cross-platform rendering with native shader support. See [SDL3 GPU Rendering Backend (sdl3_gpu)](#3.3).
*   **OpenGL**: A legacy-compatible backend targeting OpenGL 3.3 or GLES 3.0, using FBOs to emulate the PS1 VRAM. See [OpenGL Rendering Backend (sdl3_gl)](#3.4).

## Data Flow & Command Dispatch

The graphics system operates as a FIFO. Primitives are "drawn" by adding them to an Ordering Table (OT). When the frame is ready, the OT is parsed, and commands are sent to the backend.

### Graphics Command Lifecycle Diagram
This diagram shows how high-level calls in `libgs.c` and `libgpu.c` eventually reach the `Draw_` abstraction layer in `draw.h`.

```mermaid
graph TD
    subgraph "High-Level (libgs)"
        GS_INIT["GsInitGraph()"]
        GS_SWAP["GsSwapDispBuff()"]
        GS_DRAW["GsDrawOt()"]
    end

    subgraph "Low-Level (libgpu)"
        GPU_OT["DrawOTag()"]
        GPU_PRIM["DrawPrim()"]
        GPU_ENQ["GPU_Enqueue()"]
        DISPATCH["DispatchPackets()"]
    end

    subgraph "Abstraction (draw.h)"
        D_PUSH["Draw_PushPrim()"]
        D_FLUSH["Draw_FlushBuffer()"]
        D_IMAGE["Draw_LoadImage() / Draw_MoveImage()"]
    end

    GS_DRAW --> GPU_OT
    GPU_OT --> GPU_ENQ
    GPU_PRIM --> GPU_ENQ
    GPU_ENQ --> DISPATCH
    DISPATCH --> D_PUSH
    DISPATCH --> D_IMAGE
    GS_SWAP --> D_FLUSH
```
**Sources:** [psyz/src/psyz/libgpu.c:125-187](), [psyz/src/psyz/libgs.c:129-157](), [psyz/src/draw.h:73-81]()

## Key Code Entities

| Entity | Role | File |
| :--- | :--- | :--- |
| `struct Gpu` | Jump table for GPU functions (addque, sync, reset, etc.) | [psyz/src/psyz/libgpu.c:23-42]() |
| `Psyz_GpuExeque` | Flushes the internal GPU command queue to the backend | [psyz/src/psyz/libgpu.c:125-132]() |
| `DispatchPackets` | Parses raw `u_long` buffers into specific `Draw_` commands | [psyz/src/psyz/libgpu.c:54-123]() |
| `DR_ENV` | Structure for direct GPU environment configuration | [psyz/include/libgpu.h:149-151]() |
| `GsOT` | High-level Ordering Table structure for `libgs` | [psyz/src/psyz/libgs.c:64-75]() |
| `Draw_` API | Backend-agnostic interface defined in `draw.h` | [psyz/src/draw.h:37-81]() |

## VRAM and Display Management

The PS1 VRAM is a 1024x512 (or 1024x1024) area of 16-bit pixels. PSY-Z emulates this using the `Draw_` API, which manages display environments (`DISPENV`) and drawing environments (`DRAWENV`).

### VRAM Command Mapping
The `DispatchPackets` function in `libgpu.c` maps hardware-style GP0 commands to backend calls:

| GP0 Command | Hardware Function | PSY-Z Internal Call |
| :--- | :--- | :--- |
| `0x02` | Frame Buffer Fill | `Draw_ClearImage` |
| `0x80` | VRAM-to-VRAM Move | `Draw_MoveImage` |
| `0xA0` | CPU-to-VRAM Load | `Draw_LoadImage` |
| `0xC0` | VRAM-to-CPU Store | `Draw_StoreImage` |
| `0xE1` | Texpage Setting | `Draw_SetTexpageMode` |
| `0x20-0x7F` | Rendering Primitives | `Draw_PushPrim` |

**Sources:** [psyz/src/psyz/libgpu.c:61-121](), [psyz/src/draw.h:66-76]()

### System Integration Diagram
Associating system-level structures with their code identifiers.

```mermaid
graph LR
    subgraph "Application Space"
        APP["Game Logic"]
    end

    subgraph "libgpu / libgs Entities"
        OT["OT_TYPE / GsOT"]
        PRIM["POLY_GT4 / SPRITE"]
        ENV["DRAWENV / DISPENV"]
    end

    subgraph "Internal Processing"
        Q_BUF["queue_buf [0x4000]"]
        EXE["Psyz_GpuExeque()"]
    end

    APP --> OT
    APP --> PRIM
    APP --> ENV
    OT --> EXE
    PRIM --> EXE
    EXE --> Q_BUF
```
**Sources:** [psyz/src/psyz/libgpu.c:53-54](), [psyz/src/psyz/libgs.c:21-22](), [psyz/include/libgpu.h:123-145]()

## Technical Considerations
*   **64-bit Compatibility**: The `GPU_Enqueue` function handles the alignment of `u_long` (which is 8 bytes on 64-bit systems) to ensure that PS1 primitive structures (which expect 4-byte fields) are correctly translated into the `queue_buf` [psyz/src/psyz/libgpu.c:160-185]().
*   **Synchronous Emulation**: Current GPU emulation is synchronous; `Psyz_GpuExeque` is called on demand, which may result in stale `GPU_STATUS` values if queried immediately after enqueuing [psyz/src/psyz/libgpu.c:7-14]().

---
**Child Pages:**
*   [GPU Command Layer (libgpu)](#3.1)
*   [High-Level Graphics Library (libgs)](#3.2)
*   [SDL3 GPU Rendering Backend (sdl3_gpu)](#3.3)
*   [OpenGL Rendering Backend (sdl3_gl)](#3.4)

---

# Page: GPU Command Layer (libgpu)

# GPU Command Layer (libgpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/permuter_settings.toml](decomp/permuter_settings.toml)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libgpu/font.c](decomp/src/libgpu/font.c)
- [decomp/src/libgpu/sys.c](decomp/src/libgpu/sys.c)
- [decomp/src/libgpu/tmd.c](decomp/src/libgpu/tmd.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [psyz/include/libgpu.h](psyz/include/libgpu.h)
- [psyz/include/libpress.h](psyz/include/libpress.h)
- [psyz/src/draw.h](psyz/src/draw.h)
- [psyz/src/psyz/libgpu.c](psyz/src/psyz/libgpu.c)
- [psyz/src/psyz/libpress.c](psyz/src/psyz/libpress.c)
- [samples/gpu_transp/make-img.sh](samples/gpu_transp/make-img.sh)

</details>



The GPU Command Layer (`libgpu`) serves as the primary abstraction for PlayStation graphics hardware. It handles primitive definitions, ordering table (OT) management, and the execution of GPU command streams through a specialized FIFO mechanism.

## Core Abstraction: The Gpu Jump Table

The library uses a jump table structure, `struct Gpu`, to dispatch commands to the underlying hardware or emulation backend. This allows `libgpu` to maintain compatibility across different GPU versions (Retail, Arcade, PSone) and the PSY-Z emulation layer.

### System Jump Table Structure
The jump table defines the interface for all low-level GPU operations, including queue management, VRAM transfers, and synchronization [psyz/src/psyz/libgpu.c:23-42]().

| Function Pointer | Purpose |
| :--- | :--- |
| `addque` | Enqueues a single GPU command packet [psyz/src/psyz/libgpu.c:25-26](). |
| `exeque` | Executes the current command queue [psyz/src/psyz/libgpu.c:35](). |
| `clr` | Clears a VRAM region with a specific color [psyz/src/psyz/libgpu.c:29](). |
| `dws` | Data Write Store (CPU to VRAM transfer) [psyz/src/psyz/libgpu.c:34](). |
| `drs` | Data Read Store (VRAM to CPU transfer) [psyz/src/psyz/libgpu.c:33](). |
| `sync` | Synchronizes the drawing process [psyz/src/psyz/libgpu.c:41](). |

**Sources:** [psyz/src/psyz/libgpu.c:23-42](), [decomp/src/libgpu/sys.c:6-25]()

## Primitive Types and Macros

`libgpu` defines a wide array of primitive types (polygons, lines, and sprites) using specialized structures and macros. Each primitive begins with a `P_TAG` (or `O_TAG` for ordering tables) which contains the length of the packet, the GPU command code, and a pointer to the next primitive.

### Primitive Definitions
Common primitives supported include:
*   **Polygons:** `POLY_F3` (Flat, 3 vertices), `POLY_GT4` (Gouraud, Textured, 4 vertices) [psyz/include/libgpu.h:152-159]().
*   **Lines:** `LINE_F2`, `LINE_G2` (Flat/Gouraud) [psyz/include/libgpu.h:160-168]().
*   **Sprites/Tiles:** `SPRT`, `TILE`, `TILE_1`, `TILE_8`, `TILE_16` [psyz/include/libgpu.h:169-173]().

### Primitive Handling Macros
Macros are used to manipulate the linked-list nature of GPU packets:
*   `setlen(p, len)`: Sets the packet length in 32-bit words [psyz/include/libgpu.h:123]().
*   `setcode(p, code)`: Sets the GPU command opcode [psyz/include/libgpu.h:125]().
*   `addPrim(ot, p)`: Inserts a primitive into an Ordering Table [psyz/include/libgpu.h:140]().
*   `nextPrim(p)`: Advances to the next primitive in the chain [psyz/include/libgpu.h:131-136]().

**Sources:** [psyz/include/libgpu.h:123-173]()

## GPU Command FIFO and Execution

In PSY-Z, the GPU is emulated as a FIFO. Commands are typically accumulated and then dispatched to the rendering backend.

### Command Dispatch Flow
The function `Psyz_GpuExeque` is the main entry point for flushing the command buffer. It resets the internal draw buffer, dispatches the accumulated packets via `DispatchPackets`, and finally flushes the backend buffer [psyz/src/psyz/libgpu.c:125-132]().

### DispatchPackets Implementation
`DispatchPackets` parses the 8-bit command code from the packet header to determine the operation [psyz/src/psyz/libgpu.c:54-61]():
*   **0x02:** Calls `Draw_ClearImage` for VRAM rectangle fills [psyz/src/psyz/libgpu.c:68-77]().
*   **0x80:** Calls `Draw_MoveImage` for VRAM-to-VRAM copies [psyz/src/psyz/libgpu.c:78-87]().
*   **0xE1:** Updates `GPU_STATUS` and calls `Draw_SetTexpageMode` [psyz/src/psyz/libgpu.c:94-97]().
*   **0x20-0x7F:** Forwards drawing primitives to `Draw_PushPrim` [psyz/src/psyz/libgpu.c:116-119]().

### Data Flow Diagram
This diagram illustrates the flow from high-level primitive macros to the internal execution queue.

```mermaid
graph TD
    subgraph "libgpu API Space"
        A["addPrim() / addPrims()"] --> B["OT_TYPE / O_TAG"]
        C["DrawOTag()"] --> D["GPU_Enqueue()"]
    end

    subgraph "Psyz GPU Core"
        D --> E["queue_buf [0x4000]"]
        F["Psyz_GpuExeque()"] --> G["DispatchPackets()"]
        E -.-> G
    end

    subgraph "Backend Bridge"
        G --> H["Draw_PushPrim()"]
        G --> I["Draw_ClearImage()"]
        G --> J["Draw_MoveImage()"]
        H --> K["Draw_FlushBuffer()"]
    end

    Sources["Sources: psyz/src/psyz/libgpu.c:54-132, psyz/include/libgpu.h:140-141"]
```

**Sources:** [psyz/src/psyz/libgpu.c:54-132](), [psyz/src/draw.h:78-81]()

## VRAM Transfer Commands

`libgpu` provides synchronous and asynchronous functions for moving data between CPU memory and VRAM.

*   **LoadImage:** Transfers data from CPU to VRAM. It calls `GPU_DataWrite`, which triggers a `Psyz_GpuExeque` to ensure previous commands are finished before starting the transfer via `Draw_LoadImage` [psyz/src/psyz/libgpu.c:188-192]().
*   **StoreImage:** Transfers data from VRAM to CPU memory. It calls `GPU_DataRead`, which similarly synchronizes before calling `Draw_StoreImage` [psyz/src/psyz/libgpu.c:193-197]().
*   **MoveImage:** Performs a VRAM-to-VRAM block copy. This is enqueued as command `0x80` in the GPU FIFO [psyz/src/psyz/libgpu.c:78-87]().

**Sources:** [psyz/src/psyz/libgpu.c:78-87, 188-197]()

## Environment Configuration (DR_ENV)

The `DR_ENV` primitive is a specialized packet used to store the complete drawing environment (`DRAWENV`). It is often used to switch between front and back buffers in a double-buffering setup.

### DR_ENV and SetDrawEnv
The function `SetDrawEnv2` (referenced in [decomp/src/libgpu/sys.c:50]()) populates a `DR_ENV` structure. This structure contains a sequence of GPU commands (opcodes `0xE1` through `0xE5`) that configure:
*   Texture page settings (`Draw_SetTexpageMode`) [psyz/src/psyz/libgpu.c:96]().
*   Texture window (`Draw_SetTextureWindow`) [psyz/src/psyz/libgpu.c:100-102]().
*   Drawing area start/end (`Draw_SetAreaStart`, `Draw_SetAreaEnd`) [psyz/src/psyz/libgpu.c:103-108]().
*   Drawing offset (`Draw_SetOffset`) [psyz/src/psyz/libgpu.c:109-111]().

### System Mapping Diagram
Associating system concepts with internal code entities.

| System Concept | libgpu Entity | Implementation File |
| :--- | :--- | :--- |
| GPU Status Register | `GPU_STATUS` | [psyz/src/psyz/libgpu.c:14]() |
| Command Queue | `queue_buf` | [psyz/src/psyz/libgpu.c:53]() |
| Primitive Dispatcher | `DispatchPackets` | [psyz/src/psyz/libgpu.c:54]() |
| Jump Table | `struct Gpu` | [psyz/src/psyz/libgpu.c:23]() |
| Draw Environment | `DR_ENV` | [psyz/include/libgpu.h:239]() |

```mermaid
classDiagram
    class Gpu {
        +addque()
        +exeque()
        +dws()
        +drs()
        +status()
    }
    class libgpu_c {
        +Psyz_GpuExeque()
        +DispatchPackets()
        +GPU_Enqueue()
    }
    class draw_h {
        +Draw_PushPrim()
        +Draw_LoadImage()
        +Draw_ClearImage()
    }
    Gpu --> libgpu_c : implemented by
    libgpu_c --> draw_h : calls backend
    
    Sources["Sources: psyz/src/psyz/libgpu.c:23-42, psyz/src/draw.h:73-81"]
```

**Sources:** [psyz/src/psyz/libgpu.c:14-111](), [psyz/include/libgpu.h:239](), [psyz/src/draw.h:73-81]()

---

# Page: High-Level Graphics Library (libgs)

# High-Level Graphics Library (libgs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [psyz/include/kernel.h](psyz/include/kernel.h)
- [psyz/include/libgs.h](psyz/include/libgs.h)
- [psyz/include/libhmd.h](psyz/include/libhmd.h)
- [psyz/include/libmcrd.h](psyz/include/libmcrd.h)
- [psyz/include/mcgui.h](psyz/include/mcgui.h)
- [psyz/src/psyz/libgs.c](psyz/src/psyz/libgs.c)
- [psyz/tests/expected/load_move_image_priority.png](psyz/tests/expected/load_move_image_priority.png)

</details>



The `libgs` library provides a high-level 3D scene management layer built upon the low-level `libgpu` and `libgte` subsystems. It abstracts complex 3D tasks such as depth sorting via Ordering Tables (OT), coordinate system hierarchies, light source management, and automated GTE transformation pipelines.

## Scene Management & Environment

`libgs` manages the display and drawing environments through `GsDISPENV` and `GsDRAWENV`, which wrap the standard `libgpu` structures. The library handles double-buffering logic, clipping, and screen offsets automatically.

### Initialization and Buffer Swapping
*   **`GsInitGraph`**: Initializes the GPU and GTE. It sets up the default `GsDRAWENV` and `GsDISPENV` and configures the internal state for display buffers `[psyz/src/psyz/libgs.c:77-103]()`.
*   **`GsDefDispBuff`**: Defines the VRAM coordinates for the double-buffer setup, establishing where each frame's drawing and display areas reside `[psyz/src/psyz/libgs.c:104-123]()`.
*   **`GsSwapDispBuff`**: Performs the buffer flip by updating the `GsDISPENV` coordinates based on the current active buffer index (`PSDIDX`) and calling `PutDispEnv` `[psyz/src/psyz/libgs.c:129-140]()`.

### Implementation Mapping: Graphics State
| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `GsDRAWENV` | Internal `DRAWENV` structure for `libgs` | `[psyz/src/psyz/libgs.c:21]()` |
| `GsDISPENV` | Internal `DISPENV` structure for `libgs` | `[psyz/src/psyz/libgs.c:22]()` |
| `PSDIDX` | Current active buffer index (0 or 1) | `[psyz/src/psyz/libgs.c:13]()` |
| `GsOUT_PACKET_P` | Global pointer to the current `PACKET` area for primitive buffering | `[psyz/src/psyz/libgs.c:23]()` |

## Ordering Table (GsOT)

The `GsOT` structure is central to `libgs`. Unlike the raw `OT_TYPE` arrays in `libgpu`, `GsOT` includes metadata for managing the depth sorting range.

*   **`GsClearOt`**: Prepares the OT for a new frame. It resets the `tag` pointer to the origin and uses `ClearOTag` to initialize the linked list `[psyz/src/psyz/libgs.c:64-75]()`.
*   **`GsSortPoly` / `GsSortObject`**: (Implicitly supported via `AddPrim` wrappers) These functions calculate the Z-depth using the GTE and insert primitives into the appropriate index of the `GsOT`.
*   **`GsDrawOt`**: Flushes the entire ordering table to the GPU by calling `DrawOTag` on the `tag` member `[psyz/src/psyz/libgs.c:157]()`.

### Data Flow: Ordering Table Management
```mermaid
graph TD
    subgraph "libgs Scene Setup"
        A["GsInitGraph()"] --> B["GsDefDispBuff()"]
        B --> C["GsClearOt(otp)"]
    end

    subgraph "Primitive Sorting"
        D["GsDOBJ2 (Object)"] --> E["GTE Transformation"]
        E --> F["GsSortObject4()"]
        F --> G["GsOT (Ordering Table)"]
    end

    subgraph "Rendering"
        G --> H["GsDrawOt(otp)"]
        H --> I["DrawOTag() (libgpu)"]
        I --> J["GPU Command FIFO"]
    end
```
**Sources:** `[psyz/src/psyz/libgs.c:64-75]()`, `[psyz/src/psyz/libgs.c:157]()`, `[psyz/include/libgs.h:63-70]()`.

## Coordinate Transformation and GTE Integration

`libgs` utilizes the GTE for fixed-point 3D math, primarily through the `GsCOORDINATE2` structure. This allows for hierarchical transformations (parent-child relationships).

*   **Hierarchical Coordinates**: `GsCOORDINATE2` contains a `super` pointer to a parent coordinate system. The `workm` matrix stores the result of the local matrix multiplied by the world matrix `[psyz/include/libgs.h:89-96]()`.
*   **`gte_init`**: A helper function that calls `InitGeom` and sets the default geometry offsets and far color (fog) `[psyz/src/psyz/libgs.c:47-53]()`.

### Light Source Management
`libgs` supports three primary light types defined in `libgs.h`:
1.  **Ambient**: Global constant light level.
2.  **Parallel**: Directional light (e.g., sunlight).
3.  **Point**: Light originating from a specific 3D coordinate.

Lighting modes include `GsLMODE_NORMAL`, `GsLMODE_FOG`, and `GsLMODE_NORMAL_FOG`, which control how the GTE computes vertex colors based on normals and light matrices `[psyz/include/libgs.h:33-36]()`.

## PACKET Area and Primitive Buffering

Because the PS1 GPU requires commands to be formatted in specific bit-layouts, `libgs` uses a `PACKET` area.

*   **`GsSetWorkBase`**: Sets the global pointer `GsOUT_PACKET_P` to a user-provided memory block. All subsequent high-level sorting functions write their generated GPU commands into this area `[psyz/src/psyz/libgs.c:127-128]()`.
*   **`GsSortClear`**: A high-level function that adds a `TILE` primitive to the OT to clear the screen with a specific color. It automatically accounts for 24-bit RGB modes and screen width `[psyz/src/psyz/libgs.c:142-155]()`.

### Entity Relationship: libgs Components
```mermaid
classDiagram
    class GsOT {
        +unsigned int length
        +GsOT_TAG* org
        +GsOT_TAG* tag
        +unsigned int point
    }
    class GsDOBJ2 {
        +u_long attribute
        +GsCOORDINATE2* coord2
        +u_long* tmd
    }
    class GsCOORDINATE2 {
        +MATRIX coord
        +MATRIX workm
        +GsCOORDINATE2* super
    }
    class GsBG {
        +short x
        +short y
        +GsMAP* map
    }
    
    GsDOBJ2 --> GsCOORDINATE2 : "Local Transform"
    GsCOORDINATE2 --> GsCOORDINATE2 : "Parent (super)"
    GsDOBJ2 ..> GsOT : "Sorted into"
    GsBG ..> GsOT : "Sorted into"
```
**Sources:** `[psyz/include/libgs.h:63-70]()`, `[psyz/include/libgs.h:89-96]()`, `[psyz/include/libgs.h:105-110]()`, `[psyz/include/libgs.h:176-186]()`.

## HMD (Hierarchical Model Data) Support

While `libgs` handles standard `TMD` and `PMD` formats, `libhmd.h` extends this to support `HMD` (Hierarchical Model Data). This includes:
*   **Animation Drivers**: `GsARGUNIT_ANIM` provides interpolation for morphing (MIMe) and sequence control `[psyz/include/libhmd.h:103-120]()`.
*   **Ground Primitives**: Specialized drivers for grid-based rendering (`GsARGUNIT_GND`) often used for terrains `[psyz/include/libhmd.h:128-138]()`.

**Sources:**
*   `psyz/src/psyz/libgs.c`
*   `psyz/include/libgs.h`
*   `psyz/include/libhmd.h`
*   `psyz/include/libgpu.h`

---

# Page: SDL3 GPU Rendering Backend (sdl3_gpu)

# SDL3 GPU Rendering Backend (sdl3_gpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/psyz/overlay_sdl3.h](psyz/include/psyz/overlay_sdl3.h)
- [psyz/include/psyz/overlay_sdl3_gpu.h](psyz/include/psyz/overlay_sdl3_gpu.h)
- [psyz/src/platform/sdl3_gpu.c](psyz/src/platform/sdl3_gpu.c)
- [psyz/src/platform/shaders/build_shaders.sh](psyz/src/platform/shaders/build_shaders.sh)
- [psyz/src/platform/shaders/psx.frag.glsl](psyz/src/platform/shaders/psx.frag.glsl)
- [psyz/src/platform/shaders/psx.vert.glsl](psyz/src/platform/shaders/psx.vert.glsl)
- [psyz/src/platform/shaders/psx_frag_msl.h](psyz/src/platform/shaders/psx_frag_msl.h)
- [psyz/src/platform/shaders/psx_frag_spv.h](psyz/src/platform/shaders/psx_frag_spv.h)
- [psyz/src/platform/shaders/psx_vert_msl.h](psyz/src/platform/shaders/psx_vert_msl.h)
- [psyz/src/platform/shaders/psx_vert_spv.h](psyz/src/platform/shaders/psx_vert_spv.h)

</details>



The `sdl3_gpu` backend is a modern rendering implementation for PSY-Z that utilizes the **SDL3 GPU API**. It provides a high-performance, cross-platform abstraction for Vulkan, Direct3D 12, and Metal. This backend emulates the PlayStation 1's VRAM behavior using high-precision shaders, supporting features like indexed texture sampling (CLUT), hardware-accelerated dithering, and internal resolution scaling.

## VRAM and Texture Management

The backend maintains the 1024x512 VRAM using three primary `SDL_GPUTexture` objects to handle rendering, sampling, and scaling.

| Texture Name | Purpose | Specification |
|:---|:---|:---|
| `vram_render` | The primary 1024x512 framebuffer where primitives are drawn. | `SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM` [psyz/src/platform/sdl3_gpu.c:30]() |
| `vram_sample` | A copy of `vram_render` used as a source for texture sampling to avoid feedback loops. | `SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM` [psyz/src/platform/sdl3_gpu.c:31]() |
| `scaled_vram_render` | A high-resolution target used when `internal_res` is greater than 1. | `SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM` [psyz/src/platform/sdl3_gpu.c:33]() |

### Memory Data Flow
When the GPU command processor executes a transfer or a draw, data moves through the following pipeline:

```mermaid
graph TD
    subgraph "Host Memory"
        CPU_VRAM["CPU-side VRAM Buffer"]
    end

    subgraph "GPU Memory (SDL3 GPU)"
        UploadBuffer["tex_upload_transfer (Transfer Buffer)"]
        VramRender["vram_render (1024x512)"]
        VramSample["vram_sample (1024x512)"]
        ScaledVram["scaled_vram_render (NxN Scaling)"]
    end

    CPU_VRAM -- "SDL_UploadToGPUTexture" --> UploadBuffer
    UploadBuffer --> VramRender
    VramRender -- "SDL_CopyGPUTexture (Sync)" --> VramSample
    VramSample -- "Sampler Binding" --> FragmentShader["psx.frag.glsl"]
    FragmentShader -- "Draw Call" --> VramRender
    VramRender -- "Blit" --> ScaledVram
```
**Sources:** [psyz/src/platform/sdl3_gpu.c:22-45](), [psyz/src/platform/sdl3_gpu.c:266-285]()

## Pipeline Architecture

The backend utilizes three specialized graphics pipelines to handle different rendering operations. These pipelines are initialized during `Psyz_VideoInit` [psyz/src/platform/sdl3_gpu.c:425-450]().

*   **`pipe_tri_add`**: Used for standard primitives and semi-transparency modes 0, 1, and 3 (Additive/Average). It uses `SDL_GPU_BLENDOP_ADD` [psyz/src/platform/sdl3_gpu.c:158-173]().
*   **`pipe_tri_sub`**: Used for semi-transparency mode 2 (Subtractive). It uses `SDL_GPU_BLENDOP_REVERSE_SUBTRACT` [psyz/src/platform/sdl3_gpu.c:158-173]().
*   **`pipe_clear`**: A high-speed pipeline for `ClearImage` operations that bypasses the complex PS1 logic to fill VRAM regions with a solid color [psyz/src/platform/sdl3_gpu.c:199-234]().

### Vertex Layout
The `Vertex` structure is mapped to the GPU via `SDL_GPUVertexAttribute` [psyz/src/platform/sdl3_gpu.c:139-156]():
1.  **Location 0**: `pos` (SHORT2) - X, Y coordinates.
2.  **Location 1**: `tex` (USHORT4) - U, V, CLUT, and TPAGE.
3.  **Location 2**: `color` (UBYTE4_NORM) - RGBA Gouraud colors.
4.  **Location 3**: `twin` (UBYTE4) - Texture Window parameters.

## Primitive Batching and Flushing

To minimize draw calls, primitives are collected into a global vertex buffer `vbuf` and index buffer `ibuf` [psyz/src/platform/sdl3_gpu.c:36-37]().

1.  **`Draw_PushPrim`**: Adds a primitive to the current batch. If the primitive requires a state change (e.g., different semi-transparency mode or texture sync), it triggers a flush [psyz/src/platform/sdl3_gpu.c:308-335]().
2.  **`Draw_FlushBuffer`**: Binds the appropriate pipeline (`pipe_tri_add` or `pipe_tri_sub`), sets the `scissor_rect`, and issues `SDL_DrawGPUIndexedPrimitives` [psyz/src/platform/sdl3_gpu.c:287-306]().
3.  **VRAM Synchronization**: Because the PS1 can use the same VRAM area as both a source and a destination, the backend calls `Draw_SyncVram` to copy `vram_render` to `vram_sample` whenever a primitive might read from a region previously written to [psyz/src/platform/sdl3_gpu.c:266-285]().

## Shader Compilation (SPIR-V and MSL)

The backend uses a pre-compiled shader approach to support Vulkan/Direct3D (via SPIR-V) and Metal (via MSL). The build script `build_shaders.sh` orchestrates this process:

1.  **GLSL Source**: Written in `psx.vert.glsl` and `psx.frag.glsl`.
2.  **SPIR-V**: Generated using `glslangValidator` for Vulkan and D3D12 [psyz/src/platform/shaders/build_shaders.sh:27-28]().
3.  **MSL**: Generated by running `spirv-cross` on the SPIR-V output [psyz/src/platform/shaders/build_shaders.sh:30]().
4.  **Header Embedding**: The binary blobs are converted to C headers (e.g., `psx_vert_spv.h`) using `xxd` for direct inclusion in `sdl3_gpu.c` [psyz/src/platform/shaders/build_shaders.sh:12-21]().

**Sources:** [psyz/src/platform/sdl3_gpu.c:13-20](), [psyz/src/platform/shaders/build_shaders.sh:1-33]()

## Fragment Shader Logic

The core PS1 rendering logic resides in `psx.frag.glsl`.

### CLUT Indexed Texture Sampling
The shader emulates the PS1's 4-bit and 8-bit indexed modes by performing manual bit-shifting and masking on texels fetched from `texVram` (`vram_sample`).

```glsl
// Simplified logic from psx.frag.glsl
uint word16 = rgb5551ToU16(texelFetch(texVram, pageBase + texelPos, 0));
uint colorIdx = (word16 >> (subPixel * indexShift)) & indexMask;
ivec2 clutBase = ivec2((clut % 64u) * 16u, clut / 64u);
texColor = texelFetch(texVram, clutBase + ivec2(colorIdx, 0), 0);
```
**Sources:** [psyz/src/platform/shaders/psx.frag.glsl:56-64]()

### Dithering and Scaling
*   **Dithering**: A 4x4 dither matrix is applied to the final color if the `dither` bit is set in the primitive's TPAGE [psyz/src/platform/shaders/psx.frag.glsl:35-48]().
*   **Internal Resolution**: The `internal_res` variable scales the `scaled_vram_render` texture. During `Psyz_VideoPresent`, the 1024x512 VRAM is blitted to the high-res target, which is then presented to the window [psyz/src/platform/sdl3_gpu.c:354-398]().

## Code Entity Map

The following diagram maps high-level rendering concepts to specific C structures and functions in the `sdl3_gpu` backend.

```mermaid
classDiagram
    class SDL3_GPU_Backend {
        <<File: sdl3_gpu.c>>
        +Psyz_VideoInit()
        +Psyz_VideoPresent()
        +Draw_PushPrim()
        +Draw_FlushBuffer()
        -vram_render : SDL_GPUTexture*
        -pipe_tri_add : SDL_GPUGraphicsPipeline*
        -pending_cmd : SDL_GPUCommandBuffer*
    }

    class Shaders {
        <<File: psx.frag.glsl>>
        +resolveTexel()
        +applyDither()
        +main()
    }

    class OverlaySupport {
        <<File: overlay_sdl3_gpu.h>>
        +Psyz_OverlayInit_SDL3GPU()
        +Psyz_OverlayRender_SDL3GPU()
    }

    SDL3_GPU_Backend --> Shaders : Binds SPIR-V/MSL
    SDL3_GPU_Backend --> OverlaySupport : Invokes Callbacks
```

**Sources:** [psyz/src/platform/sdl3_gpu.c:28-69](), [psyz/src/platform/shaders/psx.frag.glsl:1-102](), [psyz/include/psyz/overlay_sdl3_gpu.h:1-36]()

---

# Page: OpenGL Rendering Backend (sdl3_gl)

# OpenGL Rendering Backend (sdl3_gl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/psyz/video.h](psyz/include/psyz/video.h)
- [psyz/src/platform/sdl3_common.h](psyz/src/platform/sdl3_common.h)
- [psyz/src/platform/sdl3_gl.c](psyz/src/platform/sdl3_gl.c)
- [psyz/tests/test_libgpu.cpp](psyz/tests/test_libgpu.cpp)

</details>



The `sdl3_gl` backend provides a high-performance OpenGL 3.3 Core (or GLES 3.0) implementation for the PSY-Z graphics subsystem. It emulates the PlayStation GPU's VRAM using Framebuffer Objects (FBOs), handles complex semi-transparency modes via GLSL shaders, and implements efficient primitive batching to minimize draw calls.

## VRAM Architecture and FBOs

The backend represents the 1024x512 PlayStation VRAM using a series of textures and FBOs. This allows the GPU to perform hardware-accelerated VRAM-to-VRAM copies and sophisticated rendering effects while maintaining the layout expectations of the original hardware.

*   **`vram_fbo`**: The primary 1024x512 texture representing the PS1 VRAM [psyz/src/platform/sdl3_gl.c:367-369]().
*   **`scaled_vram_fbo`**: A higher-resolution FBO used when internal resolution scaling is enabled (up to 8x) [psyz/src/platform/sdl3_gl.c:372-374]().
*   **`scratch_fbo`**: A temporary buffer used for `MoveImage` operations to handle overlapping VRAM copies without read-after-write hazards [psyz/src/platform/sdl3_gl.c:377-379]().

### Data Flow: VRAM Management
The following diagram illustrates how VRAM data moves between CPU, primary VRAM, and the scaled rendering buffer.

```mermaid
graph TD
    subgraph "CPU Memory"
        [LoadImage_Data] -->|Psyz_GpuLoadImage| [VRAM_Upload_Buf]
    end

    subgraph "OpenGL VRAM"
        [VRAM_Upload_Buf] -->|glTexSubImage2D| [vram_tex]
        [vram_tex] -->|FBO Attachment| [vram_fbo]
        [vram_fbo] -->|glBlitFramebuffer| [scaled_vram_fbo]
        [scaled_vram_fbo] -->|Shader Sampling| [vram_tex]
    end

    [scaled_vram_fbo] -->|Present| [sdl3_window]
```
**Sources:** [psyz/src/platform/sdl3_gl.c:355-400](), [psyz/src/platform/sdl3_gl.c:845-880]()

## Primitive Batching

To optimize performance, `sdl3_gl` batches similar primitives into a single vertex buffer before issuing a draw call.

1.  **`Draw_PushPrim`**: This function is called by the GPU dispatcher. It checks if the new primitive's state (texture page, blend mode, primitive type) matches the current batch [psyz/src/platform/sdl3_gl.c:655-670]().
2.  **State Validation**: If a state change is detected (e.g., a new `tpage` or a change from `POLY_F3` to `LINE_G2`), `Draw_FlushBuffer` is invoked [psyz/src/platform/sdl3_gl.c:680-690]().
3.  **`Draw_FlushBuffer`**: Binds the required textures, sets the GL blend state, and calls `glDrawArrays` [psyz/src/platform/sdl3_gl.c:600-645]().

### Line-to-Triangle Conversion
Because the PS1 supports thick lines and GLES 3.0/GL 3.3 have limited native line support, `sdl3_gl` converts all `LINE_` primitives into two triangles (a quad) within the vertex buffer to ensure consistent thickness and shading [psyz/src/platform/sdl3_gl.c:750-780]().

**Sources:** [psyz/src/platform/sdl3_gl.c:600-790]()

## GLSL Shader Implementation

The backend utilizes shared shader code compatible with both GLSL 330 Core and GLSL ES 3.00 [psyz/src/platform/sdl3_gl.c:30-38]().

### Vertex Shader
The vertex shader (`vertex_shader_body`) handles:
*   **Coordinate Transformation**: Maps 0-1023/0-511 VRAM coordinates to -1.0 to 1.0 GL space [psyz/src/platform/sdl3_gl.c:61-64]().
*   **Texture Parameter Decoding**: Extracts texture mode (4-bit, 8-bit, 16-bit), dithering flags, and texture window settings from the `tpage` and `tex` inputs [psyz/src/platform/sdl3_gl.c:73-100]().

### Fragment Shader
The fragment shader (`fragment_shader_body`) implements the core PS1 pixel logic:
*   **`resolveTexel()`**: Handles the Texture Window (`GP0(E2h)`) masking and ORing logic [psyz/src/platform/sdl3_gl.c:119-124]().
*   **Indexed Sampling**: For 4-bit and 8-bit modes, it performs a two-step lookup: first fetching the index from VRAM, then fetching the color from the CLUT (Color Lookup Table) area of VRAM [psyz/src/platform/sdl3_gl.c:155-165]().
*   **Semi-Transparency (ABR)**: Implements the four PS1 transparency modes (0.5B+0.5F, 1.0B+1.0F, 1.0B-1.0F, 1.0B+0.25F) [psyz/src/platform/sdl3_gl.c:188-210]().
*   **Dithering**: Applies a 4x4 dither matrix to the final color if the primitive's dither flag is set [psyz/src/platform/sdl3_gl.c:133-146]().

**Sources:** [psyz/src/platform/sdl3_gl.c:40-220]()

## Frame Pacing and VSync

The backend supports multiple VSync modes via `Psyz_VideoSetVsyncMode` [psyz/include/psyz/video.h:94]().

| Mode | Implementation |
| :--- | :--- |
| `PSYZ_VSYNC_AUTO` | Detects monitor refresh; uses driver VSync if ~60Hz, otherwise uses manual limiter [psyz/include/psyz/video.h:33-35](). |
| `PSYZ_VSYNC_ON` | Forces `SDL_GL_SetSwapInterval(1)` [psyz/src/platform/sdl3_gl.c:1010-1015](). |
| `PSYZ_VSYNC_OFF` | Uses a high-precision manual limiter with drift compensation [psyz/src/platform/sdl3_common.h:181-182](). |

### Drift Compensation
To match the PS1's precise 59.94Hz (NTSC) or 50.0Hz (PAL) rates, the `sdl3_common.h` logic calculates `drift_compensation` to adjust the `target_frame_time_us` dynamically, preventing audio/video desync over long sessions [psyz/src/platform/sdl3_common.h:181-200]().

**Sources:** [psyz/include/psyz/video.h:24-68](), [psyz/src/platform/sdl3_common.h:175-230](), [psyz/src/platform/sdl3_gl.c:1005-1020]()

## Overlay and Debug API

The backend provides hooks for external tools (like ImGui or debug overlays) to render on top of the PS1 output.

*   **`Psyz_OverlayFrameCB`**: A callback executed every frame after the PS1 VRAM is presented but before the final buffer swap [psyz/src/platform/sdl3_common.h:197-202]().
*   **`Psyz_OverlayEvent_SDL3`**: Allows the overlay to intercept SDL events (keyboard/mouse) before the game processes them [psyz/src/platform/sdl3_common.h:191-195]().
*   **VRAM Debugger**: A built-in mode (toggled via `debug_show_vram`) that displays the raw 1024x512 VRAM texture instead of the display area [psyz/src/platform/sdl3_common.h:45]().

### Code Entity Map: Renderer Hooks

```mermaid
classDiagram
    class sdl3_gl {
        +PlatformBackend_Present()
        +Draw_FlushBuffer()
        +Draw_PushPrim()
    }
    class sdl3_common {
        +overlay_frame_cb
        +overlay_event_cb
        +PollEvents()
        +FitGameToWindow()
    }
    class video_h {
        <<interface>>
        +Psyz_VideoVSync()
        +Psyz_VideoSetInternalResolution()
    }

    sdl3_gl --|> sdl3_common : Uses shared state
    sdl3_common ..> video_h : Implements API
```
**Sources:** [psyz/src/platform/sdl3_gl.c:1030-1060](), [psyz/src/platform/sdl3_common.h:187-210](), [psyz/include/psyz/video.h:1-200]()

---

# Page: Geometry Transformation Engine (GTE / libgte)

# Geometry Transformation Engine (GTE / libgte)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)

</details>



The Geometry Transformation Engine (GTE) in PSY-Z is a fixed-point math library and coprocessor emulator that replicates the PlayStation's COP2 hardware behavior. It provides the high-speed 3D coordinate transformations, lighting calculations, and matrix operations required for real-time 3D rendering.

The implementation is designed for accuracy, utilizing 64-bit variables to emulate the 44-bit internal accumulators and saturation logic of the original hardware [psyz/src/psyz/libgte.c:7-9](). It has been verified against industry-standard test suites like the PCSX Redux GTE tests [psyz/src/psyz/libgte.c:15-17]().

### Architecture Overview

The GTE subsystem is organized into a three-layer architecture to support both high-level C-based game logic and low-level MIPS instruction emulation.

#### GTE System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        HighLevelAPI["High-Level Math API"]
        InternalState["Register File & Accumulators"]
        Bridge["Emulator Bridge Interface"]
    end

    subgraph "Code Entity Space"
        libgte_h["libgte.h"]
        libgte_c["libgte.c"]
        psyz_gte_h["psyz/gte.h"]
        
        V0_V2["V0, V1, V2 (SVECTOR)"]
        MAC0_3["MAC0, MAC1, MAC2, MAC3 (int)"]
        FLAG["FLAG (unsigned int)"]
        
        InitGeom["InitGeom()"]
        RotTransPers["RotTransPers()"]
        Psyz_GteCommand["Psyz_GteCommand()"]
        Psyz_GteDataWrite["Psyz_GteDataWrite()"]
    end

    libgte_h --> HighLevelAPI
    libgte_c --> InternalState
    psyz_gte_h --> Bridge

    HighLevelAPI --> InitGeom
    HighLevelAPI --> RotTransPers
    InternalState --> V0_V2
    InternalState --> MAC0_3
    InternalState --> FLAG
    Bridge --> Psyz_GteCommand
    Bridge --> Psyz_GteDataWrite

    RotTransPers --> Psyz_GteCommand
```
**Sources:** [psyz/include/libgte.h:231-240](), [psyz/src/psyz/libgte.c:20-61](), [psyz/include/psyz/gte.h:74-83]()

---

### GTE Instruction Set & Register File
The core of the GTE is its register file, consisting of 32 data registers (COP2 data) and 32 control registers (COP2 control) [psyz/include/psyz/gte.h:15-62](). This layer handles the heavy lifting of fixed-point arithmetic, including:
*   **Vector Registers:** `V0`, `V1`, `V2` for 16-bit input coordinates [psyz/src/psyz/libgte.c:20-22]().
*   **Accumulators:** 44-bit math accumulators `MAC1-3` and a 32-bit `MAC0` [psyz/src/psyz/libgte.c:43-46]().
*   **FIFOs:** Screen XY (`SX`/`SY`) and Z (`SZ`) FIFOs that store the results of perspective transformations [psyz/src/psyz/libgte.c:29-42]().
*   **Saturation Logic:** Detailed `FLAG` register bits to track overflows and saturation in color and coordinate calculations [psyz/src/psyz/libgte.c:66-87]().

For details on register indices and opcode emulation, see [GTE Instruction Set & Register File](#4.1).

---

### High-Level API & Math Functions
The `libgte.h` interface provides the public API used by game code. This layer abstracts the coprocessor instructions into standard C functions [psyz/include/libgte.h:5-23]().
*   **Matrix Management:** Functions like `RotMatrix`, `MulMatrix`, and `SetTransMatrix` [psyz/src/psyz/libgte.c:113-135]().
*   **Transformations:** High-level wrappers for perspective projection such as `RotTransPers`, `RotTransPers3`, and `RotTransPers4` [psyz/tests/test_libgte.cpp:42-49]().
*   **Fixed-Point Math:** Optimized trig functions like `rsin` and `rcos`, and the hardware-accurate `SquareRoot` implementations [psyz/src/psyz/libgte.c:202-210]().

For details on geometry setup and matrix math, see [GTE High-Level API & Math Functions](#4.2).

---

### Emulator Bridge Interface
The Emulator Bridge, defined in `psyz/gte.h`, allows external MIPS emulators or static recompilers to interface directly with the GTE state [psyz/include/psyz/gte.h:5-8]().
*   **Command Dispatch:** `Psyz_GteCommand` processes 25-bit MIPS COP2 instruction words [psyz/include/psyz/gte.h:74]().
*   **Register Access:** `Psyz_GteDataRead/Write` and `Psyz_GteCtrlRead/Write` facilitate the movement of data between the MIPS CPU and the GTE [psyz/include/psyz/gte.h:24-62]().
*   **Bulk Loading:** Optimized functions like `Psyz_GteLdv3` for loading multiple vectors at once to minimize overhead [psyz/include/psyz/gte.h:92]().

#### GTE Data Flow Bridge
```mermaid
graph LR
    subgraph "MIPS CPU (Emulator)"
        MTC2["MTC2 (Move to COP2)"]
        COP2_OP["COP2 Instruction"]
        MFC2["MFC2 (Move from COP2)"]
    end

    subgraph "PSY-Z GTE Bridge"
        Psyz_GteDataWrite["Psyz_GteDataWrite()"]
        Psyz_GteCommand["Psyz_GteCommand()"]
        Psyz_GteDataRead["Psyz_GteDataRead()"]
    end

    subgraph "Internal GTE State"
        Regs["Data/Ctrl Registers"]
        ALU["Fixed-Point ALU"]
    end

    MTC2 --> Psyz_GteDataWrite
    COP2_OP --> Psyz_GteCommand
    Psyz_GteDataRead --> MFC2

    Psyz_GteDataWrite --> Regs
    Psyz_GteCommand --> ALU
    ALU <--> Regs
    Regs --> Psyz_GteDataRead
```
**Sources:** [psyz/include/psyz/gte.h:15-74](), [psyz/src/psyz/libgte.c:20-61]()

For details on integrating the GTE with a CPU emulator, see [GTE Emulator Bridge Interface](#4.3).

---

# Page: GTE Instruction Set & Register File

# GTE Instruction Set & Register File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libgte/geo_00.c](decomp/src/libgte/geo_00.c)
- [decomp/src/libgte/geo_01.c](decomp/src/libgte/geo_01.c)
- [decomp/src/libgte/sincos.c](decomp/src/libgte/sincos.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)

</details>



The Geometry Transformation Engine (GTE) is a MIPS Coprocessor (COP2) dedicated to fixed-point 3D math. PSY-Z emulates the GTE to provide bit-accurate results for coordinate transformation, lighting, and clipping.

## GTE Register File

The GTE state consists of 32 data registers and 32 control registers. Data registers typically hold vectors, colors, and intermediate calculation results, while control registers hold matrices and global parameters.

### Data Registers (COP2 Data)
| Index | Symbol | Description |
|---|---|---|
| 0-5 | `V0`, `V1`, `V2` | Three 16-bit short vectors (SVECTOR) [psyz/src/psyz/libgte.c:20-22]() |
| 6 | `RGBC` | Character vector for color input [psyz/src/psyz/libgte.c:23]() |
| 7 | `OTZ` | Average Z value (16-bit) [psyz/src/psyz/libgte.c:24]() |
| 8-11 | `IR0` - `IR3` | Accumulators/Intermediate values [psyz/src/psyz/libgte.c:25-28]() |
| 12-15 | `SXY0` - `SXYP` | Screen XY FIFO (Packed 16-bit X and Y) [psyz/src/psyz/libgte.c:29-32]() |
| 16-19 | `SZ0` - `SZ3` | Screen Z FIFO (16-bit) [psyz/src/psyz/libgte.c:39-42]() |
| 20-22 | `RGB0` - `RGB2` | Color FIFO (Packed 8-bit R, G, B, Code) [psyz/src/psyz/libgte.c:47-49]() |
| 24-27 | `MAC0` - `MAC3` | 32-bit Math Accumulators [psyz/src/psyz/libgte.c:43-46]() |

### Control Registers (COP2 Control)
| Index | Symbol | Description |
|---|---|---|
| 0-7 | `M` | Rotation Matrix (3x3) + Translation Vector (3x1) [psyz/src/psyz/libgte.c:51]() |
| 8-15 | `L1` | Light Source Matrix 1 + Background Color [psyz/src/psyz/libgte.c:52]() |
| 16-23 | `L2` | Light Source Matrix 2 + Far Color [psyz/src/psyz/libgte.c:53]() |
| 24-25 | `OFX`, `OFY` | Screen Offset X/Y (s16.16) [psyz/src/psyz/libgte.c:54-55]() |
| 26 | `H` | Projection plane distance [psyz/src/psyz/libgte.c:56]() |
| 27-28 | `DQA`, `DQB` | Depth Queuing Parameters [psyz/src/psyz/libgte.c:57-58]() |
| 31 | `FLAG` | GTE Status/Error flags [psyz/src/psyz/libgte.c:61]() |

**Sources:** [psyz/src/psyz/libgte.c:19-61](), [psyz/include/psyz/gte.h:14-62]()

## Instruction Set Architecture

The GTE is driven by 25-bit command words dispatched via `Psyz_GteCommand`.

### Core Opcode Implementation
- **RTPS / RTPT**: Rotation, Translation, and Perspective (Single/Triple). Transforms 3D local coordinates to 2D screen coordinates using `M`, `OFX/Y`, and `H`. [psyz/include/psyz/gte.h:88-89]()
- **NCLIP**: Normal Clip. Performs a cross product of screen coordinates in the `SXY` FIFO to determine polygon facing. [psyz/include/psyz/gte.h:90]()
- **AVSZ3 / AVSZ4**: Average Z. Computes the average of 3 or 4 Z values from the `SZ` FIFO, storing the result in `OTZ`. [psyz/include/psyz/gte.h:84-85]()
- **MVMVA**: Multiply Vector by Matrix and Add. A versatile instruction that can multiply various vectors (V0-V2, IR) by matrices (M, L1, L2). [psyz/src/psyz/libgte.c:64]()
- **DPCS / DPCT**: Depth Cueing (Single/Triple). Applies fog/lighting based on Z depth using `DQA` and `DQB`. [psyz/include/psyz/gte.h:86]()

### Data Flow Diagram
This diagram illustrates how data flows from MIPS registers into the GTE state and through the instruction logic.

Title: GTE Execution Flow
```mermaid
graph TD
    subgraph "MIPS_CPU_Space"
        MTC2["MTC2/LWC2 (Data)"]
        CTC2["CTC2 (Control)"]
        COP2_OP["COP2 Instruction"]
    end

    subgraph "Psyz_GTE_Bridge"
        MTC2 --> Psyz_GteDataWrite["Psyz_GteDataWrite(reg, val)"]
        CTC2 --> Psyz_GteCtrlWrite["Psyz_GteCtrlWrite(reg, val)"]
        COP2_OP --> Psyz_GteCommand["Psyz_GteCommand(cmd)"]
    end

    subgraph "GTE_Register_File"
        V_REGS["V0-V2, IR0-3"]
        MAT_REGS["MATRIX M, L1, L2"]
        FIFO_REGS["SXY, SZ, RGB FIFOs"]
    end

    Psyz_GteDataWrite --> V_REGS
    Psyz_GteDataWrite --> FIFO_REGS
    Psyz_GteCtrlWrite --> MAT_REGS

    subgraph "Instruction_Logic"
        Psyz_GteCommand --> RTPS["RTPS Logic"]
        Psyz_GteCommand --> MVMVA["MVMVA Logic"]
        RTPS --> MAC["MAC0-3 (44-bit Accumulator)"]
        MVMVA --> MAC
        MAC --> IR_SAT["ir_saturate()"]
        IR_SAT --> V_REGS
    end
```
**Sources:** [psyz/include/psyz/gte.h:14-74](), [psyz/src/psyz/libgte.c:63-65]()

## Accumulator & Saturation Logic

The GTE uses a 44-bit internal accumulator for intermediate calculations to maintain precision before saturating to 16-bit or 32-bit outputs.

### 44-bit Accumulation
In the PSY-Z implementation, 64-bit variables (`long long`) are used to emulate the 44-bit precision. Overflows beyond the 44-bit range trigger specific bits in the `FLAG` register:
- `FLAG_MAC1_OVF_POS` (Bit 30): MAC1 > +(2^43 - 1) [psyz/src/psyz/libgte.c:67]()
- `FLAG_MAC1_OVF_NEG` (Bit 27): MAC1 < -(2^43) [psyz/src/psyz/libgte.c:70]()

### Saturation (`ir_saturate`)
Most GTE instructions pass their final results through saturation logic to fit into the `IR` (Intermediate) or `RGB` registers.
- **IR Saturation**: Values are clamped to 16-bit signed range (-32768 to 32767). If clamping occurs, `FLAG_IR1_SAT` (or 2, 3) is set. [psyz/src/psyz/libgte.c:73-75]()
- **Color Saturation**: RGB values are clamped to 0-255. Overflows set `FLAG_COL_R_SAT` (or G, B). [psyz/src/psyz/libgte.c:76-78]()

**Sources:** [psyz/src/psyz/libgte.c:66-87]()

## Newton-Raphson Divider

The GTE includes a hardware divider used primarily for perspective projection (calculating `H / SZ`).

### `gte_divide` and `unr_table`
The division is implemented using a lookup table (`unr_table`) for the initial approximation, followed by Newton-Raphson iterations to refine the result. 
- **Overflow Handling**: If the divisor is smaller than a certain threshold or the result exceeds 17 bits, `FLAG_DIV_OVF` (Bit 17) is set. [psyz/src/psyz/libgte.c:80]()
- **Accuracy**: The implementation ensures that the results match the PS1 hardware's specific rounding and error characteristics. [psyz/src/psyz/libgte.c:15-17]()

### Trigonometry Tables
While not strictly part of the GTE hardware divider, the `libgte` implementation includes bit-accurate sine/cosine tables used by high-level functions like `RotMatrix`.
- `rsin(a)`: Uses `rsin_tbl` (4096 entries for 360 degrees). [decomp/src/libgte/geo_00.c:5-11](), [decomp/src/libgte/sincos.c:1-100]()
- `rcos(a)`: Calculated as `rsin(a + 0x400)`. [decomp/src/libgte/geo_01.c:5-24]()

**Sources:** [psyz/src/psyz/libgte.c:15-17](), [decomp/src/libgte/geo_00.c:5-28](), [decomp/src/libgte/sincos.c:1-100]()

## Code Entity Association

Title: GTE Code Map
```mermaid
classDiagram
    class libgte_c {
        <<File>>
        MAC0-3 : int
        FLAG : unsigned int
        MVMVA(cmd)
        FLAG_update_error()
    }
    class psyz_gte_h {
        <<Interface>>
        Psyz_GteCommand(cmd)
        Psyz_GteDataWrite(reg, val)
        Psyz_GteCtrlRead(reg, val)
    }
    class libgte_h {
        <<Types>>
        MATRIX
        SVECTOR
        CVECTOR
    }
    class geo_00_c {
        <<Decompiled>>
        rsin(a)
        rsin_tbl[]
    }

    psyz_gte_h ..> libgte_c : implements
    libgte_c ..> libgte_h : uses types
    libgte_c ..> geo_00_c : uses for RotMatrix
```
**Sources:** [psyz/src/psyz/libgte.c:1-61](), [psyz/include/psyz/gte.h:1-74](), [psyz/include/libgte.h:34-67](), [decomp/src/libgte/geo_00.c:1-11]()

---

# Page: GTE High-Level API & Math Functions

# GTE High-Level API & Math Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/src/psyz/libgte_hw_sqrt.c](psyz/src/psyz/libgte_hw_sqrt.c)
- [psyz/src/psyz/libgte_sw_sqrt.c](psyz/src/psyz/libgte_sw_sqrt.c)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)
- [samples/gs_cube/cube.c](samples/gs_cube/cube.c)
- [samples/gte_diffuse/CMakeLists.txt](samples/gte_diffuse/CMakeLists.txt)
- [samples/gte_diffuse/Makefile](samples/gte_diffuse/Makefile)
- [samples/gte_diffuse/balltex.h](samples/gte_diffuse/balltex.h)
- [samples/gte_diffuse/diffuse.c](samples/gte_diffuse/diffuse.c)

</details>



The Geometry Transformation Engine (GTE) High-Level API provides the standard interface for 3D coordinate transformations, lighting calculations, and fixed-point math operations. In PSY-Z, this layer bridges the gap between high-level C structures (like `MATRIX` and `SVECTOR`) and the low-level coprocessor registers.

## System Initialization & State Management

The GTE maintains a persistent internal state, including transformation matrices, lighting parameters, and screen offsets. The API provides functions to initialize and update these registers.

| Function | Purpose | Register Mapping |
| :--- | :--- | :--- |
| `InitGeom` | Sets default projection and scale values. | `H`, `DQA`, `DQB`, `ZSF3`, `ZSF4` [psyz/src/psyz/libgte.c:96-104]() |
| `SetGeomOffset` | Sets the screen center offset. | `OFX`, `OFY` [psyz/src/psyz/libgte.c:106-109]() |
| `SetGeomScreen` | Sets the projection plane distance (h). | `H` [psyz/src/psyz/libgte.c:111-111]() |
| `SetRotMatrix` | Loads a 3x3 rotation matrix into the GTE. | `M` (Rotation) [psyz/src/psyz/libgte.c:113-123]() |
| `SetTransMatrix` | Loads a translation vector into the GTE. | `M` (Translation) [psyz/src/psyz/libgte.c:125-129]() |

### Data Flow: Matrix and Vector Setup
This diagram illustrates how application-space structures are loaded into the GTE's internal register file via `libgte.c`.

```mermaid
graph TD
    subgraph "Application Space"
        SV["SVECTOR (Rotation)"]
        VEC["VECTOR (Translation)"]
        MAT["MATRIX (3x3 + T)"]
    end

    subgraph "libgte API"
        RM["RotMatrix()"]
        SRM["SetRotMatrix()"]
        STM["SetTransMatrix()"]
    end

    subgraph "GTE Internal State (libgte.c)"
        M_REG["MATRIX M (cop2 0-7)"]
        TR_REG["M.t (cop2 24-25)"]
    end

    SV --> RM
    RM --> MAT
    MAT --> SRM
    SRM --> M_REG
    VEC --> STM
    STM --> TR_REG
    
    style M_REG stroke-dasharray: 5 5
    style TR_REG stroke-dasharray: 5 5
```
**Sources:** [psyz/src/psyz/libgte.c:51-61](), [psyz/src/psyz/libgte.c:113-135](), [psyz/include/libgte.h:34-57]()

## Coordinate Transformation (RTP)

The core of the GTE is the Rotation, Translation, and Perspective (RTP) pipeline. The functions `RotTransPers`, `RotTransPers3`, and `RotTransPers4` process one, three, or four vectors respectively.

- **RotTransPers**: Transforms a single `SVECTOR` into screen coordinates, returning the average Z value (`OTZ`) for depth sorting [psyz/src/psyz/libgte.c:129-135]().
- **Implementation**: These functions internally update the GTE register file (e.g., `V0`, `V1`, `V2`) and trigger the `Psyz_GteCommand` for `RTPS` or `RTPT` [psyz/include/psyz/gte.h:88-89]().
- **Output**: Screen coordinates are packed into `SXY` registers (short X, short Y) and depth is stored in the `SZ` FIFO [psyz/src/psyz/libgte.c:29-42]().

### Coordinate Mapping Logic
```mermaid
graph LR
    subgraph "Input"
        V0["SVECTOR V0"]
    end

    subgraph "GTE Command Logic"
        RTPS["Psyz_GteRtps()"]
        TR["Translation"]
        ROT["Rotation"]
        PER["Perspective (H)"]
    end

    subgraph "Output Registers"
        SXY["SXY0 (Screen X,Y)"]
        SZ["SZ0 (Depth)"]
        OTZ["OTZ (Average Z)"]
    end

    V0 --> RTPS
    RTPS --> ROT
    ROT --> TR
    TR --> PER
    PER --> SXY
    PER --> SZ
    PER --> OTZ
```
**Sources:** [psyz/src/psyz/libgte.c:20-42](), [psyz/include/psyz/gte.h:88-90]()

## Square Root Implementations

PSY-Z provides two implementations for square root functions (`SquareRoot0` and `SquareRoot12`), selectable via the `GTE_USE_HW_SQRT` build toggle.

### Software Implementation (`libgte_sw_sqrt.c`)
The software path uses a De Bruijn sequence for leading zero counts and a 192-entry lookup table (`SQRT`) to match the original PS1 hardware behavior exactly.
- **Leading Zero Count**: Implemented in `gte_leadingzerocount` [psyz/src/psyz/libgte_sw_sqrt.c:10-29]().
- **Accuracy**: It simulates the Newton-Raphson approximation characteristics of the GTE hardware [psyz/src/psyz/libgte_sw_sqrt.c:31-65]().

### Hardware Implementation (`libgte_hw_sqrt.c`)
The hardware path uses native C `math.h` functions for performance on modern platforms.
- **SquareRoot0**: Directly calls `sqrt()` [psyz/src/psyz/libgte_hw_sqrt.c:10-22]().
- **SquareRoot12**: Computes `sqrt(a) * 64.0` to return a 12-bit fixed-point result [psyz/src/psyz/libgte_hw_sqrt.c:24-37]().

**Sources:** [psyz/src/psyz/libgte_sw_sqrt.c:1-101](), [psyz/src/psyz/libgte_hw_sqrt.c:1-37]()

## Depth Cueing and Clipping

### Depth Cueing (DQA/DQB)
The GTE supports linear depth-based color interpolation using parameters `DQA` (coefficient) and `DQB` (offset).
- `SetFarColor`: Sets the background color used for depth cueing [psyz/src/psyz/libgte.c:167-171]().
- The math follows: $Color = (OriginalColor \times IR0) + (FarColor \times (4096 - IR0))$.

### Normal Clipping
`NormalClip` determines if a polygon is front-facing or back-facing based on its screen-space coordinates.
- It calculates the cross product of two edges of a triangle/quad.
- Returns a positive value if the polygon is front-facing, or negative/zero if it should be clipped [psyz/include/psyz/gte.h:90]().

**Sources:** [psyz/src/psyz/libgte.c:57-58](), [psyz/src/psyz/libgte.c:167-171](), [psyz/include/psyz/gte.h:90]()

## Mathematical Utilities

| Function | Description |
| :--- | :--- |
| `RotMatrix` | Generates a rotation matrix from Euler angles (`SVECTOR`) [psyz/tests/test_libgte.cpp:149-160](). |
| `MulMatrix` | Multiplies two 3x3 matrices. |
| `VectorNormal` | Normalizes a vector to a length of 4096 (1.0 in fixed-point). |
| `NormalColorCol` | Calculates light intensity based on a surface normal and the light matrix `L1`. |

**Sources:** [psyz/src/psyz/libgte.c:51-53](), [psyz/include/libgte.h:12-23](), [psyz/tests/test_libgte.cpp:149-174]()

---

# Page: GTE Emulator Bridge Interface

# GTE Emulator Bridge Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz/audio.h](psyz/include/psyz/audio.h)
- [psyz/include/psyz/cd.h](psyz/include/psyz/cd.h)
- [psyz/include/psyz/dma.h](psyz/include/psyz/dma.h)
- [psyz/include/psyz/gpu.h](psyz/include/psyz/gpu.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/include/psyz/input.h](psyz/include/psyz/input.h)
- [psyz/include/psyz/spu.h](psyz/include/psyz/spu.h)
- [psyz/include/psyz/timers.h](psyz/include/psyz/timers.h)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)

</details>



The **GTE Emulator Bridge Interface** provides a low-level entry point into the Geometry Transformation Engine (GTE) emulation layer. While the high-level `libgte.h` API is intended for game code, the bridge interface defined in `psyz/gte.h` allows external MIPS emulators, static recompilers, or debuggers to interact directly with the GTE's internal register file and instruction dispatcher.

This interface mirrors the PlayStation's COP2 (Coprocessor 2) behavior, allowing the host to forward MIPS instructions like `MTC2` (Move to Coprocessor 2), `MFC2` (Move from Coprocessor 2), and `COP2` (Execute Coprocessor Command) to the PSY-Z implementation.

### Architecture Overview

The bridge acts as a translation layer between raw MIPS-style register indices/command words and the internal state variables defined in `libgte.c`.

#### Bridge Data Flow
The following diagram illustrates how an external emulator forwards instructions through the bridge to the internal GTE state.

**GTE Bridge Dispatch Logic**
```mermaid
graph TD
    subgraph "External Emulator / Recompiler"
        MIPS_INSTR["MIPS Instruction (e.g., COP2 0x0180001)"]
        MTC2["MTC2 rt, rd (Move to GTE)"]
        MFC2["MFC2 rt, rd (Move from GTE)"]
    end

    subgraph "Psyz GTE Bridge (psyz/gte.h)"
        Psyz_GteCommand["Psyz_GteCommand(cmd)"]
        Psyz_GteDataWrite["Psyz_GteDataWrite(reg, val)"]
        Psyz_GteDataRead["Psyz_GteDataRead(reg)"]
    end

    subgraph "Internal GTE State (libgte.c)"
        REG_FILE["Register File (V0, V1, IR0-3, MAC0-3, etc.)"]
        OPCODES["Opcode Implementations (RTPS, RTPT, MVMVA, etc.)"]
    end

    MIPS_INSTR --> Psyz_GteCommand
    MTC2 --> Psyz_GteDataWrite
    MFC2 --> Psyz_GteDataRead
    
    Psyz_GteCommand --> OPCODES
    Psyz_GteDataWrite --> REG_FILE
    Psyz_GteDataRead --> REG_FILE
    OPCODES --> REG_FILE
```
**Sources:** [psyz/include/psyz/gte.h:14-74](), [psyz/src/psyz/libgte.c:20-61]()

---

### Register Access (MTC2 / MFC2)

The GTE separates its registers into two banks: **Data Registers** (accessed via `MTC2`/`MFC2`) and **Control Registers** (accessed via `CTC2`/`CFC2`).

#### Data Registers (COP2 Data)
These registers hold the primary operands for geometric math, including input vectors, accumulators, and the results of transformations (screen coordinates and Z-depth).

*   **Read:** `unsigned int Psyz_GteDataRead(unsigned reg)` [psyz/include/psyz/gte.h:24]()
*   **Write:** `void Psyz_GteDataWrite(unsigned reg, unsigned int value)` [psyz/include/psyz/gte.h:37]()

| Index | Name | Internal Mapping in `libgte.c` | Description |
|:---|:---|:---|:---|
| 0-5 | V0, V1, V2 | `V0`, `V1`, `V2` | Input vectors (16-bit components) |
| 6 | RGBC | `RGBC` | Input color and GPU code |
| 7 | OTZ | `OTZ` | Average Z value |
| 8 | IR0 | `IR0` | 16-bit Accumulator |
| 9-11 | IR1, IR2, IR3 | `IR1`, `IR2`, `IR3` | 16-bit Vector Accumulators |
| 12-15 | SXY0, SXY1, SXY2, SXYP | `SX0-2`, `SY0-2`, `SXP`, `SYP` | Screen XY FIFOs (packed) |
| 16-19 | SZ0, SZ1, SZ2, SZ3 | `SZ0`, `SZ1`, `SZ2`, `SZ3` | Screen Z FIFOs |
| 20-22 | RGB0, RGB1, RGB2 | `RGB0`, `RGB1`, `RGB2` | Color FIFOs |
| 24 | MAC0 | `MAC0` | 32-bit Math Accumulator |
| 25-27 | MAC1, MAC2, MAC3 | `MAC1`, `MAC2`, `MAC3` | 32-bit Vector Accumulators |

**Sources:** [psyz/src/psyz/libgte.c:20-50](), [psyz/include/psyz/gte.h:14-37]()

#### Control Registers (COP2 Control)
These registers hold the transformation environment, such as matrices, background colors, and the projection distance.

*   **Read:** `unsigned int Psyz_GteCtrlRead(unsigned reg)` [psyz/include/psyz/gte.h:49]()
*   **Write:** `void Psyz_GteCtrlWrite(unsigned reg, unsigned int value)` [psyz/include/psyz/gte.h:62]()

| Index | Name | Internal Mapping in `libgte.c` | Description |
|:---|:---|:---|:---|
| 0-4 | R11R12-R33 | `M.m[0][0]` to `M.m[2][2]` | Rotation Matrix (3x3) |
| 5-7 | TRX, TRY, TRZ | `M.t[0]`, `M.t[1]`, `M.t[2]` | Translation Vector |
| 24-25 | OFX, OFY | `OFX`, `OFY` | Screen Offset |
| 26 | H | `H` | Projection plane distance |
| 31 | FLAG | `FLAG` | GTE status/error flags |

**Sources:** [psyz/src/psyz/libgte.c:51-61](), [psyz/include/psyz/gte.h:39-62]()

---

### Command Dispatch (Psyz_GteCommand)

The function `Psyz_GteCommand(unsigned int cmd)` [psyz/include/psyz/gte.h:74]() is the central dispatcher for all GTE opcodes. It accepts a 25-bit command word where bits 0-5 typically define the operation.

#### Bridge to Code Entity Mapping
This diagram maps the natural language instruction names to the bridge functions and their internal implementations.

**Instruction Mapping Diagram**
```mermaid
graph LR
    subgraph "Bridge API (psyz/gte.h)"
        CMD["Psyz_GteCommand"]
        RTPS_B["Psyz_GteRtps"]
        RTPT_B["Psyz_GteRtpt"]
        NCLIP_B["Psyz_GteNclip"]
        AVSZ3_B["Psyz_GteAvsz3"]
    end

    subgraph "Internal Implementation (libgte.c)"
        RTPS_I["RotTransPers()"]
        RTPT_I["RotTransPers3()"]
        NCLIP_I["NormalClip()"]
        MVMVA_I["MVMVA()"]
    end

    CMD -- "0x01" --> RTPS_B
    CMD -- "0x28" --> RTPT_B
    CMD -- "0x06" --> NCLIP_B
    
    RTPS_B --> RTPS_I
    RTPT_B --> RTPT_I
    NCLIP_B --> NCLIP_I
```
**Sources:** [psyz/include/psyz/gte.h:84-90](), [psyz/src/psyz/libgte.c:63-64](), [psyz/tests/test_libgte.cpp:42-49]()

---

### Specialized Load/Store Helpers

To optimize performance for common PSY-Q patterns, the bridge provides specialized functions that bypass the generic register index overhead. These are particularly useful for static recompilers that can identify specific GTE macro sequences.

| Function | Purpose | Related Internal State |
|:---|:---|:---|
| `Psyz_GteLdRgb(CVECTOR* v)` | Load RGBC from a `CVECTOR` | `RGBC` [psyz/src/psyz/libgte.c:175]() |
| `Psyz_GteStRgb(CVECTOR* v)` | Store RGB2 result to a `CVECTOR` | `RGB2` [psyz/src/psyz/libgte.c:176]() |
| `Psyz_GteLdv0(SVECTOR* v)` | Load V0 from an `SVECTOR` | `V0` [psyz/include/psyz/gte.h:91]() |
| `Psyz_GteStsxy(unsigned int* out)` | Store packed SXY0 | `SX0`, `SY0` [psyz/include/psyz/gte.h:95]() |
| `Psyz_GteStszotz(unsigned int* out)` | Store SZ3 and OTZ | `SZ3`, `OTZ` [psyz/include/psyz/gte.h:99]() |

**Sources:** [psyz/include/psyz/gte.h:76-101](), [psyz/src/psyz/libgte.c:175-200]()

---

### Implementation Details

#### Saturation and Flags
The GTE implementation in `libgte.c` strictly adheres to the PS1's fixed-point behavior, including 44-bit accumulator logic and saturation. When an operation results in an overflow, the bridge updates the `FLAG` register bits (e.g., `FLAG_MAC1_OVF_POS`, `FLAG_IR1_SAT`).

The internal function `FLAG_update_error()` [psyz/src/psyz/libgte.c:90-94]() is called after operations to set bit 31 if any error bits in the `FLAG_ERROR_MASK` [psyz/src/psyz/libgte.c:86]() are active.

#### Data Packing
Screen coordinates (SX/SY) are stored internally as individual shorts but are exposed through the bridge as packed 32-bit words using the `SXY(sx, sy)` macro [psyz/src/psyz/libgte.c:36-38](). This ensures that sign extension does not corrupt the upper half of the register when reading/writing via the bridge.

**Sources:** [psyz/src/psyz/libgte.c:33-94]()

---

# Page: Audio Subsystem

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/libsnd.h](psyz/include/libsnd.h)
- [psyz/include/libspu.h](psyz/include/libspu.h)
- [psyz/include/psyz/assert.h](psyz/include/psyz/assert.h)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



The PSY-Z Audio Subsystem provides a multi-layered emulation of the PlayStation 1 sound stack. It ranges from low-level SPU hardware register emulation to high-level MIDI-like sequencing and CD-DA playback, eventually outputting through a modern SDL3 or platform-native audio backend.

### System Architecture

The audio stack is divided into four distinct layers that mirror the original hardware and software relationship:

1.  **Sequencer Layer (`libsnd`)**: Handles high-level MIDI-style sequencing, VAB bank management, and the Sound Virtual Machine (SVM).
2.  **Hardware API Layer (`libspu`)**: Provides the public interface for voice attributes, SPU RAM management, and reverb control.
3.  **Emulation Core (`psyz_spu`)**: A software-based 24-voice SPU emulator that performs ADPCM decoding, Gaussian interpolation, and ADSR envelope processing.
4.  **Backend Layer (`sdl3_audio`)**: Bridges the emulator's sample output to the host system's audio hardware.

### Audio Data Flow

The following diagram illustrates how audio data moves from high-level sequence commands down to the final PCM output.

**Audio Pipeline Overview**
```mermaid
graph TD
    subgraph "High-Level Logic (libsnd)"
        [libsnd_API] --> ["Sound Virtual Machine (SVM)"]
        ["SVM"] --> ["SeqStruct (Sequencer)"]
    end

    subgraph "Hardware Abstraction (libspu)"
        ["SeqStruct (Sequencer)"] --> [libspu_API]
        [libspu_API] --> ["SPU Register Map (SPU_RXX)"]
    end

    subgraph "Emulation Core (psyz_spu)"
        ["SPU Register Map (SPU_RXX)"] --> ["VoiceState (24 Voices)"]
        ["VoiceState (24 Voices)"] --> ["ADPCM Decoder"]
        ["ADPCM Decoder"] --> ["Gaussian Interpolator"]
        ["Gaussian Interpolator"] --> ["ADSR State Machine"]
        ["CD Audio Ring Buffer"] --> ["Mixer"]
        ["ADSR State Machine"] --> ["Mixer"]
    end

    subgraph "Output Backend (SDL3)"
        ["Mixer"] --> ["audio_callback"]
        ["audio_callback"] --> ["SDL_AudioStream"]
    end
```
**Sources:** [psyz/src/platform/sdl3_audio.c:14-33](), [psyz/src/psyz/psyz_spu.c:88-128](), [psyz/src/psyz/libsnd.c:39-58]().

---

### Component Overview

#### [SPU Emulation Core (psyz_spu)](#5.1)
The core emulator [psyz/src/psyz/psyz_spu.c:1-162]() implements the 24-voice hardware SPU. It handles the low-level heavy lifting, including decoding 16-byte ADPCM blocks into 28 samples [psyz/src/psyz/psyz_spu.c:41-72]() and applying Gaussian interpolation using the `spu_gauss_tbl` [psyz/src/psyz/psyz_spu.c:6-7](). It also manages the ADSR envelope state machine (`AdsrState`) [psyz/src/psyz/psyz_spu.c:80-86]().

For details, see [SPU Emulation Core (psyz_spu)](#5.1).

#### [Sound Library (libsnd) & Sequencer](#5.2)
`libsnd` is the high-level sequencer library. It manages `SeqStruct` objects [decomp/src/libsnd/libsnd_private.h:43-98]() for MIDI-like playback and uses a Sound Virtual Machine (SVM) to translate sequence events into SPU register writes. The library handles VAB (Voice Bank) headers and program attributes [psyz/include/libsnd.h:176-183]().

For details, see [Sound Library (libsnd) & Sequencer](#5.2).

#### [SPU Register API (libspu) & SDL3 Audio Backend](#5.3)
This layer provides the standard `libspu.h` API used by games. It maps API calls to the internal `SPU_RXX` register structure [psyz/src/psyz/libspu.c:6-10](). The `sdl3_audio` backend uses an asynchronous callback (`audio_callback`) [psyz/src/platform/sdl3_audio.c:14-33]() to pull samples from the SPU at the required sample rate (44100Hz).

For details, see [SPU Register API (libspu) & SDL3 Audio Backend](#5.3).

---

### Code Entity Mapping

The following diagram bridges the conceptual audio subsystems to the specific data structures and files in the codebase.

**System to Code Entity Mapping**
```mermaid
classDiagram
    class libsnd {
        +SeqStruct _ss_score
        +SndSeqTickEnv _snd_seq_tick_env
        +SsInit()
        +SsSeqOpen()
    }
    class libspu {
        +SPU_RXX _spu_RXX
        +SpuInit()
        +SpuSetVoiceAttr()
    }
    class psyz_spu {
        +VoiceState voice[24]
        +spu_adpcm_decode_block()
        +Psyz_SpuPullSamples()
    }
    class sdl3_audio {
        +SDL_AudioStream sdl_stream
        +audio_callback()
        +Psyz_AudioInit()
    }

    libsnd ..> libspu : "Calls API"
    libspu ..> psyz_spu : "Writes Registers"
    psyz_spu <.. sdl3_audio : "Pulls PCM Samples"
```
**Sources:** [psyz/src/psyz/libsnd.c:17-48](), [psyz/src/psyz/libspu.c:6-8](), [psyz/src/psyz/psyz_spu.c:108-120](), [psyz/src/platform/sdl3_audio.c:9-33]().

### Audio Specifications

| Feature | Specification | Implementation Note |
| :--- | :--- | :--- |
| **Channels** | 24 Voices + CD-DA | Managed in `VoiceState` array [psyz/src/psyz/psyz_spu.c:120]() |
| **Sample Rate** | 44100 Hz | Defined as `PSYZ_SPU_SAMPLE_RATE` [psyz/src/platform/sdl3_audio.c:51]() |
| **Format** | 16-bit PCM Stereo | `SDL_AUDIO_S16` [psyz/src/platform/sdl3_audio.c:49]() |
| **SPU RAM** | 512 KB | `PSYZ_SPU_RAM_SIZE` [psyz/src/psyz/psyz_spu.c:112]() |
| **Interpolation** | 4-point Gaussian | `spu_gauss.h` lookup table [psyz/src/psyz/psyz_spu.c:6]() |
| **CD Audio** | XA-ADPCM / CD-DA | Refilled via `Psyz_CdPullSamples` into ring buffer [psyz/src/psyz/psyz_spu.c:122-125]() |

**Sources:** [psyz/src/psyz/psyz_spu.c:112-125](), [psyz/src/platform/sdl3_audio.c:48-52]().

---

# Page: SPU Emulation Core (psyz_spu)

# SPU Emulation Core (psyz_spu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/include/common.h](decomp/include/common.h)
- [decomp/src/libsnd/sssmv.c](decomp/src/libsnd/sssmv.c)
- [decomp/src/libsnd/vs_vtbp.c](decomp/src/libsnd/vs_vtbp.c)
- [decomp/src/libspu/s_gtm.c](decomp/src/libspu/s_gtm.c)
- [decomp/src/libspu/s_m.c](decomp/src/libspu/s_m.c)
- [decomp/src/libspu/s_m_m.c](decomp/src/libspu/s_m_m.c)
- [decomp/src/libspu/s_sca.c](decomp/src/libspu/s_sca.c)
- [decomp/src/libspu/s_stm.c](decomp/src/libspu/s_stm.c)
- [decomp/src/libspu/s_stsa.c](decomp/src/libspu/s_stsa.c)
- [decomp/src/libspu/s_wp.c](decomp/src/libspu/s_wp.c)
- [decomp/src/libspu/spu.c](decomp/src/libspu/spu.c)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/src/psyz/spu_gauss.h](psyz/src/psyz/spu_gauss.h)
- [psyz/tests/expected/spu/loop_t0.test.pcm](psyz/tests/expected/spu/loop_t0.test.pcm)
- [psyz/tests/expected/spu/loop_t1.test.pcm](psyz/tests/expected/spu/loop_t1.test.pcm)
- [psyz/tests/expected/spu/sine.test.pcm](psyz/tests/expected/spu/sine.test.pcm)
- [psyz/tests/expected/spu/sine_high.test.pcm](psyz/tests/expected/spu/sine_high.test.pcm)
- [psyz/tests/expected/spu/sine_low.test.pcm](psyz/tests/expected/spu/sine_low.test.pcm)
- [psyz/tests/expected/spu/square.test.pcm](psyz/tests/expected/spu/square.test.pcm)
- [psyz/tests/expected/spu/triangle.test.pcm](psyz/tests/expected/spu/triangle.test.pcm)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



The `psyz_spu` core is a 24-voice software synthesizer that emulates the PlayStation Sound Processing Unit (SPU). It handles ADPCM decoding, ADSR envelope generation, pitch modulation, and SPU RAM management, providing a bit-accurate audio pipeline for the PSY-Z subsystem.

## Core Architecture & Execution Pipeline

The SPU emulation operates on a pull-based model. The platform audio backend (e.g., `sdl3_audio.c`) requests a specific number of samples, which triggers the `Psyz_SpuPullSamples` execution pipeline.

### Psyz_SpuPullSamples Pipeline
1.  **CD-DA Mixing**: Pulls samples from the CD ring buffer if CD audio is enabled [psyz/src/psyz/psyz_spu.c:593]().
2.  **Voice Processing**: Iterates through all 24 voices to calculate their contribution [psyz/src/psyz/psyz_spu.c:593]().
    *   **ADPCM Decoding**: Decodes 16-byte blocks into 28 samples when the internal buffer is exhausted [psyz/src/psyz/psyz_spu.c:41-72]().
    *   **Gaussian Interpolation**: Resamples audio based on the voice's pitch register using `spu_gauss_tbl` [psyz/src/psyz/psyz_spu.c:593]().
    *   **ADSR State Machine**: Updates the volume envelope (`env_vol`) based on the current `AdsrState` [psyz/src/psyz/psyz_spu.c:454-577]().
3.  **Capture Buffer**: Writes the mixed output back to SPU RAM if the capture feature is enabled [psyz/src/psyz/psyz_spu.c:593]().
4.  **Final Mix**: Applies master volume and clamps the final 16-bit stereo output [psyz/src/psyz/psyz_spu.c:593]().

### Audio Data Flow
The following diagram maps the high-level audio flow to the internal code structures and functions.

**Audio Subsystem Data Flow**
```mermaid
graph TD
    subgraph "Hardware Emulation (psyz_spu.c)"
        RAM["spu.ram (512KB)"]
        VOICE["VoiceState[24]"]
        REGS["SpuUnion (_spu_RXX)"]
        CD_RING["spu.cd_ring"]
    end

    subgraph "Processing Logic"
        DECODE["spu_adpcm_decode_block"]
        GAUSS["Gaussian Interpolation (spu_gauss_tbl)"]
        ADSR["AdsrState Machine"]
    end

    subgraph "Platform Backend (sdl3_audio.c)"
        CALLBACK["audio_callback"]
        STREAM["SDL_AudioStream"]
    end

    RAM -->|ADPCM Blocks| DECODE
    DECODE -->|Raw Samples| VOICE
    VOICE --> GAUSS
    GAUSS --> ADSR
    ADSR -->|Mixed Output| CALLBACK
    CD_RING -->|CD-DA| CALLBACK
    CALLBACK --> STREAM
    REGS -->|Pitch/Addr/ADSR| VOICE
```
Sources: [psyz/src/psyz/psyz_spu.c:111-128](), [psyz/src/psyz/psyz_spu.c:41-43](), [psyz/src/platform/sdl3_audio.c:14-33]()

---

## ADPCM Decoding & Interpolation

The SPU uses a proprietary 4-bit ADPCM format. Each 16-byte block contains a shift/filter header and 28 samples [psyz/src/psyz/psyz_spu.c:14-16]().

### Gaussian Interpolation
To support variable pitch, the emulator implements Gaussian interpolation. It maintains a 4-sample window (`gwin`) and uses the `spu_gauss_tbl` (a 1024-entry lookup table) to calculate the intermediate sample value based on the fractional pitch position `spos` [psyz/src/psyz/psyz_spu.c:593]().

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Decode Function** | `spu_adpcm_decode_block` | Decodes 4-bit nibbles using 5 standard PS1 filters [psyz/src/psyz/psyz_spu.c:41-72](). |
| **Pitch Control** | `vs->sinc` | Calculated as `pitch_reg << 4` to determine the step size per output tick [psyz/src/psyz/psyz_spu.c:96](). |
| **Lookup Table** | `spu_gauss_tbl` | Fixed-point coefficients for 4-point Gaussian interpolation [psyz/src/psyz/spu_gauss.h:1-138](). |

Sources: [psyz/src/psyz/psyz_spu.c:41-72](), [psyz/src/psyz/psyz_spu.c:593]()

---

## ADSR Envelope State Machine

Each voice's amplitude is controlled by an ADSR (Attack, Decay, Sustain, Release) state machine. The state transitions are driven by the `key_on` and `key_off` registers [psyz/src/psyz/psyz_spu.c:80-86]().

### AdsrState Transitions
1.  **ADSR_ATTACK**: Volume increases linearly or exponentially until it reaches maximum (0x7FFF) [psyz/src/psyz/psyz_spu.c:466-486]().
2.  **ADSR_DECAY**: Volume decreases until it reaches the `Sustain Level` defined in the ADSR registers [psyz/src/psyz/psyz_spu.c:488-503]().
3.  **ADSR_SUSTAIN**: Volume stays at the sustain level or follows a sustain rate [psyz/src/psyz/psyz_spu.c:505-528]().
4.  **ADSR_RELEASE**: Triggered by `key_off`, the volume drops to zero [psyz/src/psyz/psyz_spu.c:530-545]().
5.  **ADSR_OFF**: The voice is inactive and contributes no audio [psyz/src/psyz/psyz_spu.c:547-550]().

Sources: [psyz/src/psyz/psyz_spu.c:80-86](), [psyz/src/psyz/psyz_spu.c:454-577]()

---

## Memory & MMIO Register Mapping

The SPU emulation manages 512KB of internal RAM (`spu.ram`) and a set of Memory Mapped I/O (MMIO) registers defined by the `SpuUnion` and `SPU_RXX` structures [psyz/src/psyz/psyz_spu.c:111-112](), [decomp/src/libspu/libspu_private.h:1-20]().

### Register Access Bridge
The `SpuUnion` aliases the hardware register map, allowing the emulator to react to register writes in real-time.

**MMIO Mapping Logic**
```mermaid
graph LR
    subgraph "PSY-Q API (libspu)"
        SPUW["SPUW(reg, val)"]
        SPUR["SPUR(reg)"]
    end

    subgraph "Emulator Bridge (psyz_spu.c)"
        WRITE["Psyz_SpuWrite"]
        READ["Psyz_SpuRead"]
        UNION["union SpuUnion* _spu_RXX"]
    end

    subgraph "Subsystem"
        FIFO["Psyz_SpuFifoWrite"]
        ADDR["Psyz_SpuSetTransferAddr"]
    end

    SPUW --> WRITE
    SPUR --> READ
    WRITE --> UNION
    WRITE -->|Reg 0x1A8| FIFO
    WRITE -->|Reg 0x1A6| ADDR
```
Sources: [psyz/src/psyz/psyz_spu.c:130-166](), [psyz/src/psyz/psyz_spu.c:170-184](), [decomp/src/libspu/spu.c:6-15]()

### SPU RAM Management
*   **Direct Access**: `Psyz_SpuMemWrite` and `Psyz_SpuMemRead` handle bulk transfers, including address wrapping at the 512KB boundary [psyz/src/psyz/psyz_spu.c:185-205]().
*   **FIFO Transfers**: `Psyz_SpuFifoWrite` emulates the hardware transfer FIFO, automatically advancing the `transfer_addr` after each 16-bit write [psyz/src/psyz/psyz_spu.c:170-178]().
*   **Heap Management**: The decompiled `SpuMalloc` and `SpuFree` functions manage blocks within SPU RAM using the `_spu_memList` array [decomp/src/libspu/s_m_m.c:3-70]().

Sources: [psyz/src/psyz/psyz_spu.c:170-205](), [psyz/tests/test_libspu.cpp:43-96](), [decomp/src/libspu/s_m_m.c:3-70]()

---

# Page: Sound Library (libsnd) & Sequencer

# Sound Library (libsnd) & Sequencer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/export.csv](decomp/export.csv)
- [decomp/src/libetc/vsync.c](decomp/src/libetc/vsync.c)
- [decomp/src/libgpu/prim.c](decomp/src/libgpu/prim.c)
- [decomp/src/libsnd/dmyprint.c](decomp/src/libsnd/dmyprint.c)
- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [decomp/src/libsnd/playmode.c](decomp/src/libsnd/playmode.c)
- [decomp/src/libsnd/ssclose.c](decomp/src/libsnd/ssclose.c)
- [decomp/src/libsnd/ssinit.c](decomp/src/libsnd/ssinit.c)
- [decomp/src/libsnd/ssinit_c.c](decomp/src/libsnd/ssinit_c.c)
- [decomp/src/libsnd/ssloop.c](decomp/src/libsnd/ssloop.c)
- [decomp/src/libsnd/ssstop.c](decomp/src/libsnd/ssstop.c)
- [decomp/src/libsnd/sstable.c](decomp/src/libsnd/sstable.c)
- [decomp/src/libsnd/sstick.c](decomp/src/libsnd/sstick.c)
- [decomp/src/libsnd/ssvol.c](decomp/src/libsnd/ssvol.c)
- [decomp/src/libsnd/ut_keyv.c](decomp/src/libsnd/ut_keyv.c)
- [decomp/src/libsnd/ut_vvol.c](decomp/src/libsnd/ut_vvol.c)
- [decomp/src/libsnd/vm_aloc2.c](decomp/src/libsnd/vm_aloc2.c)
- [decomp/src/libsnd/vm_autop.c](decomp/src/libsnd/vm_autop.c)
- [decomp/src/libsnd/vm_doff.c](decomp/src/libsnd/vm_doff.c)
- [decomp/src/libsnd/vm_f.c](decomp/src/libsnd/vm_f.c)
- [decomp/src/libsnd/vm_g.c](decomp/src/libsnd/vm_g.c)
- [decomp/src/libsnd/vm_init.c](decomp/src/libsnd/vm_init.c)
- [decomp/src/libsnd/vm_seq.c](decomp/src/libsnd/vm_seq.c)
- [decomp/src/libsnd/vs_vh.c](decomp/src/libsnd/vs_vh.c)
- [decomp/src/libspu/s_it.c](decomp/src/libspu/s_it.c)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/libsnd.h](psyz/include/libsnd.h)
- [psyz/include/libspu.h](psyz/include/libspu.h)
- [psyz/include/psyz/assert.h](psyz/include/psyz/assert.h)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)

</details>



The `libsnd` library provides a high-level MIDI-like sequencer and voice management system. It abstracts the low-level SPU hardware (handled by `libspu`) into a Sound Virtual Machine (SVM) capable of playing complex sequences (SEQ/SEP formats) and managing instrument banks (VAB).

## Library Initialization & Data Flow

Initialization is handled by `SsInit`, which sets the SPU hardware and internal state to a known baseline.

### `SsInit` Lifecycle
1.  **SPU Reset**: The function initializes the first 0x180 bytes of SPU MMIO (voice registers) with `default_voice` parameters and the common registers with `default_state` `[psyz/src/psyz/libsnd.c:42-46]()`.
2.  **SVM Startup**: Calls `_SsVmInit` to initialize the Sound Virtual Machine `[psyz/src/psyz/libsnd.c:48]()`.
3.  **Callback Clearing**: Nullifies the `_SsMarkCallback` table used for sequence markers `[psyz/src/psyz/libsnd.c:49-53]()`.
4.  **Timing**: Sets `VBLANK_MINUS` to 60 (defaulting to NTSC timing) `[psyz/src/psyz/libsnd.c:55]()`.

### Sound Library Entity Mapping
This diagram maps high-level concepts to the specific structures and global arrays used in the implementation.

```mermaid
graph TD
    subgraph "Sequencer State"
        A["Sequence Data (SEQ/SEP)"] --> B["SsSeqOpen()"]
        B --> C["_ss_score[32]"]
        style C stroke-width:2px
    end

    subgraph "Voice Bank (VAB)"
        D["VAB Header (.VH)"] --> E["SsVabOpenHead()"]
        E --> F["_svm_vab_vh[16]"]
        E --> G["_svm_vab_pg[16]"]
        E --> H["_svm_vab_tn[16]"]
    end

    subgraph "Sound Virtual Machine (SVM)"
        C --> I["_SsVmFlush()"]
        F & G & H --> I
        I --> J["_svm_sreg_dirty[24]"]
        J --> K["_svm_sreg_buf[24]"]
        K --> L["SPU Hardware Registers"]
    end

    linkStyle default stroke:#333,stroke-width:1px;
```
**Sources:** `[psyz/src/psyz/libsnd.c:12-20]()`, `[decomp/src/libsnd/libsnd_private.h:205-223]()`, `[decomp/src/libsnd/vm_f.c:3-5]()`.

## VAB (Voice Bank) Management

VAB files contain the instrument definitions (Programs) and waveform attributes (Tones/VAGs).

*   **`SsVabOpenHead`**: Parses the VAB header and program attributes. It calculates the required SPU RAM for waveforms and allocates it via `SpuMalloc` `[decomp/src/libsnd/vs_vh.c:121-128]()`.
*   **`_svm_vab_vh`**: Stores pointers to the `VabHdr` for each of the 16 possible slots `[decomp/src/libsnd/vm_g.c:18]()`.
*   **`_svm_vab_pg`**: Stores pointers to `ProgAtr` (Program Attributes) which define master volume, priority, and pan for a set of tones `[decomp/src/libsnd/vm_g.c:19]()`.
*   **`_svm_vab_tn`**: Stores pointers to `VagAtr` (Tone Attributes) defining ADSR, pitch, and SPU RAM offsets `[decomp/src/libsnd/vm_g.c:20]()`.

## The Sound Virtual Machine (SVM)

The SVM acts as an intermediary between the sequencer and the SPU. It handles voice allocation, envelope calculations, and software-based panning/volume modulation.

### Sequence Internals: `SeqStruct`
The `SeqStruct` (referenced via `_ss_score`) tracks the playback state of an individual sequence `[decomp/src/libsnd/libsnd_private.h:43-98]()`.

| Field | Description |
| :--- | :--- |
| `read_pos` | Current pointer in the MIDI data stream. |
| `loop_pos` | Pointer to the beginning of a loop point. |
| `vol_l` / `vol_r` | Master sequence volume. |
| `panpot[16]` | Current pan for each of the 16 MIDI channels. |
| `programs[16]` | Current program (instrument) assigned to each channel. |
| `flags` | Bitmask for playback status (e.g., `SEQ_FLAG_PLAYING`). |

### Dirty Register Optimization
To minimize SPU register writes, `libsnd` uses a buffering and dirty-flag system.
1.  Changes to voice parameters (volume, pitch, ADSR) are written to `_svm_sreg_buf` `[decomp/src/libsnd/vm_f.c:4]()`.
2.  The corresponding bit in `_svm_sreg_dirty` is set (e.g., `0x1` for volume, `0x4` for pitch, `0x10` for ADSR) `[decomp/src/libsnd/vm_f.c:65-78]()`.
3.  **`_SsVmFlush`**: Called every tick to synchronize dirty registers to the SPU hardware `[decomp/src/libsnd/vm_f.c:24-95]()`.

### Voice Allocation Flow
When a note is triggered, the SVM must find an available voice and configure it.

```mermaid
sequenceDiagram
    participant S as Sequencer (sstick)
    participant V as SVM (vm_aloc)
    participant D as Dirty Flags
    participant B as Register Buffer

    S->>V: Trigger Note (Prog, Tone, Note)
    V->>V: Find Free Voice (_svm_voice)
    V->>B: Set ADSR from VagAtr (adsr1, adsr2)
    V->>B: Set SPU Addr (reserved2 offset)
    V->>D: Set _svm_sreg_dirty[voice] |= 0x38
    Note over D, B: During next _SsVmFlush
    B->>D: Check Dirty Bits
    D->>SPU: SPUW(voice.addr, buf.addr)
    D->>SPU: SPUW(voice.adsr, buf.adsr)
```
**Sources:** `[decomp/src/libsnd/vm_aloc2.c:6-35]()`, `[decomp/src/libsnd/vm_f.c:64-80]()`.

## Sequencer Timing & Callbacks

The sequencer relies on a "tick" mechanism to process MIDI events.

*   **`_snd_seq_tick_env`**: A `SndSeqTickEnv` struct that manages the tick mode (e.g., `SS_TICKVSYNC`) and holds the callback pointers `tick_cb` and `vsync_cb` `[decomp/src/libsnd/libsnd_private.h:104-113]()`.
*   **`sstick.c`**: Contains the core logic for advancing the `read_pos` of active sequences, processing delta times, and dispatching MIDI events to `_SsNoteOn`, `_SsSetControlChange`, etc. `[psyz/src/psyz/libsnd.c:109-133]()`.
*   **`VBLANK_MINUS`**: A global counter used to synchronize sequence tempo with the system's VSync rate `[psyz/src/psyz/libsnd.c:55]()`.

## Implementation Details (PSY-Z)

In the PSY-Z environment, `libsnd` is implemented as a hybrid:
*   **Decompiled Logic**: Most of the complex SVM and sequencer logic is linked directly from the `decomp/src/libsnd` directory (e.g., `ssinit.c`, `vm_f.c`, `vs_vh.c`) `[psyz/CMakeLists.txt:82-137]()`.
*   **SPU Bridge**: The `SPUR` and `SPUW` macros are redefined in `libsnd_private.h` to call `Psyz_SpuRead` and `Psyz_SpuWrite` when compiled for the PSY-Z platform, ensuring the decompiled code interacts correctly with the emulated SPU `[decomp/src/libsnd/libsnd_private.h:197-203]()`.

**Sources:**
*   `libsnd` API & Constants: `[psyz/include/libsnd.h:1-170]()`
*   SVM Internal Structures: `[decomp/src/libsnd/libsnd_private.h:1-238]()`
*   SVM Flush & Dirty Flags: `[decomp/src/libsnd/vm_f.c:3-95]()`
*   VAB Opening Logic: `[decomp/src/libsnd/vs_vh.c:18-152]()`
*   PSY-Z Library Init: `[psyz/src/psyz/libsnd.c:39-58]()`

---

# Page: SPU Register API (libspu) & SDL3 Audio Backend

# SPU Register API (libspu) & SDL3 Audio Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libsnd/sscall.c](decomp/src/libsnd/sscall.c)
- [decomp/src/libspu/libdma.h](decomp/src/libspu/libdma.h)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/src/libspu/s_crwa.c](decomp/src/libspu/s_crwa.c)
- [decomp/src/libspu/s_gva.c](decomp/src/libspu/s_gva.c)
- [decomp/src/libspu/s_i.c](decomp/src/libspu/s_i.c)
- [decomp/src/libspu/s_ini.c](decomp/src/libspu/s_ini.c)
- [decomp/src/libspu/s_m_f.c](decomp/src/libspu/s_m_f.c)
- [decomp/src/libspu/s_m_util.c](decomp/src/libspu/s_m_util.c)
- [decomp/src/libspu/s_q.c](decomp/src/libspu/s_q.c)
- [decomp/src/libspu/s_sr.c](decomp/src/libspu/s_sr.c)
- [decomp/src/libspu/sr_gaks.c](decomp/src/libspu/sr_gaks.c)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



This section documents the public-facing SPU (Sound Processing Unit) API provided by `libspu`, the underlying memory management for SPU RAM, and the SDL3-based audio backend that bridges the emulated SPU state to the host platform's audio hardware.

## SPU Register API (libspu)

The `libspu` library provides the high-level interface for game code to interact with the SPU. In PSY-Z, these functions are decompiled from the original PSY-Q library and adapted to interface with the `Psyz_Spu` emulation core via a register-intercept mechanism.

### Register Intercept Mechanism (`SPUR`/`SPUW`)

Because the emulated SPU does not reside at a fixed MIPS memory address, `libspu` uses macros to read and write registers. These macros translate field accesses into calls to the PSY-Z emulation core.

| Macro | Implementation | Purpose |
| :--- | :--- | :--- |
| `SPUR(field)` | `Psyz_SpuRead(offsetof(SPU_RXX, field))` | Intercepts register reads. |
| `SPUW(field, val)` | `Psyz_SpuWrite(offsetof(SPU_RXX, field), val)` | Intercepts register writes. |

**Sources:** `[decomp/src/libspu/libspu_private.h:154-161]()`

### Public API Functions

*   **`SpuInit`**: Initializes the SPU library and performs a cold reset of the SPU hardware state `[decomp/src/libspu/s_i.c:3-3]()`. It calls `_SpuInit(0)` which resets center notes and clears the SPU event handlers `[decomp/src/libspu/s_ini.c:25-56]()`.
*   **`SpuMalloc` / `SpuFree`**: Manages the SPU RAM heap. `SpuFree` marks blocks as available in the `_spu_memList` and triggers garbage collection via `_spu_gcSPU` `[decomp/src/libspu/s_m_f.c:3-16]()`.
*   **`SpuSetVoiceAttr`**: Configures voice parameters (pitch, volume, ADSR, sample address) by writing to the `SPU_VOICE_REG` structures `[decomp/src/libspu/libspu_private.h:84-91]()`.
*   **`SpuGetAllKeysStatus`**: Returns the current status of all 24 voices (Off, On, Decay, etc.) by checking the `volumex` register and the internal `_spu_keystat` flag `[decomp/src/libspu/sr_gaks.c:3-49]()`.

## SPU RAM Heap Management

The SPU RAM (512KB) is managed as a heap using a block list. This allows the game to dynamically allocate space for ADPCM samples and reverb work areas.

### Data Structure: `_spu_memList`
The heap is tracked by an array of `SPU_MALLOC` structures, where the `addr` field uses bit-masking to track allocation state:
*   **Bit 30 (`0x40000000`)**: Indicates the end of the list.
*   **Bit 31 (`0x80000000`)**: Indicates a free block.

**Sources:** `[decomp/src/libspu/libspu_private.h:79-82]()`, `[decomp/src/libspu/s_m_f.c:7-11]()`

### Memory Mapping Diagram
This diagram illustrates how `libspu` memory management functions map to the internal `VoiceState` and `spu.ram`.

```mermaid
graph TD
    subgraph "libspu Public API"
        A["SpuMalloc(size)"]
        B["SpuFree(addr)"]
        C["SpuWrite(src, size)"]
    end

    subgraph "SPU Heap Management"
        D["_spu_memList"]
        E["_spu_gcSPU()"]
    end

    subgraph "Psyz_Spu Core"
        F["Psyz_SpuMemWrite()"]
        G["spu.ram [512KB]"]
        H["VoiceState"]
    end

    A --> D
    B --> E
    E --> D
    C --> F
    F --> G
    D -.->|Address Reference| G
    H -.->|cur_addr| G
```
**Sources:** `[decomp/src/libspu/s_m_f.c:3-16]()`, `[psyz/src/psyz/psyz_spu.c:111-128]()`, `[psyz/src/psyz/psyz_spu.c:196-205]()`

## SDL3 Audio Backend

The SDL3 backend implements the `Psyz_Audio` interface, acting as the consumer for the samples generated by the SPU emulation core.

### Initialization (`Psyz_AudioInit`)
1.  Calls `Psyz_SpuInit()` to prepare the emulation layer `[psyz/src/platform/sdl3_audio.c:40-40]()`.
2.  Opens an SDL Audio Stream with `SDL_AUDIO_S16` format at `PSYZ_SPU_SAMPLE_RATE` (44100Hz) `[psyz/src/platform/sdl3_audio.c:48-54]()`.
3.  Creates a global `mutex` to synchronize access between the game thread (writing registers) and the SDL audio thread (pulling samples) `[psyz/src/platform/sdl3_audio.c:61-61]()`.

### The Audio Callback
SDL3 pulls audio via `audio_callback`. This function is the primary driver for SPU emulation progress.

1.  Calculates the required `num_frames` based on the `additional_amount` requested by SDL `[psyz/src/platform/sdl3_audio.c:21-21]()`.
2.  Locks the audio `mutex` to ensure the SPU state is consistent `[psyz/src/platform/sdl3_audio.c:23-23]()`.
3.  Calls `Psyz_SpuPullSamples` to decode ADPCM, apply ADSR envelopes, and mix the 24 voices into the output buffer `[psyz/src/platform/sdl3_audio.c:28-28]()`.
4.  Pushes the mixed data back to the SDL stream using `SDL_PutAudioStreamData` `[psyz/src/platform/sdl3_audio.c:29-29]()`.

### Audio Thread Synchronization
```mermaid
sequenceDiagram
    participant GT as Game Thread
    participant AT as SDL Audio Thread
    participant SPU as Psyz_Spu Core

    GT->>SPU: Psyz_SpuWrite (Register Update)
    Note over GT, SPU: SPU registers updated (e.g., Key On)
    
    AT->>AT: audio_callback(additional_amount)
    AT->>GT: Psyz_AudioLock()
    AT->>SPU: Psyz_SpuPullSamples(buffer, batch)
    loop For every voice
        SPU->>SPU: Decode ADPCM Block
        SPU->>SPU: Apply ADSR Envelope
        SPU->>SPU: Mix to Buffer
    end
    AT->>GT: Psyz_AudioUnlock()
    AT->>AT: SDL_PutAudioStreamData
```
**Sources:** `[psyz/src/platform/sdl3_audio.c:14-33]()`, `[psyz/src/psyz/psyz_spu.c:207-216]()`

## SPU RAM and FIFO Operations

Low-level data transfers to SPU RAM are handled through a dedicated FIFO mechanism or direct memory writes.

| Function | Behavior | Source |
| :--- | :--- | :--- |
| `Psyz_SpuSetTransferAddr` | Sets the internal `transfer_addr` masked to `PSYZ_SPU_RAM_SIZE` | `[psyz/src/psyz/psyz_spu.c:164-166]()` |
| `Psyz_SpuFifoWrite` | Writes a 16-bit word to `transfer_addr` and advances the pointer by 2 | `[psyz/src/psyz/psyz_spu.c:170-178]()` |
| `Psyz_SpuMemWrite` | Performs a bulk `memcpy` to SPU RAM, handling circular wrapping | `[psyz/src/psyz/psyz_spu.c:196-205]()` |
| `Psyz_SpuIsTransferCompleted` | Returns the status of the SPU DMA transfer (stubbed to 1 in PSY-Z) | `[psyz/src/psyz/psyz_spu.c:180-183]()` |

### Implementation Detail: Wrapping
All memory operations (`Psyz_SpuMemRead`, `Psyz_SpuMemWrite`) calculate a `head` size representing the distance to the end of the 512KB buffer. If the requested `size` exceeds `head`, the operation is split into two `memcpy` calls to wrap around to address `0` `[psyz/src/psyz/psyz_spu.c:185-205]()`.

**Sources:**
- `psyz/src/psyz/psyz_spu.c`
- `psyz/src/platform/sdl3_audio.c`
- `decomp/src/libspu/libspu_private.h`
- `decomp/src/libspu/s_m_f.c`
- `decomp/src/libspu/s_ini.c`
- `decomp/src/libspu/sr_gaks.c`

---

# Page: CD-ROM Subsystem (libcd)

# CD-ROM Subsystem (libcd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/include/libds.h](decomp/include/libds.h)
- [decomp/src/libcd/bios.c](decomp/src/libcd/bios.c)
- [decomp/src/libcd/iso9660.c](decomp/src/libcd/iso9660.c)
- [decomp/src/libcd/libcd_private.h](decomp/src/libcd/libcd_private.h)
- [decomp/src/libcd/sys.c](decomp/src/libcd/sys.c)
- [decomp/src/libcd/toc.c](decomp/src/libcd/toc.c)
- [decomp/src/libcomb/comb.c](decomp/src/libcomb/comb.c)
- [decomp/src/libgte/ratan.c](decomp/src/libgte/ratan.c)
- [decomp/src/libsnd/sssv.c](decomp/src/libsnd/sssv.c)
- [decomp/src/libsnd/vs_srv.c](decomp/src/libsnd/vs_srv.c)
- [decomp/src/libsnd/vs_vtc.c](decomp/src/libsnd/vs_vtc.c)
- [decomp/src/libspu/s_itc.c](decomp/src/libspu/s_itc.c)
- [psyz/include/libcd.h](psyz/include/libcd.h)
- [psyz/include/romio.h](psyz/include/romio.h)
- [psyz/psx.mk](psyz/psx.mk)
- [psyz/src/psyz/libcd.c](psyz/src/psyz/libcd.c)
- [psyz/tests/test_libcd.cpp](psyz/tests/test_libcd.cpp)

</details>



The CD-ROM subsystem in PSY-Z provides a high-fidelity emulation of the PlayStation's CD-ROM controller and drive. It abstracts physical disc access through virtual CUE/BIN images, implements the standard `libcd` API, and handles complex audio pipelines for CD-DA and XA-ADPCM playback.

## Virtual CD-ROM Drive & CUE Parsing

PSY-Z emulates the CD-ROM drive by parsing CUE sheets and mapping them to a virtual disc structure. The core of this logic resides in `libcd.c`.

### CUE/BIN Data Model
The system uses a global `TrackEntry` table to represent the disc layout. Each entry stores the file path, track type (Audio, Mode 1, or Mode 2), and absolute sector positions.

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `TrackEntry` | Structure defining a single track's metadata and file mapping. | [psyz/src/psyz/libcd.c:27-34]() |
| `g_tracks` | Global array storing up to 99 track entries. | [psyz/src/psyz/libcd.c:50]() |
| `parse_cue_file` | Parses `.cue` files to populate `g_tracks`. Handles absolute and relative paths. | [psyz/src/psyz/libcd.c:195-310]() |
| `TrackType` | Enum for track formats: `TRACK_AUDIO`, `TRACK_MODE1_2352`, `TRACK_MODE2_2352`. | [psyz/src/psyz/libcd.c:19-24]() |

### Addressing (BCD and MSF)
PlayStation hardware uses Binary Coded Decimal (BCD) for Minute:Second:Frame (MSF) addressing. PSY-Z provides conversion utilities to bridge the gap between BCD-based API calls and integer-based sector offsets.

*   **`CdIntToPos`**: Converts an integer LBA (Logical Block Address) to a BCD `CdlLOC` structure, including the mandatory 150-sector (+2 seconds) pregap offset [decomp/src/libcd/sys.c:153-159]().
*   **`CdPosToInt`**: Decodes a BCD `CdlLOC` back into a raw sector integer [decomp/src/libcd/sys.c:161-169]().

**Sources:** [psyz/src/psyz/libcd.c:19-52](), [decomp/src/libcd/sys.c:153-169]()

---

## Command Processor (CD_cw)

The CD-ROM controller is driven by a command-result architecture. The internal function `CD_cw` acts as the primary dispatcher for these commands.

### Command Execution Flow
When a game calls `CdControl`, it eventually triggers `CD_cw` to interact with the virtual drive state.

```mermaid
graph TD
    subgraph "libcd API Space"
        A["CdControl(com, param, result)"] --> B["cd_cw (internal)"]
    end

    subgraph "libcd Implementation"
        B --> C{"CD_cw (dispatcher)"}
        C --> D["CdlSetloc"]
        C --> E["CdlPlay"]
        C --> F["CdlReadN"]
        C --> G["CdlSetfilter"]
    end

    subgraph "Virtual Drive State"
        D --> H["CD_pos (BCD)"]
        E --> I["CD_status = CdlStatPlay"]
        F --> J["CD_status = CdlStatRead"]
    end
```

### Key Controller Commands
*   **`CdlSetloc`**: Sets the target seek position [psyz/include/libcd.h:34]().
*   **`CdlSetfilter`**: Configures the ADPCM filter for XA streaming, selecting specific file/channel IDs [psyz/include/libcd.h:50](), [psyz/include/libcd.h:198-202]().
*   **`CdlGetTN`**: Returns the first and last track numbers from the virtual TOC [psyz/include/libcd.h:83]().
*   **`CdlGetTD`**: Obtains the TOC entry (start time) for a specific track [psyz/include/libcd.h:94]().

**Sources:** [psyz/src/psyz/libcd.c:54-71](), [decomp/src/libcd/sys.c:100-124](), [psyz/include/libcd.h:32-102]()

---

## Audio Pipeline & Resampling

The CD subsystem provides audio data to the SPU via two main paths: CD-DA (Redbook Audio) and XA-ADPCM.

### Resampling and Interpolation
The PlayStation CD-ROM drive operates at 37,800Hz for ADPCM, while the system output is 44,100Hz. PSY-Z performs resampling to ensure pitch accuracy.

*   **Hermite Interpolation**: Used to upsample audio from 37.8kHz to 44.1kHz.
*   **Performance Optimization**: The `enable_passthrough` flag is set in `CHNGATV` if the CD volume is at its default (127/128), bypassing complex mixing logic for performance on weak targets [psyz/src/psyz/libcd.c:99-118]().

### Volume Control (CdlATV)
Volume is controlled via a 4x4 matrix mapping CD Left/Right channels to SPU Left/Right channels, allowing for mono mixing or channel swapping.
*   **`CdContext`**: Stores the volume matrix (`cd_src_l_dst_l`, etc.) and ADPCM status [psyz/src/psyz/libcd.c:37-47]().
*   **`ADPMUTE`**: Handles muting the ADPCM stream [psyz/src/psyz/libcd.c:93-96]().

**Sources:** [psyz/src/psyz/libcd.c:37-47](), [psyz/src/psyz/libcd.c:93-126](), [psyz/include/libcd.h:185-190]()

---

## ISO9660 Filesystem Layer

PSY-Z includes a decompiled implementation of the PS1's low-level ISO9660 parser, allowing the emulator to browse the virtual CD's directory structure.

### Data Structures
*   **`IsoPVD`**: Primary Volume Descriptor, located at LBA 0x10, containing the Path Table location [decomp/src/libcd/iso9660.c:17-23]().
*   **`CdlFILE`**: Structure returned by `CdSearchFile`, containing the file's LBA, size, and name [psyz/include/libcd.h:219-223]().

### File Search Lifecycle
1.  **`CD_newmedia`**: Triggered when a new disc is detected (`CD_nopen` change). It reads the PVD and caches the Path Table [decomp/src/libcd/iso9660.c:128-186]().
2.  **`CdSearchFile`**: Traverses the directory hierarchy using a recursive-style loop (limited by `CdlMAXLEVEL`) to find a file by its absolute path (e.g., `\\DATA\\STAGE1.BIN`) [decomp/src/libcd/iso9660.c:40-122]().
3.  **`CD_cachefile`**: Loads directory extents into a local cache (`file_`) to speed up subsequent searches within the same folder [decomp/src/libcd/iso9660.c:205-256]().

**Sources:** [decomp/src/libcd/iso9660.c:9-32](), [decomp/src/libcd/iso9660.c:40-122](), [decomp/src/libcd/iso9660.c:128-186]()

---

## Thread Safety and Integration

Because CD audio is processed in the audio callback thread while commands are issued from the main game thread, synchronization is critical.

*   **`Psyz_AudioLock`**: Used to wrap modifications to the `CdContext` and audio buffers, preventing race conditions between the `CD_cw` processor and the SPU mixer.
*   **`SpuIsTransferCompleted`**: A shim that allows the CD-ROM subsystem to check if DMA transfers to SPU RAM have finished [decomp/src/libspu/s_itc.c:4-10]().
*   **`CD_nopen`**: A global counter incremented whenever the "virtual tray" is opened or the disc is changed, used to invalidate ISO9660 caches [decomp/src/libcd/iso9660.c:48-53]().

```mermaid
graph LR
    subgraph "Main Thread"
        GT["Game Logic"] --> CC["CdControl"]
        CC --> CW["CD_cw"]
        CW --> AL["Psyz_AudioLock"]
    end

    subgraph "Audio Thread"
        AC["Audio Callback"] --> MX["Mixer"]
        MX --> CX["CdContext (Volume/XA)"]
        CX -.-> AL
    end

    subgraph "Data Storage"
        CW --> TR["g_tracks"]
        TR --> BIN[".bin file access"]
    end
```

**Sources:** [psyz/src/psyz/libcd.c:88](), [decomp/src/libspu/s_itc.c:4-32](), [decomp/src/libcd/iso9660.c:48-53]()

---

# Page: Platform Backends

# Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/samples.yaml](.github/workflows/samples.yaml)
- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/libapi.h](psyz/include/libapi.h)
- [psyz/src/platform/plat_unix.c](psyz/src/platform/plat_unix.c)
- [psyz/src/platform/plat_win.c](psyz/src/platform/plat_win.c)
- [psyz/src/psyz/libcard.c](psyz/src/psyz/libcard.c)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/tests/test_libapi.cpp](psyz/tests/test_libapi.cpp)

</details>



The **Platform Backend** layer provides the foundation for the `Psyz_` subsystem interface, abstracting hardware-specific details such as file I/O, graphics rendering, audio output, and input polling. This architecture allows the core PSY-Z emulation logic to remain platform-agnostic while supporting diverse targets ranging from modern desktop operating systems to the PlayStation Portable.

### Backend Architecture Overview

The backends are integrated into the build system via `CMakeLists.txt`, which selects the appropriate source files based on the `CMAKE_SYSTEM_NAME` and the `PSYZ_RENDERER` configuration [psyz/CMakeLists.txt:152-189]().

#### System-to-Code Mapping

The following diagram illustrates how high-level platform concepts map to specific implementation files within the repository.

**Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Desktop["Desktop Platforms"]
        PSP_HW["PSP Hardware"]
        GL_Render["OpenGL Rendering"]
        GPU_Render["SDL3 GPU Rendering"]
    end

    subgraph "Code Entity Space"
        Unix_C["src/platform/plat_unix.c"]
        Win_C["src/platform/plat_win.c"]
        PSP_File["src/psp/psp_file.c"]
        GL_C["src/platform/sdl3_gl.c"]
        GPU_C["src/platform/sdl3_gpu.c"]
        Log_C["src/platform/sdl3_log.c"]
    end

    Desktop --> Unix_C
    Desktop --> Win_C
    Desktop --> Log_C
    PSP_HW --> PSP_File
    GL_Render --> GL_C
    GPU_Render --> GPU_C
```
**Sources:** [psyz/CMakeLists.txt:162-200]()

---

### Desktop Backends (SDL3 / Unix / Windows)

The desktop backends rely on **SDL3** for cross-platform windowing, input, and audio. However, low-level system operations like file system enumeration and path adjustment require OS-specific implementations.

*   **File I/O Abstraction**: Memory card emulation (`bu00:`, `bu10:`) is handled by translating PS1 paths into local directory structures via `Psyz_AdjustPath` [psyz/src/platform/plat_unix.c:114-115]().
*   **Directory Enumeration**:
    *   **Unix**: Uses `scandir` with `alphasort` to match the expected alphabetical order of PS1 directory listings [psyz/src/platform/plat_unix.c:85-88]().
    *   **Windows**: Uses `_findfirst`/`_findnext` and manually sorts entries via `qsort` [psyz/src/platform/plat_win.c:67-109]().
*   **Graphics Backends**: Supports two rendering paths: `sdl3_gpu` (modern abstraction) and `sdl3_gl` (OpenGL 3.3/GLES 3.0) [psyz/CMakeLists.txt:153-158]().

For details, see [Desktop Platform (SDL3 / Unix / Windows)](#7.1).

**Sources:** [psyz/src/platform/plat_unix.c:1-140](), [psyz/src/platform/plat_win.c:1-170](), [psyz/CMakeLists.txt:152-188]()

---

### PlayStation Portable (PSP) Backend

The PSP backend is a native implementation that bypasses SDL3 to interface directly with the Sony PSP SDK (PSPSDK). It is designed to take advantage of the PSP's hardware similarities to the PS1 while managing its unique constraints.

*   **Hardware Rendering**: Uses the PSP's Graphic Engine (GE) via `sceGu` to accelerate PS1 primitives.
*   **Audio**: Implements a software SPU mixer that outputs directly via `sceAudio` at 44100Hz [psyz/CMakeLists.txt:194-195]().
*   **Native I/O**: Interacts with the Sony I/O manager (`sceIo`) instead of standard C library wrappers to manage memory card and file access [psyz/CMakeLists.txt:192-193]().

For details, see [PlayStation Portable (PSP) Backend](#7.2).

**Sources:** [psyz/CMakeLists.txt:189-200](), [psyz/src/platform/psyz.c:25-25]()

---

### Subsystem Integration Flow

The following diagram shows how the `Psyz_` subsystem calls are routed to the selected backend.

**Subsystem Execution Flow**
```mermaid
sequenceDiagram
    participant App as Game/Sample
    participant Lib as libgpu / libapi
    participant Psyz as Psyz_ Subsystem
    participant Plat as Platform Backend

    App->>Lib: open("bu00:FILE")
    Lib->>Psyz: Psyz_AdjustPath()
    Psyz->>Plat: my_firstfile() (plat_unix.c / plat_win.c)
    Plat-->>App: File Descriptor / DIRENTRY
    
    App->>Lib: DrawOTag()
    Lib->>Psyz: Psyz_GpuExeque()
    Psyz->>Plat: Draw_FlushBuffer() (sdl3_gpu.c / psp_gpu.c)
```
**Sources:** [psyz/src/platform/plat_unix.c:112-126](), [psyz/src/platform/plat_win.c:143-157](), [psyz/src/psyz/libapi.c:27-27]()

### Summary Table: Platform Support

| Feature | Desktop (Unix/Win) | PSP Hardware |
| :--- | :--- | :--- |
| **Windowing/Input** | SDL3 | Native (`sceCtrl`) |
| **Graphics** | OpenGL / SDL3 GPU | Native (`sceGu`) |
| **Audio** | SDL3 Audio (Software SPU) | Native `sceAudio` (Software SPU) |
| **File System** | `dirent.h` / `io.h` | Native `sceIo` |
| **Logging** | `sdl3_log.c` | `psp_log.c` |

**Sources:** [psyz/CMakeLists.txt:162-200](), [psyz/src/platform/plat_unix.c:1-12](), [psyz/src/platform/plat_win.c:1-20]()

---

# Page: Desktop Platform (SDL3 / Unix / Windows)

# Desktop Platform (SDL3 / Unix / Windows)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/samples.yaml](.github/workflows/samples.yaml)
- [psyz/include/libapi.h](psyz/include/libapi.h)
- [psyz/include/psyz/log.h](psyz/include/psyz/log.h)
- [psyz/src/platform/plat_unix.c](psyz/src/platform/plat_unix.c)
- [psyz/src/platform/plat_win.c](psyz/src/platform/plat_win.c)
- [psyz/src/platform/sdl3_log.c](psyz/src/platform/sdl3_log.c)
- [psyz/src/psyz/libcard.c](psyz/src/psyz/libcard.c)
- [psyz/tests/test_libapi.cpp](psyz/tests/test_libapi.cpp)

</details>



The Desktop Platform implementation in PSY-Z provides a cross-platform abstraction layer for Unix-like systems and Windows, leveraging SDL3 for multimedia and system interactions. This backend bridges original PlayStation BIOS calls and filesystem operations to modern OS-level APIs.

## Filesystem and I/O Implementation

The desktop backends implement the PlayStation's filesystem logic, specifically handling the mapping of devices like `bu00:` (Memory Card Port 1) to local directories.

### Path Adjustment and Translation
The core of path handling is `Psyz_AdjustPath`, which translates PlayStation-style paths into local OS paths. This function handles the conversion of colons to directory separators and enforces PlayStation-specific filename constraints (such as truncating filenames to 19 characters for memory card compatibility) [psyz/tests/test_libapi.cpp:172-188](). Developers can override this behavior using `Psyz_AdjustPathCB` [psyz/tests/test_libapi.cpp:141-147]().

### Platform-Specific I/O Backends
The codebase maintains two primary files for desktop I/O: `plat_unix.c` and `plat_win.c`. These files implement the low-level shims for `psyz_open`, `my_firstfile`, and `my_nextfile`.

| Feature | Unix Implementation (`plat_unix.c`) | Windows Implementation (`plat_win.c`) |
| :--- | :--- | :--- |
| **Directory Enumeration** | Uses `scandir` with `alphasort` [psyz/src/platform/plat_unix.c:85-88]() | Uses `_findfirst`/`_findnext` [psyz/src/platform/plat_win.c:67-97]() |
| **Sorting** | Built-in via `alphasort` in `scandir` | Manual `qsort` with `strcmp` [psyz/src/platform/plat_win.c:108-109]() |
| **File Opening** | Standard `open()` with `O_RDONLY`, `O_CREAT`, etc. [psyz/src/platform/plat_unix.c:185-232]() | Windows-specific `_sopen_s` with `_SH_DENYNO` [psyz/src/platform/plat_win.c:237-238]() |
| **File Attributes** | `struct stat` [psyz/src/platform/plat_unix.c:23-26]() | `struct _stat` [psyz/src/platform/plat_win.c:128-130]() |

### Directory Search Lifecycle
To emulate the sequential `firstfile`/`nextfile` API of the PS1, the backends use a singleton state to track current directory enumeration.

**Directory Search Data Flow**
```mermaid
graph TD
    subgraph "libapi Space"
        A["firstfile()"] --> B["my_firstfile()"]
        C["nextfile()"] --> D["my_nextfile()"]
    end

    subgraph "Platform Backend (Unix/Win)"
        B --> E["open_filesearch_handle()"]
        E --> F["populate_entry()"]
        D --> G["read_filesearch_handle()"]
        G --> F
    end

    subgraph "State Management"
        H["singleton_dir (DIRENTRY_RESERVED)"]
    end

    E -- "Stores entries in" --> H
    G -- "Retrieves index from" --> H
```
*Sources: [psyz/src/platform/plat_unix.c:42-139](), [psyz/src/platform/plat_win.c:22-170]()*

## Logging Subsystem

Logging on desktop is routed through SDL3's logging facility. This ensures that logs are captured consistently across Windows, Linux, and potentially Android.

*   **Log Levels**: Defined in `LOG_LEVEL` as `LOG_LEVEL_D` (Debug), `LOG_LEVEL_I` (Info), `LOG_LEVEL_W` (Warn), and `LOG_LEVEL_E` (Error) [psyz/include/psyz/log.h:4-9]().
*   **Initialization**: The first call to `psyz_log` configures the `SDL_LOG_CATEGORY_APPLICATION` to `SDL_LOG_PRIORITY_DEBUG` to prevent SDL from filtering messages before the internal `psyz_logLevel` check [psyz/src/platform/sdl3_log.c:31-36]().
*   **Formatting**: Logs are formatted as `[Level][File:Line][Function] Message` [psyz/src/platform/sdl3_log.c:37-39]().

*Sources: [psyz/include/psyz/log.h:1-65](), [psyz/src/platform/sdl3_log.c:11-42]()*

## Memory Card Emulation (`libcard`)

The `_bu_init` function ensures the local environment is ready for memory card operations by creating `bu00` and `bu10` directories in the execution path [psyz/src/psyz/libcard.c:19-29](). 

### Integrity and Checksums
While the desktop platform uses standard files for storage, the `libcard.c` implementation includes logic for PlayStation-style sector writes, including XOR checksumming [psyz/src/psyz/libcard.c:101-105](). The `_card_sector_write` function implements a retry loop (up to 8 attempts) if a write/read verification fails [psyz/src/psyz/libcard.c:106-136]().

*Sources: [psyz/src/psyz/libcard.c:1-148]()*

## Platform Architecture Diagram

The following diagram bridges the high-level system calls to the specific code entities in the desktop backends.

**System to Code Mapping**
```mermaid
graph LR
    subgraph "System Interface"
        FS["Filesystem I/O"]
        LOG["Logging"]
        MEM["Memory Card"]
    end

    subgraph "Code Entities (Desktop)"
        direction TB
        ADJ["Psyz_AdjustPath()"]
        OPEN["psyz_open()"]
        S_LOG["psyz_log()"]
        BU_INIT["_bu_init()"]
        DIR_U["scandir (Unix)"]
        DIR_W["_findfirst (Win)"]
    end

    FS --> ADJ
    ADJ --> OPEN
    OPEN --> DIR_U
    OPEN --> DIR_W
    LOG --> S_LOG
    MEM --> BU_INIT
```
*Sources: [psyz/src/platform/plat_unix.c:185](), [psyz/src/platform/plat_win.c:185](), [psyz/src/platform/sdl3_log.c:11](), [psyz/src/psyz/libcard.c:19]()*

## External Dependencies

The desktop platform requires several key external components:
1.  **SDL3**: Used for logging (`SDL_LogMessage`), window management, and input.
2.  **GLAD**: The OpenGL loader (defined in `glad.c`) is used to resolve OpenGL function pointers when the `sdl3_gl` renderer is active.
3.  **Kernel/Romio**: Integration with PS1 kernel headers (e.g., `kernel.h`, `romio.h`) to maintain API compatibility with decompiled code [psyz/src/platform/plat_unix.c:10-11]().

*Sources: [psyz/src/platform/plat_unix.c:1-11](), [psyz/src/platform/sdl3_log.c:3]()*

---

# Page: PlayStation Portable (PSP) Backend

# PlayStation Portable (PSP) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/src/psp/README.md](psyz/src/psp/README.md)
- [psyz/src/psp/psp.cmake](psyz/src/psp/psp.cmake)
- [psyz/src/psp/psp_audio.c](psyz/src/psp/psp_audio.c)
- [psyz/src/psp/psp_file.c](psyz/src/psp/psp_file.c)
- [psyz/src/psp/psp_gpu.c](psyz/src/psp/psp_gpu.c)
- [psyz/src/psp/psp_input.c](psyz/src/psp/psp_input.c)
- [psyz/src/psp/psp_log.c](psyz/src/psp/psp_log.c)
- [psyz/src/psp/psp_misc.c](psyz/src/psp/psp_misc.c)
- [psyz/src/psp/psp_startup.c](psyz/src/psp/psp_startup.c)

</details>



This page details the PlayStation Portable (PSP) backend for PSY-Z, covering its implementation specifics, how it integrates with the PSP's native APIs, and considerations for development and testing on the platform. The PSP backend aims to provide a hardware-accelerated rendering path using `sceGu`, software SPU emulation, and native PSP input and file I/O.

## Toolchain and Build System

The PSP backend leverages the `pspdev SDK` for building. A CMake toolchain file, `psp.cmake`, acts as a shim to integrate the `pspdev` environment into the PSY-Z build system.

To configure a PSY-Z project for PSP, the `CMAKE_TOOLCHAIN_FILE` must point to `psyz/src/psp/psp.cmake` [psyz/src/psp/psp.cmake:3-3](). The build process expects the `PSPDEV` environment variable to be set, or it defaults to common installation paths like `~/pspdev` or `/usr/local/pspdev` [psyz/src/psp/psp.cmake:4-9]().

The `psyz_psp_title` CMake function is provided to simplify setting up PSP-specific project properties. It automatically includes `psp_startup.c` [psyz/src/psp/psp.cmake:18-22]() and uses `create_pbp_file` to generate the `EBOOT.PBP` executable, which is the standard PSP game format.

```cmake
# Example usage in a CMakeLists.txt
psyz_title(my_game "My PSY-Z Game")
```

This will set the game's title as it appears in the PSP's XMB (VSH) and ensure the necessary PSP startup code is linked.

Sources:
* [psyz/src/psp/README.md:1-31]()
* [psyz/src/psp/psp.cmake:1-23]()

## PSP Startup and Exit Callback

The `psp_startup.c` file handles essential PSP-specific initialization:
*   **Module Information**: It defines the PSP module information using `PSP_MODULE_INFO("PSYZ", 0, 1, 0);` [psyz/src/psp/psp_startup.c:3]().
*   **Thread Attributes**: Sets main thread attributes, including `PSP_THREAD_ATTR_USER` and `PSP_THREAD_ATTR_VFPU` [psyz/src/psp/psp_startup.c:4]().
*   **Heap Size**: Allocates 1MB of heap for kernel-related tasks like threads and callbacks using `PSP_HEAP_SIZE_KB(-1024);` [psyz/src/psp/psp_startup.c:5]().
*   **HOME Exit Callback**: It registers an `ExitCallback` function [psyz/src/psp/psp_startup.c:16-19]() that sets a `quit_requested` flag [psyz/src/psp/psp_startup.c:16]() and calls `sceKernelExitGame()` [psyz/src/psp/psp_startup.c:17]() when the user presses the HOME button. This callback is set up in a separate thread (`CallbackThread`) [psyz/src/psp/psp_startup.c:21-30]() to ensure proper handling. The `Psyz_QuitRequested()` function [psyz/src/psp/psp_startup.c:10]() allows the application to check if an exit has been requested.

```mermaid
graph TD
    A[PSP System] --> B{User presses HOME button};
    B --> C[ExitCallback triggered];
    C --> D{Set quit_requested = 1};
    C --> E[sceKernelExitGame()];
    F[Application Main Loop] --> G{Psyz_QuitRequested()};
    G -- true --> H[Application exits];
    G -- false --> F;
```
**Diagram: PSP Exit Callback Flow**

Sources:
* [psyz/src/psp/README.md:54]()
* [psyz/src/psp/psp_startup.c:1-39]()

## Graphics Subsystem (`psp_gpu.c`)

The `psp_gpu.c` backend utilizes the PSP's Graphics Engine (GE) via the `sceGu` library for hardware-accelerated rendering. It emphasizes parallelizing CPU and GPU work to maximize performance [psyz/src/psp/psp_gpu.c:5-8]().

### VRAM Management and `StoreImage`/`MoveImage` Caveats

The PSP backend emulates the PS1's VRAM (1024x512) within the PSP's EDRAM. The EDRAM layout is carefully managed:
*   Double-buffered 512x272 16-bit framebuffers.
*   1MB for the actual PS1 VRAM.
*   An off-screen surface for aspect-corrected presentation [psyz/src/psp/psp_gpu.c:46-52]().

On PS1 and PC, `StoreImage` and `MoveImage` operations download VRAM content to get feedback on what has been drawn to the front buffer. In the PSP backend, these functions call `VramReadbackRect` [psyz/src/psp/README.md:106]() to synchronize the GE and copy the framebuffer rows covering the requested rectangle back into the shadow VRAM. This is necessary because primitives rasterize directly into the framebuffer, which the shadowed VRAM doesn't automatically see [psyz/src/psp/README.md:104-106]().

This readback process can be expensive as it stalls the GE. A `MoveImage` of a 64x64 on-screen rectangle can cost about 2.2ms on real hardware, significantly impacting performance [psyz/src/psp/README.md:108-109](). To mitigate this, a bounding box (`fb_drawn_*`) [psyz/src/psp/README.md:110]() tracks what has been drawn in the current frame. Transfers that do not intersect this bounding box can skip the GE stall, making off-screen VRAM shuffling cheaper [psyz/src/psp/README.md:110-111]().

### `VramReadbackRect` and `fb_drawn` Bounding Box

The `VramReadbackRect` function is crucial for `StoreImage` and `MoveImage` to retrieve rendered pixels from the framebuffer. It ensures that the GE is synchronized before copying data. The `fb_drawn` bounding box (`fb_drawn_x`, `fb_drawn_y`, `fb_drawn_w`, `fb_drawn_h`) [psyz/src/psp/psp_gpu.c:1070-1073]() is updated whenever drawing occurs [psyz/src/psp/psp_gpu.c:1074-1080]() and is used to optimize readback operations. If a requested readback rectangle does not overlap with `fb_drawn`, the expensive GE synchronization can be skipped.

```mermaid
graph TD
    A[GPU Command: StoreImage/MoveImage] --> B{Is fb_drawn bounding box valid?};
    B -- Yes --> C{Does requested rect intersect fb_drawn?};
    C -- Yes --> D[Call sceGuFinish/sceGuSync];
    C -- Yes --> E[Copy framebuffer data to shadow VRAM];
    C -- No --> F[Skip GE sync, copy from shadow VRAM];
    B -- No --> F;
    D --> E;
```
**Diagram: VRAM Readback Optimization**

Sources:
* [psyz/src/psp/README.md:103-112]()
* [psyz/src/psp/psp_gpu.c:1-112]()
* [psyz/src/psp/psp_gpu.c:1070-1080]()

## Audio Subsystem (`psp_audio.c`)

The PSP audio backend (`psp_audio.c`) implements a software SPU emulator, mirroring the PC backend's approach. It synthesizes audio samples using `Psyz_SpuPullSamples` [psyz/src/psp/psp_audio.c:29]() and sends them directly to the PSP's native `sceAudio` API as 44100Hz, 2-channel PCM samples [psyz/src/psp/README.md:113-114]().

The audio processing runs in a dedicated `AudioThread` [psyz/src/psp/psp_audio.c:18-36](). This thread double-buffers audio blocks, allowing the SPU to mix one block while the other is playing [psyz/src/psp/psp_audio.c:20-21](). `sceAudioChReserve` [psyz/src/psp/psp_audio.c:44-45]() is used to reserve an audio channel. A semaphore (`sema`) [psyz/src/psp/psp_audio.c:12]() is used for thread-safe access to audio data via `Psyz_AudioLock` [psyz/src/psp/psp_audio.c:91-103]() and `Psyz_AudioUnlock` [psyz/src/psp/psp_audio.c:105-116]().

The current implementation does not utilize `sceSas` for hardware audio mixing, which could offload computation to the PSP's Media Engine [psyz/src/psp/README.md:116]().

Sources:
* [psyz/src/psp/README.md:57]()
* [psyz/src/psp/README.md:113-116]()
* [psyz/src/psp/psp_audio.c:1-120]()

## Input Subsystem (`psp_input.c`)

The `psp_input.c` backend maps PSP controls to a PS1 pad on port 0. Port 1 always reports as disconnected [psyz/src/psp/psp_input.c:2-3]().

*   **Initialization**: `MyPadInit` [psyz/src/psp/psp_input.c:10-13]() sets the sampling cycle and mode for `sceCtrl`.
*   **Polling**: `Psyz_PadsPoll` [psyz/src/psp/psp_input.c:57-104]() reads the current state of PSP buttons and analog stick using `sceCtrlPeekBufferPositive` [psyz/src/psp/psp_input.c:64]().
*   **Mapping**: The `ReadButtons` function [psyz/src/psp/psp_input.c:16-55]() translates PSP button flags (e.g., `PSP_CTRL_TRIANGLE`, `PSP_CTRL_CROSS`) to PS1 pad button flags (e.g., `PADRup`, `PADRdown`).
*   **Analog Stick**: The PSP's single analog stick drives the PS1's left stick when an analog controller kind is selected [psyz/src/psp/psp_input.c:79-84](). The right stick remains centered.
*   **Controller Kind**: `Psyz_PadsSetKind` [psyz/src/psp/psp_input.c:71]() is used to query the desired controller kind (e.g., `PSYZ_CTRL_ANALOG_PAD`, `PSYZ_CTRL_DIGITAL_PAD`).

Sources:
* [psyz/src/psp/README.md:56]()
* [psyz/src/psp/psp_input.c:1-104]()

## File I/O (`psp_file.c`)

The `psp_file.c` backend uses the native Sony I/O manager (`sceIo*`) for file operations, avoiding the newlib shim. The EBOOT folder is used as the working directory [psyz/src/psp/README.md:119]().

*   **Directory Enumeration**: The `my_firstfile` [psyz/src/psp/psp_file.c:124-133]() and `my_nextfile` [psyz/src/psp/psp_file.c:135-145]() functions implement directory listing. `open_dir` [psyz/src/psp/psp_file.c:44-109]() reads all regular files in a given path, sorts them by name, and stores them in a `DirState` structure [psyz/src/psp/psp_file.c:18-23]().
*   **Path Adjustment**: `Psyz_AdjustPath` [psyz/src/psp/psp_file.c:126]() is used to translate paths, especially for `ms0:/` layouts [psyz/src/psp/README.md:119]().
*   **File Operations**: `psyz_open` [psyz/src/psp/psp_file.c:189-249]() maps PSY-Z file flags to `PSP_O_*` flags. `my_format` [psyz/src/psp/psp_file.c:147-180]() and `my_erase` [psyz/src/psp/psp_file.c:182-187]() provide directory formatting and file deletion functionality.
*   **PSPLINK Considerations**: When debugging with PSPLINK, `sceIoOpen` is patched to work with `host0:/` paths, but `fopen` does not work [psyz/src/psp/README.md:126-128](). Additionally, `sceIoChdir` should not be called in `__attribute__((constructor))` functions due to PSPLINK limitations [psyz/src/psp/README.md:130-132]().

Sources:
* [psyz/src/psp/README.md:58]()
* [psyz/src/psp/README.md:118-132]()
* [psyz/src/psp/psp_file.c:1-249]()

## Aspect Ratio Modes

The PSP backend supports two primary aspect ratio modes, controlled by `PSYZ_ASPECT_DISPLAY` and `PSYZ_ASPECT_SQUARE` [psyz/src/psp/README.md:90-91](). The PSP has a fixed resolution of 480x272.

*   **`PSYZ_ASPECT_DISPLAY` (Default)**:
    *   Scales any PS1 resolution (e.g., 256x240, 320x240, 384x240) to 320x240 using linear interpolation [psyz/src/psp/README.md:93-94]().
    *   This mode aims to preserve the original aspect ratio while filling the screen.
    *   `Psyz_VideoGetDisplaySize()` returns 362x272, which should be respected to fill the entire screen with correct aspect ratio [psyz/src/psp/README.md:95-96]().
    *   Rendering occurs to a temporary EDRAM location, then blitted to the display [psyz/src/psp/psp_gpu.c:10-11]().

*   **`PSYZ_ASPECT_SQUARE`**:
    *   Presents pixels 1:1 to the screen, centered, without aspect ratio correction for resolutions other than 320x240 [psyz/src/psp/README.md:98-99]().
    *   Offers pixel-perfect output and is generally more performant as it renders directly to the display buffer [psyz/src/psp/psp_gpu.c:12-14]().
    *   `Psyz_VideoGetDisplaySize()` returns the full 480x272 screen space [psyz/src/psp/README.md:98]().

Games can use `Psyz_VideoSetDrawArea(rect)` to specify the output coordinates and size, with black bars automatically added for centering [psyz/src/psp/README.md:100-101]().

Sources:
* [psyz/src/psp/README.md:90-101]()
* [psyz/src/psp/psp_gpu.c:9-14]()

## PPSSPP vs. Real Hardware Testing Differences

Testing on both PPSSPP (emulator) and real PSP hardware is crucial due to differences in their behavior:

*   **Leniency**: PPSSPP is generally more lenient than the real PSP GE. This includes aspects like texture alignment, blend fixups, and the dither matrix [psyz/src/psp/README.md:75-77]().
*   **Accuracy**: Because of these leniencies, testing on real hardware is strictly required before any code submission to ensure correct rendering and behavior [psyz/src/psp/README.md:77-78]().

The build system provides `make test-psp-emu` for emulator testing (which creates an ELF executable) and `make test-psp-hw` for real hardware testing (which creates a PRX module for PSPLINK) [psyz/src/psp/README.md:66-71]().

Sources:
* [psyz/src/psp/README.md:66-78]()

## Miscellaneous PSP Backend Files

*   **`psp_log.c`**: Implements basic logging functionality for the PSP, directing output to `stderr`. This is useful when debugging with `psplink` or `PPSSPP` [psyz/src/psp/README.md:59]().
*   **`psp_misc.c`**: Contains no-op stubs for PC-specific functions that are not applicable or implemented on the PSP, such as `Psyz_SetTitle`, `Psyz_SetWindowScale`, and internal resolution scaling functions (`Psyz_VideoSetInternalResolution`, `Psyz_VideoGetInternalResolution`) [psyz/src/psp/README.md:60](). The PSP backend currently only supports an internal resolution multiplier of 1 [psyz/src/psp/psp_misc.c:9-11]().

Sources:
* [psyz/src/psp/README.md:59-60]()
* [psyz/src/psp/psp_log.c:1-22]()
* [psyz/src/psp/psp_misc.c:1-13]()

---

# Page: PSY-Q Decompilation (decomp/)

# PSY-Q Decompilation (decomp/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/decomp.yaml](.github/workflows/decomp.yaml)
- [bin/psyqlib.sh](bin/psyqlib.sh)
- [decomp/.gitignore](decomp/.gitignore)
- [decomp/LICENSE](decomp/LICENSE)
- [decomp/Makefile](decomp/Makefile)
- [decomp/README.md](decomp/README.md)
- [decomp/diff_settings.py](decomp/diff_settings.py)
- [decomp/psyq-gen.sh](decomp/psyq-gen.sh)
- [decomp/psyq.ld](decomp/psyq.ld)
- [decomp/psyq400.bin.sha256](decomp/psyq400.bin.sha256)
- [decomp/rm-o-dups-350.sh](decomp/rm-o-dups-350.sh)
- [decomp/rm-o-dups-400.sh](decomp/rm-o-dups-400.sh)
- [decomp/rm-o-dups-470.sh](decomp/rm-o-dups-470.sh)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libapi/counter.c](decomp/src/libapi/counter.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [requirements.txt](requirements.txt)

</details>



The `decomp/` directory contains a bit-perfect decompilation project for the Sony PSY-Q SDK, specifically targeting version 4.0. The primary goal is to provide a reference implementation that exactly matches the original MIPS binaries, allowing PSY-Z to link against original SDK logic where emulation is not required or to verify the behavior of the PSY-Z hardware shims.

### Purpose and Philosophy
Unlike projects that target original unconverted `.OBJ` files, this project converts original PSY-Q library objects to GNU-compatible objects to generate an ELF binary. This enables the use of modern tooling like `splat` and `gcc-2.7.2-psx` to match functions individually [decomp/README.md:1-25](). The project focuses on PSY-Q 4.0 because it utilizes GCC 2.7.2, which offers better symbol embedding and flexibility for matching compared to older versions [decomp/README.md:27-33]().

### Toolchain and Build Process
The build system orchestrates the extraction of original `.LIB` files, conversion to ELF objects, and final linking to verify a SHA256 match against a "golden" binary.

**Key Toolchain Components:**
*   **`psyq-gen.sh`**: A shell script that invokes `mipsel-linux-gnu-gcc` to link extracted objects into `psyq400_org.elf` while maintaining a specific link order [decomp/psyq-gen.sh:1-11]().
*   **`splat`**: Used to split the original binary into individual assembly and C files based on memory maps [decomp/Makefile:92-94]().
*   **`maspsx`**: A script that processes assembly output to ensure compatibility with original ASPSX behavior, specifically handling `div` expansion [decomp/Makefile:7]().
*   **`psyq-obj-parser`**: A utility used to convert proprietary PSY-Q `.OBJ` files into standard ELF `.o` files [decomp/Makefile:105-108]().

#### Decompilation Build Flow
Title: PSY-Q Decompilation Pipeline
```mermaid
graph TD
    subgraph "Input Space"
        LIB["PSY-Q .LIB Files"]
        SYM["symbols.400.txt"]
        YAML["splat400.yaml"]
    end

    subgraph "Processing Space"
        DUMP["psyqdump"]
        PARSER["psyq-obj-parser"]
        SPLAT["splat split"]
        CC["cc1-psx-272"]
    end

    subgraph "Code Entity Space"
        SRC["decomp/src/*.c"]
        ASM["decomp/asm/*.s"]
        OBJ["build/src/*.o"]
    end

    LIB --> DUMP
    DUMP --> PARSER
    PARSER --> OBJ
    YAML --> SPLAT
    SPLAT --> ASM
    SRC --> CC
    CC --> OBJ
    OBJ --> LINK["psyq-gen.sh / ld"]
    SYM --> LINK
    LINK --> ELF["psyq400.elf"]
    ELF --> MATCH["sha256sum Check"]
```
Sources: [decomp/Makefile:70-108](), [decomp/psyq-gen.sh:1-11](), [decomp/splat400.yaml:1-27]().

### Memory Maps and Symbols
The project relies on `splat400.yaml` and `splat470.yaml` to define the VRAM layout and subsegment boundaries for the libraries. The base VRAM for the PSY-Q 4.0 library is `0x80000100` [decomp/splat400.yaml:33]().

**Symbol Tables:**
The `symbols.400.txt` file maps addresses to specific SDK function names. This allows the decompiled code to correctly reference internal SDK calls and global variables.
*   **BIOS Entry Points**: `DeliverEvent` (0x80000100), `OpenEvent` (0x80000110), etc. [decomp/symbols.400.txt:1-7]().
*   **Standard C**: `malloc` (0x80001F78), `printf` (0x80002120) [decomp/symbols.400.txt:136-145]().
*   **Hardware APIs**: `CdControl` (0x80008B54), `GPU_cw` (0x80000540) [decomp/symbols.400.txt:269, 66]().

### Library Subsystems
The decompiled code is organized by the original library names within `decomp/src/`.

| Library | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| **libapi** | BIOS syscalls, events, and counters | `counter.c`, `pad.c` |
| **libgpu** | 2D/3D primitive rendering | `sys.c`, `prim.c` |
| **libgte** | Geometry math and coprocessor logic | `sincos.c`, `geo_00.c` |
| **libspu** | Low-level SPU register management | `spu.c`, `s_ini.c` |
| **libcd** | CD-ROM command processing and ISO9660 | `bios.c`, `iso9660.c` |

#### System Integration Diagram
Title: PSY-Q Library Interactions
```mermaid
graph LR
    subgraph "libapi"
        CNT["counter.c"]
        PAD["pad.c"]
    end

    subgraph "libspu"
        SINI["s_ini.c"]
        SPRIV["libspu_private.h"]
    end

    subgraph "libgpu"
        PRIM["prim.c"]
        SYS["sys.c"]
    end

    CNT -- "SetRCnt" --> HW["PS1 Hardware / PSY-Z Emulation"]
    SINI -- "SPUW macro" --> SPRIV
    SPRIV -- "Psyz_SpuWrite" --> HW
    PRIM -- "DrawPrim" --> SYS
    SYS -- "GPU_cw" --> HW
```
Sources: [decomp/src/libapi/counter.c:17-44](), [decomp/src/libspu/libspu_private.h:154-161](), [decomp/symbols.400.txt:66]().

### Child Pages
For detailed technical breakdowns of specific library implementations, refer to the following pages:

*   **[Decompiled Graphics Libraries (libgpu / libgs / libgte)](#8.1)**: Details on primitive sorting, TMD processing, and GTE fixed-point math.
*   **[Decompiled Audio Libraries (libspu / libsnd)](#8.2)**: Deep dive into SPU register mapping (`SPU_RXX`), ADSR envelopes, and sequencer logic.
*   **[Decompiled System Libraries (libapi / libcd / libcard / libetc)](#8.3)**: Coverage of BIOS event management, ISO9660 filesystem, and Memory Card protocols.

Sources: [decomp/splat400.yaml:1-215](), [decomp/symbols.400.txt:1-273](), [decomp/Makefile:1-35](), [decomp/README.md:1-40]().

---

# Page: Decompiled Graphics Libraries (libgpu / libgs / libgte)

# Decompiled Graphics Libraries (libgpu / libgs / libgte)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/permuter_settings.toml](decomp/permuter_settings.toml)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libgpu/font.c](decomp/src/libgpu/font.c)
- [decomp/src/libgpu/tmd.c](decomp/src/libgpu/tmd.c)
- [decomp/src/libgte/geo_00.c](decomp/src/libgte/geo_00.c)
- [decomp/src/libgte/geo_01.c](decomp/src/libgte/geo_01.c)
- [decomp/src/libgte/sincos.c](decomp/src/libgte/sincos.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [samples/gpu_transp/make-img.sh](samples/gpu_transp/make-img.sh)

</details>



This page details the decompiled graphics libraries found under `decomp/src/libgpu`, `decomp/src/libgs`, and `decomp/src/libgte`. These directories contain C source files that are exact matches to the original PSY-Q 4.0 binaries, as indicated by the `splat400.yaml` configuration [decomp/splat400.yaml](). The decompiled code provides the foundational graphics functionality for PSY-Z, enabling accurate emulation and re-implementation of PlayStation 1 graphics.

## libgpu: GPU Command Layer

The `libgpu` directory contains decompiled source files related to the GPU command layer. This library provides low-level access to the PlayStation 1 Graphics Processing Unit (GPU), handling primitive drawing, VRAM management, and display environment setup. Key files include `sys.c`, `tmd.c`, `font.c`, and `prim.c`.

### TMD (Texture Mapping Data) Handling

The `tmd.c` file [decomp/src/libgpu/tmd.c]() is responsible for parsing and interpreting TMD (Texture Mapping Data) files, which define 3D models including vertices, normals, and primitives.

The `TMD` structure [decomp/src/libgpu/tmd.c:25-26]() defines the overall TMD file format, containing an ID, flags, number of objects (`nobj`), and an array of `TmdObj` structures. Each `TmdObj` [decomp/src/libgpu/tmd.c:11-19]() specifies offsets and counts for vertices, normals, and primitives within the TMD data.

- `OpenTMD(u_long* tmd, int obj_no)` [decomp/src/libgpu/tmd.c:53-57]() initializes the TMD parsing process for a specific object. It calls `get_tmd_addr` to extract pointers to the vertex, normal, and primitive data.
- `get_tmd_addr(TMD* tmd, int objid, u_long** t_prim, u_long** v_ofs, u_long** n_ofs)` [decomp/src/libgpu/tmd.c:94-117]() calculates the memory addresses for the vertex, normal, and primitive data based on the `TmdObj` structure and the base address of the TMD. It returns the number of primitives (`nprim`) for the specified object.

#### TMD Data Flow
```mermaid
graph TD
    A[TMD File Data] --> B{OpenTMD(tmd_ptr, obj_id)};
    B --> C{get_tmd_addr};
    C -- "TMD* tmd" --> D[TMD Structure];
    D -- "obj[objid].vert" --> E[Vertex Data Offset];
    D -- "obj[objid].norm" --> F[Normal Data Offset];
    D -- "obj[objid].prim" --> G[Primitive Data Offset];
    E --> H["*v_ofs = (u_long*)((unsigned char*)obj + obj[objid].vert)"];
    F --> I["*n_ofs = (u_long*)((unsigned char*)obj + obj[objid].norm)"];
    G --> J["*t_prim = (u_long*)((unsigned char*)obj + obj[objid].prim)"];
    H --> K[Vertex Pointer];
    I --> L[Normal Pointer];
    J --> M[Primitive Pointer];
    C -- "obj[objid].nprim" --> N[Number of Primitives];
    K & L & M & N --> O[Further Processing (e.g., ReadTMD, unpack_packet)];
```
Sources:
- [decomp/src/libgpu/tmd.c:11-26]()
- [decomp/src/libgpu/tmd.c:53-57]()
- [decomp/src/libgpu/tmd.c:94-117]()

### TIM (Texture Image) Handling

The `tmd.c` file also includes functions for handling TIM (Texture Image) files.
- `OpenTIM(u_long* addr)` [decomp/src/libgpu/tmd.c:39-41]() sets the base address for the TIM data.
- `ReadTIM(TIM_IMAGE* timimg)` [decomp/src/libgpu/tmd.c:44-50]() reads the TIM image data into a `TIM_IMAGE` structure. It calls `get_tim_addr` to parse the TIM header and extract image properties.
- `get_tim_addr(unsigned int* timaddr, TIM_IMAGE* img)` [decomp/src/libgpu/tmd.c:62-91]() parses the TIM header, determining if a CLUT (Color Look-Up Table) is present and extracting its dimensions and address, along with the image's dimensions and address.

### Font Rendering

The `font.c` file [decomp/src/libgpu/font.c]() contains the decompiled code for rendering text using a built-in font. It defines a `Font` structure [decomp/src/libgpu/font.c:7-14]() which holds information about the font's tile, drawing mode, buffer, and sprite data. The `font_data` array [decomp/src/libgpu/font.c:19-302]() contains the bitmap data for the font characters.

Sources:
- [decomp/src/libgpu/font.c:7-14]()
- [decomp/src/libgpu/font.c:19-302]()
- [decomp/src/libgpu/tmd.c:39-50]()
- [decomp/src/libgpu/tmd.c:62-91]()

## libgs: High-Level 3D Scene Management

The `libgs` directory contains approximately 200 decompiled files related to high-level 3D scene management. This library builds upon `libgpu` and `libgte` to provide functions for managing 3D objects, cameras, lighting, and rendering scenes. It handles tasks such as ordering table management, coordinate transformations, and primitive buffering.

While specific file details are not provided in the prompt, the presence of 200 files suggests a comprehensive set of functionalities for:
- **Object Management**: Loading, transforming, and rendering 3D models.
- **Camera Control**: Setting up view and projection matrices.
- **Lighting**: Implementing ambient, parallel, and point light sources.
- **Scene Graph**: Organizing 3D objects hierarchically.
- **Rendering Pipeline**: Managing the flow from 3D data to 2D screen output, often involving ordering tables (`GsOT`, `PACKET` area).

Sources:
- `decomp/splat400.yaml` (implied by the large number of files listed under `libgs/` in the full `splat400.yaml` content)

## libgte: Geometry Transformation Engine Math

The `libgte` directory contains approximately 380 decompiled files dedicated to the Geometry Transformation Engine (GTE) math functions. The GTE is a specialized coprocessor on the PlayStation 1 for performing fast 3D calculations, primarily fixed-point vector and matrix operations.

Key functionalities include:
- **Trigonometric Functions**: `sincos.c` and `geo_00.c` provide sine and cosine calculations.
- **Vector and Matrix Operations**: Functions for rotation, translation, scaling, and perspective projection.
- **Fixed-Point Arithmetic**: Handling the specific fixed-point formats used by the GTE.

### Sine and Cosine Functions

The `sincos.c` file [decomp/src/libgte/sincos.c]() defines the `rsin_tbl` array, which is a lookup table for sine values. This table is used by the `rsin` and `rcos` functions for efficient trigonometric calculations.

The `geo_00.c` file [decomp/src/libgte/geo_00.c]() implements the `rsin(int a)` function, which calculates the sine of an angle `a` using the `rsin_tbl`. It handles negative angles and maps the input angle to the appropriate quadrant of the lookup table.
- `sin_1(int a)` [decomp/src/libgte/geo_00.c:14-26]() is an internal helper function that performs the actual lookup and sign adjustment based on the angle's quadrant.

The `geo_01.c` file [decomp/src/libgte/geo_01.c]() implements the `rcos(int a)` function, which calculates the cosine of an angle `a` by leveraging the `rsin_tbl`. It also handles angle normalization and quadrant mapping.

#### Sine/Cosine Calculation Flow
```mermaid
graph TD
    A[Input Angle 'a'] --> B{rsin(a)};
    A --> C{rcos(a)};

    B --> B1{Normalize 'a' to 0-0xFFF};
    B1 -- "Adjust sign based on quadrant" --> B2{sin_1(normalized_a)};
    B2 --> B3[Lookup in rsin_tbl];
    B3 --> D[Result (Sine)];

    C --> C1{Normalize 'a' to 0-0xFFF};
    C1 -- "Adjust sign based on quadrant" --> C2{Lookup in rsin_tbl with offset};
    C2 --> E[Result (Cosine)];

    subgraph "rsin_tbl"
        F[short rsin_tbl[]]
    end
    B3 --> F;
    C2 --> F;
```
Sources:
- [decomp/src/libgte/sincos.c:1-117]()
- [decomp/src/libgte/geo_00.c:4-26]()
- [decomp/src/libgte/geo_01.c:5-24]()

### Integration with PSY-Z

These decompiled libraries are crucial for PSY-Z's functionality. They are compiled using a specific GCC version (e.g., `gcc2.7.2-psx` as seen in `decomp/permuter_settings.toml` [decomp/permuter_settings.toml:2]()) to ensure binary compatibility with the original PSY-Q libraries. The `splat400.yaml` file [decomp/splat400.yaml]() defines the memory layout and file mapping for the decompilation process, ensuring that the generated C code matches the original binaries at specific memory addresses.

The decompiled functions are then integrated into the PSY-Z build system, allowing games and applications that rely on these PSY-Q APIs to run correctly within the PSY-Z environment. This approach ensures high fidelity to the original PlayStation 1 behavior, as the core logic of these fundamental libraries is preserved.

Sources:
- [decomp/permuter_settings.toml:2]()
- [decomp/splat400.yaml]()

---

# Page: Decompiled Audio Libraries (libspu / libsnd)

# Decompiled Audio Libraries (libspu / libsnd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/include/common.h](decomp/include/common.h)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libetc/vsync.c](decomp/src/libetc/vsync.c)
- [decomp/src/libgpu/prim.c](decomp/src/libgpu/prim.c)
- [decomp/src/libsnd/dmyprint.c](decomp/src/libsnd/dmyprint.c)
- [decomp/src/libsnd/ssclose.c](decomp/src/libsnd/ssclose.c)
- [decomp/src/libsnd/ssinit.c](decomp/src/libsnd/ssinit.c)
- [decomp/src/libsnd/ssinit_c.c](decomp/src/libsnd/ssinit_c.c)
- [decomp/src/libsnd/ssloop.c](decomp/src/libsnd/ssloop.c)
- [decomp/src/libsnd/sssmv.c](decomp/src/libsnd/sssmv.c)
- [decomp/src/libsnd/ssstop.c](decomp/src/libsnd/ssstop.c)
- [decomp/src/libsnd/sstable.c](decomp/src/libsnd/sstable.c)
- [decomp/src/libsnd/ssvol.c](decomp/src/libsnd/ssvol.c)
- [decomp/src/libsnd/vm_autop.c](decomp/src/libsnd/vm_autop.c)
- [decomp/src/libsnd/vm_doff.c](decomp/src/libsnd/vm_doff.c)
- [decomp/src/libsnd/vm_f.c](decomp/src/libsnd/vm_f.c)
- [decomp/src/libsnd/vm_seq.c](decomp/src/libsnd/vm_seq.c)
- [decomp/src/libsnd/vs_vtbp.c](decomp/src/libsnd/vs_vtbp.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/src/libspu/s_gtm.c](decomp/src/libspu/s_gtm.c)
- [decomp/src/libspu/s_gva.c](decomp/src/libspu/s_gva.c)
- [decomp/src/libspu/s_i.c](decomp/src/libspu/s_i.c)
- [decomp/src/libspu/s_ini.c](decomp/src/libspu/s_ini.c)
- [decomp/src/libspu/s_m.c](decomp/src/libspu/s_m.c)
- [decomp/src/libspu/s_m_m.c](decomp/src/libspu/s_m_m.c)
- [decomp/src/libspu/s_q.c](decomp/src/libspu/s_q.c)
- [decomp/src/libspu/s_sca.c](decomp/src/libspu/s_sca.c)
- [decomp/src/libspu/s_stm.c](decomp/src/libspu/s_stm.c)
- [decomp/src/libspu/s_stsa.c](decomp/src/libspu/s_stsa.c)
- [decomp/src/libspu/s_wp.c](decomp/src/libspu/s_wp.c)
- [decomp/src/libspu/spu.c](decomp/src/libspu/spu.c)
- [decomp/src/libspu/sr_gaks.c](decomp/src/libspu/sr_gaks.c)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)

</details>



This page details the decompiled PlayStation 1 audio libraries, `libspu` and `libsnd`, found within the `decomp/src` directory. `libspu` provides low-level control over the SPU (Sound Processing Unit) hardware, including SPU RAM management and voice control. `libsnd` builds upon `libspu` to offer a higher-level MIDI-like sequencer and sound virtual machine (SVM) for managing sound effects and music. The decompiled code aims for exact binary matching with the original PSY-Q 4.0 libraries.

## libspu Overview

The `libspu` library provides the interface for interacting directly with the PlayStation's SPU. It manages SPU RAM, controls individual voices, and handles audio transfers. The core SPU registers are mapped to the `SPU_RXX` structure, allowing direct manipulation of hardware settings.

The `libspu` directory contains 129 files, including:
*   `spu.c`: Contains core SPU initialization (`_spu_init`) and data transfer functions (`_spu_FwriteByIO`, `_spu_FiDMA`).
*   `s_ini.c`: SPU initialization routines.
*   `s_it.c`: Interrupt handling.
*   `s_m_m.c`: SPU RAM memory management (`SpuMalloc`).
*   `s_stm.c`: SPU transfer mode settings.
*   `s_wp.c`: Waveform processing.
*   `sr_gaks.c`: Functions for getting key status (`SpuRGetAllKeysStatus`).
*   `libdma.h`: DMA definitions.
*   `libspu_private.h`: Internal SPU structures and register definitions.

### SPU Register Map (`SPU_RXX`)

The `SPU_RXX` structure in [decomp/src/libspu/libspu_private.h:94-147]() provides a comprehensive mapping of the SPU's hardware registers. This union allows access to individual fields or the raw 16-bit register array.

```c
typedef struct tagSpuControl {
    /* 0x1F801C00 0x000 */ SPU_VOICE_REG voice[NUM_VOICES];
    /* 0x1F801D80 0x180 */ SpuVolume main_vol;
    /* 0x1F801D84 0x184 */ SpuVolume rev_vol;
    /* 0x1F801D88 0x188 */ u16 key_on[2];
    /* 0x1F801D8C 0x18C */ u16 key_off[2];
    /* 0x1F801D90 0x190 */ u16 chan_fm[2];
    /* 0x1F801D94 0x194 */ u16 noise_mode[2];
    /* 0x1F801D98 0x198 */ u16 rev_mode[2];
    /* 0x1F801D9C 0x19C */ u32 chan_on;
    /* 0x1F801DA0 0x1A0 */ u16 unk;
    /* 0x1F801DA2 0x1A2 */ u16 rev_work_addr;
    /* 0x1F801DA4 0x1A4 */ u16 irq_addr;
    /* 0x1F801DA6 0x1A6 */ u16 trans_addr;
    /* 0x1F801DA8 0x1A8 */ u16 trans_fifo;
    /* 0x1F801DAA 0x1AA */ u16 spucnt;
    /* 0x1F801DAC 0x1AC */ u16 data_trans;
    /* 0x1F801DAE 0x1AE */ u16 spustat; // read-only on hardware
    /* 0x1F801DB0 0x1B0 */ SpuVolume cd_vol;
    /* 0x1F801DB4 0x1B4 */ SpuVolume ex_vol;
    /* 0x1F801DB8 0x1B8 */ SpuVolume main_volx;
    /* 0x1F801DBC 0x1BC */ SpuVolume unk_vol;
    /* 0x1F801DC0 0x1C0 */ u16 dAPF1;
    // ... reverb parameters ...
    /* 0x1F801DFC 0x1FC */ u16 vLIN;
    /* 0x1F801DFE 0x1FE */ u16 vRIN;
} SPU_RXX;
```
The `SPUR` and `SPUW` macros [decomp/src/libspu/libspu_private.h:155-160]() are used to read from and write to these registers, abstracting away the direct memory access for `__psyz` builds.

### SPU Voice Register Layout

Each of the 24 SPU voices has its own set of registers, defined by the `SPU_VOICE_REG` structure [decomp/src/libspu/libspu_private.h:84-91]().

```c
typedef struct tagSpuVoiceRegister {
    /* 0x00 */ SpuVolume volume; // Left and right volume
    /* 0x04 */ u16 pitch;       // Pitch (frequency)
    /* 0x06 */ u16 addr;        // Start address in SPU RAM
    /* 0x08 */ u16 adsr[2];     // ADSR envelope parameters
    /* 0x0C */ u16 volumex;     // Current volume (read-only)
    /* 0x0E */ u16 loop_addr;   // Loop address in SPU RAM
} SPU_VOICE_REG; // size:0x10
```

### SPU RAM Heap Management

SPU RAM is managed by `libspu` through a heap-like system. The `SpuMalloc` function [decomp/src/libspu/s_m_m.c:3-70]() allocates blocks of SPU RAM. The `_spu_memList` array [decomp/src/libspu/libspu_private.h:180]() tracks allocated and free blocks, with flags in the `addr` field indicating allocation status (e.g., `0x40000000` for free, `0x80000000` for allocated). The `_spu_gcSPU` function [decomp/src/libspu/libspu_private.h:203]() is responsible for garbage collection and defragmentation of the SPU RAM heap.

### SPU Initialization and Control Flow

The `_spu_init` function [decomp/src/libspu/spu.c:35-109]() initializes the SPU, setting default volumes, clearing key-on/off registers, and configuring DMA. It also mutes the SPU and enables it with `SPUW(spucnt, SPU_CTRL_MASK_MUTE_SPU | SPU_CTRL_MASK_SPU_ENABLE);` [decomp/src/libspu/spu.c:104]().

Data transfers to SPU RAM are handled by `_spu_FwriteByIO` [decomp/src/libspu/spu.c:111-159]() for manual writes and `_spu_FiDMA` [decomp/src/libspu/spu.c:161-181]() for DMA transfers. `_spu_t` [decomp/src/libspu/spu.c:186-250]() is a variadic function used for setting SPU transfer addresses and modes (DMA read/write).

The `SpuSetCommonAttr` function [decomp/src/libspu/s_sca.c:3-182]() allows setting global SPU attributes like main volume, CD audio volume, external audio volume, and reverb settings. It uses bitmasks (`SPU_COMMON_MVOLL`, `SPU_COMMON_CDREV`, etc.) to selectively update attributes. Volume modes (e.g., linear increase/decrease, exponential) can be configured for the main volume [decomp/src/libspu/s_sca.c:19-49]().

#### SPU Initialization and Data Flow
```mermaid
graph TD
    A[Game/Application] --> B{SpuInit / _spu_init};
    B --> C[Initialize SPU_RXX registers];
    C --> D[Set default volumes to 0];
    C --> E[Clear key_on/key_off registers];
    C --> F[Set SPUCNT to MUTE_SPU | SPU_ENABLE];
    B --> G[Initialize SPU RAM heap (_spu_memList)];
    A --> H{SpuMalloc(size)};
    H --> I[Search _spu_memList for free block];
    I -- "Found" --> J[Allocate block, update _spu_memList];
    J --> K[Return SPU RAM address];
    I -- "Not Found" --> L[Call _spu_gcSPU (garbage collect)];
    L --> I;
    A --> M{SpuWrite(addr, size, data)};
    M --> N[Set SPU_RXX.trans_addr];
    N --> O[Call _spu_FwriteByIO (manual transfer)];
    O --> P[Write data to SPU_RXX.trans_fifo];
    P --> Q[Set SPU_RXX.spucnt for manual write];
    Q --> R[Wait for transfer completion (SPUSTAT)];
    A --> S{SpuSetCommonAttr(attr)};
    S --> T[Parse SpuCommonAttr.mask];
    T --> U[Update SPU_RXX.main_vol, cd_vol, ex_vol, spucnt (for reverb/mix)];
    U --> V[Apply volume modes (linear/exp)];
```
Sources:
- [decomp/src/libspu/libspu_private.h:94-147]()
- [decomp/src/libspu/libspu_private.h:84-91]()
- [decomp/src/libspu/libspu_private.h:155-160]()
- [decomp/src/libspu/spu.c:35-109]()
- [decomp/src/libspu/spu.c:104]()
- [decomp/src/libspu/s_m_m.c:3-70]()
- [decomp/src/libspu/libspu_private.h:180]()
- [decomp/src/libspu/libspu_private.h:203]()
- [decomp/src/libspu/spu.c:111-159]()
- [decomp/src/libspu/spu.c:161-181]()
- [decomp/src/libspu/spu.c:186-250]()
- [decomp/src/libspu/s_sca.c:3-182]()
- [decomp/src/libspu/s_sca.c:19-49]()

## libsnd Overview

The `libsnd` library provides a higher-level abstraction for sound and music playback, often referred to as the Sound Virtual Machine (SVM). It handles sequencing, voice allocation, and applies effects like volume and panning. It relies heavily on `libspu` for actual SPU hardware interaction.

The `libsnd` directory contains 161 files, including:
*   `ssinit.c`: Initializes the sound system and global variables.
*   `vm_init.c`: Initializes the Sound Virtual Machine.
*   `vm_f.c`: Contains `_SsVmFlush`, which updates SPU registers based on SVM state.
*   `vs_vh.c`: Voice handling.
*   `vs_vtb.c`: Voice table management.
*   `sstick.c`: The main sequencer tick function.
*   `ssclose.c`: Sound system shutdown.
*   `sscall.c`: Callback management.

### Sound Virtual Machine (SVM) Internals

The SVM manages the state of each SPU voice at a higher level than `libspu`. Key components include:
*   `_svm_sreg`: A pointer to the `SPU_RXX` structure, allowing the SVM to directly access SPU registers [decomp/src/libsnd/vm_f.c:3]().
*   `_svm_sreg_buf`: A buffer of `SPU_VOICE_REG` structures, holding the desired state for each voice before it's written to the actual SPU registers [decomp/src/libsnd/vm_f.c:4]().
*   `_svm_sreg_dirty`: A `char` array, where each element indicates which parts of a voice's `_svm_sreg_buf` entry have changed and need to be written to the SPU [decomp/src/libsnd/vm_f.c:5]().
*   `_svm_voice`: An array of `struct SpuVoice` (defined in `libsnd_private.h`), holding the internal state for each voice, including auto-volume and auto-pan settings [decomp/src/libsnd/vm_f.c:12]().

#### `_SsVmFlush` Function

The `_SsVmFlush` function [decomp/src/libsnd/vm_f.c:24-95]() is critical for synchronizing the SVM's internal state with the SPU hardware. It iterates through all voices, applies auto-volume and auto-pan effects, and then writes any "dirty" voice parameters from `_svm_sreg_buf` to the actual SPU registers (`_svm_sreg`).

```c
void _SsVmFlush(void) {
    // ...
    for (i = 0; i < NUM_VOICES; i++) {
        if (_svm_voice[i].auto_vol) {
            _autovol(i); // Apply auto-volume
        }
        if (_svm_voice[i].auto_pan) {
            _autopan(i); // Apply auto-pan
        }
    }
    for (i = 0; i < NUM_VOICES; i++) {
        if (_svm_sreg_dirty[i] & 1) { // Check if volume is dirty
            SPUW(voice[i].volume.left, _svm_sreg_buf[i].volume.left);
            SPUW(voice[i].volume.right, _svm_sreg_buf[i].volume.right);
        }
        // ... other dirty checks for pitch, addr, adsr ...
        _svm_sreg_dirty[i] = 0; // Clear dirty flag
    }
    // ... update key_off, key_on, rev_mode registers ...
}
```
The `_autovol` and `_autopan` functions (e.g., `SetAutoPan` [decomp/src/libsnd/vm_autop.c:5-70]()) dynamically adjust voice volumes and panning over time, based on parameters stored in `_svm_voice`.

### Sequencer Internals

The `libsnd` library includes a MIDI-like sequencer.
*   `_ss_score`: An array of `struct SeqStruct` [decomp/src/libsnd/ssinit.c:8](), which likely holds the state for multiple concurrent sequences.
*   `_SsMarkCallback`: A 2D array of function pointers [decomp/src/libsnd/ssinit.c:7](), used for registering callbacks at specific points (marks) within a sequence.

The `_SsInit` function [decomp/src/libsnd/ssinit.c:22-49]() initializes the `libsnd` system, including setting default values for SPU voice registers and global state, and initializing the SVM via `_SsVmInit`.

#### libsnd Data Flow
```mermaid
graph TD
    A[Game/Application] --> B{SsInit()};
    B --> C[Initialize _svm_sreg_buf with default_voice];
    C --> D[Initialize global _libsnd_ variables];
    C --> E[Call _SsVmInit(NUM_VOICES)];
    E --> F[Initialize _svm_voice array];

    A --> G{SsSeqOpen() / SsSeqPlay()};
    G --> H[Load sequence data (VABs, MIDI-like events)];
    H --> I[Populate SeqStruct entries in _ss_score];

    J[Main Game Loop] --> K{sstick()};
    K --> L[Process sequence events from _ss_score];
    L --> M[Update _svm_voice parameters (volume, pitch, pan, ADSR)];
    M --> N[Set _svm_sreg_dirty flags for affected voices];
    M --> O[Trigger SPU key_on/key_off events];

    K --> P{_SsVmFlush()};
    P --> Q[Iterate _svm_voice];
    Q --> R{_autovol(voice)};
    Q --> S{_autopan(voice)};
    R --> T[Update _svm_sreg_buf[voice].volume];
    S --> T;
    T --> U[Check _svm_sreg_dirty flags];
    U -- "Dirty" --> V[SPUW(voice[i].volume/pitch/addr/adsr, ...)];
    U -- "Dirty" --> W[SPUW(key_on/key_off/rev_mode, ...)];
    V --> X[SPU Hardware Registers];
    W --> X;
    U -- "Clean" --> Y[Skip SPU write];
    P --> Z[Clear _svm_sreg_dirty flags];
```
Sources:
- [decomp/src/libsnd/vm_f.c:3]()
- [decomp/src/libsnd/vm_f.c:4]()
- [decomp/src/libsnd/vm_f.c:5]()
- [decomp/src/libsnd/vm_f.c:12]()
- [decomp/src/libsnd/vm_f.c:24-95]()
- [decomp/src/libsnd/vm_autop.c:5-70]()
- [decomp/src/libsnd/ssinit.c:8]()
- [decomp/src/libsnd/ssinit.c:7]()
- [decomp/src/libsnd/ssinit.c:22-49]()

---

# Page: Decompiled System Libraries (libapi / libcd / libcard / libetc)

# Decompiled System Libraries (libapi / libcd / libcard / libetc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libapi/pad.c](decomp/src/libapi/pad.c)
- [decomp/src/libcard/init.c](decomp/src/libcard/init.c)
- [decomp/src/libcd/iso9660.c](decomp/src/libcd/iso9660.c)
- [decomp/src/libcd/sys.c](decomp/src/libcd/sys.c)
- [decomp/src/libcomb/comb.c](decomp/src/libcomb/comb.c)
- [decomp/src/libetc/intr.c](decomp/src/libetc/intr.c)
- [decomp/src/libetc/pad.c](decomp/src/libetc/pad.c)
- [decomp/src/libgte/ratan.c](decomp/src/libgte/ratan.c)
- [decomp/src/libsnd/ssstart.c](decomp/src/libsnd/ssstart.c)
- [decomp/src/libsnd/sssv.c](decomp/src/libsnd/sssv.c)
- [decomp/src/libsnd/sstickcb.c](decomp/src/libsnd/sstickcb.c)
- [decomp/src/libsnd/vs_vtc.c](decomp/src/libsnd/vs_vtc.c)
- [decomp/src/libspu/s_itc.c](decomp/src/libspu/s_itc.c)
- [psyz/include/romio.h](psyz/include/romio.h)

</details>



The `decomp/` directory contains original PSY-Q 4.0/4.7 source code, reconstructed to match the original binaries bit-for-bit. These system libraries (`libapi`, `libcd`, `libcard`, `libetc`) provide the foundational BIOS and kernel-level abstractions for the PlayStation. In PSY-Z, these decompiled files are selectively linked and often work in tandem with the `Psyz_` emulation layer to provide authentic behavior for event management, ISO9660 filesystem parsing, and interrupt handling.

## System API & Event Management (libapi)

`libapi` handles the low-level BIOS interface, including Task Control Block (TCB) management, root counters, and hardware events.

### Input Initialization
The library manages the initialization state of the controller ports through `is_pad_init` [decomp/src/libapi/pad.c:4](). Functions like `InitPAD` [decomp/src/libapi/pad.c:26-37]() and `PAD_init` [decomp/src/libapi/pad.c:13-23]() wrap critical section management and patch applications before signaling `_send_pad`.

### Event Bridging
PSY-Z utilizes original `libapi` logic for checking hardware status. For example, `SpuIsTransferCompleted` in `libspu` relies on `TestEvent` [decomp/src/libspu/s_itc.c:16]() to determine if a DMA transfer to SPU RAM has finished. In the PSY-Z environment, certain BIOS events are shimmed to return immediate success to prevent deadlocks in non-preemptive environments [decomp/src/libspu/s_itc.c:5-10]().

**Sources:** [decomp/src/libapi/pad.c:1-50](), [decomp/src/libspu/s_itc.c:1-32]()

## CD-ROM Subsystem (libcd)

The decompiled `libcd` provides the high-level ISO9660 filesystem parser and the command-issuing logic for the CD-ROM drive.

### ISO9660 Filesystem Parsing
`CdSearchFile` [decomp/src/libcd/iso9660.c:40-122]() implements the standard PS1 path resolution. It parses backslash-delimited paths by traversing the directory structure using a cached directory entry system (`dire_`) [decomp/src/libcd/iso9660.c:31]().

*   **PVD Loading**: `CD_newmedia` [decomp/src/libcd/iso9660.c:128-186]() reads the Primary Volume Descriptor at LBA 0x10 to locate the path table.
*   **Directory Caching**: `CD_cachefile` [decomp/src/libcd/iso9660.c:205-245]() reads specific directory extents into `load_buf_` and populates the `file_` array with file positions and sizes.

### Command Execution (CdControl)
The `CdControl` API [decomp/src/libcd/sys.c:122-124]() wraps `cd_cw`, which handles the low-level handshake with the CD-ROM controller. It manages command retries and ensures that `CdlSetloc` (Set Location) is issued if the command requires a specific sector target [decomp/src/libcd/sys.c:100-120]().

### Data Flow: Path to LBA
The following diagram illustrates how a filename string is converted into a logical block address (LBA) using the decompiled ISO9660 logic.

**Path Resolution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Path["Path String: '\\DATA\\STAGE1.BIN'"]
    end

    subgraph "Code Entity Space"
        CdSearchFile["CdSearchFile() [iso9660.c:40]"]
        CD_newmedia["CD_newmedia() [iso9660.c:128]"]
        CD_cachefile["CD_cachefile() [iso9660.c:205]"]
        IsoPVD["IsoPVD struct [iso9660.c:17]"]
        CdlFILE["CdlFILE.pos [libcd.h]"]
    end

    Path --> CdSearchFile
    CdSearchFile --> CD_newmedia
    CD_newmedia -- "Reads LBA 0x10" --> IsoPVD
    CdSearchFile --> CD_cachefile
    CD_cachefile -- "Populates" --> CdlFILE
    CdlFILE -- "Result" --> LBA["LBA / Sector Address"]
```

**Sources:** [decomp/src/libcd/iso9660.c:1-245](), [decomp/src/libcd/sys.c:1-169]()

## Interrupt & Callback Management (libetc)

`libetc` manages the vertical blank (VSync) and DMA callbacks that drive game loops and asynchronous transfers.

### Callback Lifecycle
The library uses a jump table structure `struct intr` [decomp/src/libetc/intr.c:5-14]() to dispatch events.
*   **VSync**: `VSyncCallback` [decomp/src/libetc/intr.c:46]() registers a user function to be executed during the vertical blanking interval.
*   **DMA**: `DMACallback` [decomp/src/libetc/intr.c:44]() triggers when a DMA channel transfer completes.

### Interrupt Context
`startIntr` [decomp/src/libetc/intr.c:64-82]() initializes the interrupt environment, clearing the `Intr` structure and setting up a dedicated stack for callbacks [decomp/src/libetc/intr.c:22](). It uses `setjmp` [decomp/src/libetc/intr.c:71]() to establish a recovery point for the `trapIntr` handler.

**Sources:** [decomp/src/libetc/intr.c:1-123](), [decomp/src/libetc/pad.c:1-22]()

## Memory Card API (libcard)

`libcard` provides the initialization and lifecycle management for Memory Card operations.

*   **Initialization**: `InitCARD` [decomp/src/libcard/init.c:9-17]() ensures that the controller pad initialization flag is checked via `ReadInitPadFlag` before calling the internal `InitCARD2`.
*   **Lifecycle**: `StartCARD` [decomp/src/libcard/init.c:20-25]() and `StopCARD` [decomp/src/libcard/init.c:29-32]() handle the enabling and disabling of the memory card slot communication, wrapping critical sections to ensure atomicity.

**Sources:** [decomp/src/libcard/init.c:1-32]()

## Sound Library Integration (libsnd)

While `libsnd` is primarily an audio library, its timing mechanism is deeply integrated with the system root counters and interrupts.

### Sequencer Timing
`SsStart` [decomp/src/libsnd/ssstart.c:88]() configures the sequencer tick rate. It can either hook into the VSync via `VSyncCallback` [decomp/src/libsnd/ssstart.c:66]() or utilize Root Counter 2 (RCntCNT2) [decomp/src/libsnd/ssstart.c:69-70]() for high-frequency ticks (e.g., 120Hz or 240Hz).

**System Timing & Sound Dispatch**
```mermaid
graph TD
    subgraph "System Timers"
        VSync["VSync Interrupt"]
        RCnt2["Root Counter 2 (RCntCNT2)"]
    end

    subgraph "libsnd Logic"
        SsStart["_SsStart() [ssstart.c:13]"]
        TickEnv["SndSeqTickEnv [ssstart.c:10]"]
        TrapIntr["_SsTrapIntrVSync() [ssstart.c:92]"]
        TickCB["tick_cb() [sstickcb.c:3]"]
    end

    VSync --> SsStart
    RCnt2 --> SsStart
    SsStart --> TickEnv
    TickEnv --> TrapIntr
    TrapIntr --> TickCB
    TickCB -- "Updates" --> Seq["MIDI Sequencer State"]
```

**Sources:** [decomp/src/libsnd/ssstart.c:1-110](), [decomp/src/libsnd/sstickcb.c:1-11]()

## Linking and Selective Decompilation

PSY-Z selectively links these decompiled originals. In cases where the original code makes direct MIPS hardware assumptions (like specific COP0 register access), PSY-Z provides a shim or uses the `Psyz_` equivalent.

| Library | Primary Decompiled Responsibility | PSY-Z Native Responsibility |
| :--- | :--- | :--- |
| **libapi** | Event/TCB logic, BIOS jump tables | Hardware interrupt firing, Root counter incrementing |
| **libcd** | ISO9660 parsing, Command queuing | Sector reading (BIN/CUE), XA decoding |
| **libcard** | Checksum calculation, Retry loops | Physical file I/O on host (`.mcd` files) |
| **libetc** | Callback registration, Interrupt masking | SDL3 event polling, VSync synchronization |

**Sources:** [psyz/include/romio.h:1-54](), [decomp/src/libcd/iso9660.c:1-245]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.gitignore](.gitignore)
- [psyz/tests/CMakeLists.txt](psyz/tests/CMakeLists.txt)
- [psyz/tests/expected/alpha_blend.png](psyz/tests/expected/alpha_blend.png)
- [psyz/tests/expected/draw_gt4.png](psyz/tests/expected/draw_gt4.png)
- [psyz/tests/expected/draw_lines.png](psyz/tests/expected/draw_lines.png)
- [psyz/tests/expected/move_image.png](psyz/tests/expected/move_image.png)
- [psyz/tests/expected/move_image_overlap.png](psyz/tests/expected/move_image_overlap.png)
- [psyz/tests/test_main.cpp](psyz/tests/test_main.cpp)

</details>



The PSY-Z project utilizes a multi-platform testing suite designed to ensure parity between the emulated environment and original PlayStation hardware. The infrastructure leverages **GoogleTest** for desktop platforms and a custom compatibility runner for the **PSP**, combined with visual and audio regression testing.

### Testing Architecture Overview

The testing suite is structured to run the same source-code tests across different backends. On desktop (Linux, Windows, macOS), it compiles against the `gtest` framework. On the PSP, it uses a compatibility layer to map GoogleTest-style macros to a console-based reporter.

#### Core Test Components
| Component | Implementation | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `test_main.cpp` | Entry point that initializes GoogleTest and platform hooks. |
| **GPU Tests** | `test_libgpu.cpp` | Validates primitive rendering, VRAM transfers, and dithering. |
| **GTE Tests** | `test_libgte.cpp` | Validates fixed-point math and transformation accuracy. |
| **SPU Tests** | `test_libspu.cpp` | Validates ADPCM decoding, ADSR envelopes, and PCM output. |
| **CD-ROM Tests** | `test_libcd.cpp` | Validates CUE parsing, XA decoding, and ISO9660 logic. |
| **System Tests** | `test_libapi.cpp` | Validates BIOS events, counters, and memory card I/O. |

```mermaid
graph TD
    subgraph "Test Execution Layer"
        TM["test_main.cpp"] --> TS["target_setup()"]
        TM --> RA["RUN_ALL_TESTS()"]
        TM --> TR["target_report()"]
    end

    subgraph "Platform Implementation"
        TS -- "Desktop" --> DS["Stub (No-op)"]
        TS -- "PSP" --> PS["target_psp.cpp"]
    end

    subgraph "Test Suites"
        RA --> GPU["test_libgpu.cpp"]
        RA --> SPU["test_libspu.cpp"]
        RA --> GTE["test_libgte.cpp"]
        RA --> CD["test_libcd.cpp"]
    end

    GPU -- "Visual Regression" --> PNG["tests/expected/*.png"]
    SPU -- "Audio Regression" --> PCM["Golden PCM Captures"]
```
**Sources:** [psyz/tests/test_main.cpp:1-20](), [psyz/tests/CMakeLists.txt:6-18]()

---

### GPU Visual Regression
Visual correctness is verified through **Golden Image Comparison**. The framework captures the internal VRAM state or specific rendered frames and compares them against "golden" PNG files stored in the repository.

*   **Capture Mechanism:** Uses `Psyz_VideoAllocCapturedFrame` to retrieve the frame buffer.
*   **Comparison:** Employs `stb_image` to compare pixels with a tolerance threshold to account for minor rounding differences in RGB5551 color space.
*   **Golden Files:** Located in `psyz/tests/expected/`, covering scenarios like `draw_lines.png`, `alpha_blend.png`, and `draw_gt4.png`.

For details on the GPU testing framework and the `psxgen` tool, see [GPU Visual Regression Tests](#9.1).

**Sources:** [psyz/tests/expected/draw_lines.png:1-5](), [psyz/tests/expected/alpha_blend.png:1-26](), [psyz/tests/expected/draw_gt4.png:1-13]()

---

### SPU & Audio Validation
Audio testing focuses on the accuracy of the SPU (Sound Processing Unit) emulation, specifically the ADPCM decoding pipeline and the ADSR envelope state machine.

*   **Waveform Verification:** Compares generated PCM data against golden captures for sine, square, and triangle waves.
*   **Timing Accuracy:** Validates ADSR transitions by monitoring the `spustat` register (bit-11).
*   **Gaussian Interpolation:** Ensures the 4-point Gaussian table produces sample-accurate results.

For details on SPU and CD-ROM audio testing, see [SPU & CD Audio Tests](#9.2).

**Sources:** [psyz/tests/CMakeLists.txt:12-13]()

---

### CI/CD Pipeline
The project uses **GitHub Actions** to automate builds and tests across all supported architectures.

*   **Multi-Platform Matrix:** Jobs run on `ubuntu-latest`, `windows-latest`, `macos-latest`, and a specialized `ubuntu-26.04` job for PSP.
*   **PSP Emulation:** Uses `PPSSPPHeadless` to run PSP tests in a headless environment during CI.
*   **Artifacts:** On test failure, the pipeline automatically uploads `*.actual.png` files, allowing developers to visually inspect the difference between the expected and actual output.

For details on the CI configuration and emulator setup, see [CI/CD Pipeline & PSP Emulator Testing](#9.3).

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        BCI["build.yaml"] --> LNX["Linux (GCC/Clang)"]
        BCI --> WIN["Windows (MSVC/Clang-Cl)"]
        BCI --> MAC["macOS (Clang)"]
        BCI --> PSP["PSP (PPSSPPHeadless)"]
    end

    subgraph "Failure Handling"
        PSP -- "Fail" --> ART["Upload .actual.png"]
        LNX -- "Fail" --> ART
    end
    
    subgraph "Build System"
        WIN -- "test.bat" --> CMake["CMake / GoogleTest"]
        LNX -- "make test" --> CMake
    end
```
**Sources:** [.github/workflows/build.yaml:13-141](), [psyz/tests/CMakeLists.txt:39-62]()

---

# Page: GPU Visual Regression Tests

# GPU Visual Regression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [psyz/include/psyz/video.h](psyz/include/psyz/video.h)
- [psyz/psxgen/Makefile](psyz/psxgen/Makefile)
- [psyz/psxgen/test.c](psyz/psxgen/test.c)
- [psyz/src/platform/sdl3_common.h](psyz/src/platform/sdl3_common.h)
- [psyz/src/platform/sdl3_gl.c](psyz/src/platform/sdl3_gl.c)
- [psyz/tests/expected/abr_untextured.png](psyz/tests/expected/abr_untextured.png)
- [psyz/tests/expected/alpha_blend.png](psyz/tests/expected/alpha_blend.png)
- [psyz/tests/expected/dithering_drawenv_disabled.png](psyz/tests/expected/dithering_drawenv_disabled.png)
- [psyz/tests/expected/dithering_flat_blending_on.png](psyz/tests/expected/dithering_flat_blending_on.png)
- [psyz/tests/expected/draw_gt4.png](psyz/tests/expected/draw_gt4.png)
- [psyz/tests/expected/draw_lines.png](psyz/tests/expected/draw_lines.png)
- [psyz/tests/expected/drawenv_clear_vram.png](psyz/tests/expected/drawenv_clear_vram.png)
- [psyz/tests/expected/move_image.png](psyz/tests/expected/move_image.png)
- [psyz/tests/expected/move_image_overlap.png](psyz/tests/expected/move_image_overlap.png)
- [psyz/tests/expected/texture_window_non_square.png](psyz/tests/expected/texture_window_non_square.png)
- [psyz/tests/expected/texture_window_offset.png](psyz/tests/expected/texture_window_offset.png)
- [psyz/tests/expected/texture_window_tiling.png](psyz/tests/expected/texture_window_tiling.png)
- [psyz/tests/expected/uv_minification.png](psyz/tests/expected/uv_minification.png)
- [psyz/tests/res/16bpp.h](psyz/tests/res/16bpp.h)
- [psyz/tests/res/4bpp.h](psyz/tests/res/4bpp.h)
- [psyz/tests/res/uv4bpp.h](psyz/tests/res/uv4bpp.h)
- [psyz/tests/stb_image.h](psyz/tests/stb_image.h)
- [psyz/tests/stb_image_write.h](psyz/tests/stb_image_write.h)
- [psyz/tests/test_libgpu.cpp](psyz/tests/test_libgpu.cpp)
- [samples/gpu_shapes/shapes.c](samples/gpu_shapes/shapes.c)

</details>



The GPU visual regression test suite ensures the accuracy of the PSY-Z rendering backends (SDL3-GPU and OpenGL) by comparing their output against "golden" reference images. These reference images represent either hardware-accurate rendering or expected outcomes for specific GPU features like transparency, dithering, and texture windowing.

## Test Framework Architecture

The framework is built on **GoogleTest** and utilizes `stb_image` for reading and writing PNG files during the assertion process. The core logic resides in `gpu_Test::AssertFrame`.

### Data Flow for Frame Validation

The following diagram illustrates how a test case moves from rendering commands to a final pass/fail result.

**Visual Regression Pipeline**
```mermaid
graph TD
    subgraph "Test Execution (test_libgpu.cpp)"
        A["Test Case (e.g., draw_ft4)"] --> B["GPU Commands (AddPrim/DrawOTag)"]
        B --> C["Backend Dispatch (sdl3_gl.c / sdl3_gpu.c)"]
        C --> D["VRAM Rendering"]
    end

    subgraph "Validation (AssertFrame)"
        D --> E["Psyz_VideoAllocCapturedFrame()"]
        E --> F["Captured RGBA Buffer"]
        G["Golden PNG (tests/expected/)"] --> H["stb_load()"]
        H --> I["Expected RGBA Buffer"]
        F --> J["img_eq() Comparison"]
        I --> J
        J -- "Failure" --> K["stb_write_png(.actual.png)"]
        J -- "Success" --> L["Test Pass"]
    end
```
**Sources:** [psyz/tests/test_libgpu.cpp:97-121](), [psyz/tests/test_libgpu.cpp:31-42]()

### Key Functions and Classes

| Entity | Description |
| :--- | :--- |
| `gpu_Test` | Base class for GPU tests; handles environment setup (256x240 display) and VRAM clearing. |
| `Psyz_VideoAllocCapturedFrame` | Platform-specific endpoint that reads the current backbuffer and returns an allocated RGBA8888 buffer. |
| `AssertFrame(path, tolerance, precision)` | The primary assertion macro. It loads the PNG at `tests/expected/<path>.png` and compares it to the current frame. |
| `img_eq` | Comparison function that normalizes pixels to **RGB5551** before comparing to account for slight bit-depth rounding differences in GLSL. |

**Sources:** [psyz/tests/test_libgpu.cpp:30-121](), [psyz/include/psyz/video.h:203-212]()

## Golden Image Generation (psxgen)

To ensure reference images are hardware-accurate, PSY-Z provides the `psxgen` tool. This is a minimal PS1 project designed to be compiled into a `.ps-exe` and run on **PCSX Redux** or real hardware.

1.  **Codebase:** `psyz/psxgen/test.c` contains the PS1-native code to reproduce the exact primitive sequences used in the tests.
2.  **Workflow:**
    *   Compile `test.c` using the standard PS1 toolchain.
    *   Run the resulting executable in an emulator with a high-fidelity software renderer.
    *   Capture screenshots to serve as the new "Golden" files in `tests/expected/`.

**Sources:** [psyz/psxgen/test.c:1-20](), [psyz/psxgen/Makefile:1-10]()

## Comparison Logic: RGB5551 Tolerance

Because modern GPUs operate on 8-bit color channels (RGBA8888) while the PS1 GPU operates on 5-bit channels (RGB5551), slight rounding errors can occur in shaders. 

The `img_eq` function compensates for this by:
1.  Masking the lower 3 bits of incoming 8-bit colors: `(val & 0xF8) >> 3`.
2.  Comparing the resulting 5-bit values.
3.  Applying a `tolerance` threshold (usually `0` or `1`).
4.  Calculating a `precision` percentage (e.g., `1.0f` for a 100% match).

**Sources:** [psyz/tests/test_libgpu.cpp:31-42]()

## Coverage of Test Cases

The following categories of visual tests are implemented in `test_libgpu.cpp`:

### 1. Primitive Rendering
*   `draw_ft4`: Textured 4-point polygons, including colored modulation.
*   `draw_gt4`: Gouraud shaded textured polygons.
*   `draw_lines`: Validation of `LINE_F2`, `LINE_G2`, and multi-segment lines.
*   `fnt_print`: Validation of the `libgpu` BIOS font system.

### 2. Transparency & Blending
*   `alpha_blend`: Tests the four Semi-Transparency (ABR) modes (0.5B+0.5F, 1.0B+1.0F, 1.0B-1.0F, 1.0B+0.25F).
*   `abr_untextured`: Specifically tests blending on primitives without textures.

### 3. Dithering
*   `dithering_flat_blending_on`: Ensures the 4x4 dither matrix is applied correctly when blending is active.
*   `dithering_drawenv_disabled`: Verifies that the `dtd` flag in `DRAWENV` correctly toggles the dither logic in the fragment shader.

### 4. Texture Windowing & UVs
*   `texture_window_tiling`: Tests `GP0(E2h)` masking logic for repeating textures within a specific VRAM area.
*   `texture_window_offset`: Validates non-zero offsets in the texture window.
*   `flipped_uv`: Tests negative width/height in `setUVWH` which should result in mirrored textures.

### 5. VRAM Operations
*   `move_image`: Tests internal VRAM-to-VRAM copies.
*   `move_image_overlap`: Critical test for source/destination overlaps, ensuring the backend handles the copy order as a real PS1 GPU would.

**Sources:** [psyz/tests/test_libgpu.cpp:157-228](), [psyz/src/platform/sdl3_gl.c:133-146](), [psyz/tests/expected/alpha_blend.png:1-10]()

## Code Entity Mapping

The following diagram bridges the test assertions to the specific implementation details in the OpenGL renderer.

**Test-to-Renderer Entity Mapping**
```mermaid
classDiagram
    class AssertFrame {
        +Psyz_VideoAllocCapturedFrame()
        +img_eq(tolerance)
        +stb_load(golden_png)
    }
    class FragmentShader {
        +ditherMatrix
        +applyDither()
        +resolveTexel()
        +rgb5551ToU16()
    }
    class DrawEnv {
        +uint dither_flag
        +uvec4 texWindow
        +ivec2 drawOffset
    }

    AssertFrame ..> FragmentShader : Validates Output of
    FragmentShader --> DrawEnv : Reads uniform
    FragmentShader : "Matches PS1 logic: (tex5 * col8) >> 7"
```
**Sources:** [psyz/src/platform/sdl3_gl.c:40-101](), [psyz/src/platform/sdl3_gl.c:103-186](), [psyz/tests/test_libgpu.cpp:97-121]()

---

# Page: SPU & CD Audio Tests

# SPU & CD Audio Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/vs_srv.c](decomp/src/libsnd/vs_srv.c)
- [psyz/include/libcd.h](psyz/include/libcd.h)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/psyz/libcd.c](psyz/src/psyz/libcd.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/src/psyz/spu_gauss.h](psyz/src/psyz/spu_gauss.h)
- [psyz/tests/expected/spu/loop_t0.test.pcm](psyz/tests/expected/spu/loop_t0.test.pcm)
- [psyz/tests/expected/spu/loop_t1.test.pcm](psyz/tests/expected/spu/loop_t1.test.pcm)
- [psyz/tests/expected/spu/sine.test.pcm](psyz/tests/expected/spu/sine.test.pcm)
- [psyz/tests/expected/spu/sine_high.test.pcm](psyz/tests/expected/spu/sine_high.test.pcm)
- [psyz/tests/expected/spu/sine_low.test.pcm](psyz/tests/expected/spu/sine_low.test.pcm)
- [psyz/tests/expected/spu/square.test.pcm](psyz/tests/expected/spu/square.test.pcm)
- [psyz/tests/expected/spu/triangle.test.pcm](psyz/tests/expected/spu/triangle.test.pcm)
- [psyz/tests/test_libcd.cpp](psyz/tests/test_libcd.cpp)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



This page details the testing infrastructure for the SPU (Sound Processing Unit) and CD-ROM audio emulation within PSY-Z. It covers golden PCM capture comparisons, validation of SPU ADPCM decoding and ADSR envelope behavior, memory wrapping tests, and CD-ROM functionality including CUE parsing, XA decoding, and BCD addressing.

## SPU Test Framework

The SPU test framework uses GoogleTest to validate the `psyz_spu` implementation. Key aspects include:

*   **Golden PCM Captures**: Pre-recorded PCM data for various waveforms (triangle, square, sine, loop_t0/t1) are used as ground truth. The `spu_Test::ComparePcm` function [psyz/tests/test_libspu.cpp:240-266]() reads these golden files and compares them against samples generated by the PSY-Z SPU emulator.
*   **Sample Tolerance Comparison**: The `SampleTolerance` class [psyz/tests/test_libspu.cpp:210-238]() allows for flexible comparison of PCM samples, accounting for minor floating-point inaccuracies or slight differences in interpolation. It tracks the maximum absolute difference and the number of samples exceeding a given threshold.
*   **Gaussian Accuracy Validation**: The SPU uses Gaussian interpolation for sample rate conversion. Tests verify the accuracy of the `spu_gauss_tbl` [psyz/src/psyz/spu_gauss.h]() and its application during sample generation.
*   **ADSR Timing Verification**: The ADSR (Attack, Decay, Sustain, Release) envelope is a critical part of SPU voice modulation. Tests monitor the `spustat` register's bit-11 [psyz/src/psyz/psyz_spu.c:593]() (which indicates the envelope state) to ensure correct transitions between ADSR phases.
*   **Memory Wrapping Tests**: SPU RAM access, including `Psyz_SpuMemWrite` [psyz/src/psyz/psyz_spu.c:196-205](), `Psyz_SpuMemRead` [psyz/src/psyz/psyz_spu.c:185-194](), `Psyz_SpuFifoWrite` [psyz/src/psyz/psyz_spu.c:170-178](), and `Psyz_SpuFifoWriteBulk` [psyz/src/psyz/psyz_spu.c:180-183](), is tested for correct wrapping behavior at the `PSYZ_SPU_RAM_SIZE` boundary [psyz/tests/test_libspu.cpp:62-76]().

### SPU Test Workflow

The SPU tests are implemented in `psyz/tests/test_libspu.cpp`.

```mermaid
graph TD
    A[test_libspu.cpp] --> B{SPU_Test::SetUp}
    B --> C[Psyz_SpuInit()]
    B --> D[Psyz_SpuReset(0)]

    subgraph SPU Memory & Register Tests
        E[SetTransferAddrMasksToRamRange] --> F[Psyz_SpuSetTransferAddr]
        E --> G[Psyz_SpuGetTransferAddr]
        H[MemWriteAndReadByteForByte] --> I[Psyz_SpuMemWrite]
        H --> J[Psyz_SpuMemRead]
        K[MemReadWriteWrapsAtRamRange] --> I
        K --> J
        L[FifoWrite] --> M[Psyz_SpuFifoWrite]
        L --> G
        N[RegWriteXferFifoDepositsAndAdvances] --> O[Psyz_SpuWrite(0x1A8)]
        O --> P[Psyz_SpuGetRam]
    end

    subgraph SPU Audio Generation Tests
        Q[GenerateWaveform] --> R[Psyz_SpuMemWrite]
        Q --> S[Psyz_SpuWrite (SPU Registers)]
        Q --> T[Psyz_SpuPullSamples]
        T --> U[SampleTolerance::Compare]
        U --> V{Golden PCM Files}
        V -- triangle.test.pcm --> W[Expected Triangle Waveform]
        V -- square.test.pcm --> X[Expected Square Waveform]
        V -- sine.test.pcm --> Y[Expected Sine Waveform]
        V -- loop_t0.test.pcm --> Z[Expected Loop T0 Waveform]
        V -- loop_t1.test.pcm --> AA[Expected Loop T1 Waveform]
    end

    subgraph ADSR & Voice State Tests
        AB[TestAdsrTiming] --> AC[Psyz_SpuWrite (ADSR regs)]
        AC --> AD[Psyz_SpuPullSamples]
        AD --> AE[Check spustat bit 11]
    end
```
Diagram: SPU Test Workflow
Sources:
- [psyz/tests/test_libspu.cpp:12-17]()
- [psyz/tests/test_libspu.cpp:20-23]()
- [psyz/tests/test_libspu.cpp:43-50]()
- [psyz/tests/test_libspu.cpp:62-76]()
- [psyz/tests/test_libspu.cpp:78-87]()
- [psyz/tests/test_libspu.cpp:109-115]()
- [psyz/tests/test_libspu.cpp:240-266]()
- [psyz/tests/test_libspu.cpp:210-238]()
- [psyz/tests/expected/spu/triangle.test.pcm]()
- [psyz/tests/expected/spu/square.test.pcm]()
- [psyz/tests/expected/spu/sine.test.pcm]()
- [psyz/tests/expected/spu/loop_t0.test.pcm]()
- [psyz/tests/expected/spu/loop_t1.test.pcm]()
- [psyz/src/psyz/psyz_spu.c:593]()
- [psyz/src/psyz/psyz_spu.c:196-205]()
- [psyz/src/psyz/psyz_spu.c:185-194]()
- [psyz/src/psyz/psyz_spu.c:170-178]()
- [psyz/src/psyz/psyz_spu.c:180-183]()

### SPU ADPCM Decoding

The core of SPU audio generation is ADPCM decoding, handled by `spu_adpcm_decode_block` [psyz/src/psyz/psyz_spu.c:41-72](). This function takes a 16-byte ADPCM block and decodes it into 28 16-bit samples, updating historical samples (`hist1`, `hist2`) for prediction.

```mermaid
graph TD
    A[ADPCM Block (16 bytes)] --> B{Block[0]: Shift & Filter}
    B --> C{Block[1]: Flags}
    B --> D{Block[2..15]: 14 bytes of 4-bit nibbles}

    D --> E[Loop 14 times for 28 samples]
    E --> F[Extract 4-bit nibble]
    F --> G[Sign-extend nibble (sign4)]
    G --> H[Calculate sample: t * (1 << shift) + (prev * f0) / 64 + (prev2 * f1) / 64]
    H --> I[Clamp to 16-bit (clamp16)]
    I --> J[Store in out[] array]
    I --> K[Update prev, prev2 history]

    K --> E
    E --> L[Output: 28 short samples]
    C --> M[Output: block_flags]
    K --> N[Output: updated hist1, hist2]
```
Diagram: ADPCM Block Decoding
Sources:
- [psyz/src/psyz/psyz_spu.c:41-72]()
- [psyz/src/psyz/psyz_spu.c:34]()
- [psyz/src/psyz/psyz_spu.c:18-24]()

### SPU ADSR Envelope State Machine

The ADSR envelope is managed by a state machine within each `VoiceState` [psyz/src/psyz/psyz_spu.c:88-108](). The `AdsrState` enum [psyz/src/psyz/psyz_spu.c:75-80]() defines the phases: Attack, Decay, Sustain, Release, and Off. Transitions are triggered by key-on/key-off events and envelope counter thresholds.

```mermaid
stateDiagram-v2
    [*] --> ADSR_OFF: Initial State
    ADSR_OFF --> ADSR_ATTACK: Key-On (Psyz_SpuKeyOn)
    ADSR_ATTACK --> ADSR_DECAY: Attack Rate Reached
    ADSR_DECAY --> ADSR_SUSTAIN: Decay Rate Reached
    ADSR_SUSTAIN --> ADSR_RELEASE: Key-Off (Psyz_SpuKeyOff)
    ADSR_RELEASE --> ADSR_OFF: Release Rate Reached
```
Diagram: ADSR State Machine
Sources:
- [psyz/src/psyz/psyz_spu.c:75-80]()
- [psyz/src/psyz/psyz_spu.c:88-108]()
- [psyz/src/psyz/psyz_spu.c:207-219]()
- [psyz/src/psyz/psyz_spu.c:221-227]()

## CD Audio Tests

The CD audio tests, located in `psyz/tests/test_libcd.cpp`, focus on validating the `libcd` emulation, particularly its interaction with CUE/BIN images and CD-DA/XA audio.

*   **CUE Parsing**: Tests verify that `parse_cue_file` [psyz/src/psyz/libcd.c:195-300]() correctly interprets CUE sheet syntax, extracts track information (`TrackEntry` [psyz/src/psyz/libcd.c:26-34]()), and resolves file paths. This includes handling single-BIN and multi-BIN CUE sheets.
*   **XA Decoding**: While not explicitly tested in `test_libcd.cpp` for audio output, the `libcd` layer is responsible for providing XA ADPCM data to the SPU. The `CdlSetfilter` command [psyz/include/libcd.h:50]() and `CdlFILTER` structure [psyz/include/libcd.h:198-202]() are part of this pipeline.
*   **BCD Addressing**: The CD-ROM system uses BCD (Binary-Coded Decimal) for minute, second, and sector addressing. Tests confirm that commands like `CdlGetTN` [psyz/include/libcd.h:83]() and `CdlGetTD` [psyz/include/libcd.h:88]() return correct BCD values for track numbers and time codes [psyz/tests/test_libcd.cpp:148-185]().
*   **CD Control Commands**: Various `CdControl` [psyz/src/psyz/libcd.c:90]() commands are tested for their expected behavior and return values, including `CdlNop` [psyz/include/libcd.h:33](), `CdlGetTN` [psyz/include/libcd.h:83](), and `CdlGetTD` [psyz/include/libcd.h:88]().

### CD-ROM Test Workflow

The `LibCdTest` class [psyz/tests/test_libcd.cpp:44-68]() sets up temporary directories and CUE/BIN files for each test case.

```mermaid
graph TD
    A[LibCdTest::SetUp] --> B[Create Temp Directory]
    B --> C[Psyz_CdSetDiskPath(nullptr)]
    B --> D[Psyz_CdShellOpen(0)]

    subgraph CUE/BIN Setup
        E[load_cue_single] --> F[make_blob (disc.bin)]
        E --> G[write_text (disc.cue)]
        G --> H[Psyz_CdSetDiskPath(disc.cue)]
        H --> I[Psyz_CdShellOpen(0)]
        J[load_cue_multi] --> K[make_blob (data.bin)]
        J --> L[make_blob (audioXX.bin)]
        J --> M[write_text (multi.cue)]
        M --> H
    end

    subgraph CD Control Command Tests
        N[single_data_track_matches_real_hardware] --> O[CdControlB(CdlNop)]
        O --> P[Verify CdlStatStandby]
        N --> Q[CdControlB(CdlGetTN)]
        Q --> R[Verify Track Numbers (BCD)]
        N --> S[CdControlB(CdlGetTD)]
        S --> T[Verify Track Times (BCD)]
        N --> U[CdSync(1)]
        U --> V[Verify Sync Response]
    end

    subgraph Multi-Track & BCD Tests
        W[data_plus_one_audio] --> Q
        W --> S
        X[multi_audio_six_tracks] --> Q
        X --> S
    end

    Y[LibCdTest::TearDown] --> Z[Psyz_CdSetDiskPath(nullptr)]
    Z --> AA[Psyz_CdShellOpen(0)]
    AA --> AB[Remove Temp Files/Dir]
```
Diagram: CD-ROM Test Workflow
Sources:
- [psyz/tests/test_libcd.cpp:44-68]()
- [psyz/tests/test_libcd.cpp:72-95]()
- [psyz/tests/test_libcd.cpp:98-128]()
- [psyz/tests/test_libcd.cpp:132-185]()
- [psyz/tests/test_libcd.cpp:187-218]()
- [psyz/tests/test_libcd.cpp:220-250]()
- [psyz/src/psyz/libcd.c:195-300]()
- [psyz/src/psyz/libcd.c:26-34]()
- [psyz/include/libcd.h:50]()
- [psyz/include/libcd.h:198-202]()
- [psyz/include/libcd.h:83]()
- [psyz/include/libcd.h:88]()
- [psyz/include/libcd.h:33]()
- [psyz/src/psyz/libcd.c:90]()

Sources:
- [psyz/src/psyz/libcd.c:195-300]()
- [psyz/src/psyz/libcd.c:26-34]()
- [psyz/src/psyz/libcd.c:90]()
- [psyz/src/psyz/psyz_spu.c:593]()
- [psyz/src/psyz/psyz_spu.c:170-178]()
- [psyz/src/psyz/psyz_spu.c:180-183]()
- [psyz/src/psyz/psyz_spu.c:185-194]()
- [psyz/src/psyz/psyz_spu.c:196-205]()
- [psyz/src/psyz/psyz_spu.c:207-219]()
- [psyz/src/psyz/psyz_spu.c:221-227]()
- [psyz/src/psyz/psyz_spu.c:34]()
- [psyz/src/psyz/psyz_spu.c:41-72]()
- [psyz/src/psyz/psyz_spu.c:75-80]()
- [psyz/src/psyz/psyz_spu.c:88-108]()
- [psyz/src/psyz/spu_gauss.h]()
- [psyz/tests/expected/spu/loop_t0.test.pcm]()
- [psyz/tests/expected/spu/loop_t1.test.pcm]()
- [psyz/tests/expected/spu/sine.test.pcm]()
- [psyz/tests/expected/spu/square.test.pcm]()
- [psyz/tests/expected/spu/triangle.test.pcm]()
- [psyz/tests/test_libcd.cpp:132-185]()
- [psyz/tests/test_libcd.cpp:187-218]()
- [psyz/tests/test_libcd.cpp:210-238]()
- [psyz/tests/test_libcd.cpp:220-250]()
- [psyz/tests/test_libcd.cpp:240-266]()
- [psyz/tests/test_libcd.cpp:44-68]()
- [psyz/tests/test_libcd.cpp:62-76]()
- [psyz/tests/test_libcd.cpp:72-95]()
- [psyz/tests/test_libcd.cpp:98-128]()
- [psyz/tests/test_libspu.cpp:12-17]()
- [psyz/tests/test_libspu.cpp:20-23]()
- [psyz/tests/test_libspu.cpp:43-50]()
- [psyz/tests/test_libspu.cpp:62-76]()
- [psyz/tests/test_libspu.cpp:78-87]()
- [psyz/tests/test_libspu.cpp:109-115]()
- [psyz/include/libcd.h:198-202]()
- [psyz/include/libcd.h:33]()
- [psyz/include/libcd.h:50]()
- [psyz/include/libcd.h:83]()
- [psyz/include/libcd.h:88]()

---

# Page: CI/CD Pipeline & PSP Emulator Testing

# CI/CD Pipeline & PSP Emulator Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/linter.yaml](.github/workflows/linter.yaml)
- [Makefile](Makefile)
- [decomp/sdk/Makefile](decomp/sdk/Makefile)
- [decomp/src/libsnd/sscres.c](decomp/src/libsnd/sscres.c)
- [decomp/src/libsnd/ssopenp.c](decomp/src/libsnd/ssopenp.c)
- [psyz/src/platform/glad.c](psyz/src/platform/glad.c)
- [psyz/tests/CMakeLists.txt](psyz/tests/CMakeLists.txt)
- [psyz/tests/expected/draw_lines.psp.png](psyz/tests/expected/draw_lines.psp.png)
- [psyz/tests/target/runner_psp.py](psyz/tests/target/runner_psp.py)
- [psyz/tests/target/target_psp.cpp](psyz/tests/target/target_psp.cpp)

</details>



This page documents the Continuous Integration/Continuous Deployment (CI/CD) pipeline for the PSY-Z project, focusing on the GitHub Actions workflows. It details the various build and test jobs across different operating systems (Linux, Windows, macOS) and specifically covers the PlayStation Portable (PSP) emulator testing setup, including dependency installation, artifact management, and the distinction between emulator and hardware testing. It also briefly touches upon the code linter workflow.

## GitHub Actions Workflows

The PSY-Z project utilizes GitHub Actions to automate the build, test, and linting processes. These workflows are defined in the `.github/workflows/` directory.

### Build and Test Workflow (`build.yaml`)

The `build.yaml` workflow [./github/workflows/build.yaml:1-142]() is triggered on `push` to the `main` branch, `pull_request` events, and `workflow_dispatch` (manual trigger). It consists of several jobs, each targeting a different platform or configuration.

#### Common Steps

All `build-and-test` jobs share some common steps:
1.  **Clone repo**: Uses `actions/checkout@v4` to clone the repository, including submodules [./github/workflows/build.yaml:25-27](), [./github/workflows/build.yaml:53-55](), [./github/workflows/build.yaml:75-77](), [./github/workflows/build.yaml:103-105]().
2.  **Upload test failure artifacts**: If a test job fails (`if: failure()`), it uploads any `*.actual.png` files found in `psyz/tests/expected/` as artifacts [./github/workflows/build.yaml:31-37](), [./github/workflows/build.yaml:63-68](), [./github/workflows/build.yaml:87-91](), [./github/workflows/build.yaml:136-141](). These `*.actual.png` files are generated by visual regression tests when the rendered output does not match the expected golden image. This helps in debugging visual discrepancies.

#### Linux Job (`build-and-test`)

This job runs on `ubuntu-latest` [./github/workflows/build.yaml:15]().

1.  **Install requirements**: Installs essential build tools (`build-essential`, `cmake`, `ninja-build`), SDL2 development libraries (`libsdl2-dev`, `libxtst-dev`), and `mesa-vulkan-drivers` [./github/workflows/build.yaml:20-23](). The `mesa-vulkan-drivers` are crucial for the `sdl3_gpu` backend to function correctly in a headless CI environment.
2.  **Test PsyZ**: Navigates to the `psyz/` directory and executes `make test` [./github/workflows/build.yaml:28-30](). This command builds the `psyz` library and runs the GoogleTest suite.

#### Windows Job (`build-and-test-windows`)

This job runs on `windows-latest` [./github/workflows/build.yaml:40]() and uses a `strategy` matrix to test with both MSVC and ClangCl compilers [./github/workflows/build.yaml:45-51]().

1.  **Test PsyZ on Windows**: Executes either `test.bat` (for MSVC) or `test-clang.bat` (for ClangCl) from the `psyz/` directory [./github/workflows/build.yaml:56-62]().
    *   The `GTEST_FILTER` environment variable is set to `"-gpu_Test.*:dither_Test.*"` [./github/workflows/build.yaml:61](). This excludes specific GPU and dithering tests, likely due to platform-specific rendering differences or known issues in the CI environment.
    *   The `psyz/tests/CMakeLists.txt` [psyz/tests/CMakeLists.txt:39-42]() explicitly forces GoogleTest to use dynamic runtime libraries and sets `CMAKE_MSVC_RUNTIME_LIBRARY` for Windows builds.

#### macOS Job (`build-and-test-macos`)

This job runs on `macos-latest` [./github/workflows/build.yaml:70]().

1.  **Install requirements**: Uses Homebrew (`brew`) to install `cmake`, `ninja`, and `sdl2` [./github/workflows/build.yaml:74]().
2.  **Test PsyZ**: Navigates to the `psyz/` directory and executes `make test` [./github/workflows/build.yaml:82-84]().

#### PSP Job (`build-and-test-psp`)

This job runs on `ubuntu-26.04` [./github/workflows/build.yaml:93]() and is dedicated to testing PSY-Z on the PSP platform, primarily through the PPSSPP emulator.

1.  **Install requirements**: Installs various libraries required for PPSSPPHeadless, including `cmake`, `ninja-build`, `zstd`, `libsnappy1v5`, `libglew2.2`, `libzip5`, `libpng16-16`, `libsdl2-ttf-2.0-0`, `libsdl2-2.0-0`, `libopengl0`, `libminiupnpc21`, and `libzstd1` [./github/workflows/build.yaml:98-102]().
2.  **Install PSP toolchain**: Downloads and extracts the `pspdev` toolchain from GitHub releases, setting `PSPDEV` and adding its `bin` directory to `PATH` [./github/workflows/build.yaml:107-113](). This toolchain is essential for cross-compiling PSY-Z for the PSP.
3.  **Install PPSSPPHeadless**:
    *   Downloads the `ppsspp` package (`ppsspp-1.20.4-4-x86_64.pkg.tar.zst`) from the Arch Linux archive [./github/workflows/build.yaml:116]().
    *   Extracts the `PPSSPPHeadless` executable from the downloaded package into a local directory [./github/workflows/build.yaml:117-118]().
    *   Creates a symbolic link for `libGLEW.so.2.3` pointing to `libGLEW.so.2.2` [./github/workflows/build.yaml:119-120](). This is a common workaround for PPSSPP's dependency on a specific GLEW version that might not be directly available on the system.
    *   Adds the directory containing `PPSSPPHeadless` to `PATH` [./github/workflows/build.yaml:121]().
    *   Performs `ldd` and `--help` checks to ensure `PPSSPPHeadless` is correctly installed and executable [./github/workflows/build.yaml:122-131]().
4.  **Test PsyZ on PSP**: Navigates to the `psyz/` directory and executes `make test-psp-emu` [./github/workflows/build.yaml:132-134](). This command builds the PSP test executable and runs it using the installed `PPSSPPHeadless` emulator.

#### PSP Testing Mechanism

The PSP testing relies on a Python script `runner_psp.py` [psyz/tests/target/runner_psp.py:1-219]() to orchestrate the execution of the PSP test suite.

*   **`make test-psp-emu`**: This Makefile target (not explicitly shown in provided `Makefile` but implied by `build.yaml`) compiles the PSY-Z test suite for PSP and then invokes `runner_psp.py emu` [psyz/tests/target/runner_psp.py:58-84]().
    *   The `runner_psp.py` script locates the `PPSSPPHeadless` executable (defaulting to `PPSSPPHeadless` or using the `PPSSPP` environment variable) and the compiled PSP ELF (`psyz_tests_psp`) [psyz/tests/target/runner_psp.py:59-61]().
    *   It then runs `PPSSPPHeadless` with specific arguments: `--timeout`, `-l` (full logs), and `-r .` (mount current directory as `host0:/`) [psyz/tests/target/runner_psp.py:71-73]().
    *   The script captures `stdout` from PPSSPP, filtering for lines starting with `"I stdout: "` [psyz/tests/target/runner_psp.py:77-78]().
    *   Testing continues until the `PSYZ_TESTS_DONE` sentinel string is found in the output or a timeout occurs [psyz/tests/target/runner_psp.py:27](), [psyz/tests/target/runner_psp.py:79]().
    *   The `target_psp.cpp` file [psyz/tests/target/target_psp.cpp:1-23]() defines `target_puts` and `target_report` functions. `target_report` prints the `PSYZ_TESTS_DONE` sentinel along with test results [psyz/tests/target/target_psp.cpp:18-22]().
    *   `target_setup` [psyz/tests/target/target_psp.cpp:13-16]() sets the video aspect mode to `PSYZ_ASPECT_SQUARE` and excludes `spu_Test` from the PSP test run, indicating that SPU tests are not run on PSP.

*   **`make test-psp-hw`**: This target (also implied) would invoke `runner_psp.py hw` [psyz/tests/target/runner_psp.py:86-99]().
    *   This mode is designed for testing on real PSP hardware using `pspsh` and `usbhostfs_pc` [psyz/tests/target/runner_psp.py:92-95]().
    *   It requires the test executable to be compiled as a PRX (`psyz_tests_psp.prx`) [psyz/tests/target/runner_psp.py:86-87]().
    *   The `usbhostfs` context manager [psyz/tests/target/runner_psp.py:101-127]() ensures `usbhostfs_pc` is running, either by finding an existing instance or starting a new one.
    *   The `pspsh` function [psyz/tests/target/runner_psp.py:139-185]() uses `pty.fork()` to interact with `pspsh` in a pseudo-terminal, allowing it to `ldstart` the PRX and capture its output.

#### PSP Test Compilation (`psyz/tests/CMakeLists.txt`)

The `psyz/tests/CMakeLists.txt` handles the PSP-specific compilation:
*   If `PLATFORM_PSP` is true, `PSYZ_TEST_USE_COMPAT` is set to `ON` [psyz/tests/CMakeLists.txt:15-16]().
*   The `target/target_psp.cpp` file is added to the source list [psyz/tests/CMakeLists.txt:17]().
*   If `IS_PPSSPP_EMU` is defined, a preprocessor definition `IS_PPSSPP_EMU=1` is added [psyz/tests/CMakeLists.txt:23-25]().
*   The executable is named `psyz_tests_psp` [psyz/tests/CMakeLists.txt:31-33]().
*   The `psyz_title` CMake function is used to set the title for the PSP executable [psyz/tests/CMakeLists.txt:29]().

```mermaid
graph TD
    subgraph GitHub Actions
        A[Push/PR to main] --> B(build.yaml workflow)
    end

    subgraph build.yaml Jobs
        B --> J1(build-and-test: Linux)
        B --> J2(build-and-test-windows: Windows)
        B --> J3(build-and-test-macos: macOS)
        B --> J4(build-and-test-psp: PSP)
    end

    subgraph Linux Job
        J1 --> L1(Install build-essential, cmake, ninja, sdl2, mesa-vulkan-drivers)
        L1 --> L2(make test)
        L2 -- Failure --> L3(Upload *.actual.png artifacts)
    end

    subgraph Windows Job
        J2 --> W1(Test with MSVC)
        J2 --> W2(Test with ClangCl)
        W1 -- Failure --> W3(Upload *.actual.png artifacts)
        W2 -- Failure --> W3
        W1, W2 -- Excludes --> W4(GTEST_FILTER: -gpu_Test.*:dither_Test.*)
    end

    subgraph macOS Job
        J3 --> M1(brew install cmake, ninja, sdl2)
        M1 --> M2(make test)
        M2 -- Failure --> M3(Upload *.actual.png artifacts)
    end

    subgraph PSP Job
        J4 --> P1(Install cmake, ninja, zstd, libglew, libsdl2, etc.)
        P1 --> P2(Install pspdev toolchain)
        P2 --> P3(Install PPSSPPHeadless: download, extract, symlink libGLEW)
        P3 --> P4(make test-psp-emu)
        P4 -- Invokes --> P5(runner_psp.py emu)
        P5 -- Runs --> P6(PPSSPPHeadless psyz_tests_psp)
        P6 -- Output --> P7(Capture stdout, look for PSYZ_TESTS_DONE)
        P7 -- Failure --> P8(Upload *.actual.png artifacts)
    end

    subgraph PSP Test Suite (psyz/tests)
        P4 --> C1(CMakeLists.txt: PLATFORM_PSP, IS_PPSSPP_EMU)
        C1 --> C2(Compile psyz_tests_psp)
        C2 --> C3(target_psp.cpp: Psyz_VideoSetAspectMode, AddTestExclude("spu_Test."), PSYZ_TESTS_DONE sentinel)
    end

    subgraph PSP Hardware Testing (Conceptual)
        P4_HW(make test-psp-hw) -- Invokes --> P5_HW(runner_psp.py hw)
        P5_HW -- Requires --> P6_HW(usbhostfs_pc)
        P5_HW -- Runs --> P7_HW(pspsh ldstart psyz_tests_psp.prx)
    end
```
**Diagram 1: Build and Test Workflow Overview**
Sources:
- [./github/workflows/build.yaml:1-142]()
- [psyz/tests/CMakeLists.txt:15-33]()
- [psyz/tests/target/runner_psp.py:58-84]()
- [psyz/tests/target/runner_psp.py:86-99]()
- [psyz/tests/target/runner_psp.py:139-185]()
- [psyz/tests/target/target_psp.cpp:13-22]()

### Linter Workflow (`linter.yaml`)

The `linter.yaml` workflow [./github/workflows/linter.yaml:1-20]() is triggered on `push`, `pull_request`, and `workflow_dispatch`.

1.  **Clone main repo**: Clones the repository without submodules [./github/workflows/linter.yaml:12-14]().
2.  **Format code**: Executes `make format` [./github/workflows/linter.yaml:16-17](). This command runs code formatters (likely `clang-format`) across the `decomp`, `psyz`, and `samples` directories [Makefile:10-12]().
3.  **Check for pending changes**: Runs `git diff --exit-code` [./github/workflows/linter.yaml:19-20](). If `make format` modified any files, `git diff` will exit with a non-zero status, causing the job to fail. This ensures that all committed code adheres to the project's formatting standards.

```mermaid
graph TD
    subgraph GitHub Actions
        A[Push/PR to main] --> B(linter.yaml workflow)
    end

    subgraph linter.yaml Job
        B --> L1(Clone repo)
        L1 --> L2(make format)
        L2 -- Formats --> L3(decomp/, psyz/, samples/ directories)
        L2 --> L4(git diff --exit-code)
        L4 -- No changes --> L5(Success)
        L4 -- Changes detected --> L6(Failure: Code not formatted)
    end
```
**Diagram 2: Linter Workflow Overview**
Sources:
- [./github/workflows/linter.yaml:1-20]()
- [Makefile:10-12]()

## Dependency Installation Details

### `mesa-vulkan-drivers`

On Linux, `mesa-vulkan-drivers` are installed [./github/workflows/build.yaml:23]() to provide a software implementation of Vulkan. This is crucial for the `sdl3_gpu` rendering backend, which can utilize Vulkan, especially in headless CI environments where a physical GPU might not be available or configured. Without these drivers, GPU-accelerated tests might fail or fall back to less performant software rendering paths.

### `sdl2`

SDL2 development libraries (`libsdl2-dev` on Linux [./github/workflows/build.yaml:22](), `sdl2` via Homebrew on macOS [./github/workflows/build.yaml:74]()) are installed as PSY-Z uses SDL3 for its desktop platform backend, including window management, input, and audio. The `glad.c` file [psyz/src/platform/glad.c:1-271]() is an OpenGL loader generated by GLAD, which is used by the `sdl3_gl` backend.

### `pspdev` Toolchain

The `pspdev` toolchain is a critical component for PSP development. The CI pipeline downloads a pre-built `pspdev` tarball and extracts it into the home directory [./github/workflows/build.yaml:107-113](). This provides the necessary cross-compilers (e.g., `psp-gcc`), linkers, and libraries to build PSP executables (`.elf` or `.prx` files). The `PSPDEV` environment variable and `PATH` modification ensure that CMake and Make can locate the toolchain.

### PPSSPPHeadless Setup

The `PPSSPPHeadless` emulator is used for automated PSP testing. The setup involves:
1.  **Downloading from Arch Linux Archive**: The specific version `ppsspp-1.20.4-4-x86_64.pkg.tar.zst` is downloaded [./github/workflows/build.yaml:116](). This ensures a consistent emulator version across CI runs.
2.  **Extraction**: Only the `PPSSPPHeadless` executable is extracted from the Arch package [./github/workflows/build.yaml:117-118]().
3.  **`libGLEW` Symlink**: A symbolic link is created from `/usr/lib/x86_64-linux-gnu/libGLEW.so.2.3` to `/usr/lib/x86_64-linux-gnu/libGLEW.so.2.2` [./github/workflows/build.yaml:119-120](). This addresses potential versioning issues where `PPSSPPHeadless` might be linked against a slightly different GLEW library version than what's available on the Ubuntu runner.
4.  **Path and Verification**: The directory containing `PPSSPPHeadless` is added to `PATH`, and `ldd` and `--help` commands are run to verify its integrity and executability [./github/workflows/build.yaml:121-131]().

## PSP Emulator vs. Hardware Testing

The `runner_psp.py` script [psyz/tests/target/runner_psp.py:1-219]() supports two modes for running PSP tests: `emu` and `hw`.

*   **`emu` (Emulator Testing)**: This is the primary mode used in the CI pipeline (`make test-psp-emu`). It executes the compiled PSP test suite (`psyz_tests_psp`) within the `PPSSPPHeadless` emulator [psyz/tests/target/runner_psp.py:58-84](). This mode is fast, reproducible, and suitable for automated CI.
*   **`hw` (Hardware Testing)**: This mode is designed for running tests on actual PSP hardware (`make test-psp-hw`). It leverages `pspsh` (PSP Shell) and `usbhostfs_pc` (USB Host File System for PC) [psyz/tests/target/runner_psp.py:86-99]().
    *   `usbhostfs_pc` acts as a server on the host PC, exposing a directory (typically the `tests` directory) to the PSP as `host0:/` [psyz/tests/target/runner_psp.py:68](), [psyz/tests/target/runner_psp.py:117-118]().
    *   `pspsh` is a command-line tool that connects to a PSP running PSPLink (a debugging and development tool). It can `ldstart` (load and start) PRX (PSP Relocatable eXecutable) files from the `host0:/` filesystem [psyz/tests/target/runner_psp.py:169]().
    *   This mode is valuable for verifying behavior that might differ between the emulator and real hardware, such as precise timing, specific hardware quirks, or performance characteristics. However, it's typically not integrated into automated CI due to the need for physical hardware.

The `psyz/tests/target/target_psp.cpp` file [psyz/tests/target/target_psp.cpp:1-23]() contains PSP-specific test setup. Notably, it calls `Psyz_VideoSetAspectMode(PSYZ_ASPECT_SQUARE)` [psyz/tests/target/target_psp.cpp:14]() to ensure consistent aspect ratio for visual tests and `testing::AddTestExclude("spu_Test.")` [psyz/tests/target/target_psp.cpp:15]() to skip SPU-related tests on PSP, possibly due to differences in SPU emulation or hardware behavior that are not yet fully reconciled or are outside the scope of current PSP testing.

## Artifact Capture

Upon test failure in any of the `build-and-test` jobs, the workflow attempts to upload `*.actual.png` files from the `psyz/tests/expected/` directory [./github/workflows/build.yaml:31-37](). These files are generated by the visual regression tests when the current rendering output does not match the expected "golden" image. Capturing these artifacts allows developers to inspect the visual differences directly from the GitHub Actions interface, aiding in debugging rendering issues. An example of a golden PNG is `psyz/tests/expected/draw_lines.psp.png` [psyz/tests/expected/draw_lines.psp.png:1-17]().

## Code Entity to System Name Mapping

```mermaid
graph TD
    subgraph GitHub Actions Workflows
        GA_BUILD_YAML[.github/workflows/build.yaml]
        GA_LINTER_YAML[.github/workflows/linter.yaml]
    end

    subgraph Build & Test Jobs
        JOB_LINUX[build-and-test (Linux)]
        JOB_WINDOWS[build-and-test-windows (Windows)]
        JOB_MACOS[build-and-test-macos (macOS)]
        JOB_PSP[build-and-test-psp (PSP)]
    end

    subgraph PSP Testing Components
        PSP_RUNNER[psyz/tests/target/runner_psp.py]
        PSP_TEST_CMAKE[psyz/tests/CMakeLists.txt]
        PSP_TARGET_CPP[psyz/tests/target/target_psp.cpp]
        PSP_EXECUTABLE[psyz_tests_psp]
        PPSSPP_HEADLESS[PPSSPPHeadless]
        PSPDEV_TOOLCHAIN[pspdev]
        USBHOSTFS_PC[usbhostfs_pc]
        PSPSH[pspsh]
    end

    subgraph Linter Components
        MAKEFILE[Makefile]
        GIT_DIFF[git diff --exit-code]
    end

    GA_BUILD_YAML --> JOB_LINUX
    GA_BUILD_YAML --> JOB_WINDOWS
    GA_BUILD_YAML --> JOB_MACOS
    GA_BUILD_YAML --> JOB_PSP

    JOB_LINUX -- "make test" --> MAKEFILE
    JOB_WINDOWS -- "test.bat / test-clang.bat" --> PSP_TEST_CMAKE
    JOB_MACOS -- "make test" --> MAKEFILE

    JOB_PSP -- "make test-psp-emu" --> PSP_RUNNER
    PSP_RUNNER -- "runs" --> PPSSPP_HEADLESS
    PPSSPP_HEADLESS -- "executes" --> PSP_EXECUTABLE
    PSP_EXECUTABLE -- "defined by" --> PSP_TEST_CMAKE
    PSP_EXECUTABLE -- "uses" --> PSP_TARGET_CPP

    PSP_RUNNER -- "hw mode uses" --> USBHOSTFS_PC
    PSP_RUNNER -- "hw mode uses" --> PSPSH

    GA_LINTER_YAML --> MAKEFILE -- "format target" --> GIT_DIFF
```
**Diagram 3: Code Entity to System Name Mapping**
Sources:
- [./github/workflows/build.yaml:1-142]()
- [./github/workflows/linter.yaml:1-20]()
- [psyz/tests/target/runner_psp.py:1-219]()
- [psyz/tests/CMakeLists.txt:1-62]()
- [psyz/tests/target/target_psp.cpp:1-23]()
- [Makefile:1-35]()

---

# Page: Sample Programs

# Sample Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/include/libtap.h](decomp/include/libtap.h)
- [psyz/cmake/title.cmake](psyz/cmake/title.cmake)
- [psyz/psxgen/Makefile](psyz/psxgen/Makefile)
- [psyz/psxgen/test.c](psyz/psxgen/test.c)
- [psyz/src/psyz/libgte_sw_sqrt.c](psyz/src/psyz/libgte_sw_sqrt.c)
- [psyz/tests/expected/drawenv_clear_vram.png](psyz/tests/expected/drawenv_clear_vram.png)
- [samples/Makefile](samples/Makefile)
- [samples/etc_card/CMakeLists.txt](samples/etc_card/CMakeLists.txt)
- [samples/etc_card/Makefile](samples/etc_card/Makefile)
- [samples/etc_card/card.c](samples/etc_card/card.c)
- [samples/etc_pads/CMakeLists.txt](samples/etc_pads/CMakeLists.txt)
- [samples/etc_pads/Makefile](samples/etc_pads/Makefile)
- [samples/etc_pads/pads.c](samples/etc_pads/pads.c)
- [samples/gpu_balls/CMakeLists.txt](samples/gpu_balls/CMakeLists.txt)
- [samples/gpu_balls/Makefile](samples/gpu_balls/Makefile)
- [samples/gpu_balls/balls.c](samples/gpu_balls/balls.c)
- [samples/gpu_balls/balltex.h](samples/gpu_balls/balltex.h)
- [samples/gpu_hello/CMakeLists.txt](samples/gpu_hello/CMakeLists.txt)
- [samples/gpu_hello/Makefile](samples/gpu_hello/Makefile)
- [samples/gpu_shapes/CMakeLists.txt](samples/gpu_shapes/CMakeLists.txt)
- [samples/gpu_shapes/Makefile](samples/gpu_shapes/Makefile)
- [samples/gpu_shapes/shapes.c](samples/gpu_shapes/shapes.c)
- [samples/gpu_transp/CMakeLists.txt](samples/gpu_transp/CMakeLists.txt)
- [samples/gpu_transp/Makefile](samples/gpu_transp/Makefile)
- [samples/gpu_transp/transp.c](samples/gpu_transp/transp.c)
- [samples/gs_cube/cube.c](samples/gs_cube/cube.c)
- [samples/gte_diffuse/CMakeLists.txt](samples/gte_diffuse/CMakeLists.txt)
- [samples/gte_diffuse/Makefile](samples/gte_diffuse/Makefile)
- [samples/gte_diffuse/balltex.h](samples/gte_diffuse/balltex.h)
- [samples/gte_diffuse/diffuse.c](samples/gte_diffuse/diffuse.c)
- [samples/imgui/main.cpp](samples/imgui/main.cpp)

</details>



The `samples/` directory contains a collection of programs designed to demonstrate the capabilities of PSY-Z while maintaining strict compatibility with original PlayStation 1 hardware. These samples serve as both functional examples for developers and integration tests for the PSY-Z emulation layer.

## Dual-Target Build System

A key feature of the PSY-Z sample suite is the ability to target both modern platforms (via CMake) and the original PS1 (via Makefile/nugget).

### CMake and Makefile Pattern
Each sample directory contains both a `CMakeLists.txt` for building with PSY-Z on Desktop/PSP and a `Makefile` that typically includes `nugget/psx.mk` for MIPS hardware builds.

*   **PSY-Z Build**: Uses `add_subdirectory(../../psyz build)` and links against the `psyz` target [samples/gpu_hello/CMakeLists.txt:7-9]().
*   **PS1 Build**: Uses standard PSY-Q or nugget toolchains to produce a `.EXE` or `.ISO`.

### The `psyz_title` Helper
The `psyz_title` function is a CMake utility used across all samples to set the user-visible name of the application. On SDL3, this sets the window title; on PSP, it sets the game title in the XMB [psyz/cmake/title.cmake:1-24]().

| Sample | Purpose | Key APIs Demonstrated |
| :--- | :--- | :--- |
| `gpu_hello` | Minimal graphics setup | `ResetGraph`, `PutDrawEnv`, `PutDispEnv` |
| `gpu_shapes` | Comprehensive primitive showcase | `POLY_F3`, `POLY_GT4`, `LINE_G2`, `TILE`, `SPRT` |
| `gpu_balls` | High-performance 2D sprites | `SPRT_16`, `LoadImage`, `AddPrim` |
| `gpu_transp` | Transparency and ABR modes | `SetSemiTrans`, `TPage` semi-transparency bits |
| `gs_cube` | High-level 3D scene management | `RotAverageNclip4`, `SetRotMatrix`, `AddPrim` |
| `gte_diffuse` | Math-heavy particle simulation | `RotTransPers`, `RotAverage4`, `addVector` |
| `etc_pads` | Input handling | `PadInit`, `PadRead` |
| `etc_card` | Memory Card I/O | `_card_read`, `_card_write`, `_bu_init` |
| `imgui` | PSY-Z Overlay integration | `Psyz_OverlayInit_SDL3GL`, `Psyz_VideoStats` |

---

## Graphics Samples

### GPU Shapes (`gpu_shapes`)
This sample iterates through every major `libgpu` primitive type, demonstrating flat shading, Gouraud shading, texturing, and tiling [samples/gpu_shapes/shapes.c:11-33](). It uses a double-buffered `DB` structure to manage `DRAWENV` and `DISPENV` [samples/gpu_shapes/shapes.c:35-40]().

### GS Cube (`gs_cube`)
Demonstrates 3D projection using the GTE. It defines a cube via vertices and indices [samples/gs_cube/cube.c:24-34]().
*   **Transformation**: Uses `RotMatrix` and `TransMatrix` to generate a world-space matrix [samples/gs_cube/cube.c:133-134]().
*   **Projection**: Uses `RotAverageNclip4` to perform rotation, translation, perspective projection, and back-face culling in a single call [samples/gs_cube/cube.c:53-58]().

### GTE Diffuse (`gte_diffuse`)
A complex math sample simulating particle diffusion.
*   **Data Flow**: SVECTORs (short vectors) are updated with velocity via `addVector` [samples/gte_diffuse/diffuse.c:134]() and then projected via `RotTransPers` [samples/gte_diffuse/diffuse.c:129]().
*   **Ambient Control**: Toggles semi-transparency (`Abe`) and primitive types (Sprites vs. Polygons) based on controller input [samples/gte_diffuse/diffuse.c:126-152]().

---

## System and Input Samples

### Input Polling (`etc_pads`)
Demonstrates the `libetc` pad interface. It uses `PadRead(0)` to poll the state of the first controller [samples/gte_diffuse/diffuse.c:219](). PSY-Z translates these calls into SDL3 game controller events or PSP `sceCtrl` inputs depending on the backend.

### Memory Card (`etc_card`)
Demonstrates filesystem operations on the virtualized `bu00:` and `bu10:` devices. It exercises the `libcard` retry logic and XOR checksum validation emulated in the PSY-Z core.

---

## PSY-Z Specific: ImGui Overlay
The `imgui` sample is unique as it is a C++ program that demonstrates the PSY-Z "Overlay" API. This allows developers to inject custom UI (like debug menus or VRAM viewers) into the PSY-Z rendering pipeline without modifying the original PS1 game code.

### Overlay Integration Flow
The sample bridges the standard `psx_main` entry point with SDL3/OpenGL hooks.

```mermaid
graph TD
    subgraph "Host Platform (SDL3/GL)"
        A["main()"] --> B["Psyz_OverlayInit_SDL3GL"]
        B --> C["Psyz_OverlayFrameCB"]
        C --> D["psx_main()"]
    end

    subgraph "PSY-Z Core"
        D --> E["Game Loop"]
        E --> F["Psyz_VideoFlush"]
        F --> G["imgui_frame() Callback"]
    end

    subgraph "ImGui Logic"
        G --> H["Psyz_VideoAllocCapturedFrame"]
        H --> I["Display VRAM Texture"]
        G --> J["Psyz_VideoStats"]
        J --> K["Display FPS/Frame Times"]
    end
```
**Sources**: [samples/imgui/main.cpp:133-140](), [samples/imgui/main.cpp:64-77](), [samples/imgui/main.cpp:24-42]()

---

## Technical Implementation Details

### VRAM and Frame Capture
Samples like `imgui` utilize `Psyz_VideoAllocCapturedFrame` to retrieve a pointer to the current emulated VRAM as an RGB888 buffer [samples/imgui/main.cpp:64](). This is used to render a "VRAM Preview" window within the application [samples/imgui/main.cpp:91-92]().

### GTE Software Fallback
While PSY-Z targets hardware acceleration, it includes a software GTE implementation for accuracy and math consistency. Functions like `SquareRoot0_impl` use a 192-entry lookup table (`SQRT`) and leading-zero counting to match the PS1 GTE's specific precision characteristics [psyz/src/psyz/libgte_sw_sqrt.c:31-65]().

```mermaid
graph LR
    subgraph "libgte.h API"
        A["SquareRoot0(a)"]
        B["SquareRoot12(a)"]
    end

    subgraph "Internal Math Logic"
        C["gte_leadingzerocount"]
        D["SQRT[192] Table"]
        E["Bit Shifting / Normalization"]
    end

    A --> C
    C --> E
    E --> D
    D --> F["Result"]
```
**Sources**: [psyz/src/psyz/libgte_sw_sqrt.c:10-29](), [psyz/src/psyz/libgte_sw_sqrt.c:31-65](), [psyz/src/psyz/libgte_sw_sqrt.c:67-101]()

---
**Sources**:
*   Project titles: [psyz/cmake/title.cmake:7-24]()
*   Graphics primitives: [samples/gpu_shapes/shapes.c:62-140]()
*   GTE Math: [samples/gte_diffuse/diffuse.c:126-152](), [psyz/src/psyz/libgte_sw_sqrt.c:31-65]()
*   Overlay API: [samples/imgui/main.cpp:133-140]()
*   Build system: [samples/gpu_hello/CMakeLists.txt:1-12](), [samples/gpu_shapes/CMakeLists.txt:1-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PORTING_GUIDE.md](PORTING_GUIDE.md)
- [README.md](README.md)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libgpu/sys.c](decomp/src/libgpu/sys.c)
- [decomp/src/libsnd/vs_srv.c](decomp/src/libsnd/vs_srv.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [psyz/include/libcd.h](psyz/include/libcd.h)
- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz.h](psyz/include/psyz.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/include/psyz/types.h](psyz/include/psyz/types.h)
- [psyz/include/psyz/video.h](psyz/include/psyz/video.h)
- [psyz/src/draw.h](psyz/src/draw.h)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/platform/sdl3_common.h](psyz/src/platform/sdl3_common.h)
- [psyz/src/platform/sdl3_gl.c](psyz/src/platform/sdl3_gl.c)
- [psyz/src/psyz/libcd.c](psyz/src/psyz/libcd.c)
- [psyz/src/psyz/libgpu.c](psyz/src/psyz/libgpu.c)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/tests/test_libcd.cpp](psyz/tests/test_libcd.cpp)
- [psyz/tests/test_libgpu.cpp](psyz/tests/test_libgpu.cpp)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts essential for understanding the PSY-Z project. It aims to bridge the gap between high-level PS1 emulation concepts and their concrete implementations within the PSY-Z codebase, providing code pointers to relevant files and functions.

## PSY-Z Core Concepts

### PSY-Q
The official Sony PlayStation 1 Software Development Kit (SDK). PSY-Z aims to be compatible with binaries compiled using PSY-Q, often through decompilation and re-implementation of its libraries.
Sources: [README.md](), [PORTING_GUIDE.md]()

### Psyz_ Prefix
A naming convention used for all public APIs within the PSY-Z framework. Functions with this prefix are guaranteed to be platform-agnostic and emulate PlayStation hardware characteristics. They decode hardware registers, manage state, and dispatch events to relevant subsystem backends.
Sources: [psyz/include/psyz.h:9-10]()

### Psyz_{subsystem} Prefix
A naming convention for APIs that implement the backend of a specific subsystem for the target platform. These represent the lowest layer of abstraction in PSY-Z, communicating directly with platform libraries or hardware. They are crucial for porting PSY-Z to new platforms.
Sources: [psyz/include/psyz.h:15-20]()

### Decompilation (decomp/)
The process of reverse-engineering original PSY-Q binaries to reproduce their source code. The `decomp/` directory in PSY-Z contains these decompiled sources, which are then integrated into the PSY-Z build system to ensure accurate behavior matching the original PS1 hardware.
Sources: [decomp/splat400.yaml:1-27](), [decomp/symbols.400.txt]()

## Graphics Subsystem

### VRAM (Video RAM)
The dedicated memory on the PlayStation's GPU used for storing textures, framebuffers, and CLUTs. In PSY-Z, VRAM is emulated differently depending on the rendering backend. For example, `sdl3_gl` uses FBOs (Framebuffer Objects) to represent VRAM.
Sources: [psyz/src/platform/sdl3_gl.c:153-164](), [psyz/src/platform/sdl3_common.h:62-80]()

### Ordering Table (OT)
A linked list of GPU primitives used by the PS1 GPU to draw objects in a specific order, typically for depth sorting. `OT_TYPE` is the data structure representing an entry in the ordering table.
Sources: [psyz/tests/test_libgpu.cpp:45-46](), [psyz/src/psyz/libgpu.c:20-21]()

### Primitive
A basic graphical element (e.g., triangle, quadrilateral, line, sprite) that the GPU can draw. PSY-Z emulates various PS1 primitive types like `POLY_F3`, `POLY_FT4`, `POLY_G4`, `POLY_GT4`, `LINE_G2`, `LINE_G3`, `LINE_G4`, `SPRT`, and `TILE`.
Sources: [psyz/tests/test_libgpu.cpp:53-63]()

### CLUT (Color Look-Up Table)
A palette of colors used for indexed textures. Instead of storing full RGB values for each texel, indexed textures store an index into the CLUT.
Sources: [psyz/src/platform/sdl3_gl.c:68-69](), [psyz/src/platform/sdl3_gl.c:162-164]()

### TPAGE (Texture Page)
A GPU register setting that defines the location and properties (e.g., color depth, semi-transparency mode) of the currently active texture in VRAM.
Sources: [psyz/src/platform/sdl3_gl.c:70-71](), [psyz/src/psyz/libgpu.c:95-96]()

### DR_ENV
A data structure used to define a GPU command packet, containing the command code and its parameters. These packets are enqueued and dispatched to the GPU.
Sources: [psyz/src/psyz/libgpu.c:139-140]()

### GPU Command FIFO
The First-In, First-Out buffer where GPU commands are queued before being processed. In PSY-Z, `GPU_Enqueue` adds commands to `queue_buf`, and `Psyz_GpuExeque` processes them.
Sources: [psyz/src/psyz/libgpu.c:52-53](), [psyz/src/psyz/libgpu.c:125-132]()

#### GPU Command Processing Flow
```mermaid
graph TD
    A[Game/PSY-Q API Calls] --> B{libgpu functions};
    B --> C[GPU_Enqueue(u_long p1, u_long p2)];
    C -- Adds commands to --> D[queue_buf];
    D -- If queue_buf full or explicit call --> E[Psyz_GpuExeque()];
    E -- Calls --> F[Draw_ResetBuffer()];
    E -- Calls --> G[DispatchPackets(queue_buf, queue_len)];
    G -- Processes individual commands --> H{GPU Command Handler};
    H -- e.g., 0xE1, 0xE2, 0x20-0x80 --> I[Draw_SetTexpageMode, Draw_SetTextureWindow, Draw_PushPrim];
    G -- Calls --> J[Draw_FlushBuffer()];
    J -- Calls --> K[Draw_ExequeSync()];
    K -- Renders to screen --> L[Platform Backend (e.g., sdl3_gl)];
    E -- Resets --> M[queue_len = 0];
```
Sources: [psyz/src/psyz/libgpu.c:125-187]()

### Dithering
A technique used to simulate more colors than are actually available by alternating pixels of different colors. PSY-Z supports dithering, which can be controlled via `Psyz_VideoSetDitheringMode`.
Sources: [psyz/include/psyz/video.h:70-73](), [psyz/src/platform/sdl3_gl.c:133-146]()

### Internal Resolution Scaling
A feature in PSY-Z that allows rendering 3D geometry at a higher resolution internally before downscaling to the display resolution. This improves visual quality by reducing aliasing.
Sources: [psyz/include/psyz/video.h:160-170]()

## Geometry Transformation Engine (GTE)

### GTE (Geometry Transformation Engine)
A coprocessor on the PlayStation CPU dedicated to high-speed 3D calculations, including matrix transformations, lighting, and clipping. PSY-Z provides an accurate software emulation of the GTE.
Sources: [psyz/include/libgte.h:9-11](), [psyz/src/psyz/libgte.c:7-17]()

### GTE Registers
The GTE operates on a set of internal registers, including vector registers (`V0`, `V1`, `V2`), color registers (`RGBC`, `RGB0`, `RGB1`, `RGB2`), screen coordinate registers (`SX0`, `SY0`, `SZ0`), accumulator registers (`MAC0`, `MAC1`, `MAC2`, `MAC3`), and control registers (`M`, `L1`, `L2`, `OFX`, `OFY`, `H`, `DQA`, `DQB`, `ZSF3`, `ZSF4`, `FLAG`).
Sources: [psyz/src/psyz/libgte.c:20-61]()

### FLAG Register
A GTE control register that stores status bits, including overflow and saturation flags for various operations. `FLAG_update_error` is a helper function to set the main error bit if any specific error flag is active.
Sources: [psyz/src/psyz/libgte.c:61](), [psyz/src/psyz/libgte.c:66-94]()

### Fixed-Point Arithmetic
The GTE primarily uses fixed-point numbers (e.g., 12-bit fraction) for its calculations, which is emulated in PSY-Z using 64-bit integers for accuracy.
Sources: [psyz/include/libgte.h:22-23](), [psyz/src/psyz/libgte.c:7-10]()

### RotTransPers (RTP)
A core GTE operation that performs rotation, translation, and perspective projection on a 3D vector. The `RotTransPers` and `RotTransPers3` functions in `libgte` implement this.
Sources: [psyz/include/libgte.h:240-241](), [psyz/tests/test_libgte.cpp:42-44]()

#### GTE Data Flow for RotTransPers
```mermaid
graph TD
    A[Input SVECTOR (svs)] --> B[SetRotMatrix(M)];
    A --> C[SetTransMatrix(M)];
    B --> D[GTE Internal Matrix M];
    C --> D;
    D --> E[RotTransPers(svs, lgs, p, flag)];
    E -- Performs --> F[Rotation, Translation, Perspective Projection];
    F -- Updates --> G[Screen Coordinates (SX0, SY0, SZ0)];
    F -- Updates --> H[Light Source Calculation (lgs)];
    F -- Updates --> I[Perspective Divide (p)];
    F -- Updates --> J[FLAG Register (flag)];
    J -- Checks for --> K[Overflow/Saturation];
    E --> L[Output Screen Coordinates (lgs, p)];
    E --> M[Output FLAG Register (flag)];
```
Sources: [psyz/src/psyz/libgte.c:208-210](), [psyz/tests/test_libgte.cpp:35-70]()

## Audio Subsystem

### SPU (Sound Processing Unit)
The PlayStation's sound chip, capable of playing 24 voices, ADPCM decoding, and ADSR envelope generation. PSY-Z emulates the SPU in `psyz_spu.c`.
Sources: [psyz/src/psyz/psyz_spu.c:1-10]()

### ADPCM (Adaptive Differential Pulse Code Modulation)
A compression technique used for audio data on the PS1. The SPU decodes ADPCM blocks to produce sound.
Sources: [psyz/src/psyz/psyz_spu.c:1-10]()

### ADSR Envelope
Attack, Decay, Sustain, Release. A common sound synthesis technique used by the SPU to control the amplitude of a sound over time.
Sources: [psyz/src/psyz/psyz_spu.c:1-10]()

### libsnd
The PSY-Q library for high-level sound sequencing, similar to MIDI. It manages Voice Banks (VABs) and sequences sound events.
Sources: [decomp/src/libsnd/vs_srv.c]()

### libspu
The PSY-Q library for low-level SPU control, including voice management, SPU RAM allocation, and register access.
Sources: [decomp/src/libspu/libspu_private.h]()

## CD-ROM Subsystem

### CUE/BIN
A common format for CD-ROM images. A `.cue` file describes the layout of tracks on a CD, pointing to one or more `.bin` files containing the actual data. PSY-Z parses CUE files to emulate the CD-ROM drive.
Sources: [psyz/src/psyz/libcd.c:195-217]()

### CD-DA (CD Digital Audio)
Standard audio tracks on a CD, played directly by the CD-ROM drive.
Sources: [psyz/src/psyz/libcd.c:18-20]()

### XA-ADPCM (eXtended Architecture ADPCM)
A variant of ADPCM used for compressed audio and video data on CD-ROM XA discs.
Sources: [psyz/src/psyz/libcd.c:42-47]()

### CdlLOC
A structure representing a CD-ROM sector address in MSF (Minute:Second:Frame) format.
Sources: [psyz/src/psyz/libcd.c:85]()

### CD_cw
The central function in `libcd` that processes CD-ROM commands.
Sources: [psyz/src/psyz/libcd.c:90]()

## Platform & System

### `u_long` Pointer Safety
A critical consideration when porting PS1 code, especially on 64-bit systems. PS1 pointers are 32-bit, but `u_long` might be 64-bit on the host. Direct casting can lead to truncation or incorrect memory access. PSY-Z often uses `(uintptr_t)` for safe conversions.
Sources: [PORTING_GUIDE.md](), [psyz/src/psyz/libgpu.c:139-140]()

### `PSYZ_TITLE`
A CMake variable and C macro used to set the window title for PSY-Z applications.
Sources: [psyz/src/platform/sdl3_common.h:33-37](), [psyz/include/psyz/video.h:18-21]()

### `PSYZ_VSYNC_AUTO`, `PSYZ_VSYNC_ON`, `PSYZ_VSYNC_OFF`, `PSYZ_VSYNC_LIMITLESS`
Enumerated values defining different VSync (vertical synchronization) modes for controlling frame pacing.
Sources: [psyz/include/psyz/video.h:33-68]()

### `PSYZ_ASPECT_DISPLAY`, `PSYZ_ASPECT_SQUARE`
Enumerated values defining how the aspect ratio of the displayed image is determined. `DISPLAY` uses the PS1's horizontal/vertical display ranges, while `SQUARE` renders pixels 1:1.
Sources: [psyz/include/psyz/video.h:76-79]()

### `Psyz_VideoSetInternalResolution`
An API function to set the internal rendering resolution multiplier, allowing for higher quality rendering on modern hardware.
Sources: [psyz/include/psyz/video.h:160-170]()

### `Psyz_VideoVSync`
The PSY-Z API function for synchronizing with the vertical blank, similar to the `VSync` function in PSY-Q's `libetc`.
Sources: [psyz/include/psyz/video.h:181-192]()

### `Psyz_VideoAllocCapturedFrame`
A function used in the testing infrastructure to capture the current rendered frame as raw pixel data for visual regression testing.
Sources: [psyz/tests/test_libgpu.cpp:106]()

### `img_eq`
A helper function used in GPU visual regression tests to compare two images, normalizing them to RGB5551 and allowing for a tolerance threshold.
Sources: [psyz/tests/test_libgpu.cpp:31-41]()

### `AssertFrame`
A test utility function that captures the current frame and compares it against a "golden" PNG image, reporting differences and saving an "actual" image on failure.
Sources: [psyz/tests/test_libgpu.cpp:97-121]()

### `STATIC_ASSERT`
A compile-time assertion macro used to check conditions at compile time, often for validating sizes or other static properties.
Sources: [psyz/src/platform/sdl3_common.h:36-37]()

### `NOT_IMPLEMENTED`
A macro used to mark functions or code paths that are not yet implemented, often emitting a warning or error.
Sources: [psyz/src/psyz/libgte.c:174]()