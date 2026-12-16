<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 11 Glossary · fetched 2026-11-16 -->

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