<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 12 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [configure](configure)
- [doc/APIchanges](doc/APIchanges)
- [doc/filters.texi](doc/filters.texi)
- [doc/general_contents.texi](doc/general_contents.texi)
- [libavcodec/Makefile](libavcodec/Makefile)
- [libavcodec/adpcm.c](libavcodec/adpcm.c)
- [libavcodec/allcodecs.c](libavcodec/allcodecs.c)
- [libavcodec/codec_desc.c](libavcodec/codec_desc.c)
- [libavcodec/codec_id.h](libavcodec/codec_id.h)
- [libavcodec/internal.h](libavcodec/internal.h)
- [libavcodec/utils.c](libavcodec/utils.c)
- [libavcodec/version.h](libavcodec/version.h)
- [libavdevice/version.h](libavdevice/version.h)
- [libavfilter/Makefile](libavfilter/Makefile)
- [libavfilter/af_whisper.c](libavfilter/af_whisper.c)
- [libavfilter/allfilters.c](libavfilter/allfilters.c)
- [libavfilter/version.h](libavfilter/version.h)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)
- [libavformat/avformat.c](libavformat/avformat.c)
- [libavformat/avformat.h](libavformat/avformat.h)
- [libavformat/demux.c](libavformat/demux.c)
- [libavformat/internal.h](libavformat/internal.h)
- [libavformat/mux.c](libavformat/mux.c)
- [libavformat/options.c](libavformat/options.c)
- [libavformat/tests/mkdir.c](libavformat/tests/mkdir.c)
- [libavformat/utils.c](libavformat/utils.c)
- [libavformat/version.h](libavformat/version.h)
- [libavformat/version_major.h](libavformat/version_major.h)
- [libavutil/version.h](libavutil/version.h)
- [libswresample/version.h](libswresample/version.h)
- [libswscale/format.c](libswscale/format.c)
- [libswscale/format.h](libswscale/format.h)
- [libswscale/graph.c](libswscale/graph.c)
- [libswscale/graph.h](libswscale/graph.h)
- [libswscale/input.c](libswscale/input.c)
- [libswscale/op_list_gen_template.c](libswscale/op_list_gen_template.c)
- [libswscale/ops.c](libswscale/ops.c)
- [libswscale/ops.h](libswscale/ops.h)
- [libswscale/ops_dispatch.c](libswscale/ops_dispatch.c)
- [libswscale/ops_dispatch.h](libswscale/ops_dispatch.h)
- [libswscale/ops_internal.h](libswscale/ops_internal.h)
- [libswscale/ops_optimizer.c](libswscale/ops_optimizer.c)
- [libswscale/swscale.c](libswscale/swscale.c)
- [libswscale/swscale_unscaled.c](libswscale/swscale_unscaled.c)
- [libswscale/tests/sws_ops.c](libswscale/tests/sws_ops.c)
- [libswscale/uops.c](libswscale/uops.c)
- [libswscale/uops.h](libswscale/uops.h)
- [libswscale/uops_backend.c](libswscale/uops_backend.c)
- [libswscale/uops_list.h](libswscale/uops_list.h)
- [libswscale/uops_macros.h](libswscale/uops_macros.h)
- [libswscale/uops_macros_gen.c](libswscale/uops_macros_gen.c)
- [libswscale/uops_tmpl.c](libswscale/uops_tmpl.c)
- [libswscale/version.h](libswscale/version.h)
- [libswscale/vulkan/ops.c](libswscale/vulkan/ops.c)
- [libswscale/vulkan/spvasm.h](libswscale/vulkan/spvasm.h)
- [tests/checkasm/sw_ops.c](tests/checkasm/sw_ops.c)
- [tests/ref/fate/sws-ops-list](tests/ref/fate/sws-ops-list)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific jargon used within the FFmpeg project. It serves as a reference for onboarding engineers to navigate the relationship between multimedia theory and implementation details.

## Core Domain Terms

### Atom (or Box)
The fundamental building block of **ISOBMFF** (MP4/MOV) containers. Each atom consists of a size header and a four-character type identifier (FourCC). Atoms can be nested, forming a tree structure.
*   **Implementation**: Parsed in the MOV demuxer using `MOVParseTableEntry` which maps FourCC types to internal functions. The `mov_read_default` function handles the recursive parsing of nested atoms.
*   **Code Pointers**:
    *   `MOVParseTableEntry` definition: [libavformat/mov.c:84-87]()
    *   Default atom reader `mov_read_default`: [libavformat/mov.c:89-89]()
    *   HEIF Item parsing (specialized atoms): [libavformat/mov.c:196-209]()

