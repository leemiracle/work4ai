<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · extra page Pure-Rust Video Encoders · fetched 2026-11-16 -->

# Pure-Rust Video Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/av1enc/README.md](crates/av1enc/README.md)
- [crates/av1enc/src/bitw.rs](crates/av1enc/src/bitw.rs)
- [crates/av1enc/src/cdf.rs](crates/av1enc/src/cdf.rs)
- [crates/av1enc/src/decide.rs](crates/av1enc/src/decide.rs)
- [crates/av1enc/src/lib.rs](crates/av1enc/src/lib.rs)
- [crates/av1enc/src/loopfilter.rs](crates/av1enc/src/loopfilter.rs)
- [crates/av1enc/src/pred.rs](crates/av1enc/src/pred.rs)
- [crates/av1enc/src/symbol.rs](crates/av1enc/src/symbol.rs)
- [crates/av1enc/src/tables.rs](crates/av1enc/src/tables.rs)
- [crates/av1enc/src/transform.rs](crates/av1enc/src/transform.rs)
- [crates/av1enc/src/writer.rs](crates/av1enc/src/writer.rs)
- [crates/av1enc/tests/bench.rs](crates/av1enc/tests/bench.rs)
- [crates/av1enc/tests/common/mod.rs](crates/av1enc/tests/common/mod.rs)
- [crates/av1enc/tests/ffmpeg_oracle.rs](crates/av1enc/tests/ffmpeg_oracle.rs)
- [crates/export/tests/vp9_roundtrip.rs](crates/export/tests/vp9_roundtrip.rs)
- [crates/hevcenc/README.md](crates/hevcenc/README.md)
- [crates/hevcenc/src/bitstream.rs](crates/hevcenc/src/bitstream.rs)
- [crates/hevcenc/src/cabac.rs](crates/hevcenc/src/cabac.rs)
- [crates/hevcenc/src/frame.rs](crates/hevcenc/src/frame.rs)
- [crates/hevcenc/src/inter.rs](crates/hevcenc/src/inter.rs)
- [crates/hevcenc/src/intra.rs](crates/hevcenc/src/intra.rs)
- [crates/hevcenc/src/lib.rs](crates/hevcenc/src/lib.rs)
- [crates/hevcenc/src/me.rs](crates/hevcenc/src/me.rs)
- [crates/hevcenc/src/params.rs](crates/hevcenc/src/params.rs)
- [crates/hevcenc/src/tables.rs](crates/hevcenc/src/tables.rs)
- [crates/hevcenc/src/transform.rs](crates/hevcenc/src/transform.rs)
- [crates/hevcenc/tests/roundtrip.rs](crates/hevcenc/tests/roundtrip.rs)
- [crates/vp9enc/Cargo.toml](crates/vp9enc/Cargo.toml)
- [crates/vp9enc/README.md](crates/vp9enc/README.md)
- [crates/vp9enc/src/bool.rs](crates/vp9enc/src/bool.rs)
- [crates/vp9enc/src/lf.rs](crates/vp9enc/src/lf.rs)
- [crates/vp9enc/src/lib.rs](crates/vp9enc/src/lib.rs)
- [crates/vp9enc/src/mc.rs](crates/vp9enc/src/mc.rs)
- [crates/vp9enc/src/probs.rs](crates/vp9enc/src/probs.rs)
- [crates/vp9enc/src/tables.rs](crates/vp9enc/src/tables.rs)
- [crates/vp9enc/src/tile.rs](crates/vp9enc/src/tile.rs)

</details>



This page details the internal workings of the pure-Rust video encoders for AV1 (`av1enc`), HEVC (`hevcenc`), and VP9 (`vp9enc`). These encoders are critical components for EffectCraft's MP4 and WebM export functionalities, ensuring that video output is bit-exactly decodable by standard decoders like `libdav1d` and `ffmpeg`. The focus is on their core algorithms, including mode decision, rate control, transforms, prediction, and entropy coding.

