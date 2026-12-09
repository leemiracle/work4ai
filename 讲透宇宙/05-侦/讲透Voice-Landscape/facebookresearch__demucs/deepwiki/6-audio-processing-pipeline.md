<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 6 Audio Processing Pipeline · fetched 2026-12-09 -->

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/apply.py](demucs/apply.py)
- [demucs/audio.py](demucs/audio.py)

</details>



This document describes the audio processing pipeline in Demucs, detailing how audio is handled from input to output during the source separation process. The pipeline includes loading audio files, processing them for model application, applying separation models, and generating the final output audio stems. For information about model architectures, see [Model Architecture](#5).

## Overview of the Audio Processing Pipeline

The audio processing pipeline in Demucs manages the entire flow of audio data through the system, encompassing loading, transformation, model application, and output generation. This pipeline is designed to handle various audio formats and efficiently process them while maintaining high quality output.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Loading"]
    B --> C["Preprocessing"]
    C --> D["Model Application"]
    D --> E["Postprocessing"]
    E --> F["Output Stems"]

    subgraph "Audio Loading"
        B1["AudioFile Class"]
        B2["ffmpeg Decoding"]
    end

    subgraph "Preprocessing"
        C1["Resampling"]
        C2["Channel Conversion"]
        C3["Chunking"]
    end

    subgraph "Model Application"
        D1["Time Shifting"]
        D2["Overlap Processing"]
        D3["Model Forward Pass"]
    end

    subgraph "Postprocessing"
        E1["Combining Chunks"]
        E2["Clip Prevention"]
        E3["Format Conversion"]
    end

    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
    C2 --> C3
    D --> D1
    D1 --> D2
    D2 --> D3
    E --> E1
    E1 --> E2
    E2 --> E3
```

Sources: [demucs/audio.py:27-142](), [demucs/apply.py:145-322]()

## Audio Input Processing

The audio input processing component handles loading audio files in various formats and preparing them for model application. This stage is critical as it ensures that audio data is in the correct format expected by the separation models.

### The AudioFile Class

The `AudioFile` class is the primary entry point for loading audio data in Demucs. It provides a flexible interface to read audio from any format supported by ffmpeg, with support for resampling and channel conversion on the fly.

```mermaid
classDiagram
    class AudioFile {
        +path: Path
        +_info: dict
        +__init__(path: Path)
        +info() dict
        +duration() float
        +_audio_streams() list
        +channels(stream=0) int
        +samplerate(stream=0) int
        +read(seek_time, duration, streams, samplerate, channels) Tensor
    }
```

Key capabilities of the `AudioFile` class:
- Reading audio from any ffmpeg-supported format
- Extracting specific time segments
- Resampling to a target sample rate
- Converting to a specific number of channels
- Handling multi-stream audio files

Sources: [demucs/audio.py:28-140]()

### Audio Reading Process

The reading process uses ffmpeg to decode audio files and convert them to raw PCM format, which is then loaded as a PyTorch tensor:

```mermaid
flowchart LR
    A["Audio File"] --> B["ffprobe\nMetadata Extraction"]
    A --> C["ffmpeg\nDecoding"]
    C --> D["Raw PCM Data"]
    D --> E["PyTorch Tensor\nConversion"]
    E --> F["Channel & Sample Rate\nConversion"]
    F --> G["Final Audio Tensor"]
```

The `read` method in `AudioFile` provides several options:
- `seek_time`: For reading from a specific point in the audio
- `duration`: For limiting the length of audio read
- `streams`: For selecting specific audio streams
- `samplerate`: For resampling during reading
- `channels`: For converting to mono or specific channel count

Sources: [demucs/audio.py:71-140]()

## Audio Processing for Model Application

Once audio is loaded, it must be processed appropriately for model application. This involves handling chunks of audio, applying time shifts, and managing overlaps between segments.

### Chunking and Overlap Processing

For long audio files or models with large memory requirements, Demucs uses a chunking strategy that breaks the audio into smaller segments, processes each segment, and then combines the results:

```mermaid
flowchart TD
    A["Full Audio"] --> B["Split into Chunks"]
    B --> C["Process Each Chunk"]
    C --> D["Apply Weight Window"]
    D --> E["Overlap-Add Combination"]
    E --> F["Complete Separated Audio"]

    subgraph "Chunk Processing"
        C1["Chunk 1"]
        C2["Chunk 2"]
        C3["Chunk 3"]
        C4["..."]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

Key aspects of chunking:
- Segments are typically 8 seconds long (configurable via the `segment` parameter)
- Overlapping windows use a transition power to ensure smooth transitions
- A weighted average is used for the overlapping regions

Sources: [demucs/apply.py:257-301]()

### The TensorChunk Class

The `TensorChunk` class provides an efficient way to handle audio chunks without creating unnecessary copies of data:

```mermaid
classDiagram
    class TensorChunk {
        +tensor: Tensor
        +offset: int
        +length: int
        +device: Device
        +__init__(tensor, offset, length)
        +shape() list
        +padded(target_length) Tensor
    }
```

This class allows for:
- Referencing a portion of a tensor without copying
- Adding padding as needed for processing
- Efficient handling of overlaps

Sources: [demucs/apply.py:82-132]()

### Time Shifting Technique

The "shift trick" is a key technique used to improve separation quality:

```mermaid
flowchart TD
    A["Original Mix"] --> B["Apply Random Time Shifts"]
    B --> C["Process Each Shifted Version"]
    C --> D["Apply Inverse Time Shifts"]
    D --> E["Average Results"]
    
    subgraph "Shifted Versions"
        C1["Shift 1"]
        C2["Shift 2"]
        C3["Shift n"]
    end
    
    C --> C1
    C --> C2
    C --> C3
```

The shift trick:
- Applies random time shifts (up to 0.5 seconds) to the input
- Processes each shifted version independently
- Applies the inverse shift to the output
- Averages all shifted outputs
- Makes the system effectively time-equivariant, improving SDR by up to 0.2 points

Sources: [demucs/apply.py:238-256]()

## Model Application Process

The core of the separation process is the application of one or more models to the processed audio input. This section covers how models are applied to audio data.

### The apply_model Function

The `apply_model` function is the central component for applying models to mixes:

```mermaid
flowchart TD
    A["Input Mix"] --> B{"Apply Shifts?"}
    B -->|"Yes"| C["Apply Multiple Shifts"]
    B -->|"No"| D{"Split?"}
    
    C --> I["Average Results"]
    I --> J["Return Separated Audio"]
    
    D -->|"Yes"| E["Split into Segments"]
    D -->|"No"| F["Process Entire Mix"]
    
    E --> G["Process Each Segment"]
    G --> H["Combine Segments"]
    H --> J
    
    F --> J
```

Key parameters:
- `shifts`: Number of time shifts to apply
- `split`: Whether to break the audio into segments
- `overlap`: Overlap between consecutive segments
- `transition_power`: Control for transition smoothness
- `segment`: Override for model segment length

Sources: [demucs/apply.py:145-322]()

### Bag of Models

For improved separation quality, Demucs supports using multiple models together as a "bag of models":

```mermaid
classDiagram
    class BagOfModels {
        +models: ModuleList
        +weights: list
        +audio_channels: int
        +samplerate: int
        +sources: list
        +__init__(models, weights, segment)
        +max_allowed_segment() float
    }
```

When applying a `BagOfModels`:
- Each model is applied independently
- Results are weighted according to the specified weights
- The weighted results are averaged to produce the final output

Sources: [demucs/apply.py:29-79](), [demucs/apply.py:201-229]()

## Audio Output Processing

After model application, the separated audio needs to be processed for output. This includes preventing clipping and converting to the desired output format.

### Clip Prevention

To prevent clipping in the output audio, Demucs provides several strategies:

```mermaid
flowchart LR
    A["Raw Separated Audio"] --> B{"Clip Prevention Mode"}
    B -->|"rescale"| C["Scale by Maximum Value"]
    B -->|"clamp"| D["Clamp to [-0.99, 0.99]"]
    B -->|"tanh"| E["Apply tanh Function"]
    B -->|"none"| F["No Prevention"]
    C --> G["Final Audio"]
    D --> G
    E --> G
    F --> G
```

Sources: [demucs/audio.py:218-233]()

### Format Conversion and Saving

Demucs supports saving audio in various formats with configurable parameters:

```mermaid
flowchart TD
    A["Separated Audio Tensor"] --> B["Clip Prevention"]
    B --> C{"Output Format"}
    C -->|".mp3"| D["MP3 Encoding"]
    C -->|".wav"| E["WAV Encoding"]
    C -->|".flac"| F["FLAC Encoding"]
    D --> G["Final Output Files"]
    E --> G
    F --> G
```

The `save_audio` function provides options for:
- Bitrate (for MP3)
- Bits per sample (for WAV and FLAC)
- Floating-point vs. integer PCM format
- MP3 encoding quality preset

Sources: [demucs/audio.py:236-265]()

## Key Utilities and Helper Functions

The audio processing pipeline includes several utility functions that support audio transformation and conversion.

### Channel Conversion

The `convert_audio_channels` function handles conversion between different channel configurations:

- **Mono to Stereo**: Duplicates the mono channel across all target channels
- **Stereo to Mono**: Averages all channels
- **Multi-channel to Fewer Channels**: Takes the first channels
- **Fewer Channels to More Channels**: Only supported for mono input

Sources: [demucs/audio.py:143-166]()

### Sample Rate Conversion

Sample rate conversion is handled through the `julius` library, which provides high-quality resampling:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Channel Conversion"]
    B --> C["julius.resample_frac()"]
    C --> D["Output Audio"]
```

Sources: [demucs/audio.py:169-172]()

### PCM Format Conversions

Various functions handle PCM format conversions:
- `i16_pcm`: Converts to 16-bit integer PCM
- `f32_pcm`: Converts to 32-bit float PCM
- `as_dtype_pcm`: Converts based on the specified dtype

Sources: [demucs/audio.py:175-196]()

## Complete Pipeline Flow

This diagram illustrates the complete flow of audio through the Demucs processing pipeline:

```mermaid
flowchart TD
    A["Input Audio File"] --> B["AudioFile.read()"]
    B --> C["Channel & Sample Rate Conversion"]
    C --> D{"Multiple Models?"}
    
    D -->|"Yes"| E["BagOfModels Processing"]
    D -->|"No"| F{"Apply Shifts?"}
    
    E --> K["Weighted Average"]
    
    F -->|"Yes"| G["Process Multiple Shifts"]
    F -->|"No"| H{"Split Audio?"}
    
    G --> L["Average Results"]
    
    H -->|"Yes"| I["Process Audio Chunks"]
    H -->|"No"| J["Process Entire Audio"]
    
    I --> M["Weighted Combination"]
    
    J --> N["Single Model Output"]
    L --> N
    M --> N
    K --> N
    
    N --> O["Clip Prevention"]
    O --> P["Format Conversion"]
    P --> Q["Output Files"]
```

Sources: [demucs/audio.py:1-265](), [demucs/apply.py:1-322]()

## Summary

The Audio Processing Pipeline in Demucs provides a robust and flexible framework for handling audio throughout the source separation process. Key features include:

1. **Flexible audio loading** via the `AudioFile` class with support for various formats
2. **Efficient chunking** to handle long audio tracks while maintaining memory efficiency
3. **Time shifting** to improve separation quality
4. **Model ensemble support** through the `BagOfModels` class
5. **Sophisticated output processing** with clip prevention and multiple format support

This pipeline ensures high-quality audio source separation while providing multiple configuration options to balance quality, speed, and memory requirements.

Sources: [demucs/audio.py:1-265](), [demucs/apply.py:1-322]()

---

