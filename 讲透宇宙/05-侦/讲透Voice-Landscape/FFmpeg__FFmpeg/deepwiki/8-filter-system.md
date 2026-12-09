<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 8 Filter System · fetched 2026-12-09 -->

# Filter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavfilter/audio.c](libavfilter/audio.c)
- [libavfilter/avfilter.c](libavfilter/avfilter.c)
- [libavfilter/avfilter.h](libavfilter/avfilter.h)
- [libavfilter/avfilter_internal.h](libavfilter/avfilter_internal.h)
- [libavfilter/avfiltergraph.c](libavfilter/avfiltergraph.c)
- [libavfilter/formats.c](libavfilter/formats.c)
- [libavfilter/formats.h](libavfilter/formats.h)
- [libavfilter/framepool.c](libavfilter/framepool.c)
- [libavfilter/vf_hwupload_cuda.c](libavfilter/vf_hwupload_cuda.c)
- [libavfilter/video.c](libavfilter/video.c)
- [libavfilter/video.h](libavfilter/video.h)
- [libavutil/framepool.c](libavutil/framepool.c)
- [libavutil/framepool.h](libavutil/framepool.h)
- [libswscale/framepool.c](libswscale/framepool.c)
- [tests/fate/filter-video.mak](tests/fate/filter-video.mak)
- [tests/filtergraphs/concat-next-last](tests/filtergraphs/concat-next-last)
- [tests/ref/fate/filter-concat-next-last](tests/ref/fate/filter-concat-next-last)
- [tests/ref/fate/filter-scale-premultiply](tests/ref/fate/filter-scale-premultiply)
- [tests/ref/fate/filter-vignette-wavelet](tests/ref/fate/filter-vignette-wavelet)
- [tests/ref/fate/filter-vignette-wavelet-decimated](tests/ref/fate/filter-vignette-wavelet-decimated)

</details>



## Purpose and Scope

This page provides a high-level overview of the `libavfilter` audio and video filtering subsystem in FFmpeg. The filtering framework models media processing as a directed graph of nodes (`AVFilterContext`) connected by typed links (`AVFilterLink`), allowing flexible frame manipulation, format negotiation, and pipeline execution [libavfilter/avfilter.h:28-36](). 

This is a parent page covering the architectural fundamentals. For detailed specifications and deep dives into specific domains, refer to the child pages:
- [Filter Architecture and Graph System](#8.1) — Detailed graph lifecycle, format negotiation, frame pooling, activation model, and thread scheduling.
- [Video Filters](#8.2) — Survey of video transformations, GPU rendering (`libplacebo`), vector graphics (`drawvg`), scaling, and SIMD filters.
- [Audio Filters](#8.3) — Audio manipulation, EBU R128 loudness, IIR filters, spectral visualization, and DNN-based frameworks.
- [Filter Graph Syntax](#8.4) — String grammar, link labeling, timeline expressions, and graph visualization utilities (`graph2dot`).

Sources: [libavfilter/avfilter.h:28-36]()

---

## Filter Architecture and Graph System

`libavfilter` manages the creation, configuration, linking, and execution of filter graphs [libavfilter/avfiltergraph.c:85-143](). The core architecture revolves around static filter definitions (`AVFilter`), runtime instances (`AVFilterContext`), directed connections (`AVFilterLink`), and endpoints (`AVFilterPad`) [libavfilter/avfilter.h:71-455]().

```mermaid
graph TD
    subgraph "Graph Layer"
        AVFilterGraph["AVFilterGraph (libavfilter/avfiltergraph.c)"]
        FFFilterGraph["FFFilterGraph (libavfilter/avfilter_internal.h)"]
    end
    subgraph "Node Layer"
        AVFilterContext["AVFilterContext (libavfilter/avfilter.h)"]
        AVFilter["AVFilter (libavfilter/avfilter.h)"]
    end
    subgraph "Connection Layer"
        AVFilterLink["AVFilterLink (libavfilter/avfilter.h)"]
        AVFilterFormats["AVFilterFormats (libavfilter/formats.h)"]
    end

    AVFilterGraph --> AVFilterContext
    AVFilterContext --> AVFilter
    AVFilterContext --> AVFilterLink
    AVFilterLink --> AVFilterFormats
```
Sources: [libavfilter/avfiltergraph.c:85-143](), [libavfilter/avfilter.h:71-455](), [libavfilter/formats.h:64-70]()

Format negotiation automatically resolves pixel and sample formats, channel layouts, and color metadata across links, inserting conversion filters (such as scale or aresample) when necessary [libavfilter/formats.h:64-70](). 

For full details on graph construction, format negotiation algorithms, frame pools (`FFFramePool`), the activation scheduler (`ff_filter_activate`), and timeline management, see [Filter Architecture and Graph System](#8.1).

Sources: [libavfilter/avfiltergraph.c:85-143](), [libavfilter/formats.h:64-70]()

---

## Video Filters

The video filtering subsystem provides a vast array of spatial, temporal, and color transformations. Filters process `AVFrame` structures containing video planes, metadata, and hardware frame contexts [libavfilter/video.h:1-40]().

```mermaid
graph TD
    subgraph "Video Processing"
        vf_scale["vf_scale.c (Scaling)"]
        vf_libplacebo["vf_libplacebo.c (GPU Rendering)"]
        vf_drawvg["vf_drawvg.c (Vector Graphics)"]
        vf_hwupload_cuda["vf_hwupload_cuda.c (CUDA Upload)"]
    end

    AVFilterContext["AVFilterContext"] --> vf_scale
    AVFilterContext --> vf_libplacebo
    AVFilterContext --> vf_drawvg
    AVFilterContext --> vf_hwupload_cuda
```
Sources: [libavfilter/vf_hwupload_cuda.c:35-202](), [libavfilter/video.h:1-40]()

Common video operations include resizing, format conversion, cropping, deinterlacing (`yadif`, `bwdif`), GPU-accelerated rendering via `libplacebo`, vector graphics scripting via `drawvg`, and hardware memory uploads (`hwupload_cuda`) [tests/fate/filter-video.mak:4-94]().

For detailed coverage of GPU filters, vector rendering, scaling implementations, and SIMD optimizations, see [Video Filters](#8.2).

Sources: [tests/fate/filter-video.mak:4-94](), [libavfilter/vf_hwupload_cuda.c:35-202]()

---

## Audio Filters

The audio filtering subsystem processes multi-channel audio buffers, sample rates, and channel layouts [libavfilter/audio.c:34-120](). It supports audio resampling, channel mixing, dynamic range compression, fades, IIR/FIR filtering, loudness measurement (`ebur128`), and neural network-based processing models [libavfilter/audio.c:87-120]().

For detailed documentation on audio manipulation filters, EBU R128 loudness standards, spectral visualization, and DNN filter integrations, see [Audio Filters](#8.3).

Sources: [libavfilter/audio.c:34-120]()

---

## Filter Graph Syntax

Filtergraphs can be assembled programmatically or parsed from human-readable description strings. The string syntax supports node chaining, multi-input/output label routing, framesync parameterization, and per-filter timeline control expressions (`enable='between(t,0,10)'`) [libavfilter/avfiltergraph.c:49-65]().

For complete details on graph string grammar, link labeling rules, timeline expression evaluation, and graph visualization tools (`graph2dot`), see [Filter Graph Syntax](#8.4).

Sources: [libavfilter/avfiltergraph.c:49-65](), [libavfilter/avfilter_internal.h:121-127]()

---

