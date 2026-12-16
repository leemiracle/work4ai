<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_word_timestamp_interpolation.py](tests/test_word_timestamp_interpolation.py)
- [whisperx/alignment.py](whisperx/alignment.py)
- [whisperx/asr.py](whisperx/asr.py)
- [whisperx/diarize.py](whisperx/diarize.py)
- [whisperx/schema.py](whisperx/schema.py)
- [whisperx/utils.py](whisperx/utils.py)

</details>



This glossary defines technical terms, domain concepts, and implementation-specific jargon used within the WhisperX codebase. It serves as a reference for engineers to understand the mapping between high-level ASR concepts and the specific classes or functions that implement them.

## ASR & Audio Processing Terms

### Batched Inference
WhisperX implements a custom `WhisperModel` that extends `faster_whisper.WhisperModel` to support batched inference. Unlike standard Whisper, which processes sequential 30-second windows, WhisperX groups multiple audio segments into a single tensor to maximize GPU utilization.
*   **Implementation:** `WhisperModel.generate_segment_batched` [whisperx/asr.py:37-93]() uses `ctranslate2` to generate tokens for an entire batch of encoder outputs simultaneously.
*   **Optimization:** The `FasterWhisperPipeline` handles the collation of these features via a `torch.utils.data.DataLoader` [whisperx/asr.py:192-202]().

### Log-Mel Spectrogram
The primary input feature for Whisper models. Audio is transformed from a 1D waveform into a 2D time-frequency representation.
*   **Function:** `log_mel_spectrogram` [whisperx/asr.py:162-166]() (imported from `whisperx.audio`).
*   **Parameters:** Uses `N_SAMPLES` (480,000 for 30s at 16kHz) and `n_mels` (typically 80 or 128 depending on the model version) [whisperx/asr.py:161-166]().

### VAD (Voice Activity Detection)
The process of identifying segments of audio that contain human speech, filtering out silence or non-speech noise. WhisperX uses VAD to chunk audio before transcription to reduce "hallucinations" (Whisper generating text for silent parts).
*   **Base Class:** `Vad` [whisperx/vads/vad.py:7-12]().
*   **Implementations:** `Silero` and `Pyannote` [whisperx/asr.py:16]().
*   **Merging Logic:** `Vad.merge_chunks` [whisperx/vads/vad.py:20-53]() aggregates small VAD segments into larger chunks (up to `chunk_size`) to optimize ASR batching.

## WhisperX Specific Concepts

### Forced Alignment
The process of taking a known text transcription and finding the exact time boundaries for every word and character by aligning the text to the audio signal using a phoneme-level model (usually Wav2Vec2).
*   **Function:** `align` [whisperx/alignment.py:117-128]().
*   **Model Loading:** `load_align_model` [whisperx/alignment.py:80-114]() selects an appropriate model from `DEFAULT_ALIGN_MODELS_TORCH` or `DEFAULT_ALIGN_MODELS_HF` based on the detected language.

### Speaker Diarization
The process of "who spoke when." It involves partitioning the audio into segments and assigning a speaker label (e.g., `SPEAKER_00`) to each.
*   **Pipeline:** `DiarizationPipeline` [whisperx/diarize.py:91-103]() wraps `pyannote.audio.Pipeline`.
*   **Assignment:** `assign_word_speakers` [whisperx/diarize.py:185-195]() maps speaker labels to individual words using an `IntervalTree`.

### Interval Tree
A specialized data structure used in WhisperX to perform fast overlap queries between diarization segments and transcribed words.
*   **Class:** `IntervalTree` [whisperx/diarize.py:14-20]().
*   **Logic:** Uses binary search via `np.searchsorted` [whisperx/diarize.py:57-63]() to find which speaker segment overlaps with a specific word's start and end time.

## Data Schema Definitions

WhisperX uses `TypedDict` for structured data passing between pipeline stages.

| Type | Description | File Pointer |
| :--- | :--- | :--- |
| `SingleSegment` | Basic ASR output containing text, start, and end times. | [whisperx/schema.py:30-39]() |
| `SingleWordSegment` | A single word with its specific alignment score and timing. | [whisperx/schema.py:11-18]() |
| `SingleAlignedSegment` | A segment containing both the full text and a list of `SingleWordSegment` objects. | [whisperx/schema.py:52-63]() |
| `SegmentData` | Internal data structure for cleaning characters before alignment. | [whisperx/schema.py:41-49]() |

## System Architecture Diagrams

### Transcription Data Flow
This diagram tracks the transformation of data from raw audio to an aligned, diarized transcription.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Audio["Raw Audio File"]
        Transcript["Human-Readable Text"]
        Speakers["Speaker Identities"]
    end

    subgraph "Code Entity Space"
        Load["load_audio()"]
        VAD["Vad.merge_chunks()"]
        ASR["WhisperModel.generate_segment_batched()"]
        Align["alignment.align()"]
        Diarize["DiarizationPipeline()"]
        Assign["assign_word_speakers()"]
        Result["AlignedTranscriptionResult"]
    end

    Audio --> Load
    Load --> VAD
    VAD --> ASR
    ASR --> Align
    Diarize --> Assign
    Align --> Assign
    Assign --> Result
    Result --> Transcript
    Result --> Speakers
