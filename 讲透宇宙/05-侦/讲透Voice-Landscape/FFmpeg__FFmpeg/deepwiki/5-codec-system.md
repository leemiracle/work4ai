<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 5 Codec System · fetched 2026-12-09 -->

# Codec System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/codecs.texi](doc/codecs.texi)
- [doc/formats.texi](doc/formats.texi)
- [libavcodec/avcodec.c](libavcodec/avcodec.c)
- [libavcodec/avcodec.h](libavcodec/avcodec.h)
- [libavcodec/codec_internal.h](libavcodec/codec_internal.h)
- [libavcodec/options_table.h](libavcodec/options_table.h)
- [libavcodec/packet.c](libavcodec/packet.c)
- [libavcodec/packet.h](libavcodec/packet.h)
- [libavcodec/parser.c](libavcodec/parser.c)
- [libavcodec/parser_internal.h](libavcodec/parser_internal.h)
- [libavcodec/parsers.c](libavcodec/parsers.c)
- [libavcodec/rw2_parser.c](libavcodec/rw2_parser.c)
- [libavcodec/tests/avcodec.c](libavcodec/tests/avcodec.c)
- [libavcodec/version_major.h](libavcodec/version_major.h)
- [libavformat/avformat_internal.h](libavformat/avformat_internal.h)
- [libavformat/options_table.h](libavformat/options_table.h)

</details>



## Purpose and Scope

This page provides a high-level overview of FFmpeg's codec subsystem implemented in `libavcodec`. It covers the foundational infrastructure (registration, discovery, and the unified send/receive API), video and audio codec families, image and specialized codecs, and metadata/HDR integration. 

As a parent page, this document summarizes architectural concepts and links to dedicated child pages for deep technical details:
- **Codec Infrastructure** — Codec registration, discovery, common APIs, and bitstream filters. See [Codec Infrastructure](#5.1).
- **Video Codecs** — Implementations of video codecs, MPEG video infrastructure, FFV1, HEVC, VVC, and SIMD optimizations. See [Video Codecs](#5.2).
- **Audio Codecs** — Audio codec implementations including AAC, AC-3/E-AC-3, Opus, Vorbis, and MPEG-H. See [Audio Codecs](#5.3).
- **Image and Specialized Codecs** — Image codecs and specialized formats such as MJPEG, JPEG 2000, PNG, ProRes, and APV. See [Image and Specialized Codecs](#5.4).
- **Dolby Vision and HDR Metadata** — Dolby Vision RPU handling, HDR metadata management, and BSF integration. See [Dolby Vision and HDR Metadata](#5.5).

Sources: [libavcodec/avcodec.h:59-88]()

---

## Library Identity and Versioning

The codec system resides in `libavcodec`. The library major version is defined in [libavcodec/version_major.h:18-29]() as:

| Symbol | Value |
|--------|-------|
| `LIBAVCODEC_VERSION_MAJOR` | `63` |

This major version guard controls API/ABI deprecations and ensures client compatibility.

Sources: [libavcodec/version_major.h:18-29]()

---

## Architectural Overview

FFmpeg’s codec architecture decouples codec description and discovery from the runtime instance state (`AVCodecContext`). Codecs are identified by `AVCodecID` enums, described via `AVCodecDescriptor` tables, and instantiated through `avcodec_open2()` in [libavcodec/avcodec.c:145-199]().

### Codec System Layered Diagram

```mermaid
graph TD
  AVCodecID["AVCodecID (libavcodec/codec_id.h)"]
  AVCodecDescriptor["AVCodecDescriptor (libavcodec/codec_desc.c)"]
  FFCodec["FFCodec (libavcodec/codec_internal.h)"]
  AVCodec["AVCodec (libavcodec/codec.h)"]
  AVCodecContext["AVCodecContext (libavcodec/avcodec.h)"]
  allcodecs["allcodecs.c (libavcodec/allcodecs.c)"]

  AVCodecID --> AVCodecDescriptor
  AVCodecID --> FFCodec
  FFCodec --> AVCodec
  AVCodec --> AVCodecContext
  allcodecs --> FFCodec
```

Sources: [libavcodec/avcodec.c:145-199](), [libavcodec/codec_internal.h:129-196](), [libavcodec/allcodecs.c]()

---

## 5.1 Codec Infrastructure

Codec infrastructure handles registration, runtime discovery, iteration via `av_codec_iterate()`, and the unified asynchronous send/receive encoding and decoding API (`avcodec_send_packet`, `avcodec_receive_frame`, etc.). It also integrates bitstream filters (BSF) and the coded bitstream (CBS) framework to manipulate packets prior to or during decoding/encoding.

For details, see [Codec Infrastructure](#5.1).

Sources: [libavcodec/avcodec.h:90-172](), [libavcodec/avcodec.c:144-201]()

---

## 5.2 Video Codecs

The video codec subsystem encompasses native and hardware-accelerated decoders and encoders. This includes legacy MPEG infrastructure (`MpegEncContext`), lossless codecs (`FFV1`), modern standards (`HEVC`, `VVC`), enhancement layers (`LCEVC`), and extensive SIMD optimizations across x86, AArch64, and RISC-V architectures.

For details, see [Video Codecs](#5.2).

Sources: [libavcodec/codec_internal.h:130-190]()

---

## 5.3 Audio Codecs

Audio codecs manage psychoacoustic models, transform domains, sample format conversions, and channel layouts. Key implementations include AAC (LC/HE/USAC), AC-3/E-AC-3, native Opus (SILK/CELT), Vorbis, and MPEG-H 3D audio.

For details, see [Audio Codecs](#5.3).

Sources: [libavcodec/avcodec.h:30-40]()

---

## 5.4 Image and Specialized Codecs

Image and specialized formats cover still images and intra-frame codecs such as MJPEG, JPEG-LS, JPEG 2000, PNG, TIFF, EXR, JPEG XL, ProRes/ProRes RAW, HQ/HQX, APV, and SANM. These codecs focus on high-fidelity intra-frame compression and color space fidelity.

For details, see [Image and Specialized Codecs](#5.4).

Sources: [libavcodec/parsers.c:24-92]()

---

## 5.5 Dolby Vision and HDR Metadata

The metadata subsystem manages dynamic range metadata, mastering display color volumes, content light levels, and Dolby Vision RPU (Reference Processing Unit) parsing and generation. It integrates closely with both packet-level and frame-level side data maps (such as `ff_sd_global_map` in [libavcodec/avcodec.c:57-71]()).

For details, see [Dolby Vision and HDR Metadata](#5.5).

Sources: [libavcodec/avcodec.c:57-71](), [libavcodec/packet.h:41-150]()

---

