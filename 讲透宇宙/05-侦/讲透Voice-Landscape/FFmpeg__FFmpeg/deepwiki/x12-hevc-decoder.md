<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page HEVC Decoder · fetched 2026-12-09 -->

# HEVC Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/decoders.texi](doc/decoders.texi)
- [libavcodec/aacsbrdata.h](libavcodec/aacsbrdata.h)
- [libavcodec/av1dec.c](libavcodec/av1dec.c)
- [libavcodec/cbs_vp9.h](libavcodec/cbs_vp9.h)
- [libavcodec/error_resilience.c](libavcodec/error_resilience.c)
- [libavcodec/error_resilience.h](libavcodec/error_resilience.h)
- [libavcodec/h261.c](libavcodec/h261.c)
- [libavcodec/h261.h](libavcodec/h261.h)
- [libavcodec/h261dec.c](libavcodec/h261dec.c)
- [libavcodec/h2645_sei.c](libavcodec/h2645_sei.c)
- [libavcodec/h2645_sei.h](libavcodec/h2645_sei.h)
- [libavcodec/h264_cavlc.c](libavcodec/h264_cavlc.c)
- [libavcodec/h264_direct.c](libavcodec/h264_direct.c)
- [libavcodec/h264_picture.c](libavcodec/h264_picture.c)
- [libavcodec/h264_ps.h](libavcodec/h264_ps.h)
- [libavcodec/h264_sei.c](libavcodec/h264_sei.c)
- [libavcodec/h264_slice.c](libavcodec/h264_slice.c)
- [libavcodec/h264dec.c](libavcodec/h264dec.c)
- [libavcodec/h264dec.h](libavcodec/h264dec.h)
- [libavcodec/h274.c](libavcodec/h274.c)
- [libavcodec/h274.h](libavcodec/h274.h)
- [libavcodec/hevc/Makefile](libavcodec/hevc/Makefile)
- [libavcodec/hevc/cabac.c](libavcodec/hevc/cabac.c)
- [libavcodec/hevc/filter.c](libavcodec/hevc/filter.c)
- [libavcodec/hevc/hevcdec.c](libavcodec/hevc/hevcdec.c)
- [libavcodec/hevc/hevcdec.h](libavcodec/hevc/hevcdec.h)
- [libavcodec/hevc/mvs.c](libavcodec/hevc/mvs.c)
- [libavcodec/hevc/parse.c](libavcodec/hevc/parse.c)
- [libavcodec/hevc/parser.c](libavcodec/hevc/parser.c)
- [libavcodec/hevc/ps.c](libavcodec/hevc/ps.c)
- [libavcodec/hevc/ps.h](libavcodec/hevc/ps.h)
- [libavcodec/hevc/refs.c](libavcodec/hevc/refs.c)
- [libavcodec/hwaccel_internal.h](libavcodec/hwaccel_internal.h)
- [libavcodec/itut35.c](libavcodec/itut35.c)
- [libavcodec/itut35.h](libavcodec/itut35.h)
- [libavcodec/libdav1d.c](libavcodec/libdav1d.c)
- [libavcodec/mpeg4video.c](libavcodec/mpeg4video.c)
- [libavcodec/mpeg4video.h](libavcodec/mpeg4video.h)
- [libavcodec/mpeg4videodata.h](libavcodec/mpeg4videodata.h)
- [libavcodec/mpeg_er.c](libavcodec/mpeg_er.c)
- [libavcodec/mpeg_er.h](libavcodec/mpeg_er.h)
- [libavcodec/mpegpicture.c](libavcodec/mpegpicture.c)
- [libavcodec/progressframe.h](libavcodec/progressframe.h)
- [libavcodec/vp8.c](libavcodec/vp8.c)
- [libavcodec/vp8.h](libavcodec/vp8.h)
- [libavcodec/vp9.c](libavcodec/vp9.c)
- [libavcodec/vp9dec.h](libavcodec/vp9dec.h)
- [libavcodec/vp9shared.h](libavcodec/vp9shared.h)
- [libavcodec/vvc/dec.c](libavcodec/vvc/dec.c)
- [libavcodec/vvc/dec.h](libavcodec/vvc/dec.h)
- [libavcodec/vvc/refs.c](libavcodec/vvc/refs.c)
- [libavcodec/wbmpdec.c](libavcodec/wbmpdec.c)
- [libavcodec/x86/vp9itxfm_16bpp_avx512.asm](libavcodec/x86/vp9itxfm_16bpp_avx512.asm)
- [libavutil/film_grain_params.h](libavutil/film_grain_params.h)
- [tests/fate/vpx.mak](tests/fate/vpx.mak)
- [tests/ref/fate/hevc-tiles-nodeblock-slice-threads](tests/ref/fate/hevc-tiles-nodeblock-slice-threads)
- [tests/ref/fate/theora-frame-threads-qps](tests/ref/fate/theora-frame-threads-qps)
- [tests/ref/fate/vp9-trim-preroll](tests/ref/fate/vp9-trim-preroll)

