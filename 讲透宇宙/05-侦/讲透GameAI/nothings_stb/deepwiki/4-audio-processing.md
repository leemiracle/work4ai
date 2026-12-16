<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 4 Audio Processing · fetched 2026-11-12 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/stretch_test.c
- deprecated/stretchy_buffer.h
- stb_hexwave.h
- stb_vorbis.c
- tests/test_vorbis.c

</details>



This page documents the audio processing capabilities within the STB libraries. The audio processing components provide solutions for decoding compressed audio files and synthesizing waveforms for sound generation. These lightweight, single-file libraries are designed for easy integration into various applications, from games to audio tools.

For general information about integrating STB libraries into your project, see [Installation and Usage](#1.1).

## Overview

The STB audio processing system consists of two main components: `stb_vorbis.c`, which implements a full-featured Ogg Vorbis audio decoder [stb_vorbis.c:1-2](), and `stb_hexwave.h`, which provides a flexible anti-aliased waveform synthesizer [stb_hexwave.h:1-4]().

### System Architecture

The following diagram illustrates the relationship between the audio libraries and the data flow from sources to output, mapping natural language concepts to their underlying code entities.

```mermaid
graph TD
    subgraph "AudioProcessingArchitecture"
        direction LR
        
        subgraph "stb_vorbis_c" ["stb_vorbis.c"]
            OggDecoder["stb_vorbis decode pipeline"]
            PullAPI["stb_vorbis_decode_memory"]
            PushAPI["Push-data stream API"]
            OggDecoder --> PullAPI
            OggDecoder --> PushAPI
        end
        
        subgraph "stb_hexwave_h" ["stb_hexwave.h"]
            HexWaveStruct["HexWave oscillator struct"]
            InitFunc["hexwave_init"]
            CreateFunc["hexwave_create"]
            GenFunc["hexwave_generate_samples"]
            HexWaveStruct --> InitFunc
            InitFunc --> CreateFunc
            CreateFunc --> GenFunc
        end
        
        AudioSource["Raw .ogg data"] --> OggDecoder
        GenFunc --> AudioOutput["Audio Output"]
        PullAPI --> AudioOutput
    end
```

Sources: [stb_vorbis.c:1-420](), [stb_hexwave.h:1-30]()

## Ogg Vorbis Decoding (stb_vorbis)

`stb_vorbis` is a complete implementation of an Ogg Vorbis decoder in a single C file [stb_vorbis.c:1-2](). It provides a simple API for decoding Ogg Vorbis audio files without external dependencies. 

For deep technical details on the Ogg parsing pipeline, codebooks, floor types, residue decoding, IMDCT, seeking mechanisms, and memory management, see [Ogg Vorbis Decoding (stb_vorbis)](#4.1).

### Features and Limitations

- **Features**: Single-file implementation [stb_vorbis.c:1-2](); Push and Pull APIs [stb_vorbis.c:172-370](); support for decoding to `float` or `short` PCM formats [stb_vorbis.c:314-350](); and seeking capabilities [stb_vorbis.c:55-57]().
- **Limitations**: Floor 0 is unsupported [stb_vorbis.c:16-16](); multiple concatenated Vorbis streams in a single handle are not supported [stb_vorbis.c:18-18](); sample positions are limited to 32-bit [stb_vorbis.c:19-20]().

Sources: [stb_vorbis.c:1-65]()

### Data Structures and API

The primary data structures used to interface with `stb_vorbis` are shown below:

```mermaid
classDiagram
    class stb_vorbis {
        <<handle>>
        +unsigned int sample_rate
        +int channels
    }
    
    class stb_vorbis_info {
        +unsigned int sample_rate
        +int channels
        +unsigned int setup_memory_required
        +unsigned int temp_memory_required
    }
    
    class stb_vorbis_comment {
        +char* vendor
        +int comment_list_length
        +char** comment_list
    }
    
    class stb_vorbis_alloc {
        +char* alloc_buffer
        +int alloc_buffer_length_in_bytes
    }
    
    stb_vorbis ..> stb_vorbis_info : "stb_vorbis_get_info"
    stb_vorbis ..> stb_vorbis_comment : "stb_vorbis_get_comment"
    stb_vorbis_alloc --* stb_vorbis : "custom allocation buffer"
```

Sources: [stb_vorbis.c:118-148](), [stb_vorbis.c:150-153]()

## Waveform Synthesis (stb_hexwave)

`stb_hexwave` is a flexible anti-aliased (bandlimited) digital audio oscillator designed to generate artifact-free morphable digital waveforms [stb_hexwave.h:1-9](). 

For detailed information regarding the oscillator model, implementation macros, and `stretchy_buffer.h` dependencies, see [Waveform Synthesis (stb_hexwave)](#4.2).

### Summary of Usage

The library requires a one-time initialization (`hexwave_init`), creation of oscillator instances (`hexwave_create`), and sample generation (`hexwave_generate_samples`) [stb_hexwave.h:33-58](). Waveforms are constructed from line segments parameterized by `reflect_flag`, `peak_time`, `half_height`, and `zero_wait` [stb_hexwave.h:60-63]().

Sources: [stb_hexwave.h:1-58]()

## Memory and Performance

`stb_vorbis` supports custom allocation via `stb_vorbis_alloc` to avoid runtime calls to `malloc` during playback [stb_vorbis.c:96-122](). Meanwhile, audio utilities and helpers rely on dynamic array constructs such as `stretchy_buffer.h` [deprecated/stretchy_buffer.h:1-24]().

For further details on dynamic arrays and memory utilities, see [Dynamic Arrays and Hash Maps (stb_ds)](#5.1).

Sources: [stb_vorbis.c:96-116](), [deprecated/stretchy_buffer.h:1-34]()

---

