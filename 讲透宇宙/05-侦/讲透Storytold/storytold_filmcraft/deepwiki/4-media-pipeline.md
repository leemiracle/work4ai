<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 4 Media Pipeline · fetched 2026-11-16 -->

# Media Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codecs/Cargo.toml](crates/codecs/Cargo.toml)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/src/lib.rs](crates/codecs/src/lib.rs)
- [crates/codecs/src/mkv.rs](crates/codecs/src/mkv.rs)
- [crates/codecs/src/mp4.rs](crates/codecs/src/mp4.rs)
- [crates/codecs/src/tests.rs](crates/codecs/src/tests.rs)
- [crates/codecs/src/video.rs](crates/codecs/src/video.rs)
- [crates/codecs/tests/mp4_oracle.rs](crates/codecs/tests/mp4_oracle.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [docs/performance.md](docs/performance.md)

</details>



The media pipeline provides high-performance media ingestion, container demuxing, decoding, frame pooling, and caching across supported video and audio formats. It abstracts file access through a unified `MediaSource` interface and manages memory efficiency via GOP-aware random access caches and recycled frame pools [crates/codecs/src/lib.rs:1-18]().

For detailed information, see the child pages below:
- [Containers & Demuxing](#4.1)
- [Codec Hub & Frame Caching](#4.2)
- [Video Decoders](#4.3)
- [Audio Decoders & DSP](#4.4)
- [Media Pool, Proxies & Relinking](#4.5)
- [Platform Hardware Acceleration](#4.6)

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space"]
    File["Media File / Stream"] --> Source["crates/codecs/src/lib.rs:openers"]
    Source --> Mp4["crates/codecs/src/mp4.rs:Mp4Source"]
    Source --> Mkv["crates/codecs/src/mkv.rs:MkvSource"]
    Mp4 --> Cache["crates/codecs/src/gop.rs:GopCache"]
    Mkv --> Cache
    Cache --> Decoder["crates/codecs/src/video.rs:VideoDecoder"]
    Decoder --> Pool["crates/frame/src/pool.rs:recycle"]
```
Sources: [crates/codecs/src/lib.rs:1-125](), [crates/codecs/src/gop.rs:113-123](), [crates/frame/src/pool.rs:1-10]()

---

## 4.1 Containers & Demuxing

Container demuxing handles parsing of container formats including ISOBMFF/MP4, Matroska, MXF, MPEG-TS/PS, Ogg, and CFB structures. The `ByteReader` abstraction allows positional reads over memory or file streams, decoding sample tables and track info on demand to minimize memory overhead during project loading [crates/codecs/src/lib.rs:6-15]().

For details, see [Containers & Demuxing](#4.1).

Sources: [crates/codecs/src/lib.rs:6-15]()

---

## 4.2 Codec Hub & Frame Caching

The `filmcraft-codecs` crate manages decoder registration and the `VideoDecoder` trait implementation. `GopCache` provides GOP-aware random access by seeking to the preceding sync sample, decoding forward, and caching decoded frames indexed by presentation timestamp (`pts`). It coordinates with draft decoding modes and shared frame pools to track performance counters [crates/codecs/src/lib.rs:3-10](), [crates/codecs/src/gop.rs:20-42]().

```mermaid
graph TD
    subcode2["GOP Cache & Frame Lifecycle"]
    Req["FrameRequest"] --> CacheLookup["crates/codecs/src/gop.rs:GopCache::cached"]
    CacheLookup -- "Hit" --> ReturnFrame["Return Arc<VideoFrame>"]
    CacheLookup -- "Miss" --> SyncFind["crates/codecs/src/gop.rs:VideoSamples::sync_before"]
    SyncFind --> DecodeForward["VideoDecoder::decode"]
    DecodeForward --> FramePool["crates/frame/src/pool.rs:recycle"]
    FramePool --> CacheStore["Store in GopCache"]
```
Sources: [crates/codecs/src/gop.rs:113-174](), [crates/codecs/src/lib.rs:3-10]()

For details, see [Codec Hub & Frame Caching](#4.2).

Sources: [crates/codecs/src/lib.rs:3-10](), [crates/codecs/src/gop.rs:20-42]()

---

## 4.3 Video Decoders

Video decoders comprise a set of pure-Rust codec crates behind the unified `VideoDecoder` trait, handling stream initialization, slice parsing, picture reordering, and fallback paths.

For details, see [Video Decoders](#4.3).

Sources: [crates/codecs/src/lib.rs:67-77](), [crates/codecs/src/video.rs:19-48]()

### 4.3.1 H.264 Decoder & Encoder
Parses bitstreams, manages CABAC/CAVLC entropy decoding, slice decoding, deblocking filters, and the Decoded Picture Buffer (DPB). The `h264enc` module handles encoding logic.

For details, see [H.264 Decoder & Encoder](#4.3.1).

Sources: [crates/codecs/src/lib.rs:67-69]()

### 4.3.2 HEVC, VP9, AV1
Implements decoding for modern video codecs including tile handling, transform blocks, loop filters, CDEF, and film grain synthesis.

For details, see [HEVC, VP9, AV1](#4.3.2).

Sources: [crates/codecs/src/lib.rs:70-72]()

### 4.3.3 Intra-frame & Mezzanine Codecs
Provides high-performance decoding and encoding for edit-friendly formats like Apple ProRes, Avid DNxHD/HR, MPEG-2 video, and Motion-JPEG.

For details, see [Intra-frame & Mezzanine Codecs](#4.3.3).

Sources: [crates/codecs/src/lib.rs:73-77]()

---

## 4.4 Audio Decoders & DSP

Audio processing supports AAC, AC-3, and Opus stream decoding, coupled with the `audio-dsp` subsystem for biquad filters, loudness analysis, oversampling, and sample-accurate synchronization.

For details, see [Audio Decoders & DSP](#4.4).

Sources: [crates/codecs/src/lib.rs:13-16](), [crates/codecs/Cargo.toml:31-39]()

---

## 4.5 Media Pool, Proxies & Relinking

The `MediaPool` manages source resolution, opener bindings, proxy substitution, offline slates, and fingerprint-based relinking for media items referenced in the project document model [crates/engine/src/media_pool.rs:1-12]().

For details, see [Media Pool, Proxies & Relinking](#4.5).

Sources: [crates/engine/src/media_pool.rs:1-12]()

---

## 4.6 Platform Hardware Acceleration

Hardware acceleration integrates platform-specific decoders such as VideoToolbox on macOS, platform hooks, and WebCodecs paths for web-based deployments [crates/platform/src/videotoolbox.rs:1-16](), [docs/performance.md:86-102]().

For details, see [Platform Hardware Acceleration](#4.6).

Sources: [crates/platform/src/videotoolbox.rs:1-16](), [docs/performance.md:86-102]()

---

