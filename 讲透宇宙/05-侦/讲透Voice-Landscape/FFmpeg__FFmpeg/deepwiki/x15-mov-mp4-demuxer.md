<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page MOV/MP4 Demuxer · fetched 2026-12-09 -->

# MOV/MP4 Demuxer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavformat/isom.h](libavformat/isom.h)
- [libavformat/isom_tags.c](libavformat/isom_tags.c)
- [libavformat/mov.c](libavformat/mov.c)
- [libavformat/movenc.c](libavformat/movenc.c)
- [libavformat/movenc.h](libavformat/movenc.h)
- [libavformat/movenchint.c](libavformat/movenchint.c)
- [libavformat/rtpdec_qt.c](libavformat/rtpdec_qt.c)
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

</details>



## Purpose and Scope

This page documents the MOV/MP4 demuxer in FFmpeg: detailed internal data structures (`MOVContext`, `MOVStreamContext`), atom parsing via a dispatch table, sample table handling, support for fragmented MP4, HEIF/AVIF still image items, and Common Encryption (CENC) decryption integration. The demuxer implementation resides in [libavformat/mov.c]() and heavily uses ISOBMFF related definitions shared with the muxer in [libavformat/isom.h]().

This page explains the demuxer's architecture, how atoms are parsed into sample tables, how the demuxer manages edit lists and fragments, how it supports multi-image HEIF/AVIF containers via item parsing, and how it integrates encryption info. It includes call flows and core data relationships.

Sources: [libavformat/mov.c:1-214](), [libavformat/isom.h:1-230]()

---

## Supported Formats

The demuxer handles ISOBMFF/QuickTime family files, covering:

| Extension | Description / Brand Notes          |
|-----------|----------------------------------|
| `.mov`    | QuickTime legacy (`isom` flag off) |
| `.mp4`, `.m4v`, `.m4a`, `.m4b` | ISO Media files (MPEG-4 based) |
| `.3gp`, `.3g2` | 3GPP and 3GPP2 containers      |
| `.f4v`    | Flash MP4                        |
| `.heic`, `.heif` | HEIF still image containers  |
| `.avif`   | AVIF image container derived from HEIF (AV1 codec) |

Format detection is primarily via the top-level `ftyp` atom brand and fallback pattern matching `moov`/`mdat` atoms.

Sources: [libavformat/mov.c:1-214](), [libavformat/isom.h:1-230]()

---

## Key Data Structures

### MOVContext

`MOVContext` is the private container-level demuxer context allocated per `AVFormatContext`. It holds global state and tracks parsing progress including top-level atoms, fragments, encryption keys, and HEIF items.

Key fields:

| Field           | Type            | Description                                  |
|-----------------|-----------------|----------------------------------------------|
| `fc`            | `AVFormatContext*` | Public AVFormatContext back-pointer          |
| `found_moov`     | `int`           | Flag set when complete `moov` atom parsed    |
| `found_mdat`     | `int`           | Flag set when `mdat` atom encountered        |
| `trak_index`     | `int`           | Current `trak` index during parsing (-1 if none) |
| `isom`          | `int`           | Format flavor: 1 = ISO MP4, 0 = QuickTime    |
| `fragment`      | `MOVFragment`   | State of current `moof` fragment being parsed |
| `frag_index`    | `MOVFragmentIndex` | Fragment random-access index                   |
| `decryption_key` | `uint8_t*`      | AES-128 key for decrypting CENC samples      |
| `heif_item`/`nb_heif_item` | `HEIFItem**` / `int` | Array of pointers to HEIF/AVIF item structs  |
| `cur_item_id`   | `int`           | Current item ID while parsing items, -1 if parsing `trak`s |

Sources: [libavformat/mov.c:1-214](), [libavformat/isom.h:1-230]()

---

### MOVStreamContext

Each stream (track) has a private `MOVStreamContext` stored in `AVStream->priv_data`. This holds detailed per-track sample tables parsed from the `stbl` box, reflecting sample layout, timestamps, keyframes, and chunk mapping.