### Bitstream Filter (BSF)
A component that operates on compressed data (packets) without performing full decoding. BSFs are used for bitstream transformations, such as extracting Dolby Vision RPU metadata or splitting multi-layer HEVC.
*   **Implementation**: Defined by the `AVBitstreamFilter` structure and managed via `bsf.c`. The `doc/APIchanges` file shows recent additions to the graph-based experimental bitstream filter API, including `AVBitStreamFilterContext`, `AVBitStreamFilterGraph`, `av_bsf_graph_alloc`, and `av_bsf_graph_create_filter`.
*   **Code Pointers**:
    *   BSF header: [libavcodec/Makefile:8-8]()
    *   BSF object compilation: [libavcodec/Makefile:39-39]()
    *   Dolby Vision BSF integration: [libavcodec/Makefile:104-105]()
    *   Graph-based BSF API additions: [doc/APIchanges:123-135]()

### Context
FFmpeg uses a "Context" pattern for object-oriented C. A context struct holds the state for a specific instance of a component, including options, internal state, and function pointers.
*   **Code Pointers**:
    *   `AVCodecContext`: [libavcodec/Makefile:6-6]()
    *   `AVFormatContext`: [libavformat/avformat.h:1-10]()
    *   `MpegEncContext`: [libavcodec/mpeg12enc.h:1-10]()
    *   `VulkanDeviceContext`: [libavutil/hwcontext_vulkan.h:1-10]()

Sources: [libavformat/mov.c:84-209](), [libavcodec/Makefile:6-105](), [doc/APIchanges:123-135]()

---

## Codebase-Specific Jargon

### Checkasm
The internal testing utility used to verify the correctness and performance of assembly (SIMD) optimizations. It compares the output of optimized functions against a "gold standard" C implementation and measures CPU cycles.
*   **Implementation**: Located in `tests/checkasm/`. The `configure` script allows disabling checkasm build via `--disable-checkasm`.
*   **Code Pointers**:
    *   Scaling operation tests: [tests/checkasm/sw_ops.c:1-10]()
    *   `--disable-checkasm` option: [configure:114-114]()

### FATE
The **FFmpeg Automated Testing Environment**. A regression testing suite that compares output checksums or transcode results against reference files. It is the primary gatekeeper for code quality.
*   **Implementation**: Driven by makefiles and shell scripts.
*   **Code Pointers**:
    *   Scaling operation reference: [tests/ref/fate/sws-ops-list:1]()
    *   MOV testing logic: [tests/fate/mov.mak:1-10]()
    *   `filter-scalechroma-infer` test: [tests/ref/fate/filter-scalechroma-infer:1]()

### HWAccel (Hardware Acceleration)
The infrastructure for offloading video processing to dedicated hardware (GPU/ASIC). FFmpeg abstracts various backends (Vulkan, VAAPI, D3D12, NVENC) through a unified context system.
*   **Implementation**: Backends implement `AVHWAccel` or specific device contexts like `AVVulkanDeviceContext`. The `configure` script allows listing available hardware accelerators via `--list-hwaccels` and enabling/disabling specific ones.
*   **Code Pointers**:
    *   Vulkan device features: [libavutil/hwcontext_vulkan.h:1-10]()
    *   D3D12 encoding integration: [libavcodec/Makefile:102-102]()
    *   AMF hardware integration: [libavcodec/Makefile:83-83]()
    *   `--list-hwaccels` option: [configure:69-69]()
    *   `--disable-hwaccel=NAME` and `--enable-hwaccel=NAME` options: [configure:155-156]()

Sources: [tests/checkasm/sw_ops.c:1-10](), [configure:69-156](), [libavcodec/Makefile:83-102]()

---

## Library Concepts

### Libswscale Scaling Graph
A modern architecture in `libswscale` that decomposes complex image transformations into a sequence of atomic operations (`SwsOp`). This replaces the legacy monolithic `SwsContext` for improved maintainability and backend flexibility. The `doc/APIchanges` shows the addition of `enum SwsBackend` and `SwsContext.backends` related to this system.
*   **Data Flow**:
    1.  `SwsGraph` is initialized with source and destination properties.
    2.  `ff_sws_graph_add_pass` adds processing stages (scaling, colorspace conversion).
    3.  `ff_sws_ops_compile` generates an optimized operation list based on available backends.
    4.  Backends (C, x86, AArch64, Vulkan) execute the operations via the dispatch system.
