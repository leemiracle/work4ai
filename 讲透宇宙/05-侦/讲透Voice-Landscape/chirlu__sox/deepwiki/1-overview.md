<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [FEATURES.in](FEATURES.in)
- [libsox.3](libsox.3)
- [sox.1](sox.1)
- [soxformat.7](soxformat.7)
- [soxi.1](soxi.1)
- [src/sox.c](src/sox.c)
- [src/vad.c](src/vad.c)

</details>



SoX (Sound eXchange) is a command-line utility and library for manipulating audio data. Often described as the "Swiss Army knife of audio manipulation," SoX provides comprehensive functionality for converting between audio file formats, applying effects, and processing audio data in various ways.

This document provides a technical overview of the SoX codebase structure, its major components, and how they interact to provide audio processing capabilities. For information about command-line usage, see [Command Line Interface](#2); for information about the core library, see [Core Library (libSoX)](#3).

## SoX Architecture

SoX consists of several key components that work together to provide audio processing capabilities:

```mermaid
flowchart TD
    CLI["Command Line Interface (sox.c)"] --> LibSoX["libSoX Core Library"]
    LibSoX --> FormatHandlers["Format Handlers"]
    LibSoX --> Effects["Effects System"]
    LibSoX --> DeviceDrivers["Audio Device Drivers"]
    
    FormatHandlers -->|"Read/Write"| AudioFiles["Audio Files"]
    DeviceDrivers -->|"Input/Output"| AudioHardware["Audio Hardware"]
    
    class CLI,LibSoX,FormatHandlers,Effects,DeviceDrivers,AudioFiles,AudioHardware default
```

Sources: [src/sox.c:24-62](). [libsox.3:70-73]()

### Command Line Interface

The Command Line Interface (CLI) is implemented in `sox.c` and provides the user-facing front-end for SoX. It handles command-line argument parsing, sets up the audio processing chain, and manages input and output files. The CLI also provides helper utilities like `soxi` (for displaying file information), `play` (for audio playback), and `rec` (for recording).

SoX supports several operation modes:
- **sox mode**: General audio conversion and processing
- **play mode**: Audio playback (shortcut for writing to an audio device)
- **rec mode**: Audio recording (shortcut for reading from an audio device)
- **soxi mode**: Audio file information display

Sources: [src/sox.c:96-97](). [sox.1:55-68]()

### Core Library (libSoX)

The core of SoX is libSoX, which provides APIs for audio file handling, signal processing, and effect application. This library can be used by other applications that need audio processing capabilities.

Key features of libSoX:
- File I/O functions for opening, reading, writing, and closing audio files
- Signal processing structures and functions for manipulating audio signals
- Effects chain mechanisms for creating and applying chains of audio effects
- Sample conversion utilities for handling different formats and encodings

Sources: [libsox.3:70-167](). [sox.1:65-68]()

### Format Handlers

Format handlers are responsible for reading and writing different audio file formats. SoX supports numerous formats, from common ones like WAV, MP3, and FLAC to more specialized formats.

```mermaid
classDiagram
    class "sox_format_t" {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +void* priv
        +read()
        +write()
        +seek()
        +close()
    }
    
    class "sox_format_handler_t" {
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
    }
    
    "sox_format_t" --> "sox_format_handler_t" : uses
    
    "sox_format_handler_t" <|-- "WAVHandler"
    "sox_format_handler_t" <|-- "AIFFHandler"
    "sox_format_handler_t" <|-- "FLACHandler"
    "sox_format_handler_t" <|-- "MP3Handler"
    "sox_format_handler_t" <|-- "OggVorbisHandler"
```

Sources: [soxformat.7:33-596](). [libsox.3:219-255]()

### Effects System

The effects system provides a framework for applying transformations to audio data. Effects range from simple transformations like volume adjustment and fading to complex processing like filtering, reverberation, and time-stretching.

```mermaid
classDiagram
    class "sox_effect_handler_t" {
        +char* name
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
        +kill()
    }
    
    class "sox_effects_chain_t" {
        +add_effect()
        +flow_effects()
        +delete_effects_chain()
    }
    
    "sox_effects_chain_t" o-- "sox_effect_t" : contains
    "sox_effect_t" *-- "sox_effect_handler_t" : uses
    
    "sox_effect_handler_t" <|-- "VolumeEffect"
    "sox_effect_handler_t" <|-- "ReverbEffect"
    "sox_effect_handler_t" <|-- "EqualizerEffect"
    "sox_effect_handler_t" <|-- "BiquadFilter"
    "sox_effect_handler_t" <|-- "CompressorEffect"
```

Each effect implements the `sox_effect_handler_t` interface with methods for initialization, processing, and cleanup. Effects are organized into chains, allowing multiple transformations to be applied sequentially.

Sources: [libsox.3:288-326](). [src/vad.c:299-306]()

### Audio Device Drivers

Audio device drivers enable SoX to interact with audio hardware for recording and playback. SoX supports various audio systems:

- ALSA (Advanced Linux Sound Architecture)
- OSS (Open Sound System)
- PulseAudio
- CoreAudio (macOS)
- Windows Audio (waveaudio)

Device drivers abstract the differences between these audio systems, providing a consistent interface for the rest of SoX.

Sources: [soxformat.7:141-156](). [soxformat.7:487-546]()

## Audio Processing Pipeline

The audio processing pipeline describes how audio data flows through SoX from input to output:

```mermaid
flowchart LR
    Input["Input Files"] --> Decode["Format Decoders"]
    Decode --> Combiner["Input Combiner"]
    Combiner --> EffectsChain["Effects Chain"]
    EffectsChain --> Encode["Format Encoders"]
    Encode --> Output["Output File"]
    
    subgraph "Internal Processing"
        direction TB
        InternalFormat["sox_sample_t format (32-bit signed integers)"]
    end
    
    Decode -.-> InternalFormat
    InternalFormat -.-> Encode
```

1. **Input Files**: Audio data is read from one or more input files or from an audio device.
2. **Format Decoders**: The appropriate format handler decodes the audio data from its native format into SoX's internal format (`sox_sample_t` - 32-bit signed integers).
3. **Input Combiner**: If multiple input files are provided, they are combined using the specified method (concatenate, mix, merge, etc.).
4. **Effects Chain**: The audio data passes through a chain of effects, which apply various transformations.
5. **Format Encoders**: The processed audio data is encoded into the desired output format.
6. **Output File**: The encoded audio is written to the output file or played through an audio device.

Sources: [src/sox.c:468-488](). [libsox.3:190-218]()

## File Format Support

SoX supports a wide range of audio file formats, including:

| Category | Formats |
|----------|---------|
| Common Formats | WAV, AIFF, FLAC, MP3, Ogg Vorbis |
| Raw Formats | Raw PCM with various encodings (8/16/24/32-bit signed/unsigned, floating point) |
| Compressed Formats | MP3, FLAC, Ogg Vorbis, AMR, GSM |
| Specialty Formats | SUN AU, Apple CAF, IRCAM SF, HTK, VOC |
| Headerless Formats | Raw data with explicitly specified parameters |

Each format handler implements a consistent interface, enabling SoX to handle different formats uniformly. Format handlers handle details like parsing headers, decoding/encoding samples, and managing file-specific metadata.

Sources: [soxformat.7:58-773](). [FEATURES.in:1-46]()

## Effects System

SoX provides a rich set of audio effects for processing audio data:

| Category | Effects |
|----------|---------|
| Tone/Filter | bandpass, bandreject, bass, equalizer, highpass, lowpass, treble |
| Production | chorus, delay, echo, flanger, phaser, reverb, tremolo |
| Volume/Level | compand, dcshift, fade, gain, norm, vol |
| Editing | pad, silence, splice, trim, vad |
| Mixing | channels, remix, swap |
| Pitch/Tempo | bend, pitch, speed, stretch, tempo |
| Mastering | dither, rate |
| Analysis | spectrogram, stat, stats |

Effects in SoX follow a consistent lifecycle:
1. **getopts**: Parse effect options
2. **start**: Initialize effect state
3. **flow**: Process audio data
4. **drain**: Generate any remaining output
5. **stop**: Clean up resources
6. **kill**: Final cleanup

Sources: [FEATURES.in:48-137](). [libsox.3:288-353]()

## Input File Combining

SoX can combine multiple input files using several methods:

- **concatenate**: Append files sequentially (default for `sox` mode)
- **sequence**: Like concatenate, but closes and reopens output between files (default for `play` mode)
- **mix**: Mix audio data from all input files (with automatic volume balancing)
- **mix-power**: Mix with different volume calculations
- **merge**: Combine channels from multiple files (e.g., two mono files into one stereo file)
- **multiply**: Multiply sample values from corresponding channels

Sources: [sox.1:472-541](). [src/sox.c:101-104]()

## Command Line Usage

SoX uses a consistent command-line syntax:

```
sox [global-options] [format-options] infile1 ... [format-options] outfile [effects]
```

Key features of the command-line interface:
- Global options affect the entire operation
- Format options apply to the file that follows them
- Effects are applied in the order specified
- Special filenames like "-" (stdin/stdout) and audio device names are supported

For playback and recording, simplified commands are available:
- `play` for audio playback
- `rec` for audio recording
- `soxi` for displaying file information

Sources: [sox.1:36-47](). [soxi.1:36-37]()

## Library Usage (libSoX)

Applications can use libSoX directly to implement audio processing functionality:

```mermaid
flowchart LR
    Init["sox_format_init()"] --> OpenRead["sox_open_read()"]
    OpenRead --> Read["sox_read()"]
    Read --> Process["Process Audio"]
    Process --> Write["sox_write()"]
    Write --> OpenWrite["sox_open_write()"]
    OpenWrite --> Close["sox_close()"]
    Close --> Quit["sox_format_quit()"]
```

Key API functions:
- **sox_format_init()**: Initialize the library
- **sox_open_read()**: Open an audio file for reading
- **sox_read()**: Read audio samples
- **sox_open_write()**: Open an audio file for writing
- **sox_write()**: Write audio samples
- **sox_close()**: Close an audio file
- **sox_format_quit()**: Clean up the library

For effects processing, additional API functions are available:
- **sox_create_effects_chain()**: Create an effects chain
- **sox_add_effect()**: Add an effect to the chain
- **sox_flow_effects()**: Process audio through the effects chain
- **sox_delete_effects_chain()**: Clean up the effects chain

Sources: [libsox.3:39-53](). [libsox.3:75-167]()

## Conclusion

SoX provides a powerful and flexible framework for audio manipulation, with comprehensive support for various audio formats and a rich set of processing effects. Its modular architecture allows for easy extension and customization, making it suitable for a wide range of audio processing tasks.

Whether used from the command line or through its library API, SoX offers robust capabilities for converting, combining, and transforming audio data, earning its reputation as the "Swiss Army knife of audio manipulation."

---