## AV1 Encoder (`av1enc`)

The `av1enc` crate provides a clean-room implementation of an AV1 encoder conforming to the Main profile (4:2:0, 8 or 10 bit) based on the AV1 Bitstream & Decoding Process Specification v1.0.0 with Errata 1. The encoder ensures bit-exact reconstruction matching reference decoders such as `libdav1d` and EffectCraft's own `filmcraft-av1` decoder, preventing prediction drift [crates/av1enc/README.md:6-9]().

### Architecture and Data Flow

Encoding proceeds frame by frame, producing a sequence of OBUs (Open Bitstream Units). Key frames start with a sequence header OBU followed by frame data; inter-frames reference previous frames.

The main encoding steps per frame are:

1. **Initialization**  
   Create frame geometry (`FrameGeom`) and instantiate the `Decider` for rate-distortion decisions, with configured quantization parameters and motion vector state [crates/av1enc/src/decide.rs:116-170](), [crates/av1enc/src/lib.rs:144-152]().

2. **Superblock Encoding**  
   The frame is split into 64×64 superblocks processed via `Decider::superblock()`, which invokes recursive partitions down to 8×8 blocks [crates/av1enc/src/decide.rs:173-189]().

3. **Mode Decision and Partitioning**  
   Each superblock decides whether to split or encode as a leaf block based on a rate-distortion metric combining reconstruction error (SSE) and estimated bit cost (λ·bits). The `Node` tree encodes this partitioning with variants `Out`, `Leaf`, or `Split` [crates/av1enc/src/decide.rs]().

4. **Prediction**  
   - **Intra Prediction:** Modes like DC, vertical, horizontal, Paeth, smooth, smooth vertical, and smooth horizontal prediction are evaluated, leveraging edge availability information for optimal interpolation [crates/av1enc/src/pred.rs:30-180]().  
   - **Inter Prediction:** Single-reference (`LAST_FRAME`), motion vectors picked from candidates (`NEWMV`, `NEARESTMV`, `NEARMV`, `GLOBALMV`) undergo diamond and subpixel refinement searches; prediction uses the 8-tap filter as normative [crates/av1enc/README.md:39-43]().

5. **Transforms and Quantization**  
   Residuals are transformed per plane using DCT or ADST (intra luma), quantized with dead-zone rounding using lookup tables `Dc_Qlookup`/`Ac_Qlookup`. Inverse transform replicates decoder arithmetic for reconstruction [crates/av1enc/src/transform.rs:1-130]().

6. **Entropy Coding**  
   The `TileWriter` and `SymbolWriter` modules perform multi-symbol arithmetic coding with adaptive CDFs that mirror the decoder, encoding syntax elements, coefficients, partitioning, and inter/intra flags [crates/av1enc/src/writer.rs:51-191](), [crates/av1enc/src/symbol.rs]().

7. **Reconstruction and Loop Filter**  
   The encoder produces a bit-exact reconstruction of the coded frame, on which the normative loop filter is applied for artifact reduction. The reconstructed frame becomes the reference for subsequent inter frames [crates/av1enc/src/loopfilter.rs](), [crates/av1enc/README.md:28-30]().

8. **Rate Control (Optional)**  
   Two rate control modes are supported:  
   - `ConstantQ(u8)`: fixed quantizer index.  
   - `Bitrate { kbps }`: per-frame quantizer adaptation targeting average bitrate, with distinct QP adaptation for key frames [crates/av1enc/src/lib.rs:30-36](), [crates/av1enc/src/lib.rs:134-141]().

