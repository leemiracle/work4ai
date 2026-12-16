<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 4 Rendering Pipeline · fetched 2026-11-16 -->

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/render/src/cache.rs](crates/render/src/cache.rs)
- [crates/render/src/cache/dependencies.rs](crates/render/src/cache/dependencies.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/masks.rs](crates/render/src/masks.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)

</details>



The rendering pipeline in EffectCraft is responsible for transforming project composition data, vector shapes, footage, text, and 3D models into rendered image buffers and audio streams. This subsystem balances high-performance CPU reference implementations with GPU acceleration (Mercury), intelligent caching, and specialized sub-pipelines for 3D depth-sorting, text layout, and shape rasterization.

Sources: `crates/render/src/lib.rs:1-8`()

---

## 4.1 CPU Compositor

The CPU reference compositor is driven by `Renderer::comp_frame`, which evaluates compositions bottom-to-top across visible layers [crates/render/src/lib.rs:3-6](). For each layer, the pipeline processes the source asset (solid, footage, text, shape, or precomp), applies vector masks and effect stacks, computes 2D affine or 3D projective transforms (including motion blur sub-samples via active cameras), resolves track mattes, and blends the resulting pixels using layer modes and opacity [crates/render/src/lib.rs:3-7]().

Adjustment layers affect all layers beneath them within their bounding scopes [crates/render/src/lib.rs:7-7](). Advanced layout switches such as **Collapse Transformations** and **Continuously Rasterize** dynamically flatten nested hierarchies or scale vector paths without intermediate pixelation.

For detailed information on `RenderOpts`, blend modes, ROI, and audio rendering, see [CPU Compositor](#4.1).

### "CPU Compositor Flow"
```mermaid
graph TD
    A["CompRoot"] --> B["Renderer::comp_frame"]
    B --> C["LayerSourceEval"]
    C --> D["MasksPass"]
    D --> E["EffectsPass"]
    E --> F["TransformAndMotionBlur"]
    F --> G["TrackMattePasses"]
    G --> H["BlendAndComposite"]
```
Sources: `crates/render/src/lib.rs:1-8`(), `crates/render/src/tests.rs:47-57`(), `crates/render/src/masks.rs:131-132`(), `crates/render/src/tests.rs:122-136`()

---

## 4.2 Layer Cache and Disk Cache

To avoid redundant computations during scrubbing and playback, `LayerCache` stores processed layer buffers keyed by a content hash of their non-transform properties, source items, and render parameters evaluated at frame time [crates/render/src/cache.rs:1-13](). Static layers render once and are reused across frames [crates/render/src/cache.rs:8-10](), while property modifications invalidate only the affected cache entries [crates/render/src/cache.rs:10-13]().

`LayerCache` maintains an LRU memory budget and integrates with persistent backends such as `DiskCache` or web-backed Origin Private File System storage via `PrefetchStore` [crates/render/src/cache.rs:28-36](). The cache key generation for a layer involves hashing its properties, transforms, and dependencies, including nested compositions and effects [crates/render/src/cache/dependencies.rs:9-113]().

For details on memory budgets, content hashing, and RAM preview buffers, see [Layer Cache and Disk Cache](#4.2).

### "Layer Cache Lookup"
```mermaid
graph TD
    A["LayerCache::get(key)"] --> B{"Memory Hit?"}
    B -- "Yes" --> C["Return Arc<Buf>"]
    B -- "No" --> D["DiskCache / PrefetchStore::get_layer(salted_key)"]
    D -- "Found" --> E["LayerCache::insert_mem(key, buf)"]
    E --> C
    D -- "Not Found" --> F["Render Layer (Cache Miss)"]
    F --> G["LayerCache::insert(key, buf)"]
    G --> C
```
Sources: `crates/render/src/cache.rs:1-39`(), `crates/render/src/cache.rs:150-181`(), `crates/render/src/cache/dependencies.rs:9-113`()

---

## 4.3 GPU Acceleration (Mercury)

The `effectcraft-gpu` crate implements the Mercury acceleration architecture, offering GPU-backed rendering paths that mirror the CPU compositor. It manages `Gpu` and `Accelerator` contexts, texture pools (`Pool`), and command encoders (`Enc`) executing custom WGSL compute and render shaders.

Accelerators hook into render passes to handle particle simulations, texture uploads, and accelerated blend kernels. Strict CPU/GPU parity testing rules ensure that fallback behaviors automatically engage when a shader feature or effect is unsupported on target graphics backends.

For details on WGSL pipeline organization and fallback rules, see [GPU Acceleration (Mercury)](#4.3).

Sources: `crates/render/src/lib.rs:96-98`(), `crates/render/src/cache.rs:88-92`()

---

## 4.4 3D Rendering

Effectcraft supports two distinct 3D pipelines. The **Classic 3D** plane compositor processes consecutive runs of 3D layers as textured planes mapped through camera projections, sorting fragments far-to-near per pixel to support exact intersections, alpha-shaped shadows, depth-of-field (DoF), and bokeh. **Advanced 3D** introduces full glTF/OBJ model loading, Physically Based Rendering (PBR), Image-Based Lighting (IBL), and hardware shadow mapping.

Both pipelines share camera definitions (`CameraState`, `Rig`) and light models (`LightState`, `Material`). The `FootageSource::model` trait method allows for loading 3D models from footage items [crates/render/src/lib.rs:88-90]().

For camera setups, lighting parameters, and shadow diffusion, see [3D Rendering](#4.4).

Sources: `crates/render/src/lib.rs:88-90`()

---

## 4.5 Text and Shape Rendering

Text and vector shape layers are handled by dedicated rasterization sub-pipelines. The `text` crate manages font databases, SFNT table scanning, glyph layout engines, and variable font axis interpolation. Text strings are compiled into renderable glyph outlines and mapped into image buffers.

Shape layers utilize vector path parsing, boolean operations, and stroke offsetting utilities in `render::shapes` to rasterize clean vector shapes directly into layer buffers at arbitrary resolutions. Masks, which are defined by `ShapePath` objects, are applied to layer buffers using functions like `apply` and `coverage` in `render::masks` [crates/render/src/masks.rs:133-143]().

For font management, layout rules, and shape path algorithms, see [Text and Shape Rendering](#4.5).

Sources: `crates/render/src/lib.rs:20-22`(), `crates/render/src/masks.rs:133-143`()

---

