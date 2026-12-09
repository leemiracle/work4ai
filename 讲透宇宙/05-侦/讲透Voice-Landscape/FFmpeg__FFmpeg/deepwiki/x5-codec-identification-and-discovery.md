<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Codec Identification and Discovery · fetched 2026-12-09 -->

# Codec Identification and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [configure](configure)
- [doc/codecs.texi](doc/codecs.texi)
- [doc/filters.texi](doc/filters.texi)
- [doc/formats.texi](doc/formats.texi)
- [doc/general_contents.texi](doc/general_contents.texi)
- [libavcodec/Makefile](libavcodec/Makefile)
- [libavcodec/adpcm.c](libavcodec/adpcm.c)
- [libavcodec/allcodecs.c](libavcodec/allcodecs.c)
- [libavcodec/avcodec.c](libavcodec/avcodec.c)
- [libavcodec/avcodec.h](libavcodec/avcodec.h)
- [libavcodec/codec_desc.c](libavcodec/codec_desc.c)
- [libavcodec/codec_id.h](libavcodec/codec_id.h)
- [libavcodec/codec_internal.h](libavcodec/codec_internal.h)
- [libavcodec/internal.h](libavcodec/internal.h)
- [libavcodec/options_table.h](libavcodec/options_table.h)
- [libavcodec/packet.c](libavcodec/packet.c)
- [libavcodec/packet.h](libavcodec/packet.h)
- [libavcodec/parser.c](libavcodec/parser.c)
- [libavcodec/parser_internal.h](libavcodec/parser_internal.h)
- [libavcodec/parsers.c](libavcodec/parsers.c)
- [libavcodec/rw2_parser.c](libavcodec/rw2_parser.c)
- [libavcodec/tests/avcodec.c](libavcodec/tests/avcodec.c)
- [libavcodec/utils.c](libavcodec/utils.c)
- [libavcodec/version.h](libavcodec/version.h)
- [libavcodec/version_major.h](libavcodec/version_major.h)
- [libavfilter/Makefile](libavfilter/Makefile)
- [libavfilter/af_whisper.c](libavfilter/af_whisper.c)
- [libavfilter/allfilters.c](libavfilter/allfilters.c)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)
- [libavformat/avformat_internal.h](libavformat/avformat_internal.h)
- [libavformat/options_table.h](libavformat/options_table.h)

</details>



This page documents FFmpeg's codec identification system and runtime codec discovery mechanisms. It covers how codecs are uniquely identified through `AVCodecID`, how codec metadata is stored in `AVCodecDescriptor`, and how applications discover available codecs at runtime.

For information about the actual codec encoding/decoding APIs, see [5.1.2](). For specific codec implementations, see [5.2]() for video codecs.

---

## Overview

FFmpeg's codec system separates codec **identification** from codec **implementation**. Each codec has a unique identifier (`AVCodecID`) that remains stable across versions, while the actual encoder/decoder implementations (`AVCodec`/`FFCodec`) can vary based on build configuration and available libraries.

Codecs are described with metadata via `AVCodecDescriptor` structures, which provide human-readable names, properties, profiles, and MIME types independently of whether the codec is actually compiled or enabled.

At runtime, codec implementations are discovered through registration mechanisms that produce linked lists or tables of available codecs (decoders, encoders). The API functions `avcodec_find_decoder()` and `avcodec_find_encoder()` provide lookup by `AVCodecID`.

Sources: [libavcodec/codec_id.h:21-247](), [libavcodec/codec_desc.c:34-138](), [libavcodec/allcodecs.c:1-175]()

---

## Codec Identification with AVCodecID

### The AVCodecID Enumeration

The `AVCodecID` enum, defined in `libavcodec/codec_id.h`, uniquely identifies the syntax and semantics of video, audio, subtitle, and data codecs within FFmpeg. This ID abstracts away the internal codec implementation and is used across packetization, demuxing, codec context setup, and capability negotiation.

The main design principles guiding `AVCodecID` usage are:

- **ABI Stability:** Codec ID values never change or get reordered to preserve binary compatibility. New IDs are appended to maintain order.
- **Semantic Meaning:** Two decoders (or encoders) with the same ID are guaranteed to decode (encode) compatible bitstreams.
- **Media Type Grouping:** Video, audio, subtitle, and data codecs are grouped distinctly.
- **Alias Support:** Some codec IDs have aliases for clarity, such as `AV_CODEC_ID_H265` for HEVC.

### Entity Mapping Diagram

