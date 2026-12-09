<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Option Parsing and Stream Mapping · fetched 2026-12-09 -->

# Option Parsing and Stream Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ffmpeg.texi](doc/ffmpeg.texi)
- [fftools/cmdutils.c](fftools/cmdutils.c)
- [fftools/cmdutils.h](fftools/cmdutils.h)
- [fftools/ffmpeg.c](fftools/ffmpeg.c)
- [fftools/ffmpeg.h](fftools/ffmpeg.h)
- [fftools/ffmpeg_dec.c](fftools/ffmpeg_dec.c)
- [fftools/ffmpeg_demux.c](fftools/ffmpeg_demux.c)
- [fftools/ffmpeg_enc.c](fftools/ffmpeg_enc.c)
- [fftools/ffmpeg_filter.c](fftools/ffmpeg_filter.c)
- [fftools/ffmpeg_mux_init.c](fftools/ffmpeg_mux_init.c)
- [fftools/ffmpeg_opt.c](fftools/ffmpeg_opt.c)
- [fftools/graph/graphprint.h](fftools/graph/graphprint.h)
- [libavutil/bprint.c](libavutil/bprint.c)
- [libavutil/opt.c](libavutil/opt.c)
- [libavutil/opt.h](libavutil/opt.h)
- [libavutil/tests/opt.c](libavutil/tests/opt.c)
- [tests/ref/fate/opt](tests/ref/fate/opt)

</details>



## Purpose and Scope

This page documents the mechanisms by which the `ffmpeg` command-line tool processes command-line options, parses stream specifiers, and performs stream mapping. It covers the main data structures used for option storage, the parsing and grouping of command-line arguments, the creation and initialization of input and output streams, the `-map` option logic, integration with filtergraphs, and the handling of presets.

This functionality is critical for proper structuring of the transcoding pipeline, ensuring that user intent expressed via the command line translates into correctly configured data flow through demuxers, decoders, filters, encoders, and muxers.

Key source files include:
- `fftools/ffmpeg_opt.c` for option parsing, specifier matching, and `-map` parsing.
- `fftools/ffmpeg.h` for common data structures related to options and stream mapping.
- `fftools/ffmpeg_demux.c` for input file opening and `InputStream` setup.
- `fftools/ffmpeg_mux_init.c` for output file opening, `OutputStream` setup, and stream mapping application.
- `fftools/cmdutils.c` for command-line splitting into option groups.
- `fftools/ffmpeg_filter.c` for filtergraph integration related to mapping named filter outputs.
- `fftools/opt_common.c` for shared option handlers across FFmpeg tools.

Sources: [fftools/ffmpeg.h:1-237](), [fftools/ffmpeg_opt.c:1-120]()

---

## Core Data Structures

### `OptionsContext`

The central data structure accumulating options per input or output is the `OptionsContext` [fftools/ffmpeg.h:132-237]().

It includes a combination of global options and per-stream option lists, stored as arrays of `SpecifierOptList`. Each `OptionsContext` instance corresponds to one input file or one output file and holds options that apply specifically to that file or its streams.

Significant fields:

| Field                 | Type                  | Description/Related CLI Option                                    |
|-----------------------|-----------------------|------------------------------------------------------------------|
| `start_time`          | `int64_t`             | Global seek start time (`-ss`) [fftools/ffmpeg.h:136]()          |
| `recording_time`      | `int64_t`             | Duration (`-t`) [fftools/ffmpeg.h:178]()                         |
| `format`              | `const char *`        | Container format override (`-f`) [fftools/ffmpeg.h:139]()         |
| `codec_names`         | `SpecifierOptList`    | Per-stream codec `-c[:specifier]` [fftools/ffmpeg.h:141]()        |
| `audio_sample_rate`   | `SpecifierOptList`    | Per-stream audio sample rate `-ar[:specifier]` [fftools/ffmpeg.h:144]() |
| `frame_rates`         | `SpecifierOptList`    | Per-stream frame rates `-r[:specifier]` [fftools/ffmpeg.h:145]()  |
| `filters`             | `SpecifierOptList`    | Filters via `-filter`, `-vf`, `-af` [fftools/ffmpeg.h:220]()      |
| `stream_maps`         | `StreamMap *`         | Array storing `-map` options [fftools/ffmpeg.h:171]()             |
| `nb_stream_maps`      | `int`                 | Number of `StreamMap` entries [fftools/ffmpeg.h:172]()            |
| `video_disable`       | `int`                 | Disable video streams (`-vn`) [fftools/ffmpeg.h:187]()           |
| `audio_disable`       | `int`                 | Disable audio streams (`-an`) [fftools/ffmpeg.h:188]()           |

This structure underpins all further stream-specific configuration after parsing.

### `SpecifierOptList` and `SpecifierOpt`