```mermaid
graph TD
    subgraph AV1Encoder
    A[Encoder::new(cfg)] --> B{Frame Loop}
    B -- For each Frame --> C[Encoder::encode(Frame)]
    C --> D[FrameGeom::new]
    C --> E[Decider::new]
    E -- Init Rec Planes --> F[rec planes]
    E -- Init Motion Vectors --> G[mvs per 4x4]
    E -- Init Quant Params --> H[dc_q, ac_q, lambda]
    C --> I[RateControl::Bitrate?]
    I -- Yes --> J[RateState::qp]
    J --> K[Decider::superblock(r, c)]
    K -- Recursively partitions --> L[Node (Out, Leaf, Split)]
    L -- Leaf Node --> M[Leaf (bsize, is_inter, y_mode, uv_mode, tx_type_y, mv, skip, coefs)]
    M --> N[Intra Prediction (pred::predict_intra)]
    M --> O[Inter Prediction (pred::block_inter_predict)]
    N & O --> P[Transform (transform::forward_2d)]
    P --> Q[Quantization]
    Q --> R[Inverse Transform (transform::inverse_2d)]
    R --> S[Reconstruction (rec)]
    S --> T[Loop Filter (loopfilter::loop_filter)]
    T --> U[RefFrame (next frame)]
    K --> V[TileWriter::partition]
    V --> W[SymbolWriter::symbol (Entropy Coding)]
    W --> X[Encoded Packet]
    C --> Y[Encoder::last_reconstruction]
    C --> Z[Encoder::last_loop_filter_level]
    C --> AA[RateState::update]
    AA --> I
    X --> B
    U --> E
    end
```

### Key Components

| Component               | Role                                                  | Location                                         |
|-------------------------|-------------------------------------------------------|-------------------------------------------------|
| `EncoderConfig`         | Video parameters: resolution, fps, bit depth, rate control, keyint | [crates/av1enc/src/lib.rs:39-54]()               |
| `RateControl`            | Defines Q settings: `ConstantQ` or `Bitrate { kbps }`| [crates/av1enc/src/lib.rs:30-36]()               |
| `FrameGeom`             | Frame layout & superblock calculations                | [crates/av1enc/src/decide.rs:42-66]()            |
| `Decider`               | Mode decisions, motion vectors, quantization, reconstruction | [crates/av1enc/src/decide.rs:116-168]()          |
| `pred` module           | Intra and inter prediction implementations             | [crates/av1enc/src/pred.rs:30-186]()              |
| `transform` module      | Forward and inverse transforms, quantization          | [crates/av1enc/src/transform.rs:1-130]()          |
| `TileWriter`            | Tile bitstream writing with adaptive CDFs             | [crates/av1enc/src/writer.rs:51-191]()            |
| `SymbolWriter`          | Multi-symbol arithmetic encoder                         | [crates/av1enc/src/symbol.rs:1-3]()               |
| `loopfilter` module     | Normative loop filter                                   | [crates/av1enc/src/loopfilter.rs:1-19]()          |

### FFmpeg Oracle Tests

The crate includes tests (`ffmpeg_oracle.rs`) encoding synthetic content, decoding it via `ffmpeg` with `libdav1d`, and validating the bit-exact match against the encoder's internal reconstruction. This guards against prediction drift and guarantees normative compliance [crates/av1enc/tests/ffmpeg_oracle.rs]().

---

## HEVC Encoder (`hevcenc`)

The `hevcenc` crate implements a pure-Rust HEVC (H.265) encoder adhering to ITU-T Rec. H.265 (ISO/IEC 23008-2). It supports Main and Main 10 profiles with 4:2:0 chroma subsampling, encoding IDR and single-reference P pictures, without frame reordering or slices per picture [crates/hevcenc/README.md:1-15]().

### Architecture and Data Flow

Encoding works on 64×64 Coding Tree Units (CTUs) subdivided recursively into smaller Coding Units (CUs):

1. **Initialization**  
   `EncoderConfig` sets resolution, frame rate, profile, rate control, and keyint [crates/hevcenc/src/lib.rs:71-88](). `SeqParams` store sequence-level params [crates/hevcenc/src/lib.rs:35]().

