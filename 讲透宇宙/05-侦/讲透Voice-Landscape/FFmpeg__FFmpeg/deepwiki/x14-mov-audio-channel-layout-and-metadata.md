<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page MOV Audio Channel Layout and Metadata · fetched 2026-12-09 -->

# MOV Audio Channel Layout and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavformat/isom.h](libavformat/isom.h)
- [libavformat/isom_tags.c](libavformat/isom_tags.c)
- [libavformat/mov.c](libavformat/mov.c)
- [libavformat/mov_chan.c](libavformat/mov_chan.c)
- [libavformat/mov_chan.h](libavformat/mov_chan.h)
- [libavformat/movenc.c](libavformat/movenc.c)
- [libavformat/movenc.h](libavformat/movenc.h)
- [libavformat/movenchint.c](libavformat/movenchint.c)
- [libavformat/rtp.c](libavformat/rtp.c)
- [libavformat/rtp_av1.h](libavformat/rtp_av1.h)
- [libavformat/rtpdec_av1.c](libavformat/rtpdec_av1.c)
- [libavformat/rtpdec_formats.h](libavformat/rtpdec_formats.h)
- [libavformat/rtpdec_opus.c](libavformat/rtpdec_opus.c)
- [libavformat/rtpdec_qt.c](libavformat/rtpdec_qt.c)
- [libavformat/rtpenc.c](libavformat/rtpenc.c)
- [libavformat/rtpenc.h](libavformat/rtpenc.h)
- [libavformat/rtpenc_aac.c](libavformat/rtpenc_aac.c)
- [libavformat/rtpenc_av1.c](libavformat/rtpenc_av1.c)
- [libavformat/rtpenc_latm.c](libavformat/rtpenc_latm.c)
- [libavformat/rtpenc_vc2hq.c](libavformat/rtpenc_vc2hq.c)
- [libavformat/sdp.c](libavformat/sdp.c)
- [tests/fate/mov.mak](tests/fate/mov.mak)
- [tests/ref/fate/copy-trac236](tests/ref/fate/copy-trac236)
- [tests/ref/fate/filter-meta-4560-rotate0](tests/ref/fate/filter-meta-4560-rotate0)
- [tests/ref/fate/mov-mp4-frag-chapters-seek](tests/ref/fate/mov-mp4-frag-chapters-seek)
- [tests/ref/fate/mov-mp4-pcm](tests/ref/fate/mov-mp4-pcm)
- [tests/ref/fate/mov-mp4-with-mov-in24-ver](tests/ref/fate/mov-mp4-with-mov-in24-ver)
- [tests/ref/fate/mov-t35-cdsc-track](tests/ref/fate/mov-t35-cdsc-track)
- [tests/ref/fate/mov-t35-rndr-track](tests/ref/fate/mov-t35-rndr-track)
- [tests/ref/fate/segment-adts-to-mkv](tests/ref/fate/segment-adts-to-mkv)
- [tests/ref/fate/segment-adts-to-mkv-header-000](tests/ref/fate/segment-adts-to-mkv-header-000)
- [tests/ref/fate/segment-adts-to-mkv-header-001](tests/ref/fate/segment-adts-to-mkv-header-001)
- [tests/ref/fate/segment-adts-to-mkv-header-002](tests/ref/fate/segment-adts-to-mkv-header-002)
- [tests/ref/fate/segment-adts-to-mkv-header-all](tests/ref/fate/segment-adts-to-mkv-header-all)
- [tests/ref/lavf-fate/qtrle_mace6.mov](tests/ref/lavf-fate/qtrle_mace6.mov)
- [tests/ref/lavf/ismv](tests/ref/lavf/ismv)
- [tests/ref/lavf/mov](tests/ref/lavf/mov)
- [tests/ref/lavf/mov_hybrid_frag](tests/ref/lavf/mov_hybrid_frag)
- [tests/ref/lavf/mov_rtphint](tests/ref/lavf/mov_rtphint)
- [tests/ref/lavf/mp4](tests/ref/lavf/mp4)

