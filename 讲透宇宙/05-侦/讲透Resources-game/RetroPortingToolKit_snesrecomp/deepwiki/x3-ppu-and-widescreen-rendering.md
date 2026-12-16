<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · extra page PPU and Widescreen Rendering · fetched 2026-11-16 -->

# PPU and Widescreen Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMPROVEMENTS.md](IMPROVEMENTS.md)
- [SNES_COSIM.md](SNES_COSIM.md)
- [cosim/.gitignore](cosim/.gitignore)
- [cosim/gates.sh](cosim/gates.sh)
- [cosim/harness_glue.c](cosim/harness_glue.c)
- [cosim/harness_smw.c](cosim/harness_smw.c)
- [docs/FRAME_MODEL_HOSTS.md](docs/FRAME_MODEL_HOSTS.md)
- [docs/HOST_OVERLAY_EXTRACTION.md](docs/HOST_OVERLAY_EXTRACTION.md)
- [docs/WIDESCREEN_PATTERNS.md](docs/WIDESCREEN_PATTERNS.md)
- [runner/src/framedump.c](runner/src/framedump.c)
- [runner/src/framedump.h](runner/src/framedump.h)
- [runner/src/snes/ppu.c](runner/src/snes/ppu.c)
- [runner/src/snes/ppu.h](runner/src/snes/ppu.h)
- [runner/src/snes/ppu_legacy.c](runner/src/snes/ppu_legacy.c)
- [runner/src/snes/ppu_legacy.h](runner/src/snes/ppu_legacy.h)
- [runner/src/snes/ws_shadow.c](runner/src/snes/ws_shadow.c)
- [runner/src/snes/ws_shadow.h](runner/src/snes/ws_shadow.h)
- [runner/src/spc_player.h](runner/src/spc_player.h)
- [runner/src/widescreen.c](runner/src/widescreen.c)
- [runner/src/widescreen.h](runner/src/widescreen.h)
- [tests/ppu/ppu_elastic_band_test.c](tests/ppu/ppu_elastic_band_test.c)
- [tests/ppu/ppu_sprite_limit_test.c](tests/ppu/ppu_sprite_limit_test.c)
- [tests/ppu/ppu_world_mirror_test.c](tests/ppu/ppu_world_mirror_test.c)
- [tests/ppu/run.ps1](tests/ppu/run.ps1)
- [tests/runtime_dispatch/known_lle_entry_test.c](tests/runtime_dispatch/known_lle_entry_test.c)

</details>



## Purpose and Scope

This page documents the Picture Processing Unit (PPU) emulation and widescreen rendering subsystem within the `snesrecomp` runtime. The subsystem handles SNES scanline rendering, hardware register snapshots, pixel priority buffers, widescreen expansion margins, streaming tilemap management via shadow stores (`ws_shadow`), and renderer-neutral host-overlay extraction. The primary implementation modules reside under `runner/src/snes/ppu.c`, `runner/src/snes/ppu.h`, `runner/src/snes/ppu_legacy.c`, and `runner/src/snes/ws_shadow.c`.

---

## Core Data Structures and Configuration Constants

The PPU state is encapsulated by the `Ppu` struct, which maintains registers, VRAM/CGRAM pointers, mode configuration, and widescreen margins [runner/src/snes/ppu.h:148-202](). 

Widescreen expansion relies on compile-time sizing for priority buffers alongside dynamic runtime margins (`extraLeftCur` and `extraRightCur`). The maximum side expansion is defined by `kPpuExtraLeftRight` [runner/src/snes/ppu.h:32-38]():

```c
enum {
  kPpuXPixels = 256,
  kPpuExtraLeftRight = 272,
  kPpuBufWidth = kPpuXPixels + kPpuExtraLeftRight * 2,
  kPpuWsAnchorBands = 2,
  kPpuWsWorldBands = 2,
  kPpuWsElasticBands = 6,
  kPpuWsElasticSegs = 8,
};
```

Pixel priority and color composition utilize `PpuPixelPrioBufs`, which packs the priority in the upper 8 bits and color data in the lower 8 bits, aligned to 8-byte boundaries for safe vector operations [runner/src/snes/ppu.h:69-79]():

```c
typedef struct PpuPixelPrioBufs {
  PpuZbufType data[kPpuBufWidth];
} __attribute__((aligned(8))) PpuPixelPrioBufs;
```

```mermaid
title "Natural Language Space to Code Entity Space: PPU Subsystem"
graph TD
    subgraph "Natural Language Space"
        A["PPU Initialization"] --> B["Scanline Renderer"]
        B --> C["Legacy Pixel Pipeline"]
        B --> D["Widescreen Shadow Tilemaps"]
        C --> E["Overlay Capture"]
    end

    subgraph "Code Entity Space"
        A --> F["ppu_init / ppu_reset [runner/src/snes/ppu.c:72-101]()"]
        B --> G["PpuBeginDrawing [runner/src/snes/ppu.c:155-166]()"]
        C --> H["ppu_draw_whole_line_legacy [runner/src/snes/ppu_legacy.c:68-77]()"]
        D --> I["WsShadowPrefillTile [runner/src/snes/ws_shadow.h:113-114]()"]
        E --> J["PpuBindOverlaySurface [runner/src/snes/ppu.h:185-186]()"]
    end
```