2. **Frame Coding**  
   `FrameCoder` holds state for a single frame, including block states (`Blk`), quant params, lambda for rate-distortion, source and reconstruction planes, and motion estimation data [crates/hevcenc/src/frame.rs:76-101]().

3. **CTU Loop**  
   Encoding iterates over CTUs; within each CTU, recursive quadtree partitioning yields CUs sized 64×64 down to 8×8 [crates/hevcenc/src/frame.rs]().

4. **Mode Decision on CUs**  
   Each CU picks from coding modes: intra with 35 directions, inter with merge, skip, or AMVP, motion estimation refined to quarter-pel precision [crates/hevcenc/src/intra.rs:1-3](), [crates/hevcenc/src/inter.rs:1-3]().

5. **Prediction**  
   - **Intra Prediction**: Reference samples are prepared and directional predictors generated [crates/hevcenc/src/intra.rs]().  
   - **Inter Prediction**: Motion vectors and reference frames implement merge/skip or advanced motion vector prediction (AMVP) [crates/hevcenc/src/inter.rs]().

6. **Transforms and Quantization**  
   Forward and inverse 2D DCT/DST transforms and dead-zone quantization with sign data hiding optimize coefficient coding [crates/hevcenc/src/transform.rs:1-210]().

7. **Entropy Coding (CABAC)**  
   Context-Adaptive Binary Arithmetic Coding (CABAC) encodes syntax and coefficients with runtime probability models. The `CabacEncoder` outputs the compressed bitstream, while the `Estimator` guides rate-distortion optimization [crates/hevcenc/src/cabac.rs]().

8. **Reconstruction and Loop Filtering**  
   Each frame is bit-exactly reconstructed to be used as reference. The normative in-loop deblocking filter is applied [crates/hevcenc/src/frame.rs:212-214]().

9. **NAL Unit Packaging**  
   Output packets include NALUs framed with size prefixes per ISO/IEC 14496-15 [crates/hevcenc/src/lib.rs:117-124]().

```mermaid
graph TD
    subgraph HEVCEncoder
    A[Encoder::new(cfg)] --> B{Frame Loop}
    B -- Each Frame --> C[Encoder::encode(Frame)]
    C --> D[FrameCoder::new]
    D -- Init --> E[Rec Planes]
    D -- Init --> F[Block States]
    D -- Init --> G[QP and Lambda]
    C --> H[RateControl Bitrate?]
    H -- Yes --> I[RateCtl::qp]
    I --> J[FrameCoder::ctu(x, y, log2)]
    J -- Partition recursively --> K[CuDec (x, y, log2, mode)]
    K -- CuMode --> L[Intra Prediction (intra::predict)]
    K -- CuMode --> M[Inter Prediction (inter::predict)]
    L & M --> N[Transform (transform::forward)]
    N --> O[Quantization (transform::quantize)]
    O --> P[Sign Hiding (transform::sign_hiding)]
    P --> Q[Inverse Transform (transform::inverse)]
    Q --> R[Reconstruction (rec)]
    R --> S[Deblocking Filter (deblock::deblock)]
    S --> T[Reference Frame Update]
    J --> U[CabacEncoder::symbol (Entropy Coding)]
    U --> V[Encoded Packet]
    C --> W[Encoder::last_reconstruction]
    C --> X[RateCtl::update]
    X --> H
    V --> B
    T --> D
    end
```

### Key Components

