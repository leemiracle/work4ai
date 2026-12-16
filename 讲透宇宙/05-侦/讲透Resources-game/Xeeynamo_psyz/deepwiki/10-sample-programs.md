<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 10 Sample Programs · fetched 2026-11-16 -->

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

