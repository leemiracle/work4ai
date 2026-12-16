<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · extra page HEVC, VP9, AV1 · fetched 2026-11-16 -->

# HEVC, VP9, AV1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/av1/Cargo.toml](crates/av1/Cargo.toml)
- [crates/av1/README.md](crates/av1/README.md)
- [crates/av1/examples/av1dec.rs](crates/av1/examples/av1dec.rs)
- [crates/av1/src/bits.rs](crates/av1/src/bits.rs)
- [crates/av1/src/cdef.rs](crates/av1/src/cdef.rs)
- [crates/av1/src/cdf.rs](crates/av1/src/cdf.rs)
- [crates/av1/src/decoder.rs](crates/av1/src/decoder.rs)
- [crates/av1/src/frame.rs](crates/av1/src/frame.rs)
- [crates/av1/src/grain.rs](crates/av1/src/grain.rs)
- [crates/av1/src/header.rs](crates/av1/src/header.rs)
- [crates/av1/src/inter.rs](crates/av1/src/inter.rs)
- [crates/av1/src/inter_info.rs](crates/av1/src/inter_info.rs)
- [crates/av1/src/intra.rs](crates/av1/src/intra.rs)
- [crates/av1/src/lib.rs](crates/av1/src/lib.rs)
- [crates/av1/src/mvpred.rs](crates/av1/src/mvpred.rs)
- [crates/av1/src/postfilter.rs](crates/av1/src/postfilter.rs)
- [crates/av1/src/spec_tables.rs](crates/av1/src/spec_tables.rs)
- [crates/av1/src/state.rs](crates/av1/src/state.rs)
- [crates/av1/src/stats.rs](crates/av1/src/stats.rs)
- [crates/av1/src/symbol.rs](crates/av1/src/symbol.rs)
- [crates/av1/src/tile.rs](crates/av1/src/tile.rs)
- [crates/av1/src/transform.rs](crates/av1/src/transform.rs)
- [crates/av1/tests/common/mod.rs](crates/av1/tests/common/mod.rs)
- [crates/av1/tests/conformance.rs](crates/av1/tests/conformance.rs)
- [crates/av1/tests/oracle_inter.rs](crates/av1/tests/oracle_inter.rs)
- [crates/av1/tests/oracle_intra.rs](crates/av1/tests/oracle_intra.rs)
- [crates/av1/tests/perf.rs](crates/av1/tests/perf.rs)
- [crates/av1/tools/extract_tables.py](crates/av1/tools/extract_tables.py)
- [crates/hevc/README.md](crates/hevc/README.md)
- [crates/hevc/examples/hevcdec.rs](crates/hevc/examples/hevcdec.rs)
- [crates/hevc/src/cabac.rs](crates/hevc/src/cabac.rs)
- [crates/hevc/src/decoder.rs](crates/hevc/src/decoder.rs)
- [crates/hevc/src/dpb.rs](crates/hevc/src/dpb.rs)
- [crates/hevc/src/filter.rs](crates/hevc/src/filter.rs)
- [crates/hevc/src/inter.rs](crates/hevc/src/inter.rs)
- [crates/hevc/src/lib.rs](crates/hevc/src/lib.rs)
- [crates/hevc/src/params.rs](crates/hevc/src/params.rs)
- [crates/hevc/src/slicedec.rs](crates/hevc/src/slicedec.rs)
- [crates/hevc/src/synth_tests.rs](crates/hevc/src/synth_tests.rs)
- [crates/hevc/tests/common/mod.rs](crates/hevc/tests/common/mod.rs)
- [crates/hevc/tests/conformance.rs](crates/hevc/tests/conformance.rs)
- [crates/vp9/README.md](crates/vp9/README.md)
- [crates/vp9/examples/vp9dec.rs](crates/vp9/examples/vp9dec.rs)
- [crates/vp9/src/boolcoder.rs](crates/vp9/src/boolcoder.rs)
- [crates/vp9/src/decoder.rs](crates/vp9/src/decoder.rs)
- [crates/vp9/src/frame.rs](crates/vp9/src/frame.rs)
- [crates/vp9/src/inter.rs](crates/vp9/src/inter.rs)
- [crates/vp9/src/lib.rs](crates/vp9/src/lib.rs)
- [crates/vp9/src/loopfilter.rs](crates/vp9/src/loopfilter.rs)
- [crates/vp9/src/probs.rs](crates/vp9/src/probs.rs)
- [crates/vp9/src/tile.rs](crates/vp9/src/tile.rs)
- [crates/vp9/src/tile/recon.rs](crates/vp9/src/tile/recon.rs)
- [crates/vp9/src/transform.rs](crates/vp9/src/transform.rs)
- [crates/vp9/src/transform_gen.rs](crates/vp9/src/transform_gen.rs)
- [crates/vp9/tests/common/mod.rs](crates/vp9/tests/common/mod.rs)
- [crates/vp9/tests/conformance.rs](crates/vp9/tests/conformance.rs)
- [crates/vp9/tests/perf.rs](crates/vp9/tests/perf.rs)
- [crates/vp9/tests/robustness.rs](crates/vp9/tests/robustness.rs)
- [crates/vp9/tests/synthetic.rs](crates/vp9/tests/synthetic.rs)
- [crates/vp9/tools/gen_transforms.py](crates/vp9/tools/gen_transforms.py)