| Component             | Role                                  | Location                                 |
|-----------------------|-------------------------------------|-----------------------------------------|
| `EncoderConfig`       | Video parameters, profile, rate control | [crates/hevcenc/src/lib.rs:71-88]()     |
| `RateControl`         | Fixed QP or bitrate-adaptive QP     | [crates/hevcenc/src/lib.rs:63-69]()     |
| `RateCtl`             | QP adaptation model and buffer       | [crates/hevcenc/src/lib.rs:143-189]()   |
| `FrameCoder`          | Frame-level encoding state            | [crates/hevcenc/src/frame.rs:76-157]()  |
| `inter` module        | Inter prediction, motion estimation   | [crates/hevcenc/src/inter.rs]()          |
| `intra` module        | Intra prediction                      | [crates/hevcenc/src/intra.rs]()          |
| `transform` module    | DCT/DST transforms, quantization, sign hiding | [crates/hevcenc/src/transform.rs:1-210]() |
| `cabac` module        | CABAC entropy encoder and estimator  | [crates/hevcenc/src/cabac.rs:1-3]()     |
| `deblock` module      | In-loop deblocking filters            | [crates/hevcenc/src/frame.rs:212-214]() |

### Rate Control

Two modes:  
- `ConstantQp(u8)`: fixed quantization parameter 0–51 [crates/hevcenc/src/lib.rs:65]()  
- `Bitrate { kbps: u32 }`: frame-level QP adaptation to match average bitrate, using bits per Qstep model and buffer smoothening [crates/hevcenc/src/lib.rs:143-189]().

### FFmpeg Oracle Tests

The `hevcenc` crate includes roundtrip tests encoding synthetic footage, emitting Annex-B streams verified by decoding with both EffectCraft's `filmcraft-hevc` decoder and external `ffmpeg`. Bit-exact equality of decoded pictures to encoder reconstruction is asserted, ensuring strict specification compliance [crates/hevcenc/tests/roundtrip.rs:135-173]().

---

## VP9 Encoder (`vp9enc`)

The `vp9enc` crate implements a pure-Rust VP9 encoder for profile 0 (8-bit 4:2:0). It mirrors the VP9 Bitstream & Decoding Process Specification v0.6, focusing on bit-exact reconstruction [crates/vp9enc/src/lib.rs:1-20]().

### Architecture and Data Flow (Expected)

The encoder architecture follows similar high-level stages:

- Frame-level process driven by `Vp9Encoder`.
- Superblock processing (64x64) split into 8x8 blocks.
- Mode decision choosing intra modes (DC, V, H, TM) or inter modes (NEARESTMV, NEARMV, NEWMV).
- Motion vector prediction and refinement via candidate stacks and search.
- Residual transform and quantization (4x4 DCT/ADST).
- Boolean arithmetic coding using the `bool` module.
- Loop filter applied post reconstruction [crates/vp9enc/src/lib.rs:1-187]().

```mermaid
graph TD
    subgraph VP9Encoder
    A[Vp9Encoder::new(cfg)] --> B{Frame Loop}
    B -- For each Frame --> C[encode_yuv420(y, u, v)]
    C --> D[Setup Frame State: Plane buffers]
    C --> E[Pick Q (quality or bitrate mode)]
    E --> F[Partition and Mode Decision]
    F --> G[Prediction (Intra or Inter)]
    G --> H[Compute Residuals]
    H --> I[Forward Transform]
    I --> J[Quantization]
    J --> K[Boolean Arithmetic Coding (bool::Encoder)]
    K --> L[Inverse Quantization]
    L --> M[Inverse Transform]
    M --> N[Reconstruction (rec)]
    N --> O[Loop Filter (lf::apply)]
    O --> P[Update Reference Frame]
    K --> Q[Output Encoded Frame]
    Q --> B
    P --> D
    end
```

### Key Components (Expected)

| Component           | Role                                       | Location                      |
|---------------------|--------------------------------------------|------------------------------|
| `EncoderConfig`     | Frame dimensions, quality, bitrate, keyframe interval | [crates/vp9enc/src/lib.rs:41-56]()          |
| `Plane`             | Holds source and reconstructed planes     | [crates/vp9enc/src/lib.rs:74-100]()          |
| `RateControl`       | Bitrate vs constant quality                | [crates/vp9enc/src/lib.rs:116-123]()         |
| `bool` module       | Boolean arithmetic coding core             | [crates/vp9enc/src/bool.rs]()                  |
| `probs` module      | Probability tables and adaptation          | [crates/vp9enc/src/probs.rs]()                 |
| `lf` module         | Loop filter implementation                  | [crates/vp9enc/src/lf.rs]()                     |
| `tables`            | Lookup tables for modes, Q, transforms     | [crates/vp9enc/src/tables.rs]()                |

