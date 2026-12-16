<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 4 Graphics Synthesizer Emulation · fetched 2026-11-16 -->

# Graphics Synthesizer Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [scripts/capture_view.py](scripts/capture_view.py)

</details>



The Graphics Synthesizer (GS) emulation subsystem is responsible for faithfully replicating the PlayStation 2's custom video hardware. It handles the GS register model, virtual VRAM management, swizzling and pixel format conversions, rendering commands parsed from GIF packets, and hardware acceleration via a modern WebGPU backend. It also encompasses the Image Processing Unit (IPU) used for MPEG-2 video decoding during full-motion video playback.

This is a parent page. Below is a high-level overview of the GS subsystem components. For detailed technical implementations, refer to the designated child pages.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["GS Register Routing"]
    B["VRAM and Swizzling"]
    C["WebGPU Compute Backend"]
    D["Render Thread and Queue"]
    E["IPU MPEG-2 Decoder"]
  end

  subgraph "Code Entity Space"
    F["ps2::gs::write() / ps2::gs::g_state\n(runtime/src/gs/gs.cpp:26-170)"]
    G["ps2::gs::address32() / kBlock32\n(runtime/src/gs/gs.cpp:69-118)"]
    H["ps2::gpu::mode()\n(runtime/src/gs/gpu/gpu.cpp)"]
    I["ps2::gs::start_thread()\n(runtime/src/gs/gs.hpp:85-88)"]
    J["ps2::ipu\n(runtime/src/gs/ipu.cpp)"]
  end

  A --> F
  B --> G
  C --> H
  D --> I
  E --> J
```
Sources: `runtime/src/gs/gs.cpp:26-170`, `runtime/src/gs/gs.hpp:85-94`

---

## GS Core: Registers, VRAM and Swizzling

The core GS module maintains the complete register state, a 4MB virtual video RAM (`kMemorySize`), pixel storage formats (PSM), and BitBLT transfer machinery. It maps hardware register updates from GIF streams to internal states such as drawing environments (`Context`), primitive attributes, and texture configuration registers (`tex0`, `clamp`, `frame`, `zbuf`). 

To mimic hardware memory layouts efficiently on host hardware, the GS core implements complex swizzle tables and block conversion routines for 32-bit, 16-bit, 8-bit, and 4-bit pixel formats (`PSMCT32`, `PSMT8`, `PSMZ16`, etc.). Diagnostic tools like `PS2_CAPTURE` capture draw calls and register states into trace files that can be visualized via Python tooling (`scripts/capture_view.py`).

For details, see [GS Core: Registers, VRAM and Swizzling](#4.1).

Sources: `runtime/src/gs/gs.cpp:1-170`, `runtime/src/gs/gs.hpp:14-94`, `scripts/capture_view.py:1-96`

---

## WebGPU Compute Backend

To achieve high-performance rendering matching modern hardware capabilities, `ps2-web-recomp` features a WebGPU compute and render backend (`gpu.cpp` and `gs.wgsl`). This backend handles texture uploads, VRAM copies, CLUT (Color Look-Up Table) expansion, rasterization pipelines, render target resolves, and final presentation blits. 

It uses specialized compute pipelines for operations that do not map directly to standard rasterization hardware, reducing CPU-GPU synchronization overhead and batching primitive execution into efficient tiles and texture caches.

For details, see [WebGPU Compute Backend](#4.2).

Sources: `runtime/src/gs/gs.cpp:7-9`

---

## Render Queue and Threading

The GS subsystem decouples emulation execution from rendering work using a concurrent command queue (`queue.hpp`). The Emotion Engine (EE) and GIF parsing loops push pending packets and commands into the queue, which are processed asynchronously by a dedicated render thread (`start_thread()`). 

This architecture prevents pipeline stalls during heavy drawing workloads, manages synchronization for readbacks and frame copies, and coordinates buffer presentation to native window handles or web surfaces (`attach_window()`).

For details, see [Render Queue and Threading](#4.3).

Sources: `runtime/src/gs/gs.hpp:83-88`, `runtime/src/gs/gs.cpp:1-25`

---

## IPU (MPEG-2 Decoder)

The Image Processing Unit (IPU) is a dedicated hardware subsystem inside the PS2 responsible for decompressing encoded video streams (such as MPEG-2 used in FMV sequences). Emulated via `ipu.cpp`, it processes Variable Length Codes (VLC), Discrete Cosine Transforms (DCT), and macroblock assembly, integrating closely with DMA channels to feed decoded video frames into GS memory or system RAM.

For details, see [IPU (MPEG-2 Decoder)](#4.4).

Sources: `runtime/src/gs/gs.cpp:1-25`

---