```mermaid
graph TB
    subgraph Codec_ID_System ["libavcodec/codec_id.h"]
        CodecID["enum AVCodecID"]
        
        VideoIDs["Video Codec IDs\nAV_CODEC_ID_MPEG1VIDEO [37]\nAV_CODEC_ID_H264 [77]\nAV_CODEC_ID_HEVC [223]\nAV_CODEC_ID_VVC [247]"]
        AudioIDs["Audio Codec IDs\nAV_CODEC_ID_PCM_S16LE\nAV_CODEC_ID_MP3\nAV_CODEC_ID_AAC"]
        SubtitleIDs["Subtitle Codec IDs\nAV_CODEC_ID_SUBRIP\nAV_CODEC_ID_ASS"]
        
        CodecID --> VideoIDs
        CodecID --> AudioIDs
        CodecID --> SubtitleIDs
    end
    
    subgraph Usage_Sites ["API Integration"]
        AVPacket["AVPacket\nlibavcodec/packet.h"]
        AVCodecPar["AVCodecParameters\nlibavcodec/codec_par.h"]
        AVCodecContext["AVCodecContext\nlibavcodec/avcodec.h"]
    end
    
    VideoIDs -.identifies.-> AVPacket
    AudioIDs -.identifies.-> AVCodecPar
    VideoIDs -.identifies.-> AVCodecContext
```

Sources: [libavcodec/codec_id.h:21-247](), [libavcodec/packet.h:1-25](), [libavcodec/avcodec.h:1-50]()

---

## Codec Descriptors

### AVCodecDescriptor Structure

The `AVCodecDescriptor` is a data structure that provides static, compile-time metadata about codecs, including human-readable names, codec properties flags, supported profiles, and MIME types. This metadata is independent of whether the codec implementation is enabled or compiled in the current build.

It is defined and populated in `libavcodec/codec_desc.c` as a static array named `codec_descriptors[]`. Each entry links an `AVCodecID` to descriptive data.

Key fields of `AVCodecDescriptor` include:

- `id`: The `AVCodecID` the descriptor corresponds to.
- `type`: The media type (video, audio, subtitle) as `AVMediaType`.
- `name`: Short string name identifier.
- `long_name`: Full descriptive string of the codec.
- `props`: Bitfield flags indicating codec behavior.
- `profiles`: Pointer to an array of `AVProfile` structures describing codec profiles.
- `mime_types`: Array of MIME type strings associated.

### Descriptor Examples and Properties

| Property | Meaning | Examples from `codec_desc.c` |
|----------|---------|------------------------------|
| `AV_CODEC_PROP_INTRA_ONLY` | Codec only produces intra frames (no inter prediction) | MJPEG [libavcodec/codec_desc.c:90](), Raw Video [libavcodec/codec_desc.c:136]() |
| `AV_CODEC_PROP_LOSSY` | Compression loses some information | MPEG-1 Video [libavcodec/codec_desc.c:41](), H.261 Video [libavcodec/codec_desc.c:62]() |
| `AV_CODEC_PROP_LOSSLESS` | Compression is lossless | Lossless JPEG [libavcodec/codec_desc.c:106](), Raw Video [libavcodec/codec_desc.c:136]() |
| `AV_CODEC_PROP_REORDER` | Frames may be reordered (B-frames present) | MPEG-2 Video [libavcodec/codec_desc.c:53](), MPEG-4 Video [libavcodec/codec_desc.c:128]() |
| `AV_CODEC_PROP_FIELDS` | Codec supports interlaced field coding | MPEG-2 Video [libavcodec/codec_desc.c:54]() |

### Descriptor Data Flow Diagram

```mermaid
graph LR
    subgraph Codec_Descriptor_System ["libavcodec/codec_desc.c"]
        DescArray["codec_descriptors[]"]
        
        DescFields["AVCodecDescriptor fields:\n• id (AVCodecID)\n• type (AVMediaType)\n• name (const char*)\n• long_name (const char*)\n• props (AV_CODEC_PROP_*)\n• profiles (AVProfile[])\n• mime_types (const char*[])"]
        
        DescArray --> DescFields
    end
    
    subgraph Descriptor_Examples ["Registered Descriptors"]
        MPEG2Desc["MPEG-2 Descriptor\nid: AV_CODEC_ID_MPEG2VIDEO\nprops: LOSSY | REORDER | FIELDS"]
        MJPEGDesc["MJPEG Descriptor\nid: AV_CODEC_ID_MJPEG\nmime: image/jpeg"]
        RAWDesc["Raw Video Descriptor\nid: AV_CODEC_ID_RAWVIDEO\nprops: INTRA_ONLY | LOSSLESS"]
    end
    
    DescFields -.describes.-> MPEG2Desc
    DescFields -.describes.-> MJPEGDesc
    DescFields -.describes.-> RAWDesc
```

