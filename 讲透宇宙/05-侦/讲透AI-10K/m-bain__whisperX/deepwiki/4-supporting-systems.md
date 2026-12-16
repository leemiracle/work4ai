<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 4 Supporting Systems · fetched 2026-11-19 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/assets/mel_filters.npz](whisperx/assets/mel_filters.npz)
- [whisperx/audio.py](whisperx/audio.py)
- [whisperx/utils.py](whisperx/utils.py)
- [whisperx/vads/vad.py](whisperx/vads/vad.py)

</details>



This document provides an overview of the supporting infrastructure that enables WhisperX's core processing pipeline. These systems handle cross-cutting concerns including audio preprocessing, language configuration, output formatting, voice activity detection, and shared data structures.

For detailed information about the three main processing stages (ASR, alignment, diarization), see [Core Components](#3). For specific implementation details of individual supporting systems, see the following child pages:
- [Voice Activity Detection](#4.1)
- [Audio Processing](#4.2)
- [Output Formatting](#4.3)
- [Data Schemas and Types](#4.4)

## System Architecture

The supporting systems form the foundational layer upon which the core processing pipeline operates. These components provide essential services that are used across multiple stages of the transcription workflow.

```mermaid
graph TB
    subgraph CorePipeline["Core Processing Pipeline"]
        ASR["ASR Module<br/>asr.py"]
        Align["Alignment Module<br/>alignment.py"]
        Diarize["Diarization Module<br/>diarize.py"]
    end
    
    subgraph SupportingSystems["Supporting Systems Layer"]
        Audio["Audio Processing<br/>whisperx/audio.py"]
        VADBase["VAD Base Infrastructure<br/>whisperx/vads/vad.py"]
        Utils["Output & Utilities<br/>whisperx/utils.py"]
        Schema["Data Schemas<br/>whisperx/schema.py"]
        SubProc["Subtitle Processing<br/>whisperx/SubtitlesProcessor.py"]
    end
    
    subgraph AudioSubsystem["Audio Processing Subsystem"]
        LoadAudio["load_audio()"]
        MelSpec["log_mel_spectrogram()"]
        AudioConst["Audio Constants<br/>SAMPLE_RATE, N_FFT, HOP_LENGTH"]
    end
    
    subgraph UtilsSubsystem["Utilities Subsystem"]
        LanguageConst["LANGUAGES, TO_LANGUAGE_CODE"]
        Timestamp["format_timestamp()"]
        Writers["ResultWriter Classes<br/>WriteSRT, WriteVTT, WriteJSON"]
    end
    
    subgraph VADSubsystem["VAD Infrastructure"]
        VADClass["Vad Base Class"]
        MergeChunks["merge_chunks()"]
    end
    
    ASR --> Audio
    Align --> Audio
    Diarize --> Audio
    
    ASR --> VADBase
    ASR --> LanguageConst
    Align --> LanguageConst
    
    Audio --> AudioConst
    Audio --> LoadAudio
    Audio --> MelSpec
    
    Utils --> LanguageConst
    Utils --> Timestamp
    Utils --> Writers
    
    VADBase --> VADClass
    VADBase --> MergeChunks
    
    ASR --> Writers
    Align --> Writers
    Diarize --> Writers
    
    Writers --> SubProc
    
    ASR --> Schema
    Align --> Schema
    Diarize --> Schema
```

**Sources:** [whisperx/utils.py:1-466](), [whisperx/audio.py:1-159](), [whisperx/vads/vad.py:1-54]()

## Language Support Framework

WhisperX supports 99 languages through a comprehensive language mapping system defined in `whisperx/utils.py`. This framework provides bidirectional language code translation and language-specific processing configuration.

### Language Code Mappings

| Constant | Purpose | Size | Example Entries |
|----------|---------|------|-----------------|
| `LANGUAGES` | ISO 639-1 code to full name mapping | 99 languages | `"en": "english"`, `"zh": "chinese"` [whisperx/utils.py:8-109]() |
| `TO_LANGUAGE_CODE` | Reverse lookup with aliases | 108 entries | `"burmese": "my"`, `"castilian": "es"` [whisperx/utils.py:112-125]() |
| `LANGUAGES_WITHOUT_SPACES` | Languages requiring special tokenization | 2 languages | `["ja", "zh"]` [whisperx/utils.py:127]() |
| `PUNKT_LANGUAGES` | NLTK tokenizer model mappings | 19 languages | `"en": "english"`, `"ml": "malayalam"` [whisperx/utils.py:130-150]() |

The language framework is used throughout the pipeline:
- **ASR Stage**: Language detection and transcription metadata.
- **Alignment Stage**: Loading language-specific phoneme models.
- **Output Stage**: Controlling text concatenation and subtitle splitting logic (e.g., conjunction-aware breaking in `SubtitlesProcessor`).

**Sources:** [whisperx/utils.py:8-150]()

## Audio Processing Constants

The audio processing subsystem defines hard-coded hyperparameters that ensure consistency across all processing stages. These constants are defined in `whisperx/audio.py`.

```mermaid
graph LR
    subgraph AudioConstants["Audio Constants Definition"]
        SR["SAMPLE_RATE = 16000"]
        NFFT["N_FFT = 400"]
        HOP["HOP_LENGTH = 160"]
        CHUNK["CHUNK_LENGTH = 30"]
    end
    
    subgraph DerivedConstants["Derived Constants"]
        NSamples["N_SAMPLES = 480000<br/>(30s * 16kHz)"]
        NFrames["N_FRAMES = 3000<br/>(N_SAMPLES / HOP_LENGTH)"]
        FPS["FRAMES_PER_SECOND = 100<br/>(16000 / 160)"]
        TPS["TOKENS_PER_SECOND = 50<br/>(16000 / 320)"]
    end
    
    SR --> NSamples
    CHUNK --> NSamples
    NSamples --> NFrames
    HOP --> NFrames
    SR --> FPS
    HOP --> FPS
    SR --> TPS
    
    subgraph UsagePoints["Usage in Pipeline"]
        LoadFunc["load_audio(sr=SAMPLE_RATE)"]
        MelFunc["log_mel_spectrogram()"]
        PadFunc["pad_or_trim(length=N_SAMPLES)"]
    end
    
    SR --> LoadFunc
    NFFT --> MelFunc
    HOP --> MelFunc
    NSamples --> PadFunc
```

**Constant Definitions:**
- `SAMPLE_RATE = 16000`: All audio is resampled to 16kHz mono [whisperx/audio.py:13]().
- `N_FFT = 400`: FFT window size for STFT [whisperx/audio.py:14]().
- `HOP_LENGTH = 160`: Stride between consecutive frames (10ms intervals) [whisperx/audio.py:15]().
- `CHUNK_LENGTH = 30`: Maximum audio chunk duration in seconds [whisperx/audio.py:16]().
- `N_SAMPLES = 480000`: Total samples in a 30-second chunk [whisperx/audio.py:17]().
- `N_FRAMES = 3000`: Number of mel-spectrogram frames per chunk [whisperx/audio.py:18]().
- `FRAMES_PER_SECOND = 100`: Time resolution (10ms per frame) [whisperx/audio.py:21]().

**Sources:** [whisperx/audio.py:12-22]()

## Core Audio Processing Functions

The audio subsystem provides functions for loading and preprocessing audio data:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `load_audio()` | Load and resample audio | Uses FFmpeg via `subprocess` [whisperx/audio.py:25-65]() |
| `pad_or_trim()` | Normalize input length | Pads/trims to `N_SAMPLES` [whisperx/audio.py:68-91]() |
| `log_mel_spectrogram()` | Feature extraction | STFT + Mel Filter Bank [whisperx/audio.py:112-159]() |
| `mel_filters()` | Load filter weights | Loads from `assets/mel_filters.npz` [whisperx/audio.py:95-109]() |

For details, see [Audio Processing](#4.2).

**Sources:** [whisperx/audio.py:25-159]()

## Output Formatting and Subtitles

WhisperX supports multiple output formats through a hierarchy of `ResultWriter` classes.

### Result Writer Hierarchy
- `ResultWriter`: Base class for all writers [whisperx/utils.py:215-233]().
- `SubtitlesWriter`: Abstract base for timed subtitle formats like SRT and VTT [whisperx/utils.py:248-353]().
- Concrete Implementations: `WriteTXT`, `WriteSRT`, `WriteVTT`, `WriteTSV`, `WriteJSON`, `WriteAudacity`.

### SubtitlesProcessor
For advanced subtitle splitting, the `SubtitlesProcessor` class handles:
- **Conjunction-Aware Splitting**: Breaking lines before conjunctions or after commas.
- **Timestamp Estimation**: Interpolating timestamps for words that failed alignment.
- **Language-Specific Constraints**: Adjusting line lengths for complex scripts like Thai or Arabic.

For details, see [Output Formatting](#4.3).

**Sources:** [whisperx/utils.py:215-432]()

## Voice Activity Detection (VAD)

The VAD subsystem identifies speech segments to optimize ASR processing.

- `Vad`: Base class defining the interface [whisperx/vads/vad.py:7-16]().
- `merge_chunks()`: Shared logic to combine small VAD segments into larger chunks (up to `chunk_size`) for batched inference [whisperx/vads/vad.py:19-53]().

For details, see [Voice Activity Detection](#4.1).

**Sources:** [whisperx/vads/vad.py:7-54]()

## Data Schemas

Shared `TypedDict` definitions in `whisperx/schema.py` ensure type safety across the pipeline. Key schemas include:
- `SingleWordSegment`: Individual word with start/end/score.
- `SingleAlignedSegment`: A segment containing text and its aligned word/character lists.
- `TranscriptionResult`: The top-level object returned by the transcription process.

For details, see [Data Schemas and Types](#4.4).

**Sources:** [whisperx/schema.py:1-78]()

---

