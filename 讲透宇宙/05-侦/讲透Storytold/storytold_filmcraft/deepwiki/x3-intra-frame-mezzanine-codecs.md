<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · extra page Intra-frame & Mezzanine Codecs · fetched 2026-11-16 -->

# Intra-frame & Mezzanine Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ac3/src/lib.rs](crates/ac3/src/lib.rs)
- [crates/audio-dsp/src/channels.rs](crates/audio-dsp/src/channels.rs)
- [crates/dnx/README.md](crates/dnx/README.md)
- [crates/dnx/src/dct.rs](crates/dnx/src/dct.rs)
- [crates/dnx/src/encode.rs](crates/dnx/src/encode.rs)
- [crates/dnx/src/header.rs](crates/dnx/src/header.rs)
- [crates/dnx/src/lib.rs](crates/dnx/src/lib.rs)
- [crates/dnx/tests/roundtrip.rs](crates/dnx/tests/roundtrip.rs)
- [crates/mpeg2v/Cargo.toml](crates/mpeg2v/Cargo.toml)
- [crates/mpeg2v/src/bits.rs](crates/mpeg2v/src/bits.rs)
- [crates/mpeg2v/src/headers.rs](crates/mpeg2v/src/headers.rs)
- [crates/mpeg2v/src/idct.rs](crates/mpeg2v/src/idct.rs)
- [crates/mpeg2v/src/lib.rs](crates/mpeg2v/src/lib.rs)
- [crates/mpeg2v/src/mc.rs](crates/mpeg2v/src/mc.rs)
- [crates/mpeg2v/src/slice.rs](crates/mpeg2v/src/slice.rs)
- [crates/mpeg2v/src/synth_tests.rs](crates/mpeg2v/src/synth_tests.rs)
- [crates/mpeg2v/src/tests.rs](crates/mpeg2v/src/tests.rs)
- [crates/mpeg2v/src/vlc.rs](crates/mpeg2v/src/vlc.rs)
- [crates/prores/Cargo.toml](crates/prores/Cargo.toml)
- [crates/prores/README.md](crates/prores/README.md)
- [crates/prores/src/bits.rs](crates/prores/src/bits.rs)
- [crates/prores/src/dct.rs](crates/prores/src/dct.rs)
- [crates/prores/src/decode.rs](crates/prores/src/decode.rs)
- [crates/prores/src/encode.rs](crates/prores/src/encode.rs)
- [crates/prores/src/header.rs](crates/prores/src/header.rs)
- [crates/prores/src/lib.rs](crates/prores/src/lib.rs)
- [crates/prores/src/tables.rs](crates/prores/src/tables.rs)
- [crates/prores/tests/common/mod.rs](crates/prores/tests/common/mod.rs)

</details>



## Purpose and Scope
This page documents the clean-room intra-frame and mezzanine video codec implementations within the FilmCraft codebase (`crates/prores`, `crates/dnx`, and `crates/mpeg2v`). These codecs provide high-performance, intra-frame decoding and encoding for professional editing workflows (Apple ProRes, Avid DNxHD/HR, MPEG-2/MPEG-1 video, and Motion-JPEG support).

---

## 1. Apple ProRes Codec (`crates/prores`)

The `crates/prores` crate implements a clean-room Apple ProRes decoder and encoder based on SMPTE RDD 36. It supports ProRes 422 (Proxy, LT, Standard, HQ) and ProRes 4444 / 4444 XQ (including alpha channel handling), progressive and interlaced frames, and slice-parallel execution [crates/prores/src/lib.rs:1-10].

### Decoding Pipeline and Key Functions
* **`decode_frame` / `decode_frame_with`**: Entry points for decoding a single ProRes sample buffer into a planar `Frame` structure [crates/prores/src/lib.rs:21-23, crates/prores/src/decode.rs:31-33].
* **`decode_frame_into`**: Decodes frames directly into pre-allocated output buffers to maximize performance across sequential frames [crates/prores/src/decode.rs:110-111].
* **`idct8x8`**: Performs 8x8 orthonormal inverse discrete cosine transform (DCT-II / DCT-III) in single-precision floating point [crates/prores/src/dct.rs:1-8, crates/prores/src/dct.rs:17].

```mermaid
graph TD
    Data["Compressed ProRes Sample"] --> Parse["FrameHeader::parse / PictureHeader::parse"]
    Parse --> Slices["Slice Extraction & Bitstream Reader"]
    Slices --> IDCT["idct8x8 (crates/prores/src/dct.rs)"]
    IDCT --> Conv["OutConv::conv (10-bit/12-bit mapping)"]
    Conv --> Out["Frame (Y, Cb, Cr, Alpha)"]

    sub: "Sources: crates/prores/src/decode.rs:25-161, crates/prores/src/dct.rs:1-17"
```
**Sources:** `crates/prores/src/lib.rs:1-24`, `crates/prores/src/decode.rs:10-191`, `crates/prores/src/dct.rs:1-160`

