<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 3 Format Parsers · fetched 2026-11-16 -->

# Format Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/FORMATS.md](doc/FORMATS.md)
- [src/Makefile](src/Makefile)
- [src/coding/coding.h](src/coding/coding.h)
- [src/coding/coding_utils.c](src/coding/coding_utils.c)
- [src/coding/ffmpeg_decoder.c](src/coding/ffmpeg_decoder.c)
- [src/coding/ffmpeg_decoder_utils.c](src/coding/ffmpeg_decoder_utils.c)
- [src/coding/ima_decoder.c](src/coding/ima_decoder.c)
- [src/formats.c](src/formats.c)
- [src/libvgmstream.vcxproj](src/libvgmstream.vcxproj)
- [src/libvgmstream.vcxproj.filters](src/libvgmstream.vcxproj.filters)
- [src/meta/bik.c](src/meta/bik.c)
- [src/meta/ffmpeg.c](src/meta/ffmpeg.c)
- [src/meta/meta.h](src/meta/meta.h)
- [src/meta/ngc_dsp_std.c](src/meta/ngc_dsp_std.c)
- [src/meta/riff.c](src/meta/riff.c)
- [src/meta/wwise.c](src/meta/wwise.c)
- [src/meta/xma.c](src/meta/xma.c)
- [src/meta/xwb.c](src/meta/xwb.c)
- [src/meta/xwb_xsb.h](src/meta/xwb_xsb.h)
- [src/vgmstream.c](src/vgmstream.c)
- [src/vgmstream.h](src/vgmstream.h)
- [src/vgmstream_init.c](src/vgmstream_init.c)
- [src/vgmstream_types.h](src/vgmstream_types.h)
- [winamp/in_vgmstream.c](winamp/in_vgmstream.c)

</details>



Format parsers are the first-layer components in vgmstream responsible for identifying audio file formats, validating magic bytes or extensions, and extracting metadata into the universal `VGMSTREAM` structure [src/vgmstream.h:163-202](). With over 500 format parsers implemented under `src/meta/`, this ecosystem allows vgmstream to ingest everything from raw platform-specific ADPCM streams to complex multi-stream middleware containers.