Many FFmpeg command-line options accept per-stream specifiers (e.g., `-c:v:1 libx264`). These are stored inside `SpecifierOptList` objects, which hold multiple `SpecifierOpt` records, each associated with a stream specifier string and a parsed `StreamSpecifier` structure [fftools/ffmpeg_opt.c:178-193]().

- `SpecifierOpt` holds:
  - Raw specifier string (`specifier`).
  - Parsed `StreamSpecifier` used for efficient matching.
  - Typed union holding the option value.

These allow the system to hold multiple occurrences of an option with different specifiers and resolve them during stream configuration by matching stream contexts.

### `StreamMap`

The `StreamMap` structure [fftools/ffmpeg.h:121-131]() represents a single `-map` command-line directive specifying which input stream (or filtergraph output) maps to which output stream.

```c
typedef struct StreamMap {
    int disabled;           /* 1 if this mapping is removed by a negative map */
    int file_index;         /* input file index */
    int stream_index;       /* input stream index */
    int group_index;        /* stream group identifier */
    char *linklabel;        /* name of an output pad, e.g. from a filtergraph */
    ViewSpecifier vs;       /* multiview selector (view:N, view:all, etc.) */
} StreamMap;
```

- `disabled` indicates removal by a negative map (`-map -...`).
- `file_index` and `stream_index` locate the input stream.
- `linklabel` is a named label when mapping from filtergraph output pads.
- `vs` handles multiview (stereoscopic or multistream) selection.

Sources: [fftools/ffmpeg.h:121-248](), [fftools/ffmpeg_opt.c:178-193]()

---

## Command-Line Splitting and Option Parsing Flow

Prior to option parsing, the complete command line (`argv`) is broken into input and output groups [fftools/cmdutils.c:640-730]().

- Input groups end at `-i <url>`.
- Output groups end at a plain output URL (no preceding `-i`).
- Global options precede all inputs/outputs.

The main driver of option parsing in `ffmpeg` is `ffmpeg_parse_options()` [fftools/ffmpeg_opt.c:1278-1330](). It initializes `OptionsContext` structures [fftools/ffmpeg_opt.c:135-151](), writes parsed option values via `write_option()`, and delegates the opening of inputs (`ifile_open()`) [fftools/ffmpeg_demux.c:1516-1698]() and outputs (`of_open()`) [fftools/ffmpeg_mux_init.c:2836-3100]().

### Diagram: Command-Line Parsing and Initialization Flow

```mermaid
flowchart TD
    subcode["Code Entity Space"]
        A["main()\nffmpeg.c"] --> B["ffmpeg_parse_options()\nffmpeg_opt.c"]
        B --> C["split_commandline()\nfftools/cmdutils.c"]
        C --> D["OptionParseContext\nOptionGroupList inputs\nOptionGroupList outputs"]
        D --> E["Apply global OptionGroup\nvia GlobalOptionsContext"]
        E --> F["For each input OptionGroup"]
        F --> G["init_options()\nOptionsContext"]
        G --> H["write_option() per option\nupdates SpecifierOptLists"]
        H --> I["ifile_open(o, url, sch)\nffmpeg_demux.c"]
        I --> J["InputFile + DemuxStreams"]
        D --> K["For each output OptionGroup"]
        K --> L["init_options()\nOptionsContext"]
        L --> M["write_option() per option"]
        M --> N["of_open(o, url, sch)\nffmpeg_mux_init.c"]
        N --> O["OutputFile + MuxStreams + Filtergraphs"]
    end
```

Sources: [fftools/ffmpeg_opt.c:1278-1330](), [fftools/cmdutils.c:640-730](), [fftools/ffmpeg_demux.c:1516-1698](), [fftools/ffmpeg_mux_init.c:2836-3100]()

---

## Stream Specifier Matching

The function `opt_match_per_stream()` [fftools/ffmpeg_opt.c:178-220]() is crucial for resolving the effective option value for a given stream:

- It iterates over a `SpecifierOptList` and calls `stream_specifier_match()` for each entry [fftools/ffmpeg_opt.c:186-193]().
- If multiple matches occur, the last match prevails.
- Warnings are emitted if multiple matches conflict [fftools/ffmpeg_opt.c:195-210]().
- This enables fine-grained, per-stream configuration imperative for complex inputs.

Sources: [fftools/ffmpeg_opt.c:178-220]()

---

## Opening Input Files and Output Files

`ifile_open()` [fftools/ffmpeg_demux.c:1516-1698]() handles input file initialization by calling `avformat_open_input()`, reading stream info, and allocating `Demuxer` and `DemuxStream` structures linked to the scheduler (`sch_add_dec`) [fftools/ffmpeg_demux.c:1516-1698]().

`of_open()` [fftools/ffmpeg_mux_init.c:2836-3100]() configures output files, resolves stream mappings, invokes `choose_encoder()` [fftools/ffmpeg_mux_init.c:69-111]() to select or validate codecs (supporting stream copy when codec name is `"copy"`), and registers muxer threads with the scheduler (`sch_add_mux`).

