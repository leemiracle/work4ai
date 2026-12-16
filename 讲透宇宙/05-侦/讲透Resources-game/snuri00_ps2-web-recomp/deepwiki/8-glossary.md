<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [runtime/src/iop/sif.cpp](runtime/src/iop/sif.cpp)
- [runtime/src/iop/sif.hpp](runtime/src/iop/sif.hpp)
- [runtime/src/system.cpp](runtime/src/system.cpp)
- [scripts/capture_view.py](scripts/capture_view.py)
- [scripts/port.sh](scripts/port.sh)

</details>



## Purpose and Scope
This page serves as an exhaustive technical reference defining core PlayStation 2 (PS2) architectural subsystems, hardware terminology, and project-specific concepts implemented in `ps2-web-recomp`. Each entry maps high-level emulation and hardware constructs to their corresponding code entities, source files, and runtime mechanisms within the codebase.

---

## Architectural Subsystems & Hardware Terms

### EE (Emotion Engine)
The primary 128-bit RISC central processing unit of the PS2, built around an R5900 core paired with MMI (Micro-Media Instructions) extensions and a vector unit coprocessor (VU0) [README.md:21](). In `ps2-web-recomp`, EE machine code is statically translated ahead-of-time into C++ by `eerecomp`, eliminating the need for a runtime CPU interpreter [README.md:5]().
* **Implementation:** `runtime/src/ps2/system.cpp` (`ps2::Cpu`, `g_cpu`) [runtime/src/system.cpp:40](); recompiler tooling in `recomp/elf.cpp` and `recomp/codegen.cpp`.

### IOP (I/O Processor)
The legacy subsystem derived from the original PlayStation's R3000 CPU. It manages low-level I/O, IRX driver modules, controller polling, and storage devices. The IOP executes game modules on an interpreter while system libraries are re-implemented via High-Level Emulation (HLE) [README.md:23]().
* **Implementation:** `runtime/src/iop/iop.hpp`, `runtime/src/iop/libs.cpp`, and `runtime/src/iop/io.cpp`.

### GS (Graphics Synthesizer)
The dedicated graphics rendering coprocessor containing 4 MiB of high-bandwidth video memory (`kMemorySize`) [runtime/src/gs/gs.hpp:16]() organized in swizzled pixel storage formats [README.md:27](). Rendering is handled via WebGPU compute shaders (`gpu.cpp`, `gs.wgsl`) or a reference CPU rasterizer [README.md:27]().
* **Implementation:** `runtime/src/gs/gs.cpp`, `runtime/src/gs/gs.hpp` [runtime/src/gs/gs.hpp:1-93](), and `runtime/src/gs/gpu.cpp`.

### GIF (Graphics Synthesizer Interface)
The dedicated high-speed DMA interface channel responsible for streaming drawing packets, primitive tags, and texture image data directly from main memory or VU memory into the GS registers.
* **Implementation:** `runtime/src/gs/gif.cpp` and `runtime/src/gs/queue.hpp`.

### VIF (Vector Unit Interface)
The hardware interface channel that parses command streams, unpacks packed scalar or vector data, and transfers microcode or vertex attributes into the local memories of VU0 and VU1.
* **Implementation:** `runtime/src/dmac.hpp` and `runtime/src/vif.hpp`.

### VU0 / VU1 (Vector Units 0 and 1)
Programmable 128-bit vector coprocessors optimized for matrix and vector math. VU0 is tightly coupled with the EE for transform calculations, while VU1 operates independently as a massive parallel geometry pipeline [README.md:25](). Microprograms are compiled into SIMD C++ or JIT-compiled to WebAssembly [README.md:25]().
* **Implementation:** `runtime/src/vu_micro.hpp` and `vurecomp/` translation pipeline.

### SIF (Subsystem Interface)
The communication bridge handling synchronization, message passing, and Remote Procedure Calls (RPC) between the Emotion Engine and the I/O Processor [README.md:23]().
* **Implementation:** `runtime/src/iop/sif.cpp` (`ps2::sif`) [runtime/src/iop/sif.cpp:21-28]().

### SPU2 (Sound Processing Unit 2)
The audio subsystem containing 48 independent voice channels, hardware ADPCM decompression, ADSR envelope generators, and streaming DMA buffers for music and sound effects [README.md:31](). Audio output is streamed to an `AudioWorklet` [README.md:31]().
* **Implementation:** `runtime/src/iop/spu2.hpp`.

### IPU (Image Processing Unit)
The hardware MPEG-2 decoder block used to stream Full Motion Video (FMV) cutscenes. It processes Variable-Length Codes (VLC) and Discrete Cosine Transform (DCT) blocks integrated with DMA channels [README.md:31]().
* **Implementation:** `runtime/src/ipu/ipu.cpp`.

### CDVD (Compact Disc / DVD Subsystem)
The subsystem responsible for optical disc authentication, file seeking, and reading sectors. In `ps2-web-recomp`, disc reads are serviced dynamically over HTTP Range requests or local file streams [README.md:23]().
* **Implementation:** `runtime/src/ps2/disc.hpp`.

