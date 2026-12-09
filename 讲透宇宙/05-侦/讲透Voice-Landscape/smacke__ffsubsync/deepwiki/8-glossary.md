<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 8 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ffsubsync/aligners.py](ffsubsync/aligners.py)
- [ffsubsync/constants.py](ffsubsync/constants.py)
- [ffsubsync/speech_transformers.py](ffsubsync/speech_transformers.py)
- [tests/test_alignment.py](tests/test_alignment.py)
- [tests/test_remote_url.py](tests/test_remote_url.py)

</details>



This page defines key terms used within the `ffsubsync` codebase, providing explanations of their purpose, implementation details, and relevant code pointers.

## VAD (Voice Activity Detection)

VAD, or Voice Activity Detection, refers to the process of identifying segments of speech within an audio stream. In `ffsubsync`, VAD is crucial for extracting speech from video or audio files to create a "reference speech track" that subtitles can be aligned against. The codebase supports several VAD implementations, which can be selected via the `--vad` command-line option [ffsubsync/constants.py:46-57]().

### VAD Implementations

*   **`webrtc`**: Uses the WebRTC VAD library. This implementation is known for its robustness in various environments.
    *   Implementation: `_make_webrtcvad_detector` function [ffsubsync/speech_transformers.py:158-187]()
*   **`auditok`**: Utilizes the `auditok` library for VAD.
    *   Implementation: `_make_auditok_detector` function [ffsubsync/speech_transformers.py:104-155]()
*   **`silero`**: Employs a VAD model from the Silero project, which typically requires PyTorch.
    *   Implementation: `_make_silero_detector` function [ffsubsync/speech_transformers.py:189-197]()
*   **`subs_then_webrtc`**, **`subs_then_auditok`**, **`subs_then_silero`**: These modes prioritize speech extraction from existing subtitles. If no speech is detected from subtitles, they fall back to the specified VAD algorithm (WebRTC, Auditok, or Silero) on the audio.
*   **`fused`**, **`fused:weighted`**, **`fused:intersection`**, **`fused:union`**: These are experimental VAD modes that combine the outputs of multiple VAD algorithms to produce a more robust speech detection.

### VAD in the Pipeline

VAD is typically part of a larger "speech extraction pipeline" that processes audio or video input. The `SpeechTransformer` class [ffsubsync/speech_transformers.py:200-200]() is responsible for orchestrating this process.

```mermaid
graph TD
    A[Audio/Video Input] --> B{SpeechTransformer.fit_transform()};
    B --> C{Select VAD Algorithm};
    C -- "webrtc" --> D[webrtcvad.Vad];
    C -- "auditok" --> E[auditok.StreamTokenizer];
    C -- "silero" --> F[Silero VAD Model];
    D --> G[Speech Segments (Binary Array)];
    E --> G;
    F --> G;
    G --> H[Reference Speech Track];
```
**Diagram: VAD Process Flow**

Sources:
* [ffsubsync/constants.py:46-57]()
* [ffsubsync/speech_transformers.py:104-155]()
* [ffsubsync/speech_transformers.py:158-187]()
* [ffsubsync/speech_transformers.py:189-197]()
* [ffsubsync/speech_transformers.py:200-200]()

## PGS (Presentation Graphics Stream)

PGS refers to a subtitle format commonly found in Blu-ray discs. Unlike text-based subtitle formats (like SRT), PGS subtitles are image-based. `ffsubsync` can extract speech information directly from PGS streams embedded within video files, treating the presence of a subtitle image as an indication of speech. This is handled by the `PgsSpeechTransformer` [ffsubsync/speech_transformers.py:1000-1000]().

Sources:
* [ffsubsync/speech_transformers.py:1000-1000]()

## GSS (Golden-Section Search)

GSS, or Golden-Section Search, is a numerical optimization technique used in `ffsubsync` to find the optimal framerate ratio between the reference and the subtitle file. This is particularly useful when the video and subtitle files originate from different sources with slightly different framerates, leading to a gradual desynchronization over time.

The `MaxScoreAligner` class [ffsubsync/aligners.py:89-89]() uses GSS to search for the framerate ratio that maximizes the alignment score. The `gss` function [ffsubsync/golden_section_search.py:1-1]() implements the core algorithm.

```mermaid
graph TD
    A[Initial Framerate Ratio Range] --> B{gss(opt_func, MIN_FRAMERATE_RATIO, MAX_FRAMERATE_RATIO)};
    B --> C{opt_func(framerate_ratio)};
    C --> D[Create Subtitle Pipeline with Ratio];
    D --> E[Extract Subtitle Speech];
    E --> F[FFTAligner.fit_transform()];
    F --> G[Alignment Score];
    G -- "Return -score" --> C;
    B --> H[Optimal Framerate Ratio];
```
**Diagram: Golden-Section Search for Framerate Ratio**