*   **Operations**: The `SwsOp` enum defines various micro-operations like `SWS_OP_READ`, `SWS_OP_WRITE`, `SWS_OP_SWAP_BYTES`, `SWS_OP_UNPACK`, `SWS_OP_PACK`, `SWS_OP_LSHIFT`, `SWS_OP_RSHIFT`, `SWS_OP_CLEAR`, `SWS_OP_CONVERT`, `SWS_OP_MIN`, `SWS_OP_MAX`, `SWS_OP_SCALE`, `SWS_OP_LINEAR`, `SWS_OP_DITHER`, `SWS_OP_FILTER_H`, `SWS_OP_FILTER_V`, and `SWS_OP_LUT_3D`.
*   **Optimization**: The `ops_optimizer.c` module attempts to commute and combine operations for efficiency, for example, `op_commute_clear` and `op_commute_swizzle`.

**Diagram: Scaling Graph Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Image"] --> B["Processing Pipeline"]
        B --> C["Output Image"]
    end

    subgraph "Code Entity Space"
        direction LR
        SwsFrame_Input["SwsFrame (Input)"] --> SwsGraph_Create["ff_sws_graph_create()"]
        SwsGraph_Create --> SwsGraph_AddPass["ff_sws_graph_add_pass()"]
        SwsGraph_AddPass --> SwsPass_Compile["ff_sws_ops_compile()"]
        SwsPass_Compile --> SwsCompiledOp_Dispatch["SwsCompiledOp (Dispatch)"]

        SwsCompiledOp_Dispatch -- "backend_c" --> Backend_C["backend_c"]
        SwsCompiledOp_Dispatch -- "backend_x86" --> Backend_X86["backend_x86"]
        SwsCompiledOp_Dispatch -- "backend_aarch64" --> Backend_AArch64["backend_aarch64"]
        SwsCompiledOp_Dispatch -- "backend_spirv" --> Backend_SPIRV["backend_spirv"]

        Backend_C --> SwsFrame_Output["SwsFrame (Output)"]
        Backend_X86 --> SwsFrame_Output
        Backend_AArch64 --> SwsFrame_Output
        Backend_SPIRV --> SwsFrame_Output

        SwsGraph_Create -- "SwsGraph" --> SwsGraph_Obj["SwsGraph Object"]
        SwsGraph_AddPass -- "SwsPass" --> SwsPass_Obj["SwsPass Object"]
        SwsPass_Compile -- "SwsOpList" --> SwsOpList_Obj["SwsOpList Object"]
    end

    B -- "Implemented by" --> SwsGraph_Obj
