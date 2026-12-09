<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page VVC Decoder · fetched 2026-12-09 -->

# VVC Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/cbs_h264.c](libavcodec/cbs_h264.c)
- [libavcodec/cbs_h2645.c](libavcodec/cbs_h2645.c)
- [libavcodec/cbs_h265.c](libavcodec/cbs_h265.c)
- [libavcodec/cbs_h265.h](libavcodec/cbs_h265.h)
- [libavcodec/cbs_h265_syntax_template.c](libavcodec/cbs_h265_syntax_template.c)
- [libavcodec/cbs_h266.c](libavcodec/cbs_h266.c)
- [libavcodec/cbs_h266.h](libavcodec/cbs_h266.h)
- [libavcodec/cbs_h266_syntax_template.c](libavcodec/cbs_h266_syntax_template.c)
- [libavcodec/cbs_sei.c](libavcodec/cbs_sei.c)
- [libavcodec/cbs_sei.h](libavcodec/cbs_sei.h)
- [libavcodec/cbs_sei_syntax_template.c](libavcodec/cbs_sei_syntax_template.c)
- [libavcodec/riscv/vvc/dsp_init.c](libavcodec/riscv/vvc/dsp_init.c)
- [libavcodec/riscv/vvc/mc_rvv.S](libavcodec/riscv/vvc/mc_rvv.S)
- [libavcodec/vaapi_vvc.c](libavcodec/vaapi_vvc.c)
- [libavcodec/vvc/cabac.c](libavcodec/vvc/cabac.c)
- [libavcodec/vvc/cabac.h](libavcodec/vvc/cabac.h)
- [libavcodec/vvc/ctu.c](libavcodec/vvc/ctu.c)
- [libavcodec/vvc/ctu.h](libavcodec/vvc/ctu.h)
- [libavcodec/vvc/dsp.h](libavcodec/vvc/dsp.h)
- [libavcodec/vvc/dsp_template.c](libavcodec/vvc/dsp_template.c)
- [libavcodec/vvc/filter.c](libavcodec/vvc/filter.c)
- [libavcodec/vvc/inter.c](libavcodec/vvc/inter.c)
- [libavcodec/vvc/inter_template.c](libavcodec/vvc/inter_template.c)
- [libavcodec/vvc/intra.c](libavcodec/vvc/intra.c)
- [libavcodec/vvc/intra.h](libavcodec/vvc/intra.h)
- [libavcodec/vvc/intra_template.c](libavcodec/vvc/intra_template.c)
- [libavcodec/vvc/mvs.c](libavcodec/vvc/mvs.c)
- [libavcodec/vvc/mvs.h](libavcodec/vvc/mvs.h)
- [libavcodec/vvc/ps.c](libavcodec/vvc/ps.c)
- [libavcodec/vvc/ps.h](libavcodec/vvc/ps.h)
- [libavcodec/vvc/thread.c](libavcodec/vvc/thread.c)
- [libavcodec/x86/vvc/alf.asm](libavcodec/x86/vvc/alf.asm)
- [libavcodec/x86/vvc/dsp_init.c](libavcodec/x86/vvc/dsp_init.c)
- [libavcodec/x86/vvc/mc.asm](libavcodec/x86/vvc/mc.asm)
- [libavcodec/x86/vvc/of.asm](libavcodec/x86/vvc/of.asm)
- [tests/checkasm/vvc_mc.c](tests/checkasm/vvc_mc.c)

</details>



This page documents the software VVC (H.266/ISO 23090-3) decoder implementation in FFmpeg, located under `libavcodec/vvc/`. It covers the top-level context structures, CTU decoding, the executor/thread model, inter/intra prediction, ALF filtering, parameter sets, and SIMD optimizations on x86, AArch64, and RISC-V platforms.

For the general codec infrastructure and the `avcodec_send_packet`/`avcodec_receive_frame` API that drives this decoder, see [libavcodec - Codec Library](). For HEVC (H.265), the predecessor standard with a similar architecture, see [HEVC Decoder]().

Sources: [libavcodec/vvc/dec.h:1-255](), [libavcodec/vvc/dec.c:1-1331]()

---

## Source File Map