For background on core structures, see [VGMSTREAM Structure](#2.2). For system-level initialization details, see [Initialization and Format Detection](#2.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SF[""OpenFile""] --> DETECT[""FormatDetection""]
        DETECT --> MIDDLEWARE[""GameMiddlewareContainers""]
        DETECT --> PLATFORM[""PlatformSpecificAudio""]
    end

    subgraph "CodeEntitySpace"
        SF_CODE["STREAMFILE* sf<br/>[src/streamfile.h:1-50]()"] --> DETECT_CODE["detect_vgmstream_format<br/>[src/vgmstream.c:40-42]()"]
        DETECT_CODE --> ARRAY["init_vgmstream_functions[]<br/>[src/vgmstream_init.c:6-544]()"]
        ARRAY --> RIFF["init_vgmstream_riff<br/>[src/meta/riff.c:1-50]()"]
        ARRAY --> DSP["init_vgmstream_ngc_dsp_std<br/>[src/meta/ngc_dsp_std.c:1-50]()"]
        ARRAY --> WWISE["init_vgmstream_wwise<br/>[src/meta/wwise.c:1-50]()"]
    end

    SF -.-> SF_CODE
    DETECT -.-> DETECT_CODE
    MIDDLEWARE -.-> WWISE
    PLATFORM -.-> DSP
```

Sources: [src/vgmstream.c:40-42](), [src/streamfile.h:1-50](), [src/vgmstream_init.c:6-544](), [src/meta/meta.h:1-200]()

---

## 3.1. Format Detection Mechanism

The detection mechanism relies on sequential trial-and-error execution across registered parsers. When `init_vgmstream_from_STREAMFILE()` is invoked [src/vgmstream.c:40-42](), the engine iterates through `init_vgmstream_functions[]` to test headers, magic bytes, and file extensions.

For a comprehensive deep dive into magic bytes, extension checks, and parser array ordering, see [Format Detection Mechanism](#3.1).

Sources: [src/vgmstream.c:40-42](), [src/vgmstream_init.c:6-544]()

---

## 3.2. RIFF and Container Formats

Standard containers encapsulate raw or compressed audio alongside chunk-based metadata. Parsers in this category handle `init_vgmstream_riff()` [src/meta/riff.c:1-50](), FMOD FSB banks, Square Enix SCD containers, and Microsoft/Sony container variants.

For details on parsing chunks, loop markers, and container layouts, see [RIFF and Container Formats](#3.2).

Sources: [src/meta/riff.c:1-100](), [src/meta/meta.h:1-200]()

---

## 3.3. EA Audio Formats

Electronic Arts formats utilize block-based streaming architectures (`SCHl`, `EAAC`, `CRDF`) with custom ADPCM (`EA-XA`, `EA-XAS`) or Layer-3 codecs spanning multiple console generations.

For details on block layouts, headers, and version evolution across EA titles, see [EA Audio Formats](#3.3).

Sources: [src/meta/meta.h:184-186](), [src/layout/blocked_ea_schl.c:1-100]()

---

## 3.4. Ubisoft Audio Formats

Ubisoft titles often employ SB/BAO container families built on the DARE engine, featuring complex subsong hierarchies, layered sequence systems, and specialized IMA variants.

For details on DARE engine evolution and sequence handling, see [Ubisoft Audio Formats](#3.4).

Sources: [src/formats.c:108-112](), [src/coding/coding.h:47-48]()

---

## 3.5. CRI Middleware (HCA/ADX)

CRI Middleware formats like `ADX` and `HCA` make heavy use of container archives (`AWB`/`ACB`), UTF metadata tables, and ciphered key structures.

For details on encryption systems, key databases, and subkey derivation routines, see [CRI Middleware (HCA/ADX)](#3.5).

Sources: [src/meta/adx.c:1-50](), [src/meta/hca.c:1-50](), [src/meta/hca_keys.h:1-700]()

---

## 3.6. Wwise Audio Formats

Audiokinetic Wwise formats (`.wem`, `.bnk`) feature custom Vorbis packet modifications, unique setup packet evolutions, and external seek tables.

For details on custom Vorbis packet reconstruction and `.wem` structures, see [Wwise Audio Formats](#3.6).

Sources: [src/meta/wwise.c:1-100](), [src/coding/vorbis_custom_decoder.h:1-50]()

---

## 3.7. Microsoft/Xbox Formats

Microsoft-centric ecosystems rely on XACT Wave Banks (`.xwb`), companion script files (`.xsb`), and hardware-tied codecs like `XMA`, `XMA2`, and `XWMA`.

For details on sample calculation complexities and companion metadata parsing, see [Microsoft/Xbox Formats](#3.7).

Sources: [src/meta/xwb.c:1-100](), [src/meta/xma.c:1-50]()

---

## 3.8. Sony/PlayStation Formats

Sony-platform parsers process headerless or header-backed formats like `VAG`, `HEVAG`, `MSF`, `SGXD`, and `ATRAC9` audio streams, alongside VAB/SPU utilities.

For details on PS-ADPCM and ATRAC9 integration, see [Sony/PlayStation Formats](#3.8).

Sources: [src/meta/ps_headerless.c:1-100](), [src/vgmstream.h:16-18]()

---

## 3.9. Nintendo Formats

Nintendo formats encompass `BRSTM`, `BFSTM`, `BCSTM`, `BFWAV`, and `RWSD` files, centering around the Nintendo DSP standard and platform-specific codecs for GameCube, Wii, 3DS, and Switch.

For details on DSP coefficient reading and container specifics, see [Nintendo Formats](#3.9).

Sources: [src/meta/ngc_dsp_std.c:1-50](), [src/meta/meta.h:20-80]()

---

## 3.10. Other Format Families

A wide variety of remaining publisher and platform formats are parsed here, including Square Enix SEAD, Koei Tecmo KTSR/KWB, Rockstar AWC/AWD, MUSX, RSD, and PSB.

For details on these miscellaneous format parsers, see [Other Format Families](#3.10).

Sources: [src/formats.c:24-100](), [src/meta/meta.h:80-120]()

---

## Common Parsing Challenges

Regardless of the target publisher or middleware, format parsers encounter recurring structural hurdles that require specialized handling within `src/meta/`.

```mermaid
graph TD
    subgraph "ChallengeDomain"
        SUB[""SubsongMultiStreams""] --> RESOLVE[""ResolveTargetSubsong""]
        LOOP[""LoopPointDiscovery""] --> CHUNKS[""ScanChunksOrHeaders""]
        ENCRYPT[""EncryptionAndKeys""] --> DB[""TestKeyDatabase""]
    end

    subgraph "ParserImplementationSpace"
        SUB_CODE["num_streams / stream_index<br/>[src/vgmstream.h:188-189]()"]
        LOOP_CODE["loop_start_sample / loop_end_sample<br/>[src/vgmstream.h:174-175]()"]
        ENCRYPT_CODE["init_vgmstream_hca_subkey<br/>[src/meta/hca.h:1-20]()"]
    end

    RESOLVE -.-> SUB_CODE
    CHUNKS -.-> LOOP_CODE
    DB -.-> ENCRYPT_CODE
```

Sources: [src/vgmstream.h:174-189](), [src/meta/meta.h:15-20]()

---