Selected fields:

| Field           | Type            | Description                                  |
|-----------------|-----------------|----------------------------------------------|
| `chunk_offsets` / `chunk_count` | `int64_t*` / `unsigned` | Offsets of each chunk (`stco`/`co64`)      |
| `stts_data` / `stts_count` | `MOVStts*` / `unsigned` | Time-to-sample entries (`stts`)               |
| `ctts_data` / `ctts_count` | `MOVCtts*` / `unsigned` | Composition time offset table (`ctts`)       |
| `stsc_data` / `stsc_count` | `MOVStsc*` / `unsigned` | Sample-to-chunk mapping (`stsc`)             |
| `sample_sizes` / `sample_count` | `unsigned*` / `unsigned` | Sample sizes from `stsz`                      |
| `keyframes` / `keyframe_count` | `int*` / `int` | Keyframe sample indices from `stss`           |
| `elst_data` / `elst_count`  | `MOVElst*` / `unsigned` | Edit list entries (`elst`)                      |
| `time_scale`      | `int`           | Track timescale (`mdhd`)                        |

Sources: [libavformat/isom.h:180-230]()

---

### MOVAtom

Every atom the demuxer reads is described using:

```c
typedef struct MOVAtom {
    uint32_t type;  // FourCC atom type
    int64_t size;   // size of atom content after header
} MOVAtom;
```

Atoms form a hierarchical box structure where containers hold nested atoms.

Sources: [libavformat/isom.h:101-104]()

---

## Atom Parsing Architecture

The demuxer uses a layered, recursive atom parsing design:

- Uses a lookup table `MOVParseTableEntry` mapping FourCC to specific parsing functions.
- Top-level call is `mov_read_default()`, which iterates over child atoms and dispatches handlers.
- Container atoms like `moov`, `trak`, `mdia`, and `stbl` recursively invoke `mov_read_default` to parse nested atoms.
- Leaf atoms like `hdlr` (handler), `stts` (time-to-sample), `ctts` (composition offsets), `stsc` (sample-to-chunk), `stsz` (sample sizes), `stco` (chunk offsets), and fragmented MP4 atoms (`tfhd`, `trun`) have direct readers.

### `MOVParseTableEntry` Definition

```c
typedef struct MOVParseTableEntry {
    uint32_t type;
    int (*parse)(MOVContext *ctx, AVIOContext *pb, MOVAtom atom);
} MOVParseTableEntry;
```

### Parsing Flow

Diagram: Atom Parsing High-Level Flow
```mermaid
flowchart TD
    A["avformat_open_input"] --> B["mov_read_header"]
    B --> C["mov_read_default"]
    C --> D{"atom.type in MOVParseTableEntry"}
    D -->|Yes| E["Call specific atom reader"]
    D -->|No| F["Skip atom bytes"]
    E -->|Container atom| C
    C --> G["Moov parsed finalized"]
    G --> H["Read packets with mov_read_packet"]
```

Sources: [libavformat/mov.c:86-91](), [libavformat/isom.h:101-104]()

---

## Atom Box Hierarchy and Relationships

The MOV/MP4 format is structured hierarchically as nested atoms (boxes):

Diagram: Atom Box Hierarchy
```mermaid
graph TD
    file["FileRoot"]
    ftyp["ftyp"]
    moov["moov"]
    mvhd["mvhd"]
    trak["trak"]
    mdia["mdia"]
    stbl["stbl"]
    stts["stts"]
    ctts["ctts"]
    stsc["stsc"]
    stsz["stsz"]
    stco["stco"]
    mdat["mdat"]
    moof["moof"]
    traf["traf"]
    tfhd["tfhd"]
    trun["trun"]

    file --> ftyp & moov & mdat & moof
    moov --> mvhd & trak
    trak --> mdia
    mdia --> stbl
    stbl --> stts & ctts & stsc & stsz & stco
    moof --> traf
    traf --> tfhd & trun
```

Sources: [libavformat/isom.h:58-119](), [libavformat/mov.c:86-92]()

---

## Stream Type Detection