### FFmpeg Oracle Tests

The `export/tests/vp9_roundtrip.rs` tests validate lossless intra-frame exactness, lossy quality and size trends, frame partitioning correctness, and ffmpeg decoding correctness. These tests use synthetic frames with gradients, noise, and patterns to verify encoder output integrity against the FilmCraft VP9 decoder and ffmpeg's `libvpx-vp9` demuxer [crates/export/tests/vp9_roundtrip.rs]().

---

# Summary Table of Components Across Encoders

| Aspect              | AV1 (`av1enc`)                         | HEVC (`hevcenc`)                          | VP9 (`vp9enc`)                      |
|---------------------|--------------------------------------|------------------------------------------|-----------------------------------|
| Codec Profile       | Main profile, 4:2:0, 8/10 bit        | Main, Main 10 profiles, 4:2:0            | Profile 0, 8-bit 4:2:0             |
| Block Partition     | 64x64 superblocks, recursive 8x8 min | 64x64 CTUs, recursive 8x8 min             | 64x64 superblocks, split to 8x8    |
| Prediction Modes    | Intra: DC, V, H, Paeth, smooth, etc; inter: single ref LAST_FRAME | Intra: 35 modes; inter: merge, skip, AMVP | Intra: DC, V, H, TM; inter: predicted MVs |
| Motion Search       | Diamond + half/quarter-pel refinement | Quarter-pel motion refinement             | Candidate stack + diamond with quarter-pel refinement |
| Transforms          | DCT / ADST (up to 32x32)             | DCT / DST                                | DCT / ADST (4x4)                  |
| Quantization        | Dead-zone via Dc_Qlookup/Ac_Qlookup   | Dead-zone + sign hiding                   | Quantization handling present     |
| Entropy Coding      | Multi-symbol arithmetic coding with adaptive CDFs | CABAC coder and bit estimator           | Boolean arithmetic codec          |
| Loop Filtering      | Normative loop filter                 | Normative in-loop deblocking filter      | In-loop deblocking filter         |
| Rate Control        | ConstantQ or bitrate adaptive         | Constant QP or bitrate adaptive           | Quality or bitrate target         |
| FFmpeg Tests        | ffmpeg oracle bit-exactness tests     | ffmpeg round-trips: Annex-B stream testing | ffmpeg decoding verification (export tests) |

Sources:
- [crates/av1enc/README.md]()
- [crates/av1enc/src/decide.rs]()
- [crates/av1enc/src/lib.rs]()
- [crates/av1enc/src/loopfilter.rs]()
- [crates/av1enc/src/pred.rs]()
- [crates/av1enc/src/symbol.rs]()
- [crates/av1enc/src/transform.rs]()
- [crates/av1enc/src/writer.rs]()
- [crates/av1enc/tests/ffmpeg_oracle.rs]()
- [crates/hevcenc/README.md]()
- [crates/hevcenc/src/cabac.rs]()
- [crates/hevcenc/src/frame.rs]()
- [crates/hevcenc/src/inter.rs]()
- [crates/hevcenc/src/intra.rs]()
- [crates/hevcenc/src/lib.rs]()
- [crates/hevcenc/src/transform.rs]()
- [crates/hevcenc/tests/roundtrip.rs]()
- [crates/vp9enc/src/bool.rs]()
- [crates/vp9enc/src/lf.rs]()
- [crates/vp9enc/src/probs.rs]()
- [crates/vp9enc/src/tables.rs]()
- [crates/export/tests/vp9_roundtrip.rs]()

---

