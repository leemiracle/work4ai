<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 9 Media I/O, Codecs and Interchange · fetched 2026-11-16 -->

# Media I/O, Codecs and Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/relink.rs](crates/engine/src/commands/relink.rs)
- [crates/host/tests/footage_reload.rs](crates/host/tests/footage_reload.rs)
- [crates/media/Cargo.toml](crates/media/Cargo.toml)
- [crates/media/src/exr_channels.rs](crates/media/src/exr_channels.rs)
- [crates/media/src/lib.rs](crates/media/src/lib.rs)
- [crates/media/src/pool.rs](crates/media/src/pool.rs)
- [crates/media/src/probe.rs](crates/media/src/probe.rs)
- [crates/media/tests/footage.rs](crates/media/tests/footage.rs)
- [crates/ui-egui/tests/ui_menus.rs](crates/ui-egui/tests/ui_menus.rs)

</details>



This page provides a high-level overview of how EffectCraft handles media input and output, including decoding a wide variety of media formats, encoding video and audio, supporting document formats, and facilitating timeline interchange with other applications. It acts as a parent page linking to more detailed child pages devoted to each specific topic.

EffectCraft’s media processing capabilities form a critical part of its functionality, enabling users to import footage of many types, interact flexibly with compositions, and export rendered frames and animations in diverse formats. Central to this are the `effectcraft-media`, `effectcraft-export`, and `interchange` crates as well as integrations with external libraries like FilmCraft codecs.

---

## Media Layer and Footage Sources

The media layer (core implemented in the `effectcraft-media` crate) handles probing, opening, and decoding media files and image sequences. It supports video, still images, audio, and complex layered assets such as OpenEXR channels and 3D models.

At its heart is the `MediaPool` structure, which provides memory-budgeted, least-recently-used (LRU) caching of decoded frames, allowing efficient random and sequential access during playback and rendering [crates/media/src/pool.rs:1-174](). `MediaPool` also implements the `FootageSource` trait from the rendering engine, enabling consistent frame requests across different footage types [crates/media/src/lib.rs:5-7](). This design ensures smooth playback and compositing with managed memory use.

Media probing is used to describe footage metadata such as resolution, frame rate, duration, alpha mode, color profile, and codec. This is implemented in `probe` and `probe_bytes` functions which support a wide range of formats, including video containers and codecs powered by FilmCraft’s pure-Rust codec crates, image sequences, stills formats, audio files, and 3D models [crates/media/src/probe.rs:1-164](). OpenEXR channel parsing for auxiliary passes (e.g., depth, normals, Cryptomatte) is handled separately by the `exr_channels` module using the Rust `exr` crate [crates/media/src/exr_channels.rs:1-143]().

Decoding supports conversion into an internal linear premultiplied `Image` format with appropriate color space handling, making it ready for compositing and effects. Audio samples are also accessible with resampling and caching.