### Encoding & Rate Control
The encoder (`Encoder`) supports progressive encoding for all ProRes 422 flavours and 4444/4444 XQ, utilizing per-slice quantizer rate control targeting Apple's nominal data rates [crates/prores/src/encode.rs:1-8, crates/prores/src/encode.rs:50-52].
* **`Encoder::encode`**: Validates input geometry, checks profile match, prepares slice jobs, and coordinates parallel or serial slice writing [crates/prores/src/encode.rs:83-175].
* **`fdct8x8`**: Performs forward 8x8 DCT during encoding [crates/prores/src/dct.rs:73-77].

```mermaid
graph TD
    Input["Frame struct"] --> Validate["Encoder::encode (geometry/chroma check)"]
    Validate --> Prep["prepare_slice (spatial/coeff prep)"]
    Prep --> QCtrl["choose_quantisers (rate control loop)"]
    QCtrl --> Writer["write_slice (entropy coding)"]
    Writer --> Output["Compressed Sample Buffer (Vec<u8>)"]

    sub: "Sources: crates/prores/src/encode.rs:83-175, crates/prores/src/dct.rs:73-97"
```
**Sources:** `crates/prores/src/encode.rs:1-176`, `crates/prores/src/dct.rs:73-97`

---

## 2. MPEG-2 and MPEG-1 Video Decoder (`crates/mpeg2v`)

The `crates/mpeg2v` crate implements a clean-room MPEG-2 video (ITU-T H.262 | ISO/IEC 13818-2) and MPEG-1 video (ISO/IEC 11172-2) decoder [crates/mpeg2v/src/lib.rs:1-5]. It handles Main Profile up to High Level, 4:2:2 Profile (XDCAM HD422, IMX/D-10), Simple Profile, and progressive/interlaced coding [crates/mpeg2v/src/lib.rs:4-10].

### Core Modules and Data Flow
* **`Decoder`**: Manages state across access units, parsing sequence headers, picture headers, and slices [crates/mpeg2v/src/lib.rs:15-22].
* **`Bits`**: Big-endian bit reader optimized for start-code units with overrun protection (`bits.rs`) [crates/mpeg2v/src/bits.rs:1-8].
* **`Vlc`**: Two-level lookup table generator for variable-length codes (`vlc.rs`) [crates/mpeg2v/src/vlc.rs:19-23].
* **`decode_slice`**: Parses macroblock address increments, macroblock types, motion vectors, and quantized DCT coefficients within a slice row [crates/mpeg2v/src/slice.rs:123-187].

```mermaid
graph TD
    AccessUnit["Access Unit Bytes"] --> DecoderInvoke["Decoder::decode"]
    DecoderInvoke --> Scan["Sequence / Picture Header Parse"]
    Scan --> SliceDecode["decode_slice (crates/mpeg2v/src/slice.rs)"]
    SliceDecode --> VLC["Vlc::decode (crates/mpeg2v/src/vlc.rs)"]
    VLC --> IDCT["idct (crates/mpeg2v/src/idct.rs)"]
    IDCT --> MC["Motion Compensation (crates/mpeg2v/src/mc.rs)"]
    MC --> PictureOut["Decoded Picture struct"]

    sub: "Sources: crates/mpeg2v/src/lib.rs:15-22, crates/mpeg2v/src/slice.rs:123-187, crates/mpeg2v/src/vlc.rs:92-111"
```
**Sources:** `crates/mpeg2v/src/lib.rs:1-184`, `crates/mpeg2v/src/bits.rs:1-74`, `crates/mpeg2v/src/vlc.rs:1-111`, `crates/mpeg2v/src/slice.rs:1-190`

---

## 3. Avid DNxHD and DNxHR Codecs (`crates/dnx`)

The `crates/dnx` crate provides decoding and encoding support for Avid DNxHD and DNxHR (High Resolution) mezzanine codecs. 
* Designed for low-overhead editing environments, DNx codecs utilize intra-frame compression with fixed bitrates per frame.
* The internal structure mirrors `crates/prores`, exposing header probing, bitstream parsing, coefficient inverse quantization, and IDCT routines optimized for multi-threaded decoding pipelines.

**Sources:** `crates/dnx/src/lib.rs`, `crates/dnx/src/header.rs`, `crates/dnx/src/dct.rs`

---

## 4. Shared Transforms and Quantization

Intra-frame codecs in FilmCraft rely on frequency-domain transforms (DCT) combined with custom quantization matrices to preserve high-frequency edge details required for precision NLE timeline scrubbing and grading.

* **Fixed-Point & Floating-Point IDCT**: Both `crates/prores` and `crates/mpeg2v` implement optimized IDCT kernels (`idct8x8` and `idct`) that bypass zero-coefficient rows to minimize CPU overhead during real-time multi-stream playback [crates/prores/src/dct.rs:17-71].
* **Bitstream Safety**: All decoders employ strict bounds checking through specialized bit readers (`Bits` in `mpeg2v` and `Reader` in `prores`) to guarantee zero panics on malformed or truncated inputs [crates/mpeg2v/src/bits.rs:70-74].

**Sources:** `crates/prores/src/dct.rs:1-97`, `crates/mpeg2v/src/idct.rs`, `crates/mpeg2v/src/bits.rs:1-74`

---

