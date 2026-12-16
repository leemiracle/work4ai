<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · extra page H.264 Decoder & Encoder · fetched 2026-11-16 -->

# H.264 Decoder & Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/h264/Cargo.toml](crates/h264/Cargo.toml)
- [crates/h264/README.md](crates/h264/README.md)
- [crates/h264/examples/h264dec.rs](crates/h264/examples/h264dec.rs)
- [crates/h264/src/cabac.rs](crates/h264/src/cabac.rs)
- [crates/h264/src/cabac_mb.rs](crates/h264/src/cabac_mb.rs)
- [crates/h264/src/cavlc.rs](crates/h264/src/cavlc.rs)
- [crates/h264/src/deblock.rs](crates/h264/src/deblock.rs)
- [crates/h264/src/decoder.rs](crates/h264/src/decoder.rs)
- [crates/h264/src/dpb.rs](crates/h264/src/dpb.rs)
- [crates/h264/src/error.rs](crates/h264/src/error.rs)
- [crates/h264/src/inter.rs](crates/h264/src/inter.rs)
- [crates/h264/src/lib.rs](crates/h264/src/lib.rs)
- [crates/h264/src/params.rs](crates/h264/src/params.rs)
- [crates/h264/src/picture.rs](crates/h264/src/picture.rs)
- [crates/h264/src/slice.rs](crates/h264/src/slice.rs)
- [crates/h264/src/slicedec.rs](crates/h264/src/slicedec.rs)
- [crates/h264/src/synth_tests.rs](crates/h264/src/synth_tests.rs)
- [crates/h264/src/tables.rs](crates/h264/src/tables.rs)
- [crates/h264/src/transform.rs](crates/h264/src/transform.rs)
- [crates/h264/tests/common/mod.rs](crates/h264/tests/common/mod.rs)
- [crates/h264/tests/conformance.rs](crates/h264/tests/conformance.rs)
- [crates/h264/tests/headers.rs](crates/h264/tests/headers.rs)
- [crates/h264enc/examples/h264enc_synth.rs](crates/h264enc/examples/h264enc_synth.rs)
- [crates/h264enc/src/cabac_mb.rs](crates/h264enc/src/cabac_mb.rs)
- [crates/h264enc/src/cavlc.rs](crates/h264enc/src/cavlc.rs)
- [crates/h264enc/src/dsp.rs](crates/h264enc/src/dsp.rs)
- [crates/h264enc/src/lib.rs](crates/h264enc/src/lib.rs)
- [crates/h264enc/src/ratecontrol.rs](crates/h264enc/src/ratecontrol.rs)
- [crates/h264enc/src/slice.rs](crates/h264enc/src/slice.rs)
- [crates/h264enc/src/syntax.rs](crates/h264enc/src/syntax.rs)
- [crates/h264enc/src/transform.rs](crates/h264enc/src/transform.rs)
- [crates/h264enc/tests/ffmpeg_oracle.rs](crates/h264enc/tests/ffmpeg_oracle.rs)

</details>



## Purpose and Scope

This document specifies the internal architecture, algorithms, and data flow of the clean-room, pure-Rust H.264/AVC decoder (`filmcraft-h264`) and associated encoder components (`h264enc`). Conforming to ITU-T Rec. H.264 (ISO/IEC 14496-10), the decoder handles progressive 8-bit 4:2:0 streams across Baseline, Main, and High profiles. It features zero `unsafe` blocks, frame-level multithreading via `rayon`, a pipelined deblocking filter, and a draft mode for reduced-resolution playback [crates/h264/README.md:1-39](), [crates/h264/src/lib.rs:1-17]().

---

## 1. Bitstream Parsing & NAL Units

The bitstream layer processes raw byte buffers into Network Abstraction Layer (NAL) units using Annex-B byte stream syntax or length-prefixed (`avcC`) sample structures [crates/h264/README.md:16-18](). 