</details>



This page documents the software HEVC (H.265) video decoder in FFmpeg, covering its internal data structures, bitstream parsing pipeline, reference picture management, CABAC entropy coding, and in-loop filter stages. The decoder lives under `libavcodec/hevc/`. For hardware-accelerated HEVC decoding paths, see [Hardware Acceleration](#7) and [Vulkan Video Decoding](#7.1.2). For the VVC (H.266) decoder, see [VVC Decoder](#5.2.4).

Sources: [libavcodec/hevc/hevcdec.c:1-60]()

---

## Source Organization

| File | Role |
|---|---|
| `libavcodec/hevc/hevcdec.h` | Core decoder structures and function declarations |
| `libavcodec/hevc/hevcdec.c` | Main decode loop, slice/NAL dispatch, frame output |
| `libavcodec/hevc/ps.h` | Parameter set structure definitions (VPS/SPS/PPS) |
| `libavcodec/hevc/ps.c` | VPS/SPS/PPS/RPS parsing functions |
| `libavcodec/hevc/refs.c` | DPB management, RPS/RPL construction, frame allocation |
| `libavcodec/hevc/cabac.c` | CABAC context initialization and syntax element decode |
| `libavcodec/hevc/filter.c` | Deblocking filter and SAO filter |
| `libavcodec/hevc/pred.c` | Intra and inter prediction logic |
| `libavcodec/hevc/parser.c` | Standalone bitstream parser |
| `libavcodec/hevc/hevc.h` | NAL unit type enumerations and limits |
| `libavcodec/hevc/parse.c` | Bitstream NAL unit splitting and parsing utilities |

Sources: [libavcodec/hevc/hevcdec.c:1-60]()

---

## Context Hierarchy

The decoder uses three nested context types: a global singleton, a per-layer context, and a per-thread local context.

**Decoder context architecture:**

```mermaid
graph TD
  HEVCContext["HEVCContext"]
  HEVCLayerContext["HEVCLayerContext"]
  HEVCLocalContext["HEVCLocalContext"]
  HEVCFrame["HEVCFrame"]
  HEVCParamSets["HEVCParamSets"]
  HEVCSEI["HEVCSEI"]

  HEVCContext --> |"layers"| HEVCLayerContext
  HEVCContext --> |"local_ctx"| HEVCLocalContext
  HEVCContext --> |"ps"| HEVCParamSets
  HEVCContext --> |"sei"| HEVCSEI
  HEVCLayerContext --> |"DPB"| HEVCFrame
  HEVCLocalContext --> |"parent"| HEVCContext
```

Sources: [libavcodec/hevc/hevcdec.c:74-173]()

### `HEVCContext`

The top-level decoder state. One instance per `AVCodecContext`. Holds global state such as parameter sets, SEI data, output FIFO, and per-layer and local (thread) contexts.

| Field | Type | Description |
|---|---|---|
| `AVCodecContext *avctx` | Parent codec context |
| `HEVCLayerContext layers[HEVC_VPS_MAX_LAYERS]` | Per-layer decode state, typically 1 or 2 layers (base and auxiliary) |
| `HEVCLocalContext *local_ctx` | Array of per-thread local contexts used for CTB-level decoding |
| `unsigned nb_local_ctx` | Number of local contexts active (number of decode threads) |
| `HEVCParamSets ps` | Active parameter sets (VPS, SPS, PPS) |
| `HEVCSEI sei` | Accumulated SEI messages |
| `SliceHeader sh` | Current slice header information |
| `HEVCCABACState cabac` | CABAC state shared for WPP synchronization |
| `AVContainerFifo *output_fifo` | FIFO for decoded frames pending output |

Sources: [libavcodec/hevc/hevcdec.c:74-100]()

### `HEVCLayerContext`

Per active video layer (usually a base and optionally an auxiliary layer such as alpha or multiview). Contains SPS-linked data, DPB (decoded picture buffer), and arrays indexed by coding units and CTBs. This data is allocated once per SPS and reused.

| Field | Type | Description |
|---|---|---|
| `HEVCFrame DPB[32]` | Decoded Picture Buffer slots |
| `HEVCFrame *cur_frame` | Currently decoding frame pointer |
| `const HEVCSPS *sps` | Reference to sequence parameter set for this layer |
| `SAOParams *sao` | CTB indexed Sample Adaptive Offset parameters |
| `DBParams *deblock` | CTB indexed Deblocking filter parameters |
| `uint8_t *skip_flag` | CU indexed skip flags |
| `int8_t *qp_y_tab` | Luma QP per coding unit |
| `uint8_t *horizontal_bs` | Horizontal boundary strength (4-pixel grid) |
| `uint8_t *vertical_bs` | Vertical boundary strength (4-pixel grid) |
| `AVRefStructPool *tab_mvf_pool` | Pool of motion vector fields (for CUs) |
| `AVRefStructPool *rpl_tab_pool` | Pool of reference picture list tables |

Sources: [libavcodec/hevc/hevcdec.c:74-100]()

### `HEVCLocalContext`

Represents per-thread decode context used during CTB/CU parsing. Contains CABAC contexts, syntax element state, and temporary buffers.

| Field | Type | Description |
|---|---|---|
| `uint8_t cabac_state[HEVC_CONTEXTS]` | CABAC context states (199 contexts) |
| `CABACContext cc` | CABAC decoder engine active for this thread |
| `HEVCCABACState *common_cabac_state` | Shared CABAC state for WPP sync |
| `CodingUnit cu` | Current coding unit being decoded |
| `PredictionUnit pu` | Current prediction unit |
| `TransformUnit tu` | Current transform unit |
| `uint8_t *edge_emu_buffer` | Buffer for edge extension during loop filtering |
| `int8_t qp_y` | Current luma QP |

Sources: [libavcodec/hevc/hevcdec.c:74-140]()

---

## Parameter Sets (VPS/SPS/PPS)

Parameter sets (PS) contain sequence-level configuration parsed from the bitstream and control how decoding is performed.

### Structure Relationships

```mermaid
graph LR
  HEVCVPS["HEVCVPS"]
  HEVCSPS["HEVCSPS"]
  HEVCPPS["HEVCPPS"]
  HEVCParamSets["HEVCParamSets"]

  HEVCParamSets --> |"vps_list"| HEVCVPS
  HEVCParamSets --> |"sps_list"| HEVCSPS
  HEVCParamSets --> |"pps_list"| HEVCPPS
  HEVCSPS --> |"vps"| HEVCVPS
  HEVCPPS --> |"sps"| HEVCSPS
```

All parameter sets are managed via `AVRefStruct` reference counting that allows safe sharing and reuse.

Sources: [libavcodec/hevc/ps.c:89-111]()

### Video Parameter Set (VPS)

Parsed by `ff_hevc_decode_nal_vps()`, VPS defines the overall video layers, dependencies, and characteristics like view ID used in multiview or alpha streams. It supports up to 2 layers.

Sources: [libavcodec/hevc/ps.c:102-111]()

### Sequence Parameter Set (SPS)

SPS describes picture geometry (frame size, CTB size), chroma format, bit depth, and enables coding tools like SAO, temporal motion vector prediction, and tiles.

On SPS activation, `pic_arrays_init()` allocates per-frame arrays indexed by coding tree blocks (CTB) for the layer context:

- Allocates arrays for SAO flags, deblocking parameters, skip flags, QP maps, and boundary strengths aligned to CTB grid.
- Uses SPS dimensions (width, height, CTB size) and chroma subsampling parameters.

Example of array allocation (`pic_arrays_init`) [libavcodec/hevc/hevcdec.c:102-173]():

```c
static int pic_arrays_init(HEVCLayerContext *l, const HEVCSPS *sps)
{
    ...
    l->sao           = av_calloc(ctb_count, sizeof(*l->sao));
    l->deblock       = av_calloc(ctb_count, sizeof(*l->deblock));
    ...
    l->skip_flag    = av_malloc_array(sps->min_cb_height, sps->min_cb_width);
    ...
    l->horizontal_bs = av_calloc(l->bs_width, l->bs_height);
    l->vertical_bs   = av_calloc(l->bs_width, l->bs_height);
    ...
}
```

Sources: [libavcodec/hevc/hevcdec.c:102-173]()

### Picture Parameter Set (PPS)

PPS contains slice-group info, loop filter parameters, reference picture set signaling, and other per-picture configuration. PPS refers to its SPS by ID.

Sources: [libavcodec/hevc/ps.c:89-100]()

---

## Reference Picture Management

HEVC decoding relies on managing reference pictures in the Decoded Picture Buffer (DPB) and constructing Reference Picture Lists (RPL).

### Reference Picture Sets (RPS)

RPS defines which pictures in the DPB are reference frames for prediction. FFmpeg parses short-term and long-term RPS entries from slice headers and builds RPLs.

```mermaid
flowchart TD
  SliceRPS["SliceHeader"]
  FrameRPS["ff_hevc_frame_rps"]
  RPSBuckets["RPSBuckets"]
  RefPicList["refPicList"]

  SliceRPS --> FrameRPS
  FrameRPS --> RPSBuckets
  RPSBuckets --> RefPicList
```

Sources: [libavcodec/hevc/ps.c:113-199]()

### DPB and Frame Lifecycle

`HEVCFrame` structures track decoded frames with status flags indicating output readiness, reference use (short or long term), or corruption flags. Frame allocation uses `ff_progress_frame_alloc()` to coordinate multithreaded decoding stages and hardware accelerator support.

Key flags:

| Flag | Meaning |
|---|---|
| `HEVC_FRAME_FLAG_OUTPUT` | Frame is ready for output |
| `HEVC_FRAME_FLAG_SHORT_REF` | Frame is a short-term reference |
| `HEVC_FRAME_FLAG_LONG_REF` | Frame is a long-term reference |
| `HEVC_FRAME_FLAG_BUMPING` | Frame is being prepared for output (bumping) |

Functions like `ff_hevc_unref_frame()` manage reference counting and frame state clearing [libavcodec/hevc/refs.c:35-55]().

Sources: [libavcodec/hevc/refs.c:35-55](), [libavcodec/hevc/refs.c:110-160]()

---

## CABAC Entropy Decoding and CTB Processing

HEVC utilizes CABAC (Context-Adaptive Binary Arithmetic Coding) for entropy decoding, which is critical for syntax element decoding with context modeling.

### CABAC Context Initialization

Context models are initialized per slice using specification-supplied `init_values`. The decoder uses the `CABACContext` structure and updates states as decoding proceeds.

Sources: [libavcodec/hevc/hevcdec.c:40-60]()

### CTB Decode Pipeline

The Coding Tree Block (CTB) is the unit for spatial recursion in HEVC. The decoder initializes CABAC per CTB, decodes coding quadtrees recursively, processes coding units (CUs) and prediction units (PUs) with intra/inter prediction, executes transform tree decoding (TUs), and applies in-loop filters.

Sources: [libavcodec/hevc/hevcdec.c:102-173]()

---

## In-loop Filters

FFmpeg implements HEVC in-loop filters: Deblocking filter and SAO (Sample Adaptive Offset).

### Deblocking Filter

Runs on 4x4 boundary strength grids (`horizontal_bs` and `vertical_bs`) computed per chroma and luma samples to reduce blocking artifacts.

- Operates CU edges with thresholds (alpha, beta).
- Uses `ff_hevc_deblocking_filter_CTB()` to apply filter on scanning order.
- The horizontal and vertical block strength arrays are sized according to quarter-pel counts plus padding [libavcodec/hevc/hevcdec.c:113-144]().

Sources: [libavcodec/hevc/hevcdec.c:113-144]()

### Sample Adaptive Offset (SAO)

SAO refines pixel values after deblocking to reduce distortion further by offsetting sample values based on intensity bands or edge types:

- Band offset (`SAO_BAND`)
- Edge offset (`SAO_EDGE`) in four directions
- Uses dedicated pixel buffers (`sao_pixel_buffer_h` and `sao_pixel_buffer_v`) to hold reference pixels on CTB edges for parallel processing and SIMD optimizations [libavcodec/hevc/hevcdec.c:93-96]().

Sources: [libavcodec/hevc/hevcdec.c:93-96]()

---

## Multi-layer and Alpha Support

FFmpeg’s HEVC decoder supports multiple video layers, such as auxiliary layers for alpha transparency or multiview (MV-HEVC).

- Detection of alpha video streams is based on VPS flags and scalability mask checking.
- `alloc_frame()` allocates frames for each layer with SEI metadata side data [libavcodec/hevc/refs.c:110-180]().
- For alpha layers, `replace_alpha_plane()` substitutes the dummy alpha plane in the base layer frame buffers with the decoded alpha image [libavcodec/hevc/refs.c:85-108]().

Sources: [libavcodec/hevc/refs.c:35-108]()

---

## SEI (Supplemental Enhancement Information) Handling

SEI messages carry auxiliary metadata and are parsed from the bitstream during decoding.

- Common SEI types such as picture timing, HDR mastering display metadata, and others are parsed and accumulated in the `HEVCSEI` context.
- SEI parsing code is shared with H.264 and VVC in `libavcodec/h2645_sei.c`.
- Metadata side data is attached to decoded frames for downstream use (color management, timing, overlays, etc.).

Sources: [libavcodec/h2645_sei.c:1-120]()

---

## H.264 and AV1 Decoder Neighbors

FFmpeg contains related decoders for neighboring standards:

- **H.264 Decoder** (`libavcodec/h264dec.c`): Shares concepts such as CABAC, deblocking, and slice parsing with HEVC, but with separate implementations specialized to the older standard.
- **AV1 Decoder** (`libavcodec/av1dec.c` and `libavcodec/libdav1d.c`): Uses a different parsing and decoding topology but coexists in FFmpeg alongside HEVC and H.264.

Cross-codec interactions mainly occur for hardware acceleration selection and filter graph integration.

Sources: [libavcodec/h264dec.c:1-60](), [libavcodec/av1dec.c:1-50](), [libavcodec/libdav1d.c:1-60]()

---

## Assembly and SIMD Optimizations

To achieve real-time decoding performance, many HEVC DSP functions are optimized with assembly and SIMD instructions.

| Architecture | Implementations | Initialization Location |
|--------------|-----------------|-------------------------|
| x86          | `mc.asm`, `idct.asm`, `add_res.asm` | `libavcodec/x86/hevc/dsp_init.c` |
| AArch64      | `qpel_neon.S`, `epel_neon.S`, `hevcdsp_idct_neon.S` | `libavcodec/aarch64/hevcdsp_init_aarch64.c` |
| RISC-V       | Vectorized DSP | `libavcodec/riscv/h264dsp_rvv.S` |

### AArch64 DSP Dispatch Example

```mermaid
graph LR
  DSP_INIT["ff_hevc_dsp_init_aarch64"]
  SAO_NEON["ff_h26x_sao_band_filter_8x8_8_neon"]
  IDCT_NEON["ff_hevc_idct_4x4_8_neon"]
  PEL_NEON["ff_hevc_put_hevc_pel_pixels8_8_neon"]

  DSP_INIT --> SAO_NEON
  DSP_INIT --> IDCT_NEON
  DSP_INIT --> PEL_NEON
```

Sources: [libavcodec/hevc/hevcdec.c:26-60]()

---

# Summary

The FFmpeg HEVC decoder is architected with clear separation of global (`HEVCContext`), per-layer (`HEVCLayerContext`), and per-thread (`HEVCLocalContext`) states. Parameter sets are parsed and managed with reference-counted structs supporting multiview and alpha video layers. Decoding proceeds by iterating CTBs with CABAC entropy decoding, coding unit subdivision, and transform decoding. In-loop filters reduce compression artifacts. The DPB manages reference frames with a flexible frame lifecycle capable of hardware acceleration integration.

Sources: [libavcodec/hevc/hevcdec.c:1-173](), [libavcodec/hevc/refs.c:35-180](), [libavcodec/h2645_sei.c:1-120]()

---

