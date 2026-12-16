<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 3 Image Processing Pipeline · fetched 2026-11-16 -->

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/color/src/perceptual.rs](crates/color/src/perceptual.rs)
- [crates/develop/src/lib.rs](crates/develop/src/lib.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/pipeline/src/finish.rs](crates/pipeline/src/finish.rs)
- [crates/pipeline/src/lib.rs](crates/pipeline/src/lib.rs)
- [crates/pipeline/src/local.rs](crates/pipeline/src/local.rs)
- [crates/pipeline/src/tone.rs](crates/pipeline/src/tone.rs)
- [crates/raster/src/lib.rs](crates/raster/src/lib.rs)
- [crates/scenes/src/lib.rs](crates/scenes/src/lib.rs)

</details>



## Purpose and Scope

The LightCraft image processing pipeline is a pure-Rust, scene-referred raw and raster processing engine implemented primarily in `crates/pipeline`. The pipeline takes a scene-referred, linear Rec.2020 source image (along with [`DevelopSettings`]) and produces a display-encoded sRGB image (or high-bit-depth export) and its corresponding [`Histogram`] [crates/pipeline/src/lib.rs:1-5]. 

This page serves as a high-level parent overview of the pipeline architecture. Detailed technical mechanics are delegated to the child pages listed below.

Sources: `crates/pipeline/src/lib.rs:1-17`

---

## Pipeline Architecture & Stage Order

The processing model follows a strict, predictable stage order designed around scene-referred light values where highlights exceed `1.0`:

1. **Geometry & Optics** — User orientation, lens corrections (distortion, chromatic aberration, vignetting), perspective, crop and straighten, flips, and a single resample at output resolution [crates/pipeline/src/lib.rs:8-9].
2. **Scene-Linear** — White balance, exposure compensation, dehaze, local tone (highlights/shadows), texture, clarity, and local adjustments via masks [crates/pipeline/src/lib.rs:10-11].
3. **Tone Map** — Contrast, whites, and blacks filmic curve applied on log luminance, along with highlight desaturation [crates/pipeline/src/lib.rs:12].
4. **Colour** — Vibrance, saturation, colour mixer, colour grading, and black-and-white conversions computed in OkLCh [crates/pipeline/src/lib.rs:13].
5. **Display & Finish** — Gamut mapping to the output space, encoding curves, parametric and point tone curves, vignette, and film grain [crates/pipeline/src/lib.rs:14].

Spatial calculations are relative to the image's long edge, ensuring previews and full-size exports scale identically [crates/pipeline/src/lib.rs:16-17]. Exposure is treated as a multiplicative gain applied in the final per-pixel stage (`finish`), allowing spatial preparation stages to run on un-exposed image data and leverage [`StageCache`] reuse [crates/pipeline/src/lib.rs:19-22].

Sources: `crates/pipeline/src/lib.rs:1-25`

### Diagram: Pipeline Execution Flow

```mermaid
graph TD
    Source[""Raw / Raster Source""] --> Decode[""raw::decode""]
    Decode --> Geometry[""geometry::Frame / optics""]
    Geometry --> SceneLinear[""local::scene_linear_pre""]
    SceneLinear --> ToneMap[""tone::ToneMap""]
    ToneMap --> ColorOps[""colorops::ColorOps""]
    ColorOps --> Finish[""finish::render""]
    Finish --> Output[""output::Rendered""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `crates/pipeline/src/lib.rs:7-15`, `crates/pipeline/src/finish.rs:1-15`

---

## Sub-Topics and Child Pages

### Raw Decoding & Vendor Formats
* **Scope:** Handled by `crates/raw`. Covers TIFF and DNG parsing, proprietary vendor decoders (CR2, NEF, ARW, RAF, ORF, RW2, PEF), demosaicing algorithms, highlight recovery routines, color profiles, embedded preview extraction, and regression corpus tests.
* For details, see [Raw Decoding & Vendor Formats](#3.1).

### Develop Settings & Pipeline Stages
* **Scope:** Handled by `crates/develop` and `crates/pipeline`. Defines [`DevelopSettings`], control specs, tone and color operations, geometry/upright/optics modules, local mask structures, spot removal, redeye correction, auto-adjustment heuristics, and profile visualization.
* For details, see [Develop Settings & Pipeline Stages](#3.2).

### Masking Subsystem
* **Scope:** Handled by `crates/pipeline/src/masks.rs`. Covers mask types, component definitions, brush/linear/radial spatial tools, engine mask command execution, pipeline mask evaluation passes, and GPU mask shaders.
* For details, see [Masking Subsystem](#3.3).

### GPU Backend & CPU/GPU Equivalence
* **Scope:** Handled by `crates/gpu`. Covers the `wgpu` rendering context, render passes, WGSL shader pipelines, parameter packing structures (`FinishParams`), and CPU/GPU parity test suites.
* For details, see [GPU Backend & CPU/GPU Equivalence](#3.4).

### Codecs, Color & Export Output
* **Scope:** Handled by `crates/color` and `crates/pipeline/src/output.rs`. Covers JPEG, PNG, and JXL encode-decode loops, ICC profile handling, color working spaces (`WORKING` Rec.2020, sRGB, Display P3, ProPhoto), raster blur/resample utilities, and export/merge operations (HDR/pano).
* For details, see [Codecs, Color & Export Output](#3.5).

### Metadata, XMP & Presets
* **Scope:** Handled by metadata crates and sidecar interop logic. Covers EXIF/IPTC/XMP read-write operations, sidecar file synchronization, Camera Raw settings (`crs`) mapping, preset import/export (Lightroom and Luminar), and profile browsers.
* For details, see [Metadata, XMP & Presets](#3.6).

Sources: `crates/pipeline/src/lib.rs:23-44`, `crates/develop/src/lib.rs:1-16`

---

## Code Entity Architecture

To bridge conceptual design with concrete implementation, the relationship between pipeline data structures and underlying crates is mapped below.

### Diagram: Component and Code Entity Mapping

```mermaid
graph TD
    SubSettings[""DevelopSettings (crates/develop)""] --> PipelineEngine[""pipeline::render (crates/pipeline)""]
    SourceImg[""Rgb32f / Rgba8 (crates/raster)""] --> PipelineEngine
    PipelineEngine --> PreparedState[""Prepared (crates/pipeline/src/lib.rs)""]
    PreparedState --> FinishStage[""finish::FinishParams (crates/pipeline/src/finish.rs)""]
    FinishStage --> ColorSpace[""RgbSpace / WORKING (crates/color)""]
    FinishStage --> GpuBackend[""wgpu / WGSL (crates/gpu)""]
    FinishStage --> OutputRender[""DeepImage / OutputSpace (crates/pipeline/src/output.rs)""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `crates/pipeline/src/lib.rs:48-147`, `crates/pipeline/src/finish.rs:152-172`, `crates/color/src/lib.rs:105-125`

---

