# Page: Overview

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [sox.1](sox.1)
- [src/sox.c](src/sox.c)

</details>



This document describes the command-line interface for SoX (Sound eXchange), focusing on how users interact with the command-line tools, the available options, and the command processing flow. For information about the audio processing pipeline and effects implementation, see [I/O and Effects Processing Pipeline](#3.2).

## Overview

SoX provides three main command-line entry points:

- `sox` - The main program with full functionality
- `play` - A shortcut for `sox <input-files> -d [effects]` (output to audio device)
- `rec` - A shortcut for `sox -d <output-file> [effects]` (input from audio device)

The overall command syntax follows this pattern:

```
sox [global-options] [format-options] infile1
    [[format-options] infile2] ... [format-options] outfile
    [effect [effect-options]] ...
```

Sources: [src/sox.c:35-39]()

## Command Line Structure

The SoX command line can be broken down into several distinct sections:

```mermaid
flowchart LR
    A["Global Options"] --> B["Input Files"]
    B --> C["Output File"]
    C --> D["Effects Chain"]
    
    subgraph "Input Files"
    B1["Format Options"] --> B2["File 1"]
    B3["Format Options"] --> B4["File 2"]
    end
    
    subgraph "Output File"
    C1["Format Options"] --> C2["Output Filename"]
    end
    
    subgraph "Effects Chain"
    D1["Effect 1"] --> D2["Effect 2"]
    D2 --> D3["..."]
    end
```

Sources: [src/sox.c:35-46]()

### Global Options

Global options affect the overall behavior of SoX and must appear before any filenames. Examples include verbosity control (`-V`), buffer size (`--buffer`), and combine methods (`--combine`).

### File Format Options

Format options specify characteristics of audio files such as:
- Sample rate (`-r`, `--rate`)
- Number of channels (`-c`, `--channels`)
- Bit depth (`-b`, `--bits`)
- Encoding (`-e`, `--encoding`)
- File type (`-t`, `--type`)

Format options only apply to the file that immediately follows them on the command line.

### Effects Chain

Effects are applied in the order specified. Each effect may have its own parameters.

## Command Processing Flow

```mermaid
flowchart TD
    A["Parse Command Line"] --> B["Determine File Formats"]
    B --> C["Open Input Files"]
    C --> D["Create Effects Chain"]
    D --> E["Process Audio"]
    E --> F["Write Output"]
    
    A -->|"Play"| G["Set Output to\nAudio Device"]
    A -->|"Rec"| H["Set Input from\nAudio Device"]
    
    subgraph "Command Line Processing"
        A
        I["Handle Global Options"]
        J["Parse Input Files"]
        K["Parse Output Files"]
        L["Parse Effects"]
        A --> I --> J --> K --> L
    end
    
    subgraph "Audio Processing"
        C
        D
        E
        F
    end
```

Sources: [src/sox.c:1705-1792]()

## Internal Implementation Details

The SoX command-line processing is handled primarily by the following key components:

```mermaid
classDiagram
    class "Command Line Parser" {
        +lsx_getopt_t optstate
        +parse_options()
        +parse_effects()
    }
    
    class "File Handler" {
        +file_t* files[]
        +open_input_file()
        +open_output_file()
    }
    
    class "Effects System" {
        +sox_effects_chain_t* effects_chain
        +create_user_effects()
        +add_effects()
    }
    
    class "Audio Processor" {
        +process()
        +sox_flow_effects()
    }
    
    "Command Line Parser" --> "File Handler" : configures
    "Command Line Parser" --> "Effects System" : configures
    "File Handler" --> "Audio Processor" : provides I/O
    "Effects System" --> "Audio Processor" : provides effects chain
```

Sources: [src/sox.c:91-187](), [src/sox.c:993-1025](), [src/sox.c:1035-1117](), [src/sox.c:1705-1792]()

## Global Options

SoX provides numerous global options that modify the program's overall behavior:

| Option | Description |
|--------|-------------|
| `--buffer BYTES` | Set the size of processing buffers |
| `--combine METHOD` | Select input file combining method (concatenate, mix, merge, etc.) |
| `-G, --guard` | Use gain to avoid clipping |
| `-S, --show-progress` | Display progress while processing |
| `-q, --no-show-progress` | Run in quiet mode |
| `-V[level]` | Set verbosity level (higher value = more verbose) |
| `--norm[=dB-level]` | Apply normalization |
| `--temp DIRECTORY` | Specify location for temporary files |

Sources: [src/sox.c:774-1058]()

### Environment Variables

SoX behavior can also be controlled through environment variables:

- `SOX_OPTS` - Default global options
- `AUDIODRIVER` - Select audio driver (ALSA, OSS, etc.)
- `AUDIODEV` - Select audio device

## Input File Handling

SoX can handle multiple input files in various ways:

| Combine Method | Description |
|----------------|-------------|
| `concatenate` (default for `sox`) | Link input files sequentially |
| `sequence` (default for `play`) | Like concatenate but closes/reopens output between files |
| `mix` | Mix multiple inputs with equal weighting |
| `mix-power` | Mix with power-based weighting |
| `merge` | Combine channels from multiple files |
| `multiply` | Multiply sample values |

Input file behavior is implemented in the `combiner_start`, `combiner_drain`, and `combiner_stop` functions.

Sources: [src/sox.c:472-615]()

## Special Filenames

SoX supports several special filename constructs:

| Filename | Description |
|----------|-------------|
| `-` | Standard input (stdin) or output (stdout) |
| `-d, --default-device` | Default audio device |
| `-n, --null` | Null file (silent input or discarded output) |
| `"|program options"` | Use output from another program as input |
| `"wildcard-filename"` | Filename globbing performed by SoX |
| `-p, --sox-pipe` | Use as pipe to another SoX command |

Sources: [src/sox.c:630-703]()

## Effects System

The effects system allows applying multiple audio transformations in sequence:

```mermaid
flowchart LR
    I["Input File(s)"] --> CB["Input Combiner"]
    CB --> E1["Effect 1"]
    E1 --> E2["Effect 2"]
    E2 --> E3["..."]
    E3 --> O["Output File"]
    
    subgraph "Effects Chain"
    E1
    E2
    E3
    end
    
    subgraph "User-specified Effects"
    U1["user_efftab[0]"] --> U2["user_efftab[1]"]
    U2 --> U3["..."]
    end
    
    subgraph "Auto-inserted Effects"
    A1["rate"] --> A2["channels"]
    A2 --> A3["dither"]
    end
```

Multiple effect chains can be specified using the `:` separator. Effects are applied sequentially within a chain, and chains are processed one after another.

Sources: [src/sox.c:152-169](), [src/sox.c:1035-1117]()

### Effect Chain Processing

The effects chain is a central concept in SoX processing. The `add_effects` function constructs the effects chain by:

1. Adding the input combiner as the first "effect"
2. Adding user-specified effects
3. Automatically adding necessary effects (rate conversion, channel conversion)
4. Adding the output handler as the last "effect"

Sources: [src/sox.c:1035-1117]()

## Play and Rec Commands

The `play` and `rec` commands are shortcuts for common SoX operations:

- `play` is equivalent to `sox` with `-d` as the output file
- `rec` is equivalent to `sox` with `-d` as the input file

These are determined at startup by examining the program name:

```c
static enum {sox_sox, sox_play, sox_rec, sox_soxi} sox_mode;
```

When SoX is invoked as `play`, it automatically sets the output to the default audio device, shows progress, and applies replay gain to input files.

Sources: [src/sox.c:56-96](), [src/sox.c:246-276]()

## Command Line Parsing

SoX parses the command line in several phases:

1. Global options processing
2. Input file and format options processing
3. Output file and format options processing
4. Effects parsing

Effects are parsed using the `parse_effects` function, which handles both regular effects and pseudo-effects like `newfile` and `restart`.

Sources: [src/sox.c:774-857]()

## Multiple Output Files

SoX can create multiple output files using the `newfile` pseudo-effect:

```
sox input.wav output%1n.wav trim 0 30 : newfile : restart
```

This creates a new output file each time the effects chain completes processing. The `%n` in the filename is replaced with a sequential number.

Sources: [src/sox.c:573-600]()

## Interactive Features

During playback, SoX provides some interactive features:

- Ctrl-C to skip to the next file (when playing multiple files)
- Ctrl-C twice to exit
- On some systems, 'v' and 'V' keys adjust volume

Sources: [src/sox.c:1273-1336]()

## Example Usage

Here are some common command line examples:

1. Convert a file from one format to another:
```
sox input.wav output.mp3
```

2. Apply effects to a file:
```
sox input.wav output.wav bandpass 1000 200 gain -3
```

3. Mix multiple input files:
```
sox -m input1.wav input2.wav output.wav
```

4. Split a file into multiple parts:
```
sox input.wav output%1n.wav trim 0 30 : newfile : trim 0 30
```

5. Play a file with effects:
```
play input.wav rate 48k bass +3
```

Sources: [src/sox.c:35-46](), [src/sox.c:93-148]()

---

# Page: Command Line Options

# Command Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [sox.1](sox.1)
- [src/sox.c](src/sox.c)

</details>



This page documents the command line options available in SoX, the "Swiss Army knife of audio manipulation." Options control various aspects of SoX behavior, from file processing to audio effects. For information about specific audio effects and their options, see [Effects System](#5).

## Option Types and Usage

SoX command line options can be categorized into several types based on when and where they can be used:

```mermaid
flowchart LR
    subgraph "Command Line Structure"
        direction LR
        GO["Global Options"] --> IFO["Input File Options"]
        IFO --> IF["Input File(s)"]
        IF --> FFO["Format Options"]
        FFO --> OF["Output File"]
        OF --> EFF["Effects Chain"]
    end

    style GO fill:#f5f5f5,stroke:#333
    style IFO fill:#f5f5f5,stroke:#333
    style IF fill:#f5f5f5,stroke:#333
    style FFO fill:#f5f5f5,stroke:#333
    style OF fill:#f5f5f5,stroke:#333
    style EFF fill:#f5f5f5,stroke:#333
```

Sources: [src/sox.c:36-46]()

Options generally follow these placement rules:

1. **Global options** can appear anywhere before the first effect
2. **Input file options** must precede the input file they apply to
3. **Output file options** must precede the output file
4. **Format options** can apply to input or output files, preceding the respective file

## Global Options

Global options affect the overall behavior of SoX and may be specified at any point before the first effect.

```mermaid
flowchart TD
    subgraph "Global Options Effects"
        direction TB
        CLI["Command Line Interface"] --> GOpts["Global Options"]
        GOpts --> Buffer["Buffer Size Control"]
        GOpts --> Safety["Safety Controls"]
        GOpts --> Combine["Input Combining Method"]
        GOpts --> Processing["Processing Controls"]
        GOpts --> Info["Information Display"]
        
        Buffer --> IO["Input/Output Processing"]
        Safety --> Overwrite["File Overwrite Protection"]
        Combine --> Method["concatenate/mix/merge/etc."]
        Processing --> Threading["Multi/Single Threaded"]
        Processing --> Dither["Dithering Control"]
        Processing --> Guard["Clipping Protection"]
        Info --> Progress["Progress Display"]
        Info --> Verbosity["Message Detail Level"]
    end
    
    style CLI fill:#f5f5f5,stroke:#333
    style GOpts fill:#f5f5f5,stroke:#333
    style Buffer fill:#f5f5f5,stroke:#333
    style Safety fill:#f5f5f5,stroke:#333
    style Combine fill:#f5f5f5,stroke:#333
    style Processing fill:#f5f5f5,stroke:#333
    style Info fill:#f5f5f5,stroke:#333
    style IO fill:#f5f5f5,stroke:#333
    style Overwrite fill:#f5f5f5,stroke:#333
    style Method fill:#f5f5f5,stroke:#333
    style Threading fill:#f5f5f5,stroke:#333
    style Dither fill:#f5f5f5,stroke:#333
    style Guard fill:#f5f5f5,stroke:#333
    style Progress fill:#f5f5f5,stroke:#333
    style Verbosity fill:#f5f5f5,stroke:#333
```

Sources: [src/sox.c:729-1058]()

### Buffer Control Options

| Option | Description |
|--------|-------------|
| `--buffer BYTES` | Set the size of processing buffers (default 8192) |
| `--input-buffer BYTES` | Set the size of input buffers (overrides `--buffer` for input) |

Large buffer values may cause SoX to become less responsive to termination requests or skipping the current input file.

Sources: [src/sox.c:779-791]()

### File Handling Options

| Option | Description |
|--------|-------------|
| `--clobber` | Overwrite output files without prompting (default) |
| `--no-clobber` | Prompt before overwriting existing files |
| `--temp DIRECTORY` | Specify directory for temporary files |

Sources: [src/sox.c:792-796](), [src/sox.c:883-897](), [src/sox.c:1012-1017]()

### Input Combining Options

| Option | Description |
|--------|-------------|
| `--combine concatenate` | Join multiple input files in sequence |
| `--combine merge` | Combine channels from multiple input files |
| `--combine mix` | Mix multiple input files (scaled to avoid clipping) |
| `--combine mix-power` | Mix with power scaling (~1/√n instead of 1/n) |
| `--combine multiply` | Multiply sample values of corresponding channels |
| `--combine sequence` | Like concatenate, but with output file reopened at each file transition |
| `-m` | Shortcut for `--combine mix` |
| `-M` | Shortcut for `--combine merge` |
| `-T` | Shortcut for `--combine multiply` |

Sources: [src/sox.c:797-808](), [src/sox.c:866-867](), [src/sox.c:1009-1010]()

### Audio Processing Options

| Option | Description |
|--------|-------------|
| `-D`, `--no-dither` | Disable automatic dithering |
| `-G`, `--guard` | Add gain effect to guard against clipping |
| `--multi-threaded` | Process audio channels in parallel where possible |
| `--single-threaded` | Process audio channels sequentially (default) |
| `--norm[=dB-level]` | Normalize audio (with optional target level) |
| `--play-rate-arg ARG` | Set quality option for automatic rate effect during playback |
| `--plot gnuplot|octave|off` | Generate transfer function plots for effects |
| `--replay-gain track|album|off` | Apply replay-gain adjustment to input files |

Sources: [src/sox.c:810-835](), [src/sox.c:872-880](), [src/sox.c:902-924](), [src/sox.c:932-946](), [src/sox.c:960-976]()

### Information Options

| Option | Description |
|--------|-------------|
| `-h`, `--help` | Show version and usage information |
| `--help-effect NAME` | Show help for specific effect(s) |
| `--help-format NAME` | Show information about specific format(s) |
| `-i`, `--info` | Behave as `soxi` (if first parameter) |
| `--magic` | Use libmagic library to help detect audio file types |
| `-q`, `--no-show-progress` | Run in quiet mode |
| `-S`, `--show-progress` | Display file information and processing progress |
| `--version` | Show SoX version number and exit |
| `-V[level]` | Set verbosity level (0-4+) |

Sources: [src/sox.c:849-871](), [src/sox.c:948-958](), [src/sox.c:1019-1057]()

### Special Processing Options

| Option | Description |
|--------|-------------|
| `-R` | Run in "repeatable" mode (fixed timestamps and PRNG seeding) |
| `--effects-file FILENAME` | Load effects and arguments from file |

Sources: [src/sox.c:822-835](), [src/sox.c:952-958]()

## Input File Options

These options apply only to input files and must precede the input filename they modify.

| Option | Description |
|--------|-------------|
| `--ignore-length` | Ignore (incorrect) audio length in file header |
| `-v`, `--volume FACTOR` | Adjust volume of file by linear factor |

Sources: [src/sox.c:1059-1082]()

## Output File Options

These options apply only to output files and must precede the output filename.

| Option | Description |
|--------|-------------|
| `--add-comment TEXT` | Append comment to output file header |
| `--comment TEXT` | Set comment text in output file header |
| `--comment-file FILENAME` | Load comment text from file |
| `-C`, `--compression FACTOR` | Set compression factor for variable-compression formats |

Sources: [src/sox.c:1348-1376]()

## File Format Options

These options can be applied to both input and output files and must precede the filename they modify.

```mermaid
flowchart LR
    subgraph "File Format Options"
        direction LR
        FFO["Format Options"] --> Encoding["Encoding Options"]
        FFO --> Structure["Structure Options"]
        FFO --> Identification["File Identification"]
        FFO --> ByteOrder["Byte Ordering"]
        
        Encoding --> Bits["-b/--bits: Bit Depth"]
        Encoding --> Channels["-c/--channels: Channel Count"]
        Encoding --> EncType["-e/--encoding: Data Encoding"]
        
        Structure --> Rate["-r/--rate: Sample Rate"]
        
        Identification --> Type["-t/--type: Force File Type"]
        Identification --> NoGlob["--no-glob: Disable Wildcards"]
        
        ByteOrder --> Little["-L/--endian little"]
        ByteOrder --> Big["-B/--endian big"]
        ByteOrder --> Swap["-x/--endian swap"]
        ByteOrder --> Nibbles["-N/--reverse-nibbles"]
        ByteOrder --> Bits["-X/--reverse-bits"]
    end
    
    style FFO fill:#f5f5f5,stroke:#333
    style Encoding fill:#f5f5f5,stroke:#333
    style Structure fill:#f5f5f5,stroke:#333
    style Identification fill:#f5f5f5,stroke:#333
    style ByteOrder fill:#f5f5f5,stroke:#333
    style Bits fill:#f5f5f5,stroke:#333
    style Channels fill:#f5f5f5,stroke:#333
    style EncType fill:#f5f5f5,stroke:#333
    style Rate fill:#f5f5f5,stroke:#333
    style Type fill:#f5f5f5,stroke:#333
    style NoGlob fill:#f5f5f5,stroke:#333
    style Little fill:#f5f5f5,stroke:#333
    style Big fill:#f5f5f5,stroke:#333
    style Swap fill:#f5f5f5,stroke:#333
    style Nibbles fill:#f5f5f5,stroke:#333
    style Bits fill:#f5f5f5,stroke:#333
```

Sources: [src/sox.c:1083-1347]()

### Basic Format Options

| Option | Description |
|--------|-------------|
| `-b`, `--bits BITS` | Set number of bits per sample |
| `-c`, `--channels CHANNELS` | Set number of audio channels |
| `-r`, `--rate RATE[k]` | Set sample rate (Hz or kHz if followed by 'k') |
| `-t`, `--type FILE-TYPE` | Specify audio file type |
| `--no-glob` | Disable filename globbing (wildcard matching) |

Sources: [src/sox.c:1089-1281]()

### Encoding Options

| Option | Description |
|--------|-------------|
| `-e`, `--encoding ENCODING` | Set audio encoding type |

Available encoding types:
- `signed-integer`: PCM data as signed integers (common with 16/24-bit)
- `unsigned-integer`: PCM data as unsigned integers (common with 8-bit)
- `floating-point`: PCM data as IEEE 753 floating-point numbers
- `a-law`: International telephony standard logarithmic encoding
- `u-law`/`mu-law`: North American telephony standard logarithmic encoding
- `oki-adpcm`: OKI 4-bit ADPCM format
- `ima-adpcm`: IMA 4-bit ADPCM format
- `ms-adpcm`: Microsoft 4-bit ADPCM format
- `gsm-full-rate`: GSM mobile telephony 13kbps format

Sources: [src/sox.c:1151-1204]()

### Byte Order Options

| Option | Description |
|--------|-------------|
| `-L`, `--endian little` | Use little-endian byte order |
| `-B`, `--endian big` | Use big-endian byte order |
| `-x`, `--endian swap` | Swap byte order from system default |
| `-N`, `--reverse-nibbles` | Reverse nibble order (halves of bytes) |
| `-X`, `--reverse-bits` | Reverse bit order |

Endianness applies only to data encoded as floating-point or as integers of 16+ bits.

Sources: [src/sox.c:1294-1347]()

## Environment Variables

SoX's behavior can be influenced by several environment variables:

| Variable | Description |
|----------|-------------|
| `SOX_OPTS` | Default values for global options |
| `AUDIODRIVER` | Override default audio driver |
| `AUDIODEV` | Override default audio device |

### SOX_OPTS

This variable allows setting default values for SoX's global options. For example:

```
SOX_OPTS="--buffer 20000 --play-rate-arg -hs --temp /mnt/temp"
```

The way to set environment variables varies by system:

- Unix bash: `export SOX_OPTS="-V --no-clobber"`
- Unix csh: `setenv SOX_OPTS "-V --no-clobber"`
- MS-DOS/Windows: `set SOX_OPTS=-V --no-clobber`
- Windows GUI: Control Panel > System > Advanced > Environment Variables
- macOS GUI: See Apple's Technical Q&A QA1067

Sources: [src/sox.c:733-777]()

### AUDIODRIVER and AUDIODEV

`AUDIODRIVER` can be used to override the default audio driver when SoX is built with multiple drivers:

```
set AUDIODRIVER=oss
play ...
```

`AUDIODEV` can override the default audio device:

```
set AUDIODEV=/dev/dsp2
play ...
```

Sources: [src/sox.c:277-306]()

## Option Placement Examples

The following examples demonstrate correct option placement:

```
# Global option, input file option, input file, output file option, output file
sox -V -v 0.8 input.wav --comment "Processed file" output.wav

# Input file format options
sox -t raw -r 44100 -c 2 -b 16 -e signed-integer input.raw output.wav

# Output file format options
sox input.wav -b 24 -e floating-point output.wav

# Effects chain with global options
sox --buffer 32768 input.wav output.wav chorus 0.7 0.9 55 0.4 0.25 2
```

Sources: [src/sox.c:89-188]()

---

# Page: Helper Tools (soxi, play, rec)

# Helper Tools (soxi, play, rec)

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



This document explains the purpose and usage of SoX's helper tools: soxi, play, and rec. These tools provide convenient shortcuts for common audio operations and are implemented as alternative invocation modes of the main SoX executable.

## Overview of Helper Tools

SoX provides simplified command-line tools for three common audio operations:

- **play**: A convenient shortcut for playing audio files
- **rec**: A simplified interface for recording audio
- **soxi**: A tool for displaying audio file metadata

These tools are actually the same executable as the main `sox` program but operate in different modes depending on how they're invoked.

```mermaid
flowchart TD
    subgraph "SoX Command Line Interface"
        sox["sox command"]
        play["play command"]
        rec["rec command"] 
        soxi["soxi command"]
    end
    
    sox -->|"General audio\nprocessing"| audioFiles["Audio Files"]
    play -->|"Audio playback"| audioOut["Audio Output Device"]
    rec -->|"Audio recording"| audioIn["Audio Input Device"]
    soxi -->|"Metadata extraction"| infoDisplay["Audio File Information"]
```

Sources: [src/sox.c:94-97](). [sox.1:57-63]().

## Implementation Architecture

The different modes of operation are determined by analyzing the invocation name (the executable name used to run the program).

```mermaid
flowchart TD
    start["Program Start"]
    checkName["Check executable name (argv[0])"]
    
    setSoxMode["sox_mode = sox_sox\n(Default operation)"]
    setPlayMode["sox_mode = sox_play\n(Audio playback)"]
    setRecMode["sox_mode = sox_rec\n(Audio recording)"]
    setSoxiMode["sox_mode = sox_soxi\n(File info display)"]
    
    processArgs["Process command-line arguments\nbased on mode"]
    executeMode["Execute appropriate functionality"]
    
    start --> checkName
    checkName -->|"contains 'play'"| setPlayMode
    checkName -->|"contains 'rec'"| setRecMode
    checkName -->|"contains 'soxi'"| setSoxiMode
    checkName -->|"otherwise"| setSoxMode
    
    setPlayMode --> processArgs
    setRecMode --> processArgs
    setSoxiMode --> processArgs
    setSoxMode --> processArgs
    
    processArgs --> executeMode
```

Sources: [src/sox.c:94-97]().

## Play Command

The `play` command is a specialized mode of SoX designed specifically for audio playback. It's functionally equivalent to using `sox` with the default audio device as the output file.

### Basic Usage

```
play [options] audiofile [effect [effect-options]]
```

When invoked as `play`, the program automatically sets the output to the default audio device, making it simpler to play audio files compared to the equivalent `sox` command:

```
sox audiofile -d [effect [effect-options]]
```

### How It Works

Under the hood, the `play` command:

1. Sets the `sox_mode` to `sox_play`
2. Automatically directs output to the default audio device
3. Applies the `sequence` combining method by default (useful for playing multiple files)
4. Provides a simplified display of file information during playback

### Example

```
play recording.wav
play -v 0.5 music.mp3 treble +3
play "*.mp3" repeat 1
```

Sources: [src/sox.c:94-97](), [sox.1:41-44](), [sox.1:247-268]().

## Rec Command

The `rec` command provides a simplified interface for recording audio. It's equivalent to using `sox` with the default audio device as the input file.

### Basic Usage

```
rec [options] outputfile [effect [effect-options]]
```

This is functionally equivalent to:

```
sox -d outputfile [effect [effect-options]]
```

### How It Works

The `rec` command:

1. Sets the `sox_mode` to `sox_rec`
2. Automatically selects the default audio device as the input source
3. Uses `concatenate` as the default combining method
4. Processes any effects specified on the command line

### Features

- Built-in peak-level meter for setting recording levels
- Supports all SoX effects, allowing processing during recording
- Can be combined with effects like `silence` for automated recording

### Example

```
rec recording.wav
rec -c 2 stereo.wav trim 0 30
rec voice.wav silence 1 0.1 3% 1 3.0 3%
```

Sources: [src/sox.c:94-97](), [sox.1:45-47](), [sox.1:247-268](), [sox.1:328-336]().

## Soxi Command

The `soxi` command is a specialized tool for displaying audio file metadata without processing the audio data itself.

### Basic Usage

```
soxi [-V[level]] [-T] [single-option] audiofile1...
```

### Available Options

| Option | Description |
|--------|-------------|
| `-t` | Shows detected file-type |
| `-r` | Shows sample-rate |
| `-c` | Shows number of channels |
| `-s` | Shows number of samples |
| `-d` | Shows duration in hours, minutes, seconds |
| `-D` | Shows duration in seconds |
| `-b` | Shows number of bits per sample |
| `-B` | Shows the bitrate averaged over the whole file |
| `-p` | Shows estimated sample precision in bits |
| `-e` | Shows the name of the audio encoding |
| `-a` | Shows file comments (annotations) if available |
| `-T` | When used with multiple files, displays totals across all files |

### Implementation

The `soxi` command works by:

1. Setting the `sox_mode` to `sox_soxi`
2. Parsing command-line options to determine what information to display
3. Opening each audio file and reading only its header
4. Displaying the requested information to standard output

By default, if no specific option is provided, `soxi` shows all available information about the audio file(s).

### Example

```
soxi recording.wav
soxi -d *.mp3
soxi -r -c audiofile.flac
```

Sources: [src/sox.c:94-97](), [soxi.1:36-37](), [soxi.1:48-98]().

## Configuration and Environment Variables

The helper tools respect several environment variables for customizing their behavior:

### Audio Device Selection

```
AUDIODRIVER=oss play music.mp3
AUDIODEV=/dev/dsp2 play music.mp3
```

- `AUDIODRIVER`: Specifies which audio system to use (e.g., "alsa", "oss", "pulseaudio")
- `AUDIODEV`: Specifies which audio device to use within the chosen system

### Play-specific Configuration

The play command can have its resampling quality adjusted:

```
SOX_OPTS="--play-rate-arg -v" play music.mp3
```

The `SOX_OPTS` environment variable can provide default command-line options for all SoX operations.

Sources: [sox.1:283-307](), [sox.1:308-320]().

## Technical Architecture

```mermaid
flowchart TD
    subgraph "Command Handling"
        sox_mode["static enum sox_mode\n(sox_sox, sox_play, sox_rec, sox_soxi)"]
        input_files["files (input files array)"]
        output_files["ofile (output file)"]
        combine_method["combine_method"]
    end
    
    subgraph "Audio Device Interface" 
        alsa["ALSA driver"]
        oss["OSS driver"]
        pulseaudio["PulseAudio driver"]
        coreaudio["CoreAudio driver"]
        waveaudio["Windows Audio driver"]
    end
    
    subgraph "File Processing" 
        file_info["display_file_info()"]
        play_file_info["play_file_info()"]
    end
    
    sox_mode -.-> combine_method
    sox_mode -->|"if sox_play"| default_output["Set output to default audio device"]
    sox_mode -->|"if sox_rec"| default_input["Set input to default audio device"]
    sox_mode -->|"if sox_soxi"| info_only["Process file headers only"]
    
    default_output --> audio_drivers["Select appropriate audio driver"]
    default_input --> audio_drivers
    
    audio_drivers --> alsa
    audio_drivers --> oss
    audio_drivers --> pulseaudio
    audio_drivers --> coreaudio
    audio_drivers --> waveaudio
    
    sox_mode -->|"controls display style"| file_info
    sox_mode -->|"if sox_soxi"| stdout["Output to stdout"]
    sox_mode -->|"if sox_play"| play_file_info
```

Sources: [src/sox.c:94-97](), [src/sox.c:287-354](), [src/sox.c:356-437]().

## Helper Tool Relationships

The relationship between the three helper tools and the main `sox` command is summarized in this table:

| Command | Description | Equivalent to | Default Combiner |
|---------|-------------|---------------|------------------|
| `sox` | General audio processing | - | `concatenate` |
| `play` | Audio playback | `sox infile -d` | `sequence` |
| `rec` | Audio recording | `sox -d outfile` | `concatenate` |
| `soxi` | Display audio file info | - | - |

Sources: [sox.1:56-63](), [sox.1:247-269]().

## Summary

SoX's helper tools provide simplified interfaces to common operations:

- `play` for conveniently playing audio files
- `rec` for easily recording audio from input devices
- `soxi` for quickly displaying audio file metadata

These tools are implemented as different modes of the same executable, with behavior determined by the invocation name. This design allows the tools to share code while providing specialized interfaces for specific tasks.

---

# Page: Core Library (libSoX)

# Core Library (libSoX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/effects.c](src/effects.c)
- [src/effects_i.c](src/effects_i.c)
- [src/formats.c](src/formats.c)
- [src/libsox.c](src/libsox.c)
- [src/libsox_i.c](src/libsox_i.c)
- [src/rate.c](src/rate.c)
- [src/sox.h](src/sox.h)
- [src/sox_i.h](src/sox_i.h)
- [src/spectrogram.c](src/spectrogram.c)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)

</details>



The Core Library (libSoX) is the foundational component of the SoX (Sound eXchange) audio processing system. It provides a comprehensive API for audio manipulation, format conversion, and effects processing. This document covers the architecture, key components, and functionality of libSoX that powers the SoX command-line tool. For information about using the command-line interface, see [Command Line Interface](#2).

## Overview

libSoX serves as the engine behind SoX's audio processing capabilities, providing a unified API for handling various audio formats and applying transformations. It abstracts the complexities of audio file formats, sample encodings, and processing algorithms, offering a consistent interface for audio manipulation.

The library uses a plugin architecture for both format handlers and effects, allowing for easy extension and customization. It maintains a consistent internal representation of audio data using `sox_sample_t` (32-bit signed integer) samples regardless of the source or destination format.

```mermaid
graph TD
    CLI["SoX CLI"] --> LibSoX["libSoX Core Library"]
    Apps["External Applications"] --> LibSoX
    
    LibSoX --> FormatSubsystem["Format Subsystem"]
    LibSoX --> EffectsSubsystem["Effects Subsystem"]
    
    FormatSubsystem --> FormatHandlers["Format Handlers"]
    FormatHandlers --> AudioFiles["Audio Files"]
    
    EffectsSubsystem --> EffectHandlers["Effect Handlers"]
    EffectHandlers --> AudioProcessing["Audio Processing"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class CLI,Apps,LibSoX,FormatSubsystem,EffectsSubsystem,FormatHandlers,EffectHandlers,AudioFiles,AudioProcessing component
```

Sources: [src/sox.h:1-137](), [src/libsox.c:1-34]()

## Core Architecture

libSoX is organized around several key subsystems that work together to provide audio processing capabilities:

```mermaid
classDiagram
    class sox_format_t {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +void* priv
        +read()
        +write()
        +seek()
        +close()
    }
    
    class sox_effect_t {
        +sox_effect_handler_t handler
        +sox_signalinfo_t in_signal
        +sox_signalinfo_t out_signal
        +void* priv
        +int flows
    }
    
    class sox_effects_chain_t {
        +sox_effect_t** effects
        +size_t length
        +sox_encodinginfo_t* in_enc
        +sox_encodinginfo_t* out_enc
    }
    
    class sox_globals_t {
        +unsigned verbosity
        +sox_output_message_handler output_message
        +size_t bufsiz
    }
    
    sox_effects_chain_t o-- sox_effect_t : contains
    sox_effect_t *-- sox_effect_handler_t : uses
    
    sox_format_t --> sox_format_handler_t : uses
```

Sources: [src/sox_i.h:19-94](), [src/effects.c:58-75](), [src/formats.c:304-346]()

### Key Components:

1. **Format Subsystem**: Handles reading and writing of different audio file formats
2. **Effects Subsystem**: Processes audio data through a chain of effects
3. **I/O Subsystem**: Provides mechanisms for input/output operations
4. **Global State**: Maintains global configuration and state information

## Core Data Types

libSoX defines several key data types to represent audio data and processing:

### Sample Types

```
sox_sample_t      - Native SoX audio sample type (signed 32-bit integer)
sox_rate_t        - Sample rate (stored as double)
sox_uint64_t      - Used for sample counts and lengths
```

Sources: [src/sox.h:385-463]()

### Audio Signal Information

```
sox_signalinfo_t  - Contains information about audio signal characteristics
sox_encodinginfo_t - Contains information about audio encoding
sox_comments_t    - Contains file metadata
```

The `sox_signalinfo_t` structure represents the essential characteristics of an audio signal:

| Field | Type | Description |
|-------|------|-------------|
| rate | sox_rate_t | Sample rate in Hz |
| channels | unsigned | Number of channels |
| precision | unsigned | Precision in bits |
| length | uint64_t | Length in samples * channels |
| mult | double * | Effects headroom multiplier |

Sources: [src/sox.h:385-463](), [src/formats.c:208-214]()

### Format Structures

```
sox_format_t         - Represents an open audio file
sox_format_handler_t - Interface for format handlers
```

The `sox_format_t` structure encapsulates an audio file with its associated properties and methods:

| Field | Description |
|-------|-------------|
| fp | File pointer |
| signal | Audio signal information |
| encoding | Audio encoding information |
| filetype | File format type |
| filename | File name |
| seekable | Whether the file is seekable |
| handler | Format handler for this file |

Sources: [src/sox.h:1-150](), [src/formats.c:304-346]()

### Effect Structures

```
sox_effect_t         - Represents an audio effect instance
sox_effect_handler_t - Interface for effect handlers
sox_effects_chain_t  - Chain of effects for processing
```

Sources: [src/effects.c:58-75](), [src/effects.c:91-107]()

## Processing Pipeline

The audio processing pipeline in libSoX follows a clear flow from input to output:

```mermaid
flowchart LR
    subgraph "File I/O"
        Input["sox_open_read()"] --> InFormat["Format Handler\n(read)"]
        OutFormat["Format Handler\n(write)"] --> Output["sox_close()"]
    end
    
    subgraph "Processing"
        EffectsChain["sox_create_effects_chain()"] --> AddEffects["sox_add_effect()"]
        AddEffects --> FlowEffects["sox_flow_effects()"]
    end
    
    InFormat --> EffectsChain
    FlowEffects --> OutFormat
    
    style Input fill:#f9f9f9,stroke:#333
    style Output fill:#f9f9f9,stroke:#333
    style InFormat fill:#f9f9f9,stroke:#333
    style OutFormat fill:#f9f9f9,stroke:#333
    style EffectsChain fill:#f9f9f9,stroke:#333
    style AddEffects fill:#f9f9f9,stroke:#333
    style FlowEffects fill:#f9f9f9,stroke:#333
```

Sources: [src/formats.c:634-641](), [src/effects.c:402-485]()

### Input/Output Process

1. **Opening Input Files**:
   - `sox_open_read()` opens an audio file for reading
   - Format detection occurs automatically or based on specified format type
   - The appropriate format handler is called via `startread()`
   - Audio is decoded into the standard `sox_sample_t` format

2. **Effects Processing**:
   - `sox_create_effects_chain()` creates an effect chain for processing
   - `sox_add_effect()` adds effects to the chain
   - `sox_flow_effects()` processes the audio through the chain
   - Effects are applied sequentially in the order they were added

3. **Output Generation**:
   - `sox_open_write()` opens an output file for writing
   - The processed audio data is encoded to the output format
   - `sox_close()` completes the process and closes the files

Sources: [src/formats.c:486-632](), [src/formats.c:687-924](), [src/effects.c:402-485]()

## Format Handling System

The format handling system provides a consistent API for reading and writing different audio file formats:

```mermaid
classDiagram
    class sox_format_handler_t {
        +const char** names
        +unsigned int flags
        +int (*startread)()
        +size_t (*read)()
        +int (*stopread)()
        +int (*startwrite)()
        +size_t (*write)()
        +int (*stopwrite)()
        +int (*seek)()
    }
    
    class sox_format_t {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +sox_format_handler_t handler
    }
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- FLACHandler
    sox_format_handler_t <|-- MP3Handler
    sox_format_handler_t <|-- OggVorbisHandler
    
    sox_format_t --> sox_format_handler_t : uses
```

Sources: [src/formats.c:48-121](), [src/formats.c:486-632]()

Format handlers implement the `sox_format_handler_t` interface, which defines methods for:
- Starting read/write operations
- Reading/writing samples
- Seeking within the file
- Stopping read/write operations

The `LSX_FORMAT_HANDLER` macro is used to register format handlers with libSoX.

## Effects System

The effects system provides a framework for applying transformations to audio data:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +const char* name
        +const char* usage
        +unsigned int flags
        +int (*getopts)()
        +int (*start)()
        +int (*flow)()
        +int (*drain)()
        +int (*stop)()
        +int (*kill)()
    }
    
    class sox_effect_t {
        +sox_effect_handler_t handler
        +sox_signalinfo_t in_signal
        +sox_signalinfo_t out_signal
        +void* priv
    }
    
    class sox_effects_chain_t {
        +sox_effect_t** effects
        +size_t length
        +size_t table_size
    }
    
    sox_effects_chain_t *-- sox_effect_t : contains
    sox_effect_t *-- sox_effect_handler_t : uses
    
    sox_effect_handler_t <|-- VolumeEffect
    sox_effect_handler_t <|-- ReverbEffect
    sox_effect_handler_t <|-- EqualizerEffect
```

Sources: [src/effects.c:29-75](), [src/effects.c:89-107]()

Each effect implements the `sox_effect_handler_t` interface, which defines lifecycle methods:
- `getopts`: Parse and validate effect parameters
- `start`: Initialize effect state
- `flow`: Process audio data (main processing function)
- `drain`: Flush any remaining audio data
- `stop`: Clean up effect resources
- `kill`: Free all resources

Effects are chained together in an effects chain, with data flowing through each effect in sequence.

## Sample Conversion System

libSoX includes a robust system for converting between different sample formats:

```mermaid
flowchart TD
    subgraph "External Formats"
        Raw["Raw Audio Data\nVarious Formats"]
    end
    
    subgraph "Internal Format"
        Native["sox_sample_t\n32-bit signed integer"]
    end
    
    subgraph "Conversion Macros"
        ToNative["SOX_*_TO_SAMPLE()"]
        FromNative["SOX_SAMPLE_TO_*()"]
    end
    
    Raw --> ToNative
    ToNative --> Native
    Native --> FromNative
    FromNative --> Raw
```

Sources: [src/sox.h:699-964]()

libSoX provides macros for converting between its native `sox_sample_t` format and various external formats:

| Direction | Macros | Description |
|-----------|--------|-------------|
| To native | `SOX_*_TO_SAMPLE()` | Convert external format to native sox_sample_t |
| From native | `SOX_SAMPLE_TO_*()` | Convert native sox_sample_t to external format |

These macros handle various formats including:
- 8/16/24/32-bit signed/unsigned PCM
- 32/64-bit float
- Text float

## Initialization and Cleanup

libSoX requires proper initialization and cleanup to function correctly:

```c
// Initialize libSoX
int result = sox_init();
if (result != SOX_SUCCESS) {
    // Handle initialization error
}

// Use libSoX...

// Clean up libSoX
result = sox_quit();
if (result != SOX_SUCCESS) {
    // Handle cleanup error
}
```

The initialization process sets up the effects system and other internal components. The cleanup process ensures that all resources are properly released.

Sources: [src/libsox.c:215-224]()

## Error Handling

libSoX uses a combination of error codes and string messages for error handling:

```c
// Function returns SOX_SUCCESS or error code
int result = sox_function();
if (result != SOX_SUCCESS) {
    // Get error message
    const char* error_message = sox_strerror(result);
    // Handle error
}
```

Error codes include:
- `SOX_SUCCESS`: Operation succeeded
- `SOX_EOF`: End of file or other error
- `SOX_EHDR`: Invalid audio header
- `SOX_EFMT`: Unsupported data format
- `SOX_ENOMEM`: Can't allocate memory
- `SOX_EPERM`: Operation not permitted
- `SOX_ENOTSUP`: Operation not supported
- `SOX_EINVAL`: Invalid argument

Sources: [src/sox.h:494-503](), [src/libsox.c:155-171]()

## Global Configuration

libSoX maintains global configuration through the `sox_globals_t` structure:

```c
sox_globals_t* globals = sox_get_globals();

// Configure libSoX
globals->verbosity = 3;       // Set verbosity level
globals->bufsiz = 16384;      // Set buffer size
globals->use_magic = sox_true; // Enable libmagic for format detection
```

Important global settings include:
- `verbosity`: Controls the amount of diagnostic output
- `bufsiz`: Buffer size for audio processing
- `use_magic`: Whether to use libmagic for file type detection
- `use_threads`: Whether to use multiple threads for processing

Sources: [src/libsox.c:124-143]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/effects.c](src/effects.c)
- [src/effects_i.c](src/effects_i.c)
- [src/formats.c](src/formats.c)
- [src/libsox.c](src/libsox.c)
- [src/libsox_i.c](src/libsox_i.c)
- [src/rate.c](src/rate.c)
- [src/sox.h](src/sox.h)
- [src/sox_i.h](src/sox_i.h)
- [src/spectrogram.c](src/spectrogram.c)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)

</details>



This document provides a comprehensive reference for the libSoX public API. It covers the types, enumerations, macros, functions, and data structures that make up the programming interface for applications that wish to use libSoX. This reference focuses on the API definitions and basic usage patterns. For information about the audio processing pipeline, see [I/O and Effects Processing Pipeline](#3.2).

## API Overview

LibSoX provides a C API for reading, manipulating, and writing audio files. The API is divided into several major components:

- **Basic Types and Enumerations**: Fundamental data types and constants
- **Format Handling**: Functions for reading and writing audio files
- **Effects Processing**: Functions for applying audio transformations
- **Utility Functions**: Miscellaneous helper functions

### API Components

```mermaid
graph TD
    Client["Client Application"] --> LibSoX["libSoX API"]
    LibSoX --> FormatHandling["Format Handling API"]
    LibSoX --> EffectsProcessing["Effects Processing API"]
    LibSoX --> UtilityFunctions["Utility Functions"]
    
    FormatHandling --> AudioFiles["Audio File I/O"]
    EffectsProcessing --> AudioProcessing["Audio Transformations"]
    UtilityFunctions --> Miscellaneous["Version Info, Configuration, etc."]
```

Sources: [src/sox.h:1-50](), [src/formats.c:1-25](), [src/effects.c:1-30]()

## Basic Types and Enumerations

### Fundamental Types

LibSoX defines its own integer types to ensure consistent behavior across platforms:

| Type | Description |
|------|-------------|
| `sox_int8_t` | Signed 8-bit type (typically signed char) |
| `sox_uint8_t` | Unsigned 8-bit type (typically unsigned char) |
| `sox_int16_t` | Signed 16-bit type (typically short) |
| `sox_uint16_t` | Unsigned 16-bit type (typically unsigned short) |
| `sox_int24_t` | Signed 24-bit type (alias for sox_int32_t) |
| `sox_uint24_t` | Unsigned 24-bit type (alias for sox_uint32_t) |
| `sox_int32_t` | Signed 32-bit type (typically int) |
| `sox_uint32_t` | Unsigned 32-bit type (typically unsigned int) |
| `sox_int64_t` | Signed 64-bit type (typically long or long long) |
| `sox_uint64_t` | Unsigned 64-bit type (typically unsigned long or unsigned long long) |
| `sox_sample_t` | Native SoX audio sample type (alias for sox_int32_t) |
| `sox_rate_t` | Samples per second (double) |
| `sox_comments_t` | File's metadata (char **) |

Sources: [src/sox.h:390-463]()

### Enumerations

#### Boolean Type

```c
typedef enum sox_bool {
    sox_bool_dummy = -1, /* Ensure a signed type */
    sox_false,          /* False = 0 */
    sox_true            /* True = 1 */
} sox_bool;
```

Sources: [src/sox.h:472-477]()

#### Option Type

```c
typedef enum sox_option_t {
    sox_option_no,      /* Option specified as no = 0 */
    sox_option_yes,     /* Option specified as yes = 1 */
    sox_option_default  /* Option unspecified = 2 */
} sox_option_t;
```

Sources: [src/sox.h:483-487]()

#### Error Codes

```c
enum sox_error_t {
  SOX_SUCCESS = 0,     /* Function succeeded = 0 */
  SOX_EOF = -1,        /* End Of File or other error = -1 */
  SOX_EHDR = 2000,     /* Invalid Audio Header = 2000 */
  SOX_EFMT,            /* Unsupported data format = 2001 */
  SOX_ENOMEM,          /* Can't alloc memory = 2002 */
  SOX_EPERM,           /* Operation not permitted = 2003 */
  SOX_ENOTSUP,         /* Operation not supported = 2004 */
  SOX_EINVAL           /* Invalid argument = 2005 */
};
```

Sources: [src/sox.h:494-503]()

#### Encoding Types

SoX supports a wide range of encoding formats for audio data:

```c
typedef enum sox_encoding_t {
  SOX_ENCODING_UNKNOWN,    /* encoding has not yet been determined */
  SOX_ENCODING_SIGN2,      /* signed linear 2's comp: Mac */
  SOX_ENCODING_UNSIGNED,   /* unsigned linear: Sound Blaster */
  SOX_ENCODING_FLOAT,      /* floating point (binary format) */
  SOX_ENCODING_FLOAT_TEXT, /* floating point (text format) */
  SOX_ENCODING_FLAC,       /* FLAC compression */
  /* ... Additional encodings omitted for brevity ... */
  SOX_ENCODINGS            /* End of list marker */
} sox_encoding_t;
```

Sources: [src/sox.h:521-553]()

## Signal and Encoding Information

### Signal Information Structure

This structure describes the characteristics of an audio signal:

```c
typedef struct sox_signalinfo_t {
  sox_rate_t       rate;        /* sampling rate */
  unsigned         channels;    /* number of sound channels */
  unsigned         precision;   /* bits per sample */
  uint64_t         length;      /* samples * channels in file (0 means unknown) */
  double           *mult;       /* Effects headroom multiplier */
} sox_signalinfo_t;
```

Sources: [src/sox.h]()

### Encoding Information Structure

This structure describes how audio samples are encoded:

```c
typedef struct sox_encodinginfo_t {
  sox_encoding_t   encoding;      /* format of sample numbers */
  unsigned         bits_per_sample;/* bits in each sample */
  double           compression;    /* compression factor (where applicable) */
  sox_option_t     reverse_bytes;  /* reverse bytes? (opposite to machine order) */
  sox_option_t     reverse_nibbles;/* reverse nibbles? */
  sox_option_t     reverse_bits;   /* reverse bits? */
  sox_bool         opposite_endian;/* reverse bytes for opposite endian? */
} sox_encodinginfo_t;
```

Sources: [src/sox.h]()

## Format Handling

The format handling API provides functions for reading and writing audio files. The key data structures and functions are:

### Format Structure

```c
typedef struct sox_format_t {
  /* Global parameters */
  char             *filename;   /* file name */
  sox_signalinfo_t signal;      /* signal specifications */
  sox_encodinginfo_t encoding;  /* encoding specifications */
  char             *filetype;   /* type of file */
  /* ... additional fields omitted for brevity ... */
} sox_format_t;
```

Sources: [src/sox.h]()

### Format Handler System

```mermaid
classDiagram
    class sox_format_t {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +void* priv
        +read()
        +write()
        +seek()
        +close()
    }
    
    class sox_format_handler_t {
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
    }
    
    sox_format_t --> sox_format_handler_t : uses
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- FLACHandler
    sox_format_handler_t <|-- MP3Handler
    sox_format_handler_t <|-- OggVorbisHandler
    
    class LSX_FORMAT_HANDLER {
        <<macro>>
        +Register handler
    }
    
    LSX_FORMAT_HANDLER --> sox_format_handler_t : creates
```

Sources: [src/sox.h](), [src/formats.c:22-120]()

### Key Format Functions

| Function | Description |
|----------|-------------|
| `sox_open_read` | Opens an audio file for reading |
| `sox_open_write` | Opens an audio file for writing |
| `sox_close` | Closes an audio file |
| `sox_read` | Reads samples from an audio file |
| `sox_write` | Writes samples to an audio file |
| `sox_seek` | Seeks to a specific position in an audio file |
| `sox_find_format` | Finds a format handler for a given file type |
| `sox_format_supports_encoding` | Checks if a format supports a given encoding |

Sources: [src/formats.c:634-876]()

### Comment Handling

LibSoX provides functions for working with file metadata:

| Function | Description |
|----------|-------------|
| `sox_append_comment` | Adds a comment to a comment list |
| `sox_append_comments` | Adds multiple comments to a comment list |
| `sox_delete_comments` | Frees a comment list |
| `sox_find_comment` | Finds a comment with a given ID |
| `sox_copy_comments` | Creates a copy of a comment list |

Sources: [src/formats.c:218-301]()

## Effects Processing

The effects processing API provides functions for creating and applying audio effects. The key data structures and functions are:

### Effects Chain

```mermaid
classDiagram
    class sox_effect_handler_t {
        +char* name
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
        +kill()
    }
    
    class sox_effects_chain_t {
        +add_effect()
        +flow_effects()
        +delete_effects_chain()
    }
    
    sox_effects_chain_t o-- sox_effect_t : contains
    sox_effect_t *-- sox_effect_handler_t : uses
    
    sox_effect_handler_t <|-- VolumeEffect
    sox_effect_handler_t <|-- ReverbEffect
    sox_effect_handler_t <|-- EqualizerEffect
    sox_effect_handler_t <|-- BiquadFilter
    sox_effect_handler_t <|-- CompressorEffect
    
    class Effect_Registration {
        <<function>>
        +lsx_*_effect_fn()
    }
    
    Effect_Registration --> sox_effect_handler_t : returns
```

Sources: [src/effects.c:30-86](), [src/sox_i.h:257-269]()

### Key Effects Functions

| Function | Description |
|----------|-------------|
| `sox_create_effects_chain` | Creates a new effects chain |
| `sox_delete_effects_chain` | Deletes an effects chain |
| `sox_create_effect` | Creates a new effect |
| `sox_effect_options` | Sets options for an effect |
| `sox_add_effect` | Adds an effect to an effects chain |
| `sox_flow_effects` | Processes audio data through an effects chain |
| `sox_delete_effect` | Deletes an effect |
| `sox_effects_clips` | Gets the number of clipped samples in an effects chain |

Sources: [src/effects.c:58-503]()

### Audio Processing Pipeline

```mermaid
flowchart LR
    Input["Input Files"] --> Decode["Format Decoders"]
    Decode --> Combiner["Input Combiner"]
    Combiner --> EffectsChain["Effects Chain"]
    EffectsChain --> Encode["Format Encoders"]
    Encode --> Output["Output File"]
    
    subgraph "Internal Processing"
        direction TB
        Decode --> |sox_sample_t| Combiner
        Combiner --> |sox_sample_t| EffectsChain
        EffectsChain --> |sox_sample_t| Encode
    end
```

Sources: [src/effects.c:403-485](), [src/formats.c:348-401]()

## Sample Conversion Macros

LibSoX provides macros for converting between different sample formats:

### Sample Conversion Macros

| Macro | Description |
|-------|-------------|
| `SOX_SAMPLE_LOCALS` | Declares local variables needed by conversion macros |
| `SOX_SAMPLE_TO_UNSIGNED(bits,d,clips)` | Converts sox_sample_t to unsigned integer |
| `SOX_SAMPLE_TO_SIGNED(bits,d,clips)` | Converts sox_sample_t to signed integer |
| `SOX_SIGNED_TO_SAMPLE(bits,d)` | Converts signed integer to sox_sample_t |
| `SOX_UNSIGNED_TO_SAMPLE(bits,d)` | Converts unsigned integer to sox_sample_t |
| `SOX_SAMPLE_TO_FLOAT_32BIT(d,clips)` | Converts sox_sample_t to float |
| `SOX_SAMPLE_TO_FLOAT_64BIT(d,clips)` | Converts sox_sample_t to double |
| `SOX_FLOAT_32BIT_TO_SAMPLE(d,clips)` | Converts float to sox_sample_t |
| `SOX_FLOAT_64BIT_TO_SAMPLE(d,clips)` | Converts double to sox_sample_t |

Sources: [src/sox.h:727-964]()

## Utility Functions

### Version Information

```c
const char *sox_version(void);
```
Returns the version of libSoX as a string.

```c
sox_version_info_t const * sox_version_info(void);
```
Returns detailed version information including build options.

Sources: [src/libsox.c:24-109]()

### Global Configuration

LibSoX provides global settings through the `sox_globals_t` structure, which can be accessed via:

```c
sox_globals_t * sox_get_globals(void);
```

Important global settings include:

| Field | Description |
|-------|-------------|
| `verbosity` | Controls the amount of information printed |
| `output_message_handler` | Function for handling messages |
| `bufsiz` | Size of processing buffer |
| `stdin_in_use_by` | Name of effect using stdin |
| `stdout_in_use_by` | Name of effect using stdout |
| `use_magic` | Whether to use libmagic for file type detection |
| `use_threads` | Whether to use threads for parallel processing |

Sources: [src/libsox.c:124-143]()

### Initialization and Cleanup

```c
int sox_init(void);
```
Initializes the libSoX library. Should be called before using any other libSoX functions.

```c
int sox_quit(void);
```
Cleans up resources used by libSoX. Should be called when finished using libSoX.

Sources: [src/libsox.c:215-224]()

### Error Handling

```c
char const * sox_strerror(int sox_errno);
```
Returns a human-readable description of an error code.

Sources: [src/libsox.c:155-171]()

### File Path Handling

```c
size_t sox_basename(char * base_buffer, size_t base_buffer_len, const char * filename);
```
Extracts the basename part of a file path.

Sources: [src/libsox.c:173-195]()

## Complete API Usage Example

Here's a typical usage pattern for reading a file, applying effects, and writing to another file:

```c
// Initialize libSoX
sox_init();

// Open input file
sox_format_t *in = sox_open_read("input.wav", NULL, NULL, NULL);
if (!in) {
    fprintf(stderr, "Failed to open input file\n");
    return 1;
}

// Set up output file format
sox_signalinfo_t out_signal = in->signal;
sox_encodinginfo_t out_encoding = in->encoding;
sox_format_t *out = sox_open_write("output.wav", &out_signal, &out_encoding, "wav", NULL, NULL);
if (!out) {
    fprintf(stderr, "Failed to open output file\n");
    sox_close(in);
    return 1;
}

// Create effects chain
sox_effects_chain_t *chain = sox_create_effects_chain(&in->encoding, &out->encoding);

// Add input effect
sox_effect_t *e = sox_create_effect(sox_find_effect("input"));
sox_effect_options(e, 1, (char *[]){ (char *)in });
sox_add_effect(chain, e, &in->signal, &in->signal);

// Add volume effect (increase volume by 3dB)
e = sox_create_effect(sox_find_effect("vol"));
sox_effect_options(e, 2, (char *[]){ "3dB", "type" });
sox_add_effect(chain, e, &in->signal, &in->signal);

// Add output effect
e = sox_create_effect(sox_find_effect("output"));
sox_effect_options(e, 1, (char *[]){ (char *)out });
sox_add_effect(chain, e, &in->signal, &in->signal);

// Flow effects chain
sox_flow_effects(chain, NULL, NULL);

// Clean up
sox_delete_effects_chain(chain);
sox_close(out);
sox_close(in);
sox_quit();
```

Sources: [src/effects.c:403-485](), [src/formats.c:634-876]()

## Thread Safety Considerations

The libSoX API is not fully thread-safe. In particular:

1. Global state is maintained via `sox_globals_t` and is not protected against concurrent access
2. Functions that modify global state (e.g., `sox_init`, `sox_quit`) should not be called concurrently
3. Format handlers and effects may maintain their own global state

For multi-threaded applications, it's recommended to:
- Call `sox_init` and `sox_quit` only from the main thread
- Use separate `sox_format_t` and `sox_effects_chain_t` instances for each thread
- Avoid concurrent use of the same file descriptor

Sources: [src/libsox.c:145-146]()

---

# Page: I/O and Effects Processing Pipeline

# I/O and Effects Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/effects.c](src/effects.c)
- [src/effects_i.c](src/effects_i.c)
- [src/formats.c](src/formats.c)
- [src/libsox.c](src/libsox.c)
- [src/libsox_i.c](src/libsox_i.c)
- [src/rate.c](src/rate.c)
- [src/sox.h](src/sox.h)
- [src/sox_i.h](src/sox_i.h)
- [src/spectrogram.c](src/spectrogram.c)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)

</details>



This document describes how audio data flows through the SoX system, from input files through the effects chain to output files. It explains the internal data representation and how data is transformed as it moves through the system. For information about specific effects, see [Effects System](#5).

## Overview

SoX's I/O and Effects Processing Pipeline consists of three main stages:

1. **Input Stage**: Opening input files, reading audio data, and converting it to SoX's internal format
2. **Processing Stage**: Flowing the data through a chain of effects
3. **Output Stage**: Converting the processed data to the output format and writing it to output files

### Pipeline Architecture Diagram

```mermaid
flowchart LR
    Input["Input Files"] --> FormatHandlers["Format Handlers"]
    FormatHandlers --> InternalFormat["Internal Format\n(sox_sample_t)"]
    InternalFormat --> EffectsChain["Effects Chain"]
    EffectsChain --> InternalFormat2["Internal Format\n(sox_sample_t)"]
    InternalFormat2 --> OutputHandlers["Format Handlers"]
    OutputHandlers --> Output["Output Files"]
```

Sources: [src/formats.c](). [src/effects.c](). [src/sox.h]().

## Internal Sample Format

SoX uses a canonical internal sample format (`sox_sample_t`) to represent audio data during processing. This is a 32-bit signed integer type defined in [src/sox.h:450-452]() that provides sufficient dynamic range for high-quality audio processing.

```
typedef sox_int32_t sox_sample_t;
```

All input data is converted to this format upon reading, and all output data is converted from this format before writing, ensuring that all effects operate on a consistent sample format, regardless of the input and output file formats.

SoX provides a comprehensive set of macros for sample format conversion:

| Conversion Direction | Example Macro | Purpose |
|----------------------|---------------|---------|
| To sox_sample_t | SOX_SIGNED_16BIT_TO_SAMPLE | Converts signed 16-bit samples to internal format |
| From sox_sample_t | SOX_SAMPLE_TO_SIGNED_16BIT | Converts internal format to signed 16-bit samples |

Sources: [src/sox.h:770-953]().

## Input Stage

### Opening Input Files

Input files are opened using `sox_open_read()`, which performs the following steps:

1. Determines the file format based on the file extension or content
2. Sets up the appropriate format handler
3. Initializes the `sox_format_t` structure with file and signal information

```mermaid
flowchart TB
    Input["Input File"] --> OpenRead["sox_open_read()"]
    OpenRead --> DetectFormat["auto_detect_format()\nExamine file header"]
    DetectFormat --> FindHandler["sox_find_format()\nLocate format handler"]
    FindHandler --> SetupHandler["Setup Format Handler"]
    SetupHandler --> InitFormat["Initialize sox_format_t structure"]
    InitFormat --> FormatStruct["sox_format_t\n- fp: File pointer\n- signal: Signal info\n- encoding: Encoding info\n- handler: Format handler"]
```

Sources: [src/formats.c:634-641](), [src/formats.c:48-121]().

### Reading Audio Data

Once the file is opened, audio data is read using `sox_read()` (which typically calls the format handler's `read` function):

1. Raw data is read from the file using the format handler
2. Data is converted to the internal `sox_sample_t` format
3. The data is returned for processing

Sources: [src/formats.c](), [src/sox.h:726-733]().

## Processing Stage

### Creating the Effects Chain

Before processing can begin, an effects chain must be created using `sox_create_effects_chain()`, which:

1. Allocates a `sox_effects_chain_t` structure
2. Initializes the structure with input and output encoding information
3. Prepares the chain to receive effects

```mermaid
classDiagram
    class sox_effects_chain_t {
        +sox_encodinginfo_t* in_enc
        +sox_encodinginfo_t* out_enc
        +size_t length
        +sox_effect_t** effects
    }
    
    class sox_effect_t {
        +sox_effect_handler_t handler
        +sox_signalinfo_t in_signal
        +sox_signalinfo_t out_signal
        +void* priv
        +sox_sample_t* obuf
        +size_t obeg
        +size_t oend
    }
    
    sox_effects_chain_t "1" --> "*" sox_effect_t: contains
```

Sources: [src/effects.c:91-99]().

### Creating and Adding Effects

Effects are instantiated using `sox_create_effect()` and added to the chain using `sox_add_effect()`:

1. `sox_create_effect()` initializes a new effect based on the effect handler
2. The effect's options are set via `sox_effect_options()`
3. `sox_add_effect()` adds the effect to the chain and updates signal information

```mermaid
flowchart LR
    Handler["Effect Handler"] --> CreateEffect["sox_create_effect()"]
    CreateEffect --> EffectOptions["sox_effect_options()"]
    EffectOptions --> AddEffect["sox_add_effect()"]
    AddEffect --> Chain["Effects Chain"]
```

Sources: [src/effects.c:58-75](), [src/effects.c:130-211]().

### Flowing Data Through Effects

Audio data is processed through the effects chain using `sox_flow_effects()`, which:

1. Creates buffers for each effect
2. Manages the flow of data between effects
3. Calls each effect's `flow()` function to process data
4. Calls each effect's `drain()` function when input is exhausted

```mermaid
flowchart TB
    subgraph "Effects Chain Data Flow"
        direction LR
        Effect1["Effect 1"] --> |flow()| FIFO1["FIFO Buffer"]
        FIFO1 --> Effect2["Effect 2"]
        Effect2 --> |flow()| FIFO2["FIFO Buffer"]
        FIFO2 --> Effect3["Effect 3"]
        Effect3 --> |flow()| FIFO3["FIFO Buffer"]
    end
    
    InputData["Input Data"] --> Effect1
    FIFO3 --> OutputData["Output Data"]
```

Sources: [src/effects.c:403-485](), [src/effects.c:240-336]().

### Channel Processing and Interleaving

SoX supports both multichannel effects (which process all channels together) and per-channel effects:

1. For multichannel effects, data is processed in interleaved format (all channels mixed together)
2. For per-channel effects, data is de-interleaved (separated by channel)
3. The `interleave()` and `deinterleave()` functions convert between these formats

```mermaid
flowchart LR
    subgraph "Interleaved Format"
        direction TB
        I1["A1"] --> I2["A2"]
        I2 --> I3["A3"]
        I3 --> I4["B1"]
        I4 --> I5["B2"]
        I5 --> I6["B3"]
    end
    
    subgraph "Non-interleaved Format"
        direction TB
        N1["A1"] --> N2["B1"]
        N2 --> N3["C1"]
        N3 --> N4["A2"]
        N4 --> N5["B2"]
        N5 --> N6["C2"]
    end
    
    Interleaved["Interleaved Data"] --> |deinterleave()| NonInterleaved["Non-interleaved Data"]
    NonInterleaved --> |interleave()| Interleaved
```

Sources: [src/effects.c:226-238]().

## Output Stage

### Opening Output Files

Output files are opened using `sox_open_write()`, which:

1. Sets up the appropriate format handler based on the requested output format
2. Initializes the `sox_format_t` structure with file and signal information
3. Prepares the file for writing

Sources: [src/formats.c:875-1082]().

### Writing Audio Data

Processed audio data is written to output files using `sox_write()` (which typically calls the format handler's `write` function):

1. Data is converted from the internal `sox_sample_t` format to the output file's format
2. The format handler writes the data to the file

Sources: [src/formats.c]().

## Complete Data Pipeline

The following diagram illustrates the complete I/O and Effects Processing Pipeline:

```mermaid
flowchart TB
    Start["Start"] --> OpenInput["sox_open_read()\nOpen Input Files"]
    OpenInput --> OpenOutput["sox_open_write()\nOpen Output Files"]
    OpenOutput --> CreateChain["sox_create_effects_chain()\nCreate Effects Chain"]
    CreateChain --> AddEffects["sox_add_effect()\nAdd Effects to Chain"]
    AddEffects --> ReadData["sox_read()\nRead Input Data"]
    ReadData --> FlowEffects["sox_flow_effects()\nProcess Data Through Effects Chain"]
    FlowEffects --> WriteData["sox_write()\nWrite Output Data"]
    WriteData --> MoreData["More Data?"]
    MoreData -- Yes --> ReadData
    MoreData -- No --> Cleanup["Cleanup Resources"]
    Cleanup --> End["End"]
```

Sources: [src/sox.c](), [src/formats.c](), [src/effects.c]().

## FIFO Buffers

The flow of data between effects is managed using FIFO (First-In-First-Out) buffers:

1. Each effect has an output buffer (`obuf`) with start (`obeg`) and end (`oend`) pointers
2. The `flow_effect()` function transfers data from one effect's output buffer to the next effect's input
3. The `drain_effect()` function extracts any remaining data from an effect when no more input is available

```mermaid
flowchart LR
    subgraph "Effect Buffer Management"
        direction TB
        Buffer["Effect Buffer (obuf)"] 
        Buffer --> |obeg| DataStart["Start of Available Data"]
        DataStart --> |length| DataEnd["End of Available Data (oend)"]
        DataEnd --> |remaining space| BufferEnd["End of Buffer"]
    end
```

Sources: [src/effects.c:235-327]().

## Format Handler System

Format handlers are responsible for reading and writing different audio file formats:

1. Each format handler implements the `sox_format_handler_t` interface
2. Format handlers are registered using the `LSX_FORMAT_HANDLER` macro
3. The `sox_find_format()` function locates the appropriate handler for a given format

```mermaid
classDiagram
    class sox_format_handler_t {
        +const char* const* names
        +unsigned int flags
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
    }
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- MP3Handler
    sox_format_handler_t <|-- FLACHandler
    sox_format_handler_t <|-- OggVorbisHandler
```

Sources: [src/sox_i.h:230-232](), [src/formats.c]().

## Summary

The SoX I/O and Effects Processing Pipeline manages the flow of audio data through the system, providing a flexible framework for audio processing. The key features are:

1. Unified handling of different audio formats through the format handler system
2. Consistent internal sample format for high-quality processing
3. Flexible effects chain allowing for complex audio transformations
4. Efficient data flow through FIFO buffers
5. Support for both multichannel and per-channel processing

This architecture enables SoX to perform a wide range of audio processing tasks while maintaining high audio quality throughout the pipeline.

Sources: [src/formats.c](), [src/effects.c](), [src/sox.h](), [src/sox_i.h]().

---

# Page: Format Handlers

# Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/8svx.c](src/8svx.c)
- [src/aiff.c](src/aiff.c)
- [src/au.c](src/au.c)
- [src/cdr.c](src/cdr.c)
- [src/hcom.c](src/hcom.c)
- [src/maud.c](src/maud.c)
- [src/raw.c](src/raw.c)
- [src/sf.c](src/sf.c)
- [src/smp.c](src/smp.c)
- [src/sndfile.c](src/sndfile.c)
- [src/voc.c](src/voc.c)
- [src/wav.c](src/wav.c)
- [src/wve.c](src/wve.c)

</details>



Format Handlers in SoX are components responsible for reading from and writing to audio files in different formats. They provide a consistent interface for accessing and manipulating audio data, regardless of the underlying file format. This page explains how format handlers are designed, implemented, and registered within the SoX system.

For information about the effects system that processes audio, see [Effects System](#5).

## Format Handler Architecture

Format handlers in SoX follow a plugin architecture that allows the core library to handle many different audio formats through a uniform interface. Each format handler implements a set of standard functions for reading and writing audio data in a specific format (such as WAV, AIFF, FLAC, etc.) and registers itself with the system.

```mermaid
flowchart TD
    LibSoX["libSoX Core"]
    
    subgraph Handlers["Format Handlers"]
        WAV["WAV Handler"]
        AIFF["AIFF Handler"]
        AU["AU Handler"]
        FLAC["FLAC Handler"]
        LibSndFile["LibSndFile Handler"]
        Raw["Raw Handler"]
        Other["Other Handlers..."]
    end
    
    Files["Audio Files"]
    
    LibSoX --> Handlers
    Handlers --> Files
```

Sources: [src/wav.c](). [src/aiff.c](). [src/au.c](). [src/sndfile.c](). [src/raw.c]().

## Format Handler Interface

Each format handler implements a common interface defined by the `sox_format_handler_t` structure. This structure contains function pointers for operations like reading, writing, and seeking within audio files, along with metadata about the format itself.

```mermaid
classDiagram
    class sox_format_handler_t {
        +char* name
        +char** names
        +unsigned flags
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
        +encodings
        +rates
        +priv_size
    }
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- AUHandler
    sox_format_handler_t <|-- FlacHandler
    sox_format_handler_t <|-- RawHandler
```

Sources: [src/wav.c:543-607](). [src/aiff.c:39-154](). [src/raw.c:22-67]().

### Key Interface Functions

1. **startread**: Initializes reading from a file, parses the header, and sets up format-specific state
2. **read**: Reads audio samples from the file, converting to SoX's internal format
3. **stopread**: Performs cleanup after reading is complete
4. **startwrite**: Initializes writing to a file, often writing an initial header
5. **write**: Writes audio samples to the file, converting from SoX's internal format
6. **stopwrite**: Finalizes the file (e.g., updating headers) and performs cleanup
7. **seek**: Moves to a specific position in the file (if supported)

## Format Handler Registration

Format handlers are registered with SoX using the `LSX_FORMAT_HANDLER` macro, which defines a factory function that returns a handler structure. Each format handler specifies:

- The format name and file extensions
- Supported encodings and sample rates
- Function pointers for reading/writing operations
- Size of the private data structure

```mermaid
flowchart LR
    Macro["LSX_FORMAT_HANDLER Macro"]
    Handler["sox_format_handler_t Structure"]
    Registry["Format Handler Registry"]
    
    Macro --> Handler
    Handler --> Registry
    Registry --> LibSoX["libSoX Core"]
```

Here's an example of format handler registration from the WAV handler:

```
LSX_FORMAT_HANDLER(wav)
{
  static char const * const names[] = {"wav", "wave", NULL};
  static unsigned const write_encodings[] = {
    SOX_ENCODING_SIGN2, 32, 24, 16, 8, 0,
    SOX_ENCODING_UNSIGNED, 8, 0,
    SOX_ENCODING_ULAW, 8, 0,
    SOX_ENCODING_ALAW, 8, 0,
    SOX_ENCODING_MS_ADPCM, 4, 0,
    SOX_ENCODING_IMA_ADPCM, 4, 0,
    SOX_ENCODING_GSM, 0,
    SOX_ENCODING_FLOAT, 32, 64, 0,
    0};
  static sox_format_handler_t const handler = {SOX_LIB_VERSION_CODE,
    "Microsoft WAVE format",
    names, SOX_FILE_LIT_END|SOX_FILE_REWIND,
    startread, read_samples, stopread,
    wavstartwrite, write_samples, stopwrite,
    sox_wavseek, write_encodings, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

Sources: [src/wav.c:1144-1164](). [src/aiff.c:648-802](). [src/au.c:220-237]().

## Format Handler Lifecycle

When a file is opened in SoX, the system attempts to find a format handler that can read or write the format. The lifecycle of a format handler operation is as follows:

```mermaid
sequenceDiagram
    participant Client
    participant SoX as SoX Core
    participant Handler as Format Handler
    
    Client->>SoX: Open file
    SoX->>SoX: Identify format
    SoX->>Handler: Initialize handler
    SoX->>Handler: Call startread()
    
    loop Reading
        Client->>SoX: Read samples
        SoX->>Handler: Call read()
        Handler-->>SoX: Return samples
        SoX-->>Client: Return samples
    end
    
    Client->>SoX: Close file
    SoX->>Handler: Call stopread()
    SoX->>SoX: Free resources
    SoX-->>Client: Complete
```

Sources: [src/wav.c:779-976](). [src/aiff.c:39-439](). [src/raw.c:171-196]().

## Format-Specific Data

Each format handler uses a private data structure (`priv_t`) to maintain state during reading or writing operations. This structure is format-specific and may include:

- Format-specific parameters (e.g., block alignment, samples per block)
- Buffering for samples or encoded data
- Encoding/decoding state
- Tracking information for chunks, samples read/written, etc.

Here's an example of a private data structure from the WAV format handler:

```
typedef struct {
    uint64_t  numSamples;    
    size_t    dataLength;    
    unsigned short formatTag;      
    unsigned short samplesPerBlock;
    unsigned short blockAlign;
    uint16_t bitsPerSample;     
    size_t dataStart;           
    int ignoreSize;             
    /* ADPCM specific fields */
    unsigned short nCoefs;          
    short         *lsx_ms_adpcm_i_coefs;
    void          *ms_adpcm_data;   
    unsigned char *packet;         
    short         *samples;        
    short         *samplePtr;      
    short         *sampleTop;      
    unsigned short blockSamplesRemaining;
    int            state[16];      
    /* GSM specific fields */
    gsm            gsmhandle;
    gsm_signal     *gsmsample;
    int            gsmindex;
    size_t      gsmbytecount;    
} priv_t;
```

Sources: [src/wav.c:85-118](). [src/aiff.c:41-67](). [src/hcom.c:46-74]().

## Format Detection and I/O Operations

Format handlers typically detect their format by checking for magic numbers or characteristic patterns in the file header. They then handle format-specific I/O operations, including:

1. **Parsing format headers**: Reading metadata like sample rate, channels, etc.
2. **Sample conversion**: Converting between the file's native format and SoX's internal format
3. **Chunk management**: For chunk-based formats like WAV and AIFF
4. **Compression/decompression**: For compressed formats
5. **Handling metadata**: Comments, loop points, markers, etc.

### Format Recognition Example

```mermaid
flowchart TD
    Start["Start Format Detection"]
    ReadHeader["Read File Header"]
    CheckWAV["Check WAV Magic"]
    CheckAIFF["Check AIFF Magic"]
    CheckAU["Check AU Magic"] 
    DefaultRaw["Assume Raw Format"]
    
    Start --> ReadHeader
    ReadHeader --> CheckWAV
    CheckWAV -- "Yes" --> UseWAV["Use WAV Handler"]
    CheckWAV -- "No" --> CheckAIFF
    CheckAIFF -- "Yes" --> UseAIFF["Use AIFF Handler"] 
    CheckAIFF -- "No" --> CheckAU
    CheckAU -- "Yes" --> UseAU["Use AU Handler"]
    CheckAU -- "No" --> DefaultRaw
```

Sources: [src/wav.c:779-829](). [src/aiff.c:39-83](). [src/au.c:70-86]().

## Common Helper Functions

SoX provides several helper functions that are used across multiple format handlers for common operations:

1. **Raw I/O functions**: `lsx_rawread()` and `lsx_rawwrite()` handle basic sample reading and writing
2. **Buffer operations**: Functions for reading/writing bytes, words, etc.
3. **Sample conversion**: Functions for converting between different sample formats
4. **Error handling**: Functions for reporting errors and warnings

These helper functions simplify the implementation of format handlers and ensure consistent behavior across different formats.

Sources: [src/raw.c:22-196](). [src/sndfile.c:101-132]().

## Supported Formats

SoX supports a wide range of audio formats through its format handlers. Each format handler typically handles one or more related formats. The main format handlers include:

| Format Handler | File Extensions | Description |
|----------------|----------------|-------------|
| WAV | .wav, .wave | Microsoft WAVE format |
| AIFF | .aif, .aiff | Audio Interchange File Format |
| AU | .au, .snd | Sun/NeXT audio |
| FLAC | .flac | Free Lossless Audio Codec |
| MP3 | .mp3 | MPEG Layer 3 audio |
| OGG | .ogg | Ogg Vorbis audio |
| RAW | .raw | Raw audio data |
| SNDFILE | various | LibSndFile wrapper for various formats |
| VOC | .voc | Creative Voice file |
| WVE | .wve | Psion 3 audio format |
| 8SVX | .8svx | Amiga 8-bit sound |
| HCOM | .hcom | Macintosh HCOM format |

Sources: [src/wav.c:543-607](). [src/aiff.c:648-802](). [src/sndfile.c:489-532]().

## Format Handler Extensions

The format handler system in SoX is designed to be extensible. New format handlers can be added by:

1. Creating an implementation that follows the format handler interface
2. Registering the handler using the `LSX_FORMAT_HANDLER` macro
3. Adding the format to the build system

The libsndfile wrapper (`sndfile.c`) provides an example of how to integrate external libraries to add support for additional formats without having to implement all the parsing and processing from scratch.

Sources: [src/sndfile.c:489-532]().

---

# Page: Common Formats (WAV, AIFF, etc)

# Common Formats (WAV, AIFF, etc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/8svx.c](src/8svx.c)
- [src/aiff.c](src/aiff.c)
- [src/au.c](src/au.c)
- [src/cdr.c](src/cdr.c)
- [src/hcom.c](src/hcom.c)
- [src/maud.c](src/maud.c)
- [src/raw.c](src/raw.c)
- [src/sf.c](src/sf.c)
- [src/smp.c](src/smp.c)
- [src/voc.c](src/voc.c)
- [src/wav.c](src/wav.c)
- [src/wve.c](src/wve.c)

</details>



This document provides technical details about the implementation of common audio file formats in SoX, focusing specifically on uncompressed or lightly compressed formats like WAV, AIFF, AU, and others. These format handlers constitute the core functionality for reading and writing standard audio files.

For information about more heavily compressed formats like MP3, FLAC, etc., see [Compressed Formats](#4.2). For details about the device drivers that handle audio hardware, see [Device Drivers](#4.3).

## Format Handler Architecture

Each audio format in SoX is implemented as a format handler that adheres to a consistent interface. Format handlers are registered using the `LSX_FORMAT_HANDLER` macro, which creates and returns a `sox_format_handler_t` structure containing function pointers for reading, writing, and seeking operations.

```mermaid
classDiagram
    class sox_format_handler_t {
        +char* name
        +char** names
        +unsigned int flags
        +startread()
        +read_samples()
        +stopread()
        +startwrite()
        +write_samples()
        +stopwrite()
        +seek()
        +write_encodings[]
        +write_rates[]
        +size_t priv_size
    }
    
    sox_format_handler_t <|-- WAV
    sox_format_handler_t <|-- AIFF
    sox_format_handler_t <|-- AU
    sox_format_handler_t <|-- VOC
    sox_format_handler_t <|-- HCOM
    sox_format_handler_t <|-- SF
    sox_format_handler_t <|-- SVX
    sox_format_handler_t <|-- SMP
    sox_format_handler_t <|-- MAUD
    sox_format_handler_t <|-- CDR
    
    class LSX_FORMAT_HANDLER {
        <<macro>>
        +Register handler
    }
    
    LSX_FORMAT_HANDLER --> sox_format_handler_t : creates
```

Sources: [src/wav.c:1130-1137](), [src/aiff.c:618-636](), [src/au.c:219-237]()

## Common Format Comparison

The following table compares key characteristics of the common audio formats supported by SoX:

| Format | Origin      | Byte Order | Bits Per Sample  | Encodings                      | Container Format |
|--------|-------------|------------|------------------|--------------------------------|-----------------|
| WAV    | Microsoft   | Little     | 8, 16, 24, 32    | PCM, ADPCM, Float, A-law, μ-law | RIFF            |
| AIFF   | Apple       | Big        | 8, 16, 24, 32    | PCM, Float, A-law, μ-law       | IFF             |
| AU/SND | Sun/NeXT    | Various    | 8, 16, 24, 32    | PCM, A-law, μ-law, G.72x       | Custom          |
| VOC    | Creative    | Little     | 8, 16            | PCM, ADPCM, A-law, μ-law       | Block-based     |
| SF     | IRCAM       | Various    | 8, 16, 24, 32    | PCM, Float, A-law, μ-law       | Custom          |
| 8SVX   | Amiga       | Big        | 8                | PCM                            | IFF             |
| SMP    | Turtle Beach| Little     | 16               | PCM                            | Custom          |
| MAUD   | Amiga       | Big        | 8, 16            | PCM, A-law, μ-law              | IFF             |
| CDR    | Red Book    | Big        | 16               | PCM                            | Raw             |
| HCOM   | Mac         | Big        | 8                | Huffman compressed             | MacBinary       |

Sources: [src/wav.c:35-79](), [src/aiff.c:1-15](), [src/au.c:1-33](), [src/voc.c:35-83](), [src/sf.c:34-67](), [src/8svx.c:1-2](), [src/smp.c:1-16](), [src/maud.c:1-14](), [src/cdr.c:1-17](), [src/hcom.c:1-21]()

## Format I/O Process

The format handlers manage file I/O through a consistent process:

```mermaid
flowchart TD
    subgraph "Reading Process"
        A1["startread()"] --> B1["Parse header"]
        B1 --> C1["Set format parameters"]
        C1 --> D1["read_samples()"]
        D1 --> E1["Convert to sox_sample_t"]
        E1 --> F1["Return samples"]
        F1 --> G1["stopread()"]
    end
    
    subgraph "Writing Process"
        A2["startwrite()"] --> B2["Initialize format"]
        B2 --> C2["Write initial header"]
        C2 --> D2["write_samples()"]
        D2 --> E2["Convert from sox_sample_t"]
        E2 --> F2["Write to file"]
        F2 --> G2["stopwrite()"]
        G2 --> H2["Update header"]
    end
```

Sources: [src/wav.c:778-976](), [src/wav.c:984-1102](), [src/aiff.c:39-565](), [src/aiff.c:597-802]()

## WAV Format

The WAV (Waveform Audio File Format) is Microsoft's format for storing audio data. It uses the RIFF (Resource Interchange File Format) container with a "WAVE" form type.

### WAV Structure

```mermaid
flowchart TD
    A["RIFF Container"] --> B["WAVE Format Type"]
    B --> C["Chunks"]
    C --> D["fmt (Format)"]
    C --> E["data (Audio Data)"]
    C --> F["fact (Sample Count)"]
    C --> G["LIST (Metadata)"]
    C --> H["Other Optional Chunks"]
    
    subgraph "Format Chunk Details"
        D1["Audio Format (PCM=1, etc.)"]
        D2["Number of Channels"]
        D3["Sample Rate"]
        D4["Byte Rate"]
        D5["Block Align"]
        D6["Bits Per Sample"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
```

A WAV file consists of several chunks:

1. **RIFF Header**: Identifies the file as a RIFF format with "WAVE" type
2. **Format Chunk** ("fmt "): Contains information about the audio format
3. **Data Chunk** ("data"): Contains the actual audio samples
4. **Optional Chunks**: May include "fact", "LIST", etc. for additional metadata

### WAV Implementation in SoX

The WAV format handler in SoX (implemented in `wav.c`) supports various encodings:

```c
#define WAVE_FORMAT_PCM                 0x0001
#define WAVE_FORMAT_ADPCM               0x0002
#define WAVE_FORMAT_IEEE_FLOAT          0x0003
#define WAVE_FORMAT_ALAW                0x0006
#define WAVE_FORMAT_MULAW               0x0007
#define WAVE_FORMAT_IMA_ADPCM           0x0011
// ... and many more
```

Key structures and functions:

- `priv_t`: Private data structure for WAV file handling [src/wav.c:85-118]()
- `startread()`: Parses the WAV header and initializes format parameters [src/wav.c:778-976]()
- `read_samples()`: Reads and decodes audio samples [src/wav.c:984-1071]()
- `stopread()`: Cleans up after reading [src/wav.c:1077-1102]()
- `startwrite()`: Prepares for writing a WAV file [src/wav.c:1104-1128]()
- `wavwritehdr()`: Writes the WAV header [src/wav.c:129-2000]()

Special handling is provided for various encodings, including ADPCM (both Microsoft and IMA variants), GSM 6.10, and others.

Sources: [src/wav.c:35-79](), [src/wav.c:85-118](), [src/wav.c:778-976](), [src/wav.c:984-1102]()

## AIFF Format

The AIFF (Audio Interchange File Format) is Apple's format for storing audio data. It uses the IFF (Interchange File Format) container with a "AIFF" or "AIFC" form type.

### AIFF Structure

```mermaid
flowchart TD
    A["FORM Container"] --> B["AIFF/AIFC Format Type"]
    B --> C["Chunks"]
    C --> D["COMM (Common)"]
    C --> E["SSND (Sound Data)"]
    C --> F["MARK (Markers)"]
    C --> G["INST (Instrument)"]
    C --> H["Other Optional Chunks"]
    
    subgraph "COMM Chunk Details"
        D1["Number of Channels"]
        D2["Number of Frames"]
        D3["Bits Per Sample"]
        D4["Sample Rate (80-bit IEEE Float)"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

An AIFF file consists of several chunks:

1. **FORM Header**: Identifies the file as an IFF format with "AIFF" or "AIFC" type
2. **COMM Chunk**: Contains information about the audio format
3. **SSND Chunk**: Contains the actual audio samples
4. **Optional Chunks**: May include "MARK", "INST", "COMT", etc. for markers, instruments, and comments

### AIFF Implementation in SoX

The AIFF format handler in SoX (implemented in `aiff.c`) supports both standard AIFF and compressed AIFC formats:

Key functions:

- `lsx_aiffstartread()`: Parses the AIFF header and initializes format parameters [src/aiff.c:39-439]()
- `lsx_aiffstopread()`: Cleans up after reading [src/aiff.c:566-595]()
- `lsx_aiffstartwrite()`: Prepares for writing an AIFF file [src/aiff.c:607-622]()
- `lsx_aiffstopwrite()`: Updates the header with final file size [src/aiff.c:624-646]()
- `aiffwriteheader()`: Writes the AIFF header [src/aiff.c:648-802]()
- `read_ieee_extended()`: Reads the 80-bit IEEE extended precision floating-point format used for sample rates
- `write_ieee_extended()`: Writes the 80-bit IEEE extended precision format

The AIFF format handler also supports markers and loop points through the `MARK` and `INST` chunks, which are especially useful for samplers and music applications.

Sources: [src/aiff.c:39-439](), [src/aiff.c:607-802]()

## AU/SND Format

The AU format (also known as SND) is used by Sun and NeXT systems. It has a simpler structure than WAV or AIFF.

```mermaid
flowchart TD
    A["AU Header"] --> B["Magic Number (.snd)"]
    B --> C["Header Size"]
    C --> D["Data Size"]
    D --> E["Encoding Format"]
    E --> F["Sample Rate"]
    F --> G["Channels"]
    G --> H["Optional Info"]
    H --> I["Audio Data"]
```

### AU/SND Implementation in SoX

The AU format handler in SoX (`au.c`) supports:

- PCM (8, 16, 24, and 32-bit)
- A-law and μ-law
- G.721 and G.723 ADPCM

Key structures and functions:

- `priv_t`: Private data for G.72x decoding [src/au.c:82-87]()
- `startread()`: Parses the AU header [src/au.c:125-193]()
- `dec_read()`: Specialized reading function for G.72x formats [src/au.c:113-123]()
- `write_header()`: Writes the AU header [src/au.c:195-218]()

Sources: [src/au.c:23-80](), [src/au.c:125-193](), [src/au.c:195-218]()

## Other Common Formats

### VOC Format

The VOC format is Creative Labs' Sound Blaster audio format. It uses a block-based structure with different block types for audio data and control information.

```mermaid
flowchart TD
    A["VOC Header"] --> B["Blocks"]
    B --> C["Block Type (0-9)"]
    C --> D["Block Size"]
    D --> E["Block Data"]
    E --> F["More Blocks..."]
    
    subgraph "Block Types"
        BT1["0: Terminator"]
        BT2["1: Sound Data"]
        BT3["2: Sound Continue"]
        BT4["3: Silence"]
        BT5["8: Extended"]
        BT6["9: New Header (16-bit)"]
    end
```

The VOC format handler in SoX implements all standard VOC block types and supports various encodings including PCM, ADPCM, A-law, and μ-law.

Sources: [src/voc.c:35-155](), [src/voc.c:212-487]()

### SF (IRCAM SoundFile) Format

The SF format is used by the Institut de Recherche et Coordination Acoustique/Musique. It supports a variety of encodings and can be either big or little-endian depending on the platform.

```mermaid
flowchart TD
    A["SF Header"] --> B["Magic Number"]
    B --> C["Sample Rate"]
    C --> D["Channels"]
    D --> E["Encoding Format"]
    E --> F["Optional Comments"]
    F --> G["Audio Data"]
```

Sources: [src/sf.c:34-67](), [src/sf.c:70-116](), [src/sf.c:118-135]()

### 8SVX Format

The 8SVX format is an Amiga audio format, a subformat of the Interchange File Format (IFF). It primarily supports 8-bit PCM audio.

```mermaid
flowchart TD
    A["FORM Container"] --> B["8SVX Format Type"]
    B --> C["Chunks"]
    C --> D["VHDR (Voice Header)"]
    C --> E["BODY (Audio Data)"]
    C --> F["CHAN (Channels)"]
    C --> G["ANNO (Annotation)"]
```

The 8SVX format handler in SoX supports mono, stereo, and quad channel configurations but is limited to 8-bit signed audio data.

Sources: [src/8svx.c:26-164](), [src/8svx.c:212-289](), [src/8svx.c:295-342]()

### SMP (SampleVision) Format

The SMP format is Turtle Beach's SampleVision format, used primarily for sampler instruments. It supports 16-bit PCM audio and includes loop and marker information.

```mermaid
flowchart TD
    A["SMP Header"] --> B["Sample Data"]
    B --> C["Trailer"]
    C --> D["Loops (8)"]
    C --> E["Markers (8)"]
    C --> F["MIDI Note"]
    F --> G["Rate"]
```

Sources: [src/smp.c:28-61](), [src/smp.c:74-106](), [src/smp.c:207-319]()

### MAUD Format

The MAUD format is used with the Toccata sound card on the Amiga. It supports both PCM and compressed formats.

```mermaid
flowchart TD
    A["FORM Container"] --> B["MAUD Format Type"]
    B --> C["Chunks"]
    C --> D["MHDR (MAUD Header)"]
    C --> E["MDAT (MAUD Data)"]
    C --> F["ANNO (Annotation)"]
```

Sources: [src/maud.c:34-193](), [src/maud.c:195-325](), [src/maud.c:246-325]()

### CDR Format

The CDR format represents Red Book Compact Disc Digital Audio. It has a fixed format: 44.1kHz, 16-bit, stereo. Unlike most other formats, it doesn't have a header - it's just raw PCM data.

Sources: [src/cdr.c:21-35](), [src/cdr.c:36-49]()

### HCOM Format

The HCOM format is a Macintosh format using Huffman compression. It's typically encapsulated in MacBinary format.

```mermaid
flowchart TD
    A["MacBinary Header"] --> B["HCOM Identifier"]
    B --> C["Sample Count"]
    C --> D["Compression Type"]
    D --> E["Sample Rate Divisor"]
    E --> F["Dictionary Size"]
    F --> G["Dictionary"]
    G --> H["Compressed Data"]
```

Sources: [src/hcom.c:84-202](), [src/hcom.c:309-450](), [src/hcom.c:310-486]()

## Raw Data Handling

SoX provides a set of raw data handling functions used by many format handlers. These functions convert between SoX's internal sample format (`sox_sample_t`) and various raw formats.

```mermaid
flowchart LR
    A["Format-specific Data"] --> B["lsx_rawread()"]
    B --> C["sox_sample_t"]
    C --> D["Effects Processing"]
    D --> E["sox_sample_t"]
    E --> F["lsx_rawwrite()"]
    F --> G["Format-specific Data"]
```

Key functions:
- `lsx_rawstart()`: Initializes raw I/O [src/raw.c:29-67]()
- `lsx_rawread()`: Reads raw samples into SoX's internal format [src/raw.c:173-180]()
- `lsx_rawwrite()`: Writes SoX's internal format as raw samples [src/raw.c:188-196]()
- `lsx_rawseek()`: Seeks within raw data [src/raw.c:22-25]()

Many format handlers (such as AU, WAV, and AIFF) use these raw I/O functions after handling their specific header formats and setting up the appropriate conversion parameters.

Sources: [src/raw.c:22-196]()

## Encoding Conversions

A key part of format handlers is converting between different audio encodings. SoX defines several macros for converting between its internal `sox_sample_t` format and various other formats:

```c
// Examples from raw.c
#define SOX_UNSIGNED_8BIT_TO_SAMPLE(d,clips) ((sox_sample_t)((d) << 24))
#define SOX_SIGNED_8BIT_TO_SAMPLE(d,clips) ((sox_sample_t)((d) << 24))
#define SOX_SIGNED_16BIT_TO_SAMPLE(d,clips) ((sox_sample_t)((d) << 16))
#define SOX_SAMPLE_TO_UNSIGNED_8BIT(d,clips) (uint8_t)(((d) >> 24) ^ 0x80)
#define SOX_SAMPLE_TO_SIGNED_8BIT(d,clips) (int8_t)((d) >> 24)
#define SOX_SAMPLE_TO_SIGNED_16BIT(d,clips) (int16_t)((d) >> 16)
```

These conversions are used throughout the format handlers to ensure correct audio representation regardless of the source or destination format.

Sources: [src/raw.c:17-21](), [src/raw.c:84-95](), [src/raw.c:113-124]()

## Summary

SoX provides robust support for a wide range of common audio formats through its modular format handler architecture. Each format handler implements a consistent interface, handling the details of reading and writing format-specific headers and converting between SoX's internal sample format and the format's native representation.

The most commonly used formats (WAV and AIFF) have extensive support for various encodings, bit depths, and additional metadata. Other formats are supported with varying levels of functionality depending on their capabilities and common use cases.

Through this architecture, SoX is able to provide seamless conversion between different audio formats while maintaining the highest possible audio quality.

---

# Page: Compressed Formats (MP3, FLAC, etc)

# Compressed Formats (MP3, FLAC, etc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats_i.c](src/formats_i.c)
- [src/id3.c](src/id3.c)
- [src/id3.h](src/id3.h)
- [src/libsox.sym](src/libsox.sym)
- [src/mp3-util.h](src/mp3-util.h)
- [src/mp3.c](src/mp3.c)
- [src/wavpack.c](src/wavpack.c)

</details>



This document provides technical details about SoX's support for compressed audio formats, how they're implemented in the codebase, and their interaction with external libraries. This page focuses on the format handlers for compressed audio file formats such as MP3, FLAC, and WavPack. For information about uncompressed formats like WAV and AIFF, see [Common Formats (WAV, AIFF, etc)](#4.1). For audio device drivers, see [Device Drivers](#4.3).

## Architecture Overview

Compressed format handlers in SoX follow the same basic architecture as other format handlers but have additional complexity due to their dependence on external libraries for encoding and decoding.

### Compressed Format Handler Structure

```mermaid
classDiagram
    class sox_format_handler_t {
        +char* const* names
        +unsigned flags
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
    }
    
    sox_format_handler_t <|-- MP3Handler
    sox_format_handler_t <|-- FLACHandler
    sox_format_handler_t <|-- WavPackHandler
    sox_format_handler_t <|-- OggVorbisHandler
    
    class MP3Handler {
        +startread()
        +sox_mp3read()
        +stopread()
        +startwrite()
        +sox_mp3write()
        +stopwrite()
        +sox_mp3seek()
    }
    
    MP3Handler --> libmad: "decoding"
    MP3Handler --> libmp3lame: "MP3 encoding"
    MP3Handler --> libtwolame: "MP2 encoding"
    
    WavPackHandler --> libwavpack: "encoding/decoding"
    FLACHandler --> libFLAC: "encoding/decoding"
    OggVorbisHandler --> libvorbis: "encoding/decoding"
```

Sources: [src/mp3.c](), [src/wavpack.c]()

### Format Handler Registration

All format handlers are registered with SoX using the `LSX_FORMAT_HANDLER` macro, which creates a function that returns a pointer to a `sox_format_handler_t` structure. This structure contains function pointers for the format's read, write, and seek operations.

```mermaid
flowchart TD
    Register["LSX_FORMAT_HANDLER(format_name)"] --> HandlerStruct["sox_format_handler_t structure"]
    HandlerStruct --> Names["Supported extensions"]
    HandlerStruct --> ReadFuncs["Read functions"]
    HandlerStruct --> WriteFuncs["Write functions"]
    HandlerStruct --> SeekFunc["Seek function"]
    HandlerStruct --> EncodingInfo["Supported encodings"]
    
    ReadFuncs --> StartRead["startread()"]
    ReadFuncs --> Read["read_samples()"]
    ReadFuncs --> StopRead["stopread()"]
    
    WriteFuncs --> StartWrite["startwrite()"]
    WriteFuncs --> Write["write_samples()"]
    WriteFuncs --> StopWrite["stopwrite()"]
```

Sources: [src/mp3.c](), [src/wavpack.c:189-204]()

## Dynamic Library Loading

SoX optionally supports dynamic loading of external libraries for compressed format support. This allows SoX to be built without hard dependencies on these libraries, enabling runtime detection and use if available.

```mermaid
flowchart LR
    subgraph "Dynamic Library Loading"
        CheckDefined["Check for #defines\nHAVE_LAME, HAVE_MAD, etc."] --> LoadLib["LSX_DLLIBRARY_OPEN()"]
        LoadLib --> InitFuncPtrs["Initialize function pointers"]
        InitFuncPtrs --> CheckFuncs["Check for required functions"]
    end
    
    subgraph "Format Handler Execution"
        Start["startread()/startwrite()"] --> CheckLib["Check if library loaded"]
        CheckLib --> |"Success"| ConfigureLib["Configure library"]
        CheckLib --> |"Failure"| ReturnError["Return SOX_EOF"]
        ConfigureLib --> ProcessData["Process audio data"]
    end
```

Sources: [src/mp3.c:371-377](), [src/mp3.c:100-117](), [src/mp3.c:911-924]()

## MP3 Format Support

SoX's MP3 support is divided into three main components:
- Decoding using libmad
- MP3 encoding using libmp3lame
- MP2 encoding using libtwolame

### MP3 Decoding Pipeline

```mermaid
flowchart LR
    MP3File["MP3 File"] --> ReadBuffer["Read buffer\n(sox_mp3_input)"]
    ReadBuffer --> ProcessID3["Process ID3 tags\n(sox_mp3_inputtag)"]
    ProcessID3 --> DecodeFrame["Decode frame\n(mad_frame_decode)"]
    DecodeFrame --> SynthFrame["Synthesize frame\n(mad_synth_frame)"]
    SynthFrame --> ConvertSamples["Convert to sox_sample_t\n(sox_mp3read)"]
    ConvertSamples --> OutputSamples["SoX internal format"]
```

Sources: [src/mp3.c:274-305](), [src/mp3.c:311-344](), [src/mp3.c:483-547]()

### MP3 Encoding Pipeline

```mermaid
flowchart LR
    InputSamples["SoX internal format"] --> ConvertSamples["Convert to float\n(MP3_SAMPLE_TO_FLOAT)"]
    ConvertSamples --> EncodeBuffer["Encode buffer\n(lame_encode_buffer_float)"]
    EncodeBuffer --> WriteMP3["Write MP3 data\n(lsx_writebuf)"]
    WriteMP3 --> MP3File["MP3 File"]
    
    Metadata["Comments/Metadata"] --> ID3Tags["Create ID3 tags\n(write_comments)"]
    ID3Tags --> MP3File
```

Sources: [src/mp3.c:1142-1192](), [src/mp3-util.h:22-61]()

### MP3 Private Data Structure

The `priv_t` structure holds all state information needed for MP3 processing:

| Component | Purpose |
|-----------|---------|
| `mp3_buffer`, `mp3_buffer_size` | Buffer for raw MP3 data |
| `Stream`, `Frame`, `Synth`, `Timer` | MAD decoder state (for reading) |
| `gfp` | LAME encoder state (for writing) |
| `opt` | TwoLAME encoder state (for MP2 writing) |
| `pcm_buffer`, `pcm_buffer_size` | Buffer for raw PCM data |
| `cursamp` | Current sample position |
| Function pointers | Dynamically loaded library functions |

Sources: [src/mp3.c:198-230]()

## WavPack Format Support

SoX provides support for WavPack compressed formats through the libwavpack library.

### WavPack I/O Adapter

WavPack uses a callback-based I/O system. SoX implements these callbacks to interface with its file I/O system:

```mermaid
flowchart LR
    subgraph "SoX I/O Functions"
        lsx_read_b_buf
        lsx_write_b_buf
        lsx_tell
        lsx_seeki
        lsx_unreadb
        lsx_filelength
    end
    
    subgraph "WavPack Callbacks"
        ft_read_b_buf
        ft_write_b_buf
        ft_tell
        ft_seek_abs
        ft_seek_rel
        ft_unreadb
        ft_filelength
        ft_is_seekable
    end
    
    lsx_read_b_buf --> ft_read_b_buf
    lsx_write_b_buf --> ft_write_b_buf
    lsx_tell --> ft_tell
    lsx_seeki --> ft_seek_abs
    lsx_seeki --> ft_seek_rel
    lsx_unreadb --> ft_unreadb
    lsx_filelength --> ft_filelength
```

Sources: [src/wavpack.c:37-60]()

### WavPack Format Handler

The WavPack format handler provides functions for reading, writing, and seeking within WavPack files:

| Function | Purpose |
|----------|---------|
| `start_read` | Initialize the WavPack decoder |
| `read_samples` | Read and convert samples |
| `stop_read` | Close the WavPack decoder |
| `start_write` | Initialize the WavPack encoder |
| `write_samples` | Convert and write samples |
| `stop_write` | Finalize and close the WavPack encoder |
| `seek` | Seek to a specific sample position |

Sources: [src/wavpack.c:62-187]()

## Other Compressed Formats

SoX supports several other compressed formats including:

1. **FLAC** - Free Lossless Audio Codec
2. **Ogg Vorbis** - Lossy compression format
3. **Opus** - High-quality, low-latency audio codec
4. **AMR-NB/WB** - Speech compression formats

Each format follows a similar implementation pattern, with format-specific adaptations.

## Common Implementation Patterns

All compressed format handlers in SoX follow a common pattern:

1. **Initialization**:
   - Check for and load required libraries
   - Initialize encoder/decoder state
   - Configure parameters based on input/output format specifications

2. **Sample Processing**:
   - For reading: Decode compressed data to SoX's internal format (`sox_sample_t`)
   - For writing: Convert from SoX's internal format to the format required by the encoder

3. **Metadata Handling**:
   - Read format-specific metadata (e.g., ID3 tags for MP3)
   - Write metadata from SoX's comment system to the appropriate format-specific metadata

4. **Cleanup**:
   - Free allocated resources
   - Close encoder/decoder states

Sources: [src/mp3.c:364-560](), [src/mp3.c:881-1138](), [src/wavpack.c:62-106](), [src/wavpack.c:108-180]()

## ID3 Tag Handling

MP3 files can contain ID3 tags for metadata. SoX provides functions to read and write these tags.

```mermaid
flowchart TD
    ReadTag["lsx_id3_read_tag()"] --> FindID3["Find ID3v1/ID3v2 tags"]
    FindID3 --> ParseTags["Parse tag contents"]
    ParseTags --> MapFields["Map to SoX comments"]
    
    WriteComments["write_comments()"] --> InitID3["id3tag_init()"]
    InitID3 --> SetFields["Set tag fields from comments"]
    SetFields --> WriteTags["Write tags to file"]
```

Sources: [src/id3.c:159-220](), [src/mp3-util.h:22-61]()

## Build Configuration Options

SoX's support for compressed formats depends on the availability of external libraries at build time. The configure script detects these libraries and enables the corresponding format handlers.

| Format | Required Library | Configure Option |
|--------|------------------|-----------------|
| MP3 (decoding) | libmad | `--with-mad` |
| MP3 (encoding) | libmp3lame | `--with-lame` |
| MP2 (encoding) | libtwolame | `--with-twolame` |
| FLAC | libFLAC | `--with-flac` |
| Ogg Vorbis | libvorbis | `--with-vorbis` |
| WavPack | libwavpack | `--with-wavpack` |

Dynamic loading of these libraries can be enabled with options like `--enable-dl-lame` to allow runtime loading of the libraries if available.

Sources: [src/mp3.c:16-22](), [src/mp3.c:24](), [src/wavpack.c:20-22]()

## Sample Rate and Channel Limitations

Different compressed formats have different limitations on supported sample rates and channel counts:

| Format | Sample Rate Limitations | Channel Limitations |
|--------|-------------------------|---------------------|
| MP3 | 8000, 11025, 12000, 16000, 22050, 24000, 32000, 44100, 48000 Hz | 1 (mono) or 2 (stereo) |
| FLAC | 1-655350 Hz | 1-8 channels |
| WavPack | 1-192000 Hz | 1-256 channels |
| Ogg Vorbis | 8000-192000 Hz | 1-255 channels |

These limitations are enforced by the respective format handlers and underlying libraries.

Sources: [src/mp3.c:445-456](), [src/wavpack.c:72-76]()

---

# Page: Device Drivers

# Device Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/alsa.c](src/alsa.c)
- [src/coreaudio.c](src/coreaudio.c)
- [src/cvsd.c](src/cvsd.c)
- [src/example4.c](src/example4.c)
- [src/flac.c](src/flac.c)
- [src/gsrt.c](src/gsrt.c)
- [src/oss.c](src/oss.c)
- [src/pulseaudio.c](src/pulseaudio.c)
- [src/sphere.c](src/sphere.c)
- [src/sunaudio.c](src/sunaudio.c)
- [src/vorbis.c](src/vorbis.c)

</details>



This page documents the audio device drivers in SoX, which provide interfaces to audio hardware for recording and playback. Device drivers in SoX are implemented as format handlers that read from or write to audio hardware rather than files. For information about file format handlers, see [Format Handlers](#4).

## Overview

Device drivers in SoX allow the library to interact directly with audio hardware for recording (input) and playback (output). Each driver translates between SoX's internal audio representation (`sox_sample_t`) and the format required by the specific audio hardware interface. SoX supports multiple device drivers across different operating systems.

```mermaid
flowchart TB
    subgraph "SoX Architecture"
        CLI["Command Line Interface"]
        LibSoX["libSoX Core"]
        FormatHandlers["Format Handlers"]
        DeviceDrivers["Device Drivers"]
    end

    subgraph "Device Drivers"
        ALSA["ALSA (Linux)"]
        OSS["OSS (Unix-like)"]
        SunAudio["Sun Audio"]
        CoreAudio["CoreAudio (macOS)"]
        PulseAudio["PulseAudio"]
    end

    LibSoX --> DeviceDrivers
    DeviceDrivers --> ALSA
    DeviceDrivers --> OSS
    DeviceDrivers --> SunAudio
    DeviceDrivers --> CoreAudio
    DeviceDrivers --> PulseAudio

    DeviceDrivers --> |"Input/Output"| AudioHardware["Audio Hardware"]
```

Sources: [src/alsa.c](src/alsa.c), [src/oss.c](src/oss.c), [src/sunaudio.c](src/sunaudio.c), [src/coreaudio.c](src/coreaudio.c), [src/pulseaudio.c](src/pulseaudio.c)

## Device Driver Architecture

Device drivers in SoX are implemented as specialized format handlers that use a common interface to interact with audio hardware. Each driver is registered using the `LSX_FORMAT_HANDLER` macro and provides implementations for initializing the device, reading/writing samples, and closing the device.

```mermaid
classDiagram
    class sox_format_handler_t {
        +char* name
        +char** names
        +unsigned flags
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
        +encodings[]
        +priv_size
    }

    class ALSAHandler {
        +setup()
        +read_()
        +write_()
        +stop()
        +stop_write()
    }

    class OSSHandler {
        +ossinit()
        +ossread()
        +osswrite()
        +ossstop()
    }

    class CoreAudioHandler {
        +setup()
        +read_samples()
        +write_samples()
        +startread()
        +stopread()
        +startwrite()
        +stopwrite()
    }

    class PulseAudioHandler {
        +setup()
        +read_samples()
        +write_samples()
        +startread()
        +stopread()
        +startwrite()
        +stopwrite()
    }

    class SunAudioHandler {
        +sunstartread()
        +sunstartwrite()
        +sunread()
        +sunwrite()
        +sunstop()
    }

    sox_format_handler_t <|-- ALSAHandler
    sox_format_handler_t <|-- OSSHandler
    sox_format_handler_t <|-- CoreAudioHandler
    sox_format_handler_t <|-- PulseAudioHandler
    sox_format_handler_t <|-- SunAudioHandler
```

Sources: [src/alsa.c:365-379](src/alsa.c:365-379), [src/oss.c:431-446](src/oss.c:431-446), [src/coreaudio.c:404-418](src/coreaudio.c:404-418), [src/pulseaudio.c:158-172](src/pulseaudio.c:158-172), [src/sunaudio.c:504-520](src/sunaudio.c:504-520)

### Common Interface and Registration

All device drivers implement a common interface defined by the `sox_format_handler_t` structure. This allows SoX to interact with different audio hardware through a consistent API. Each driver is registered using the `LSX_FORMAT_HANDLER` macro, which provides the handler with a name, supported encodings, and function pointers for operations like reading, writing, and device setup.

```
LSX_FORMAT_HANDLER(drivername)
{
  static char const * const names[] = {"drivername", "alias", NULL};
  static unsigned const write_encodings[] = {
    SOX_ENCODING_XXX, bits, 0,
    0};
  static sox_format_handler_t const handler = {SOX_LIB_VERSION_CODE,
    "Description of driver",
    names, SOX_FILE_DEVICE | SOX_FILE_NOSTDIO,
    startread, read_samples, stopread,
    startwrite, write_samples, stopwrite,
    NULL, write_encodings, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

Sources: [src/alsa.c:365-379](src/alsa.c:365-379), [src/oss.c:431-446](src/oss.c:431-446), [src/pulseaudio.c:158-172](src/pulseaudio.c:158-172)

### Device Driver Data Flow

The data flow for both reading (recording) and writing (playback) follows a similar pattern across all device drivers:

```mermaid
flowchart LR
    subgraph "Reading (Recording)"
        direction LR
        RInit["Initialize Device\nstartread()"] --> RConfig["Configure Parameters\n(rate, channels, format)"]
        RConfig --> RRead["Read Samples\nread_samples()"] --> RConvert["Convert to SoX format\n(sox_sample_t)"]
        RConvert --> RReturn["Return to SoX"]
    end

    subgraph "Writing (Playback)"
        direction LR
        WInit["Initialize Device\nstartwrite()"] --> WConfig["Configure Parameters\n(rate, channels, format)"]
        WConfig --> WConvert["Convert from SoX format\n(sox_sample_t)"]
        WConvert --> WWrite["Write Samples\nwrite_samples()"] --> WClose["Close when done\nstopwrite()"]
    end
```

Sources: [src/alsa.c:102-165](src/alsa.c:102-165), [src/alsa.c:182-260](src/alsa.c:182-260), [src/oss.c:61-251](src/oss.c:61-251)

## Supported Device Drivers

SoX includes several device drivers for different operating systems and audio interfaces:

| Driver | Operating System | File | Description |
|--------|------------------|------|-------------|
| ALSA | Linux | alsa.c | Advanced Linux Sound Architecture driver |
| OSS | Unix-like | oss.c | Open Sound System driver |
| Sun Audio | Solaris, *BSD | sunaudio.c | Sun/BSD audio device driver |
| CoreAudio | macOS | coreaudio.c | Apple CoreAudio driver |
| PulseAudio | Cross-platform | pulseaudio.c | PulseAudio client driver |

### ALSA Driver

The Advanced Linux Sound Architecture (ALSA) driver provides audio device support for Linux systems. It handles sample format negotiation with the hardware and supports a range of different sample formats and rates.

Key features:
- Supports multiple sample formats (8/16/24/32-bit)
- Supports both signed and unsigned encodings
- Handles sample rate negotiation with the hardware
- Manages buffer sizes to prevent underruns/overruns

```mermaid
flowchart TB
    subgraph "ALSA Driver Components"
        setup["setup()"] --> select_format["select_format()"]
        setup --> hardware_params["snd_pcm_hw_params_*()"]
        read_["read_()"] --> recover["recover()"]
        write_["write_()"] --> recover
        stop["stop()"]
        stop_write["stop_write()"] --> stop
    end

    subgraph "Private Data Structure"
        buf_len["Buffer length"]
        period["Period size"]
        pcm["PCM handle"]
        buffer["Sample buffer"]
        format["Current format"]
    end
```

Sources: [src/alsa.c:21-26](src/alsa.c:21-26), [src/alsa.c:102-165](src/alsa.c:102-165), [src/alsa.c:182-260](src/alsa.c:182-260), [src/alsa.c:262-342](src/alsa.c:262-342)

### OSS Driver

The Open Sound System (OSS) driver provides audio device support for Unix-like systems. OSS was the original audio system for Linux and is still used in some Unix variants.

Key features:
- Works on many Unix-like systems
- Supports 8-bit unsigned and 16/32-bit signed formats
- Automatic endian conversion when needed
- Fallback to supported formats if requested format is unavailable

```mermaid
flowchart TB
    subgraph "OSS Driver Components"
        ossinit["ossinit()"] --> format_detect["Format Detection"]
        ossinit --> device_setup["Device Configuration"]
        ossread["ossread()"] --> sample_conversion["Sample Conversion"]
        osswrite["osswrite()"] --> sample_conversion
        ossstop["ossstop()"]
    end
```

Sources: [src/oss.c:52-58](src/oss.c:52-58), [src/oss.c:61-251](src/oss.c:61-251), [src/oss.c:265-343](src/oss.c:265-343), [src/oss.c:345-429](src/oss.c:345-429)

### CoreAudio Driver

The CoreAudio driver provides audio device support for macOS systems. It uses Apple's CoreAudio API to interact with the audio hardware.

Key features:
- Native macOS audio support
- Uses a callback-based approach for both input and output
- Thread synchronization with mutex and condition variables
- Supports device enumeration and selection

```mermaid
flowchart TB
    subgraph "CoreAudio Driver Components"
        setup["setup()"] --> device_selection["Device Selection"]
        setup --> stream_setup["Audio Stream Setup"]
        setup --> callback_registration["Register Callbacks"]
        read_samples["read_samples()"] --> wait_for_data["Wait for Audio Data"]
        write_samples["write_samples()"] --> buffer_audio["Buffer Audio Data"]
        PlaybackIOProc["PlaybackIOProc() Callback"]
        RecIOProc["RecIOProc() Callback"]
    end

    PlaybackIOProc --> write_samples
    RecIOProc --> read_samples
```

Sources: [src/coreaudio.c:13-23](src/coreaudio.c:13-23), [src/coreaudio.c:119-284](src/coreaudio.c:119-284), [src/coreaudio.c:286-321](src/coreaudio.c:286-321), [src/coreaudio.c:336-378](src/coreaudio.c:336-378)

### PulseAudio Driver

The PulseAudio driver provides support for the PulseAudio sound server, which is common on Linux and other Unix-like systems. PulseAudio provides a high-level audio API with network transparency.

Key features:
- Cross-platform audio through PulseAudio server
- Simple API interface
- Default device discovery
- Error handling with descriptive messages

```mermaid
flowchart TB
    subgraph "PulseAudio Driver Components"
        setup["setup()"] --> pa_connect["Connect to Server"]
        setup --> pa_config["Configure Stream"]
        read_samples["read_samples()"] --> pa_read["pa_simple_read()"]
        write_samples["write_samples()"] --> pa_write["pa_simple_write()"]
        stopwrite["stopwrite()"] --> pa_drain["pa_simple_drain()"]
    end
```

Sources: [src/pulseaudio.c:11-13](src/pulseaudio.c:11-13), [src/pulseaudio.c:15-81](src/pulseaudio.c:15-81), [src/pulseaudio.c:97-116](src/pulseaudio.c:97-116), [src/pulseaudio.c:123-146](src/pulseaudio.c:123-146)

### Sun Audio Driver

The Sun Audio driver supports audio devices on Solaris and some BSD systems. It handles the Sun audio device API which is different from both OSS and ALSA.

Key features:
- Support for Sun/BSD audio devices
- Handles simple hardware limitations
- Supports u-law, A-law, and signed linear PCM
- Channel count limitations handling

Sources: [src/sunaudio.c:39-45](src/sunaudio.c:39-45), [src/sunaudio.c:54-202](src/sunaudio.c:54-202), [src/sunaudio.c:204-340](src/sunaudio.c:204-340)

## Device Driver Implementation

To understand how device drivers are implemented in SoX, let's examine the common structure across all drivers:

### Initialization and Configuration

All device drivers have an initialization function that:
1. Opens the audio device
2. Negotiates audio parameters (rate, channels, format)
3. Sets up internal buffers
4. Prepares the device for I/O

For example, the ALSA driver's `setup()` function:
```
static int setup(sox_format_t * ft)
{
  // 1. Open the audio device
  _(snd_pcm_open, (&p->pcm, ft->filename, ft->mode == 'r'? SND_PCM_STREAM_CAPTURE : SND_PCM_STREAM_PLAYBACK, 0));
  
  // 2. Negotiate parameters
  _(snd_pcm_hw_params_malloc, (&params));
  _(snd_pcm_hw_params_any, (p->pcm, params));
  _(snd_pcm_hw_params_set_access, (p->pcm, params, SND_PCM_ACCESS_RW_INTERLEAVED));
  
  // 3. Set format, rate, channels
  _(select_format, (&ft->encoding.encoding, &ft->encoding.bits_per_sample, mask, &p->format));
  _(snd_pcm_hw_params_set_format, (p->pcm, params, formats[p->format].alsa_fmt));
  
  // 4. Setup buffers and prepare device
  p->buf = lsx_malloc(p->buf_len * formats[p->format].bytes);
  
  return SOX_SUCCESS;
}
```

Sources: [src/alsa.c:102-165](src/alsa.c:102-165), [src/oss.c:61-251](src/oss.c:61-251), [src/coreaudio.c:119-284](src/coreaudio.c:119-284)

### Reading Audio Data

Device drivers implement a read function that:
1. Reads raw audio data from the device
2. Converts the data to SoX's internal format (`sox_sample_t`)
3. Handles any error conditions or underruns

For example, from the OSS driver:
```
static size_t ossread(sox_format_t* ft, sox_sample_t* pOutput, size_t cOutput)
{
  // 1. Read raw data from device
  while (cbOutputLeft) {
    cbRead = read(pPriv->device, pbOutput, cbOutputLeft);
    // Handle errors...
    cbOutputLeft -= cbRead;
    pbOutput += cbRead;
  }
  
  // 2. Convert to sox_sample_t format
  for (i = cRead; i != 0; i--) {
    pOutput[i - 1] = SOX_SIGNED_16BIT_TO_SAMPLE(
    ((sox_int16_t*)pOutput)[i - 1], dummy);
  }
  
  return cRead;
}
```

Sources: [src/oss.c:265-343](src/oss.c:265-343), [src/alsa.c:182-260](src/alsa.c:182-260), [src/coreaudio.c:286-321](src/coreaudio.c:286-321)

### Writing Audio Data

Device drivers implement a write function that:
1. Converts SoX's internal format (`sox_sample_t`) to the device's format
2. Writes the data to the device
3. Handles any error conditions or overruns

For example, from the ALSA driver:
```
static size_t write_(sox_format_t * ft, const sox_sample_t * buf, size_t len)
{
  // 1. Convert from sox_sample_t to device format
  while (i--) *buf1++ = SOX_SAMPLE_TO_SIGNED_16BIT(*buf++, ft->clips);
  
  // 2. Write to device and handle errors
  actual = snd_pcm_writei(p->pcm, p->buf + i * formats[p->format].bytes,
      (n - i) / ft->signal.channels);
  if (actual < 0 && recover(ft, p->pcm, (int)actual) < 0)
    return 0;
    
  return len;
}
```

Sources: [src/alsa.c:262-342](src/alsa.c:262-342), [src/oss.c:345-429](src/oss.c:345-429), [src/coreaudio.c:336-378](src/coreaudio.c:336-378)

### Cleanup

Device drivers implement a stop function that:
1. Flushes any remaining data
2. Closes the device properly
3. Frees any allocated memory

For example, from the CoreAudio driver:
```
static int stopwrite(sox_format_t * ft)
{
  // 1. Flush remaining data
  pthread_mutex_lock(&ac->mutex);
  while (ac->bufrdavail > 0)
    pthread_cond_wait(&ac->cond, &ac->mutex);
  pthread_mutex_unlock(&ac->mutex);
  
  // 2. Stop and close device
  AudioDeviceStop(ac->adid, PlaybackIOProc);
  AudioDeviceRemoveIOProc(ac->adid, PlaybackIOProc);
  
  // 3. Free resources
  pthread_cond_destroy(&ac->cond);
  pthread_mutex_destroy(&ac->mutex);
  free(ac->buf);
  
  return SOX_SUCCESS;
}
```

Sources: [src/coreaudio.c:380-402](src/coreaudio.c:380-402), [src/alsa.c:344-363](src/alsa.c:344-363), [src/oss.c:253-263](src/oss.c:253-263)

## Writing a Custom Device Driver

To implement a new device driver for SoX, you need to:

1. Create a private data structure for your driver
2. Implement the required handler functions:
   - `startread`/`startwrite`: Initialize and configure the device
   - `read_samples`/`write_samples`: Read/write audio samples
   - `stopread`/`stopwrite`: Clean up and close the device
3. Register the driver using the `LSX_FORMAT_HANDLER` macro

The basic template would look like:

```c
typedef struct {
  /* Private driver data */
  int device_handle;
  void* buffer;
  /* ... */
} priv_t;

static int startread(sox_format_t * ft) {
  /* Open and configure device for reading */
  return SOX_SUCCESS;
}

static size_t read_samples(sox_format_t * ft, sox_sample_t * buf, size_t len) {
  /* Read from device and convert to sox_sample_t */
  return samples_read;
}

static int stopread(sox_format_t * ft) {
  /* Close device, free resources */
  return SOX_SUCCESS;
}

/* Similarly implement startwrite, write_samples, stopwrite */

LSX_FORMAT_HANDLER(mydriver)
{
  static char const * const names[] = {"mydriver", NULL};
  static unsigned const write_encodings[] = {
    SOX_ENCODING_SIGN2, 16, 0,
    0};
  static sox_format_handler_t const handler = {SOX_LIB_VERSION_CODE,
    "My Custom Audio Driver",
    names, SOX_FILE_DEVICE | SOX_FILE_NOSTDIO,
    startread, read_samples, stopread,
    startwrite, write_samples, stopwrite,
    NULL, write_encodings, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

## Best Practices

When implementing a device driver for SoX, consider the following best practices:

1. **Robust error handling**: Check return values from all API calls and provide meaningful error messages.
2. **Format negotiation**: Be flexible in accepting different formats, and fall back gracefully when requested formats aren't supported.
3. **Buffer management**: Use appropriately sized buffers to prevent underruns and overruns.
4. **Resource cleanup**: Ensure all resources are properly freed in stop functions, even in error cases.
5. **Parameter validation**: Validate input parameters and provide sensible defaults.

Sources: [src/alsa.c](src/alsa.c), [src/oss.c](src/oss.c), [src/coreaudio.c](src/coreaudio.c), [src/pulseaudio.c](src/pulseaudio.c)

---

# Page: Effects System

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/biquad.c](src/biquad.c)
- [src/biquad.h](src/biquad.h)
- [src/biquads.c](src/biquads.c)
- [src/fade.c](src/fade.c)
- [src/pad.c](src/pad.c)
- [src/remix.c](src/remix.c)
- [src/repeat.c](src/repeat.c)
- [src/reverse.c](src/reverse.c)
- [src/silence.c](src/silence.c)
- [src/synth.c](src/synth.c)
- [src/trim.c](src/trim.c)

</details>



The Effects System is the core component in SoX that enables audio transformations through a chain of audio processing modules. It provides the architectural framework for defining, configuring, and executing audio effects like filters, signal generators, dynamic processors, and time-based effects.

For information about specific effect categories, see:
- [Signal Generation & Basic Processing](#5.1)
- [Filters](#5.2)
- [Dynamic Processing](#5.3)
- [Time & Phase Effects](#5.4)

For information about the overall processing pipeline that uses effects, see [I/O and Effects Processing Pipeline](#3.2).

## Effect Architecture

The Effects System uses a consistent architecture where each effect is defined by a handler structure and follows a standard lifecycle. This enables the uniform processing of audio through the effects chain.

### Effect Handler Structure

The fundamental building block of the Effects System is the `sox_effect_handler_t` structure, which defines the interface for each effect:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +name: char*
        +usage: char*
        +flags: unsigned
        +getopts(): int
        +start(): int
        +flow(): int
        +drain(): int
        +stop(): int
        +kill(): int
        +priv_size: size_t
    }
    
    sox_effect_handler_t <|-- synth_handler
    sox_effect_handler_t <|-- trim_handler
    sox_effect_handler_t <|-- silence_handler
    sox_effect_handler_t <|-- fade_handler
    sox_effect_handler_t <|-- biquad_handler
    
    class synth_handler {
        +name: "synth"
        +getopts(): synth_getopts()
        +start(): synth_start()
        +flow(): synth_flow()
    }
    
    class trim_handler {
        +name: "trim"
        +getopts(): parse()
        +start(): start()
        +flow(): flow()
    }
```

Each effect exports a function that returns a pointer to its handler structure. For example, the `synth` effect provides `lsx_synth_effect_fn()`, which returns a handler with function pointers to the effect's implementation functions.

Sources: [src/synth.c:669-677](), [src/trim.c:186-195](), [src/silence.c:675-685](), [src/fade.c:382-394]()

### Effect Lifecycle

Effects follow a standard lifecycle with these key functions:

1. **getopts** - Parses command-line options and initializes effect-specific data
2. **start** - Sets up resources once signal parameters are known
3. **flow** - Processes audio data from input to output buffers
4. **drain** - Processes any remaining data when input is exhausted
5. **stop** - Releases resources allocated in start
6. **kill** - Releases resources allocated in getopts

```mermaid
stateDiagram-v2
    [*] --> getopts: Parse command options
    getopts --> start: Initialize effect
    start --> flow: Process data blocks
    flow --> flow: More data
    flow --> drain: No more input
    drain --> stop: Clean up resources
    stop --> kill: Free option memory
    kill --> [*]
```

Sources: [src/synth.c:319-444](), [src/trim.c:58-120](), [src/silence.c:224-273](), [src/fade.c:116-201]()

## Audio Data Processing

Audio data flows through the effects chain in blocks, allowing SoX to handle files of arbitrary size without loading the entire file into memory. Each effect processes chunks of audio data through its `flow()` function.

### Flow Processing Model

The core of each effect is its `flow()` function, which processes input samples and produces output samples:

```mermaid
flowchart LR
    subgraph lsx_flow_loop["Typical flow() loop"]
        direction LR
        ibuf["Input buffer\nconst sox_sample_t*"] --> proc["Process samples\nbased on effect"] 
        proc --> obuf["Output buffer\nsox_sample_t*"]
        isamp["*isamp\ninput count"] --> update["Update counts"] 
        osamp["*osamp\noutput count"] --> update
    end
```

The input buffer contains samples from a previous effect (or the input file), and the output buffer will be passed to the next effect (or the output file). The function must update `*isamp` and `*osamp` to reflect the actual number of samples processed.

Sources: [src/synth.c:449-642](), [src/trim.c:122-154](), [src/silence.c:320-615](), [src/fade.c:207-283]()

### Drain Processing

When there is no more input data, the `drain()` function is called to produce any remaining output data. This is particularly important for effects that buffer or delay processing, like reverb or `reverse`:

```c
static int drain(sox_effect_t * effp, sox_sample_t * obuf, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  int i, j;

  /* Initialize tracking on first call */
  if (p->pos == 0) {
    fflush(p->tmp_file);
    p->pos = ftello(p->tmp_file);
    if (p->pos % sizeof(sox_sample_t) != 0) {
      lsx_fail("temporary file has incorrect size");
      return SOX_EOF;
    }
    p->pos /= sizeof(sox_sample_t);
  }
  
  /* Read samples from the end backwards */
  p->pos -= *osamp = min((off_t)*osamp, p->pos);
  fseeko(p->tmp_file, (off_t)(p->pos * sizeof(sox_sample_t)), SEEK_SET);
  if (fread(obuf, sizeof(sox_sample_t), *osamp, p->tmp_file) != *osamp) {
    lsx_fail("error reading temporary file: %s", strerror(errno));
    return SOX_EOF;
  }
  
  /* Reverse the samples */
  for (i = 0, j = *osamp - 1; i < j; ++i, --j) {
    sox_sample_t temp = obuf[i];
    obuf[i] = obuf[j];
    obuf[j] = temp;
  }
  
  return p->pos? SOX_SUCCESS : SOX_EOF;
}
```

Sources: [src/reverse.c:45-71](), [src/trim.c:156-174](), [src/silence.c:617-652](), [src/fade.c:288-324]()

## Effect Types

SoX provides a wide range of effects that can be organized into several categories. Each effect is implemented as a separate C file that defines the effect handler and implements the lifecycle functions.

### Effect Categories

| Category | Description | Examples |
|----------|-------------|----------|
| Signal Generation | Generate or synthesize audio signals | synth, pad |
| Filters | Modify frequency content | biquad, bandpass, lowpass, highpass |
| Dynamic Processing | Modify amplitude characteristics | compand, fade, norm |
| Time & Phase Effects | Modify timing or phase | reverse, echo, delay, phaser |
| Special Effects | Miscellaneous transformations | trim, silence, repeat |

Sources: [src/synth.c](), [src/biquad.c](), [src/biquads.c](), [src/fade.c](), [src/trim.c](), [src/silence.c](), [src/repeat.c](), [src/reverse.c]()

## Biquad Filtering Framework

Many of SoX's filter effects (lowpass, highpass, bandpass, etc.) are built on a common biquad filtering framework. This provides a unified approach to implementing digital filters.

### Biquad Filter Structure

A biquad filter is a second-order recursive filter with two poles and two zeros. The filter is defined by its coefficients (b0, b1, b2, a0, a1, a2) and its state (i1, i2, o1, o2):

```mermaid
flowchart LR
    in["Input Sample"] --> b0["×b0"]
    in --> z1["z⁻¹"]
    z1 --> b1["×b1"]
    z1 --> z2["z⁻¹"]
    z2 --> b2["×b2"]
    
    b0 --> sum((+))
    b1 --> sum
    b2 --> sum
    
    sum --> out["Output Sample"]
    out --> oz1["z⁻¹"]
    oz1 --> a1["×-a1"] --> sum
    oz1 --> oz2["z⁻¹"]
    oz2 --> a2["×-a2"] --> sum
```

The `lsx_biquad_flow()` function implements this filter structure efficiently:

```c
int lsx_biquad_flow(sox_effect_t * effp, const sox_sample_t *ibuf,
    sox_sample_t *obuf, size_t *isamp, size_t *osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  size_t len = *isamp = *osamp = min(*isamp, *osamp);
  while (len--) {
    double o0 = *ibuf*p->b0 + p->i1*p->b1 + p->i2*p->b2 - p->o1*p->a1 - p->o2*p->a2;
    p->i2 = p->i1, p->i1 = *ibuf++;
    p->o2 = p->o1, p->o1 = o0;
    *obuf++ = SOX_ROUND_CLIP_COUNT(o0, effp->clips);
  }
  return SOX_SUCCESS;
}
```

The framework provides various filter types through different coefficient calculations:

```c
switch (p->filter_type) {
  case filter_LPF: /* Low-pass filter */
    p->b0 =  (1 - cos(w0))/2;
    p->b1 =   1 - cos(w0);
    p->b2 =  (1 - cos(w0))/2;
    p->a0 =   1 + alpha;
    p->a1 =  -2*cos(w0);
    p->a2 =   1 - alpha;
    break;
    
  case filter_HPF: /* High-pass filter */
    p->b0 =  (1 + cos(w0))/2;
    p->b1 = -(1 + cos(w0));
    p->b2 =  (1 + cos(w0))/2;
    p->a0 =   1 + alpha;
    p->a1 =  -2*cos(w0);
    p->a2 =   1 - alpha;
    break;
    
  /* Other filter types... */
}
```

Sources: [src/biquad.c:145-157](), [src/biquad.h:17-78](), [src/biquads.c:217-306]()

## Effect Registration and Invocation

Each effect is registered with SoX by providing a function that returns a `sox_effect_handler_t` structure. This pattern enables a consistent interface for all effects:

```c
sox_effect_handler_t const * lsx_reverse_effect_fn(void)
{
  static sox_effect_handler_t handler = {
    "reverse", NULL, SOX_EFF_MODIFY, NULL, start, flow, drain, stop, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

SoX uses a similar pattern for many effects, creating handler functions like `lsx_trim_effect_fn()`, `lsx_silence_effect_fn()`, etc.

Effects use a variety of flags to indicate their capabilities:

| Flag | Description |
|------|-------------|
| SOX_EFF_MCHAN | Supports multiple channels |
| SOX_EFF_LENGTH | Affects audio length |
| SOX_EFF_MODIFY | Modifies audio without changing length |
| SOX_EFF_GAIN | Affects audio gain |
| SOX_EFF_PREC | Affects audio precision |

Sources: [src/reverse.c:80-86](), [src/trim.c:186-195](), [src/silence.c:675-689](), [src/fade.c:382-399](), [src/biquad.c:171-178](), [src/repeat.c:108-114]()

## Creating Custom Effects

Creating a new effect involves implementing the effect lifecycle functions and registering the effect with SoX:

1. Define a private data structure for the effect
2. Implement the lifecycle functions (getopts, start, flow, drain, stop, kill)
3. Create an effect handler structure
4. Register the effect with SoX

Here's a minimal template for a new effect:

```c
typedef struct {
  /* Private data for your effect */
} priv_t;

static int getopts(sox_effect_t * effp, int argc, char ** argv)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Parse command-line arguments */
  return SOX_SUCCESS;
}

static int start(sox_effect_t * effp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Initialize your effect */
  return SOX_SUCCESS;
}

static int flow(sox_effect_t * effp, const sox_sample_t * ibuf,
    sox_sample_t * obuf, size_t * isamp, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Process audio data */
  return SOX_SUCCESS;
}

static int drain(sox_effect_t * effp, sox_sample_t * obuf, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Process remaining data */
  return SOX_EOF; /* Return SOX_EOF when no more output */
}

static int stop(sox_effect_t * effp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Clean up resources */
  return SOX_SUCCESS;
}

sox_effect_handler_t const * lsx_myeffect_effect_fn(void)
{
  static sox_effect_handler_t handler = {
    "myeffect", "usage", SOX_EFF_MCHAN,
    getopts, start, flow, drain, stop, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

Sources: Derived from patterns in [src/reverse.c](), [src/trim.c](), [src/silence.c](), [src/fade.c]()

## Summary

The Effects System is a powerful and flexible framework for audio processing in SoX. It provides a consistent interface for effects, which makes it easy to create new effects and chain them together. By standardizing the effect lifecycle and data flow, SoX can effectively process audio through a variety of transformations while handling the complexities of audio data management.

Sources: All example files, particularly [src/synth.c](), [src/biquad.c](), [src/trim.c](), [src/silence.c](), [src/fade.c](), [src/repeat.c](), [src/reverse.c](), [src/remix.c](), [src/pad.c]()

---

# Page: Signal Generation & Basic Processing

# Signal Generation & Basic Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dcshift.c](src/dcshift.c)
- [src/fade.c](src/fade.c)
- [src/pad.c](src/pad.c)
- [src/repeat.c](src/repeat.c)
- [src/reverse.c](src/reverse.c)
- [src/silence.c](src/silence.c)
- [src/speed.c](src/speed.c)
- [src/stretch.c](src/stretch.c)
- [src/synth.c](src/synth.c)
- [src/trim.c](src/trim.c)
- [src/vol.c](src/vol.c)

</details>



This document covers the audio signal generation capabilities and basic processing effects in SoX. These form the foundation for creating and manipulating audio signals throughout the SoX pipeline. For more complex audio transformations like filters and dynamic processing, refer to [Filters](#5.2) and [Dynamic Processing](#5.3).

## Overview

SoX provides two major categories of functionality in this area:

1. **Signal Generation**: Creating audio signals from scratch using the `synth` effect
2. **Basic Processing**: Simple but powerful transformations that modify existing audio signals

The effects covered in this document include signal generation, trimming, silence detection/removal, volume adjustment, fading, padding with silence, repeating, DC offset manipulation, time stretching, and reversing audio.

```mermaid
flowchart LR
    subgraph "Signal Generation"
        Synth["synth"]
    end

    subgraph "Basic Processing"
        Time["Time-based\nEffects"]
        Amp["Amplitude\nEffects"]
        Speed["Time/Speed\nEffects"]
    end

    Time --> |includes| trim & silence & pad & repeat & reverse
    Amp --> |includes| vol & dcshift & fade
    Speed --> |includes| speed & stretch

    classDef defaultSection stroke:#333,stroke-width:1px
    class "Signal Generation" defaultSection
    class "Basic Processing" defaultSection
```

Sources: [src/synth.c:1-677](), [src/trim.c:1-217](), [src/silence.c:1-691](), [src/vol.c:1-185](), [src/fade.c:1-400](), [src/pad.c:1-181](), [src/repeat.c:1-115](), [src/dcshift.c:1-166](), [src/speed.c:1-74](), [src/stretch.c:1-327](), [src/reverse.c:1-87]()

## Signal Generation: The `synth` Effect

The `synth` effect is SoX's primary tool for generating audio signals. It supports multiple waveform types, combining methods, and parameter sweeping.

### Waveform Types and Architecture

```mermaid
classDiagram
    class synth_effect_handler {
        +lsx_synth_effect_fn()
        +struct handler
    }
    
    class ChannelType {
        <<enum>>
        +synth_sine
        +synth_square
        +synth_sawtooth
        +synth_triangle
        +synth_trapezium
        +synth_exp
        +synth_whitenoise
        +synth_tpdfnoise
        +synth_pinknoise
        +synth_brownnoise
        +synth_pluck
    }
    
    class CombineMode {
        <<enum>>
        +synth_create
        +synth_mix
        +synth_amod
        +synth_fmod
    }
    
    class SweepType {
        <<enum>>
        +Linear
        +Square
        +Exp
        +Exp_cycle
    }
    
    class channel_t {
        +type: type_t
        +combine: combine_t
        +freq, freq2, mult
        +sweep: sweep_t
        +offset, phase
        +p1, p2, p3
        +buffer: double*
    }
    
    class priv_t {
        +samples_done: uint64_t
        +samples_to_do: uint64_t
        +channels: channel_t*
        +number_of_channels: size_t
        +gain: double
    }
    
    synth_effect_handler --> priv_t : contains
    priv_t --> channel_t : contains
    channel_t --> ChannelType : uses
    channel_t --> CombineMode : uses
    channel_t --> SweepType : uses
```

Sources: [src/synth.c:35-50](), [src/synth.c:69-77](), [src/synth.c:81](), [src/synth.c:83-98](), [src/synth.c:102-113](), [src/synth.c:669-677]()

The `synth` effect supports the following waveform types:

1. **Tones**
   - **Sine**: Pure tone with a single frequency
   - **Square**: Rich in odd harmonics, with configurable duty cycle (p1)
   - **Sawtooth**: Contains all harmonics with linear rise and instantaneous fall
   - **Triangle**: Odd harmonics with configurable peak position (p1)
   - **Trapezium**: Customizable shape with separate rise (p1), hold, and fall periods (p2, p3)
   - **Exponential**: Exponential rise and fall, with configurable position of maximum (p1) and amplitude (p2)

2. **Noise**
   - **White noise**: Equal energy per Hz, random signal with flat spectrum
   - **TPDF noise**: Triangular probability density function noise for high-quality dithering
   - **Pink noise**: Equal energy per octave, natural-sounding noise
   - **Brown noise**: Energy decreases 6dB per octave, low-frequency-dominant noise

3. **Physical Models**
   - **Pluck**: Simulation of a plucked string, similar to Karplus-Strong synthesis

Sources: [src/synth.c:35-50](), [src/synth.c:490-569](), [src/synth.c:573-624]()

### Combining Methods

Synthesized waveforms can be combined with input audio in several ways:

- **Create** (`synth_create`): Generate a new signal (default)
- **Mix** (`synth_mix`): Mix generated signal with input at equal levels
- **AMOD** (`synth_amod`): Amplitude modulation, using the synth signal to modulate amplitude
- **FMOD** (`synth_fmod`): Frequency modulation, using input to modulate the synthesizer

Sources: [src/synth.c:69-77](), [src/synth.c:629-634]()

### Frequency Sweeping

The `synth` effect supports dynamic frequency changes over time:

- **Linear**: Linear change from frequency f1 to f2
- **Square**: Square-law change for more natural-sounding sweeps
- **Exponential**: Exponential change, similar to musical intervals
- **Exponential cycle**: Repeating exponential pattern for oscillations

Sources: [src/synth.c:81](), [src/synth.c:416-432](), [src/synth.c:466-486]()

### Signal Flow in the Synth Effect

```mermaid
flowchart TD
    Start[Start]
    --> ParseOptions["Parse options\ngetopts()"]
    --> Initialize["Initialize\nstart()"]
    --> Process["Process audio\nflow()"]
    --> Cleanup["Cleanup\nstop(), kill()"]
    --> End[End]
    
    subgraph "flow() Processing"
        direction LR
        Input["Get input\nsample"] --> WaveGen["Generate waveform\nbased on type"]
        WaveGen --> Combine["Combine with input\n(create/mix/amod/fmod)"]
        Combine --> Output["Output sample"]
    end
    
    subgraph "Waveform Generation"
        direction TB
        TypeCheck["Check signal type"]
        --> Tones["Tones\n(sine, square, etc.)"]
        & Noise["Noise\n(white, pink, etc.)"]
        & Pluck["Pluck\n(string model)"]
    end
    
    Process --> "flow() Processing"
    WaveGen --> "Waveform Generation"
```

Sources: [src/synth.c:319-445](), [src/synth.c:449-642]()

## Basic Processing Effects

### Time Domain Effects

#### Trim Effect

The `trim` effect cuts portions of audio based on specified positions. It can extract specific regions or remove unwanted parts.

```mermaid
flowchart LR
    Input["Input Audio"] --> Parse["Parse\nPositions"]
    Parse --> Build["Build\nCopy Regions"]
    Build --> Process["Process\nAudio Chunks"]
    Process --> Output["Output Audio"]
    
    subgraph "Internal State"
        direction TB
        Positions["Position array\n(start/end points)"]
        CurrentPos["Current position"]
        CopyState["Copying state\n(true/false)"]
    end
    
    Parse --> Positions
    Process --> CurrentPos
    Process --> CopyState
```

Sources: [src/trim.c:38-56](), [src/trim.c:122-154]()

#### Silence Effect

The `silence` effect detects and removes silence based on a configurable threshold and duration. It can operate at the beginning, end, or anywhere in the audio stream.

```mermaid
flowchart TD
    Input["Input Audio"] --> Mode{"Current Mode"}
    Mode -->|"SILENCE_TRIM"| TrimMode["Trim silence at beginning"]
    Mode -->|"SILENCE_COPY"| CopyMode["Check for silence during copy"]
    Mode -->|"SILENCE_TRIM_FLUSH"| FlushTrim["Flush buffered audio after trim"]
    Mode -->|"SILENCE_COPY_FLUSH"| FlushCopy["Flush buffered audio during copy"]
    Mode -->|"SILENCE_STOP"| Stop["Stop processing"]
    
    TrimMode & CopyMode --> Threshold{"Above\nThreshold?"}
    Threshold -->|"Yes"| Buffer["Buffer Audio"]
    Threshold -->|"No"| Discard["Discard/Reset"]
    
    Buffer -->|"Duration Reached"| ChangeMode["Change Mode"]
    ChangeMode --> Mode
    
    FlushTrim & FlushCopy --> Output["Output Audio"]
    Output --> Mode
```

Sources: [src/silence.c:66-77](), [src/silence.c:334-610]()

#### Pad Effect

The `pad` effect adds silence at specified positions in the audio. It can add silence at the beginning, end, or any specified point.

```mermaid
flowchart LR
    Input["Input Audio"] --> CheckPosition{"Check\nPosition"}
    CheckPosition -->|"Normal position"| Copy["Copy input to output"]
    CheckPosition -->|"Pad position reached"| Pad["Output zeros\n(silence)"]
    
    Copy & Pad --> Advance["Advance position"]
    Advance --> CheckPosition
    
    Copy --> Output["Output Audio"]
    Pad --> Output
```

Sources: [src/pad.c:117-153]()

#### Repeat Effect

The `repeat` effect repeats the entire input audio a specified number of times.

```mermaid
flowchart TB
    Start[Start] --> StoreAudio["Store input audio\nin temporary file"]
    StoreAudio --> RepeatLoop{"Repeat\nCount > 0?"}
    RepeatLoop -->|"Yes"| RewindFile["Rewind file"]
    RewindFile --> OutputFromFile["Output from\ntemporary file"]
    OutputFromFile --> DecCount["Decrement\ncount"]
    DecCount --> RepeatLoop
    RepeatLoop -->|"No"| End[End]
```

Sources: [src/repeat.c:59-73](), [src/repeat.c:75-98]()

#### Reverse Effect

The `reverse` effect reverses the audio data from end to beginning.

```mermaid
flowchart TB
    Start[Start] --> StoreAudio["Store all input audio\nin temporary file"]
    StoreAudio --> Process["Process in\nreverse order"]
    Process --> ReadFromEnd["Read samples\nfrom end of file"]
    ReadFromEnd --> ReverseOrder["Reverse sample order"]
    ReverseOrder --> Output["Output Audio"]
    Output --> CheckDone{"All\nProcessed?"}
    CheckDone -->|"No"| ReadFromEnd
    CheckDone -->|"Yes"| End[End]
```

Sources: [src/reverse.c:33-72]()

### Amplitude Effects

#### Volume Effect

The `vol` effect adjusts the volume of audio. It supports different scaling methods and an optional limiter.

```mermaid
flowchart LR
    Input["Input Audio"] --> ScalingType{"Scaling\nType"}
    ScalingType -->|"Amplitude"| Linear["Linear scaling"]
    ScalingType -->|"Power"| Power["Power scaling"]
    ScalingType -->|"dB"| Decibel["Decibel scaling"]
    
    Linear & Power & Decibel --> Limiter{"Use\nLimiter?"}
    Limiter -->|"Yes"| LimitProcessing["Apply limiting\nto peaks"]
    Limiter -->|"No"| NoLimit["Direct scaling"]
    
    LimitProcessing & NoLimit --> Output["Output Audio"]
```

Sources: [src/vol.c:62-89](), [src/vol.c:110-165]()

#### DC Shift Effect

The `dcshift` effect adds a constant DC offset to the audio. It can be used to center waveforms or add bias.

```mermaid
flowchart LR
    Input["Input Audio"] --> AddOffset["Add DC offset"]
    AddOffset --> Limiter{"Use\nLimiter?"}
    Limiter -->|"Yes"| LimitProcessing["Apply limiting\nto peaks"]
    Limiter -->|"No"| NoLimit["Direct output"]
    
    LimitProcessing & NoLimit --> ClipCheck["Check for clipping"]
    ClipCheck --> Output["Output Audio"]
```

Sources: [src/dcshift.c:77-129]()

#### Fade Effect

The `fade` effect applies fade-ins and fade-outs with various curve shapes. It's useful for smoothing the beginning or end of audio.

```mermaid
flowchart TD
    Input["Input Audio"] --> Position{"Check\nPosition"}
    Position -->|"In fade-in range"| FadeIn["Apply fade-in"]
    Position -->|"In steady range"| NoFade["No fade (pass through)"]
    Position -->|"In fade-out range"| FadeOut["Apply fade-out"]
    Position -->|"Outside range"| Zero["Output zero"]
    
    FadeIn & NoFade & FadeOut & Zero --> CurveType{"Curve\nType"}
    CurveType -->|"Linear"| Linear["Linear curve"]
    CurveType -->|"Quarter sine"| Quarter["Quarter sine curve"]
    CurveType -->|"Half sine"| Half["Half sine curve"]
    CurveType -->|"Logarithmic"| Log["Logarithmic curve"]
    CurveType -->|"Parabolic"| Para["Parabolic curve"]
    
    Linear & Quarter & Half & Log & Para --> Output["Output Audio"]
```

Sources: [src/fade.c:14-22](), [src/fade.c:207-283](), [src/fade.c:343-379]()

### Time and Speed Effects

#### Speed Effect

The `speed` effect changes both tempo and pitch together by adjusting the sample rate.

```mermaid
flowchart LR
    Input["Input Audio"] --> ParseFactor["Parse speed factor"]
    ParseFactor --> AdjustRate["Adjust output sample rate\n(input_rate × factor)"]
    AdjustRate --> Process["Process audio\n(simple copy, rate conversion\nhappens externally)"]
    Process --> Output["Output Audio\n(with new rate)"]
```

Sources: [src/speed.c:31-64]()

#### Stretch Effect

The `stretch` effect changes tempo without affecting pitch. It uses windowing and cross-fading to maintain the original pitch.

```mermaid
flowchart TD
    Input["Input Audio"] --> Parse["Parse stretch factor\nand window options"]
    Parse --> Initialize["Initialize buffers\nand parameters"]
    Initialize --> Process["Process audio"]
    Process --> Fill["Fill input buffer"]
    Fill --> WindowFade["Apply window\nand cross-fade"]
    WindowFade --> Shift["Shift buffers\nby different amounts\nfor input and output"]
    Shift --> Output["Output Audio"]
    
    subgraph "Key Parameters"
        direction LR
        Factor["Stretch factor"]
        Window["Window size (ms)"]
        Shift["Shift ratio"]
        Fade["Fade ratio"]
    end
```

Sources: [src/stretch.c:59-122](), [src/stretch.c:188-203]()

## Effect Implementation Architecture

All effects in this category follow the standard SoX effect handler pattern:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +name: char*
        +usage: char*
        +flags: int
        +getopts(effp, argc, argv): int
        +start(effp): int
        +flow(effp, ibuf, obuf, isamp, osamp): int
        +drain(effp, obuf, osamp): int
        +stop(effp): int
        +kill(effp): int
        +priv_size: size_t
    }
    
    class sox_effect_t {
        +handler: sox_effect_handler_t*
        +in_signal: sox_signalinfo_t
        +out_signal: sox_signalinfo_t
        +clips: unsigned long
        +flow: int
        +priv: void*
    }
    
    sox_effect_t --> sox_effect_handler_t : uses
    
    class Effect_Registration {
        <<function>>
        +lsx_synth_effect_fn()
        +lsx_trim_effect_fn()
        +lsx_silence_effect_fn()
        +lsx_fade_effect_fn()
        +lsx_repeat_effect_fn()
        +lsx_vol_effect_fn()
        +lsx_pad_effect_fn()
        +lsx_speed_effect_fn()
        +lsx_stretch_effect_fn()
        +lsx_dcshift_effect_fn()
        +lsx_reverse_effect_fn()
    }
    
    Effect_Registration --> sox_effect_handler_t : returns
```

Sources: [src/synth.c:669-677](), [src/trim.c:186-195](), [src/silence.c:675-690](), [src/fade.c:382-399](), [src/repeat.c:108-114](), [src/vol.c:178-184](), [src/pad.c:173-180](), [src/speed.c:66-73](), [src/stretch.c:315-326](), [src/dcshift.c:148-165](), [src/reverse.c:80-86]()

### Effect Lifecycle

Each effect follows a standard lifecycle:

1. **getopts**: Parse and validate command-line options
2. **start**: Initialize effect state, allocate resources
3. **flow**: Process audio data as it flows through the effect chain
4. **drain**: Output any remaining audio at the end (optional)
5. **stop**: Clean up resources and finalize processing
6. **kill**: Free any allocated memory

### Flow Processing Pattern

Most effects use a common pattern in their flow processing:

```mermaid
flowchart LR
    Input["Input\nBuffer"] --> Process["Process\nSamples"]
    Process --> Output["Output\nBuffer"]
    
    subgraph "Common Flow Operations"
        direction TB
        Length["Determine processing length"]
        Transform["Transform samples\nbased on effect type"]
        Update["Update internal state"]
        Report["Report samples\nprocessed"]
    end
    
    Process --> "Common Flow Operations"
```

Sources: [src/synth.c:449-642](), [src/trim.c:122-154](), [src/vol.c:110-165]()

## Summary

SoX's Signal Generation & Basic Processing effects provide the foundation for audio manipulation in the SoX toolkit. The `synth` effect offers powerful signal generation capabilities, while the basic processing effects provide essential transformations that can be combined to achieve more complex audio processing tasks.

These effects share a common architecture and lifecycle but differ in their specific audio processing algorithms. Understanding these components is essential for using SoX effectively for audio generation and manipulation.

---

# Page: Filters

# Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/biquad.c](src/biquad.c)
- [src/biquad.h](src/biquad.h)
- [src/biquads.c](src/biquads.c)
- [src/dft_filter.c](src/dft_filter.c)
- [src/dft_filter.h](src/dft_filter.h)
- [src/dither.c](src/dither.c)
- [src/dither.h](src/dither.h)
- [src/effects_i_dsp.c](src/effects_i_dsp.c)
- [src/loudness.c](src/loudness.c)
- [src/remix.c](src/remix.c)
- [src/sinc.c](src/sinc.c)

</details>



This page documents the various audio filter implementations in SoX (Sound eXchange). Filters are essential components for audio processing, allowing selective frequency manipulation, noise shaping, and signal enhancement. For information on other signal processing effects, see [Effects System](#5) and [Dynamic Processing](#5.3).

## Overview

SoX provides several types of audio filters implemented with different techniques to accommodate various audio processing needs.

```mermaid
flowchart TD
    Filters["SoX Filters"] --> IIR["IIR Filters (Recursive)"]
    Filters --> FIR["FIR Filters (Non-recursive)"]
    Filters --> FreqDomain["Frequency Domain Filters"]
    
    IIR --> Biquad["Biquad Filters"]
    Biquad --> LPF["Low-Pass"]
    Biquad --> HPF["High-Pass"]
    Biquad --> BPF["Band-Pass"]
    Biquad --> BRF["Band-Reject"]
    Biquad --> APF["All-Pass"]
    Biquad --> EQ["Parametric EQ"]
    Biquad --> Shelf["Shelving Filters"]
    
    FIR --> Sinc["Sinc Filters"]
    FIR --> Dither["Dithering Filters"]
    
    FreqDomain --> DFT["DFT-based Filters"]
    DFT --> Loudness["Loudness Filter"]
```

Sources: [src/biquad.h](), [src/biquads.c](), [src/dft_filter.h](), [src/sinc.c](), [src/dither.c]()

## Biquad Filters

Biquad filters are the primary filter type in SoX, implemented as second-order IIR (Infinite Impulse Response) filters. The name "biquad" comes from "bi-quadratic," referring to the two quadratic terms in their transfer function.

### Implementation Architecture

```mermaid
flowchart LR
    Input["Input Sample"] --> Mul1["×"]
    Mul1 --> Add1["Σ"]
    Add1 --> Output["Output Sample"]
    
    z1["z⁻¹"] --> Mul2["×"]
    z1 --> z2["z⁻¹"]
    z2 --> Mul3["×"]
    
    z1Out["z⁻¹"] --> Mul4["×"]
    z1Out --> z2Out["z⁻¹"]
    z2Out --> Mul5["×"]
    
    Mul2 --> Add1
    Mul3 --> Add1
    Mul4 --"Subtract"--> Add1
    Mul5 --"Subtract"--> Add1
    
    Output --> z1Out
    Input --> z1
    
    b0["b0"] --> Mul1
    b1["b1"] --> Mul2
    b2["b2"] --> Mul3
    a1["a1"] --> Mul4
    a2["a2"] --> Mul5
```

Biquad filters implement the difference equation:
```
y[n] = b0*x[n] + b1*x[n-1] + b2*x[n-2] - a1*y[n-1] - a2*y[n-2]
```

Where:
- x[n] is the input signal
- y[n] is the output signal
- b0, b1, b2, a1, a2 are filter coefficients that vary by filter type

Sources: [src/biquad.c:144-157](), [src/biquad.h:54-69]()

### Filter Types

SoX implements the following biquad filter types:

| Filter Type | Description | Command-line Option |
|-------------|-------------|---------------------|
| Low-pass | Attenuates frequencies above cutoff | `lowpass [-1|-2] frequency [width]` |
| High-pass | Attenuates frequencies below cutoff | `highpass [-1|-2] frequency [width]` |
| Band-pass | Passes frequencies within a range | `bandpass [-c] frequency width` |
| Band-reject | Blocks frequencies within a range | `bandreject frequency width` |
| All-pass | Alters phase without changing amplitude | `allpass [-1|-2] frequency width` |
| Parametric EQ | Boosts/cuts at specific frequency | `equalizer frequency width gain` |
| Low Shelf | Boosts/cuts frequencies below cutoff | `bass gain [frequency [width]]` |
| High Shelf | Boosts/cuts frequencies above cutoff | `treble gain [frequency [width]]` |
| RIAA | Standard equalization for vinyl | `riaa` |
| De-emphasis | CD/DAT de-emphasis | `deemph` |

Sources: [src/biquads.c:220-416](), [src/biquad.h:24-42]()

### Width Specifications

Biquad filters support several methods for specifying filter width:

| Width Type | Symbol | Description |
|------------|--------|-------------|
| Bandwidth (Hz) | h | Width in Hz |
| Bandwidth (kHz) | k | Width in kHz |
| Bandwidth (octaves) | o | Width in octaves |
| Q factor | q | Quality factor (default for many filters) |
| Slope | s | Shelf transition steepness (0 to 1) |

Sources: [src/biquad.c:23-31](), [src/biquads.c:193-214]()

### Coefficient Calculation

Biquad filter coefficients are calculated based on:
- Filter type (lowpass, highpass, etc.)
- Cutoff/center frequency
- Width parameter (Q, bandwidth, or slope)
- Gain (for EQ and shelving filters)

The implementation uses proper coefficient normalization to maintain numerical stability.

```mermaid
flowchart TD
    Start["Start Filter"] --> Normalize["Normalize Coefficients<br>b0/a0, b1/a0, etc."]
    Normalize --> InitState["Initialize Filter State<br>o1=0, o2=0, i1=0, i2=0"]
    InitState --> Ready["Filter Ready to Process"]
```

Sources: [src/biquads.c:157-390](), [src/biquad.c:61-73]()

## Sinc Filters

Sinc filters are windowed sinc FIR (Finite Impulse Response) filters that provide excellent frequency response with steep transition bands.

### Features

- Precise cutoff frequency control
- Configurable transition bandwidth
- Adjustable stop-band attenuation
- Phase control (minimum, linear, or mixed)
- Support for both lowpass and highpass configurations

```mermaid
flowchart LR
    Options["Filter Options<br>-a: attenuation<br>-b: beta<br>-p: phase<br>-t: transition width<br>-n: number of taps"] --> Design["Design FIR Filter<br>using Kaiser Window"]
    Design --> DFT["Convert to<br>DFT Filter"]
    DFT --> Apply["Apply to Audio"]
```

Sources: [src/sinc.c:29-99](), [src/sinc.c:100-144]()

### Implementation

The sinc filter uses a DFT-based implementation for efficient processing:
1. Design windowed sinc FIR filter coefficients
2. Convert to frequency domain representation
3. Process audio using overlap-add convolution

Sources: [src/sinc.c:72-98](), [src/dft_filter.c:26-37](), [src/dft_filter.c:50-75]()

## Dithering Filters

Dithering is a technique used when reducing bit depth to minimize quantization distortion. SoX provides various noise-shaping algorithms to optimize the perceptual impact of dithering.

### Noise Shaping Filters

SoX implements several noise-shaping filter types:

| Filter Name | Description |
|-------------|-------------|
| Lipshitz | Classic noise-shaping filter |
| F-weighted | Frequency-weighted noise shaping |
| Modified E-weighted | Modified E-curve noise shaping |
| Improved E-weighted | Improved E-curve noise shaping |
| Gesemann | Optimized by Gerhard Gesemann |
| Shibata | Perceptually optimized noise shaping |
| Low/High Shibata | Variants optimized for different content |

```mermaid
flowchart TD
    Input["Input Sample<br>(high precision)"] --> AddDither["Add Dither<br>(RANQD1)"]
    AddDither --> Quantize["Quantize to<br>Target Bit Depth"]
    Quantize --> Output["Output Sample<br>(lower precision)"]
    
    Quantize --> CalculateError["Calculate<br>Quantization Error"]
    CalculateError --> FilterError["Apply Noise<br>Shaping Filter"]
    FilterError --> Feedback["Feedback to<br>Next Sample"]
    Feedback --> AddDither
```

Sources: [src/dither.c:28-42](), [src/dither.c:53-248]()

### Auto-detection

The dithering system can automatically detect whether dithering is needed based on input signal characteristics:

```
if (input resolution <= output resolution || output precision > 24)
    dithering not needed
```

The system can also dynamically enable/disable dithering during processing if the `-a` option is specified.

Sources: [src/dither.c:313-330](), [src/dither.c:362-373]()

## DFT Filters

DFT (Discrete Fourier Transform) filters provide a framework for implementing arbitrary frequency response filters. They are used internally by the sinc and loudness filters.

### Architecture

```mermaid
flowchart LR
    Input["Input Signal"] --> InputBuffer["Input FIFO Buffer"]
    InputBuffer --> OverlapAdd["Overlap-Add<br>Processing"]
    OverlapAdd --> FFT["Forward FFT"]
    FFT --> Multiply["Multiply by<br>Filter Response"]
    Multiply --> IFFT["Inverse FFT"]
    IFFT --> OutputBuffer["Output FIFO Buffer"]
    OutputBuffer --> Output["Output Signal"]
```

Sources: [src/dft_filter.h:5-14](), [src/dft_filter.c:39-75]()

### Implementation

The DFT filter implementation:
1. Buffers input samples in a FIFO
2. Processes blocks using the overlap-add method
3. Applies FFT to convert to frequency domain
4. Multiplies by filter frequency response
5. Applies inverse FFT to return to time domain
6. Overlaps and adds consecutive blocks

Sources: [src/dft_filter.c:49-76](), [src/dft_filter.c:78-117]()

## Loudness Filter

The loudness filter implements ISO 226 equal-loudness contours to adjust the frequency response based on human hearing perception.

### Features

- Frequency response following equal-loudness contours
- Adjustable gain and reference level
- Filter design based on psychoacoustic research

Sources: [src/loudness.c:46-95](), [src/loudness.c:99-116]()

## Common Filter Parameters

Most SoX filters share these common parameters:

| Parameter | Description |
|-----------|-------------|
| Frequency | Cutoff or center frequency in Hz |
| Width | Filter width/bandwidth (various units) |
| Gain | Amount of boost/cut in dB |
| Order | Filter steepness (primarily for lowpass/highpass) |

Sources: [src/biquad.c:34-58](), [src/biquads.c:68-110]()

## Filter Effects Flow

```mermaid
flowchart TD
    Start["Effect Start"] --> ParseOpts["Parse Options"]
    ParseOpts --> CalcCoeffs["Calculate Coefficients"]
    CalcCoeffs --> InitState["Initialize Filter State"]
    InitState --> Process["Process Audio<br>Sample by Sample"]
    Process --> OutputAudio["Output Filtered Audio"]
```

Sources: [src/biquad.c:145-156](), [src/dft_filter.c:78-97](), [src/dither.c:294-330]()

---

# Page: Dynamic Processing

# Dynamic Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chorus.c](src/chorus.c)
- [src/compand.c](src/compand.c)
- [src/echo.c](src/echo.c)
- [src/echos.c](src/echos.c)
- [src/flanger.c](src/flanger.c)
- [src/mcompand.c](src/mcompand.c)
- [src/noiseprof.c](src/noiseprof.c)
- [src/noisered.c](src/noisered.c)
- [src/phaser.c](src/phaser.c)
- [src/reverb.c](src/reverb.c)
- [src/stat.c](src/stat.c)

</details>



Dynamic processing in SoX refers to audio effects that manipulate the dynamic range (the difference between quietest and loudest parts) of audio signals. These effects include compressors, expanders, noise reduction tools, and analysis utilities. For spatial effects and time-based modulation, see [Time & Phase Effects](#5.4).

This document covers the following effects in the SoX dynamic processing subsystem:
- Compressor/Expander (compand)
- Multi-band Compressor/Expander (mcompand)
- Noise Profiling and Reduction (noiseprof, noisered)
- Statistical Analysis (stat)

## Dynamic Processing Architecture

Dynamic processors in SoX follow the standard effect architecture, implementing the `sox_effect_handler_t` interface with specialized processing for amplitude manipulation.

### Signal Flow in Dynamic Processors

```mermaid
flowchart LR
    Input["Input Signal"] --> Detector["Level Detector"]
    Detector -->|"current_level"| GainComputer["Gain Computer"]
    GainComputer -->|"gain"| GainControl["Gain Control"]
    Input --> Delay["Delay Buffer (optional)"]
    Delay --> GainControl
    GainControl --> Output["Output Signal"]
    
    subgraph "Controller Parameters"
        Attack["Attack Time"]
        Decay["Decay Time"]
        TransferFunction["Transfer Function"]
    end
    
    Attack --> Detector
    Decay --> Detector
    TransferFunction --> GainComputer
```

Sources: [src/compand.c:174-183](), [src/mcompand.c:264-273]()

The processing steps for dynamic range processors are:

1. **Level Detection**: Tracking the amplitude envelope of the signal using attack and decay rates
2. **Gain Computation**: Determining the appropriate gain based on the detected level
3. **Gain Application**: Applying the computed gain to the signal

## Compander (compand)

The compand effect is a combined compressor and expander that manipulates dynamic range based on a configurable transfer function.

```mermaid
flowchart LR
    ibuf["Input Buffer"] -->|"samples"| VolumeDetect["Volume Detection"]
    VolumeDetect -->|"level_in_lin"| TransferFn["Transfer Function"]
    TransferFn -->|"level_out_lin"| Gain["Apply Gain"]
    ibuf -->|"delay_buf[delay_buf_ptr]"| DelayBuf["Delay Buffer"]
    DelayBuf -->|"delayed samples"| Gain
    Gain -->|"processed samples"| obuf["Output Buffer"]
    
    attack["Attack Rate"] --> VolumeDetect
    decay["Decay Rate"] --> VolumeDetect
    transferPoints["Transfer Points"] --> TransferFn
```

Sources: [src/compand.c:184-244](), [src/compand.c:246-264]()

### Key Data Structures

```c
typedef struct {
  sox_compandt_t transfer_fn;
  struct {
    double attack_times[2]; /* 0:attack_time, 1:decay_time */
    double volume;          /* Current "volume" of each channel */
  } * channels;
  double delay;             /* Delay to apply before companding */
  sox_sample_t *delay_buf;  /* Delay buffer for lookahead */
  ptrdiff_t delay_buf_size; /* Size of delay buffer */
  ptrdiff_t delay_buf_index; /* Current position in delay buffer */
  ptrdiff_t delay_buf_cnt;  /* Number of active samples in delay buffer */
  int delay_buf_full;       /* Flag indicating buffer state */
} priv_t;
```

Source: [src/compand.c:46-65]()

### Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| attack,decay | Response times in seconds | 0.3,0.8 |
| [soft-knee-dB:]in-dB,out-dB | Transfer function points | 6:-70,-60,-20 |
| gain | Output gain in dB | -5 |
| initial-volume | Starting volume in dB | -90 |
| delay | Lookahead time in seconds | 0.2 |

Source: [src/compand.c:36-39]()

### Process Flow

1. `doVolume()` updates volume tracking based on input level and attack/decay rates
2. `lsx_compandt()` applies the transfer function to map input level to output level
3. The computed gain is applied to the input signal, with optional delay
4. Processed samples are stored in the output buffer

## Multi-band Compander (mcompand)

The mcompand effect divides the audio into frequency bands and applies independent compression to each band.

```mermaid
flowchart LR
    ibuf["Input Buffer"] --> Split["Crossover Filters"]
    Split -->|"band_buf1"| Band1["Band 1 Compander"]
    Split -->|"band_buf2"| Band2["Band 2 Compander"]
    Split -->|"band_buf3"| BandN["Band N Compander"]
    
    Band1 -->|"processed band 1"| Sum["Sum All Bands"]
    Band2 -->|"processed band 2"| Sum
    BandN -->|"processed band N"| Sum
    
    Sum -->|"final output"| obuf["Output Buffer"]
    
    subgraph "Per-band Parameters"
        Attack1["Attack Rate 1"]
        Decay1["Decay Rate 1"]
        Transfer1["Transfer Function 1"]
        
        AttackN["Attack Rate N"]
        DecayN["Decay Rate N"]
        TransferN["Transfer Function N"]
    end
    
    Attack1 --> Band1
    Decay1 --> Band1
    Transfer1 --> Band1
    
    AttackN --> BandN
    DecayN --> BandN
    TransferN --> BandN
```

Sources: [src/mcompand.c:360-412](), [src/mcompand.c:414-455]()

### Key Data Structures

```c
typedef struct {
  sox_compandt_t transfer_fn;
  size_t expectedChannels;
  double *attackRate;       /* Array of attack rates */
  double *decayRate;        /* Array of decay rates */
  double *volume;           /* Current "volume" of each channel */
  double delay;             /* Delay to apply before companding */
  double topfreq;           /* Upper bound crossover frequency */
  crossover_t filter;       /* Crossover filter for this band */
  sox_sample_t *delay_buf;  /* Delay buffer */
  size_t delay_size;        /* Size of delay buffer in samples */
  ptrdiff_t delay_buf_ptr;  /* Index into delay buffer */
  size_t delay_buf_cnt;     /* Active entries in delay buffer */
} comp_band_t;

typedef struct {
  size_t nBands;            /* Number of frequency bands */
  sox_sample_t *band_buf1, *band_buf2, *band_buf3; /* Band buffers */
  size_t band_buf_len;      /* Length of band buffers */
  size_t delay_buf_size;    /* Size of delay buffer */
  comp_band_t *bands;       /* Array of band processors */
} priv_t;
```

Sources: [src/mcompand.c:52-67](), [src/mcompand.c:69-77]()

### Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| compand_args | Parameters for each band's compander | "0.3,0.8 6:-70,-60,-20 -5" |
| crossover_freq | Frequency boundary between bands (Hz) | 1000 |

Source: [src/mcompand.c:512-518]()

### Process Flow

1. `crossover_flow()` splits the input signal into frequency bands
2. Each band is processed by its own compander using `sox_mcompand_flow_1()`
3. The processed bands are summed to create the final output
4. The combined signal is stored in the output buffer

## Noise Profiling and Reduction

SoX implements noise reduction as a two-step process:

1. `noiseprof`: Analyzes a noise sample to create a statistical profile
2. `noisered`: Uses the profile to reduce noise in audio

```mermaid
flowchart TB
    subgraph "Noise Profiling (noiseprof)"
        NoiseSample["Noise Sample"] --> Windows["Split into Windows"]
        Windows --> FFTProf["FFT Analysis"]
        FFTProf --> LogPower["Log Power Spectrum"]
        LogPower --> ProfileFile["Write Profile File"]
    end
    
    subgraph "Noise Reduction (noisered)"
        AudioInput["Audio Input"] --> AudioWindows["Split into Windows"]
        AudioWindows --> FFTRed["FFT Analysis"]
        ProfileFile -->|"load"| LoadProfile["Load Profile"]
        FFTRed --> SpectralSubtract["Apply Spectral Gate"]
        LoadProfile -->|"thresholds"| SpectralSubtract
        SpectralSubtract --> IFFT["Inverse FFT"]
        IFFT --> OverlapAdd["Overlap-Add"]
        OverlapAdd --> CleanOutput["Clean Audio Output"]
    end
```

Sources: [src/noiseprof.c:94-143](), [src/noisered.c:141-213]()

### Key Data Structures

For noise profiling:
```c
typedef struct {
    float *sum;             /* Sum of log power for each frequency bin */
    int   *profilecount;    /* Count of samples for each frequency bin */
    float *window;          /* Current processing window */
} chandata_t;
```

For noise reduction:
```c
typedef struct {
    float *window;          /* Current processing window */
    float *lastwindow;      /* Previous window for overlap-add */
    float *noisegate;       /* Noise profile threshold for each bin */
    float *smoothing;       /* Smoothing coefficients for each bin */
} chandata_t;
```

Sources: [src/noiseprof.c:27-32](), [src/noisered.c:18-23]()

### Parameters

| Effect | Parameter | Description | Range |
|--------|-----------|-------------|-------|
| noiseprof | profile-file | File to store noise profile | Filename |
| noisered | profile-file | File containing noise profile | Filename |
| noisered | amount | Noise reduction strength | 0.0-1.0 |

Sources: [src/noiseprof.c:45-56](), [src/noisered.c:60-76]()

### Process Flow

Noise profiling:
1. Audio is processed in overlapping windows
2. FFT analysis generates power spectrum for each window
3. Log power values are accumulated and averaged
4. Statistical profile is written to a file

Noise reduction:
1. Audio is processed in overlapping windows
2. FFT analysis generates spectrum for each window
3. Spectral gating attenuates frequencies matching the noise profile
4. Inverse FFT and overlap-add reconstruct the filtered signal

## Statistical Analysis (stat)

The stat effect analyzes audio without modifying it, providing detailed statistics about the signal.

```mermaid
flowchart LR
    ibuf["Input Buffer"] --> Analyzer["Audio Analyzer"]
    Analyzer -->|"unchanged"| obuf["Output Buffer"]
    
    Analyzer --> MinMax["Min/Max Amplitude"]
    Analyzer --> RMS["RMS Amplitude"]
    Analyzer --> Freq["Frequency Analysis"]
    Analyzer --> Delta["Delta Statistics"]
    
    MinMax --> Report["Generate Report"]
    RMS --> Report
    Freq --> Report
    Delta --> Report
```

Source: [src/stat.c:131-199]()

### Key Data Structure

```c
typedef struct {
  double min, max, mid;     /* Amplitude statistics */
  double asum;              /* Sum of absolute amplitudes */
  double sum1, sum2;        /* First and second moments */
  double dmin, dmax;        /* Min/max delta (change) */
  double dsum1, dsum2;      /* Delta moments */
  double scale;             /* Scale factor */
  double last;              /* Previous sample value */
  uint64_t read;           /* Samples processed */
  int volume;               /* Display volume adjustment? */
  int srms;                 /* Scale by RMS? */
  int fft;                  /* Perform FFT analysis? */
  unsigned long bin[4];     /* Histogram bins */
  float *re_in, *re_out;    /* FFT buffers */
  unsigned long fft_size;   /* FFT size */
  unsigned long fft_offset; /* Current position in FFT buffer */
} priv_t;
```

Source: [src/stat.c:20-37]()

### Parameters

| Parameter | Description |
|-----------|-------------|
| -s N      | Scale input (default is maximum scale) |
| -rms      | Scale results by RMS amplitude |
| -freq     | Analyze frequency content |
| -v        | Display only volume adjustment |
| -d        | Display hexadecimal sample values |

Source: [src/stat.c:43-79]()

### Process Flow

1. `sox_stat_flow()` accumulates statistics for each sample
2. Statistics include min/max amplitude, RMS, average, and delta values
3. Optional FFT analysis for frequency content
4. `sox_stat_stop()` generates a comprehensive report

## Comparison of Dynamic Processors

```mermaid
flowchart TD
    subgraph "Dynamic Range Control"
        direction LR
        Compand["compand<br/>Single-band<br/>Compressor/Expander"]
        Mcompand["mcompand<br/>Multi-band<br/>Compressor/Expander"]
    end
    
    subgraph "Noise Management"
        direction LR
        NoiseProf["noiseprof<br/>Noise Analysis"]
        NoiseRed["noisered<br/>Noise Reduction"]
    end
    
    subgraph "Analysis"
        Stat["stat<br/>Statistical Analysis"]
    end
    
    Compand --- SimpleComp["Simple compression<br/>Basic dynamic control"]
    Mcompand --- AdvancedComp["Frequency-dependent<br/>compression"]
    
    NoiseProf --- NoiseProfiling["Create noise profile"]
    NoiseRed --- NoiseReduction["Remove background noise"]
    
    Stat --- AudioAnalysis["Analyze audio<br/>characteristics"]
```

| Effect | Primary Use | Frequency-Aware | CPU Usage | Typical Applications |
|--------|-------------|-----------------|-----------|---------------------|
| compand | Basic compression/expansion | No | Low | Leveling vocals, limiting peaks |
| mcompand | Advanced dynamic control | Yes (multi-band) | High | Mastering, de-essing, de-popping |
| noiseprof/noisered | Noise reduction | Yes (spectral) | Medium | Cleaning recordings, restoration |
| stat | Analysis | Yes (optional) | Low | Diagnostics, level measurement |

Sources: [src/compand.c](), [src/mcompand.c](), [src/noiseprof.c](), [src/noisered.c](), [src/stat.c]()

## Usage Examples

### Compander

Basic compression:
```
sox input.wav output.wav compand 0.3,0.8 6:-70,-60,-20 -5
```

Noise gate with gentle expansion:
```
sox input.wav output.wav compand 0.1,0.2 -inf,-50,-50,-30,0,0
```

### Multi-band Compander

Three-band mastering compressor:
```
sox input.wav output.wav mcompand \
  "0.005,0.1 -47,-40,-34,-34,-17,-33" 100 \
  "0.003,0.05 -47,-40,-34,-34,-17,-33" 400 \
  "0.000625,0.0125 -47,-40,-34,-34,-15,-33"
```

### Noise Reduction

Create noise profile:
```
sox noisy.wav -n noiseprof noise.prof
```

Apply noise reduction:
```
sox noisy.wav clean.wav noisered noise.prof 0.3
```

### Audio Analysis

Analyze audio statistics:
```
sox input.wav -n stat
```

Generate frequency spectrum:
```
sox input.wav -n stat -freq
```

## Conclusion

The dynamic processing subsystem in SoX provides powerful tools for manipulating the dynamic range and noise characteristics of audio signals. From simple compression to sophisticated multi-band processing and spectral noise reduction, these effects offer precise control over the amplitude envelope of audio.

Understanding the parameters and signal flow of these processors allows for effective use in various audio processing tasks, from subtle dynamic control to dramatic transformations and cleaning of audio material.

---

# Page: Time & Phase Effects

# Time & Phase Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chorus.c](src/chorus.c)
- [src/echo.c](src/echo.c)
- [src/echos.c](src/echos.c)
- [src/fade.c](src/fade.c)
- [src/flanger.c](src/flanger.c)
- [src/pad.c](src/pad.c)
- [src/phaser.c](src/phaser.c)
- [src/repeat.c](src/repeat.c)
- [src/reverb.c](src/reverb.c)
- [src/reverse.c](src/reverse.c)
- [src/silence.c](src/silence.c)
- [src/stat.c](src/stat.c)
- [src/synth.c](src/synth.c)
- [src/trim.c](src/trim.c)

</details>



This page documents the time and phase effects in SoX, which manipulate audio in the time domain. These effects alter timing relationships, add delays, create modulation, and shape the temporal characteristics of sound. For information about frequency-domain effects, see [Filters](#5.2).

## Categories of Time & Phase Effects

Time and phase effects in SoX fall into four main categories:

```mermaid
graph TD
    Input["Input Audio"] --> Effects["Time & Phase Effects"]
    Effects --> Output["Output Audio"]
    
    subgraph "Time Manipulation"
        Trim["trim (src/trim.c)"] 
        Silence["silence (src/silence.c)"]
        Repeat["repeat (src/repeat.c)"]
        Pad["pad (src/pad.c)"]
        Reverse["reverse (src/reverse.c)"]
    end
    
    subgraph "Delay-Based"
        Echo["echo (src/echo.c)"]
        Echos["echos (src/echos.c)"]
        Reverb["reverb (src/reverb.c)"]
    end
    
    subgraph "Modulation"
        Flanger["flanger (src/flanger.c)"]
        Phaser["phaser (src/phaser.c)"]
        Chorus["chorus (src/chorus.c)"]
    end
    
    subgraph "Envelope"
        Fade["fade (src/fade.c)"]
    end
    
    Effects --> TimeMani["Time Manipulation Effects"]
    Effects --> DelayBased["Delay-Based Effects"]
    Effects --> Modulation["Modulation Effects"]
    Effects --> Envelope["Envelope Effects"]
    
    TimeMani --> Trim
    TimeMani --> Silence
    TimeMani --> Repeat
    TimeMani --> Pad
    TimeMani --> Reverse
    
    DelayBased --> Echo
    DelayBased --> Echos
    DelayBased --> Reverb
    
    Modulation --> Flanger
    Modulation --> Phaser
    Modulation --> Chorus
    
    Envelope --> Fade
```

Sources: All effect implementation files

## Time Manipulation Effects

These effects modify the temporal structure of audio without altering the sound content itself.

### Trim Effect

The trim effect cuts portions out of audio, specified by start and end positions.

**Usage Example:**
```
sox input.wav output.wav trim 1 3
```
This trims the audio to start at 1 second and last for 3 seconds.

**Implementation Details:**
- Uses a state machine to determine which samples to copy
- Supports both absolute and relative position specifications
- Implements efficient seeking when possible via `sox_trim_get_start()`

Sources: [src/trim.c:38-56](), [src/trim.c:122-154]()

### Silence Effect

The silence effect removes sections of audio that fall below a specified amplitude threshold.

**Usage Example:**
```
sox input.wav output.wav silence 1 0.1 1% -1 0.1 1%
```
This removes silence at the beginning and end of the file, where "silence" is defined as audio below 1% of full volume for at least 0.1 seconds.

**State Machine:**

```mermaid
stateDiagram-v2
    [*] --> SILENCE_TRIM: "Start"
    
    SILENCE_TRIM --> SILENCE_TRIM: "!aboveThreshold()"
    SILENCE_TRIM --> SILENCE_TRIM_FLUSH: "aboveThreshold() && found_periods >= periods"
    
    SILENCE_TRIM_FLUSH --> SILENCE_COPY: "holdoff buffer emptied"
    
    SILENCE_COPY --> SILENCE_COPY: "aboveThreshold()"
    SILENCE_COPY --> SILENCE_COPY_FLUSH: "!aboveThreshold() && duration reached"
    
    SILENCE_COPY_FLUSH --> SILENCE_COPY: "holdoff buffer emptied"
    
    SILENCE_COPY --> SILENCE_STOP: "restart == 0"
    SILENCE_COPY --> SILENCE_TRIM: "restart == 1"
    
    SILENCE_STOP --> [*]: "End"
```

Sources: [src/silence.c:21-28](), [src/silence.c:334-642]()

### Repeat Effect

The repeat effect duplicates the input audio a specified number of times.

**Usage Example:**
```
sox input.wav output.wav repeat 3
```
This repeats the input three times.

**Implementation Details:**
- Stores input in a temporary file
- Repeatedly reads from this file to create output
- Special handling for unlimited repeats using the "-" option

Sources: [src/repeat.c:21-26](), [src/repeat.c:60-96]()

### Pad Effect

The pad effect adds silence at specified positions in the audio.

**Usage Example:**
```
sox input.wav output.wav pad 1 2
```
This adds 1 second of silence before the audio and 2 seconds after.

**Implementation Details:**
- Supports multiple padding positions and durations
- Uses a flexible position specification system
- Interleaves existing audio with silent segments

Sources: [src/pad.c:20-31](), [src/pad.c:117-143]()

### Reverse Effect

The reverse effect plays audio backwards.

**Usage Example:**
```
sox input.wav output.wav reverse
```

**Implementation Details:**
- Stores all input in a temporary file
- Reads samples back in reverse order
- Reverses the sample order during playback

Sources: [src/reverse.c:16-19](), [src/reverse.c:44-71]()

## Delay-Based Effects

These effects use delayed copies of the input signal to create spatial and temporal impressions.

### Echo Effect

The echo effect adds echoes (delayed copies) of the input signal.

**Usage Example:**
```
sox input.wav output.wav echo 0.8 0.9 100 0.3
```
This creates an echo with 80% input gain, 90% output gain, 100ms delay, and 30% decay.

**Signal Flow:**

```mermaid
graph LR
    Input["ibuf (input samples)"] --> InGain["in_gain (parameter)"]
    InGain --> Sum["d_out (accumulator)"]
    Sum --> OutGain["out_gain (parameter)"]
    OutGain --> Output["obuf (output samples)"]
    
    subgraph "Delay Processing"
        DelayBuf["delay_buf (circular buffer)"]
        Counter["counter (position)"]
        Samples["samples[j] (delay amount)"]
        Decay["decay[j] (feedback amount)"]
    end
    
    Sum --> DelayBuf
    DelayBuf --> Counter
    Counter --> Samples
    Samples --> Decay
    Decay --> Sum
```

Sources: [src/echo.c:10-42](), [src/echo.c:70-198]()

### Echos Effect

The echos effect creates a series of cascaded echoes, where each echo feeds into subsequent echoes.

**Usage Example:**
```
sox input.wav output.wav echos 0.8 0.9 100 0.3 200 0.25
```
This creates two echoes: one at 100ms with 30% decay, another at 200ms with 25% decay.

**Implementation Details:**
- Unlike echo, where each delay taps directly from the input, echos uses a cascade structure
- Each echo is fed from previous echoes as well as input
- Creates a more complex and potentially more natural echo pattern

Sources: [src/echos.c:10-38](), [src/echos.c:166-235]()

### Reverb Effect

The reverb effect simulates room acoustics with a dense pattern of echoes.

**Usage Example:**
```
sox input.wav output.wav reverb 50 50 100 100 0 0
```
This creates a reverb with 50% reverberance, 50% HF damping, 100% room scale, and 100% stereo depth.

**Implementation Details:**
- Based on the Schroeder/Moorer reverb model
- Uses comb filters and allpass filters
- Provides controls for room size, decay time, and high-frequency damping

Sources: [src/reverb.c:1-12](), [src/reverb.c:22-56](), [src/reverb.c:120-145]()

## Modulation Effects

These effects use time-varying delays to create movement and texture.

### Flanger Effect

The flanger effect creates a swooshing sound by modulating a short delay.

**Usage Example:**
```
sox input.wav output.wav flanger 0.6 0.6 2 0.5 sine
```
This creates a flanger with 60% input/output mix, 2ms delay, 0.5Hz modulation rate, and sine wave modulation.

**Implementation Details:**

```mermaid
graph LR
    Input["ibuf"] --> Process["flow() function"]
    Process --> Output["obuf"]
    
    subgraph "Flanger Processing"
        DelayBufs["delay_bufs[channel]"]
        ModPos["mod_pos (LFO position)"]
        LFO["lfo (modulation table)"]
        DelayGain["delay_gain (wet mix)"]
        Feedback["feedback_gain (resonance)"]
    end
    
    Process --> DelayBufs
    ModPos --> LFO
    LFO --> DelayPos["Modulated delay position"]
    DelayBufs --> DelayPos
    DelayPos --> Interpolate["Linear/Quadratic interpolation"]
    Interpolate --> DelayGain
    DelayGain --> Process
    DelayBufs --> Feedback
    Feedback --> DelayBufs
```

Sources: [src/flanger.c:18-25](), [src/flanger.c:165-216]()

### Phaser Effect

The phaser effect creates a sweeping, filter-like effect by modulating phase relationships.

**Usage Example:**
```
sox input.wav output.wav phaser 0.8 0.74 3 0.4 0.5
```
This creates a phaser with specified gain, feedback, delay time, decay, and speed.

**Implementation Details:**
- Modulates a very short delay time using an LFO
- Creates notches in the frequency spectrum due to phase interference
- Produces the characteristic "swoosh" by sweeping these notches

Sources: [src/phaser.c:9-42](), [src/phaser.c:112-138]()

### Chorus Effect

The chorus effect simulates multiple performers by adding slightly modulated copies of the input.

**Usage Example:**
```
sox input.wav output.wav chorus 0.7 0.9 25 1 1 0 -t
```
This creates a chorus with specified gain, delays, decay, speed, and modulation type.

**Implementation Details:**
- Uses multiple LFO-modulated delays
- Each delay has independent parameters for depth, rate, and shape
- Creates the impression of multiple sound sources playing simultaneously

Sources: [src/chorus.c:10-58](), [src/chorus.c:178-271]()

## Envelope Effects

These effects shape the amplitude of the audio over time.

### Fade Effect

The fade effect gradually changes volume at the beginning or end of the audio.

**Usage Example:**
```
sox input.wav output.wav fade 5 0 5
```
This fades in for 5 seconds at the beginning and fades out for 5 seconds at the end.

**Fade Curves:**

| Fade Type | Description | Implementation |
|-----------|-------------|----------------|
| `t` (triangle) | Linear fade | Direct multiplication by position ratio |
| `q` (quarter) | Quarter sine wave | Uses `sin(findex * M_PI / 2)` |
| `h` (half) | Half cosine wave | Uses `(1 - cos(findex * M_PI)) / 2` |
| `l` (logarithmic) | Logarithmic curve | Uses `pow(0.1, (1 - findex) * 5)` |
| `p` (parabola) | Inverted parabola | Uses `(1 - (1 - findex) * (1 - findex))` |

Sources: [src/fade.c:14-21](), [src/fade.c:343-380]()

## Implementation Architecture

All time and phase effects in SoX follow a consistent implementation pattern, defined by the `sox_effect_handler_t` structure:

```c
sox_effect_handler_t effect_handler = {
    "effect_name",      // Name used in command line
    "usage_string",     // Help text
    SOX_EFF_* flags,    // Effect flags
    getopts,            // Parse options function
    start,              // Initialization function
    flow,               // Process samples function
    drain,              // Process remaining samples
    stop,               // Cleanup function
    kill,               // Free memory function
    sizeof(priv_t)      // Size of private data
};
```

This standardized structure ensures that all effects integrate consistently with the SoX processing pipeline, regardless of their specific functionality.

Sources: [src/trim.c:186-195](), [src/echo.c:251-266](), [src/flanger.c:237-275]()

## Common Implementation Patterns

Across the time and phase effects, several implementation patterns are consistently used:

1. **Buffer Processing**: Effects receive blocks of audio samples, process them, and output the result
2. **Private State**: Each effect maintains its state in a private structure (`priv_t`)
3. **Temporary Files**: Several effects use temporary files to store audio during processing
4. **Circular Buffers**: Delay-based effects typically use circular buffers for efficient delay lines
5. **LFO Generation**: Modulation effects use wavetable-based LFOs for efficient modulation

These patterns provide a consistent framework for all time and phase effects in SoX, making the codebase more maintainable and extensible.

Sources: [src/echo.c:148-173](), [src/flanger.c:136-158](), [src/reverb.c:120-145]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/effects.h](src/effects.h)

</details>



## Overview

The SoX (Sound eXchange) build system manages the compilation, linking, and installation of the SoX command-line utility, the libSoX library, and related components. This document describes the structure and functionality of the build system, including configuration options, dependency management, and the build process.

For information about installing SoX, see [Installation & Platform Support](#7).

Sources: [configure.ac:1-6](), [Makefile.am:1-5]()

## Build System Architecture

SoX uses the GNU Autotools suite (Autoconf, Automake, and Libtool) for its build system. This provides a standard and portable way to configure, build, and install the software across different platforms.

```mermaid
flowchart TD
    subgraph "Input Files"
        ConfigureAC["configure.ac"]
        MakefileAM["Makefile.am"]
        SrcMakefileAM["src/Makefile.am"]
        OptionalFmtsIn["optional-fmts.in"]
    end

    subgraph "Build Tools"
        Autoconf["autoconf"]
        Automake["automake"]
        Libtool["libtool"]
        PKGConfig["pkg-config"]
    end

    subgraph "Generated Files"
        Configure["configure script"]
        MakefileIn["Makefile.in"]
        SrcMakefileIn["src/Makefile.in"]
        Makefile["Makefile"]
        SrcMakefile["src/Makefile"]
    end

    ConfigureAC --> Autoconf
    MakefileAM --> Automake
    SrcMakefileAM --> Automake
    
    Autoconf --> Configure
    Automake --> MakefileIn
    Automake --> SrcMakefileIn
    
    Configure --> Makefile
    Configure --> SrcMakefile
    MakefileIn --> Makefile
    SrcMakefileIn --> SrcMakefile
    
    OptionalFmtsIn --> SrcMakefile
```

Sources: [configure.ac:1-20](), [Makefile.am:1-4](), [src/Makefile.am:1-2]()

### Key Files

The build system consists of several key files:

| File | Purpose |
|------|---------|
| `configure.ac` | Principal input file for Autoconf that defines the package information, dependencies, and configuration options |
| `Makefile.am` | Top-level Automake input file that defines build rules for documentation and installation |
| `src/Makefile.am` | Specific Automake input file for building the SoX application and libsox library |
| `optional-fmts.am` | Generated file for handling optional audio format plugins |
| `m4/*.m4` | Custom Autoconf macros used for configuration checks |

Sources: [configure.ac:12-14](), [Makefile.am:3-6](), [src/Makefile.am:123]()

## Configuration System

The configuration system detects system capabilities, available libraries, and sets up the build environment accordingly.

```mermaid
flowchart LR
    Configure["./configure"]

    subgraph "Platform Detection"
        LibraryChecks["Library Checks"]
        HeaderChecks["Header Checks"]
        CompilerChecks["Compiler Checks"]
        FeatureFlags["Feature Flags"]
    end

    subgraph "Output"
        Makefiles["Makefiles"]
        ConfigHeader["src/soxconfig.h"]
    end

    Configure --> LibraryChecks
    Configure --> HeaderChecks
    Configure --> CompilerChecks
    Configure --> FeatureFlags
    
    LibraryChecks --> Makefiles
    HeaderChecks --> ConfigHeader
    CompilerChecks --> Makefiles
    FeatureFlags --> ConfigHeader
    FeatureFlags --> Makefiles
```

Sources: [configure.ac:26-62]()

### Configuration Options

SoX's configure script provides numerous options to customize the build:

| Option | Purpose |
|--------|---------|
| `--with-distro=name` | Specify the distribution name |
| `--enable-openmp` | Enable/disable OpenMP support for parallel processing |
| `--with-ladspa` | Enable/disable LADSPA plugin support |
| `--enable-formats` | Configure handling of optional audio formats (static/dynamic) |
| `--enable-symlinks` | Control creation of symlinks (soxi, play, rec) |

Additional configuration options are available for each optional format or feature.

Sources: [configure.ac:21-24](), [configure.ac:59-62](), [configure.ac:72-79](), [configure.ac:91-92](), [configure.ac:142-148]()

### Library Dependencies

The configure script checks for required and optional libraries:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        Libm["Math Library (libm)"]
        Libltdl["libltdl (for plugin loading)"]
    end

    subgraph "Optional Libraries"
        Libmagic["libmagic (file type detection)"]
        Libz["zlib (compression)"]
        Libpng["libpng (spectrogram effect)"]
        Libid3tag["libid3tag (ID3 tag handling)"]
        Libgsm["libgsm (GSM format)"]
    end

    subgraph "Optional Format Libraries"
        AmrLibs["AMR libraries"]
        FlacLib["FLAC library"]
        Mp3Libs["MP3 libraries (MAD, LAME, TWOLAME)"]
        VorbisLibs["Ogg Vorbis libraries"]
        OpusLib["Opus library"]
        SndfileLib["libsndfile"]
        WavpackLib["WavPack library"]
    end

    subgraph "Audio Device Libraries"
        AlsaLib["ALSA library"]
        AoLib["libao"]
        CoreAudio["CoreAudio framework"]
        PulseLib["PulseAudio library"]
        SndioLib["sndio library"]
    end
```

Sources: [configure.ac:50-52](), [configure.ac:71](), [configure.ac:83-87](), [configure.ac:94-134]()

## Build Targets

The build system produces several key outputs:

### Primary Targets

| Target | Description |
|--------|-------------|
| `sox` | The main SoX command-line application |
| `libsox.la` | The core SoX library |
| Format plugins | Dynamically loadable format handlers (when built with `--enable-formats=dyn`) |

Sources: [src/Makefile.am:24-26](), [src/Makefile.am:121]()

### Auxiliary Targets

| Target | Description |
|--------|-------------|
| `soxi` | Symlink to sox for displaying file information |
| `play` | Symlink to sox for playing audio files |
| `rec` | Symlink to sox for recording audio |
| Example programs | Example programs demonstrating libsox usage |

Sources: [src/Makefile.am:25](), [src/Makefile.am:145-148]()

## Format Handlers and Effects Integration

### Format Handler Configuration

Format handlers in SoX can be built in three ways:

1. **Built-in**: Format handlers compiled directly into libsox
2. **Static**: Optional formats statically linked into libsox (using `--enable-formats=yes`)
3. **Dynamic**: Optional formats built as dynamically loadable plugins (using `--enable-formats=dyn`)

```mermaid
flowchart TD
    subgraph "Format Handlers"
        CoreFormats["Core Formats"]
        OptionalStatic["Optional Formats (Static)"]
        OptionalDynamic["Optional Formats (Dynamic)"]
    end

    subgraph "Compile-Time Decisions"
        BuildConfig["Configure Options"]
        LibraryAvailability["Available Libraries"]
    end

    subgraph "Build Products"
        LibSoX["libsox.la"]
        PluginModules["Format Plugin Modules (.la)"]
    end

    BuildConfig --> CoreFormats
    BuildConfig --> OptionalStatic
    BuildConfig --> OptionalDynamic
    
    LibraryAvailability --> OptionalStatic
    LibraryAvailability --> OptionalDynamic
    
    CoreFormats --> LibSoX
    OptionalStatic --> LibSoX
    OptionalDynamic --> PluginModules
```

Sources: [configure.ac:91-92](), [src/Makefile.am:109-123]()

### Effects System Integration

Effects are conditionally compiled based on available libraries:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +name: char*
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
    }

    class LibsoxEffects {
        +Standard effects
    }

    class ConditionalEffects {
        +PNG-dependent effects
        +LADSPA effects
    }

    sox_effect_handler_t <|-- LibsoxEffects
    sox_effect_handler_t <|-- ConditionalEffects

    class BuildSystem {
        +Check for PNG
        +Check for LADSPA
        +Compile conditional code
    }

    BuildSystem --> ConditionalEffects : enables
```

Sources: [src/effects.h:1-91](), [src/Makefile.am:56-72]()

## Build Process

### Build Steps

The typical build process follows these steps:

1. Generate the configuration script:
   ```
   autoreconf -i
   ```

2. Configure the build:
   ```
   ./configure [options]
   ```

3. Build the software:
   ```
   make
   ```

4. Install:
   ```
   make install
   ```

Sources: [configure.ac:152-164](), [Makefile.am:139-144]()

### Configuration Reports

At the end of the configuration process, the system provides a summary report of the enabled features and formats:

```mermaid
flowchart LR
    Configure["./configure"]
    Report["Configuration Report"]
    
    Configure --> Report
    
    subgraph "Report Sections"
        BuildOptions["Build options"]
        Libraries["Optional libraries"]
        Formats["Optional formats"]
        Devices["Audio devices"]
        OtherOptions["Other options"]
    end
    
    Report --> BuildOptions
    Report --> Libraries
    Report --> Formats
    Report --> Devices
    Report --> OtherOptions
```

Sources: [configure.ac:156-161]()

## Installation

The build system installs the following components:

| Component | Destination |
|-----------|-------------|
| `sox` executable | `$(bindir)` (usually `/usr/local/bin` or `/usr/bin`) |
| `soxi`, `play`, `rec` symlinks | `$(bindir)` |
| `libsox.so` | `$(libdir)` (usually `/usr/local/lib` or `/usr/lib`) |
| Format plugins | `$(pkglibdir)` (usually `/usr/local/lib/sox` or `/usr/lib/sox`) |
| Man pages | `$(mandir)` |
| Header files | `$(includedir)` |

Sources: [src/Makefile.am:150-154](), [Makefile.am:115-123]()

## Extending the Build System

To add new format handlers or effects to SoX:

1. For a new format handler:
   - Add the source files to `src/Makefile.am`
   - Add library detection to `configure.ac` using `SOX_WITH_LIB` or `SOX_FMT_PKG` macros
   - Use the `SOX_FMT_REQ` macro to declare dependencies

2. For a new effect:
   - Add the source files to the effects section in `src/Makefile.am`
   - Add the effect to `src/effects.h`
   - Add any library dependencies to `configure.ac`

Sources: [configure.ac:83-134](), [src/Makefile.am:56-72](), [src/effects.h:16-90]()

## Platform-Specific Features

The build system includes special handling for different platforms:

| Platform | Special Handling |
|----------|-----------------|
| Windows | Uses MinGW for cross-compilation, handles Windows-specific libraries and glob implementation |
| macOS | Handles CoreAudio framework linking |
| Linux/Unix | Configures platform-specific audio devices (ALSA, PulseAudio, OSS) |

For platform-specific installation details, see [Installation & Platform Support](#7).

Sources: [configure.ac:64-69](), [configure.ac:129-139](), [src/Makefile.am:29-32]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/effects.h](src/effects.h)

</details>



This document provides a detailed overview of the build configuration options available in SoX (Sound eXchange). It covers how to configure SoX during the build process, including format support, effects, device drivers, and other features. For information about runtime configuration, see [Command Line Options](#2.1).

## 1. Build System Overview

SoX uses the GNU Autotools build system (Autoconf, Automake, and Libtool) for configuration and build management. The build process follows the standard configure-make-install workflow common to many open-source projects.

```mermaid
flowchart TD
    subgraph "Build Configuration Files"
        ConfigureAC["configure.ac"]
        MakefileAM["Makefile.am"]
        SrcMakefileAM["src/Makefile.am"]
        OptionalFmts["optional-fmts.am"]
    end
    
    subgraph "Generated Files"
        Configure["configure script"]
        Makefile["Makefile"]
        Config["soxconfig.h"]
    end
    
    subgraph "Build Products"
        SoXExe["sox executable"]
        LibSoX["libsox library"]
        Formats["format modules"]
        Symlinks["soxi/play/rec symlinks"]
    end
    
    ConfigureAC --> |"autoconf"| Configure
    MakefileAM --> |"automake"| Makefile
    SrcMakefileAM --> Makefile
    
    Configure --> |"./configure"| Config
    Configure --> |"./configure"| Makefile
    
    Makefile --> |"make"| SoXExe
    Makefile --> |"make"| LibSoX
    Makefile --> |"make"| Formats
    Makefile --> |"make"| Symlinks
```

Sources: [configure.ac](), [Makefile.am](), [src/Makefile.am]()

## 2. Basic Configuration Usage

The configuration process is initiated by running the `configure` script, which supports various options to customize the build.

### 2.1 Standard Workflow

```
./configure [options]
make
make install
```

### 2.2 Common Configuration Options

| Option | Description |
|--------|-------------|
| `--prefix=PREFIX` | Install files in PREFIX [/usr/local] |
| `--enable-static` | Build static libraries [default=yes] |
| `--enable-shared` | Build shared libraries [default=yes] |
| `--with-distro=NAME` | Specify distribution name |
| `--enable-symlinks` | Create soxi/play/rec symlinks [default=yes] |

Sources: [configure.ac:20-24](), [configure.ac:142-148]()

## 3. Format Support Configuration

SoX supports numerous audio formats, many of which can be enabled or disabled during configuration. Format handlers can be built statically into libsox or as dynamically loaded modules.

```mermaid
flowchart LR
    subgraph "Format Configuration"
        direction TB
        FormatOptions["Format Options\n--enable-formats=[static|dyn]"]
        IndividualFormats["Individual Format Options\n--with-FORMAT=[static|dyn|DIR]"]
    end
    
    subgraph "Dependencies"
        direction TB
        ExternalLibs["External Libraries\n(libmad, libflac, etc.)"]
        LDSO["Dynamic Loading\n(libltdl)"]
    end
    
    subgraph "Build Products"
        direction TB
        StaticFormats["Static Format Handlers\n(built into libsox)"]
        DynamicFormats["Dynamic Format Modules\n(loaded at runtime)"]
    end
    
    FormatOptions --> StaticFormats
    FormatOptions --> DynamicFormats
    IndividualFormats --> StaticFormats
    IndividualFormats --> DynamicFormats
    ExternalLibs --> StaticFormats
    ExternalLibs --> DynamicFormats
    LDSO --> DynamicFormats
```

Sources: [configure.ac:91-134](), [src/Makefile.am:122-123]()

### 3.1 Format Handler Types

| Type | Description | Configuration |
|------|-------------|---------------|
| Core formats | Always included in libsox | Built-in |
| Optional static formats | Compiled into libsox if dependencies are met | `--with-FORMAT=static` |
| Optional dynamic formats | Loadable modules | `--with-FORMAT=dyn` |

### 3.2 Available Format Options

| Format | Option | Required Libraries |
|--------|--------|-------------------|
| AMRNB | `--with-amrnb` | opencore-amrnb |
| AMRWB | `--with-amrwb` | opencore-amrwb, vo-amrwbenc |
| FLAC | `--with-flac` | libflac |
| GSM | `--with-gsm` | libgsm |
| LPC10 | `--with-lpc10` | liblpc10 |
| MP3 | `--with-mp3` | libmad (read), lame/twolame (write) |
| Ogg Vorbis | `--with-oggvorbis` | libogg, libvorbis |
| Opus | `--with-opus` | libopusfile |
| Sndfile | `--with-sndfile` | libsndfile |
| Wavpack | `--with-wavpack` | libwavpack |

Sources: [configure.ac:93-123]()

### 3.3 Global Format Configuration

The `--enable-formats` option sets the default behavior for all optional formats:

```
./configure --enable-formats=dyn  # Build all available formats as dynamic modules
./configure --enable-formats=static  # Build all available formats statically
```

Sources: [configure.ac:91-92]()

## 4. Audio Device Driver Configuration

SoX can interact with audio hardware through various device drivers, which are also configurable:

| Device | Option | Required Libraries |
|--------|--------|-------------------|
| ALSA | `--with-alsa` | libasound |
| AO | `--with-ao` | libao |
| CoreAudio | `--with-coreaudio` | CoreAudio framework (macOS) |
| PulseAudio | `--with-pulseaudio` | libpulse |
| OSS | `--with-oss` | None (uses system headers) |
| SNDIO | `--with-sndio` | libsndio |
| Sun Audio | `--with-sunaudio` | None (uses system headers) |
| Windows Audio | `--with-waveaudio` | winmm (Windows) |

Sources: [configure.ac:127-139]()

## 5. Effects Configuration

SoX includes numerous audio effects, some of which depend on external libraries and can be enabled or disabled during configuration.

```mermaid
classDiagram
    class "sox_effect_handler_t" {
        +name: char*
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
    }
    
    class "Conditionally Compiled Effects" {
        LADSPA (--with-ladspa)
        Spectrogram (--with-png)
        SpeexDSP (--with-speexdsp)
    }
    
    class "Always Available Effects" {
        band, bass, bend, chorus
        compand, contrast, echo
        equalizer, fade, flanger
        gain, highpass, lowpass
        ...and many more
    }
    
    "sox_effect_handler_t" <|-- "Always Available Effects"
    "sox_effect_handler_t" <|-- "Conditionally Compiled Effects"
```

Sources: [src/effects.h](), [configure.ac:71-79](), [configure.ac:83-85]()

### 5.1 Conditional Effect Options

| Effect | Option | Required Libraries |
|--------|--------|-------------------|
| LADSPA plugins | `--with-ladspa[=PATH]` | libltdl (for dynamic loading) |
| Spectrogram | `--with-png` | libpng |
| SpeexDSP | `--with-speexdsp` | libspeexdsp |

Sources: [src/effects.h:48-50](), [src/effects.h:71-73](), [src/effects.h:75-77](), [configure.ac:71-79](), [src/Makefile.am:70-72]()

## 6. Other Build Options

### 6.1 Debugging and Optimization

Standard Autoconf options for controlling compiler flags:

| Option | Description |
|--------|-------------|
| `--enable-debug` | Enable debugging symbols |
| `CFLAGS=...` | Specify compiler flags |

### 6.2 Symlink Configuration

SoX can create symlinks for helper programs:

```
./configure --enable-symlinks=yes  # Create soxi, play, rec symlinks (default)
./configure --enable-symlinks=no   # Don't create symlinks
```

Sources: [configure.ac:142-148](), [src/Makefile.am:145-151]()

### 6.3 Documentation

The build system can also generate documentation in various formats:

| Target | Description |
|--------|-------------|
| `make txt` | Generate text documentation |
| `make pdf` | Generate PDF documentation |
| `make html` | Generate HTML documentation |

Sources: [Makefile.am:34-101]()

## 7. OpenMP Support

SoX can use OpenMP for parallel processing in supported effects:

```
./configure  # Auto-detect and enable OpenMP if available
```

Sources: [configure.ac:59-62]()

## 8. Library Dependencies

SoX depends on various external libraries for different functionalities:

| Library | Used For | Option |
|---------|----------|--------|
| libltdl | Dynamic loading of formats/effects | `--with-libltdl` |
| libmagic | File type detection | `--with-magic` |
| zlib | Compression support | (Auto-detected) |
| libpng | Spectrogram effect | `--with-png` |
| libid3tag | ID3 tag support | `--with-id3tag` |
| libgsm | GSM format support | `--with-libgsm` |

Sources: [configure.ac:71-86]()

## 9. Environment Variables

The following environment variables can influence the configuration:

| Variable | Description |
|----------|-------------|
| `CC` | Specify the C compiler |
| `CFLAGS` | Specify C compiler flags |
| `LDFLAGS` | Specify linker flags |
| `PKG_CONFIG_PATH` | Path to pkg-config files |

## 10. Example Configurations

### 10.1 Minimal Build

```
./configure --disable-shared --without-ladspa --without-png --enable-formats=no
```

### 10.2 Complete Build with Dynamic Modules

```
./configure --enable-shared --with-ladspa --with-png --enable-formats=dyn
```

### 10.3 MacOS-specific Build

```
./configure --with-coreaudio
```

### 10.4 Linux Build with ALSA and PulseAudio

```
./configure --with-alsa --with-pulseaudio
```

Sources: [configure.ac]()

---

# Page: Optional Formats & Dependencies

# Optional Formats & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/effects.h](src/effects.h)

</details>



## Purpose and Scope

This document explains how SoX handles optional audio formats and external dependencies. It covers the build configuration system that detects and enables format support based on available libraries, how dependencies are managed, and how to configure SoX with different format capabilities. For information about the build system in general, see [Build System](#6), and for specific configuration options, see [Configuration Options](#6.1).

## Overview

SoX supports a wide range of audio formats and effects, many of which require external libraries. Rather than making all these libraries mandatory dependencies, SoX uses a flexible system to enable formats and effects only when their required dependencies are available. This approach allows SoX to be built with minimal dependencies while still supporting advanced formats when needed.

```mermaid
flowchart TD
    Configure["configure script"]
    LibDetect["Library Detection"]
    OptFmts["Optional Formats"]
    CoreFmts["Core Formats"]
    LibSox["libsox"]
    Sox["sox executable"]
    
    Configure --> LibDetect
    LibDetect --> OptFmts
    OptFmts --> LibSox
    CoreFmts --> LibSox
    LibSox --> Sox
    
    subgraph "Format Categories"
        direction LR
        CoreFmts
        OptFmts -->|"if available"| StaticFmts["Static Formats"]
        OptFmts -->|"if available"| DynamicFmts["Dynamic Formats (plugins)"]
    end
```

Sources: [configure.ac:90-139](), [src/Makefile.am:123-124]()

## Build Configuration System

SoX uses GNU Autoconf and Automake to manage its build process. The `configure` script automatically detects available libraries and enables corresponding audio formats.

### Format Handler Detection

The configuration system uses a series of macros defined in `configure.ac` to check for external libraries:

- `SOX_WITH_LIB`: Checks for an optional library with user control
- `SOX_CHECK_LIB`: Checks for a library without user control
- `SOX_DL_LIB`: Checks for a library that can be dynamically loaded
- `SOX_FMT_PKG`: Checks for a format using pkg-config
- `SOX_FMT_LIB`: Checks for a format-specific library
- `SOX_FMT_REQ`: Specifies required libraries for a format

```mermaid
sequenceDiagram
    participant "configure" as C
    participant "SOX_WITH_LIB" as S
    participant "pkg-config" as P
    participant "Makefile" as M
    
    C->>S: Check for library (e.g., libflac)
    S->>P: Query pkg-config
    P-->>S: Return library info
    S-->>C: Report availability
    C->>M: Add library to build if available
```

Sources: [configure.ac:83-87](), [configure.ac:94-101](), [configure.ac:103-123]()

### Static vs. Dynamic Format Loading

SoX can load format handlers in two ways:

1. **Static linking**: Format handlers are compiled directly into libsox
2. **Dynamic loading**: Format handlers are built as separate plugin modules

The choice between static and dynamic loading is controlled by the `--enable-formats` configure option:

```
./configure --enable-formats=static|dyn|both
```

When dynamic loading is enabled, format handlers are built as separate modules and installed in the plugin directory (`pkglibdir`). SoX uses libltdl to load these modules at runtime.

Sources: [configure.ac:92-92](), [src/Makefile.am:7-16]()

## Supported Optional Formats

The following table shows the major optional formats supported by SoX and their dependencies:

| Format | External Libraries | Configure Option | Source File |
|--------|-------------------|------------------|-------------|
| AMR-NB | opencore-amrnb | (auto-detected) | [configure.ac:94-96]() |
| AMR-WB | opencore-amrwb, vo-amrwbenc | (auto-detected) | [configure.ac:98-101]() |
| FLAC | libflac | (auto-detected) | [configure.ac:103]() |
| GSM | libgsm | (auto-detected) | [configure.ac:104]() |
| MP3 | libmad, libmp3lame, libtwolame | (auto-detected) | [configure.ac:112-115]() |
| Ogg Vorbis | libogg, libvorbis, libvorbisenc, libvorbisfile | (auto-detected) | [configure.ac:117]() |
| Opus | opusfile | (auto-detected) | [configure.ac:118]() |
| SndFile | libsndfile | (auto-detected) | [configure.ac:120-121]() |
| WavPack | wavpack | (auto-detected) | [configure.ac:123]() |

Sources: [configure.ac:90-124]()

## Audio Device Drivers

SoX also includes optional support for various audio input/output devices:

| Driver | External Libraries | Configure Option | Source File |
|--------|-------------------|------------------|-------------|
| ALSA | libasound | (auto-detected) | [configure.ac:127-128]() |
| AO | libao | (auto-detected) | [configure.ac:129]() |
| CoreAudio | CoreAudio framework | (auto-detected) | [configure.ac:130-131]() |
| PulseAudio | libpulse, libpulse-simple | (auto-detected) | [configure.ac:132-133]() |
| OSS | (headers only) | (auto-detected) | [configure.ac:134]() |
| Sndio | libsndio | (auto-detected) | [configure.ac:135]() |
| SunAudio | (headers only) | (auto-detected) | [configure.ac:136-137]() |
| WaveAudio | winmm | (auto-detected) | [configure.ac:138-139]() |

Sources: [configure.ac:127-139]()

## Effects with Optional Dependencies

Some SoX effects are only available when specific libraries are present:

```mermaid
graph LR
    subgraph "Effects System"
        direction TB
        Core["Core Effects"]
        Optional["Optional Effects"]
    end
    
    Optional -->|"requires"| LADSPA["LADSPA Plugins"]
    Optional -->|"requires"| PNG["libpng"]
    Optional -->|"requires"| SPEEX["SpeexDSP"]
    
    Core --> StandardEffects["Standard Effects<br>(always available)"]
    Optional -->|"if PNG available"| Spectrogram["spectrogram effect"]
    Optional -->|"if LADSPA available"| LADSPAEffects["LADSPA effect"]
    Optional -->|"if SpeexDSP available"| SpeexDSPEffect["speexdsp effect"]
```

Sources: [src/effects.h:48-77](), [src/Makefile.am:70-72]()

## Implementation Details

### Format Handler Registration

Format handlers are registered using the `LSX_FORMAT_HANDLER` macro defined in `formats.h`. This macro creates the necessary functions to register a format handler with libSoX.

When libsox initializes, it loads all available format handlers, either statically linked or dynamically loaded from plugins. The format handler table is used to determine which handler to use for a given file extension or audio format.

### Build Integration

The `optional-fmts.am` file, included in `src/Makefile.am`, contains build rules for optional format handlers. This file is generated by the configure script and contains conditional rules for building each format handler based on the detected libraries.

For static linking, the format handler is added to the `libsox_la_SOURCES` variable. For dynamic loading, the format handler is built as a separate library and added to the `pkglib_LTLIBRARIES` variable.

Sources: [src/Makefile.am:123]()

## Configuring SoX with Optional Formats

To see which formats and libraries were detected during configuration, you can run:

```
./configure
```

The script will output a summary of detected libraries and enabled formats at the end.

To explicitly enable or disable a format or feature, you can use the corresponding configure option. For example:

```
./configure --with-flac --without-mp3
```

To see all available options, run:

```
./configure --help
```

When building from source, you'll need to install the development packages for any external libraries you want to use. For example, on a Debian-based system:

```
apt-get install libflac-dev libmad0-dev libmp3lame-dev libvorbis-dev
```

Sources: [configure.ac:156-161]()

## Runtime Format Loading

If SoX is configured to use dynamic loading for format handlers, it will search for format plugins in the directory specified by `pkglibdir` (typically `${prefix}/lib/sox`). This allows for adding new format support without recompiling SoX.

The detection and loading of format handlers is handled by the functions in `formats.c`, which use libltdl to load the format handler plugins.

---

# Page: Installation & Platform Support

# Installation & Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL](INSTALL)
- [README.osx](README.osx)
- [README.win32](README.win32)
- [cygbuild](cygbuild)
- [mingwbuild](mingwbuild)
- [osxbuild](osxbuild)
- [src/amr-nb.c](src/amr-nb.c)
- [src/amr-wb.c](src/amr-wb.c)
- [src/amr.h](src/amr.h)

</details>



This document outlines the installation process for SoX (Sound eXchange) across different operating systems and describes platform-specific considerations. SoX supports various operating systems including Linux, BSD, macOS, Windows, and other POSIX-compatible systems.

## Supported Platforms and Architecture

SoX is designed to be cross-platform compatible, with specific build and installation processes for different operating systems.

```mermaid
graph TD
    SoXCore["SoX Core System"] --> POSIX["POSIX Systems"]
    SoXCore --> Windows["Windows Systems"]
    SoXCore --> MacOS["macOS Systems"]
    
    POSIX --> Linux["Linux Distributions"]
    POSIX --> BSD["BSD Variants"]
    POSIX --> Solaris["Solaris"]
    
    Windows --> NativeWin["Native Windows<br>(MinGW)"]
    Windows --> CygwinWin["Cygwin Environment"]
    
    MacOS --> IntelMac["Intel macOS"]
    MacOS --> AppleSilicon["Apple Silicon"]
    
    NativeWin --> mingwbuild["mingwbuild script"]
    CygwinWin --> cygbuild["cygbuild script"]
    MacOS --> osxbuild["osxbuild script"]
```

Sources: [INSTALL:4-8](), [mingwbuild:1-11](), [cygbuild:1-12](), [osxbuild:1-10]()

## Installation Prerequisites

### Required Tools and Environment

For building SoX from source, these tools are required:

- C compiler (gcc or compatible)
- For git sources: GNU autotools (automake >= 1.9, autoconf >= 2.62, autoconf-archive)
- pkg-config (for library detection)

### Optional Libraries

SoX supports numerous audio formats through optional external libraries. These libraries can be installed before compiling SoX to enable additional functionality.

| Library | Purpose | License Type |
|---------|---------|--------------|
| OpencoreAMR-NB/WB | AMR narrow/wide-band support | Apache |
| VisualOn AMR-WB | AMR wide-band support | Apache |
| AO | Audio output | GPL |
| FLAC | Free Lossless Audio Codec | BSD |
| LADSPA | Audio plugins | LGPL + plugins' license |
| Lame MP3 encoder | MP3 encoding | LGPL |
| Twolame MP2 encoder | MP2 encoding | LGPL |
| libltdl | Dynamic library loading | LGPL |
| MAD MP3 decoder | MP3 decoding | GPL |
| Magic | File type detection | BSD |
| Ogg Vorbis | Ogg Vorbis format | BSD |
| Opus | Opus codec | BSD |
| PNG | PNG image support | zlib (BSD-like) |
| Sndfile | Audio file I/O | LGPL |
| WavPack | WavPack format | BSD |

Sources: [INSTALL:13-34]()

## Installation Process

The installation process for SoX follows a standard pattern but has platform-specific variations:

```mermaid
flowchart TD
    Start["Start Installation"] --> Prerequisites["Install Prerequisites"]
    Prerequisites --> SourceAcquisition["Acquire Source Code"]
    SourceAcquisition --> BuildConfiguration["Configure Build System"]
    BuildConfiguration --> Compilation["Compile SoX"]
    Compilation --> Testing["Test Installation"]
    Compilation --> Installation["Install SoX"]
    
    subgraph "Platform-Specific Build Process"
        BuildConfiguration --> POSIXConfig["POSIX: ./configure"]
        BuildConfiguration --> WinConfig["Windows: mingwbuild/cygbuild"]
        BuildConfiguration --> MacConfig["macOS: osxbuild"]
        
        POSIXConfig --> POSIXMake["make && make install"]
        WinConfig --> WinMake["Script handles compilation<br>and packaging"]
        MacConfig --> MacMake["Script handles compilation<br>and packaging"]
    end
    
    POSIXMake --> Installation
    WinMake --> Installation
    MacMake --> Installation
    
    BuildConfiguration -->|"Optional Formats"| FormatConfig["--enable-* flags"]
    BuildConfiguration -->|"Library Location"| LibraryConfig["CPATH, LIBRARY_PATH"]
    FormatConfig --> Compilation
    LibraryConfig --> Compilation
```

Sources: [INSTALL:38-58](), [mingwbuild:73-102](), [cygbuild:64-83](), [osxbuild:57-75]()

## POSIX Systems Installation

### Standard Build Process

On POSIX-compatible systems (Linux, BSD, Solaris, etc.), SoX is installed using the standard autotools approach:

1. For git sources:
   ```bash
   autoreconf -i
   ```

2. Configuration and compilation:
   ```bash
   ./configure
   make
   make install
   ```

3. Optional testing:
   ```bash
   make installcheck
   ```

4. Optional documentation:
   ```bash
   make html
   make install-html
   make pdf
   make install-pdf
   ```

Sources: [INSTALL:45-77]()

### Custom Build Options

SoX supports various build options that can be passed to the `configure` script:

- `--with-distro='NAME'`: Identify distribution (for bug reports)
- `--enable-*`: Control optional format support 
- `--with-*`: Control external library usage

Example of enabling dynamic loading of FLAC support:
```bash
./configure --enable-flac=dyn
```

Each optional format can be configured to be loaded statically (default) or dynamically.

Sources: [INSTALL:81-102](), [INSTALL:114-130]()

## Windows Installation

### Building with MinGW

The `mingwbuild` script automates building SoX for Windows using the MinGW cross-compiler:

1. Script handles configuration with appropriate options:
   ```bash
   $CONFIGURE \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     LDFLAGS="-L/usr/local/lib" CPPFLAGS=-I/usr/local/include \
     SNDFILE_LIBS="${TMP_SNDFILE_LIBS}"
   ```

2. Compilation and packaging:
   ```bash
   make -s all txt $DOC_TARGETS
   ${STRIP} src/.libs/sox.exe
   ```

3. Creates a zip archive with:
   - sox.exe
   - Required DLLs
   - Documentation files
   - Optional Windows installer via nsiswrapper

Sources: [mingwbuild:73-144]()

### Building with Cygwin

The `cygbuild` script builds a static Windows version using Cygwin:

1. Configuration focuses on static linking:
   ```bash
   ./configure \
     --disable-shared \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     CC=gcc CPP=cpp \
     CPPFLAGS=-I/usr/local/include \
     LDFLAGS="-L/usr/local/lib" \
     SNDFILE_LIBS="-lsndfile -lFLAC -lvorbisenc -lvorbisfile -lvorbis -logg"
   ```

2. Creates a Cygwin-based executable with minimal dependencies

Sources: [cygbuild:64-83]()

### Windows-Specific Considerations

- SoX helper applications (`soxi.exe`, `play.exe`, `rec.exe`) are copies of `sox.exe` that change behavior based on executable name
- Required DLLs must be in the same directory as `sox.exe` or in the system PATH
- MP3 support requires additional DLLs (lame-enc.dll, libmp3lame-0.dll, etc.)
- AMR support requires appropriate DLLs (libopencore-amrnb-0.dll, libopencore-amrwb-0.dll)

Sources: [README.win32:7-38](), [README.win32:85-101](), [README.win32:128-155]()

## macOS Installation

### Building on macOS

The `osxbuild` script automates building SoX for macOS:

1. Configuration with appropriate SDK paths:
   ```bash
   ./configure \
     --disable-shared \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad \
     --enable-dl-amrnb --enable-dl-amrwb \
     CPP=cpp \
     CPPFLAGS="-I/usr/local/10.9/include -I/usr/local/include" \
     CFLAGS="-isysroot ${MacOSXSDK}" \
     LDFLAGS="-L/usr/local/10.9/lib -isysroot ${MacOSXSDK}"
   ```

2. Creates a self-contained binary and a ZIP archive with symlinks for `soxi`, `play`, and `rec`

Sources: [osxbuild:54-75](), [osxbuild:89-123]()

### macOS-Specific Considerations

- Binary is built as a statically linked executable for maximum compatibility
- MP3 support requires additional libraries (libmp3lame.dylib, libmad.dylib)
- AMR support requires appropriate libraries (libopencore-amrnb.dylib, libopencore-amrwb.dylib)

Sources: [README.osx:7-13](), [README.osx:53-88](), [README.osx:89-111]()

## Optional Format Support

### Dynamic Format Loading

SoX supports dynamic loading of format handlers at runtime, which is especially useful for licensing and distribution reasons:

```
./configure --enable-[format]=dyn
```

This creates modules that SoX loads at runtime if available, allowing distribution of SoX without including potentially restricted format handlers.

Sources: [INSTALL:114-130]()

### MP3 Support

MP3 support in SoX requires external libraries that aren't included due to patent restrictions:

- For encoding: Lame MP3 encoder library
- For decoding: MAD MP3 decoder library

Implementation in code:
- Detection via dynamic loading in [src/mp3.c]()
- Loading libraries at runtime with `libltdl`

Sources: [README.win32:85-127](), [README.osx:53-88]()

### AMR-NB/AMR-WB Support

AMR support also requires external libraries:

- For AMR-NB: OpenCore AMR-NB library
- For AMR-WB: OpenCore AMR-WB or VisualOn AMR-WB libraries

Implementation in code:
- Dynamic library loading in [src/amr-nb.c:48-88]() and [src/amr-wb.c:48-113]()
- Format handlers defined in [src/amr.h:20-335]()

```c
// AMR-NB OpenCore library detection
#ifdef DL_OPENCORE_AMRNB
  #define AMR_FUNC  LSX_DLENTRY_DYNAMIC
#else
  #define AMR_FUNC  LSX_DLENTRY_STATIC
#endif
```

Sources: [src/amr-nb.c:18-23](), [src/amr-wb.c:18-23](), [README.win32:128-155](), [README.osx:89-111]()

### LADSPA Plugin Support

SoX supports LADSPA (Linux Audio Developer's Simple Plugin API) plugins:

- Plugin loading controlled by `LADSPA_PATH` environment variable
- Available on all platforms, though plugin availability varies

Sources: [README.win32:156-167](), [README.osx:118-129]()

## Testing Installation

To verify a successful installation:

1. Basic command test:
   ```bash
   sox --version
   ```

2. File conversion test:
   ```bash
   sox monkey.wav monkey.xxx
   ```

3. Playback test (if supported):
   ```bash
   ./play monkey.xxx
   # or
   ./sox monkey.xxx -d
   ```

Sources: [INSTALL:132-173]()

## Compatibility and Integration

The SoX installation system is designed to adapt to different environments while maintaining core functionality:

```mermaid
graph TD
    ConfigureAC["configure.ac"] -->|"autoconf"| ConfigureScript["configure script"]
    MakefileAM["Makefile.am"] -->|"automake"| MakefileIN["Makefile.in"]
    
    ConfigureScript -->|"processes"| MakefileIN
    ConfigureScript -->|"detects libraries"| FormatDetection["Format Detection"]
    
    FormatDetection --> EnabledFormats["Enabled Formats"]
    FormatDetection --> DisabledFormats["Disabled Formats"]
    
    EnabledFormats --> StaticFormats["Static Format Handlers<br>(linked into SoX)"]
    EnabledFormats --> DynamicFormats["Dynamic Format Handlers<br>(loaded at runtime)"]
    
    ConfigureScript --> PlatformSpecific["Platform-Specific Code"]
    
    PlatformSpecific --> POSIX_Code["POSIX Platform Code"]
    PlatformSpecific --> Windows_Code["Windows Platform Code"]
    PlatformSpecific --> MacOS_Code["macOS Platform Code"]
```

Sources: [INSTALL:4-8](), [INSTALL:114-130]()

## Troubleshooting

Common installation issues:

1. Missing libraries:
   - Ensure required libraries are installed
   - Check library paths with `CPATH` and `LIBRARY_PATH`

2. Runtime library loading errors:
   - For dynamic formats, ensure libraries are in correct paths
   - Windows: Place DLLs in same directory as sox.exe
   - macOS/Linux: Set appropriate library path variables

3. Format not recognized:
   - Check if format support was compiled in
   - For dynamic formats, verify libraries are available

Sources: [INSTALL:103-112](), [README.win32:85-127](), [README.osx:53-88]()

---

# Page: Windows Support

# Windows Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.osx](README.osx)
- [README.win32](README.win32)
- [cygbuild](cygbuild)
- [mingwbuild](mingwbuild)
- [osxbuild](osxbuild)

</details>



This document covers Windows-specific features, installation instructions, and build configurations for SoX. It explains how to use and build SoX on Windows platforms, as well as Windows-specific considerations and optional feature support.

## Installation and Usage

SoX binaries for Windows can be installed anywhere on your system. The only requirement is that the included DLL files (like `ZLIB1.DLL` and `LIBGOMP-1.DLL`) must be located either in the same directory as `SOX.EXE` or in a directory included in your system's PATH.

### Helper Applications

SoX on Windows supports three helper applications that provide simplified access to specific SoX functionality:

| Application | Purpose | Creation Method |
|-------------|---------|----------------|
| `SOXI.EXE` | Display audio file information | Copy of `SOX.EXE` |
| `PLAY.EXE` | Play audio files | Copy of `SOX.EXE` |
| `REC.EXE` | Record audio | Copy of `SOX.EXE` |

These helpers are not included in standard distributions to reduce package size, but you can create them yourself by copying the main executable:

```
copy sox.exe soxi.exe
copy sox.exe play.exe
copy sox.exe rec.exe
```

Alternatively, you can use the main SoX executable with specific options to achieve the same functionality:

| Helper | Equivalent SoX Command |
|--------|------------------------|
| `play` | `sox [input files and options] -d [effects]` |
| `rec` | `sox -d [output file and options] [effects]` |
| `soxi` | `sox --info [input files and options]` |

Sources: [README.win32:11-37]()

## Building SoX for Windows

There are two primary methods for building SoX for Windows: cross-compiling using MinGW on Linux, or building directly on Windows using Cygwin.

### Windows Build System

```mermaid
flowchart LR
    subgraph "Build Methods"
        MinGW["MinGW\nCross-compilation"]
        Cygwin["Cygwin\nNative Windows build"]
    end

    subgraph "Configuration"
        Configure["./configure\nwith Windows options"]
        Deps["External Libraries"]
    end

    subgraph "Packaging"
        Zip["ZIP Archive"]
        NSIS["Windows Installer\n(optional)"]
    end

    MinGW --> Configure
    Cygwin --> Configure
    Configure --> Build["make"]
    Deps --> Build
    Build --> Zip
    Build --> NSIS
```

Sources: [mingwbuild](), [cygbuild]()

### Cross-Compiling with MinGW

The `mingwbuild` script automates building SoX for Windows from a Linux system (typically Fedora) using the MinGW32 cross-compiler. This is the preferred method for creating official Windows releases.

Key steps in the process:

1. Configure SoX with MinGW and appropriate options:
   ```
   mingw32-configure \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     LDFLAGS="-L/usr/local/lib" CPPFLAGS=-I/usr/local/include \
     SNDFILE_LIBS="${TMP_SNDFILE_LIBS}"
   ```

2. Build the SoX binary and documentation:
   ```
   make -s all txt $DOC_TARGETS
   ```

3. Strip the executable to reduce size:
   ```
   ${STRIP} src/.libs/sox.exe
   ```

4. Package the build with required DLLs and documentation.

5. Optionally create a Windows installer using `nsiswrapper`.

Sources: [mingwbuild:73-144]()

### Building with Cygwin

The `cygbuild` script automates building a static Windows binary of SoX using Cygwin directly on a Windows system. This approach reduces DLL dependencies but may result in a larger executable.

Key steps in the process:

1. Configure SoX with static library preferences:
   ```
   ./configure \
     --disable-shared \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     CC=gcc CPP=cpp \
     CPPFLAGS=-I/usr/local/include \
     LDFLAGS="-L/usr/local/lib" \
     SNDFILE_LIBS="-lsndfile -lFLAC -lvorbisenc -lvorbisfile -lvorbis -logg"
   ```

2. Build SoX and documentation:
   ```
   make -s all pdf txt
   ```

3. Package the build with necessary supporting files.

Sources: [cygbuild:64-123]()

## External Library Dependencies

SoX for Windows relies on several external libraries to support various audio formats. The following diagram shows the relationship between SoX and its dependencies on Windows:

```mermaid
graph TD
    SOX["SOX.EXE"] --> Core["Core Libraries"]
    SOX --> Optional["Optional Libraries"]

    subgraph "Core Libraries"
        ZLIB["ZLIB1.DLL"]
        GOMP["LIBGOMP-1.DLL"]
        PTHREAD["LIBWINPTHREAD-1.DLL"]
    end

    subgraph "Optional Libraries"
        FLAC["LIBFLAC-8.DLL"]
        OGG["LIBOGG.DLL"]
        VORBIS["LIBVORBIS.DLL"]
        SNDFILE["LIBSNDFILE.DLL"]
        ID3["LIBID3TAG.DLL"]
        PNG["LIBPNG.DLL"]
        WAVPACK["LIBWAVPACK.DLL"]
    end

    subgraph "Dynamically Loaded"
        MP3["MP3 Support"]
        AMR["AMR Support"]
    end

    MP3 --> LAME["LAME-ENC.DLL/\nLIBMP3LAME.DLL"]
    MP3 --> MAD["LIBMAD.DLL"]
    AMR --> AMRNB["LIBOPENCORE-AMRNB.DLL"]
    AMR --> AMRWB["LIBOPENCORE-AMRWB.DLL"]

    SOX -.-> MP3
    SOX -.-> AMR
```

Sources: [mingwbuild:8-71](), [README.win32:7-10](), [README.win32:85-155]()

## Optional Features

### MP3 Support

SoX can read and write MP3 files, but due to patent restrictions, the necessary DLLs are not included in the standard distribution. To enable MP3 support:

1. For encoding/writing MP3 files, obtain one of these libraries:
   - `lame-enc.dll`
   - `libmp3lame-0.dll`
   - `libmp3lame.dll`
   - `cygmp3lame-0.dll`

2. For decoding/reading MP3 files, obtain one of these libraries:
   - `libmad-0.dll`
   - `libmad.dll`
   - `cygmad-0.dll`

3. Place the DLL(s) in the same directory as `sox.exe`.

Instructions for building these libraries using MSYS are provided in the README.win32 file.

Sources: [README.win32:85-127]()

### AMR-NB/AMR-WB Support

SoX supports AMR-NB and AMR-WB formats, but like MP3, the necessary DLLs are not included. To enable AMR support:

1. For AMR-NB support, obtain one of these libraries:
   - `libamrnb-3.dll`
   - `libopencore-amrnb-0.dll`
   - `libopencore-amrnb.dll` 

2. For AMR-WB support, obtain one of these libraries:
   - `libamrwb-3.dll`
   - `libopencore-amrwb-0.dll`
   - `libopencore-amrwb.dll`

3. Place the DLL(s) in the same directory as `sox.exe`.

Instructions for building these libraries using MSYS are also provided in README.win32.

Sources: [README.win32:128-155]()

### Internet Streaming with wget

SoX can use the wget utility to load files over the internet. The Windows distribution includes a binary copy of wget for convenience.

For SoX to use wget:
1. Ensure wget.exe is located in your PATH or in the same directory as sox.exe
2. Configure wget by editing the wget.ini file in the same directory as wget.exe

Sources: [README.win32:67-83]()

### LADSPA Plugin Support

SoX has built-in support for LADSPA (Linux Audio Developer's Simple Plugin API) plugins. While these plugins are primarily designed for Linux, some are available for Windows through projects like Audacity.

To use LADSPA plugins:
1. Obtain Windows-compatible LADSPA plugins
2. Set the LADSPA_PATH environment variable to the directory containing the plugins

Sources: [README.win32:156-168]()

## Windows Build Configuration

SoX's Windows builds are configured to support a wide range of audio formats through external libraries. The build scripts (`mingwbuild` and `cygbuild`) document the process for compiling these dependencies:

| Library | Purpose | Build Command |
|---------|---------|--------------|
| libpng | PNG format support | `mingw32-configure --disable-shared --enable-static` |
| wavpack | WavPack format support | `mingw32-configure --disable-shared --enable-static` |
| flac | FLAC format support | `mingw32-configure --disable-ogg --disable-shared --enable-static` |
| libogg | Ogg container format support | `mingw32-configure --disable-shared --enable-static` |
| libvorbis | Ogg Vorbis format support | `mingw32-configure --disable-shared --enable-static` |
| libsndfile | Various audio format support | `mingw32-configure --disable-shared --enable-static` |
| libid3tag | ID3 tag support | `mingw32-configure --disable-shared --enable-static` |

Sources: [mingwbuild:14-71](), [cygbuild:16-62]()

---

# Page: macOS Support

# macOS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.osx](README.osx)
- [README.win32](README.win32)
- [cygbuild](cygbuild)
- [mingwbuild](mingwbuild)
- [osxbuild](osxbuild)

</details>



This document details the specific features, build process, and deployment considerations for running SoX on macOS systems. It covers how to build SoX for macOS, the macOS-specific architecture, and how to add optional features like MP3 support. For information about Windows support, see [Windows Support](#7.1), and for Linux/Unix support, see [Linux/Unix Support](#7.3).

## 1. Overview of macOS Support

SoX on macOS is distributed as a self-contained statically linked executable that can be installed anywhere on the system. The macOS version includes special considerations for system compatibility, library dependencies, and platform-specific features.

```mermaid
flowchart TD
    subgraph "SoX on macOS"
        "sox"["sox executable"] -- "symlinked as" --> "soxi"["soxi utility"]
        "sox" -- "symlinked as" --> "play"["play utility"] 
        "sox" -- "symlinked as" --> "rec"["rec utility"]
        "sox" --> "CoreAudio"["Core Audio"]
        "sox" --> "StaticLibs"["Static Libraries"]
        "sox" -.-> "DynamicModules"["Optional Dynamic Modules"]
    end
    
    subgraph "Dynamic Modules"
        "DynamicModules" -.-> "MP3"["MP3 (libmp3lame/libmad)"]
        "DynamicModules" -.-> "AMR"["AMR (opencore-amr)"]
        "DynamicModules" -.-> "LADSPA"["LADSPA Plugins"]
    end
```

Sources: [README.osx:7-13](), [README.osx:53-69](), [README.osx:89-112]()

## 2. Building SoX for macOS

SoX for macOS uses a specialized build script (`osxbuild`) that creates a static binary optimized for compatibility across macOS versions.

### 2.1 Build Requirements

To build SoX for macOS, you need:

- macOS development environment with Xcode installed
- External libraries compiled for macOS
- The macOS SDK (preferably an older version like 10.9 for backward compatibility)

### 2.2 Build Process

The build process uses the `osxbuild` script which configures SoX with macOS-specific settings:

```mermaid
flowchart LR
    "osxbuild" --> "configure"["./configure with macOS flags"]
    "configure" --> "make"["make all txt"]
    "make" --> "package"["Create macOS package"]
    
    subgraph "Configuration"
        "SetSDK"["Set MacOSX SDK path"]
        "StaticBuild"["--disable-shared"]
        "DynamicLoading"["enable-dl-lame, enable-dl-mad, etc."]
        "SDKFlags"["Set CFLAGS/LDFLAGS with isysroot"]
    end
    
    "configure" --- "Configuration"
```

Sources: [osxbuild:54-73]()

The script uses the following key configuration flags:

- `--disable-shared`: Creates a static build
- `--with-libltdl`: Enables the dynamic loading system
- `--enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb`: Enables dynamic loading of optional codecs
- `CFLAGS="-isysroot ${MacOSXSDK}"`: Uses the specified SDK
- `LDFLAGS="-L/usr/local/10.9/lib -isysroot ${MacOSXSDK}"`: Sets linking flags for the SDK

### 2.3 Library Dependencies

The macOS build requires several external libraries, which should be compiled statically:

| Library | Purpose | Build Notes |
|---------|---------|-------------|
| libpng | PNG format support | Compiled with SDK flags |
| wavpack | WavPack format support | Compiled with SDK flags |
| flac | FLAC format support | Requires special flags for C++ |
| libogg | Ogg container format | Compiled with SDK flags |
| libvorbis | Vorbis audio codec | Compiled with SDK flags |
| libsndfile | Audio file I/O | May need Carbon.h adjustments on newer macOS |
| libid3tag | ID3 tag support | Compiled with SDK flags |

Sources: [osxbuild:14-52]()

### 2.4 Dynamic Library Verification

The build script checks that the final executable doesn't depend on non-OS dynamic libraries:

```bash
dylib_need_to_ship=`otool -L src/sox | grep -v CoreAudio.framework | grep -v libz | grep -v libiconv | grep -v libSystem | grep -v libgcc_s | grep -v src/sox`
```

This ensures the binary will run on most macOS systems without requiring additional libraries to be distributed.

Sources: [osxbuild:77-87]()

## 3. Package Structure

The macOS package is distributed as a ZIP file containing:

- The `sox` executable
- Symlinks for `soxi`, `play`, and `rec`
- Documentation files in TXT format

```mermaid
graph TD
    "sox-X.Y.Z-macosx.zip" --> "sox"["sox executable"]
    "sox-X.Y.Z-macosx.zip" --> "soxi"["soxi symlink to sox"]
    "sox-X.Y.Z-macosx.zip" --> "play"["play symlink to sox"]
    "sox-X.Y.Z-macosx.zip" --> "rec"["rec symlink to sox"]
    "sox-X.Y.Z-macosx.zip" --> "docs"["Documentation (.txt files)"]
```

The symlinks allow users to invoke the same executable with different names to perform different functions, following the same pattern as on other platforms.

Sources: [osxbuild:89-123](), [README.osx:7-13]()

## 4. Adding Optional Features

Several additional features can be added to the macOS build of SoX.

### 4.1 MP3 Support

SoX doesn't include MP3 libraries due to patent restrictions, but you can add support:

1. Download and compile the Lame encoder and/or MAD decoder libraries
2. Place the libraries in a standard location or set `LTDL_LIBRARY_PATH`

```bash
# For Lame MP3 encoder
cd lame-398-2
./configure CFLAGS="-arch i386 -m32" LDFALGS="-arch i386"
make
sudo make install

# For MAD MP3 decoder
cd libmad-0.15.1b
./configure CFLAGS="-arch i386 -m32" LDFALGS="-arch i386"
make
sudo make install
```

Sources: [README.osx:53-88]()

### 4.2 AMR-NB/AMR-WB Support

Similar to MP3, AMR codecs can be added:

1. Download and compile the opencore-amr library
2. Place in a standard location or set `LTDL_LIBRARY_PATH`

```bash
cd opencore-amr-0.1.2
./configure CFLAGS="-arch i386 -m32" LDFALGS="-arch i386"
make
sudo make install

# Alternative method
cd opencore-amr-0.1.2
./build_osx.sh
```

Sources: [README.osx:89-117]()

### 4.3 LADSPA Plugin Support

SoX has built-in support for LADSPA plugins:

1. Obtain macOS LADSPA plugins (available from sources like Audacity)
2. Set the `LADSPA_PATH` environment variable to the plugin location

Sources: [README.osx:118-129]()

## 5. Architecture on macOS

SoX on macOS follows the same core architecture as on other platforms, with some platform-specific components.

```mermaid
flowchart TD
    "sox" --> "libSoX"["libSoX Core Library"]
    "libSoX" --> "FormatHandlers"["Format Handlers"]
    "libSoX" --> "Effects"["Effects System"]
    "libSoX" --> "CoreAudio"["Core Audio (macOS)"]
    
    "FormatHandlers" --> "StaticFormats"["Static Format Support"]
    "FormatHandlers" -.-> "DynamicFormats"["Dynamic Format Support"]
    
    subgraph "macOS Specific"
        "CoreAudio"
        "DynamicLoading"["Dynamic Library Loading (libltdl)"]
    end
    
    "libSoX" --> "DynamicLoading"
    "DynamicLoading" -.-> "DynamicFormats"
```

The main macOS-specific components are:

1. **Core Audio Integration**: SoX interfaces with macOS's Core Audio framework for audio playback and recording
2. **Dynamic Library Loading**: Uses libltdl to load optional codec libraries at runtime
3. **SDK Compatibility**: Built against older SDK versions to ensure wide compatibility

Sources: [osxbuild:54-73](), [README.osx:7-13]()

## 6. Known Issues and Solutions

### 6.1 Architecture Compatibility

When compiling optional libraries, ensure they match the architecture of the SoX binary:

```bash
# Example for 32-bit (older versions)
./configure CFLAGS="-arch i386 -m32" LDFALGS="-arch i386"

# For newer macOS versions, 64-bit might be required
```

### 6.2 Library Path Issues

If optional libraries aren't being found:

1. Ensure they're in a standard library path
2. Set `LTDL_LIBRARY_PATH` to the directory containing the libraries
3. Check library architecture matches SoX binary

Sources: [README.osx:53-69](), [README.osx:89-104]()

## 7. Conclusion

SoX on macOS offers a self-contained audio processing solution with the ability to expand functionality through optional components. The build system is designed to create widely compatible binaries that can run across different macOS versions without additional dependencies.

---

# Page: Linux/Unix Support

# Linux/Unix Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL](INSTALL)
- [src/amr-nb.c](src/amr-nb.c)
- [src/amr-wb.c](src/amr-wb.c)
- [src/amr.h](src/amr.h)

</details>



This document describes the specific features, installation procedures, and configurations for running SoX on Linux and Unix-like operating systems. SoX is designed to be highly compatible with POSIX systems, providing a robust audio processing toolset for Linux and Unix users. For Windows-specific information, see [Windows Support](#7.1), and for macOS-specific information, see [macOS Support](#7.2).

## System Requirements

SoX is designed to compile and run on any POSIX-compatible system, including:
- Linux distributions
- BSD variants
- Solaris
- Other Unix-like operating systems

The minimum system requirements are:
- 32-bit CPU
- 64-bit FPU
- C89 compatible compiler
- Standard development tools (make, etc.)

Sources: [INSTALL:4-8]()

## Installation Process

```mermaid
flowchart TD
    A["Optional Library Installation"] --> B["Configuration (./configure)"]
    B --> C["Compilation (make)"]
    C --> D["Installation (make install)"]
    D --> E["Testing (make installcheck)"]
    
    B -->|"--with-* flags"| F["Format Support Options"]
    B -->|"--enable-* flags"| G["Feature Options"]
    
    H["Library Path Setup"] -.-> B
    I["Include Path Setup"] -.-> B
    
    subgraph "Optional Steps"
        J["make html"] --> K["make install-html"]
        L["make pdf"] --> M["make install-pdf"]
    end
```

### Standard Installation

To install SoX on a Linux/Unix system, follow these steps:

1. Install any optional libraries you need for additional format support.
2. Run the configuration script:
   ```
   ./configure
   ```
3. Compile the code:
   ```
   make
   ```
4. Install the compiled binaries (may require root privileges):
   ```
   make install
   ```
5. Optionally run tests on the installed executable:
   ```
   make installcheck
   ```

The installation process places the main executable (`sox`), helper tools (`play`, `rec`, `soxi`), libraries, and manual pages in the appropriate system directories.

Sources: [INSTALL:52-67]()

### HTML and PDF Documentation

You can also build and install HTML and PDF versions of the documentation:

```
make html
make install-html
make pdf
make install-pdf
```

These steps may require root privileges for installation.

Sources: [INSTALL:69-77]()

## Configuration Options

SoX's `configure` script provides numerous options to customize the build. To see all available options:

```
./configure --help
```

### Distribution Identification

When building SoX for distribution, use the `--with-distro` option to identify the distribution:

```
./configure --with-distro='Super Linux OS 6.1'
```

This information helps with diagnosing bug reports.

Sources: [INSTALL:96-101]()

### Libraries in Non-Standard Locations

If libraries are installed in non-standard locations, set environment variables to inform the compiler and linker:

```
export CPATH=/usr/local/include
export LIBRARY_PATH=/usr/local/lib
```

Sources: [INSTALL:103-111]()

## Format Support Options

```mermaid
flowchart LR
    A["SoX Core"] --> B["Static Format Handlers"]
    A --> C["Dynamic Format Handlers"]
    
    subgraph "Format Handler Loading"
        C -->|"Runtime Loading"| D["libltdl"]
        D --> E["Format Libraries"]
    end
    
    subgraph "Format Examples"
        E --> F["FLAC (libFLAC)"]
        E --> G["MP3 (libmad/lame)"]
        E --> H["Ogg Vorbis (libvorbis)"]
        E --> I["AMR (opencore-amr)"]
    end
    
    J["./configure --enable-format=dyn"] -.-> C
    K["./configure --with-format"] -.-> B
```

SoX supports numerous audio formats, many of which require external libraries. These libraries need to be installed before compiling SoX to enable the corresponding format support.

### Optional Libraries

Key optional libraries supported on Linux/Unix systems include:

| Library | Purpose | License | URL |
|---------|---------|---------|-----|
| OpencoreAMR-NB/WB | AMR format support | Apache | http://sourceforge.net/projects/opencore-amr |
| VisualOn AMR-WB | AMR-WB encoding | Apache | http://sourceforge.net/projects/opencore-amr |
| FLAC | FLAC format support | BSD | http://flac.sourceforge.net |
| Lame | MP3 encoding | LGPL | http://lame.sourceforge.net |
| MAD | MP3 decoding | GPL | http://www.underbit.com/products/mad |
| Ogg Vorbis | Ogg Vorbis format | BSD | http://www.vorbis.com |
| libsndfile | Various formats | LGPL | http://www.mega-nerd.com/libsndfile |

Sources: [INSTALL:13-34]()

### Static vs. Dynamic Loading

Format handlers can be configured to be loaded either:

1. **Statically** (default): Format support is built directly into the SoX executable
2. **Dynamically**: Format support is loaded at runtime via shared libraries

To enable dynamic loading for a format, use the `=dyn` suffix:

```
./configure --enable-flac=dyn
```

This is particularly useful for distribution packaging, allowing separation of "free" and "non-free" components.

Sources: [INSTALL:91-94](), [INSTALL:117-130]()

## Linux Audio Device Support

SoX interfaces with Linux audio systems through device drivers. The commonly supported Linux audio systems include:

1. **ALSA** (Advanced Linux Sound Architecture): The standard sound system in the Linux kernel
2. **PulseAudio**: A sound server that runs on top of ALSA in most Linux distributions
3. **OSS** (Open Sound System): An older audio interface, still supported for compatibility

When using SoX with a sound device, the `-d` option or the `play` and `rec` commands utilize the appropriate device driver.

### Device Usage Examples

To play an audio file through the default sound device:
```
play audiofile.wav
```

Which is equivalent to:
```
sox audiofile.wav -d
```

To record from the default audio input:
```
rec recording.wav
```

Sources: [INSTALL:143-166]()

## AMR Format Support Example

The AMR format support in SoX demonstrates how external libraries are integrated and how format handlers are implemented on Linux/Unix systems.

```mermaid
flowchart TD
    A["SoX Format Handler API"] --> B["AMR Format Handler"]
    B --> C["AMR-NB Handler<br>(amr-nb.c)"]
    B --> D["AMR-WB Handler<br>(amr-wb.c)"]
    
    C -->|"Dynamic Loading"| E["OpenCore AMR-NB Library<br>(libopencore-amrnb)"]
    D -->|"Dynamic Loading"| F["OpenCore AMR-WB Library<br>(libopencore-amrwb)"]
    D -->|"Dynamic Loading"| G["VisualOn AMR-WB Library<br>(libvo-amrwbenc)"]
    
    H["LSX_DLENTRIES_TO_FUNCTIONS<br>(Dynamic Loading Macros)"] -.-> C
    H -.-> D
```

AMR (Adaptive Multi-Rate) support in SoX is implemented using external libraries that must be installed on the Linux/Unix system:

1. **OpenCore AMR libraries**: Provide decoding support for AMR-NB and AMR-WB formats
2. **VisualOn AMR-WB library**: Provides encoding support for AMR-WB

The implementation uses dynamic loading through the `libltdl` library on Linux/Unix systems, allowing SoX to function even when the AMR libraries are not present, and only loading them when needed.

Key files involved:
- [src/amr-nb.c](): AMR Narrow-Band format handler
- [src/amr-wb.c](): AMR Wide-Band format handler
- [src/amr.h](): Common AMR functionality and macros

Sources: [src/amr-nb.c:18-23](), [src/amr-wb.c:18-23](), [src/amr.h:21-134]()

## Testing SoX on Linux/Unix

After installation, you can test SoX functionality by converting an audio file:

```
sox input.wav output.mp3
```

For more thorough testing, SoX includes test scripts:

1. `tests.sh`: Basic functionality tests
2. `testall.sh`: More comprehensive tests

These scripts can be used to verify SoX functionality on your Linux/Unix system after installation or when developing new features.

Sources: [INSTALL:171-174]()

## Troubleshooting

When building SoX on Linux/Unix, watch for warnings during compilation. Any warnings about pointer mismatch or conversion should be carefully investigated as they may indicate serious issues.

If SoX is configured to load file formats dynamically, note that it won't be able to load them when running SoX from within the source directory until after SoX has been installed. To work around this for testing purposes, temporarily configure with `--without-libltdl`.

Sources: [INSTALL:58-61](), [INSTALL:135-139]()

---

# Page: Testing & Development

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skeleff.c](src/skeleff.c)
- [src/skelform.c](src/skelform.c)
- [src/testall.bat](src/testall.bat)
- [src/testall.sh](src/testall.sh)
- [src/tests.bat](src/tests.bat)
- [src/tests.sh](src/tests.sh)

</details>



This document provides detailed information for developers looking to test and extend the SoX audio processing system. It covers the available testing frameworks, outlines templates for developing new effects and format handlers, and provides best practices for development. For information about building SoX, see [Build System](#6).

## Test Framework

SoX includes several test scripts to verify correct functionality across different platforms and use cases.

```mermaid
flowchart TD
    subgraph "Test Scripts"
        tests_sh["tests.sh/tests.bat"]
        testall_sh["testall.sh/testall.bat"]
        sox_sample_test["sox_sample_test"]
    end

    subgraph "Testing Areas"
        format_conversion["Format Conversion Tests"]
        lossless_verification["Lossless Verification"]
        performance_tests["Performance Measurements"]
        vector_tests["Vector Tests"]
    end

    tests_sh --> lossless_verification
    tests_sh --> format_conversion
    tests_sh --> performance_tests
    tests_sh --> vector_tests
    tests_sh --> sox_sample_test
    testall_sh --> format_conversion
```

Sources: [src/tests.sh](), [src/testall.sh](), [src/testall.bat](), [src/tests.bat]()

### Main Test Script (tests.sh)

The primary test script `tests.sh` (or `tests.bat` for Windows) performs regression testing focused on lossless file conversion. It verifies that audio data remains intact after being converted between various formats.

Key features of the test script:

| Feature | Description |
|---------|-------------|
| Format Testing | Tests conversion between numerous audio formats (WAV, AIFF, FLAC, etc.) |
| Channel Variations | Can test with 1, 2, or 3 channels (using `-a` option) |
| Vector Tests | Compares output against reference files to verify correctness |
| Performance Testing | Measures read/write performance for different formats |
| Verbosity Control | Offers `-e` and `-V` options to control output verbosity |

To run the tests:

```bash
# Basic test run
./src/tests.sh

# Run with all channel configurations
./src/tests.sh -a

# Run with verbose output
./src/tests.sh -V

# Test with custom binary directory
./src/tests.sh --bindir=/path/to/sox/binaries
```

Sources: [src/tests.sh:15-64]()

### Format Testing Script (testall.sh)

The `testall.sh` script (or `testall.bat` for Windows) tests conversion of a sample file (monkey.wav) to various formats and back, ensuring the conversion process works correctly for all supported formats.

```bash
# Basic format test run
./src/testall.sh

# Test with a specific effect applied
./src/testall.sh "reverb 50"
```

Sources: [src/testall.sh](), [src/testall.bat]()

## Developing SoX Extensions

SoX's extensible architecture allows developers to add new functionality through two main extension points: effects and format handlers.

```mermaid
flowchart TD
    subgraph "SoX Extension Points"
        effect_handler["sox_effect_handler_t"]
        format_handler["sox_format_handler_t"]
    end

    subgraph "Templates"
        skeleff["skeleff.c<br>Effect Template"]
        skelform["skelform.c<br>Format Handler Template"]
    end

    subgraph "Extension Process"
        implement["Implement Required<br>Functions"]
        register["Register Handler"]
        test["Test Extension"]
    end

    skeleff --> effect_handler
    skelform --> format_handler
    effect_handler --> implement
    format_handler --> implement
    implement --> register
    register --> test
```

Sources: [src/skeleff.c](), [src/skelform.c]()

### Creating New Effects

To develop a new effect for SoX, use the skeleton effect template found in `src/skeleff.c`. This template provides the structure needed for any SoX effect.

#### Effect Handler Structure

Every effect must implement a handler that conforms to the `sox_effect_handler_t` interface:

```mermaid
classDiagram
    class "sox_effect_handler_t" {
        +char* name
        +char* usage
        +unsigned int flags
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
        +kill()
        +priv_size
    }

    class "Effect Implementation" {
        +getopts() - Parse command line options
        +start() - Initialize effect state
        +flow() - Process audio data
        +drain() - Handle remaining samples
        +stop() - Clean up when processing ends
        +kill() - Free resources
    }

    "sox_effect_handler_t" <|-- "Effect Implementation"
```

Sources: [src/skeleff.c:126-139]()

#### Key Functions for Effects

| Function | Purpose | Implementation Requirements |
|----------|---------|----------------------------|
| `getopts` | Process command-line arguments | Parse options and set private data |
| `start` | Initialize processing | Allocate resources, validate parameters |
| `flow` | Process audio samples | Transform input samples to output samples |
| `drain` | Handle remaining data | Process any buffered data after input ends |
| `stop` | Finalize processing | Clean up resources when processing ends |
| `kill` | Free resources | Free any allocated memory |

The key function is `flow`, which does the actual audio processing:

```c
static int flow(sox_effect_t * effp, const sox_sample_t *ibuf, sox_sample_t *obuf,
                size_t *isamp, size_t *osamp)
{
    // Process audio samples from ibuf to obuf
    // Return SOX_SUCCESS or SOX_EOF on error
}
```

Sources: [src/skeleff.c:63-91]()

#### Effect Registration

To make your effect available to SoX, create a function that returns a pointer to your effect handler:

```c
const sox_effect_handler_t *lsx_myeffect_effect_fn(void)
{
    static sox_effect_handler_t handler = {
        "myeffect", /* name */
        "[options]", /* usage */
        SOX_EFF_MCHAN, /* flags */
        getopts, start, flow, drain, stop, kill,
        sizeof(priv_t)
    };
    return &handler;
}
```

Sources: [src/skeleff.c:127-141]()

### Creating New Format Handlers

To add support for a new audio format, use the skeleton format handler template in `src/skelform.c`.

#### Format Handler Structure

Format handlers must implement the `sox_format_handler_t` interface:

```mermaid
classDiagram
    class "sox_format_handler_t" {
        +unsigned sox_lib_version_code
        +char* description
        +char** names
        +unsigned int flags
        +startread()
        +read_samples()
        +stopread()
        +startwrite()
        +write_samples()
        +stopwrite()
        +seek()
        +unsigned encoding[]
        +write_formats()
        +size_t priv_size
    }

    class "Format Implementation" {
        +startread() - Read file header
        +read_samples() - Read audio samples
        +stopread() - Clean up after reading
        +startwrite() - Write file header
        +write_samples() - Write audio samples
        +stopwrite() - Finalize file
        +seek() - Seek to position in file
    }

    "sox_format_handler_t" <|-- "Format Implementation"
```

Sources: [src/skelform.c:208-215]()

#### Key Functions for Format Handlers

| Function | Purpose | Implementation Requirements |
|----------|---------|----------------------------|
| `startread` | Read file header | Parse format information, set signal parameters |
| `read_samples` | Read audio samples | Convert from file format to sox_sample_t |
| `stopread` | Clean up after reading | Close resources used during reading |
| `startwrite` | Write file header | Write format header, prepare for sample writing |
| `write_samples` | Write audio samples | Convert from sox_sample_t to file format |
| `stopwrite` | Finalize file | Update headers with final sample count if needed |
| `seek` | Seek in the file | Position to a specific sample offset |

The key functions are `read_samples` and `write_samples`, which handle the actual data conversion:

```c
static size_t read_samples(sox_format_t * ft, sox_sample_t *buf, size_t len)
{
    // Read raw data and convert to sox_sample_t
    // Return number of samples read
}

static size_t write_samples(sox_format_t * ft, const sox_sample_t *buf, size_t len)
{
    // Convert sox_sample_t to format-specific representation
    // Return number of samples written
}
```

Sources: [src/skelform.c:78-105](), [src/skelform.c:152-176]()

#### Format Handler Registration

Register your format handler using the `LSX_FORMAT_HANDLER` macro:

```c
LSX_FORMAT_HANDLER(myformat)
{
    static const char *names[] = {"myf", NULL};
    static const unsigned encodings[] = {
        SOX_ENCODING_SIGN2, 16, 0,
        SOX_ENCODING_UNSIGNED, 8, 0,
        0
    };
    
    static sox_format_handler_t handler = {
        SOX_LIB_VERSION_CODE,
        "My Format Description",
        names, 0,
        startread, read_samples, stopread,
        startwrite, write_samples, stopwrite,
        seek, encodings, NULL, sizeof(priv_t)
    };
    
    return &handler;
}
```

Sources: [src/skelform.c:192-218]()

## Testing Your Extensions

When developing new effects or format handlers, it's crucial to thoroughly test your implementation. The existing test scripts provide a good starting point.

### Testing Effects

1. Build SoX with your new effect
2. Create test audio files that will demonstrate your effect
3. Run your effect with various parameter combinations
4. Verify the output is as expected

### Testing Format Handlers

1. Build SoX with your new format handler
2. Create test files in your format (if available)
3. Use the test scripts to convert between your format and other formats:

```bash
# Add your format to testall.sh
./sox input.wav output.myformat
./sox output.myformat output.wav
```

4. Verify that the conversion is lossless (or as expected for lossy formats)

You can extend `tests.sh` to include your format in the regression tests.

## Development Best Practices

When developing for SoX, follow these best practices:

1. **Study existing code**: Look at similar effects or formats to understand the patterns and approaches used.

2. **Parameter validation**: Always validate input parameters and fail gracefully with informative error messages.

3. **Memory management**: Be careful with memory allocation and deallocation - use the appropriate lifecycle functions.

4. **Error handling**: Check return values from functions and propagate errors appropriately.

5. **Documentation**: Document your code, especially the public interfaces and usage information.

6. **Testing**: Create comprehensive tests for your extensions.

7. **Edge cases**: Consider boundary conditions, unusual parameter values, and error scenarios.

8. **Performance**: Audio processing can be CPU-intensive; optimize your code where appropriate.

Sources: [src/skeleff.c](), [src/skelform.c](), [src/tests.sh]()

## Contributing to SoX

When you've developed and tested your extension, you can contribute it to the SoX project:

1. Ensure your code follows SoX coding conventions
2. Create test cases for your extension
3. Write documentation for your extension
4. Submit your contribution to the project maintainers

Remember that all contributions should include appropriate tests to verify their functionality.