</details>



This page documents how FFmpeg's MOV/MP4 demuxer and muxer handle audio channel layout parsing, iTunes metadata, display matrices, edit lists, RTP hinting, and the MOV muxer implementation with a focus on audio-specific metadata in ISOBMFF containers.

## Purpose and Scope

MOV (QuickTime File Format) and its derivatives like MP4 store detailed information about audio channel layouts and metadata in a variety of atoms and tags, such as the `chan` atom for channel layout description, iTunes metadata boxes, display matrices for video orientation, and edit lists defining time mapping. Additionally, MOV supports RTP hinting tracks enabling container contents to be streamed via RTP. This page covers:

- The MOV audio channel layout tag system and its decoding to FFmpeg's internal channel layout representation.
- Parsing and mapping of iTunes and global audio metadata.
- Handling of display matrices and edit lists metadata.
- RTP hinting track initialization and management.
- MOV muxer internals relevant to audio channel layout and metadata, including RTP hinting and AV1 RTP packetization handling.

Sources: `libavformat/mov.c()`, `libavformat/movenc.c()`

---

## Channel Layout Tag System

### MOV Channel Layout Tags

MOV uses a 32-bit integer tag to describe the audio channel layout and channel count. The tag format is split as follows:

| Bits       | Description                      |
|------------|---------------------------------|
| 31..16     | Channel Layout identifier code  |
| 15..0      | Number of channels in layout    |

Special values (defined in `libavformat/mov_chan.h`) include:

- `MOV_CH_LAYOUT_UNKNOWN` (0xFFFF0000): Unknown channel layout
- `MOV_CH_LAYOUT_USE_DESCRIPTIONS` (0x00000000): Explicit channel descriptions follow
- `MOV_CH_LAYOUT_USE_BITMAP` (0x00010000): A bitmap channel layout representation follows
- `MOV_CH_LAYOUT_DISCRETEINORDER` (0x00930000): Discrete channels in order; number of channels from low 16 bits

Named layouts occupy codes between 100 and 182, covering standard speaker configurations.

Sources: `libavformat/mov_chan.h()`

### Channel Layout Tag Format Diagram

```mermaid
graph TB
    Tag["32-bit Channel Layout Tag"] --> HighBits["Bits [31:16]: Layout ID"]
    Tag --> LowBits["Bits [15:0]: Channel Count"]

    HighBits -->|Named Layouts| Named["Named Layouts (100-182)"]
    HighBits -->|Bitmap Layout| Bitmap["Bitmap Layout (1)"]
    HighBits -->|Discrete Layout| Discrete["DiscreteInOrder (147)"]
    HighBits -->|Descriptions| Desc["Channel Descriptions (0)"]

    Named --> FFmpeg["ff_mov_get_channel_layout() -> AVChannelLayout"]
    Bitmap --> FFmpeg
    Discrete --> FFmpeg
    Desc --> FFmpeg

    FFmpeg --> AVChLayout["AVChannelLayout Struct"]
    AVChLayout --> Order["Order: AV_CHANNEL_ORDER_NATIVE / CUSTOM / UNSPEC"]
    AVChLayout --> ChannelCount["Number of Channels"]
```

Sources: `libavformat/mov_chan.h()`, `libavformat/mov_chan.c()`

### Named Channel Layouts

Named layouts cover common configurations. The mapping between MOV layout IDs and FFmpeg’s channel layout masks is found in the `mov_ch_layout_map` array (`libavformat/mov_chan.c`):

| MOV Layout ID                  | Channel Count | Description        | FFmpeg Channel Mapping            |
|-------------------------------|---------------|--------------------|----------------------------------|
| `MOV_CH_LAYOUT_MONO` (100)     | 1             | Center only        | `AV_CHAN_FRONT_CENTER`            |
| `MOV_CH_LAYOUT_STEREO` (101)   | 2             | Left, Right        | `AV_CHAN_FRONT_LEFT`, `AV_CHAN_FRONT_RIGHT` |
| `MOV_CH_LAYOUT_MPEG_5_1_A` (121)| 6            | 5.1 surround       | `AV_CH_LAYOUT_5POINT1`            |
| `MOV_CH_LAYOUT_AC3_1_0_1` (149) | 2            | C and LFE          | Custom layout                    |