| File | Role |
|---|---|
| `libavcodec/vvc/dec.h` | `VVCContext`, `VVCFrameContext`, `VVCFrame`, `SliceContext` definitions |
| `libavcodec/vvc/dec.c` | Top-level decode loop, NAL dispatch, frame lifecycle, and lookup table management |
| `libavcodec/vvc/ctu.h` / `ctu.c` | CTU/CU/TU parsing, QP derivation, transform tree management |
| `libavcodec/vvc/thread.c` | Multithreading, `VVCTask` management, executor integration |
| `libavcodec/vvc/filter.c` | In-loop filters: deblocking, SAO, ALF, LMCS |
| `libavcodec/vvc/refs.c` | DPB management, reference frames, frame progress synchronization |
| `libavcodec/vvc/inter.c` / `intra.c` | Inter and intra prediction implementations |
| `libavcodec/vvc/dsp.h` / platform-specific DSP init files | SIMD accelerated filter/interpolation functions |
| SIMD assembly files | Architecture-optimized implementations for ALF (`x86/vvc/alf.asm`), BDOF, motion compensation |

Sources: [libavcodec/vvc/dec.h:1-255](), [libavcodec/vvc/dec.c:1-1331](), [libavcodec/vvc/ctu.c:1-179](), [libavcodec/vvc/thread.c:1-212](), [libavcodec/vvc/filter.c:1-184](), [libavcodec/vvc/refs.c:1-195](), [libavcodec/vvc/intra.c:1-754](), [libavcodec/x86/vvc/alf.asm:1-223](), [libavcodec/x86/vvc/of.asm:1-201]()

---

## Top-Level Context Structures

### VVCContext

`VVCContext` is defined in `libavcodec/vvc/dec.h` as the primary decoder context holding global state and resources.

| Field | Type | Description |
|---|---|---|
| `avctx` | `AVCodecContext *` | Parent FFmpeg codec context |
| `cbc` | `CodedBitstreamContext *` | Coded Bitstream (CBS) reader for parsing H.266 NAL units (`cbs_h266`) |
| `current_frame` | `CodedBitstreamFragment` | Holds parsed NAL units for current input packet |
| `ps` | `VVCParamSets` | Stores VPS, SPS, PPS, APS parameter sets currently active |
| `executor` | `FFExecutor *` | Thread pool managing concurrent execution of CTU decoding tasks |
| `fcs` | `VVCFrameContext *` | Ring buffer of per-frame contexts for managing concurrent frames |

Sources: [libavcodec/vvc/dec.h:50-120]()

### VVCFrameContext

`VVCFrameContext` is the per-decoded-frame context storing internal lookup tables, DPB, and parsing state.

| Field | Type | Description |
|---|---|---|
| `DPB` | `VVCFrame[VVC_MAX_DPB_SIZE + 1]` | Decoded Picture Buffer (reference and output frames) |
| `ref` | `VVCFrame *` | Pointer to frame currently being decoded |
| `tab` | `VVCSharedTables` | Lookup tables indexed by CTUs, CBs, PUs, TUs for flags and quantization info |
| `ft` | `VVCFrameThread *` | Threading information and task state for the frame |

Sources: [libavcodec/vvc/dec.h:121-215]()

---

## Decode Pipeline

### Overview

The top-level decode entry point is `vvc_decode_frame` [libavcodec/vvc/dec.c:989-1077](). This function processes input packets, parses NAL units using `ff_cbs_read_packet`, and manages slice decoding.

### Decode Pipeline Flow

```mermaid
flowchart TD
    A["vvc_decode_frame()"] --> B["decode_nal_units()"]
    B --> C["ff_cbs_read_packet()"]
    C --> D["for each NAL unit:\ndecode_nal_unit()"]
    D -->|"Slice NUT"| G["decode_slice()"]
    G --> H["frame_setup()\n(first slice)"]
    H --> H2["alloc_frame()"]
    G --> I["slice_start()"]
    I --> I2["frame_start()"]
    I2 --> I3["ff_vvc_set_new_ref()"]
    G --> K["submit_frame()"]
    K --> L["ff_vvc_frame_submit()"]
    L --> M["FFExecutor\ntask queue"]
```

Sources: [libavcodec/vvc/dec.c:989-1077](), [libavcodec/vvc/refs.c:123-194]()

---

## Per-Frame Lookup Tables (`VVCFrameContext.tab`)