```
**Sources:** [whisperx/asr.py:37-93](), [whisperx/alignment.py:117-128](), [whisperx/diarize.py:185-195](), [whisperx/vads/vad.py:20-53]()

### Alignment Logic Flow
This diagram details the `align` function's internal processing of text segments into character-level timestamps.

```mermaid
graph TD
    subgraph "Input Entities"
        TS["transcript: Iterable[SingleSegment]"]
        AM["model: Wav2Vec2ForCTC"]
        AD["align_model_metadata['dictionary']"]
    end

    subgraph "Processing Steps"
        Clean["Preprocess: SegmentData"]
        Split["nltk: sentence_splitter"]
        CTC["CTC Segmentation / Trellis Construction"]
        Backtrack["Backtracking for Timestamps"]
    end

    TS --> Clean
    AD --> Clean
    Clean --> Split
    Split --> CTC
    AM --> CTC
    CTC --> Backtrack
    Backtrack --> Final["SingleAlignedSegment"]
```
**Sources:** [whisperx/alignment.py:117-163](), [whisperx/alignment.py:142-157](), [whisperx/schema.py:41-49]()

## Abbreviations

*   **ASR**: Automatic Speech Recognition.
*   **CTC**: Connectionist Temporal Classification. The algorithm used by Wav2Vec2 for alignment.
*   **HF**: Hugging Face. Refers to models or processors loaded via the `transformers` library [whisperx/alignment.py:101-107]().
*   **VAD**: Voice Activity Detection.
*   **WER**: Word Error Rate. A metric for ASR accuracy mentioned in the project goals [README.md:42]().
*   **EOT**: End Of Token. Used in the tokenizer to identify the end of a sequence [whisperx/asr.py:24]().

## Core Concepts

### compute_type
This refers to the data type used for computations within the `faster-whisper` model. It directly impacts performance and memory usage.
*   **Options:** Common values include `float16` (half-precision floating point, faster on GPUs), `int8` (8-bit integer, fastest and lowest memory on supported hardware), and `float32` (full-precision floating point, default for CPUs).
*   **Usage:** Configured when loading the `WhisperModel` [whisperx/asr.py:31-32]().

### Emissions
In the context of CTC-based alignment, "emissions" refer to the output probabilities (logits) from the acoustic model (e.g., Wav2Vec2) for each possible character or phoneme at each time step.
*   **Shape:** Typically `(batch_size, num_frames, vocab_size)`.
*   **Role in Alignment:** The `align` function uses these emissions to find the most likely path through the transcription, assigning timestamps to words and characters [whisperx/alignment.py:300-301]().
*   **Testing:** Synthetic emissions are created in tests to validate alignment logic [tests/test_word_timestamp_interpolation.py:18-21]().

### Hotwords
Specific words or phrases that are given higher priority during transcription to improve their recognition accuracy. This is often used to bias the ASR model towards domain-specific vocabulary.
*   **Usage:** Passed as an option to the `WhisperModel.generate_segment_batched` method [whisperx/asr.py:57]().

### Punkt
Refers to the NLTK (Natural Language Toolkit) Punkt tokenizer, which is a sentence boundary detection algorithm. WhisperX uses it to split transcribed text into sentences for better alignment and readability.
*   **Language-specific:** `PUNKT_LANGUAGES` [whisperx/utils.py:130-150]() maps language codes to available Punkt models.
*   **Download:** If a language's Punkt model is not found, WhisperX attempts to download it [whisperx/alignment.py:151-157]().
*   **Usage:** `sentence_splitter` is loaded and used within the `align` function [whisperx/alignment.py:149-157]().

### Trellis
A data structure, often a graph or lattice, used in dynamic programming algorithms like CTC (Connectionist Temporal Classification) to represent all possible alignment paths between an input sequence (acoustic emissions) and an output sequence (text transcription).
*   **Construction:** In WhisperX's alignment, a trellis is built based on the acoustic model's emissions and the target text to find the optimal path [whisperx/alignment.py:300-301]().
*   **Backtracking:** Once the trellis is constructed, a backtracking algorithm is applied to find the most probable path, which yields the word and character timestamps [whisperx/alignment.py:303-304]().

### interpolate_nans
A utility function used to fill in missing (NaN) values in a sequence, typically for timestamps. This is crucial when some characters or words cannot be directly aligned by the CTC model, ensuring that all words receive a timestamp.
*   **Function:** `interpolate_nans` [whisperx/utils.py:400-410]()
*   **Usage:** Applied to character and word timestamps within the `align` function to handle unalignable segments [whisperx/alignment.py:369-370]().
*   **Testing:** Tested to ensure robust timestamp generation even with unknown characters [tests/test_word_timestamp_interpolation.py:9]().

**Sources:** [whisperx/alignment.py:1-546](), [whisperx/asr.py:1-442](), [whisperx/diarize.py:1-270](), [whisperx/schema.py:1-78](), [whisperx/utils.py:1-476](), [tests/test_word_timestamp_interpolation.py:1-231]()