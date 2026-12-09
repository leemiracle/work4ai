<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 3 Command-Line Interface · fetched 2026-12-09 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demucs/__main__.py](demucs/__main__.py)
- [demucs/separate.py](demucs/separate.py)

</details>



This document provides a comprehensive reference for using Demucs' command-line interface (CLI) for audio source separation. The CLI is the primary method for end users to perform music source separation tasks. For information about using Demucs programmatically, see the [Python API](#4).

## Overview

The Demucs command-line interface allows users to separate audio tracks into individual stems (vocals, drums, bass, other) using various pre-trained models. It provides numerous options for controlling input/output formats, separation quality, and resource utilization.

```mermaid
flowchart TD
    subgraph "CLI Architecture"
        User(["User"]) -->|"demucs track.mp3"| MainEntry["__main__.py entry point"]
        MainEntry --> SeparateMain["separate.py: main()"]
        SeparateMain --> ArgParser["get_parser()"]
        SeparateMain --> |"creates"| SepObject["Separator object"]
        SepObject --> |"for each track"| SepProcess["separate_audio_file()"]
        SepProcess --> SaveOutput["save_audio()"]
    end
```

Sources: [demucs/__main__.py:1-10](), [demucs/separate.py:102-221]()

## Basic Usage

The simplest way to use Demucs is to run the following command:

```bash
demucs path/to/audio_file.mp3
```

This will:
1. Load the default model (currently `htdemucs`)
2. Separate the audio into four stems (vocals, drums, bass, other)
3. Save the output as WAV files in `separated/MODEL_NAME/TRACK_NAME/`

When processing multiple files, simply list them after the command:

```bash
demucs track1.mp3 track2.wav path/to/track3.flac
```

Sources: [demucs/separate.py:154-162]()

## Command-Line Arguments

Demucs offers numerous command-line arguments for customizing the separation process.

### Input and Output Options

```mermaid
graph LR
    subgraph "Input/Output Arguments"
        Tracks["tracks"] -->|"Input audio files"| IO["I/O Control"]
        OutDir["--out, -o"] -->|"Output directory"| IO
        Filename["--filename"] -->|"Output filename template"| IO
        Format["--mp3, --flac"] -->|"Output format"| IO
        BitDepth["--int24, --float32"] -->|"Output bit depth"| IO
        MP3Options["--mp3-bitrate, --mp3-preset"] -->|"MP3 encoding options"| IO
    end
```

Sources: [demucs/separate.py:24-42](), [demucs/separate.py:74-92]()

| Argument | Description | Default |
|----------|-------------|---------|
| `tracks` | Path to input audio files | Required argument |
| `-o, --out` | Directory where separated tracks will be saved | `separated` |
| `--filename` | Template for output filenames | `{track}/{stem}.{ext}` |
| `--int24` | Save WAV files as 24-bit integer | False |
| `--float32` | Save WAV files as 32-bit float | False |
| `--mp3` | Convert output to MP3 format | False |
| `--mp3-bitrate` | Bitrate for MP3 files | 320 |
| `--mp3-preset` | MP3 encoder preset (2-7, 2=highest quality) | 2 |
| `--flac` | Convert output to FLAC format | False |
| `--clip-mode` | Clipping strategy (`rescale`, `clamp`, `none`) | `rescale` |

Sources: [demucs/separate.py:29-92]()

### Model Selection and Processing Options

```mermaid
graph TD
    subgraph "Model and Processing Arguments"
        Model["--name, -n"] -->|"Select model"| ModelControl["Model Control"]
        Repo["--repo"] -->|"Model repository"| ModelControl
        
        Device["--device, -d"] -->|"CPU/CUDA"| ProcControl["Processing Control"]
        Shifts["--shifts"] -->|"Random shifts"| ProcControl
        Segment["--segment"] -->|"Chunk size"| ProcControl
        Split["--no-split"] -->|"Disable chunking"| ProcControl
        Overlap["--overlap"] -->|"Overlap between chunks"| ProcControl
        Jobs["--jobs, -j"] -->|"Parallel jobs"| ProcControl
    end
```

Sources: [demucs/separate.py:42-97]()

| Argument | Description | Default |
|----------|-------------|---------|
| `-n, --name` | Model to use for separation | `htdemucs` |
| `--repo` | Repository to fetch models from | - |
| `-d, --device` | Device to use for processing | `cuda` if available, else `cpu` |
| `--shifts` | Number of random shifts for equivariant stabilization | 1 |
| `--overlap` | Overlap between splits | 0.25 |
| `--segment` | Split size of each chunk in seconds | - |
| `--no-split` | Don't split audio (may use more memory) | - |
| `-j, --jobs` | Number of parallel jobs | 0 |

Sources: [demucs/separate.py:42-97]()

### Special Separation Modes