The decoder uses flat arrays indexed by CTU, CB (coding block), PU (prediction unit), and TU (transform unit) raster positions to hold parsed syntax flags and parameters. These tables are dynamically allocated and resized per picture size through the `TabList` abstraction in `dec.c`.

| Init Function | Grid Type | Key Tables |
|---|---|---|
| `ctu_nz_tl_init` | CTU level | `cus`, `ctus`, `deblock`, `sao`, `alf`, `slice_idx`, `coeffs` |
| `min_cb_nz_tl_init` | Min CB | `skip`, `ipm`, `cqt_depth`, `cb_pos_x/y`, `qp[LUMA]`, `cp_mv`, `cpm`, `pcmf` |
| `min_pu_nz_tl_init` | Min PU | `msf` (motion storage flag), `mmi` (motion merge index), `mvf` (motion vector field) |
| `min_tu_tl_init` / `min_tu_nz_tl_init` | Min TU | `tu_coded_flag`, `bs` (boundary strength), `tu_joint_cbcr_residual_flag` |

Sources: [libavcodec/vvc/dec.c:110-213](), [libavcodec/vvc/dec.h:153-215]()

---

## Coding Tree Unit (CTU) Processing

### CTU and QP Parsing

CTUs are recursively parsed via `libavcodec/vvc/ctu.c` into Coding Units (CUs), Transform Units (TUs), and Transform Blocks (TBs). QP derivation uses `set_qp_y` and `get_qp_y_pred` to compute predicted luma QP based on neighboring coding blocks across CTB boundaries [libavcodec/vvc/ctu.c:75-175](). Chroma QP is derived from luma QP and SPS lookup tables.

### TB Size and Lookup Table Updates

Functions like `set_tb_size` update min-TU size tables to map transform block sizes for intra prediction and filtering reference [libavcodec/vvc/ctu.c:43-58]().

Sources: [libavcodec/vvc/ctu.c:43-175]()

---

## Executor and Thread Model

### FFExecutor and VVCTask

FFmpeg’s `FFExecutor` is a thread pool abstraction used to schedule VVC decoding work at the CTU granularity. `VVCTask` represents the processing of one CTU at a specific decoding stage (e.g., `PARSE`, `INTER`, `RECON`, `DEBLOCK_V`, `DEBLOCK_H`, `SAO`, `ALF`).

### Task Structure and Lifecycle

```mermaid
classDiagram
    class VVCFrameThread {
        +VVCTask tasks[]
        +int ctu_width
        +int ctu_height
        +atomic_int nb_scheduled_tasks
    }
    class VVCTask {
        +VVCTaskStage stage
        +int rx
        +int ry
        +atomic_uchar score[]
    }
    VVCFrameThread "1" --> "*" VVCTask : "tasks[]"
```

Tasks are initialized per CTU and stage, managed by `VVCFrameThread` in `libavcodec/vvc/thread.c:36-211]`. Atomic score counters track dependencies, and ready tasks are enqueued on `FFExecutor`.

Sources: [libavcodec/vvc/thread.c:36-211](), [libavcodec/executor.c:1-50]()

---

## Inter and Intra Prediction

### Inter Prediction

Implemented in `libavcodec/vvc/inter.c`, inter prediction handles motion vector derivation, AMVP, merge, and affine modes. Emulated edge padding and subpicture boundary clipping are managed via `emulated_edge` and `clip_to_subpic` [libavcodec/vvc/inter.c:47-145]().

### Intra Prediction

`libavcodec/vvc/intra.c` implements planar, angular, and CCLM modes. Key functions include `derive_ilfnst_pred_mode_intra` for LFNST mode derivation [libavcodec/vvc/intra.c:34-66]() and `ilfnst_transform` for non-separable secondary transforms. Transform types are derived accounting for MTS settings [libavcodec/vvc/intra.c:135-166]().

Sources: [libavcodec/vvc/intra.c:34-166](), [libavcodec/vvc/inter.c:47-145]()

---

## In-Loop Filter Implementation

- **Deblocking**: Modifies pixel boundaries based on boundary strength to reduce blocking artifacts [libavcodec/vvc/filter.c:63-120]().
- **SAO**: Sample Adaptive Offset corrects pixel values along edges and band offsets [libavcodec/vvc/filter.c:150-184]().
- **ALF**: Adaptive Loop Filter uses classification maps and filter coefficient sets derived from APS parameter sets.
- **LMCS**: Luma Mapping with Chroma Scaling integrates luma/chroma scaling into the filter pipeline.