The demuxer identifies the media type of tracks by parsing the `hdlr` atom inside each `mdia` box. It sets the codec type for the track accordingly (video, audio, subtitle, or data).

Codec identification within each track is further refined by looking up sample description descriptors (FourCC or object type ID) against codec tag tables:

- `ff_mp4_obj_type[]` - maps MPEG-4 object type identifiers to `AVCodecID`
- `ff_codec_movvideo_tags[]` - maps video FourCC tags to `AVCodecID`
- `ff_codec_movaudio_tags[]` - audio FourCC to `AVCodecID`
- `ff_codec_movsubtitle_tags[]` - subtitle FourCC to `AVCodecID`
- `ff_codec_movdata_tags[]` - data FourCC to `AVCodecID`

Sources: [libavformat/isom_tags.c:29-116]()

---

## Edit List Handling (elst)

Edit lists modify the track timeline relative to the movie timeline, allowing trimming, shifting, or time stretching.

`MOVElst` describes each edit entry:

```c
typedef struct MOVElst {
    int64_t duration;  // Duration in movie timescale units
    int64_t time;      // Media start time (-1 = empty edit)
    float rate;        // Playback rate, typically 1.0
} MOVElst;
```

The demuxer parses `elst` atoms inside tracks and applies these edits at sample timestamp calculation time.

Sources: [libavformat/isom.h:80-84](), [tests/fate/mov.mak:69-112]()

---

## HEIF / AVIF Still Image Item Support

HEIF/AVIF container formats store coded images as **items** rather than traditional streams/tracks. The demuxer integrates support for these by parsing `meta` box hierarchies and item references.

### Helper Functions

- `get_heif_item(MOVContext *c, unsigned id)`: Finds a `HEIFItem` by `item_id`.

Sources: [libavformat/mov.c:198-211](), [libavformat/isom.h:1-230]()

---

## Fragmented MP4 Support

Fragmented MP4 files store media data across multiple `moof` (movie fragment) and `mdat` (media data) boxes to enable streaming, live feeds, or segmented playback.

### Fragment Structures

- `MOVFragment` keeps state while parsing individual `moof` fragments, including track IDs, offsets, and durations.
- `MOVFragmentIndex` aggregates all parsed fragments for random access.

### Encrypted Fragmented Samples (CENC)

The demuxer supports Common Encryption (CENC) as per ISO spec by parsing `senc`, `saiz`, and `saio` boxes inside fragments. These provide per-sample initialization vectors, subsamples, and auxiliary data sizes managed in `MOVEncryptionIndex`.

Sources: [libavformat/isom.h:108-173](), [tests/fate/mov.mak:78-91]()

---

## Metadata Handling

The demuxer maps metadata atoms (`udta` and children) to `AVDictionary` entries on the `AVFormatContext` and individual `AVStream`. Standard fields like track numbers, disc numbers, and genre codes are parsed with utility functions:

| Function                     | Purpose                                      |
|------------------------------|----------------------------------------------|
| `mov_metadata_track_or_disc_number` | Parses track or disc numbers using "current/total" format |
| `mov_metadata_int8_bypass_padding` | Reads 8-bit integers ignoring padding bytes |
| `mov_metadata_int8_no_padding`       | Reads 8-bit integers without padding           |
| `mov_metadata_gnre`                  | Maps numeric genre indices to string genre names as in ID3v1 |

Sources: [libavformat/mov.c:95-152]()

---

## Diagrams

Diagram: Mapping System Concepts to Code Entities
```mermaid
graph TD
    MOVContext["MOVContext"]
    MOVStreamContext["MOVStreamContext"]
    MOVAtom["MOVAtom"]
    MOVParseTableEntry["MOVParseTableEntry"]

    AtomParsing["mov_read_default"]
    PacketReading["mov_read_packet"]

    MOVContext --> AtomParsing
    MOVStreamContext --> PacketReading
    MOVParseTableEntry --> AtomParsing
```

Sources: [libavformat/mov.c:1-214](), [libavformat/isom.h:1-230]()

---