```mermaid
graph LR
    subgraph "Two-Stem Separation"
        TwoStems["--two-stems=vocals"] -->|"Karaoke mode"| Output["Vocals + No-Vocals"]
        OtherMethod["--other-method"] -->|"add/minus/none"| Output
    end
```

Sources: [demucs/separate.py:66-72]()

| Argument | Description | Default |
|----------|-------------|---------|
| `--two-stems` | Only separate the specified stem (e.g., `vocals`) | - |
| `--other-method` | How to get complementary stem (`add`, `minus`, `none`) | `add` |

Sources: [demucs/separate.py:66-72]()

## Separation Process

The separation process follows this flow:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Load Audio"]
    B --> C{"Split into Chunks?"}
    C -->|"Yes"| D["Process in Chunks"]
    C -->|"No"| E["Process as Single File"]
    D --> F["Apply Model"]
    E --> F
    F --> G{"Two-stem Mode?"}
    G -->|"Yes"| H["Extract Selected Source"]
    G -->|"No"| I["All Sources"]
    H --> J["Save Output Files"]
    I --> J
```

Sources: [demucs/separate.py:154-219]()

The CLI handles the following key steps:
1. Parsing command-line arguments using `get_parser()`
2. Creating a `Separator` object with the specified parameters
3. Processing each input track to extract stems
4. Saving the separated stems according to output specifications

## Example Commands

### Basic Separation
```bash
demucs input.mp3
```

### Using a Specific Model
```bash
demucs -n mdx_extra input.mp3
```

### Karaoke Mode (Vocals Extraction)
```bash
demucs --two-stems=vocals input.mp3
```

### Memory-Efficient Processing
```bash
demucs --segment 10 -d cpu input.mp3
```

### MP3 Output
```bash
demucs --mp3 --mp3-bitrate 320 input.mp3
```

Sources: [demucs/separate.py:184-218]()

## Memory Management

The memory requirements for separation depend on the model and input audio length. For GPU acceleration, you need at least 3GB of VRAM, with approximately 7GB recommended for optimal performance.

Memory usage can be controlled with these options:
- `--segment`: Sets the maximum audio chunk size in seconds
- `--device cpu`: Forces CPU processing (slower but uses less GPU memory)
- `--overlap`: Controls the overlap between segments (lower values use less memory)

For Transformer-based models like `htdemucs`, there is a maximum allowed segment length (typically 7.8 seconds).

Sources: [demucs/separate.py:129-136](), [README.md:201-202]()

## Available Models

The CLI can use various pre-trained models:

| Model | Description |
|-------|-------------|
| `htdemucs` | Hybrid Transformer Demucs (default) |
| `htdemucs_ft` | Fine-tuned version of `htdemucs` (better quality, slower) |
| `htdemucs_6s` | 6-source version (adds piano and guitar) |
| `hdemucs_mmi` | Hybrid Demucs v3 |
| `mdx` | MDX challenge winning model |
| `mdx_extra` | MDX challenge 2nd place with extra training data |
| `mdx_q`, `mdx_extra_q` | Quantized (smaller) versions of MDX models |

Use `demucs --list-models` to see all available models.

Sources: [demucs/separate.py:105-111](), [README.md:220-232]()

## Output Structure

By default, separated tracks are stored with this directory structure:
```
separated/MODEL_NAME/TRACK_NAME/SOURCE.wav
```

Where:
- `MODEL_NAME` is the model used (e.g., `htdemucs`)
- `TRACK_NAME` is the input filename without extension
- `SOURCE` is one of the stems (e.g., `vocals`, `drums`, `bass`, `other`)

The output filename pattern can be customized with the `--filename` option using these variables:
- `{track}`: Input filename without extension
- `{trackext}`: Input file extension
- `{stem}`: Name of the stem
- `{ext}`: Output file extension

Sources: [demucs/separate.py:35-41](), [demucs/separate.py:151-153]()

## CLI Architecture

The CLI functionality is implemented through these key components:

```mermaid
graph TD
    subgraph "CLI Implementation"
        MainEntry["__main__.py: Entry point"] -->|"calls"| MainFunc["separate.py: main()"]
        MainFunc -->|"creates"| Parser["separate.py: get_parser()"]
        MainFunc -->|"instantiates"| SepApi["api.py: Separator class"]
        SepApi -->|"utilizes"| AudioProcess["Audio Processing"]
        SepApi -->|"loads"| ModelLoad["Model Loading"]
        SepApi -->|"for each track"| Separation["Separation Logic"]
        Separation --> SaveAudio["save_audio()"]
    end
```

Sources: [demucs/__main__.py:1-10](), [demucs/separate.py:21-100](), [demucs/separate.py:102-221]()

The command-line interface is implemented by:
1. `__main__.py`: Simple entry point that calls `separate.main()`
2. `separate.py`: Contains the argument parser and main separation logic
3. `api.py`: Contains the `Separator` class used by the CLI

---