Sources: [libavcodec/vvc/filter.c:1-184](), [libavcodec/vvc/thread.c:1-211]()

---

## Parameter Sets and SEI

VVC parameter sets (VPS, SPS, PPS, APS) are managed through `VVCParamSets` and `libavcodec/vvc/ps.c`. `sps_map_pixel_format`, `sps_bit_depth`, and `sps_chroma_qp_table` handle SPS configuration and pixel format mapping [libavcodec/vvc/ps.c:36-137](). Raw bitstream syntax structures are defined in `libavcodec/cbs_h266.h`.

Sources: [libavcodec/vvc/ps.c:36-137](), [libavcodec/cbs_h266.h:29-146]()

---

## SIMD Optimizations

### x86 (AVX2/SSE4)
- ALF classification and filtering routines are optimized in `libavcodec/x86/vvc/alf.asm` using shuffle macros and packed SIMD instructions [libavcodec/x86/vvc/alf.asm:28-223]().
- BDOF optical flow functions use AVX2 luma gradient computations in `libavcodec/x86/vvc/of.asm` [libavcodec/x86/vvc/of.asm:43-201]().
- DSP initialization (`libavcodec/x86/vvc/dsp_init.c`) binds platform-specific AVX2/SSE4 interpolation, DMVR, and ALF kernels [libavcodec/x86/vvc/dsp_init.c:35-159]().

### AArch64 and RISC-V
- AArch64 utilizes NEON intrinsics and assembly for inter prediction and loop filters (`libavcodec/aarch64/vvc/dsp_init.c`).
- RISC-V targets provide vector-accelerated RVV primitives.

Sources: [libavcodec/x86/vvc/alf.asm:28-223](), [libavcodec/x86/vvc/of.asm:43-201](), [libavcodec/x86/vvc/dsp_init.c:35-159]()

---

## Summary Diagram: Key VVC Decoder Components to Code Entities

```mermaid
graph TD
    VVCContext["VVCContext (libavcodec/vvc/dec.h)"]
    VVCFrameContext["VVCFrameContext (libavcodec/vvc/dec.h)"]
    Executor["FFExecutor (libavcodec/executor.c)"]
    VVCTask["VVCTask (libavcodec/vvc/thread.c)"]
    CTUParsing["CTU Parsing (libavcodec/vvc/ctu.c)"]
    InterPred["Inter Prediction (libavcodec/vvc/inter.c)"]
    IntraPred["Intra Prediction (libavcodec/vvc/intra.c)"]
    Filter["In-loop Filters (libavcodec/vvc/filter.c)"]
    ALFSimd["ALF SIMD (libavcodec/x86/vvc/alf.asm)"]
    OFSimd["BDOF SIMD (libavcodec/x86/vvc/of.asm)"]
    DSPInit["DSP Init (libavcodec/x86/vvc/dsp_init.c)"]

    VVCContext --> VVCFrameContext
    VVCContext --> Executor
    Executor --> VVCTask
    VVCTask --> CTUParsing
    VVCTask --> InterPred
    VVCTask --> IntraPred
    VVCTask --> Filter
    Filter --> ALFSimd
    Filter --> OFSimd
    Filter --> DSPInit
```

Sources: [libavcodec/vvc/dec.h:1-255](), [libavcodec/vvc/thread.c:1-211](), [libavcodec/x86/vvc/dsp_init.c:35-159]()

---

# References

- `libavcodec/vvc/dec.h`
- `libavcodec/vvc/dec.c`
- `libavcodec/vvc/ctu.c`
- `libavcodec/vvc/thread.c`
- `libavcodec/vvc/filter.c`
- `libavcodec/vvc/refs.c`
- `libavcodec/vvc/intra.c`
- `libavcodec/vvc/inter.c`
- `libavcodec/vvc/ps.c`
- `libavcodec/cbs_h266.h`
- `libavcodec/x86/vvc/alf.asm`
- `libavcodec/x86/vvc/of.asm`
- `libavcodec/x86/vvc/dsp_init.c`

Sources: All above files

---

