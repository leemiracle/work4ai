<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Bitstream Filters and Coded Bitstream Framework · fetched 2026-12-09 -->

# Bitstream Filters and Coded Bitstream Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/apv.h](libavcodec/apv.h)
- [libavcodec/bsf/extract_extradata.c](libavcodec/bsf/extract_extradata.c)
- [libavcodec/cbs.c](libavcodec/cbs.c)
- [libavcodec/cbs_apv.c](libavcodec/cbs_apv.c)
- [libavcodec/cbs_apv.h](libavcodec/cbs_apv.h)
- [libavcodec/cbs_apv_syntax_template.c](libavcodec/cbs_apv_syntax_template.c)
- [libavcodec/cbs_av1.c](libavcodec/cbs_av1.c)
- [libavcodec/cbs_av1.h](libavcodec/cbs_av1.h)
- [libavcodec/cbs_av1_syntax_template.c](libavcodec/cbs_av1_syntax_template.c)
- [libavcodec/cbs_h264.c](libavcodec/cbs_h264.c)
- [libavcodec/cbs_h2645.c](libavcodec/cbs_h2645.c)
- [libavcodec/cbs_h2645.h](libavcodec/cbs_h2645.h)
- [libavcodec/cbs_h265.c](libavcodec/cbs_h265.c)
- [libavcodec/cbs_h265.h](libavcodec/cbs_h265.h)
- [libavcodec/cbs_h265_syntax_template.c](libavcodec/cbs_h265_syntax_template.c)
- [libavcodec/cbs_h266.c](libavcodec/cbs_h266.c)
- [libavcodec/cbs_h266.h](libavcodec/cbs_h266.h)
- [libavcodec/cbs_h266_syntax_template.c](libavcodec/cbs_h266_syntax_template.c)
- [libavcodec/cbs_internal.h](libavcodec/cbs_internal.h)
- [libavcodec/cbs_jpeg.c](libavcodec/cbs_jpeg.c)
- [libavcodec/cbs_mpeg2.c](libavcodec/cbs_mpeg2.c)
- [libavcodec/cbs_sei.c](libavcodec/cbs_sei.c)
- [libavcodec/cbs_sei.h](libavcodec/cbs_sei.h)
- [libavcodec/cbs_sei_syntax_template.c](libavcodec/cbs_sei_syntax_template.c)
- [libavcodec/cbs_vp8.c](libavcodec/cbs_vp8.c)
- [libavcodec/cbs_vp9.c](libavcodec/cbs_vp9.c)
- [libavcodec/h2645_parse.c](libavcodec/h2645_parse.c)
- [libavcodec/h2645_parse.h](libavcodec/h2645_parse.h)
- [libavcodec/lcevc.h](libavcodec/lcevc.h)
- [libavcodec/lcevc_parse.h](libavcodec/lcevc_parse.h)
- [libavcodec/lcevc_parser.c](libavcodec/lcevc_parser.c)
- [libavcodec/lcevctab.c](libavcodec/lcevctab.c)
- [libavcodec/lcevctab.h](libavcodec/lcevctab.h)
- [libavcodec/vaapi_vvc.c](libavcodec/vaapi_vvc.c)
- [libavcodec/vvc/ps.c](libavcodec/vvc/ps.c)
- [libavcodec/vvc/ps.h](libavcodec/vvc/ps.h)
- [libavformat/cbs.h](libavformat/cbs.h)
- [tests/ref/fate/copy-trac2211-avi](tests/ref/fate/copy-trac2211-avi)
- [tests/ref/fate/h264_mp4toannexb_ticket2991](tests/ref/fate/h264_mp4toannexb_ticket2991)
- [tests/ref/fate/h264_mp4toannexb_ticket5927](tests/ref/fate/h264_mp4toannexb_ticket5927)
- [tests/ref/fate/h264_mp4toannexb_ticket5927_2](tests/ref/fate/h264_mp4toannexb_ticket5927_2)
- [tests/ref/fate/hxvs-demux](tests/ref/fate/hxvs-demux)
- [tests/ref/fate/segment-mp4-to-ts](tests/ref/fate/segment-mp4-to-ts)

</details>



## Purpose and Scope

This section documents FFmpeg's Bitstream Filter (BSF) API and the related Coded Bitstream (CBS) Framework, implemented primarily within the `libavcodec/bsf/` and `libavcodec/` directories. The BSF API enables in-place or pipeline manipulation of encoded compressed bitstreams without full decoding or re-encoding, such as for metadata extraction, timestamp corrections, or stream transformations. The CBS framework provides fine-grained parsing, generation, and validation tools for codec-specific bitstream syntaxes by using declarative syntax templates.