The `ff_mov_get_channel_layout()` function resolves a layout tag to an `AVChannelLayout`, handling named layouts via this map, bitmap layouts, discrete layouts, or explicit channel descriptions. The reverse mapping `ff_mov_get_channel_layout_tag()` is also implemented [libavformat/mov_chan.c:116-236]().

Sources: `libavformat/mov_chan.c()`

---

## Metadata and Atom Parsing

### iTunes Metadata Parsing

FFmpeg's MOV demuxer supports extracting audio-related metadata found in iTunes-style atoms:

- **Track and Disc Number Metadata:** Parsed by `mov_metadata_track_or_disc_number()`, handles numeric values and optional totals. Updates the stream dictionary [libavformat/mov.c:94-111]().
  
- **Integer 8-bit Metadata:** Some metadata use 8-bit integer values, parsed with or without padding by `mov_metadata_int8_bypass_padding()` and `mov_metadata_int8_no_padding()` [libavformat/mov.c:114-135]().

- **Genre Metadata:** The ID3v1 genre byte is translated with a lookup `mov_metadata_gnre()` [libavformat/mov.c:137-151]().

- **Legacy Mac Strings:** Some atom data encoded using old Macintosh character sets are converted to UTF-8 using `mov_read_mac_string()` and a lookup table `mac_to_unicode[]` [libavformat/mov.c:153-192]().

Sources: `libavformat/mov.c()`

### Display Matrices and Edit Lists

- **Display Matrices:** MOV tracks may include a display matrix specifying 2D rotation and transformation for video presentation. FFmpeg attaches such metadata as side data `AV_FRAME_SIDE_DATA_DISPLAYMATRIX` to video streams. Test metadata example for a -90° rotation is verified in `tests/ref/fate/matroska-dovi-write-config8()`.

- **Edit Lists (`elst` atoms):** These define timelines linking track time to media time, used to implement features like initial delays or time discontinuities. They are parsed into the `MOVStreamContext` members `elst_data[]` and `elst_count` [libavformat/isom.h:205-206](). Multiple FATE test cases verify handling: `fate-mov-1elist-noctts` and `fate-mov-3elist` are examples [tests/fate/mov.mak:69-73]().

Sources: `libavformat/mov.c()`, `libavformat/isom.h()`, `tests/fate/mov.mak()`

---

## MOV Muxer Implementation

The MOV muxer internally uses two primary data structures for stream and global file state: `MOVMuxContext` and `MOVTrack` defined in `libavformat/movenc.h`.

### Key Data Structures for Audio Channel Layout and Metadata

- `MOVMuxContext`: Stores global context for MOV muxer including array of `MOVTrack`, flags to control muxer behavior via `movflags`, and counters/state for fragmenting and RTP hinting [libavformat/movenc.h:211-230]().
- `MOVTrack`: Per-stream state including codec parameters, timescale, duration, audio-specific flags like `audio_vbr`, `mono_as_fc`, `multichannel_as_mono`, cluster entries describing samples, and RTP hinting state [libavformat/movenc.h:94-197]().

Sources: `libavformat/movenc.h()`

### MOV Muxer Flags (`movflags`)

The muxer supports various flags for specialized behavior configured through the `movflags` option:

| Flag Name         | Description                                                   |
|-------------------|---------------------------------------------------------------|
| `faststart`       | Moves the MOOV atom to the front of the file for streaming.  |
| `frag_keyframe`   | Fragment MP4 at video keyframes.                              |
| `empty_moov`      | Write an empty MOOV atom initially.                          |
| `cmaf`            | Write CMAF-compatible fragmented MP4.                         |
| `negative_cts_offsets` | Support negative composition time offsets (CTS) for samples.|