For details, see [Media Layer and Footage Sources](#9.1).

---

## Render Queue and Export

EffectCraft offers a robust Render Queue system for exporting compositions to disk or other sinks. Users configure render jobs with settings for output format, codec, resolution, and other parameters, then submit these jobs to an asynchronous queue managed by the `effectcraft-engine` crate [crates/engine/src/render_queue.rs:1-8](). The actual encoding and muxing operations are delegated to the `effectcraft-export` crate, which includes exporters for WebM, MP4 (H.264, HEVC), AV1, ProRes, and image sequences, all implemented in pure Rust [crates/export/src/lib.rs:1-13]().

The render workflow involves preparation of frame rendering pipelines, parallelized frame computation, feeding video and audio frames into encoders, and multiplexing streams into container formats. The engine tracks progress and cancellation, providing real-time status updates [crates/engine/src/render_queue.rs:57-69](). The `FileExporter` implementation in the `effectcraft-host` crate wraps this for desktop filesystem output [crates/host/src/lib.rs:26-79]().

### Render Queue High-Level Diagram

```mermaid
graph TD
    User["User adds Comp to Render Queue"] --> RQItem["RenderQueueItem"];
    RQItem --> RS["RenderSettings"];
    RQItem --> OM["OutputModule"];
    OM --> OF["OutputFormat"];
    OM --> CO["Codec Options"];
    OM --> PT["Output Path Template"];
    RQItem --> Start["Session::start_render_job"];
    Start --> Job["JobShared: progress, cancel"];
    Job --> EAsync["Exporter::export_async"];
    EAsync --> ExporterCrate["effectcraft-export::export_async"];
    ExporterCrate --> Pipeline["Pipeline: Render Settings, Field Rendering, Crop, Resize"];
    Pipeline --> FrameRender["Parallel Frame Rendering"];
    FrameRender --> Encoders["Encoder: Video/Audio"];
    Encoders --> Muxer["Muxer: WebM, MP4, etc."];
    Muxer --> Output["Output File/Sink"];
    Output --> Report["Report ExportResult"];
    Report --> Job;
    Job --> Poll["Session::poll_render"];
    Poll --> Update["Update Project RenderStatus"];

    subgraph Engine ["Engine (crates/engine)"]
        Start; Job; Poll; Update;
    end

    subgraph Host ["Host (crates/host)"]
        EAsync;
    end

    subgraph Export ["Export (crates/export)"]
        ExporterCrate; Pipeline; FrameRender; Encoders; Muxer; Output; Report;
    end

    subgraph Project ["Project (crates/project)"]
        RQItem; RS; OM; OF; CO; PT; Update;
    end
```

---

### Pure-Rust Video Encoders

EffectCraft maintains pure-Rust implementations of several major video codecs integrated into the export pipeline:

- **VP9**: rate control, transforms, prediction, entropy coding implemented natively
- **HEVC** (H.265): complex transforms and CABAC entropy coding
- **AV1**: advanced coding with prediction modes and probabilistic entropy coding

They are developed in dedicated crates and included as Git dependencies in `effectcraft-export` [crates/export/Cargo.toml:22-24](). Continuous oracle tests verify encoding-decoding fidelity using ffmpeg as an external comparator [crates/export/tests/hevc_av1_roundtrip.rs:1-6]().

---

### Opus Audio Encoder

The Opus audio encoder is implemented purely in Rust (`effectcraft-opusenc`), covering SILK and CELT modes, resampling, and dynamic mode selection for voice/music interpolation. It is integrated for audio encoding in the export pipeline supporting WebM and other containers [crates/export/Cargo.toml:21](), [crates/export/src/webm.rs:126-134]().

For details, see [Render Queue and Export](#9.2), [Pure-Rust Video Encoders](#9.2.1), and [Opus Audio Encoder](#9.2.2).

---

## Document Formats: PSD, PDF, SVG, Lottie, Models

EffectCraft supports multiple document and graphical asset formats both for import and export, facilitating flexible content usage within projects:

- **PSD (Photoshop Document)**: Layered import and PSD parsing through `effectcraft-psd` crate enables complex layered assets to be used natively.
- **PDF/PostScript**: Parsing includes support for Compact Font Format (CFF) fonts.
- **SVG (Scalable Vector Graphics)**: Rasterized at arbitrary scales via `effectcraft-svg`.
- **Lottie**: Import of vector-based animations.
- **3D Models**: glTF, OBJ, STL, and FBX models are loaded using `effectcraft-model` crate, supporting advanced 3D compositions and shaders [crates/media/src/lib.rs:60-61]().

These document formats are integrated into the `effectcraft-media` crate’s probing and decoding facilities, ensuring that imported assets can be treated as footage where appropriate.

For details, see [Document Formats: PSD, PDF, SVG, Lottie, Models](#9.3).

---

## Timeline Interchange

The `interchange` crate provides import and export functionality for exchanging timeline data with other professional video and motion graphics software. Supported formats include:

- **FCPXML** (Final Cut Pro XML)
- **OTIO** (Open Timeline I/O)
- **EDL** (Edit Decision List)
- **AAF/OMF** (Advanced Authoring Format/Open Media Framework)

This subsystem maps these formats into EffectCraft’s internal project and composition model, enabling import of editor timelines and export for collaboration and compatibility purposes. It supports complex timeline features such as compositions, layers, keyframes, and effects [crates/interchange/src/lib.rs]().

For details, see [Timeline Interchange](#9.4).

---

# Summary Diagram: Media I/O Landscape in EffectCraft Code

```mermaid
graph TD
    MediaPool[["MediaPool\n(crates/media/src/pool.rs)"]]
    FootageSource[["FootageSource trait\n(crates/render/src/eval.rs:41)"]]
    Probe[["probe / probe_bytes\n(crates/media/src/probe.rs)"]]
    EXRChannels[["EXR Channels\n(crates/media/src/exr_channels.rs)"]]
    ExporterTrait[["Exporter trait\n(crates/engine/src/render_queue.rs:57-69)"]]
    FileExporter[["FileExporter\n(crates/host/src/lib.rs:26-79)"]]
    ExportAsync[["effectcraft-export::export_async\n(crates/export/src/lib.rs:1-13)"]]
    VideoEncoders[["Pure-Rust Video Encoder crates\n(crates/export/Cargo.toml)"]]
    OpusEncoder[["Opus Audio Encoder\n(crates/export/src/webm.rs:126-134)"]]
    DocFormats[["Document Formats\n(crates/media + psd/svg/pdf/model crates)"]]
    TimelineIC[["Timeline Interchange\n(crates/interchange)"]]

    MediaPool --> FootageSource
    Probe --> MediaPool
    EXRChannels --> MediaPool
    ExporterTrait --> FileExporter
    FileExporter --> ExportAsync
    ExportAsync --> VideoEncoders
    ExportAsync --> OpusEncoder
    DocFormats --> MediaPool
    TimelineIC --> ExporterTrait
```

---

# References and Sources

- MediaPool and footage caching — [crates/media/src/pool.rs:1-174]()
- Media probing and source description — [crates/media/src/probe.rs:1-164]()
- Media crate overview and imports — [crates/media/src/lib.rs:1-101]()
- EXR channel parsing and Cryptomatte support — [crates/media/src/exr_channels.rs:1-143]()
- Render queue model and exporter trait — [crates/engine/src/render_queue.rs:1-69]()
- FileExporter for desktop output — [crates/host/src/lib.rs:26-79]()
- Export crate async export pipeline — [crates/export/src/lib.rs:1-13]()
- Pure-Rust video encoders in export — [crates/export/Cargo.toml:22-24]()
- Opus audio encoding implementation — [crates/export/src/webm.rs:126-134]()
- Document format integration from media crate — [crates/media/src/lib.rs:60-61]()
- Timeline interchange crate (interchange) — [crates/interchange/src/lib.rs]()

---

For full technical details and examples, please see the child pages:

- [Media Layer and Footage Sources](#9.1)  
- [Render Queue and Export](#9.2)  
- [Document Formats: PSD, PDF, SVG, Lottie, Models](#9.3)  
- [Timeline Interchange](#9.4)

---