This page details:
- The CBS core context and utilities in `libavcodec/cbs.c` [libavcodec/cbs.c:1-135]()
- Syntax template-driven implementations for several codecs: `cbs_h2645` (H.264/H.265), `cbs_h266` (VVC), `cbs_av1`, `cbs_apv` (APV), and `cbs_lcevc` [libavcodec/cbs_h2645.c:1-88](), [libavcodec/cbs_h266_syntax_template.c:1-170](), [libavcodec/cbs_av1.c:31-155](), [libavcodec/cbs_apv.c:19-52](), [libavcodec/lcevc_parser.c:36-167]()
- Bitstream filters like `extract_extradata` (for extradata extraction), `dts2pts` (timestamp reorder), and internal parsing helpers like `h2645_parse` [libavcodec/bsf/extract_extradata.c:40-207]()
- The data flow architecture and key API functions exposed

---

## 1. Coded Bitstream (CBS) Framework

### Overview

The CBS framework provides a generic mechanism to parse, generate, and manipulate coded bitstreams via codec-specific syntax templates. It supports:
- Decomposing coded bitstreams into units at various levels (Access Units, NAL units, OBUs, etc.) [libavcodec/cbs.c:171-213]()
- Reading and writing of bitstream units with range-checked fields [libavcodec/cbs_h2645.c:41-143]()
- Validation of bitstream syntax with error reporting [libavcodec/cbs_h2645.c:79-87]()
- Integration with codec-specific handlers and BSFs [libavcodec/cbs.c:33-64]()

### Core Components

- **`CodedBitstreamContext`**: Holds codec-specific data and operations for bitstream parsing and writing. It includes pointers to codec syntax handlers (`CodedBitstreamType`), logging context, private codec data, and option parameters [libavcodec/cbs.c:66-110]().
- **`CodedBitstreamFragment`**: Represents a group of bitstream units, akin to an Access Unit or a packet's content [libavcodec/cbs.c:148-160]().
- **`CodedBitstreamUnit`**: Represents a single elementary unit, such as a NAL unit, OBU, or similar, containing raw data and parsed content references [libavcodec/cbs.c:137-146]().

### Key Functions and Data Flow

- Initialization:
  - `ff_cbs_init()` allocates and sets up a `CodedBitstreamContext` for the specified codec by selecting the appropriate `CodedBitstreamType` handler from a registration table based on `AVCodecID` [libavcodec/cbs.c:66-110]().
- Cleanup:
  - `ff_cbs_flush()` and `ff_cbs_close()` clean up buffered states and free the context and its private data [libavcodec/cbs.c:112-135]().
- Data Input and Parsing:
  - `cbs_fill_fragment_data()` and `cbs_read_fragment_content()` ingest raw packet buffers and parse contained units via codec-specific `read_unit` callbacks [libavcodec/cbs.c:171-233]().

### Codec Registration Table

The CBS framework uses a static table (`cbs_type_table`) to map codec IDs to codec-specific handlers:

| Codec Family | Codec IDs |
|--------------|-----------|
| APV | `AV_CODEC_ID_APV` |
| AV1 | `AV_CODEC_ID_AV1` |
| H.264/H.265 | `AV_CODEC_ID_H264`, `AV_CODEC_ID_HEVC` |
| H.266/VVC | `AV_CODEC_ID_VVC` |
| LCEVC | `AV_CODEC_ID_LCEVC` |
| JPEG | `AV_CODEC_ID_MJPEG` |
| MPEG2 | `AV_CODEC_ID_MPEG2VIDEO` |
| VP8, VP9 | `AV_CODEC_ID_VP8`, `AV_CODEC_ID_VP9` |

Sources: [libavcodec/cbs.c:33-110]()

---

## 2. Codec Syntax Templates Details

### 2.1 H.264/H.265 (`cbs_h2645`)

- Implements parsing and generation of H.264/H.265 NAL units and bitstream elements [libavcodec/cbs_h2645.c:33-203]().
- Uses Golomb-coded UE/SE parsing helpers: `ff_cbs_read_ue_golomb()` and `ff_cbs_read_se_golomb()` with range checks and error logging [libavcodec/cbs_h2645.c:41-143]().
- Detects the presence of payload extensions after NAL units using `ff_cbs_h2645_payload_extension_present()` [libavcodec/cbs_h2645.c:33-39]().

Sources: [libavcodec/cbs_h2645.c:33-88]()

---

### 2.2 VVC/H.266 (`cbs_h266`)

- Provides syntax parsing for H.266/VVC bitstream elements [libavcodec/cbs_h266_syntax_template.c:1-170]().
- Syntax templates define complex structures such as general constraints info (`H266GeneralConstraintsInfo`) and NAL unit headers (`H266RawNALUnitHeader`) [libavcodec/cbs_h266_syntax_template.c:30-168](), [libavcodec/cbs_h266.h:29-131]().
- Uses macros with embedded range limits, inferred values, and flag handling [libavcodec/cbs_h266_syntax_template.c:60-168]().

Sources: [libavcodec/cbs_h266_syntax_template.c:1-170](), [libavcodec/vvc/ps.c:36-90]()

---

### 2.3 AV1 (`cbs_av1`)