</details>



## Purpose and Scope
This section details the pure-Rust, clean-room video decoder implementations for HEVC, VP9, and AV1 located in `crates/hevc`, `crates/vp9`, and `crates/av1`. These Level 0 (L0) crates operate without `unsafe` code and provide bit-exact planar decoding, multi-threaded frame and tile scheduling, transform math, and filtering (loop filters, CDEF, loop restoration, and film grain synthesis) used by the FilmCraft media pipeline.

---

## 1. AV1 Decoder Internals
The `filmcraft-av1` crate implements the AV1 Bitstream & Decoding Process Specification v1.0.0 with Errata 1 [crates/av1/src/lib.rs:1-3] (`crates/av1`). 

### OBU Parsing and Scheduling
Temporal units are parsed into OpenBitstream Units (OBUs) by [`Decoder`](crates/av1/src/decoder.rs) [crates/av1/src/decoder.rs:187]. Sequence headers, frame headers, and tile groups are extracted [crates/av1/src/decoder.rs:26-34]. Headers are parsed sequentially on the calling thread, while frames are encapsulated into `FrameJob` structs [crates/av1/src/decoder.rs:87] and dispatched to a Rayon thread pool [crates/av1/src/decoder.rs:152] once their dependency reference slots (`FrameSlot`) are fulfilled [crates/av1/src/decoder.rs:91]. Within individual frames, tiles and post-filter row bands execute concurrently [crates/av1/src/decoder.rs:1-10].

```mermaid
graph TD
  AV1Input["Temporal Unit Data"] -->|Decoder::decode_pts| Av1Dec["crates/av1/src/decoder.rs:Decoder"]
  Av1Dec -->|Parse OBUs| FrameJobStruct["crates/av1/src/decoder.rs:FrameJob"]
  FrameJobStruct -->|Wait Refs & Spawn| TileDec["crates/av1/src/tile.rs:TileDecoder"]
  TileDec -->|Symbol Decode & Recon| PostFilter["crates/av1/src/postfilter.rs:apply"]
  PostFilter -->|LoopFilter, CDEF, LR| GrainProc["crates/av1/src/grain.rs:apply_film_grain"]
  GrainProc -->|Shown Picture| PicStruct["crates/av1/src/lib.rs:Picture"]
```
*Sources: `crates/av1/src/lib.rs:52-69`, `crates/av1/src/decoder.rs:87-102`, `crates/av1/src/postfilter.rs:10-33`*

### Tiles, Transforms, and Inter Prediction
Tiles are decoded using [`TileDecoder`](crates/av1/src/tile.rs) [crates/av1/src/tile.rs:71], handling partitions, syntax elements, and coefficient entropy decoding via [`SymbolDecoder`](crates/av1/src/symbol.rs) with CDF adaptation [crates/av1/src/decoder.rs:16-24]. Inverse transforms include 2D DCT, ADST, flip ADST, identity, and WHT for lossless modes [crates/av1/src/transform.rs:1-150]. Inter prediction (spec 7.11.3) supports motion vector scaling, 8-tap sub-pixel filters, global and local warp models, OBMC, and wedge/difference-weighted masks implemented in [`inter.rs`](crates/av1/src/inter.rs) [crates/av1/src/inter.rs:1-3].

Sources: `crates/av1/src/tile.rs:71-114`, `crates/av1/src/inter.rs:1-57`, `crates/av1/src/transform.rs:1-180`

### Post-Filters: Loop Filter, CDEF, Loop Restoration, and Film Grain
The post-filter pipeline (`crates/av1/src/postfilter.rs`) coordinates four distinct in-loop stages before output generation:
1. **Loop Filter (7.14):** Adaptive sample filtering based on block boundaries, segment data, and quantization deltas [crates/av1/src/postfilter.rs:38-155].
2. **CDEF (7.15):** Constrained Directional Enhancement Filter reducing directional ringing artifacts.
3. **Super-resolution Upscaling (7.16):** Resizes frames horizontally prior to restoration [crates/av1/src/postfilter.rs:19-26].
4. **Loop Restoration (7.17):** Wiener and self-guided restoration filters applied across striped regions [crates/av1/src/postfilter.rs:27-32].
5. **Film Grain Synthesis (7.18.3):** Procedural grain added to output pictures matching parameters defined in the frame header [crates/av1/README.md:41].

