<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 7 Examples · fetched 2026-11-25 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fvadwav.c](examples/fvadwav.c)
- [include/fvad.h](include/fvad.h)
- [src/fvad.c](src/fvad.c)
- [tests/vad_unittest.c](tests/vad_unittest.c)

</details>



This document provides a detailed walkthrough of example applications that demonstrate real-world usage patterns of the libfvad library. The primary focus is on the `fvadwav` utility, which shows how to integrate libfvad with audio processing pipelines and handle various input/output scenarios.

For basic API usage patterns, see [API Reference](#3). For information about the testing infrastructure that also contains usage examples, see [Testing](#6).

## Overview

The libfvad repository includes a comprehensive example application called `fvadwav` that demonstrates practical usage of the Voice Activity Detection library. This command-line utility processes WAV audio files and provides voice activity detection results in multiple output formats.

### fvadwav Application Architecture

The `fvadwav` application in [examples/fvadwav.c]() demonstrates a complete integration of libfvad with audio file processing using the libsndfile library.

```mermaid
graph TD
    A[main] --> B["parse_int()"]
    A --> C["fvad_new()"]
    A --> D["Command Line Parsing"]
    A --> E["sf_open() - Input File"]
    A --> F["sf_open() - Output Files"]
    A --> G["process_sf()"]
    
    G --> H["sf_read_double()"]
    G --> I["Audio Format Conversion"]
    G --> J["fvad_process()"]
    G --> K["sf_write_double()"]
    G --> L["Statistics Collection"]
    
    D --> M["fvad_set_mode()"]
    D --> N["fvad_set_sample_rate()"]
    
    A --> O["fvad_free()"]
    A --> P["sf_close()"]
    
    subgraph "libfvad API"
        C
        M
        N
        J
        O
    end
    
    subgraph "libsndfile API"
        E
        F
        H
        K
        P
    end
```

Sources: [examples/fvadwav.c:101-249](), [include/fvad.h:36-90]()

## Command-Line Interface

The `fvadwav` utility provides a comprehensive command-line interface for voice activity detection processing:

### Command-Line Options

| Option | Parameter | Description | Default |
|--------|-----------|-------------|---------|
| `-m` | MODE | VAD operating mode (0-3) | 0 |
| `-f` | DURATION | Frame length in milliseconds (10, 20, 30) | 10 |
| `-o` | FILE | Output file for detected voice frames | None |
| `-n` | FILE | Output file for detected non-voice frames | None |
| `-l` | FILE | List file for per-frame detection results | None |
| `-h` | | Display help and exit | |

### Parameter Validation

The application includes robust parameter validation using the `parse_int()` function:

```mermaid
graph TD
    A["parse_int()"] --> B["strtol()"]
    B --> C{"errno == 0 && *endp == 0"}
    C -->|Yes| D{"val >= min && val <= max"}
    C -->|No| E["Return false"]
    D -->|Yes| F["Set *dest = val"]
    D -->|No| E
    F --> G["Return true"]
    
    H["Mode Validation"] --> I["parse_int(&mode, optarg, 0, 3)"]
    I --> J["fvad_set_mode(vad, mode)"]
    
    K["Frame Length Validation"] --> L["parse_int(&frame_ms, optarg, 10, 30)"]
    L --> M{"frame_ms % 10 == 0"}
    M -->|Yes| N["Accept frame length"]
    M -->|No| O["Reject frame length"]
```

Sources: [examples/fvadwav.c:85-98](), [examples/fvadwav.c:123-135]()

## Core Processing Flow

The main processing logic is implemented in the `process_sf()` function, which demonstrates the complete VAD processing pipeline:

### Audio Processing Pipeline

```mermaid
graph TD
    A["process_sf()"] --> B["Allocate buffers"]
    B --> C["buf0 = malloc(framelen * sizeof(double))"]
    B --> D["buf1 = malloc(framelen * sizeof(int16_t))"]
    
    C --> E["Read Loop"]
    D --> E
    
    E --> F["sf_read_double(infile, buf0, framelen)"]
    F --> G{"Read complete frame?"}
    G -->|Yes| H["Convert double to int16_t"]
    G -->|No| I["End processing"]
    
    H --> J["buf1[i] = buf0[i] * INT16_MAX"]
    J --> K["fvad_process(vad, buf1, framelen)"]
    
    K --> L{"VAD result"}
    L -->|"vadres < 0"| M["Error: VAD processing failed"]
    L -->|"vadres >= 0"| N["vadres = !!vadres"]
    
    N --> O["Write to output files"]
    N --> P["Write to list file"]
    N --> Q["Update statistics"]
    
    O --> R["sf_write_double(outfiles[vadres], buf0, framelen)"]
    P --> S["fprintf(listfile, '%d\n', vadres)"]
    Q --> T["frames[vadres]++"]
    Q --> U["Update segments if changed"]
    
    R --> V["Continue loop"]
    S --> V
    T --> V
    U --> V
    V --> F
    
    I --> W["Print statistics"]
    W --> X["Free buffers"]
```

Sources: [examples/fvadwav.c:21-80](), [examples/fvadwav.c:38-63]()

## API Usage Patterns

The `fvadwav` example demonstrates the complete libfvad API usage pattern:

### Initialization and Configuration

```mermaid
graph TD
    A["Application Start"] --> B["fvad_new()"]
    B --> C{"Instance created?"}
    C -->|No| D["Handle allocation error"]
    C -->|Yes| E["Configuration Phase"]
    
    E --> F["fvad_set_mode(vad, mode)"]
    F --> G{"Mode valid?"}
    G -->|No| H["Invalid mode error"]
    G -->|Yes| I["fvad_set_sample_rate(vad, rate)"]
    
    I --> J{"Sample rate valid?"}
    J -->|No| K["Invalid sample rate error"]
    J -->|Yes| L["Ready for processing"]
    
    L --> M["Processing Loop"]
    M --> N["fvad_process(vad, frame, length)"]
    N --> O{"Return value"}
    O -->|"-1"| P["Invalid frame length"]
    O -->|"0"| Q["Non-voice frame"]
    O -->|"1"| R["Voice frame"]
    
    Q --> S["Continue processing"]
    R --> S
    S --> M
    
    T["Application End"] --> U["fvad_free(vad)"]
```

Sources: [examples/fvadwav.c:114-118](), [examples/fvadwav.c:126-129](), [examples/fvadwav.c:190-193](), [examples/fvadwav.c:246]()

### Frame Processing Details

The example shows proper handling of different frame lengths and sample rates:

```mermaid
graph TD
    A["Audio File Properties"] --> B["in_info.samplerate"]
    A --> C["in_info.channels"]
    
    B --> D["fvad_set_sample_rate(vad, samplerate)"]
    C --> E{"channels == 1"}
    E -->|No| F["Error: Multi-channel not supported"]
    E -->|Yes| G["Calculate frame length"]
    
    G --> H["framelen = samplerate / 1000 * frame_ms"]
    H --> I["Valid combinations"]
    
    I --> J["8kHz: 80, 160, 240 samples"]
    I --> K["16kHz: 160, 320, 480 samples"]
    I --> L["32kHz: 320, 640, 960 samples"]
    I --> M["48kHz: 480, 960, 1440 samples"]
    
    J --> N["fvad_process(vad, frame, framelen)"]
    K --> N
    L --> N
    M --> N
```

Sources: [examples/fvadwav.c:185-193](), [examples/fvadwav.c:224-226](), [include/fvad.h:67-76](), [include/fvad.h:79-90]()

## Error Handling

The example demonstrates comprehensive error handling patterns:

### Error Handling Strategy

| Error Type | Detection Method | Handler Response |
|------------|------------------|-------------------|
| Memory allocation | `malloc()` returns NULL | Print error, goto cleanup |
| File operations | `sf_open()` returns NULL | Print libsndfile error, goto cleanup |
| Invalid parameters | API returns -1 | Print parameter error, goto cleanup |
| VAD processing | `fvad_process()` returns -1 | Print VAD error, goto cleanup |
| Audio format | Channel count != 1 | Print format error, goto cleanup |

### Cleanup Pattern

```mermaid
graph TD
    A["Error Detected"] --> B["Set retval = EXIT_FAILURE"]
    B --> C["goto fail"]
    C --> D["fail: label"]
    D --> E["goto end"]
    E --> F["end: label"]
    
    F --> G["Cleanup Resources"]
    G --> H["if (in_sf) sf_close(in_sf)"]
    G --> I["if (out_sf[i]) sf_close(out_sf[i])"]
    G --> J["if (list_file) fclose(list_file)"]
    G --> K["if (vad) fvad_free(vad)"]
    
    H --> L["return retval"]
    I --> L
    J --> L
    K --> L
    
    M["Success Path"] --> N["success: label"]
    N --> O["retval = EXIT_SUCCESS"]
    O --> E
```

Sources: [examples/fvadwav.c:231-249](), [examples/fvadwav.c:34-36](), [examples/fvadwav.c:45-48]()

## Output Formats and Statistics

The `fvadwav` utility provides multiple output formats for analysis:

### Statistical Output

The application calculates and displays comprehensive statistics:

```mermaid
graph TD
    A["Statistics Collection"] --> B["frames[2] = {0, 0}"]
    A --> C["segments[2] = {0, 0}"]
    
    D["Per-frame Processing"] --> E["frames[vadres]++"]
    D --> F{"prev != vadres"}
    F -->|Yes| G["segments[vadres]++"]
    F -->|No| H["Continue"]
    G --> I["prev = vadres"]
    
    J["Statistics Display"] --> K["Voice detection percentage"]
    J --> L["Voice segments count"]
    J --> M["Average voice segment length"]
    J --> N["Non-voice segments count"]
    J --> O["Average non-voice segment length"]
    
    K --> P["100.0 * frames[1] / (frames[0] + frames[1])"]
    L --> Q["segments[1]"]
    M --> R["frames[1] / segments[1]"]
    N --> S["segments[0]"]
    O --> T["frames[0] / segments[0]"]
```

Sources: [examples/fvadwav.c:28-29](), [examples/fvadwav.c:60-62](), [examples/fvadwav.c:65-72]()

### File Output Options

| Output Type | File Extension | Content | Usage |
|-------------|----------------|---------|-------|
| Voice frames | `.wav` | Audio containing only voice segments | `-o voice.wav` |
| Non-voice frames | `.wav` | Audio containing only non-voice segments | `-n noise.wav` |
| Detection list | `.txt` | Per-frame detection results (0/1) | `-l results.txt` |

Sources: [examples/fvadwav.c:50-58](), [examples/fvadwav.c:137-144]()

## Integration with Audio Libraries

The example demonstrates integration with the libsndfile library for audio I/O:

### Audio Format Handling

```mermaid
graph TD
    A["Input Audio"] --> B["sf_read_double()"]
    B --> C["Double-precision samples"]
    C --> D["Convert to int16_t"]
    D --> E["buf1[i] = buf0[i] * INT16_MAX"]
    
    E --> F["fvad_process(vad, buf1, framelen)"]
    F --> G["VAD Result"]
    
    G --> H["Output Processing"]
    H --> I["sf_write_double(outfiles[vadres], buf0, framelen)"]
    
    J["Output Configuration"] --> K["SF_FORMAT_WAV | SF_FORMAT_PCM_16"]
    K --> L["Single channel"]
    L --> M["Same sample rate as input"]
    
    subgraph "Format Conversion"
        N["libsndfile: double"] --> O["libfvad: int16_t"] 
        O --> P["libsndfile: double"]
    end
```

Sources: [examples/fvadwav.c:38-42](), [examples/fvadwav.c:56-57](), [examples/fvadwav.c:200-204]()

This example application serves as a comprehensive reference for integrating libfvad into real-world audio processing applications, demonstrating proper API usage, error handling, and output generation patterns.

---

