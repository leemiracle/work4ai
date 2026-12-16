<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 1 PSY-Z Overview · fetched 2026-11-16 -->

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

