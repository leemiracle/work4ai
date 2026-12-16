<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · extra page Software Rasterizer · fetched 2026-11-16 -->

# Software Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/gpudump.cc](src/core/gpudump.cc)
- [src/core/gpudump.h](src/core/gpudump.h)
- [src/gpu/soft/lines.cc](src/gpu/soft/lines.cc)
- [src/gpu/soft/pixel-writer.h](src/gpu/soft/pixel-writer.h)
- [src/gpu/soft/polys.cc](src/gpu/soft/polys.cc)
- [src/gpu/soft/raster-state.h](src/gpu/soft/raster-state.h)
- [src/gpu/soft/soft.cc](src/gpu/soft/soft.cc)
- [src/gpu/soft/soft.h](src/gpu/soft/soft.h)
- [src/gpu/soft/walker.h](src/gpu/soft/walker.h)
- [src/spu/externals.h](src/spu/externals.h)
- [vsprojects/SPU/SPU.vcxproj](vsprojects/SPU/SPU.vcxproj)
- [vsprojects/SPU/SPU.vcxproj.filters](vsprojects/SPU/SPU.vcxproj.filters)
- [vsprojects/soft/soft.vcxproj](vsprojects/soft/soft.vcxproj)
- [vsprojects/soft/soft.vcxproj.filters](vsprojects/soft/soft.vcxproj.filters)

</details>



The Software Rasterizer (`SoftGPU` backend) implemented in `src/gpu/soft` provides a complete, cycle-accurate or hardware-verified software rendering pipeline for PCSX-Redux. It handles all PlayStation 1 primitive rasterization (flat/shaded triangles and quads, textured primitives, lines, sprites, and rectangles), texture windowing, coordinate offset validation, dithering, and multi-mode semi-transparency blending directly on the host CPU.

---

## 1. Raster State and Framebuffer Geometry

The PlayStation VRAM is modeled as a fixed 1024x512 halfword (16-bit) grid. The framebuffer is addressed via halfword pointers managed inside `RasterState` (`[src/gpu/soft/raster-state.h:38-108]()`). Coordinate calculations utilize 16.16 fixed-point math (`[src/gpu/soft/raster-state.h:51-54]()`) for sub-pixel accuracy during edge walking.

Before any primitive is processed, its vertices undergo coordinate offset addition via `offsetCoord()`, which applies drawing offsets (`m_softDisplay.DrawOffset`) within an 11-bit signed field (`[src/gpu/soft/soft.h:66-73]`). Hardware culling rules—verified against physical hardware via raster test suites—unconditionally drop primitives or edges whose span exceeds `CHKMAX_X` (1024) horizontally or `CHKMAX_Y` (511) vertically (`[src/gpu/soft/soft.cc:27-46]()`).

```mermaid
graph TD
    subcode["Code Entity Space: Raster State & Setup"]
        A[""GP0 Command Stream""] --> B[""SoftRenderer::checkCoord3 / checkCoord4""]
        B --> C[""SoftRenderer::applyOffset3 / applyOffset4""]
        C --> D[""RasterState (src/gpu/soft/raster-state.h)""]
        D --> E[""PixelWriter / Sampler""]
    end
```
*Figure 1: Primitive setup and coordinate validation pipeline mapping natural language concepts to `SoftRenderer` and `RasterState` entities.*

Sources: `[src/gpu/soft/raster-state.h:38-108]()`, `[src/gpu/soft/soft.cc:27-70]`, `[src/gpu/soft/soft.h:66-101]()`.

---

## 2. Pixel Writers, Blending, and Masking

The per-pixel writing policy is encapsulated in templated pixel-writer components (`[src/gpu/soft/pixel-writer.h:31-42]()`). The rasterizer supports two compilation write modes:
- `WriteMode::Solid`: Bypasses mask checks and semi-transparency blending for fast paths.
- `WriteMode::Default`: Evaluates runtime mask checks (`m_checkMask`, `[src/gpu/soft/soft.cc:162-168]()`) and semi-transparency blending modes via `RasterState`.

Packed pair writing (`PackedPair555`) processes two 16-bit pixels simultaneously within 32-bit words, utilizing bitwise channel extraction and saturating arithmetic (`[src/gpu/soft/pixel-writer.h:58-88]()`). Semi-transparency blending (`ABR`) supports four distinct PlayStation blend functions:
1. Half-Back + Half-Front (`GPU::BlendFunction::HalfBackAndHalfFront`)
2. Full-Back + Full-Front (`GPU::BlendFunction::FullBackAndFullFront`)
3. Full-Back - Full-Front (`GPU::BlendFunction::FullBackSubFullFront`)
4. Half-Back + Quarter-Front (`GPU::BlendFunction::HalfBackAndQuarter`)

Sources: `[src/gpu/soft/pixel-writer.h:31-123]()`, `[src/gpu/soft/soft.cc:162-168]()`.

---

## 3. Rasterization Walkers and Primitives

Primitives are scanned using specialized edge and color walkers. Lines are processed via the `LineStepper` and `LineColorWalker` classes (`[src/gpu/soft/walker.h:69-160]()`), which implement Bresenham octant stepping with hardware-verified pixel-centre biases (`3*dy - dx` for shallow lines, `2*dx - dy` for steep lines).

```mermaid
graph TD
    subcode["Code Entity Space: Primitive Dispatch & Walkers"]
        F[""SoftRenderer::drawLine""] --> G[""LineStepper (src/gpu/soft/walker.h)""]
        F --> H[""LineColorWalker""]
        I[""SoftRenderer::drawPoly3F/3G/3T""] --> J[""Sampler<TexMode> (src/gpu/soft/raster-state.h)""]
        G --> K[""PixelWriter::scalar""]
        J --> L[""PixelWriter::packed""]
    end
```
*Figure 2: Rasterization dispatch flow mapping primitive entry points to `LineStepper`, `Sampler`, and `PixelWriter` implementations.*

Polygon rendering handles flat (`drawPoly3F`), gouraud-shaded (`drawPoly3G`, `drawPoly4G`), textured (`drawPoly3T`, `drawSprite`), and textured-shaded (`drawPoly3TG`, `drawPoly4TG`) variants (`[src/gpu/soft/soft.h:105-132]()`). Texture sampling is templated on `TexMode` (`None`, `Clut4`, `Clut8`, `Direct15`), executing hardware texture-window bit substitutions (`[src/gpu/soft/raster-state.h:57-135]()`).

Sources: `[src/gpu/soft/walker.h:69-160]()`, `[src/gpu/soft/lines.cc:22-155]()`, `[src/gpu/soft/raster-state.h:57-189]()`, `[src/gpu/soft/soft.h:105-132]()`.

---

## 4. Dithering Engine

The soft rasterizer implements a 4x4 signed Bayer matrix dither algorithm (`[src/gpu/soft/polys.cc:26-32]()`). Dithering can be executed dynamically via `applyDither()` or accelerated via a precomputed cache table (`s_ditherLUT`), managed through `enableCachedDithering()` and `disableCachedDithering()` (`[src/gpu/soft/polys.cc:38-112]()`). The dither offset modifies 8-bit color channels prior to 5-bit truncation when enabled by the primitive configuration or global renderer settings.

Sources: `[src/gpu/soft/polys.cc:26-181]()`, `[src/gpu/soft/soft.h:36-39]()`.

---

