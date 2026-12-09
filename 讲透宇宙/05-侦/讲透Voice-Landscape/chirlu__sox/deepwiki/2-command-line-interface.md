<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 2 Command Line Interface · fetched 2026-12-09 -->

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

