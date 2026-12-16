<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [whisperx/transcribe.py](whisperx/transcribe.py)

</details>



This document provides an overview of WhisperX's three main processing stages and how they work together as a sequential pipeline. The core functionality is divided into: (1) Automatic Speech Recognition (ASR) with voice activity detection, (2) Forced Alignment for word-level timestamps, and (3) Speaker Diarization for speaker identification. Each stage is conditionally executed and managed by a central orchestrator that handles model lifecycle and memory optimization.

For detailed information about each stage, see:
- Pipeline orchestration and memory management: [Transcription Pipeline](#3.1)
- ASR implementation details: [Automatic Speech Recognition](#3.2)
- Alignment algorithm and models: [Forced Alignment System](#3.3)
- Speaker detection and assignment: [Speaker Diarization](#3.4)

For supporting components like VAD, audio processing, and output formatting, see [Supporting Systems](#4).

## Processing Stage Architecture

WhisperX implements a three-stage sequential pipeline where each stage enriches the transcription with additional information. The stages are:

1. **Transcription Stage**: Converts audio to text with segment-level timestamps using `faster-whisper`.
2. **Alignment Stage** (optional): Refines timestamps to word-level precision using `wav2vec2` models.
3. **Diarization Stage** (optional): Identifies and assigns speakers to words using `pyannote-audio`.

Each stage operates independently and can be enabled or disabled via configuration flags (`no_align`, `diarize`). The orchestrator in `whisperx/transcribe.py` [whisperx/transcribe.py:20-237]() manages the entire workflow, including model loading, processing, and cleanup between stages.

```mermaid
graph TB
    subgraph "Stage1[Stage 1: Transcription]"
        LoadASR["load_model()"]
        VAD["Voice Activity Detection"]
        Transcribe["FasterWhisperPipeline.transcribe()"]
        UnloadASR["Model Cleanup + gc.collect()"]
    end
    
    subgraph "Stage2[Stage 2: Alignment]"
        LoadAlign["load_align_model()"]
        AlignProcess["align()"]
        UnloadAlign["Model Cleanup + gc.collect()"]
    end
    
    subgraph "Stage3[Stage 3: Diarization]"
        LoadDiarize["DiarizationPipeline()"]
        DiarizeProcess["DiarizationPipeline.__call__()"]
        AssignSpeakers["assign_word_speakers()"]
    end
    
    AudioInput["Audio File"] --> LoadASR
    LoadASR --> VAD
    VAD --> Transcribe
    Transcribe --> TranscriptionResult["TranscriptionResult<br/>{segments, language}"]
    TranscriptionResult --> UnloadASR
    
    UnloadASR --> Decision1{"no_align?"}
    Decision1 -->|False| LoadAlign
    Decision1 -->|True| Decision2
    
    LoadAlign --> AlignProcess
    AlignProcess --> AlignedResult["AlignedTranscriptionResult<br/>{segments, word_segments}"]
    AlignedResult --> UnloadAlign
    
    UnloadAlign --> Decision2{"diarize?"}
    Decision2 -->|True| LoadDiarize
    Decision2 -->|False| OutputWriter
    
    LoadDiarize --> DiarizeProcess
    DiarizeProcess --> AssignSpeakers
    AssignSpeakers --> DiarizedResult["Result with speaker labels"]
    DiarizedResult --> OutputWriter["get_writer()"]
    
    OutputWriter --> FinalOutput["ResultWriter.write_result()"]
```

**Sources:** [whisperx/transcribe.py:124-237](), [whisperx/asr.py:106-152](), [whisperx/alignment.py:117-128](), [whisperx/diarize.py:91-113]()

## Pipeline Orchestrator

The `transcribe_task()` function in `whisperx/transcribe.py` [whisperx/transcribe.py:20-237]() serves as the central orchestrator. It coordinates the three stages, manages model lifecycle, and handles memory cleanup between stages. The orchestrator:

- Loads models only when needed for each stage.
- Explicitly unloads models after each stage using `del` and garbage collection.
- Calls `torch.cuda.empty_cache()` to free GPU memory between stages.
- Supports batch processing of multiple audio files.
- Handles language detection and dynamic model switching for alignment.

The orchestrator follows this pattern for each stage:

| Stage | Load Function | Process Function | Result Type | Cleanup |
|-------|--------------|------------------|-------------|---------|
| ASR | `load_model()` | `model.transcribe()` | `TranscriptionResult` | [whisperx/transcribe.py:160-163]() |
| Alignment | `load_align_model()` | `align()` | `AlignedTranscriptionResult` | [whisperx/transcribe.py:203-206]() |
| Diarization | `DiarizationPipeline()` | `diarize_model()` + `assign_word_speakers()` | Speaker-annotated result | Implicit |

**Sources:** [whisperx/transcribe.py:20-237](), [whisperx/asr.py:240-278]()

## Data Flow and Type Evolution

Data structures evolve through the pipeline stages, with each stage adding more detailed information. The type system uses `TypedDict` schemas defined in `whisperx/schema.py` [whisperx/schema.py:1-70]() to ensure type safety.

```mermaid
graph LR
    subgraph "Input"
        Audio["Audio Array<br/>np.ndarray"]
    end
    
    subgraph "Stage1Result[Stage 1 Output]"
        TR["TranscriptionResult"]
        Segments1["segments: List[SingleSegment]"]
        Lang["language: str"]
    end
    
    subgraph "Stage2Result[Stage 2 Output]"
        ATR["AlignedTranscriptionResult"]
        Segments2["segments: List[SingleAlignedSegment]"]
        WordSegs["word_segments: List[SingleWordSegment]"]
    end
    
    subgraph "Stage3Result[Stage 3 Output]"
        DSR["Diarized Result"]
        SegWithSpeaker["segments with speaker field"]
        WordsWithSpeaker["words with speaker field"]
        Embeddings["speaker_embeddings (optional)"]
    end
    
    Audio --> TR
    TR --> Segments1
    TR --> Lang
    
    Segments1 --> ATR
    Lang --> ATR
    ATR --> Segments2
    ATR --> WordSegs
    
    Segments2 --> DSR
    WordSegs --> DSR
    DSR --> SegWithSpeaker
    DSR --> WordsWithSpeaker
    DSR --> Embeddings
```

### Type Definitions

The core data structures defined in `whisperx/schema.py` are:

- **`SingleSegment`** [whisperx/schema.py:23-31](): A segment containing `start`, `end`, and `text`.
- **`TranscriptionResult`** [whisperx/schema.py:56-62](): Output from ASR stage containing segments and language code.
- **`SingleWordSegment`** [whisperx/schema.py:4-12](): A single word with `start`, `end`, `word`, and alignment `score`.
- **`SingleAlignedSegment`** [whisperx/schema.py:44-54](): Extends `SingleSegment` with a `words` list (of `SingleWordSegment`) and optional `chars`.
- **`AlignedTranscriptionResult`** [whisperx/schema.py:64-70](): Output from alignment stage containing aligned segments and a flattened `word_segments` list.

After diarization, segments and words gain an additional `speaker` field dynamically added by `assign_word_speakers()` in `whisperx/diarize.py` [whisperx/diarize.py:185-236]().

**Sources:** [whisperx/schema.py:1-70](), [whisperx/transcribe.py:189-198](), [whisperx/diarize.py:185-236]()

## Memory Management Strategy

WhisperX implements aggressive memory management to handle large models sequentially on GPU-constrained systems. The orchestrator implements explicit cleanup between stages:

```python
# After ASR stage
del model
gc.collect()
torch.cuda.empty_cache()

# After Alignment stage
del align_model
gc.collect()
torch.cuda.empty_cache()
```

This three-step cleanup process removes Python references, forces garbage collection, and releases cached GPU memory back to CUDA. This allows the complete pipeline to run on GPUs with limited VRAM (e.g., 4GB-8GB) by ensuring only one heavy model is resident at a time.

**Sources:** [whisperx/transcribe.py:160-163](), [whisperx/transcribe.py:203-206]()

## Conditional Processing Logic

The orchestrator uses boolean flags to control which stages execute:

| Flag | Logic | Effect | Default |
|------|-------|--------|---------|
| `no_align` | [whisperx/transcribe.py:45]() | Skip alignment stage | False |
| `diarize` | [whisperx/transcribe.py:60]() | Enable diarization stage | False |
| `task == "translate"` | [whisperx/transcribe.py:47-49]() | Forces `no_align=True` | N/A |

**Translation Constraint:** When `task="translate"`, alignment is automatically disabled [whisperx/transcribe.py:47-49]() because translated text cannot be aligned back to the original audio's phonemes via the CTC-based alignment system.

**Language-Aware Alignment:** The alignment stage detects language changes between audio files and dynamically loads the appropriate language-specific model [whisperx/transcribe.py:180-187]():

```python
if result.get("language", "en") != align_metadata["language"]:
    # load new language
    align_model, align_metadata = load_align_model(
        result["language"], device, model_dir=model_dir, model_cache_only=model_cache_only
    )
```

**Sources:** [whisperx/transcribe.py:45-49](), [whisperx/transcribe.py:180-188]()

## Integration Points

The orchestrator integrates with core modules through defined function calls:

- **ASR**: `load_model` from `whisperx.asr` [whisperx/transcribe.py:10]().
- **Alignment**: `load_align_model` and `align` from `whisperx.alignment` [whisperx/transcribe.py:9]().
- **Diarization**: `DiarizationPipeline` and `assign_word_speakers` from `whisperx.diarize` [whisperx/transcribe.py:12]().
- **Audio**: `load_audio` from `whisperx.audio` [whisperx/transcribe.py:11]().
- **Output**: `get_writer` from `whisperx.utils` [whisperx/transcribe.py:14]().

**Sources:** [whisperx/transcribe.py:9-15]()

## Processing Loop Structure

For batch processing, the orchestrator uses a consistent loop pattern:

1. **ASR Loop** [whisperx/transcribe.py:147-158](): Process all audio files through transcription.
2. **Alignment Loop** [whisperx/transcribe.py:166-201](): Process all results through alignment, reloading models if the language changes.
3. **Diarization Loop** [whisperx/transcribe.py:208-233](): Process all results through diarization and speaker assignment.

This structure allows efficient batch processing with model reuse while maintaining memory boundaries between stages.

**Sources:** [whisperx/transcribe.py:147-237]()

---