Sources:
* [ffsubsync/aligners.py:89-89]()
* [ffsubsync/aligners.py:111-128]()
* [ffsubsync/golden_section_search.py:1-1]()

## FFT Aligner (Fast Fourier Transform Aligner)

The FFT Aligner is the core algorithm used by `ffsubsync` to determine the optimal time offset between two speech tracks. It leverages the Fast Fourier Transform (FFT) to efficiently compute the cross-correlation between the reference speech track and the subtitle speech track. The peak of the cross-correlation indicates the most likely offset.

The `FFTAligner` class [ffsubsync/aligners.py:24-24]() implements this. It takes two binary arrays representing speech (1 for speech, -1 for non-speech) and returns the offset that maximizes their overlap.

```mermaid
graph TD
    A[Reference Speech Track (Binary)] --> B{FFTAligner.fit()};
    C[Subtitle Speech Track (Binary)] --> B;
    B --> D[Pad with Zeros];
    D --> E[Compute FFT of Padded Tracks];
    E --> F[Multiply FFTs (Convolution in Frequency Domain)];
    F --> G[Inverse FFT];
    G --> H[Cross-Correlation Result];
    H --> I[Find Peak (argmax)];
    I --> J[Best Offset];
    J --> K[FFTAligner.transform()];
```
**Diagram: FFT Aligner Process**

Sources:
* [ffsubsync/aligners.py:24-24]()
* [ffsubsync/aligners.py:50-78]()
* [tests/test_alignment.py:7-14]()

## Split Penalty

The `split_penalty` parameter [ffsubsync/constants.py:21-23]() is used in the "alass-style piecewise aligner" to control the introduction of splits in the subtitle synchronization. When `ffsubsync` detects that a single global offset and framerate ratio are insufficient to synchronize the entire subtitle file (e.g., due to ad breaks or scene cuts), it can split the subtitle file into multiple segments, each with its own optimal alignment.

The `split_penalty` acts as a threshold: a split is only introduced if it increases the total speech overlap by more than this many seconds. This prevents spurious splits for minor misalignments while allowing for genuine structural breaks.

Sources:
* [ffsubsync/constants.py:21-23]()

## Multi-Segment Sync

`--multi-segment-sync` [README.md:121-121]() is an optimization strategy for long video or audio references. Instead of processing the entire reference, which can be time-consuming and resource-intensive, this option samples several short segments spread across the whole reference. Speech detection is then run only on these sampled segments.

This approach significantly reduces processing time and bandwidth usage (especially for remote references) while still allowing for accurate framerate ratio and offset detection, as each segment retains its true position on the timeline. It can be tuned with `--segment-count N` and `--skip-intro-outro` [README.md:128-130]().

Sources:
* [README.md:121-121]()
* [README.md:128-130]()

## Pyodide Worker

In the browser-based version of `ffsubsync` (available at [https://smacke.github.io/ffsubsync](https://smacke.github.io/ffsubsync)), the "Pyodide worker" refers to a Web Worker that runs the Python `ffsubsync` core logic compiled to WebAssembly using Pyodide.

This architecture allows the computationally intensive synchronization process to run in a separate thread, preventing the main browser thread from freezing and keeping the user interface responsive. The main JavaScript thread communicates with the Pyodide worker via message passing.

```mermaid
graph TD
    A[index.html (Main Thread)] --> B{main.js};
    B -- "Spawn Worker" --> C[worker.js (Web Worker)];
    C -- "Load Pyodide" --> D[Pyodide Runtime];
    D -- "Import ffsubsync" --> E[ffsubsync Python Code (WASM)];
    B -- "Post Message (Input Files)" --> C;
    E -- "Perform Sync" --> E;
    C -- "Post Message (Result)" --> B;
    B --> F[Update UI];
```
**Diagram: Pyodide Worker Architecture**

Sources:
* [README.md:26-26]()

## Transformer Pipeline

The "transformer pipeline" in `ffsubsync` refers to the `sklearn.pipeline.Pipeline` [ffsubsync/sklearn_shim.py:9-9]() objects used to chain together various processing steps for both reference speech extraction and subtitle speech extraction. This design promotes modularity and reusability of components.

A pipeline typically consists of a sequence of "transformers" (classes implementing `fit` and `transform` methods) that process data sequentially. For example, a subtitle speech pipeline might parse the subtitle file, scale its timestamps, and then extract speech events.

The `make_subtitle_speech_pipeline` function [ffsubsync/speech_transformers.py:59-101]() constructs such pipelines for subtitles.

```mermaid
graph TD
    A[Raw Subtitle File] --> B{make_subtitle_speech_pipeline()};
    B --> C[SubtitleParser];
    C --> D[SubtitleScaler];
    D --> E[SubtitleSpeechTransformer];
    E --> F[Subtitle Speech Track (Binary)];
```
**Diagram: Subtitle Speech Pipeline**

Sources:
* [ffsubsync/sklearn_shim.py:9-9]()
* [ffsubsync/speech_transformers.py:59-101]()