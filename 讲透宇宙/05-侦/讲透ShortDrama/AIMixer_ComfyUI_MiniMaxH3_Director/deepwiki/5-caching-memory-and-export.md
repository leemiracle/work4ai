<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 5 Caching, Memory and Export · fetched 2026-11-12 -->

# Caching, Memory and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/segment_cache.py

</details>



This section provides an architectural overview of the disk caching, VRAM management, and media export subsystems within `ComfyUI_MiniMaxH3_Director`. These components ensure that long-running multi-segment generations remain resilient to interruptions, memory-efficient during heavy inference tasks, and capable of producing structured progressive exports.

For deep technical details, implementation specifics, and configuration parameters, see the child pages:
- [Segment Disk Cache and Fingerprints](#5.1)
- [Video and Audio Export](#5.2)
- [VRAM Cleanup and Live Preview](#5.3)

---

## 5.1 Segment Disk Cache and Fingerprints

The disk caching subsystem persists segment decode outputs (tensors, audio arrays, handoff metadata, and frames) to allow partial re-runs and immediate segment recovery without full pipeline re-execution [director/segment_cache.py:1-11](). Cache keys are dynamically hashed based on segment fingerprints, prompt structures, reference counts, and source video identity [director/segment_cache.py:50-67,89-108]. 

Frames are written losslessly via `lib/frames_ffv1` into `.mkv` payloads, supporting both first-pass and final renders [director/segment_cache.py:3-7]. The caching layer employs robust directory normalization [director/segment_cache.py:155-178] and atomic write patterns to ensure multi-threaded or interrupted jobs do not corrupt stored assets.

For details, see [Segment Disk Cache and Fingerprints](#5.1).

```mermaid
graph TD
    sub51["Segment Disk Cache Subsystem"]
    Plan["DirectorPlan"] --> CacheMgr["segment_cache.py"]
    CacheMgr --> FP["compute_segment_fingerprint"]
    CacheMgr --> FFV1["encode_frames_ffv1"]
    CacheMgr --> Disk[(minimax_seg_cache)]
    
    style sub51 fill:none,stroke:#000,stroke-width:1px
    style Plan fill:none,stroke:#000,stroke-width:1px
    style CacheMgr fill:none,stroke:#000,stroke-width:1px
    style FP fill:none,stroke:#000,stroke-width:1px
    style FFV1 fill:none,stroke:#000,stroke-width:1px
    style Disk fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-67`

---

## 5.2 Video and Audio Export

The export subsystem compiles processed latent sequences and audio streams into standard production-ready container formats. Progressive segment MP4 export stitches segments together sequentially, handling seam alignments and frame-rate conversions [director/segment_cache.py:1-11]. 

Media generation coordinates through dedicated I/O helpers located in the library layer, managing multi-track audio mapping, sample rate resampling, and container multiplexing via external binaries like FFmpeg.

For details, see [Video and Audio Export](#5.2).

```mermaid
graph TD
    sub52["Video and Audio Export Subsystem"]
    ExecOut["Execution Outputs"] --> VideoExport["video_export.py"]
    VideoExport --> VideoIO["video_io.py"]
    VideoExport --> AudioIO["audio_io.py"]
    VideoIO --> FinalFile["MP4 / MKV Container"]
    
    style sub52 fill:none,stroke:#000,stroke-width:1px
    style ExecOut fill:none,stroke:#000,stroke-width:1px
    style VideoExport fill:none,stroke:#000,stroke-width:1px
    style VideoIO fill:none,stroke:#000,stroke-width:1px
    style AudioIO fill:none,stroke:#000,stroke-width:1px
    style FinalFile fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-11`

---

## 5.3 VRAM Cleanup and Live Preview

Managing memory constraints during high-resolution UNET and VAE decoding is critical for multi-segment pipelines. The VRAM cleanup utilities (`vram_cleanup.py`) execute explicit garbage collection and cache flushing stages between pipeline iterations to prevent out-of-memory (OOM) faults.

Simultaneously, the live preview system (`tae_preview.py` and `progress.py`) generates lightweight, real-time WebP previews using Tiny AutoEncoders (TAE) during active sampling phases, streaming progress updates directly back to the ComfyUI frontend interface without heavy decoding overhead.

For details, see [VRAM Cleanup and Live Preview](#5.3).

```mermaid
graph TD
    sub53["Memory and Live Preview Subsystem"]
    Sampling["Sampling Loop"] --> TAEPreview["tae_preview.py"]
    Sampling --> VRAMClean["vram_cleanup.py"]
    TAEPreview --> WebUI["Frontend WebP Stream"]
    VRAMClean --> TorchGC["torch.cuda.empty_cache"]
    
    style sub53 fill:none,stroke:#000,stroke-width:1px
    style Sampling fill:none,stroke:#000,stroke-width:1px
    style TAEPreview fill:none,stroke:#000,stroke-width:1px
    style VRAMClean fill:none,stroke:#000,stroke-width:1px
    style WebUI fill:none,stroke:#000,stroke-width:1px
    style TorchGC fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-11`

---