These flags are defined in `libavformat/movenc.c` around lines 91–106 and impact muxing behavior and output layout [libavformat/movenc.c:91-106]().

Sources: `libavformat/movenc.c()`

---

## RTP Hinting and AV1 RTP Packetization

### RTP Hinting Initialization and Sample Queue

RTP hint tracks allow MOV files to describe how streams should be packetized into RTP for streaming.

- `ff_mov_init_hinting()` initializes an RTP hint track, setting up a new `MOVTrack` with codec tag `'rtp '`, creating an internal RTP muxing `AVFormatContext` (`rtp_ctx`), setting timescales, and updating `hint_track`.
- `HintSampleQueue` manages packet data for hinting samples using functions for pushing, popping, retaining, and freeing samples.

Sources: `libavformat/movenc.h()`

### AV1 RTP Packetization Handling

The MOV muxer and RTP hinting include handling for AV1 codec payloads:

- **RTP Packetizer:** Removes AV1 temporal delimiter OBUs and size fields when packaging into RTP packets to keep syntax valid but compact on the wire [libavformat/rtpenc_av1.c:27-28]().
- **RTP Depacketizer:** Rebuilds discarded fields (TD OBUs and size fields) to maintain stream integrity after RTP depacketization [libavformat/rtpdec_av1.c:27-29]().

Sources: `libavformat/rtpenc_av1.c()`, `libavformat/rtpdec_av1.c()`

---

## Muxer Data Flow Diagram

```mermaid
graph TD
    AVFC["AVFormatContext"]
    MOVMux["MOVMuxContext"]
    Tracks["MOVTrack[]"]
    SampleQueue["HintSampleQueue"]
    RTPCtx["rtp_ctx"]
    HintTrack["RTP Hint Track"]

    AVFC --> MOVMux
    MOVMux --> Tracks
    Tracks --> SampleQueue
    SampleQueue --> RTPCtx
    RTPCtx --> HintTrack
```

Sources: `libavformat/movenc.h()`, `libavformat/movenc.c()`

---

## Code Entity Mapping: Channel Layout and Metadata

```mermaid
graph LR
    LayoutTag["MOV Channel Layout Tag (uint32_t)"]
    Bitmap["Channel Bitmap or Descriptions"]

    MovChLayoutMap["mov_ch_layout_map"]
    GetLayoutFunc["ff_mov_get_channel_layout"]
    GetTagFunc["ff_mov_get_channel_layout_tag"]

    LayoutTag --> GetLayoutFunc
    Bitmap --> GetLayoutFunc
    GetLayoutFunc --> MovChLayoutMap
    GetTagFunc --> MovChLayoutMap
```

Sources: `libavformat/mov_chan.h()`, `libavformat/mov_chan.c()`

---

## Summary of Key Functions and Files

| Function/Type                      | Description                                  | File and Lines                         |
|----------------------------------|----------------------------------------------|--------------------------------------|
| `ff_mov_get_channel_layout()`     | Maps MOV channel layout tag to AVChannelLayout | `libavformat/mov_chan.c:116-236`     |
| `ff_mov_get_channel_layout_tag()` | Maps back to MOV channel layout tag           | `libavformat/mov_chan.c:237-259`     |
| `mov_metadata_track_or_disc_number()` | Parses track/disc number metadata             | `libavformat/mov.c:94-111`            |
| `mov_metadata_gnre()`              | Maps genre index to genre string               | `libavformat/mov.c:137-151`          |
| `mov_read_mac_string()`            | Converts legacy Mac strings to UTF-8          | `libavformat/mov.c:172-192`          |
| `MOVMuxContext`                    | MOV muxer global context                      | `libavformat/movenc.h:211-230`        |
| `MOVTrack`                         | MOV track structure holding metadata          | `libavformat/movenc.h:94-197`        |

Sources: `libavformat/mov_chan.c()`, `libavformat/mov.c()`, `libavformat/movenc.h()`

---

