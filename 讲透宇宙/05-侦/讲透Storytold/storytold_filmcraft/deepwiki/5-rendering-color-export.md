<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 5 Rendering, Color & Export · fetched 2026-11-16 -->

# Rendering, Color & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/previews.rs](crates/engine/src/previews.rs)
- [crates/engine/src/proxies_tests.rs](crates/engine/src/proxies_tests.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/determinism_tests.rs](crates/export/src/determinism_tests.rs)
- [crates/export/src/job.rs](crates/export/src/job.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/presets.rs](crates/export/src/presets.rs)
- [crates/export/src/tests.rs](crates/export/src/tests.rs)
- [crates/golden/tests/golden.rs](crates/golden/tests/golden.rs)
- [crates/gpu/Cargo.toml](crates/gpu/Cargo.toml)
- [crates/gpu/src/composite.wgsl](crates/gpu/src/composite.wgsl)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/tests.rs](crates/gpu/src/tests.rs)
- [crates/render/src/blend.rs](crates/render/src/blend.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/plan.rs](crates/render/src/plan.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)

</details>



This page provides a high-level overview of FilmCraft's rendering subsystem, GPU compositing, visual effects, color management pipeline, audio mixing, export infrastructure, and project interchange formats. The rendering architecture unifies sequence previewing, monitor playback, background rendering, and final-file export through a shared CPU/GPU execution model [crates/render/src/lib.rs:1-9, crates/gpu/src/lib.rs:1-28]. 

For detailed technical specifications, refer to the child pages linked throughout this section.

---

## 5.1 Render Graph & GPU Compositing

The rendering engine transforms project sequences and timeline states into rendered frames via `render_sequence` [crates/render/src/lib.rs:85-88] and the GPU `GpuCompositor` [crates/gpu/src/lib.rs:63-85]. Tracks composite from bottom (V1) to top, applying individual clips, effects, fixed transforms (Motion/Opacity), and transitions [crates/render/src/lib.rs:3-6]. 

The CPU compositor serves as the exact reference oracle (`crates/render::plan::execute_cpu`), while the wgpu-based GPU compositor executes `FramePlan` instances natively [crates/gpu/src/lib.rs:27]. Un-accelerated adjustment layers or complex non-dissolve transitions automatically fall back to the CPU reference path [crates/render/src/plan.rs:113-128].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Proj["Project Document Model\n(`filmcraft_project`)"] --> Plan["Frame Planner\n(`filmcraft_render::plan::plan_frame`)"]
    Plan --> CPU["CPU Reference Compositor\n(`filmcraft_render::render_sequence`)"]
    Plan --> GPU["GPU Compositor\n(`filmcraft_gpu::GpuCompositor`)"]
    CPU --> OutImg["Linear/sRGB Image Output\n(`filmcraft_render::Image`)"]
    GPU --> OutTex["wgpu Texture Resolve\n(`wgpu::TextureFormat::Rgba8Unorm`)"]
end
```

**Sources:** `[crates/render/src/lib.rs:1-9]`, `[crates/gpu/src/lib.rs:1-28]`, `[crates/render/src/plan.rs:105-128]`

For details, see [Render Graph & GPU Compositing](#5.1).

---

## 5.2 Effects & VFX

Clips and adjustment layers support both intrinsic effects (Motion, Opacity) and standard effects [crates/render/src/lib.rs:3-6]. Effects are defined with parameter schemas, supporting spatial masking (`mask::apply_effect`), keyframed parameter curves, and specialized VFX modules (blur, distort, stylize, and keying) [crates/render/src/lib.rs:13, 17, 24, 34]. 

When possible, standard effects execute inside the GPU compute shader pipeline via `LayerFx` [crates/render/src/plan.rs:39-47], maintaining high interactive playback rates. Audio effects follow an independent graph structure managed by the audio DSP subsystem [crates/render/src/lib.rs:12-13].

**Sources:** `[crates/render/src/lib.rs:12-34]`, `[crates/render/src/plan.rs:39-47]`

For details, see [Effects & VFX](#5.2).

---

## 5.3 Color Management & Lumetri

Color pipelines support wide-gamut and high dynamic range workflows, operating across working color spaces (such as Rec.2100 PQ or HLG) and monitoring output mappings [crates/render/src/lib.rs:16-17, crates/export/src/job.rs:105-113]. 

The subsystem handles 3D lookup tables (`Lut3d`), log curve transformations, Lumetri-style color grading presets, color matching heuristics, and real-time analytical scopes (vectorscopes, waveform monitors) [crates/render/src/lib.rs:15, 22-23].

```mermaid
graph TD
    subcode["Color Pipeline Space"]
    RawSrc["Decoded Media Frame\n(`filmcraft_frame::VideoFrame`)"] --> Interp["Interpret Footage\n(`ColorInfo` / `ColorSpace`)"]
    Interp --> Working["Working Color Space\n(`WorkingSpace::Rec2100Pq` / `Hlg`)"]
    Working --> Luts["3D LUTs & Lumetri Presets\n(`filmcraft_color::Lut3d`)"]
    Luts --> Output["Monitor Tone-Mapping / Scopes\n(`working_output: bool`)"]