Sources: `crates/av1/src/postfilter.rs:1-33`, `crates/av1/README.md:37-41`

---

## 2. VP9 Decoder Internals
The `filmcraft-vp9` crate implements the VP9 Bitstream & Decoding Process Specification v0.6 (`crates/vp9`) [crates/av1/README.md:1-6]. 

### Frame Threading and Band Assembly
VP9 decoding utilizes a banded frame architecture where superblock rows ("bands") are filtered and published incrementally [crates/vp9/README.md:76]. The `Decoder` manages 8 reference slots and probability contexts [crates/vp9/src/decoder.rs:60-62]. Tile columns are decoded in parallel by `TileDecoder` instances, writing mode information and residual tokens into private strips [crates/vp9/README.md:71-74].

```mermaid
graph TD
  VP9Chunk["IVF / WebM Chunk"] -->|Decoder::decode| Vp9Dec["crates/vp9/src/decoder.rs:Decoder"]
  Vp9Dec -->|Superframe Split| TileDecVp9["crates/vp9/src/tile.rs:TileDecoder"]
  TileDecVp9 -->|Parallel Tile Columns| LoopFilterVp9["crates/vp9/src/loopfilter.rs:filter_superblock"]
  LoopFilterVp9 -->|Band Assembly via OnceLock| FrameBufVp9["crates/vp9/src/frame.rs:Frame"]
  FrameBufVp9 -->|RefPlane reads span| InterPredVp9["crates/av1/src/inter.rs:predict"]
  InterPredVp9 -->|Finished Picture| PendingVp9["crates/vp9/src/decoder.rs:Pending"]
```
*Sources: `crates/vp9/src/decoder.rs:136-168`, `crates/vp9/src/loopfilter.rs:9-25`, `crates/vp9/src/inter.rs:15-30`*

### Transforms and Sub-Pixel Interpolation
VP9 inverse transforms (DCT/ADST from size 4 to 32, and WHT for lossless modes) are generated via `tools/gen_transforms.py` into `transform_gen.rs` [crates/av1/README.md:11-12]. Inter block prediction uses separable 8-tap sub-sample interpolation filters with edge clamping (`SUBPEL_FILTERS`) [crates/vp9/src/inter.rs:1-12]. `RefPlane` reads reference rows through [`Frame::row`](crates/vp9/src/frame.rs) and [`Frame::span`](crates/vp9/src/frame.rs), synchronizing via thread-safe synchronization primitives so subsequent frames can decode while earlier frames complete loop filtering [crates/vp9/README.md:76-80].

Sources: `crates/vp9/src/inter.rs:1-54`, `crates/vp9/src/transform.rs:1-53`, `crates/vp9/README.md:70-87`

---

## 3. HEVC Decoder Internals
The `crates/hevc` crate provides a clean-room pure-Rust HEVC (H.265) decoder. 

### Slicedec, CABAC, and DPB
* **Slice Decoding (`slicedec.rs`):** Parses slice segments, Coding Tree Units (CTUs), and coordinate transformations for transform blocks and prediction units.
* **CABAC Entropy Decoding (`cabac.rs`):** Implements Context-Adaptive Binary Arithmetic Coding for syntax elements, context initialization, and bypass decoding.
* **Decoded Picture Buffer (`dpb.rs`):** Manages reference picture sets (RPS), short-term and long-term reference frames, picture output ordering, and bumping processes.
* **Deblocking & Sample Adaptive Offset (`filter.rs`):** Executes in-loop deblocking filtering across vertical and horizontal block edges, followed by SAO edge and band offset classifications.

Sources: `crates/hevc/src/decoder.rs:1`, `crates/hevc/src/cabac.rs:1`, `crates/hevc/src/dpb.rs:1`, `crates/hevc/src/filter.rs:1`

---

## 4. Conformance Testing & Verification
All three decoder crates validate correctness against external reference decoders and test suites without utilizing external decoder source code.

| Crate | Reference Oracle / Tool | Conformance Test Suite / Method |
|---|---|---|
| `filmcraft-av1` | `libdav1d` (via `tests/oracle_inter.rs`, `oracle_intra.rs`) | AOM conformance test vectors (`av1-1-b8-02-allintra`, `05-mv`, `06-mfmv`, `24-monochrome`, etc.) [crates/av1/README.md:46-65] |
| `filmcraft-vp9` | `libvpx-vp9` / `ffmpeg` (`tests/conformance.rs`) | Sample-exact comparison across 1, 3, and multi-threaded execution profiles [crates/vp9/README.md:104-108] |
| `filmcraft-hevc` | Reference conformance streams (`synth_tests.rs`) | Bitstream compliance tests covering tiles, SAO, and slice boundary conditions [crates/hevc/src/synth_tests.rs:1] |

Sources: `crates/av1/README.md:44-65`, `crates/vp9/README.md:101-109`, `crates/hevc/src/synth_tests.rs:1`

---

