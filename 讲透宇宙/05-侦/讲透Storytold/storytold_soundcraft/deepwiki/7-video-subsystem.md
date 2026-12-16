<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 7 Video Subsystem · fetched 2026-11-16 -->

# Video Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/video/Cargo.toml](crates/video/Cargo.toml)
- [crates/video/src/convert.rs](crates/video/src/convert.rs)

</details>



The `soundcraft-video` crate provides container demuxing (MP4/MOV), multi-format video decoding (H.264, ProRes, Motion JPEG), and high-performance color conversion to RGBA (`[crates/video/Cargo.toml:1-26]()`). It supplies the DAW timeline with synchronized video frames, thumbnails, and playback facilities necessary for post-production and film scoring workflows.

For detailed information on the decoding pipeline, see [H.264 Decoder](#7.1). For details on DAW tracks, UI windows, and synchronization, see [Video Integration in the DAW](#7.2).

---

## Architecture and Sub-Topics

The video subsystem is structured around container parsing, decoding raw bitstreams into planar Y'CbCr formats, and transforming those planes into packed RGBA buffers suitable for UI rendering via egui or image export. 

```mermaid
title "Video Subsystem Component Architecture"
graph TD
    Container["MP4 / MOV Container Demuxer"] -->|Encoded Bitstream| H264Dec["soundcraft-video H.264 Decoder (#7.1)"]
    H264Dec -->|Planar Y'CbCr| Convert["crates/video/src/convert.rs planar_to_rgba"]
    Convert -->|Packed RGBA| Scale["crates/video/src/convert.rs scale_rgba"]
    Scale -->|Scaled RGBA| DAW["Video Integration (#7.2) / UI Window"]
```
Sources: `crates/video/Cargo.toml:1-27`, `crates/video/src/convert.rs:1-171`

---

## Pixel Conversion and Color Spaces

The video subsystem includes a dedicated color conversion module (`[crates/video/src/convert.rs:1-55]`) that maps planar Y'CbCr frames into packed RGBA buffers (`[crates/video/src/convert.rs:59-87]()`). 

Key components of the conversion pipeline include:
- **Matrix Coefficients**: `Matrix` struct (`[crates/video/src/convert.rs:4-11]`) constructs conversion matrices supporting both BT.601 (SD) and BT.709 (HD) specifications, handling both limited range (`16..235`) and full range (`0..255`) encodings (`[crates/video/src/convert.rs:13-37]`).
- **Planar to RGBA**: `planar_to_rgba` (`[crates/video/src/convert.rs:59-87]`) processes subsampled chroma planes (such as 4:2:0 or 4:2:2 formats) and outputs a contiguous RGBA buffer.
- **Downscaling**: `scale_rgba` (`[crates/video/src/convert.rs:89-128]`) performs area-average downscaling or nearest-neighbor upscaling to generate low-resolution timeline thumbnails efficiently.

```mermaid
title "Pixel Conversion Data Flow"
graph LR
    YUV["Planar Y'CbCr Planes"] --> Conv["Matrix::rgb & planar_to_rgba"]
    Conv --> RGBA["Packed RGBA Buffer"]
    RGBA --> Down["scale_rgba Thumbnailer"]
    Down --> UI["egui Texture Canvas"]
```
Sources: `crates/video/src/convert.rs:1-171`

---

## Child Pages

- [H.264 Decoder](#7.1) — Bitstream parsing, CAVLC/CABAC entropy decoding, intra/inter prediction, deblocking, and DPB management.
- [Video Integration in the DAW](#7.2) — Video tracks, import/relink, playback sync, and the dedicated video window.

---

