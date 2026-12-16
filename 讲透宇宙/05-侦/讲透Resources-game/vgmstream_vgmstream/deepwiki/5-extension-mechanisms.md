<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 5 Extension Mechanisms · fetched 2026-11-16 -->

# Extension Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/TXTH.md](doc/TXTH.md)
- [doc/TXTP.md](doc/TXTP.md)
- [src/meta/genh.c](src/meta/genh.c)
- [src/meta/txth.c](src/meta/txth.c)
- [src/meta/txth_streamfile.h](src/meta/txth_streamfile.h)
- [src/meta/txtp.c](src/meta/txtp.c)

</details>





## Purpose and Scope

This section documents vgmstream's user-extensible systems that enable format support and playback customization without requiring C code changes. These mechanisms—TXTH and TXTP—serve complementary purposes: TXTH defines how to parse unsupported or headerless audio formats, while TXTP configures how to play and combine existing files. Both systems are text-based, allowing users to add support for new formats and create complex audio arrangements through simple text files.

For information about the format parser ecosystem that these extension mechanisms integrate with, see [Format Parsers](#3). For details on the underlying decoding and layout systems, see [Decoding Systems](#4).

## Overview

vgmstream provides two primary extension mechanisms that operate at different levels of the playback pipeline:

| Mechanism | Purpose | Input | Output | Typical Use Case |
|-----------|---------|-------|--------|-----------------|
| **TXTH** | Format definition | Headerless/unknown format + text descriptor | Configured VGMSTREAM | Playing raw audio data with text-defined headers |
| **TXTP** | Playback configuration | One or more audio files + commands | Combined/modified VGMSTREAM | Creating playlists, applying effects, joining segments |

Both mechanisms are implemented as format parsers (`init_vgmstream_txth`, `init_vgmstream_txtp`) that integrate seamlessly with vgmstream's standard initialization flow, appearing in the format detection list alongside native parsers.

Sources: [src/meta/txth.c:199-218](), [src/meta/txtp.c:6-49](), [doc/TXTH.md:1-50](), [doc/TXTP.md:1-70]()

```mermaid
graph TB
    subgraph "Extension Mechanism Integration"
        USER["User-Created<br/>Text Files"]
        
        subgraph "TXTH System"
            TXTH_FILE[".txth or<br/>.(ext).txth"]
            BASE_FILE["Headerless/Unknown<br/>Audio File"]
            TXTH_PARSER["init_vgmstream_txth()<br/>parse_txth()"]
        end
        
        subgraph "TXTP System"
            TXTP_FILE[".txtp File"]
            AUDIO_FILES["Referenced<br/>Audio Files"]
            TXTP_PARSER["init_vgmstream_txtp()<br/>txtp_parse()<br/>txtp_process()"]
        end
        
        subgraph "Core vgmstream"
            INIT["init_vgmstream_from_STREAMFILE()"]
            DETECT["detect_vgmstream_format()"]
            PARSER_LIST["init_vgmstream_functions[]"]
            VGMSTREAM["VGMSTREAM<br/>Structure"]
        end
        
        USER --> TXTH_FILE
        USER --> TXTP_FILE
        
        BASE_FILE --> TXTH_PARSER
        TXTH_FILE --> TXTH_PARSER
        
        TXTP_FILE --> TXTP_PARSER
        AUDIO_FILES --> TXTP_PARSER
        
        INIT --> DETECT
        DETECT --> PARSER_LIST
        PARSER_LIST -.includes.-> TXTH_PARSER
        PARSER_LIST -.includes.-> TXTP_PARSER
        
        TXTH_PARSER --> VGMSTREAM
        TXTP_PARSER --> VGMSTREAM
        
        VGMSTREAM --> PLAYBACK["Playback Pipeline<br/>Render/Decode"]
    end
    
    style TXTH_FILE fill:#f9f9f9
    style TXTP_FILE fill:#f9f9f9
    style USER fill:#e6f3ff
```

Sources: [src/meta/txth.c:199-218](), [src/meta/txtp.c:6-49](), [src/vgmstream_init.c]() (referenced in architecture diagrams)

## TXTH: External Format Definitions

TXTH (Text Header) allows users to define format specifications in plain text files that describe how to parse audio data. The system treats the text file as an external "header" that supplements or replaces the binary header in the audio file. For details, see [TXTH External Formats](#5.1).

### Architecture

```mermaid
graph TB
    subgraph "TXTH File Discovery"
        BASE["Base File<br/>bgm01.adp"]
        
        SEARCH_1["Search: bgm01.adp.txth<br/>(specific file)"]
        SEARCH_2["Search: .adp.txth<br/>(all .adp files)"]
        SEARCH_3["Search: .txth<br/>(all files)"]
        
        BASE --> SEARCH_1
        SEARCH_1 -.not found.-> SEARCH_2
        SEARCH_2 -.not found.-> SEARCH_3
    end
    
    subgraph "TXTH Processing"
        TXTH_FILE["Found .txth File"]
        OPEN_TXTH["open_txth()"]
        PARSE["parse_txth()"]
        
        subgraph "txth_header Structure"
            CODEC["codec: PSX/IMA/DSP/PCM/..."]
            CHANNELS["channels, sample_rate"]
            OFFSETS["start_offset, data_size"]
            LOOPS["loop_start/end_sample"]
            ADVANCED["interleave, coef_table,<br/>subsongs, chunks, etc"]
        end
        
        APPLY["Apply to VGMSTREAM"]
        STREAMFILE_SETUP["Setup STREAMFILEs<br/>(head/body/text)"]
        CODEC_INIT["Initialize Codec"]
        LAYOUT_INIT["Setup Layout"]
    end
    
    SEARCH_1 --> TXTH_FILE
    SEARCH_2 --> TXTH_FILE
    SEARCH_3 --> TXTH_FILE
    
    TXTH_FILE --> OPEN_TXTH
    OPEN_TXTH --> PARSE
    
    PARSE --> CODEC
    PARSE --> CHANNELS
    PARSE --> OFFSETS
    PARSE --> LOOPS
    PARSE --> ADVANCED
    
    CODEC --> APPLY
    CHANNELS --> APPLY
    OFFSETS --> APPLY
    LOOPS --> APPLY
    ADVANCED --> APPLY
    
    APPLY --> STREAMFILE_SETUP
    APPLY --> CODEC_INIT
    APPLY --> LAYOUT_INIT
    
    STREAMFILE_SETUP --> VGMSTREAM_OUT["Configured VGMSTREAM"]
    CODEC_INIT --> VGMSTREAM_OUT
    LAYOUT_INIT --> VGMSTREAM_OUT
```

Sources: [src/meta/txth.c:199-218](), [src/meta/txth.c:191-194](), [doc/TXTH.md:5-8]()

### Core Data Structure

The `txth_header` structure stores all parsed configuration from the TXTH text file. This intermediate representation bridges text commands to vgmstream's internal structures.

```mermaid
graph LR
    subgraph "txth_header Structure"
        BASIC["Basic Config<br/>codec: txth_codec_t<br/>codec_mode: uint32_t<br/>interleave: uint32_t<br/>channels: uint32_t<br/>sample_rate: uint32_t"]
        
        OFFSET["Offset Config<br/>start_offset: uint32_t<br/>data_size: uint32_t<br/>padding_size: uint32_t<br/>base_offset: uint32_t"]
        
        SAMPLE["Sample Config<br/>num_samples: uint32_t<br/>loop_start_sample: uint32_t<br/>loop_end_sample: uint32_t<br/>loop_flag: uint32_t<br/>skip_samples: uint32_t"]
        
        DSP["DSP Coefficients<br/>coef_offset: uint32_t<br/>coef_spacing: uint32_t<br/>coef_big_endian: uint32_t<br/>coef_table[512]: uint8_t<br/>hist_offset: uint32_t"]
        
        ADVANCED["Advanced Features<br/>subsong_count: uint32_t<br/>subsong_spacing: uint32_t<br/>chunk_start/size/count<br/>name_offset/size<br/>subfile_offset/size"]
        
        FILES["STREAMFILEs<br/>sf_text: STREAMFILE*<br/>sf_head: STREAMFILE*<br/>sf_body: STREAMFILE*<br/>sf_xxx_opened: bool"]
    end
    
    BASIC --> CODEC_CONV["Codec Conversion<br/>txth_codec_t → coding_t"]
    OFFSET --> STREAM_SETUP["STREAMFILE<br/>Configuration"]
    SAMPLE --> VGMSTREAM_POPULATE["VGMSTREAM<br/>Field Population"]
    DSP --> DECODER_INIT["Decoder<br/>Initialization"]
    ADVANCED --> SPECIAL["Special Processing<br/>Chunks/Subsongs/Subfiles"]
    FILES --> IO["I/O Operations<br/>During Parsing"]
```

Sources: [src/meta/txth.c:82-189](), [src/meta/txth.c:78-78]()

### Parsing and Value Resolution

TXTH supports sophisticated value resolution, allowing fields to reference file offsets, perform arithmetic, and use special field values. For details, see [TXTH External Formats](#5.1).

```mermaid
graph TB
    subgraph "TXTH Value Types"
        SYNTAX["Key = Value Syntax"]
        
        NUMBER["(number)<br/>44100, 0x1000"]
        OFFSET["@(offset)[:BE|LE][$1|2|3|4]<br/>@0x10:BE$2"]
        FIELD["(field)<br/>data_size, channels"]
        MATH["(value) +|- * / & (value)<br/>@0x10 * 2 + 0x20"]
    end
    
    subgraph "Parse Flow"
        READ_LINE["text_reader_get_line()"]
        SCAN["sscanf(key, val)"]
        KEYVAL["parse_keyval(key, val)"]
        
        PARSE_NUM["parse_num()<br/>Evaluate expression"]
        
        subgraph "Expression Evaluation"
            CHECK_OFFSET{"Contains '@'?"}
            READ_FILE["read_uXX()<br/>from STREAMFILE"]
            CHECK_FIELD{"Field reference?"}
            GET_FIELD["Retrieve from<br/>txth_header"]
            APPLY_MATH["Apply operators<br/>(*/+-&)"]
        end
        
        STORE["Store in<br/>txth_header field"]
    end
    
    SYNTAX --> READ_LINE
    READ_LINE --> SCAN
    SCAN --> KEYVAL
    KEYVAL --> PARSE_NUM
    
    PARSE_NUM --> CHECK_OFFSET
    CHECK_OFFSET -->|Yes| READ_FILE
    CHECK_OFFSET -->|No| CHECK_FIELD
    READ_FILE --> APPLY_MATH
    CHECK_FIELD -->|Yes| GET_FIELD
    CHECK_FIELD -->|No| APPLY_MATH
    GET_FIELD --> APPLY_MATH
    APPLY_MATH --> STORE
    
    NUMBER -.example.-> PARSE_NUM
    OFFSET -.example.-> READ_FILE
    FIELD -.example.-> GET_FIELD
    MATH -.example.-> APPLY_MATH
```

Sources: [doc/TXTH.md:57-73]()

### Chunk Deinterleaving

TXTH provides transparent chunk deinterleaving through custom STREAMFILE wrappers, allowing parsers to work with "clean" sequential data even when the physical file has complex interleaving. For details, see [TXTH External Formats](#5.1).

```mermaid
graph TB
    subgraph "Physical File Layout"
        PHYS["chunk 0: header | data ch1 | data ch2 | data ch3<br/>chunk 1: header | data ch1 | data ch2 | data ch3<br/>chunk 2: header | data ch1 | data ch2 | data ch3"]
    end
    
    subgraph "TXTH Chunk Config"
        CFG["chunk_count = 3<br/>chunk_number = 2 (select ch2)<br/>chunk_start = 0x00<br/>chunk_size = 0x1000<br/>chunk_header_size = 0x100<br/>chunk_data_size = 0x300"]
    end
    
    subgraph "txth_io_config_data"
        CONFIG["chunk_start: uint32_t<br/>chunk_size: uint32_t<br/>chunk_count: int<br/>chunk_number: int<br/>chunk_header_size: uint32_t<br/>chunk_data_size: uint32_t"]
    end
    
    subgraph "setup_txth_streamfile()"
        WRAPPER["open_io_streamfile()"]
        
        subgraph "txth_io_data State"
            STATE["logical_offset: uint32_t<br/>physical_offset: uint32_t<br/>block_size: uint32_t<br/>skip_size: uint32_t<br/>data_size: uint32_t"]
        end
        
        READ["txth_io_read()<br/>Maps logical → physical"]
        SIZE["txth_io_size()<br/>Returns logical size"]
    end
    
    subgraph "Logical View for Decoder"
        LOGICAL["Sequential data from ch2 only:<br/>chunk 0 data | chunk 1 data | chunk 2 data"]
    end
    
    PHYS --> CFG
    CFG --> CONFIG
    CONFIG --> WRAPPER
    WRAPPER --> STATE
    STATE --> READ
    STATE --> SIZE
    READ --> LOGICAL
    SIZE --> LOGICAL
```

Sources: [src/meta/txth_streamfile.h:7-22](), [src/meta/txth_streamfile.h:40-148](), [src/meta/txth_streamfile.h:165-184]()

### Subfile Handling

TXTH can extract and parse embedded files, creating a VGMSTREAM from a subsection of the base file. This is useful for container formats or files with embedded streams. For details, see [TXTH External Formats](#5.1).

```mermaid
graph TB
    subgraph "Subfile Mode"
        DETECT["subfile_set = true<br/>(any subfile field set)"]
        
        EXTRACT["init_subfile()"]
        
        CONFIG["subfile_offset: uint32_t<br/>subfile_size: uint32_t<br/>subfile_extension[16]: char"]
        
        SETUP["setup_subfile_streamfile()<br/>Create virtual file"]
        
        FAKE_EXT["Set .subfile_txth.(ext)<br/>Prevent infinite loop"]
        
        RECURSE["init_vgmstream_from_STREAMFILE()<br/>Parse as new file"]
        
        APPLY_OVERRIDES["Apply TXTH overrides<br/>sample_rate, num_samples, loops"]
    end
    
    DETECT --> EXTRACT
    EXTRACT --> CONFIG
    CONFIG --> SETUP
    SETUP --> FAKE_EXT
    FAKE_EXT --> RECURSE
    RECURSE --> APPLY_OVERRIDES
    
    APPLY_OVERRIDES --> RESULT["Final VGMSTREAM<br/>with subfile decoded"]
    
    NOTE["Note: Prevents recursion<br/>by detecting .subfile_txth<br/>extension pattern"]
    
    FAKE_EXT -.prevents.-> NOTE
```

Sources: [src/meta/txth.c:146-150](), [src/meta/txth.c:191-191]()

## TXTP: Playlist and Configuration System

TXTP (Text Playlist) allows users to combine multiple audio files with sophisticated arrangements and apply playback modifications. Unlike TXTH which defines format parsing, TXTP operates on already-playable files. For details, see [TXTP Playlists](#5.2).

### Architecture

```mermaid
graph TB
    subgraph "TXTP File Structure"
        TXTP_FILE[".txtp File"]
        
        FILE_LIST["File List:<br/>file1.adx<br/>file2.adx<br/>..."]
        
        MODE_CMD["mode = segments|layers|mixed"]
        
        GLOBAL_CMD["Global Commands:<br/>commands = #E #l2.0<br/>loop_start_segment = 2"]
        
        INLINE_CMD["Inline Commands:<br/>file.adx #s2 #C1,2<br/>file.adx #I 10.0"]
    end
    
    subgraph "Parsing Phase"
        PARSE["txtp_parse()"]
        
        READ_ENTRIES["Read file entries<br/>+ commands"]
        
        INIT_FILES["init_vgmstream()<br/>for each entry"]
        
        BUILD_STRUCT["Build txtp_header_t:<br/>vgmstream[]: VGMSTREAM*<br/>entry[]: txtp_entry_t<br/>group[]: txtp_group_t"]
    end
    
    subgraph "Processing Phase"
        PROCESS["txtp_process()"]
        
        APPLY_GROUPS["Apply group config<br/>Segments/Layers/Random"]
        
        APPLY_MIXING["Apply mixing commands<br/>Channel operations"]
        
        APPLY_PLAYCONFIG["Apply play config<br/>Loops/fades/padding"]
        
        COMBINE["Combine into<br/>final VGMSTREAM"]
    end
    
    TXTP_FILE --> FILE_LIST
    TXTP_FILE --> MODE_CMD
    TXTP_FILE --> GLOBAL_CMD
    TXTP_FILE --> INLINE_CMD
    
    FILE_LIST --> PARSE
    MODE_CMD --> PARSE
    GLOBAL_CMD --> PARSE
    INLINE_CMD --> PARSE
    
    PARSE --> READ_ENTRIES
    READ_ENTRIES --> INIT_FILES
    INIT_FILES --> BUILD_STRUCT
    
    BUILD_STRUCT --> PROCESS
    PROCESS --> APPLY_GROUPS
    APPLY_GROUPS --> APPLY_MIXING
    APPLY_MIXING --> APPLY_PLAYCONFIG
    APPLY_PLAYCONFIG --> COMBINE
    
    COMBINE --> FINAL["Final VGMSTREAM<br/>Ready for playback"]
```

Sources: [src/meta/txtp.c:6-49](), [doc/TXTP.md:68-91](), [doc/TXTP.md:262-453]()

### Mode Types

TXTP supports three primary modes for combining files, each serving different use cases. For details, see [TXTP Playlists](#5.2).

```mermaid
graph TB
    subgraph "Segments Mode"
        SEG_DESC["Play files sequentially<br/>intro.adx → loop.adx"]
        SEG_FILES["file1: 0s───10s<br/>file2: ────────10s───40s<br/>file3: ──────────────────40s──50s"]
        SEG_RESULT["Result: 50s total<br/>Can set loop points<br/>across segments"]
    end
    
    subgraph "Layers Mode"
        LAY_DESC["Play files simultaneously<br/>melody.hca + vocals.hca"]
        LAY_FILES["file1 (2ch): L1 R1 ────────────<br/>file2 (2ch): L2 R2 ────────────<br/>file3 (1ch): M  ───────────────"]
        LAY_RESULT["Result: 5ch total<br/>(2+2+1)<br/>Additive channels"]
    end
    
    subgraph "Mixed Mode (Groups)"
        MIX_DESC["Complex arrangements<br/>using group markers"]
        
        subgraph "Group Example"
            G1["intro.adx"]
            G2A["loop_bgm.adx"]
            G2B["loop_vocal.adx"]
            G2["group = -L2<br/>(layer prev 2)"]
            GFINAL["group = -S2<br/>(segment prev 2 groups)"]
        end
        
        MIX_RESULT["Result: intro(2ch)<br/>then loop_bgm+vocal(4ch)<br/>Nested structure"]
    end
    
    SEG_DESC --> SEG_FILES
    SEG_FILES --> SEG_RESULT
    
    LAY_DESC --> LAY_FILES
    LAY_FILES --> LAY_RESULT
    
    MIX_DESC --> G1
    G1 --> G2A
    G1 --> G2B
    G2A --> G2
    G2B --> G2
    G2 --> GFINAL
    GFINAL --> MIX_RESULT
```

Sources: [doc/TXTP.md:93-138](), [doc/TXTP.md:140-174](), [doc/TXTP.md:176-235]()

### Commands System

TXTP commands modify individual files or the final output. Commands are parsed and stored in configuration structures, then applied during processing. For details, see [TXTP Playlists](#5.2).

```mermaid
graph LR
    subgraph "Command Categories"
        SUBSONG["Subsong Selection<br/>#(number), #s12<br/>#1~5 (range)"]
        
        CHANNEL["Channel Masking<br/>#C1,2 (keep)<br/>#c3,4 (mute)"]
        
        PLAYMOD["Play Modifiers<br/>#L (loop forever)<br/>#i (ignore loops)<br/>#E (force loops)<br/>#F (ignore fade)"]
        
        PLAYPROC["Play Processing<br/>#l(loops) - loop count<br/>#b(time) - body time<br/>#f(time) - fade time<br/>#d(time) - fade delay<br/>#p/#P - padding<br/>#r/#R - trimming"]
        
        INSTALL["Install Loops<br/>#I(start) [end]<br/>10.0 or 0xN samples"]
        
        ANCHOR["Loop Anchors<br/>#a (loop start)<br/>#A (loop end)<br/>#@loop aliases"]
        
        SAMPLERATE["Force Sample Rate<br/>#h(rate)<br/>#h22050"]
        
        MIXING["Channel Mixing<br/>#m(ops)<br/>1-2 (swap)<br/>1+2*0.5 (mix)<br/>1u/1d (up/down)<br/>1{...} (fade)"]
        
        MACRO["Macros<br/>#@volume N<br/>#@track (chs)<br/>#@layer-v/e/b<br/>#@crosstrack N<br/>#@downmix"]
    end
    
    subgraph "Command Storage"
        ENTRY["txtp_entry_t<br/>per-file config"]
        
        PLAYCONFIG["play_config_t<br/>loop_count<br/>fade_time<br/>pad_begin/end<br/>trim_begin/end"]
        
        MIXING_DATA["txtp_mix_data_t[]<br/>channel operations"]
        
        GROUP["txtp_group_t<br/>grouping config"]
    end
    
    SUBSONG --> ENTRY
    CHANNEL --> ENTRY
    PLAYMOD --> PLAYCONFIG
    PLAYPROC --> PLAYCONFIG
    INSTALL --> ENTRY
    ANCHOR --> ENTRY
    SAMPLERATE --> ENTRY
    MIXING --> MIXING_DATA
    MACRO --> MIXING_DATA
    
    ENTRY --> APPLY["Applied during<br/>txtp_process()"]
    PLAYCONFIG --> APPLY
    MIXING_DATA --> APPLY
    GROUP --> APPLY
```

Sources: [doc/TXTP.md:262-453](), [src/meta/txtp.c:114-128]()

### Configuration Propagation

TXTP supports both per-file and global configuration, with a clear precedence hierarchy. For details, see [TXTP Playlists](#5.2).

```mermaid
graph TB
    subgraph "Configuration Sources"
        INLINE["Inline File Commands<br/>file.adx #l2.0 #f5.0"]
        GLOBAL["Global Commands<br/>commands = #E"]
        DEFAULT["Plugin Defaults<br/>From player settings"]
    end
    
    subgraph "Configuration Merging"
        MERGE["txtp_copy_config()"]
        
        PRECEDENCE["Priority Order:<br/>1. TXTP inline (highest)<br/>2. TXTP global<br/>3. Plugin defaults (lowest)"]
        
        OVERRIDE["Only set fields<br/>override previous:<br/>loop_count_set<br/>fade_time_set<br/>etc."]
    end
    
    subgraph "Application Timing"
        PER_FILE["Per-file config<br/>Applied during init"]
        
        POST_COMBINE["Global config<br/>Applied after<br/>segment/layer combine"]
    end
    
    INLINE --> MERGE
    GLOBAL --> MERGE
    DEFAULT --> MERGE
    
    MERGE --> PRECEDENCE
    PRECEDENCE --> OVERRIDE
    
    OVERRIDE --> PER_FILE
    OVERRIDE --> POST_COMBINE
    
    PER_FILE --> RESULT["Final VGMSTREAM<br/>with merged config"]
    POST_COMBINE --> RESULT
```

Sources: [src/meta/txtp.c:89-112](), [doc/TXTP.md:319-363](), [doc/TXTP.md:716-743]()

### Mini-TXTP

Mini-TXTP is a convenience feature where the filename itself encodes commands, eliminating the need for file contents. For details, see [TXTP Playlists](#5.2).

```mermaid
graph LR
    subgraph "Mini-TXTP"
        FILENAME["bgm.sxd2#12#v0.5.txtp"]
        
        PARSE_NAME["Parse filename<br/>before .txtp"]
        
        EXTRACT["file: bgm.sxd2<br/>commands: #12 #v0.5"]
        
        EMPTY_FILE["File size = 0<br/>or commands inside"]
        
        PROCESS["Process as<br/>regular TXTP"]
    end
    
    FILENAME --> PARSE_NAME
    PARSE_NAME --> EXTRACT
    EXTRACT --> EMPTY_FILE
    EMPTY_FILE --> PROCESS
    
    PROCESS --> RESULT["Play bgm.sxd2<br/>subsong 12<br/>at 50% volume"]
    
    NOTE["Useful for quick configs<br/>without creating file contents"]
    PROCESS -.-> NOTE
```

Sources: [doc/TXTP.md:64-65](), [src/meta/txtp.c:25-26]()

## Implementation Details

### Integration with Format Detection

Both TXTH and TXTP participate in vgmstream's standard format detection mechanism but with different priorities:

```mermaid
graph TB
    INIT["init_vgmstream_from_STREAMFILE()"]
    
    DETECT["detect_vgmstream_format()"]
    
    ARRAY["init_vgmstream_functions[]"]
    
    PRIORITY["Priority in array:<br/>...<br/>Native parsers (higher)<br/>...<br/>init_vgmstream_txth<br/>...<br/>init_vgmstream_txtp<br/>..."]
    
    TXTH_CHECK["TXTH Check:<br/>1. Extension = .txth?<br/>2. Companion .txth exists?"]
    
    TXTP_CHECK["TXTP Check:<br/>Extension = .txtp?"]
    
    NATIVE_SUCCESS["Native parser<br/>recognizes format"]
    
    TXTH_SUCCESS["TXTH parses<br/>successfully"]
    
    TXTP_SUCCESS["TXTP parses<br/>successfully"]
    
    INIT --> DETECT
    DETECT --> ARRAY
    ARRAY --> PRIORITY
    
    PRIORITY --> NATIVE_SUCCESS
    NATIVE_SUCCESS -.fails or not found.-> TXTH_CHECK
    TXTH_CHECK -.yes.-> TXTH_SUCCESS
    TXTH_CHECK -.no.-> TXTP_CHECK
    TXTP_CHECK -.yes.-> TXTP_SUCCESS
    
    NATIVE_SUCCESS --> VGMSTREAM_OUT["Return VGMSTREAM"]
    TXTH_SUCCESS --> VGMSTREAM_OUT
    TXTP_SUCCESS --> VGMSTREAM_OUT
```

Sources: [src/meta/txth.c:206-218](), [src/meta/txtp.c:23-24](), [doc/TXTH.md:42-47]()

### STREAMFILE Management

Both systems carefully manage STREAMFILE lifetimes to support complex file arrangements:

```mermaid
graph TB
    subgraph "TXTH STREAMFILE Lifecycle"
        TXTH_INIT["init_vgmstream_txth()"]
        
        TXTH_SF["Incoming STREAMFILE<br/>(base file)"]
        
        TXTH_TEXT["sf_text: STREAMFILE*<br/>(txth file)<br/>sf_text_opened: bool"]
        
        TXTH_HEAD["sf_head: STREAMFILE*<br/>(header file)<br/>sf_head_opened: bool"]
        
        TXTH_BODY["sf_body: STREAMFILE*<br/>(data file)<br/>sf_body_opened: bool"]
        
        TXTH_WRAP["Optional wrappers:<br/>- setup_txth_streamfile()<br/>- open_clamp_streamfile()<br/>- open_io_streamfile()"]
        
        TXTH_ASSIGN["Assign to VGMSTREAM:<br/>vgmstream_open_stream()"]
        
        TXTH_CLEAN["clean_txth()<br/>Close owned STREAMFILEs"]
    end
    
    subgraph "TXTP STREAMFILE Lifecycle"
        TXTP_INIT["init_vgmstream_txtp()"]
        
        TXTP_PARSE["txtp_parse()<br/>Open each file entry"]
        
        TXTP_MULTI["Multiple VGMSTREAMs<br/>Each has own STREAMFILE"]
        
        TXTP_COMBINE["Combine via<br/>segmented/layered layout"]
        
        TXTP_CLOSE["Close child VGMSTREAMs<br/>in txtp_clean()"]
    end
    
    TXTH_INIT --> TXTH_SF
    TXTH_SF --> TXTH_TEXT
    TXTH_SF --> TXTH_HEAD
    TXTH_SF --> TXTH_BODY
    
    TXTH_TEXT --> TXTH_WRAP
    TXTH_HEAD --> TXTH_WRAP
    TXTH_BODY --> TXTH_WRAP
    
    TXTH_WRAP --> TXTH_ASSIGN
    TXTH_ASSIGN -.on success.-> TXTH_CLEAN
    TXTH_ASSIGN -.on failure.-> TXTH_CLEAN
    
    TXTP_INIT --> TXTP_PARSE
    TXTP_PARSE --> TXTP_MULTI
    TXTP_MULTI --> TXTP_COMBINE
    TXTP_COMBINE -.on cleanup.-> TXTP_CLOSE
```

Sources: [src/meta/txth.c:175-187](), [src/meta/txth.c:193-193](), [src/meta/txtp.c:52-65]()

## Comparison and Use Cases

### When to Use Each System

| Scenario | Recommended System | Rationale |
|----------|-------------------|-----------|
| Unknown/headerless format | TXTH | Defines how to parse binary data |
| Format with encryption | TXTH (with subfile) | Can decrypt then pass to native parser |
| Segmented tracks (intro+loop) | TXTP (segments mode) | Combines separate files sequentially |
| Layered audio (bgm+vocals) | TXTP (layers mode) | Combines separate files simultaneously |
| Subsong selection | TXTP (with #s command) | Simpler than creating TXTH for each |
| Custom loop points | TXTP (with #I command) | Non-destructive metadata override |
| Channel extraction | TXTP (with #C command) | Extract specific channels from multi-channel |
| Volume/mixing adjustments | TXTP (with #m or #@macros) | Runtime mixing without re-encoding |
| Complex arrangements | TXTP (mixed mode with groups) | Nested segments and layers |

Sources: [doc/TXTH.md:36-47](), [doc/TXTP.md:7-66]()

### Feature Matrix

| Feature | TXTH | TXTP |
|---------|------|------|
| **Primary Purpose** | Format definition | Playback configuration |
| **Input Requirements** | Single file (may reference others) | One or more playable files |
| **Codec Definition** | Yes (60+ codecs) | No (uses existing) |
| **Layout Support** | All types (via config) | Segments/Layers only |
| **Subsong Support** | Define subsong structure | Select subsong from existing |
| **Loop Installation** | Define from header fields | Override with #I command |
| **Channel Configuration** | Define channel count | Mask/remix channels |
| **File Combination** | Via subfile (limited) | Primary feature (segments/layers) |
| **Mathematical Expressions** | Yes (value resolution) | Limited (time/sample conversion) |
| **Encryption Handling** | Can define decrypt via IO | No |
| **Dynamic Values** | Yes (read from offsets) | No (static commands) |
| **Text Parsing Complexity** | High (mini-language) | Medium (command-based) |

Sources: [doc/TXTH.md:50-555](), [doc/TXTP.md:68-855](), [src/meta/txth.c:27-76](), [src/meta/genh.c:9-38]() (deprecated alternative)

### Example Workflows

**TXTH Workflow: Adding Support for Custom Format**

```mermaid
graph TB
    START["Unknown format:<br/>game_bgm.dat"]
    
    ANALYZE["Analyze binary:<br/>- offset 0x00: codec id<br/>- offset 0x10: sample rate<br/>- offset 0x14: channels<br/>- offset 0x20: data start"]
    
    CREATE["Create .dat.txth:<br/>codec = @0x00<br/>sample_rate = @0x10<br/>channels = @0x14<br/>start_offset = @0x20<br/>num_samples = data_size"]
    
    TEST["Test playback:<br/>vgmstream-cli game_bgm.dat"]
    
    REFINE["Refine:<br/>- Add loop points<br/>- Set interleave<br/>- Configure codec mode"]
    
    DEPLOY["Deploy:<br/>Share .dat.txth<br/>for all game files"]
    
    START --> ANALYZE
    ANALYZE --> CREATE
    CREATE --> TEST
    TEST --> REFINE
    REFINE --> TEST
    TEST --> DEPLOY
```

**TXTP Workflow: Creating Complex Arrangement**

```mermaid
graph TB
    START["Goal: Dynamic battle music<br/>intro → calm loop ↔ intense loop"]
    
    FILES["Available files:<br/>battle_intro.adx<br/>battle_calm.adx<br/>battle_intense.adx"]
    
    CREATE["Create battle.txtp:<br/>battle_intro.adx<br/>battle_calm.adx<br/>battle_intense.adx<br/>loop_start_segment = 2"]
    
    ENHANCE["Add commands:<br/>commands = #l 3.0 #f 5.0<br/>(3 loops, 5s fade)"]
    
    TEST["Test in player:<br/>Check transitions"]
    
    VARIANT["Create variant:<br/>battle_intense_only.txtp:<br/>battle_intro.adx<br/>battle_intense.adx<br/>loop_mode = auto"]
    
    START --> FILES
    FILES --> CREATE
    CREATE --> ENHANCE
    ENHANCE --> TEST
    TEST --> VARIANT
```

Sources: [doc/TXTH.md:12-37](), [doc/TXTP.md:7-66]()

## Advanced Features

### Name Tables (TXTH)

TXTH supports external name tables for mapping filenames to values, useful for games with header files separated from data. For details, see [TXTH External Formats](#5.1).

```mermaid
graph LR
    subgraph "Name Table System"
        TXTH["main.txth:<br/>name_table = .names.txt<br/>start_offset = name_value1<br/>data_size = name_value2"]
        
        NAMES[".names.txt:<br/>bgm001.dat: 0x1000, 0x5000<br/>bgm002.dat: 0x6000, 0x3000<br/>bgm*.dat: 0x0000, 0x2000"]
        
        FILES["bgm001.dat<br/>bgm002.dat<br/>bgm999.dat"]
        
        LOOKUP["Filename lookup:<br/>bgm001.dat → values[0]=0x1000, values[1]=0x5000<br/>bgm999.dat → wildcard match → 0x0000, 0x2000"]
        
        APPLY["Apply to parsing:<br/>start_offset = 0x1000<br/>data_size = 0x5000"]
    end
    
    TXTH --> NAMES
    FILES --> LOOKUP
    NAMES --> LOOKUP
    LOOKUP --> APPLY
```

Sources: [src/meta/txth.c:170-171]()

### Group System (TXTP)

TXTP groups enable nested arrangements of segments and layers. For details, see [TXTP Playlists](#5.2).

```mermaid
graph TB
    subgraph "Group Syntax"
        SYNTAX["group = (pos)(type)(count)(repeat)>(file)<br/>-: auto position<br/>S/L/R: segments/layers/random<br/>count: number of items<br/>R: repeat flag<br/>>N: select file (for R type)"]
    end
    
    subgraph "Group Example"
        CODE["intro_a.adx<br/>intro_b.adx<br/>group = -R2>1  # random select, pick 1st<br/><br/>main.adx #@loop<br/><br/>outro.adx"]
        
        STRUCTURE["Resulting structure:<br/>Segment 1: intro_a OR intro_b<br/>Segment 2: main (loop anchor)<br/>Segment 3: outro"]
    end
    
    subgraph "Nested Groups"
        NESTED["Layer group:<br/>  bgm_a.adx<br/>  vocal_a.adx<br/>  group = -L2<br/><br/>Layer group:<br/>  bgm_b.adx<br/>  vocal_b.adx<br/>  group = -L2<br/><br/>Segment them:<br/>group = -S2"]
        
        RESULT["Result:<br/>(bgm_a+vocal_a) then (bgm_b+vocal_b)"]
    end
    
    SYNTAX --> CODE
    CODE --> STRUCTURE
    
    SYNTAX --> NESTED
    NESTED --> RESULT
```

Sources: [doc/TXTP.md:857-935](), [doc/TXTP.md:176-235]()

### Mixing Operations (TXTP)

TXTP provides low-level channel mixing operations and high-level macros. For details, see [TXTP Playlists](#5.2).

```mermaid
graph LR
    subgraph "Mixing Operations"
        SWAP["N-M: swap channels<br/>1-2"]
        
        MIX["N+M*(vol): mix M into N<br/>1+2*0.5"]
        
        VOL["N*(vol): adjust volume<br/>1*2.0"]
        
        LIMIT["N=(vol): limit volume<br/>1=0.8"]
        
        UPMIX["Nu: insert channel<br/>3u"]
        
        DOWNMIX["Nd: remove channel<br/>2d"]
        
        DOWNALL["ND: remove N and following<br/>3D"]
        
        FADE["N(type)(pos)(time): fade envelope<br/>1{0:10+0:5 (fade-in)<br/>1}0:30+0:5 (fade-out)"]
    end
    
    subgraph "Macros (High-Level)"
        VOLUME["#@volume N (chs)<br/>Adjust volume for channels"]
        
        TRACK["#@track (chs)<br/>Keep only specified channels"]
        
        LAYER_V["#@layer-v N<br/>Downmix layers for vocals"]
        
        LAYER_E["#@layer-e N<br/>Equal mix for all layers"]
        
        LAYER_B["#@layer-b N<br/>Focus on main layer (bgm)"]
        
        CROSSTRACK["#@crosstrack N<br/>Crossfade between tracks"]
        
        CROSSLAYER["#@crosslayer-v/b/e N<br/>Crossfade between layers"]
        
        DOWNMIX_MACRO["#@downmix<br/>Standard 5.1/7.1 to stereo"]
    end
    
    SWAP --> APPLIED["Applied sequentially<br/>in order specified"]
    MIX --> APPLIED
    VOL --> APPLIED
    LIMIT --> APPLIED
    UPMIX --> APPLIED
    DOWNMIX --> APPLIED
    DOWNALL --> APPLIED
    FADE --> APPLIED
    
    VOLUME --> MACRO_EXPAND["Macro expands to<br/>mixing operations"]
    TRACK --> MACRO_EXPAND
    LAYER_V --> MACRO_EXPAND
    LAYER_E --> MACRO_EXPAND
    LAYER_B --> MACRO_EXPAND
    CROSSTRACK --> MACRO_EXPAND
    CROSSLAYER --> MACRO_EXPAND
    DOWNMIX_MACRO --> MACRO_EXPAND
    
    MACRO_EXPAND --> APPLIED
```

Sources: [doc/TXTP.md:556-626](), [doc/TXTP.md:632-713](), [src/meta/txtp.c:114-128]()

## Relationship to GENH

GENH (Generic Header) is an older binary format that served a similar purpose to TXTH. It is now deprecated in favor of TXTH. For details, see [TXTH External Formats](#5.1).

| Aspect | GENH | TXTH |
|--------|------|------|
| Format | Binary (0x800 byte header) | Text (human-readable) |
| Extensibility | Fixed structure | Flexible key-value |
| Editability | Hex editor required | Plain text editor |
| Advanced Features | Limited | Extensive (chunks, subfiles, etc.) |
| Status | Deprecated | Active development |
| Use Case | Legacy files only | New formats and modifications |

Sources: [src/meta/genh.c:1-49](), [doc/TXTH.md:1-3]()

---