```
*   Sources: [libswscale/graph.c:191-223](), [libswscale/ops.c:42-54](), [libswscale/graph.h:1-20](), [libswscale/ops_dispatch.c:106-126](), [doc/APIchanges:145-146](), [libswscale/ops.c:73-93](), [libswscale/ops_optimizer.c:41-169]()

### Send/Receive API
The standard asynchronous pattern for encoding and decoding. Packets are "sent" to a codec, and frames are "received" (or vice versa for encoding). This handles complex cases like B-frame reordering and hardware latency.
*   **Implementation**: Centralized in `decode.c` and `encode.c`.
*   **Code Pointers**:
    *   Decoding: `avcodec_send_packet` logic in [libavcodec/Makefile:44-44]()
    *   Encoding: `avcodec_send_frame` logic in [libavcodec/Makefile:47-47]()

Sources: [libswscale/graph.c:191-223](), [libswscale/ops.c:42-93](), [libavcodec/Makefile:44-47]()

---

## System Abbreviations

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **CTU** | Coding Tree Unit | The basic processing unit of VVC video decoding [libavcodec/vvc/vvc.h:1-10](). |
| **DPB** | Decoded Picture Buffer | Buffer used to store reference frames for inter-prediction [libavutil/vulkan.c:108-111](). |
| **FourCC** | Four Character Code | A 32-bit identifier used to specify media formats [libavformat/mov.c:84-85](). |
| **SPS/PPS/VPS** | Sequence/Picture/Video Parameter Sets | Metadata structures containing configuration for H.26x streams [libavcodec/hevc/hevc.h:1-10](). |
| **SIMD** | Single Instruction, Multiple Data | CPU instructions (AVX, NEON) used for performance [libswscale/ops.c:44-48](). |
| **IAMF** | Immersive Audio Model and Formats | Standard for spatial audio in containers like MP4. Recent API changes include new frame side data types for IAMF mix gain, demixing info, and reconstruction gain parameters [doc/APIchanges:40-42](). |
| **STUN** | Session Traversal Utilities for NAT | Protocol used in WebRTC/WHIP for discovery [libavformat/whip.c:80-81](). |

Sources: [libavformat/mov.c:84-85](), [libswscale/ops.c:44-48](), [doc/APIchanges:40-42]()

---

## Component Mapping

The following diagram bridges high-level system components to their primary code entities within the `ffmpeg` tool and libraries.

**Diagram: System Component to Code Entity Mapping**
```mermaid
graph LR
    subgraph "System Component"
        Muxer["Muxer"]
        Demuxer["Demuxer"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        Filter["Filter"]
        Scheduler["Scheduler"]
    end

    subgraph "Code Entity"
        AVFormatContext_Obj["AVFormatContext (libavformat)"]
        AVCodecContext_Obj["AVCodecContext (libavcodec)"]
        AVFilterGraph_Obj["AVFilterGraph (libavfilter)"]
        Scheduler_Obj["Scheduler (fftools/ffmpeg.c)"]
    end

    Muxer --- AVFormatContext_Obj
    Demuxer --- AVFormatContext_Obj
    Decoder --- AVCodecContext_Obj
    Encoder --- AVCodecContext_Obj
    Filter --- AVFilterGraph_Obj
    Scheduler --- Scheduler_Obj

    AVFormatContext_Obj -- "Defined in" --> libavformat_h["libavformat/avformat.h"]
    AVFormatContext_Obj -- "Implemented in" --> mov_c["libavformat/mov.c"]
    AVCodecContext_Obj -- "Defined in" --> libavcodec_h["libavcodec/avcodec.h"]
    AVCodecContext_Obj -- "Registered via" --> allcodecs_c["libavcodec/allcodecs.c"]
    AVFilterGraph_Obj -- "Defined in" --> libavfilter_h["libavfilter/avfilter.h"]
    AVFilterGraph_Obj -- "Implemented in" --> avfiltergraph_c["libavfilter/avfiltergraph.c"]
    Scheduler_Obj -- "Defined in" --> ffmpeg_h["fftools/ffmpeg.h"]
    Scheduler_Obj -- "Implemented in" --> ffmpeg_c["fftools/ffmpeg.c"]
```
*   Sources: [libavformat/mov.c:84-91](), [libavcodec/allcodecs.c:1-20](), [libavcodec/Makefile:4-11](), [libavformat/version.h:1-45](), [libavfilter/version.h:1-45]()

---

## Technical Specifications References

*   **VVC (H.266)**: The successor to HEVC, featuring more complex CTU processing and inter-prediction. Implementation includes CTU-level logic and high-level decoding [libavcodec/vvc/vvc.h:1-10](), [libavcodec/vvc/ctu.c:1-20](). The `Changelog` indicates VVC decoder support for SCC (Screen Content Coding) and Intel QSV-accelerated VVC decoding.
*   **FFV1**: A lossless video codec designed by FFmpeg, using range coding and Golomb-Rice coding. It supports hardware acceleration via Vulkan [libavcodec/ffv1enc.c:39-43](), [libavcodec/vulkan_ffv1.c:1-20](). The `Changelog` also mentions a FFV1 parser.
*   **Dolby Vision**: Metadata handling for high dynamic range video, including RPU (Reference Processing Unit) parsing and encoding [libavcodec/Makefile:104-105](). The `Changelog` notes a bitstream filter to split Dolby Vision multi-layer HEVC.
*   **ISOBMFF**: The base specification for MOV and MP4 files, defined by atoms/boxes [libavformat/mov.c:69-70]().
*   **WHIP**: WebRTC-HTTP ingestion protocol for low-latency streaming, implementing ICE, STUN, and DTLS/SRTP handshakes [libavformat/whip.c:1-195]().
*   **Vulkan Acceleration**: A cross-platform API for GPU execution. FFmpeg uses it for decoding (H.264, HEVC, AV1) and filtering [libavutil/hwcontext_vulkan.h:1-10](), [libavutil/vulkan.c:151-175](). The `Changelog` highlights Vulkan compute codec optimizations, `swscale` Vulkan support, and specific Vulkan encoders/filters like H.264, H.265, AV1, and `vf_fruc_vulkan`. The `libswscale/vulkan/ops.c` file details the Vulkan backend for `libswscale` operations.

Sources: [libavcodec/Makefile:104-105](), [libavformat/mov.c:69-70](), [libswscale/vulkan/ops.c:1-189](), [Changelog:5-9]()