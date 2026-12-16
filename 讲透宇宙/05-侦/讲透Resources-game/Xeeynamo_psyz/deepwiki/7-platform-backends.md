<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 7 Platform Backends · fetched 2026-11-16 -->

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