Sources: [libavcodec/codec_desc.c:34-138]()

---

## Runtime Codec Discovery

### Codec Implementation Registration

At compile time, codecs are conditionally compiled and registered based on configuration options enabled via the configure script (`--enable-encoder=`, `--enable-decoder=`, etc.). Each codec implementation corresponds to an `FFCodec` structure internally, which derives to a public `AVCodec`.

The central source file for codec registration is `libavcodec/allcodecs.c`. Here, all codec implementations are declared as external symbols and listed in a global array of codec pointers (`codec_list[]`). This array is then exposed to the runtime API.

### Discovery APIs

To find codecs at runtime, FFmpeg provides functions such as:

- `avcodec_find_decoder(enum AVCodecID id)`: Returns pointer to `AVCodec` matching a decoder for the given ID.
- `avcodec_find_encoder(enum AVCodecID id)`: Returns pointer to `AVCodec` for the encoder.
- `av_codec_is_decoder(const AVCodec *)` and `av_codec_is_encoder(const AVCodec *)`: Query functions to check the codec directionality.

### Runtime Discovery Data Flow

```mermaid
graph TB
    subgraph Build_Time_Configuration ["configure"]
        EnableDec["--enable-decoder=hevc"]
        EnableEnc["--enable-encoder=libx264"]
        
        ConfigH["config.h\nCONFIG_HEVC_DECODER 1"]
    end
    
    subgraph Codec_Registration ["libavcodec/allcodecs.c"]
        Externs["extern const FFCodec ff_hevc_decoder"]
        CodecList["codec_list[] array"]
        
        ConfigH -.controls.-> Externs
        Externs --> CodecList
    end
    
    subgraph Discovery_APIs ["libavcodec/utils.c"]
        FindDec["avcodec_find_decoder(AV_CODEC_ID_HEVC)"]
        FindEnc["avcodec_find_encoder(AV_CODEC_ID_H264)"]
        IsEnc["av_codec_is_encoder()"]
        IsDec["av_codec_is_decoder()"]
    end
    
    CodecList --> FindDec
    CodecList --> FindEnc
    IsEnc -.queries.-> CodecList
    IsDec -.queries.-> CodecList
```

Sources: [libavcodec/allcodecs.c:1-175](), [libavcodec/Makefile:80-115](), [configure:67-68](), [libavcodec/utils.c:70-100]()

---

## Build-Time Codec Selection and Hardware Acceleration

### Configuration System

FFmpeg's `configure` script allows users to fine-tune which codecs are compiled and included. Some important flags controlling codec selection include:

- `--disable-encoders`, `--disable-decoders`: Disable all encoders or decoders.
- `--enable-encoder=NAME`, `--disable-decoder=NAME`: Enable or disable specific codecs.
- `--list-decoders`, `--list-encoders`: List all supported codecs and the options to enable/disable them.

### Hardware Acceleration Discovery

Certain codecs leverage hardware acceleration backends, which are similarly discovered and registered dynamically based on platform support and hardware availability. Examples include:

- **Vulkan**: Hardware accelerated decoding/encoding of H.264, HEVC, AV1, VP9, plus Vulkan compute codec accelerations.
- **D3D12**: Microsoft Direct3D 12-based hardware encoding support for H.264, HEVC, and AV1.
- **VAAPI**: Support for VVC decoding and other video codec acceleration.
- **QSV**: Intel Quick Sync Video hardware acceleration support, including parameter tuning.

Sources: [configure:67-77](), [libavcodec/Makefile:73-111]()

---

## Summary

FFmpeg's codec identification and discovery system is designed to cleanly separate codec bitstream identity (`AVCodecID`) from codec implementations (`AVCodec`/`FFCodec`), enabling flexible builds and runtime codec lookup. Static metadata descriptions (`AVCodecDescriptor`) provide essential information for applications independently of codec availability.

Build-time configuration via the `configure` script controls which codecs are included. All codec implementations are registered centrally in `libavcodec/allcodecs.c` with conditional inclusion via compile flags.

Runtime codec discovery is performed with API functions that search this registration list, enabling flexible codec usage transparently to applications.

Sources: [libavcodec/codec_id.h:21-247](), [libavcodec/codec_desc.c:34-138](), [libavcodec/allcodecs.c:1-175](), [libavcodec/utils.c:70-100]()

---

