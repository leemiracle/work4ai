<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 5 Video Processing and Transcription · fetched 2026-11-17 -->

# Video Processing and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [core/asr_backend/audio_preprocess.py](core/asr_backend/audio_preprocess.py)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This document details the video processing and transcription subsystem of VideoLingo, which is responsible for converting input videos into timestamped transcriptions that serve as the foundation for all subsequent translation and dubbing operations. The subsystem handles audio extraction, vocal separation, speech recognition, and initial sentence segmentation.

For information about subsequent translation processes, see [Translation System](#6). For subtitle generation and formatting, see [Subtitle Generation and Formatting](#7).

## Overview of Video Processing and Transcription

VideoLingo's video processing and transcription pipeline converts videos into timestamped text with high accuracy. The system uses WhisperX (or alternative speech recognition engines) to generate word-level timestamps, which are critical for proper subtitle alignment and dubbed audio synchronization.

```mermaid
flowchart TD
    subgraph "Video Processing Pipeline [_2_asr.py]"
        A["Input Video"] --> B["convert_video_to_audio"]
        B --> C{"demucs_audio enabled?"}
        C -- "Yes" --> D["demucs_audio"]
        C -- "No" --> E["Raw Audio"]
        D --> F["normalize_audio_volume"]
        E --> G["split_audio"]
        F --> G
        G --> H["Speech Recognition (ts)"]
        H --> I["process_transcription"]
        I --> J["save_results"]
    end

    subgraph "Runtime Engines"
        WhisperLocal["whisperX_local.py"]
        Whisper302["whisperX_302.py"]
        ElevenLabs["elevenlabs_asr.py"]
    end

    H --> WhisperLocal
    H --> Whisper302
    H --> ElevenLabs

    J --> TranscriptionResult["cleaned_chunks.xlsx"]
```

Sources:
- [core/_2_asr.py:7-48]()
- [core/asr_backend/audio_preprocess.py:30-158]()

## Audio Extraction and Preprocessing

Before transcription can begin, VideoLingo extracts high-quality audio from the input video and prepares it for the ASR engine.

### Video to Audio Conversion

VideoLingo uses FFmpeg to convert the input video to a mono audio file. It attempts to use `libmp3lame` for MP3 encoding but includes a fallback to PCM WAV encoding if the encoder is missing (common in some conda-forge builds).

| Parameter | Value | Description |
|-----------|-------|-------------|
| Codec     | `libmp3lame` / `pcm_s16le` | MP3 or WAV (PCM) fallback [core/asr_backend/audio_preprocess.py:34-51]() |
| Bitrate   | 32k | Optimized for speech recognition efficiency [core/asr_backend/audio_preprocess.py:37]() |
| Sample Rate | 16000 Hz | Standard rate for Whisper models [core/asr_backend/audio_preprocess.py:38]() |
| Channels  | 1 (mono) | Reduced noise for ASR [core/asr_backend/audio_preprocess.py:38]() |
| Output File | `_RAW_AUDIO_FILE` | Path defined in `models.py` [core/asr_backend/audio_preprocess.py:39]() |

The conversion is handled by `convert_video_to_audio` in [core/asr_backend/audio_preprocess.py:30-53]().

### Vocal Separation with Demucs

For content with background music or noise, VideoLingo can apply the Demucs neural network to separate vocals from background sounds. This is triggered if the `demucs` key is present in the configuration [core/_2_asr.py:14-16]().

The process includes:
1. **Separation**: Extracting the vocal stem using `demucs_audio`.
2. **Normalization**: Adjusting the volume of the extracted vocal track to a target dB (default -20.0) using `normalize_audio_volume` [core/asr_backend/audio_preprocess.py:22-28]().

### Audio Segmentation

To stay within API limits and improve processing efficiency, the `split_audio` function divides audio at natural silence points. It uses `pydub.silence.detect_silence` to find gaps of at least 0.5 seconds within a window around the target length (default 30 minutes) [core/asr_backend/audio_preprocess.py:92-128]().

Sources:
- [core/_2_asr.py:14-21]()
- [core/asr_backend/audio_preprocess.py:22-128]()

## Transcription Process

VideoLingo abstracts the transcription layer, allowing users to choose between local execution and various cloud APIs.

### Available Transcription Methods

| Method | Description | Implementation File |
|--------|-------------|---------------------|
| **Local WhisperX** | High-speed local inference with alignment | `core/asr_backend/whisperX_local.py` |
| **302.ai Cloud** | Cloud-based WhisperX API | `core/asr_backend/whisperX_302.py` |
| **ElevenLabs** | ElevenLabs Scribe ASR engine | `core/asr_backend/elevenlabs_asr.py` |

The `transcribe` function in `_2_asr.py` dynamically imports the selected backend based on the `whisper.runtime` configuration [core/_2_asr.py:25-34](). For local execution, `whisperX_local.py` handles model loading from HuggingFace mirrors and GPU batch size optimization [core/asr_backend/whisperX_local.py:55-89]().

### Transcription Data Processing

Raw results from any backend are normalized by `process_transcription`. This function ensures:
- **Word-level Timestamps**: Every word is assigned a start and end time.
- **Timestamp Interpolation**: If a word lacks a timestamp, it inherits timing from the previous or next available word [core/asr_backend/audio_preprocess.py:159-165]().
- **Speaker ID**: Diarization data is preserved if available [core/asr_backend/audio_preprocess.py:134]().

For more details on specific implementations, see **[WhisperX Transcription](#5.1)**.

Sources:
- [core/_2_asr.py:23-47]()
- [core/asr_backend/audio_preprocess.py:130-165]()
- [core/asr_backend/whisperX_local.py:79-134]()

## Sentence Segmentation

After word-level transcription, VideoLingo performs a multi-stage NLP-based segmentation to group words into grammatically correct sentences. This is handled by the `split_by_spacy` pipeline.

```mermaid
graph TD
    subgraph "NLP Segmentation Logic"
        Start["cleaned_chunks.xlsx"] --> Mark["split_by_mark"]
        Mark --> Comma["split_by_comma"]
        Comma --> Connector["split_by_connector"]
        Connector --> Root["split_long_by_root"]
        Root --> End["_3_1_SPLIT_BY_NLP"]
    end
```

The segmentation process utilizes:
1. **Punctuation**: Splitting at standard marks like `.`, `?`, `!`.
2. **Grammar**: Splitting at commas and connectors only if the resulting phrases contain valid subject-verb pairs.
3. **Recursive Splitting**: Long sentences are further broken down at the "Root" verb to ensure manageable subtitle lengths.

For details on the NLP logic and LLM-based meaning splitting, see **[Sentence Segmentation](#5.2)**.

Sources:
- [core/asr_backend/audio_preprocess.py:92-128]()
- [installer.py:37-38]()

## Integration with the Overall Pipeline

The Video Processing and Transcription subsystem is the second major step in the VideoLingo pipeline, following the optional download stage.

```mermaid
flowchart LR
    YTDLP["_1_ytdlp.py"] --> ASR["_2_asr.py"]
    ASR --> NLP["_3_1_split_nlp.py"]
    NLP --> Meaning["_3_2_split_meaning.py"]
    Meaning --> Trans["Translation Pipeline"]
```

The output of this stage is a structured Excel file (`_2_CLEANED_CHUNKS`) containing word-level data, which is then refined into sentences for the LLM translation engine.

Sources:
- [core/_2_asr.py:7-11]()
- [OneKeyStart.bat:61-86]()

---

