<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [stable_whisper/__init__.py](stable_whisper/__init__.py)
- [stable_whisper/utils.py](stable_whisper/utils.py)

</details>



Stable-ts is a library that enhances the capabilities of OpenAI's [Whisper](https://github.com/openai/whisper) automatic speech recognition (ASR) model by focusing on timestamp reliability and extending its functionality. It addresses one of Whisper's primary limitations: inaccurate word and segment timestamps that can drift or misalign with the actual speech.

This page provides a high-level understanding of stable-ts, its architecture, and its key components. For detailed information about specific components, refer to the [Architecture and Core Components](#2) page.

Sources: [README.md:1-24](), [stable_whisper/_version.py:1-2]()

## Purpose and Key Features

Stable-ts modifies Whisper to:

1. Produce more accurate word-level and segment-level timestamps
2. Detect and suppress silence to improve timing accuracy
3. Support various model backends (original Whisper, Faster-Whisper, Hugging Face Transformers, MLX)
4. Enable text-to-audio alignment for correcting transcripts with accurate timings
5. Support multiple output formats (SRT, VTT, ASS, TSV, JSON)
6. Provide refinement tools for further improving timestamp precision

Sources: [README.md:3-24](), [README.md:64-96]()

## System Architecture Overview

Stable-ts builds upon Whisper's foundation while adding several key systems that work together to improve timestamp reliability.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Stable-ts Core"
        WhisperResult["WhisperResult\nData Structure"]
        TranscriptionEngine["Transcription Engine"]
        AlignmentSystem["Alignment System"]
        TimestampRefinement["Timestamp Refinement"]
        StabilizationSystem["Silence Suppression\n& Stabilization"]
        OutputFormatting["Output Formatting"]
    end

    subgraph "Model Backends"
        OriginalWhisper["Original Whisper"]
        FasterWhisper["Faster-Whisper"]
        HFWhisper["Hugging Face Whisper"]
        MLXWhisper["MLX Whisper"]
        NonWhisperASR["Non-Whisper ASR"]
    end

    subgraph "Audio Processing"
        AudioLoading["Audio Loading"]
        VoiceIsolation["Voice Isolation/Denoising"]
        VAD["Voice Activity Detection"]
    end

    subgraph "User Interface"
        PythonAPI["Python API"]
        CLI["Command Line Interface"]
    end

    OriginalWhisper & FasterWhisper & HFWhisper & MLXWhisper & NonWhisperASR --> TranscriptionEngine
    
    TranscriptionEngine <--> WhisperResult
    TranscriptionEngine <--> AlignmentSystem
    TranscriptionEngine <--> TimestampRefinement
    TranscriptionEngine <--> StabilizationSystem
    WhisperResult <--> OutputFormatting
    
    AudioLoading --> TranscriptionEngine
    VoiceIsolation --> TranscriptionEngine
    VAD --> StabilizationSystem
    
    PythonAPI & CLI --> TranscriptionEngine
```

Sources: [README.md:7-22](), [README.md:85-90](), [README.md:375-388](), [README.md:514-536]()

### Core Data Flow

```mermaid
flowchart LR
    Audio["Audio Input"] --> Preprocessing["Audio\nPreprocessing"]
    Preprocessing --> ModelSelection["Model Selection"]
    
    ModelSelection --> |Original| OW["Original Whisper"]
    ModelSelection --> |Faster| FW["Faster-Whisper"]
    ModelSelection --> |HF| HW["HuggingFace\nWhisper"]
    ModelSelection --> |MLX| MW["MLX Whisper"]
    ModelSelection --> |Custom| CW["Non-Whisper ASR"]
    
    OW & FW & HW & MW & CW --> RawTranscription["Raw Transcription"]
    
    RawTranscription --> WordTimestamps["Word-Level\nTimestamps"]
    WordTimestamps --> SilenceSuppression["Silence\nSuppression"]
    SilenceSuppression --> Refinement["Timestamp\nRefinement"]
    Refinement --> Regrouping["Segment\nRegrouping"]
    
    Regrouping --> Result["WhisperResult"]
    
    Result --> OutputFormat["Output Format"]
    OutputFormat --> |SRT/VTT| Subtitles
    OutputFormat --> |ASS| AdvancedSubtitles
    OutputFormat --> |TSV| TSV
    OutputFormat --> |TXT| PlainText
    OutputFormat --> |JSON| JSONData
```

Sources: [README.md:84-91](), [README.md:566-761]()

## Core Components

### WhisperResult Data Structure

The central data structure in stable-ts is `WhisperResult`, which contains the transcription results with accurate timestamps. It organizes data hierarchically:

```mermaid
classDiagram
    class WhisperResult {
        +segments: List[Segment]
        +language: str
        +to_srt_vtt()
        +to_ass()
        +to_tsv()
        +to_txt()
        +save_as_json()
        +suppress_silence()
        +regroup()
    }
    
    class Segment {
        +id: int
        +start: float
        +end: float
        +text: str
        +words: List[WordTiming]
    }
    
    class WordTiming {
        +word: str
        +start: float
        +end: float
        +probability: float
    }
    
    WhisperResult "1" *-- "many" Segment : contains
    Segment "1" *-- "many" WordTiming : contains
```

Sources: [README.md:92-293]()

### Alignment System

The alignment system allows synchronizing existing text with audio at the word level:

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> AudioProcessing["Audio Processing"]
    TextInput["Text or\nExisting Result"] --> Tokenization["Tokenization"]
    
    AudioProcessing & Tokenization --> AlignFunction["align()"]
    
    AlignFunction --> VADDetection["Voice Activity\nDetection"]
    AlignFunction --> TextSplitting["Text Splitting"]
    
    VADDetection & TextSplitting --> WordLevelAlignment["Word-Level\nAlignment"]
    
    WordLevelAlignment --> TimestampAdjustment["Timestamp\nAdjustment"]
    
    TimestampAdjustment --> AlignedResult["WhisperResult\nwith Aligned Timings"]
```

Sources: [README.md:860-882](), [README.md:889-890]()

### Model Integration

Stable-ts integrates with multiple Whisper implementations through a common interface:

```mermaid
flowchart TD
    subgraph "Model Loading Functions"
        LM["load_model()"]
        LFW["load_faster_whisper()"]
        LHW["load_hf_whisper()"]
        LMW["load_mlx_whisper()"]
    end
    
    subgraph "Model Implementations"
        OW["Original Whisper"]
        FW["Faster-Whisper"]
        HF["HuggingFace Transformers"]
        MLX["MLX Whisper"]
    end
    
    subgraph "Common Interface Methods"
        Transcribe["transcribe()"]
        Align["align()"]
        Refine["refine()"]
        Locate["locate()"]
    end
    
    LM --> OW
    LFW --> FW
    LHW --> HF
    LMW --> MLX
    
    OW & FW & HF & MLX --> Transcribe & Align & Refine & Locate
```

Sources: [README.md:87-90](), [README.md:102-137](), [README.md:375-506](), [README.md:514-563]()

### Stabilization and Silence Suppression

A key feature of stable-ts is its ability to detect silent periods and adjust timestamps accordingly:

```mermaid
flowchart TD
    Audio["Audio Input"] --> AudioPreprocessing["Audio Preprocessing"]
    
    subgraph "Silence Detection Methods"
        VAD["Voice Activity\nDetection (VAD)"]
        QuantizedWaveform["Waveform\nQuantization"]
    end
    
    AudioPreprocessing --> VAD
    AudioPreprocessing --> QuantizedWaveform
    
    VAD & QuantizedWaveform --> SilenceMask["Generate Silence Mask"]
    
    SilenceMask --> WordTimestampAdjustment["Word Timestamp\nAdjustment"]
    SilenceMask --> SegmentTimestampAdjustment["Segment Timestamp\nAdjustment"]
    
    WordTimestampAdjustment & SegmentTimestampAdjustment --> StabilizedResult["Stabilized WhisperResult"]
```

Sources: [README.md:142-148](), [README.md:192-203](), [README.md:207-218]()

## Usage

Stable-ts can be used both through its Python API and command-line interface.

### Python API

```python
import stable_whisper
model = stable_whisper.load_model('base')
result = model.transcribe('audio.mp3')
result.to_srt_vtt('audio.srt')
```

The library supports various functions:
- `load_model()` - Load original Whisper models
- `load_faster_whisper()` - Load Faster-Whisper models
- `load_hf_whisper()` - Load Hugging Face Whisper models
- `load_mlx_whisper()` - Load MLX Whisper models
- `transcribe()` - Transcribe audio with improved timestamps
- `align()` - Align existing text with audio
- `refine()` - Refine timestamps for greater accuracy

Sources: [README.md:87-90](), [README.md:375-439](), [README.md:514-548](), [README.md:860-890]()

### Command Line Interface

```
stable-ts audio.mp3 -o audio.srt
```

The CLI supports various options for model selection, output format, and timestamp adjustment.

Sources: [README.md:94-99](), [README.md:390-394](), [README.md:529-535](), [README.md:558-562]()

## Integration with Other Systems

Stable-ts can be used with:

1. **Original Whisper** - Direct enhancement of OpenAI's Whisper
2. **Faster-Whisper** - For improved performance through CTranslate2
3. **Hugging Face Whisper** - Integration with Hugging Face Transformers
4. **MLX Whisper** - Optimized for Apple Silicon devices
5. **Any ASR System** - Can post-process output from other ASR systems

Table of Available Models:

| Implementation | Speed | Accuracy | GPU Support | Notes |
|---------------|-------|----------|-------------|-------|
| Original Whisper | Standard | High | Yes | Base implementation |
| Faster-Whisper | 4x-9x faster | Similar to original | Yes | Uses CTranslate2 |
| HF Whisper | Up to 9x faster | Similar to original | Yes | Uses Transformers |
| MLX Whisper | Faster on Apple Silicon | Similar to original | Apple Silicon | Optimized for Mac |

Sources: [README.md:375-505](), [README.md:514-562]()

## Summary

Stable-ts enhances Whisper by focusing on timestamp reliability through silence detection, timestamp refinement, and flexible model integration. Its core data structure, `WhisperResult`, provides a consistent way to work with transcription results across different model implementations and output formats.

For detailed information about specific components, refer to the [Architecture and Core Components](#2) page.

Sources: [README.md:1-24](), [stable_whisper/__init__.py:1-9]()

---