Sources: `runner/src/snes/ppu.h`, `runner/src/snes/ppu.c`, `runner/src/snes/ppu_legacy.c`, `runner/src/snes/ws_shadow.h`

---

## Scanline Renderer and Pipeline Architecture

The PPU renderer handles active display lines and forced blank states. Drawing context is bound via `PpuBeginDrawing`, which configures render flags, pixel pitch, and target buffer pointers [runner/src/snes/ppu.c:155-166]().

When widescreen extensions are active, rendering expands beyond the native 256-pixel window using either the modern priority buffer composition path or the legacy per-pixel fallback (`ppu_draw_whole_line_legacy`) [runner/src/snes/ppu_legacy.c:68-77]().

```mermaid
title "Widescreen Rendering and Priority Buffer Data Flow"
graph TD
    S["SNES VRAM / CGRAM"] --> R["ppu_runLine / PpuDrawWholeLine [runner/src/snes/ppu.c:65]()"]
    W["ws_shadow.c Margin Sources"] --> R
    R --> PB["PpuPixelPrioBufs [runner/src/snes/ppu.h:69-79]()"]
    PB --> FB["renderBuffer [runner/src/snes/ppu.h:148-202]()"]
    FB --> PR["RtlWidescreenPresent [runner/src/widescreen.h:58-59]()"]
    PR --> Host["Host Framebuffer / SDL / OpenGL"]
```

Sources: `runner/src/snes/ppu.c`, `runner/src/snes/ppu_legacy.c`, `runner/src/widescreen.h`

---

## Widescreen Margins and Shadow Tilemaps (`ws_shadow`)

Streaming games frequently stream tilemaps into VRAM only when content enters the native 256-pixel viewport. To prevent stale history or blank areas in widescreen margins, the runtime provides `ws_shadow`, a presentation-only, world-keyed BG tilemap store [runner/src/snes/ws_shadow.h:7-10]().

Key management functions in `ws_shadow.h` include:
* `WsShadowSetWorld()`: Establishes the true world-space camera origin for tile capture and margins [runner/src/snes/ws_shadow.h:18-22]().
* `WsShadowPrefillTile()`: Seeds off-native columns from the game's CPU-side level data without disturbing the guest simulation [runner/src/snes/ws_shadow.h:113-114]().
* `WsShadowSetPeriodicFold()`: Folds periodic parallax backgrounds into congruent columns within the native 32-column window [runner/src/snes/ws_shadow.h:30-37]().
* `WsShadowGetMarginStats()`: Tracks hit/miss and fallback metrics for margin lookups [runner/src/snes/ws_shadow.h:71-85]().

Sources: `runner/src/snes/ws_shadow.h`, `runner/src/snes/ws_shadow.c`

---

## Overlay Capture System

The PPU features a renderer-neutral host-overlay extraction layer [runner/src/snes/ppu.h:92-96](). Layers correspond directly to PPU background indices (`kPpuOverlaySource_Bg1` through `kPpuOverlaySource_Bg4`), with `kPpuOverlaySource_Obj` representing sprites [runner/src/snes/ppu.h:97-104]().

Each source can own a screen-space capture rectangle and an ARGB destination surface:
* `PpuClearOverlayCaptures()`: Resets active capture bounding boxes [runner/src/snes/ppu.c:175-177]().
* `PpuBindOverlaySurface()`: Associates an external pixel buffer and pitch with a specific overlay source, validating dimension alignment against `kPpuXPixels` and `kPpuBufWidth` [runner/src/snes/ppu.c:185-191]().
* `kPpuOverlayFlag_RemoveFromGame`: Prevents captured pixels from merging back into main or subscreen buffers, allowing host reinsertion [runner/src/snes/ppu.h:107-110]().

Sources: `runner/src/snes/ppu.h`, `runner/src/snes/ppu.c`

---

## Legacy Renderer

For compatibility and diagnostic fallback, `ppu_legacy.c` provides a complete pixel-by-pixel scanline renderer (`ppu_draw_whole_line_legacy`) [runner/src/snes/ppu_legacy.c:68-77](). It evaluates layer priorities, window clipping, offset-per-tile/Mode 7 adjustments, and subscreen color math per column across the widened span `[-extraLeft, 256 + extraRight]` [runner/src/snes/ppu_legacy.c:72-76]().

Sources: `runner/src/snes/ppu_legacy.c`

---