Sources: [fftools/ffmpeg_demux.c:1516-1698](), [fftools/ffmpeg_mux_init.c:69-111, 2836-3100]()

---

## Stream Mapping Logic and Resolution

`-map` options are parsed by `opt_map()` [fftools/ffmpeg_opt.c:309-360]() into `StreamMap` objects [fftools/ffmpeg.h:121-131]().

### Diagram: Stream Mapping Resolution

```mermaid
flowchart TD
    subcode["Code Entity Space"]
        A["of_open(o, url, sch)\nffmpeg_mux_init.c"] --> B{"o->nb_stream_maps > 0?"}
        B -- "yes" --> C["Iterate stream_maps"]
        C --> D{"StreamMap.disabled?"}
        D -- "yes" --> E["Skip mapping"]
        D -- "no" --> F{"StreamMap.linklabel set?"}
        F -- "yes" --> G["Bind OutputStream to named OutputFilter pad\nffmpeg_filter.c: fg_create()"]
        F -- "no" --> H["Lookup InputStream by file_index & stream_index"]
        H --> I["Create OutputStream"]
        B -- "no" --> J["Auto-select streams\nav_find_best_stream()"]
        J --> I
        I --> K["choose_encoder()\nffmpeg_mux_init.c"]
        K --> L{"codec_name == 'copy'?"}
        L -- "yes" --> M["Stream copy mode"]
        L -- "no" --> N["Allocate encoder\nffmpeg_enc.c"]
    end
```

Sources: [fftools/ffmpeg_opt.c:309-360](), [fftools/ffmpeg_mux_init.c:69-111, 2836-3100](), [fftools/ffmpeg_filter.c:1-60]()

---

## Preset Files

Presets are collections of grouped options saved in `.avpreset` files applied via `-preset`.

The search for preset files is performed by `get_preset_file_2()` [fftools/ffmpeg_mux_init.c:126-154]():

- Searches environment variable `AVCONV_DATADIR` [fftools/ffmpeg_mux_init.c:131]()
- User home directory `$HOME/.avconv` [fftools/ffmpeg_mux_init.c:132]()
- System-wide preset directory `AVCONV_DATADIR` [fftools/ffmpeg_mux_init.c:135]()
- Attempts codec-specific presets first (`h264-fast.avpreset`), then generic (`fast.avpreset`) [fftools/ffmpeg_mux_init.c:141-150]().

If found, the preset file is loaded as option key-value pairs and applied as if from the command line.

Sources: [fftools/ffmpeg_mux_init.c:126-154]()

---

## Position-Sensitive Option Parsing and Shared Handling

FFmpeg enforces strict left-to-right option application:
- Options preceding inputs affect those inputs only.
- Options preceding outputs affect those outputs only.
- Global options affect the whole run.

`fftools/opt_common.c` contains utility handlers shared by `ffmpeg`, `ffprobe`, and `ffplay` for showing hardware acceleration options, option help, version info, and preset file handling.

Sources: [fftools/opt_common.c:1-100](), [fftools/ffmpeg_opt.c:1278-1330]()

---

## Diagrams

### Diagram: Option Parsing and Data Structures

```mermaid
classDiagram
    class OptionsContext {
        +OptionGroup* g
        +int64_t start_time
        +int64_t recording_time
        +const char* format
        +SpecifierOptList codec_names
        +SpecifierOptList filters
        +SpecifierOptList frame_rates
        +StreamMap* stream_maps
        +int nb_stream_maps
        +int video_disable
        +int audio_disable
    }
    class StreamMap {
        +int disabled
        +int file_index
        +int stream_index
        +char* linklabel
        +ViewSpecifier vs
    }
    class SpecifierOptList {
        +SpecifierOpt* opt
        +int nb_opt
        +OptionType type
        +const OptionDef* opt_canon
    }
    class SpecifierOpt {
        +char* specifier
        +StreamSpecifier stream_spec
        +union u
    }
    class ViewSpecifier {
        +ViewSpecifierType type
        +unsigned val
    }
    class OptionDef {
        +const char* name
        +OptionType type
        +int flags
        +union u
    }
    OptionsContext "1" --> "N" StreamMap
    OptionsContext "1" --> "N" SpecifierOptList
    SpecifierOptList "1" --> "N" SpecifierOpt
    StreamMap "1" --> "1" ViewSpecifier
```

Sources: [fftools/ffmpeg.h:121-248](), [fftools/cmdutils.h:1-100]()

---

## Summary

FFmpeg's option parsing and stream mapping systems transform the user-provided linear command line into a structured, per-file and per-stream configuration that precisely controls the data flow through its transcoding pipeline.

Sources: [fftools/ffmpeg_opt.c:1-100](), [fftools/ffmpeg_mux_init.c:1-150]()

---

