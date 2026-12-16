<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 5 Usage Examples · fetched 2026-11-25 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [python/example/test_empty.py](python/example/test_empty.py)
- [python/example/test_ffmpeg.py](python/example/test_ffmpeg.py)
- [python/example/test_microphone.py](python/example/test_microphone.py)
- [python/example/test_simple.py](python/example/test_simple.py)
- [python/example/test_speaker.py](python/example/test_speaker.py)
- [python/example/test_srt.py](python/example/test_srt.py)
- [python/example/test_text.py](python/example/test_text.py)
- [python/example/test_words.py](python/example/test_words.py)

</details>



This page provides practical examples showcasing how to use the Vosk API for various speech recognition tasks across different programming languages. It demonstrates common usage patterns and implementation techniques to help developers integrate Vosk into their applications.

For detailed API documentation, see [Language Bindings](#3). For advanced features and customization, see [Advanced Topics](#6).

## Basic Recognition

The most fundamental use case is processing an audio file to convert speech to text.

### Logic Flow: File Recognition
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio File (WAV)"]
        B["Transcription Text"]
    end

    subgraph "Code Entity Space"
        C["Model(lang)"]
        D["KaldiRecognizer(model, rate)"]
        E["AcceptWaveform(data)"]
        F["Result() / FinalResult()"]
    end

    A --> C
    C --> D
    D --> E
    E -- "returns true (end of sil)" --> F
    E -- "returns false (partial)" --> G["PartialResult()"]
    F --> B
    G --> B
```
Sources: [python/example/test_simple.py:1-35](), [nodejs/demo/test_simple.js:1-43]()

The basic speech recognition workflow follows these steps:

1.  **Load Model**: Load an acoustic model for the target language.
2.  **Initialize Recognizer**: Create a `KaldiRecognizer` with the model and audio sample rate.
3.  **Process Chunks**: Process audio in manageable chunks (typically 4000-8000 samples).
4.  **Retrieve Results**: Retrieve recognition results in JSON format.

For details, see [Basic Recognition](#5.1).

### Python Implementation
In Python, the implementation first loads a model and initializes a recognizer:
[python/example/test_simple.py:16-24]()

Then it processes audio chunks and retrieves results:
[python/example/test_simple.py:26-35]()

### Node.js Implementation
The Node.js implementation follows a similar pattern using streams:
[nodejs/demo/test_simple.js:19-43]()

### Grammar-Based Recognition
For improved accuracy in specific domains, you can constrain recognition to a specific set of words or phrases by providing a JSON array to the `KaldiRecognizer` constructor [python/example/test_words.py:17-19](). The grammar can be dynamically updated during recognition using `SetGrammar` [python/example/test_words.py:27]().

## Microphone Input

Real-time speech recognition from microphone input is a common requirement for interactive applications.

### Logic Flow: Streaming Input
```mermaid
graph LR
    subgraph "Hardware Space"
        MIC["Microphone Device"]
    end

    subgraph "Code Entity Space"
        SD["sd.RawInputStream / mic package"]
        Q["queue.Queue / micInputStream"]
        REC["KaldiRecognizer.AcceptWaveform()"]
        RES["rec.PartialResult()"]
    end

    MIC --> SD
    SD -- "callback" --> Q
    Q -- "data chunk" --> REC
    REC -- "streaming" --> RES
```
Sources: [python/example/test_microphone.py:23-83](), [nodejs/demo/test_microphone.js:18-32]()

The microphone input workflow:
1.  Initialize audio capture using a platform-specific library like `sounddevice` (Python) or `mic` (Node.js).
2.  Stream audio data in small chunks.
3.  Process each chunk with `AcceptWaveform`.
4.  Display `PartialResult` during speech and `Result` when speech segments complete.

For details, see [Microphone Input](#5.2).

## Speaker Identification

Vosk can identify speakers by extracting x-vector embeddings and comparing them.

### Logic Flow: Speaker Identification
```mermaid
graph TD
    subgraph "Entity Space"
        SM["SpkModel(path)"]
        KR["KaldiRecognizer"]
        VEC["x-vector (JSON 'spk')"]
    end

    KR -- "SetSpkModel(SM)" --> KR
    KR -- "AcceptWaveform()" --> VEC
    VEC -- "cosine_dist()" --> Match["Speaker Match"]
```
Sources: [python/example/test_speaker.py:24-78](), [nodejs/demo/test_speaker.js:24-53]()

The speaker identification workflow:
1.  Load both a `Model` and a `SpkModel` [python/example/test_speaker.py:25-26]().
2.  Attach the speaker model using `SetSpkModel` [python/example/test_speaker.py:29]().
3.  Extract speaker embeddings (x-vectors) from the JSON result field `spk` [python/example/test_speaker.py:65-66]().
4.  Compare embeddings using cosine distance [python/example/test_speaker.py:53-56]().

For details, see [Speaker Identification](#5.3).

## Batch Processing

For processing multiple audio files efficiently, Vosk supports batching, particularly useful with GPU acceleration.

The batch processing workflow:
1.  Load a `BatchModel` once to be shared across tasks.
2.  Process multiple files in parallel using `BatchRecognizer`.
3.  Use asynchronous processing to handle multiple files concurrently.

For details, see [Batch Processing](#5.4).

## Subtitle Generation

Vosk can generate timestamped subtitles (SRT/WebVTT) from audio or video files by utilizing word-level timestamps.

### Python Subtitle Example
The Python example uses `rec.SrtResult(stream)` to generate SRT content directly from a subprocess stream:
[python/example/test_srt.py:12-21]()

### Node.js Subtitle Example
The Node.js implementation manually groups words from the `result` array into lines of a specific length (e.g., 7 words per line):
[nodejs/demo/test_srt.js:29-82]()

For details, see [Subtitle Generation](#5.5).

## Common Options and Parameters

| Option | Method | Description |
|--------|--------|-------------|
| Words with timestamps | `SetWords(True)` | Enable word-level timestamps in results [python/example/test_simple.py:23]() |
| Partial words | `SetPartialWords(True)` | Include words in partial results [python/example/test_simple.py:24]() |
| Speaker identification | `SetSpkModel(spk_model)` | Attach speaker model to recognizer [python/example/test_speaker.py:29]() |
| Alternative hypotheses | `setMaxAlternatives(10)` | Return multiple recognition hypotheses [nodejs/demo/test_simple.js:30]() |
| Logging level | `SetLogLevel(0)` | Control verbosity of debug output [python/example/test_simple.py:9]() |

Sources: [python/example/test_simple.py](), [python/example/test_speaker.py](), [nodejs/demo/test_simple.js]()

---