```mermaid
graph TD
  EE[EmotionEngineEE] -->|eerecomp| RecompiledCPP[GeneratedCPlusPlus]
  GS[GraphicsSynthesizerGS] -->|WebGPU| ComputeShaders[gs.wgsl]
  SIF[SubsystemInterfaceSIF] -->|RPC/DMA| SifCpp[runtime/src/iop/sif.cpp]
  IOP[InputOutputProcessorIOP] -->|Interpreter| IopCpp[runtime/src/iop/iop.hpp]
```
Sources: [README.md:21-31](), [runtime/src/ps2/system.cpp:40](), [runtime/src/gs/gs.hpp:16](), [runtime/src/iop/sif.cpp:21]()

---

## Graphics & Memory Terms

### PSM (Pixel Storage Mode)
Enumerated pixel formats determining bit depth, color component ordering, and memory layouts within GS VRAM (e.g., `PSMCT32`, `PSMCT16`, `PSMT8`, `PSMT4`, `PSMZ32`) [runtime/src/gs/gs.hpp:18-22]().
* **Implementation:** `runtime/src/gs/gs.hpp` (`ps2::gs::Psm`) [runtime/src/gs/gs.hpp:18-22]().

### CLUT (Color Look-Up Table)
Palette data structures (`g_state.clut`) stored in GS VRAM used to map 4-bit (`PSMT4`) or 8-bit (`PSMT8`) indexed pixel values to full 32-bit RGBA color values [runtime/src/gs/gs.hpp:43]().
* **Implementation:** `runtime/src/gs/gs.hpp` (`State::clut`) [runtime/src/gs/gs.hpp:43]().

### Swizzling
The non-linear organization of pixel data in GS VRAM (such as 32-bit and 16-bit block layouts generated by `build_tables()`) designed to improve 2D spatial cache locality during hardware rasterization [runtime/src/gs/gs.cpp:79-118]().
* **Implementation:** `runtime/src/gs/gs.cpp` (`build_tables()`) [runtime/src/gs/gs.cpp:79-118]().

```mermaid
graph TD
  PSM[PixelStorageModePSM] -->|Defines Format| GSState[gs.hpp State struct]
  CLUT[ColorLookUpTableCLUT] -->|Maps Indices| VRAM[GS Video Memory]
  Swizzling[SwizzlingLayout] -->|Optimizes Caching| BuildTables[gs.cpp build_tables]
```
Sources: [runtime/src/gs/gs.cpp:79-118](), [runtime/src/gs/gs.hpp:18-43]()

---

## Tooling, Patches & Runtime Architecture

### Pnach
PCSX2 patch file format containing memory patch addresses, values, and section groupings. During disc ingestion, patches are applied to ELF executables or injected into runtime memory during boot/VBLANK cycles [scripts/port.sh:26-31]().
* **Implementation:** `scripts/pnach.py`, invoked via `scripts/port.sh` [scripts/port.sh:106-110]().

### Code Windows
Dynamic memory ranges filled by game loaders past the initial ELF executable load. These regions are listed in configuration files and scanned to ensure proper static recompilation coverage.
* **Implementation:** `scripts/windows.py` and `scripts/port.sh` (`windows.txt`) [scripts/port.sh:118-125]().

### Overlays
Segmented binary code images (such as Metal Gear Solid 3 stage files) loaded dynamically into specific memory windows by game engines, linked across multiple binary variations [scripts/port.sh:117-126]().
* **Implementation:** `scripts/port.sh` (`--overlays`) [scripts/port.sh:117-126]().

### HLE (High-Level Emulation)
The strategy of replacing guest operating system kernels, IRX driver modules, and subsystem libraries with native C++ implementations, avoiding the performance overhead of guest machine code execution [README.md:23]().
* **Implementation:** `runtime/src/iop/kernel.cpp`, `runtime/src/iop/libs.cpp`, and `runtime/src/kernel.cpp`.

### JSPI (JavaScript Promise Integration)
An Emscripten feature utilized to bridge asynchronous browser operations (such as HTTP Range requests for disc data and WebGPU resource creation) with synchronous WebAssembly execution flows.
* **Implementation:** Emscripten compilation flags and `runtime/src/web/shell.html`.

### IDBFS
Emscripten's IndexedDB-backed virtual filesystem module that synchronizes memory card data files (`.ps2`) between the browser's volatile MEMFS and persistent browser storage [README.md:13]().
* **Implementation:** `runtime/src/web/shell.html` and Emscripten runtime initialization.

```mermaid
graph TD
  Pnach[PnachPatchFiles] -->|pnach.py| PortScript[scripts/port.sh]
  CodeWindows[CodeWindows] -->|windows.py| Recompiler[tools/eerecomp]
  HLE[HighLevelEmulationHLE] -->|Kernel C++| KernelCpp[runtime/src/kernel.cpp]
  IDBFS[IDBFSStorage] -->|IndexedDB| ShellHtml[runtime/src/web/shell.html]
```
Sources: [README.md:13,23](), [scripts/port.sh:26-126](), [scripts/pnach.py](), [scripts/windows.py]()