end
```

**Sources:** `[crates/render/src/lib.rs:15-23]`, `[crates/export/src/job.rs:105-113]`

For details, see [Color Management & Lumetri](#5.3).

---

## 5.4 Audio Mixing & Mixer

Audio processing runs concurrently with the video timeline through mixer strips, submixes, and routing channels (`crates/render::mixer::LiveMix`) [crates/engine/src/previews.rs:87]. 

The mixer supports insert effects, send routing, automation lanes for parameter adjustments over time, essential sound tagging, and loudness metering (`LoudnessReport`) to comply with broadcasting standards [crates/render/src/lib.rs:25, crates/export/src/lib.rs:25].

**Sources:** `[crates/render/src/lib.rs:25]`, `[crates/engine/src/previews.rs:87]`, `[crates/export/src/lib.rs:25]`

For details, see [Audio Mixing & Mixer](#5.4).

---

## 5.5 Export Pipeline & Previews

The export architecture (`filmcraft-export`) renders sequence frame ranges in parallel batches, encodes video via registered `VideoEncoder` implementations, mixes audio, and multiplexes containers like MP4, MOV, and MXF OP1a/OP-Atom [crates/export/src/lib.rs:1-12, crates/export/src/job.rs:1-17]. 

Interactive performance relies on `PreviewStore`, which caches expensive sequence segments as ProRes QuickTime files keyed by content hashes [crates/engine/src/previews.rs:1-18]. The timeline render bar dynamically flags segments as yellow (real-time warning) or red (requires render) based on playback cost heuristics [crates/render/src/preview.rs:36-41].

```mermaid
graph TD
    subcode["Export & Preview Entity Space"]
    Project["Project Timeline\n(`filmcraft_project::Project`)"] --> Seg["Segment Evaluator\n(`filmcraft_render::preview::video_segments`)"]
    Seg --> Store["Preview Cache Manager\n(`filmcraft_engine::previews::PreviewStore`)"]
    Seg --> Exp["Step-wise Exporter\n(`filmcraft_export::Exporter`)"]
    Exp --> VEnc["Video Encoders\n(`crate::VideoEncoder`)"]
    Exp --> Mux["Multiplexer / Writer\n(`filmcraft_isobmff::Mp4Writer`)"]
    Store --> Disk["Preview Cache Files\n(`<hash>.mov` / `<hash>.wav`)"]
end
```

**Sources:** `[crates/export/src/lib.rs:1-12]`, `[crates/export/src/job.rs:1-17]`, `[crates/engine/src/previews.rs:1-18]`, `[crates/render/src/preview.rs:36-41]`

For details, see [Export Pipeline & Previews](#5.5).

---

## 5.6 Interchange Formats

To integrate with external post-production pipelines, FilmCraft provides import and export support for industry-standard interchange formats including EDL, FCP7 XML, FCPXML, OpenTimelineIO (OTIO), AAF, and OMF. These parsers map external tracks, clips, transitions, and media references directly into the native `Project` document model while handling essence resolution.

**Sources:** `[crates/export/src/lib.rs:1-180]`

For details, see [Interchange Formats](#5.6).

---