The entry-level decoder state machine (`Decoder`) initializes sequence parameter sets (`Sps`) and picture parameter sets (`Pps`) [crates/h264/src/decoder.rs:80-90](). The parser strips emulation prevention bytes via `unescape_rbsp` and extracts SPS fields including scaling lists, cropping rectangles, and VUI/HRD parameters [crates/h264/README.md:16-18](), [crates/h264/src/decoder.rs:17-17](). Slice headers are parsed to determine picture order count (POC types 0, 1, and 2), reference list modifications, and memory management control operations (MMCO) [crates/h264/README.md:19-21]().

```mermaid
graph TD
    A["RawBytes"] -->|annexb_nals / length_prefixed_nals| B["NalHeader"]
    B -->|unescape_rbsp| C["RBSPPayload"]
    C -->|Sps / Pps Parsing| D["DecoderState"]
    D -->|SliceHeader| E["SliceDecoder"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bitstream parsing flow mapping raw input bytes to `SliceDecoder` via NAL parsing utilities.*

**Sources:** `crates/h264/src/lib.rs:1-17](), [crates/h264/src/decoder.rs:1-101](), [crates/h264/README.md:16-21]()`

---

## 2. Entropy Coding: CABAC & CAVLC

Entropy decoding supports both Context-Adaptive Variable Length Coding (CAVLC) for residual blocks and Context-Adaptive Binary Arithmetic Coding (CABAC) for high-efficiency profiles [crates/h264/src/lib.rs:1-5]().

The CABAC arithmetic decoding engine (`Cabac`) implements range-based state transitions without conditional branches on unpredictable range values [crates/h264/src/cabac.rs:66-156](). It initializes 1024 context variables (`NUM_CTX`) using linear interpolation formulas driven by the slice QP and `cabac_init_idc` [crates/h264/src/cabac.rs:63-95](). Context-coded bins are parsed via `Cabac::decode_decision`, while bypass and terminate bins handle syntax markers and end-of-slice checks [crates/h264/src/cabac_mb.rs:42-65]().

```mermaid
graph TD
    A["Cabac::new"] -->|init_contexts| B["ContextTable (NUM_CTX=1024)"]
    B -->|init_engine| C["ArithmeticDecoderLoop"]
    C -->|decode_decision| D["BinVal (MPS/LPS)"]
    C -->|decode_terminate| E["EndofSlice / IPM"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Control flow of the CABAC engine involving `Cabac` and context initialization [crates/h264/src/cabac.rs:66-109]()*.

**Sources:** `crates/h264/src/lib.rs:1-5](), [crates/h264/src/cabac.rs:66-165](), [crates/h264/src/cabac_mb.rs:40-65]()`

---

## 3. Slice Decode, Macroblocks & Transforms

Once slice headers and entropy engines are initialized, `SliceDecoder` processes macroblocks across I, P, and B slice types [crates/h264/src/slicedec.rs:189-195](). 

Macroblock types include Intra (4x4, 8x8, 16x16, I_PCM) and Inter predictions with varying partitions, explicit/implicit weighted prediction, and direct mode motion derivation [crates/h264/README.md:22-29](). Residual coefficients undergo scaling (dequantization) and inverse discrete cosine transforms [crates/h264/src/transform.rs:1-304](). The transform module implements vectorizable 4x4 IDCT (`idct4_add`) and 8x8 IDCT (`idct8_add`) alongside Intra16x16 DC Hadamard transforms (`luma_dc_dequant`) [crates/h264/src/transform.rs:46-180]().

```mermaid
graph TD
    A["SliceDecoder::decode_cabac"] -->|start_mb| B["MbState"]
    B -->|decode_mb_type| C["Intra / Inter Prediction"]
    C -->|LevelScale & dequant| D["idct4_add / idct8_add"]
    D -->|Reconstruction| E["PicState::mb_done"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Macroblock decoding pipeline through `SliceDecoder`, `PicState`, and transform routines [crates/h264/src/slicedec.rs:86-97](), [crates/h264/src/transform.rs:91-180]()*.

**Sources:** `crates/h264/src/slicedec.rs:189-195](), [crates/h264/src/transform.rs:1-304](), [crates/h264/README.md:22-29]()`

---

## 4. Deblocking Filter & Frame Parallelism

The deblocking filter (`deblock::deblock_mb`) applies boundary strength (`bS`) calculations and filtering across 8x8 and 4x4 block edges for progressive 4:2:0 video [crates/h264/src/deblock.rs:1-183](). 

To achieve frame-level parallelism, decoding work is partitioned across worker threads via `rayon` [crates/h264/src/decoder.rs:1-8], [crates/h264/src/decoder.rs:150-160](). `PicState` maintains row-level synchronization using `OnceLock` structures inside `Frame` [crates/h264/src/picture.rs:134-161](). Macroblock row `r` is deblocked as soon as row `r + 1` is reconstructed, and finished rows are published sequentially so subsequent picture jobs can consume reference rows without stalling the entire frame [crates/h264/src/slicedec.rs:101-125](), [crates/h264/README.md:61-71]().

Draft mode (`Decoder::set_draft`) bypasses the deblocking filter for non-reference pictures (`nal_ref_idc == 0`), improving playback performance while flagging modified outputs via `Picture::draft` [crates/h264/src/lib.rs:82-86](), [crates/h264/src/decoder.rs:184-192]().

```mermaid
graph TD
    A["Decoder::decode"] -->|RayonPool| B["PicState"]
    B -->|Reconstruct Row r+1| C["deblock::deblock_mb"]
    C -->|OnceLock::set| D["Frame::publish (Row r)"]
    D -->|Unlock Consumer| E["Dependent Picture Job"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 4: Thread synchronization architecture using `PicState`, `OnceLock`, and `deblock::deblock_mb` [crates/h264/src/decoder.rs:1-8](), [crates/h264/src/picture.rs:154-161](), [crates/h264/src/slicedec.rs:101-125]()*.

**Sources:** `crates/h264/src/deblock.rs:1-183](), [crates/h264/src/decoder.rs:1-192](), [crates/h264/src/picture.rs:134-181](), [crates/h264/README.md:61-95]()`

---

## 5. Decoded Picture Buffer (DPB) & Reference Management

The Decoded Picture Buffer (`Dpb`) manages reference frame storage, reordering, and bumping operations [crates/h264/README.md:30-31](). 

It enforces reference frame limits derived from stream levels or VUI `max_dec_frame_buffering` parameters. Memory Management Control Operations (MMCO operations 1 through 6) and sliding-window frame management update short-term and long-term reference markings [crates/h264/README.md:30-31](). The DPB outputs fully decoded, cropped pictures in presentation order complete with presentation timestamps (`pts`), sample aspect ratios (`sar`), and ITU-T H.273 color descriptions (`ColorInfo`) [crates/h264/src/lib.rs:49-86](), [crates/h264/README.md:34-35]().

**Sources:** `crates/h264/src/dpb.rs:1-150](), [crates/h264/src/lib.rs:49-86](), [crates/h264/README.md:30-35]()`

---

## 6. Encoder (`h264enc`) Overview

Complementing the decoder, the `filmcraft-h264enc` crate provides H.264 bitstream encoding capabilities [crates/h264enc/src/lib.rs:1-10](). 

It structures macroblock analysis, rate control models, forward transforms, and entropy encoding (CAVLC/CABAC) to emit compliant NAL units [crates/h264enc/src/lib.rs:1-50](). Tested against external oracles such as FFmpeg (`crates/h264enc/tests/ffmpeg_oracle.rs`), the encoder shares data structures for scaling matrices and quantization parameters with the core codec hub [crates/h264enc/tests/ffmpeg_oracle.rs:1-40]().

**Sources:** `crates/h264enc/src/lib.rs:1-50](), [crates/h264enc/tests/ffmpeg_oracle.rs:1-40]()`

---