- Parses AV1 OBUs (Open Bitstream Units) using `cbs_av1.c` and syntax templates (`cbs_av1_syntax_template.c`) [libavcodec/cbs_av1.c:31-155](), [libavcodec/cbs_av1_syntax_template.c:1-216]().
- Implements custom bitstream readers/writers for `uvlc`, `leb128`, and non-symmetric (`ns`) values [libavcodec/cbs_av1.c:31-224]().

Sources: [libavcodec/cbs_av1.c:31-155](), [libavcodec/cbs_av1_syntax_template.c:1-216]()

---

### 2.4 APV Syntax (`cbs_apv`)

- Customized bitstream syntax parsing for APV codec, a specialized processing format [libavcodec/cbs_apv.c:19-52](), [libavcodec/cbs_apv_syntax_template.c:19-215]().
- Defines frame headers, tile headers, quantization matrices, and PBU (Processing Block Unit) headers [libavcodec/cbs_apv_syntax_template.c:19-142]().
- Implements component counting via `cbs_apv_get_num_comp()` and tile dimension derivations [libavcodec/cbs_apv.c:25-52]().

Sources: [libavcodec/cbs_apv.c:19-52](), [libavcodec/cbs_apv_syntax_template.c:19-215]()

---

### 2.5 LCEVC

- Parser implementations and bitstream routines for LCEVC extension units are located in `libavcodec/lcevc_parser.c` and `libavcodec/lcevctab.c` [libavcodec/lcevc_parser.c:36-203](), [libavcodec/lcevctab.c:22-49]().
- Maps base layer depth types to standard pixel formats (`ff_lcevc_depth_type`) and handles resolution configurations [libavcodec/lcevctab.c:40-49]().

Sources: [libavcodec/lcevc_parser.c:36-203](), [libavcodec/lcevctab.c:22-49]()

---

## 3. Bitstream Filter (BSF) Implementations

### 3.1 Extract Extradata Filter

- Located in `libavcodec/bsf/extract_extradata.c` [libavcodec/bsf/extract_extradata.c:40-207]().
- Extracts parameter sets (SPS, PPS, VPS) or global OBUs from packet streams into `extradata` buffers [libavcodec/bsf/extract_extradata.c:96-207]().
- Utilizes splitter helpers such as `ff_av1_packet_split()` and `ff_h2645_packet_split()` [libavcodec/bsf/extract_extradata.c:105-198]().

Sources: [libavcodec/bsf/extract_extradata.c:40-207]()

---

### 3.2 DTS2PTS Bitstream Filter

- Reorders DTS (Decoding Time Stamps) to derive and assign PTS (Presentation Time Stamps) using Picture Order Count (POC) extraction via CBS and parser facilities [libavcodec/bsf/dts2pts.c:20-231]().

Sources: [libavcodec/bsf/dts2pts.c:20-231]()

---

## 4. Architecture and Data Flow

Title: "CBS and BSF Code Entity Execution Flow"
```mermaid
flowchart TD
  Demuxer["AVFormatContext"] --> |"AVPacket data"| BSF["AVBSFContext / extract_extradata"]
  BSF --> |"ff_av1_packet_split / ff_h2645_packet_split"| H2645Parse["h2645_parse.c / av1_parse.c"]
  BSF --> CBS["CodedBitstreamContext (cbs.c)"]
  CBS --> SyntaxTemplates["cbs_h2645.c / cbs_av1.c / cbs_apv.c"]
  SyntaxTemplates --> Decoder["AVCodecContext (libavcodec)"]

  style Demuxer stroke:#000,stroke-width:2px
  style BSF stroke:#000,stroke-width:2px
  style H2645Parse stroke:#000,stroke-width:2px
  style CBS stroke:#000,stroke-width:2px
  style SyntaxTemplates stroke:#000,stroke-width:2px
  style Decoder stroke:#000,stroke-width:2px
```

Sources: [libavcodec/cbs.c:33-110](), [libavcodec/bsf/extract_extradata.c:96-207]()

---

## 5. Summary Table of Key Files

| File | Role |
|------|------|
| `libavcodec/cbs.c` | Core CBS context, unit and fragment parsing framework [libavcodec/cbs.c:1-135]() |
| `libavcodec/cbs_h2645.c` | H.264/H.265 bitstream syntax parsing and Golomb routines [libavcodec/cbs_h2645.c:33-143]() |
| `libavcodec/cbs_h266_syntax_template.c` | VVC/H.266 syntax templates [libavcodec/cbs_h266_syntax_template.c:1-170]() |
| `libavcodec/cbs_apv.c` | APV codec bitstream context and parsing [libavcodec/cbs_apv.c:19-52]() |
| `libavcodec/bsf/extract_extradata.c` | BSF extracting extradata from raw packets [libavcodec/bsf/extract_extradata.c:40-207]() |

Sources: [libavcodec/cbs.c:1-135](), [libavcodec/cbs_h2645.c:33-143](), [libavcodec/bsf/extract_extradata.c:40-207]()

---

