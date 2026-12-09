<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · extra page Multi-Segment and Performance Options · fetched 2026-12-09 -->

# Multi-Segment and Performance Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffsubsync/speech_transformers.py](ffsubsync/speech_transformers.py)
- [tests/test_max_duration.py](tests/test_max_duration.py)
- [tests/test_multi_segment.py](tests/test_multi_segment.py)

</details>



This page details advanced options within `ffsubsync` that enhance performance and handle specific synchronization scenarios. We will cover sparse multi-segment sampling for long videos, parallel processing for faster speech extraction, limiting the maximum processing duration, and optimizations for skipping intro/outro segments. These features are primarily implemented within the `ffsubsync.speech_transformers` module.

## Sparse Multi-Segment Sampling

For very long videos, processing the entire audio track for speech detection can be computationally expensive and time-consuming. `ffsubsync` addresses this with sparse multi-segment sampling, where only specific segments of the reference audio are processed for speech. This allows the alignment algorithm to work with a representative sample of the speech activity rather than the full signal, significantly reducing processing time while maintaining accuracy.

The core component for this functionality is the `MultiSegmentVideoSpeechTransformer` class [ffsubsync/speech_transformers.py:1000-1000](). This transformer is responsible for:
1.  **Determining Segment Starts**: It calculates a set of `segment_count` evenly spaced segments across the video's duration. The `_segment_starts` method [ffsubsync/speech_transformers.py:1040-1040]() handles this logic, ensuring segments are within the video's bounds and respecting intro/outro margins if enabled.
2.  **Segment-wise Speech Extraction**: For each determined segment, it calls `_extract_segment_speech` [ffsubsync/speech_transformers.py:1060-1060]() to extract the speech activity. This extraction is performed using the configured VAD (Voice Activity Detection) method.
3.  **Sparse Signal Assembly**: The speech activity from each segment is then assembled into a sparse representation of the overall speech signal. The `fit` method [ffsubsync/speech_transformers.py:1050-1050]() orchestrates this, creating a `numpy` array where only the sampled segments contain speech data, and the rest is zero.

If no speech is detected across all sampled segments, a `ValueError` is raised [ffsubsync/speech_transformers.py:1078-1079](). The system is designed to tolerate individual segment extraction failures, continuing with other segments and marking failed segments as having no speech [ffsubsync/speech_transformers.py:1069-1076]().

### CLI Options for Multi-Segment Sampling

The following command-line arguments control multi-segment sampling:
*   `--multi-segment-sync`: Enables this feature.
*   `--segment-count <N>`: Specifies the number of segments to sample.
*   `--segment-duration <SECONDS>`: Sets the duration of each sampled segment.

Sources:
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1040-1040]()
*   [ffsubsync/speech_transformers.py:1050-1050]()
*   [ffsubsync/speech_transformers.py:1060-1060]()
*   [ffsubsync/speech_transformers.py:1069-1076]()
*   [ffsubsync/speech_transformers.py:1078-1079]()
*   [tests/test_multi_segment.py:28-47]()
*   [tests/test_multi_segment.py:63-80]()
*   [tests/test_multi_segment.py:82-99]()
*   [tests/test_multi_segment.py:101-109]()
*   [tests/test_multi_segment.py:172-185]()
*   [tests/test_multi_segment.py:188-193]()

## Parallel Workers

To further accelerate the speech extraction process, especially when dealing with multiple segments or long videos, `ffsubsync` supports parallel processing using a thread pool. This allows multiple segments of audio to be processed concurrently.

The `MultiSegmentVideoSpeechTransformer` [ffsubsync/speech_transformers.py:1000-1000]() utilizes `concurrent.futures.ThreadPoolExecutor` [ffsubsync/speech_transformers.py:1053-1053]() to manage parallel execution. The `parallel_workers` argument determines the number of threads in the pool. Each worker is responsible for extracting speech from a single segment.

### CLI Options for Parallel Workers

*   `--parallel-workers <N>`: Specifies the number of parallel threads to use for speech extraction.

Sources:
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1053-1053]()
*   [tests/test_multi_segment.py:172-185]()

## Max Duration

The `--max-duration-seconds` option allows users to limit the amount of reference audio that `ffsubsync` processes. This is particularly useful for debugging or when only a specific portion of a long video needs to be synchronized.

When `max_duration_seconds` is specified, `ffsubsync` passes the `-t` (duration) flag to `ffmpeg` *before* the input file (`-i`). This ensures that `ffmpeg` only reads or downloads the specified duration of the input, preventing unnecessary processing of the entire file. The `_build_ffmpeg_args` method of `VideoSpeechTransformer` [ffsubsync/speech_transformers.py:390-390]() is responsible for constructing these `ffmpeg` arguments.

### CLI Options for Max Duration

*   `--max-duration-seconds <SECONDS>`: Limits the processing to the first `SECONDS` of the reference audio.

Sources:
*   [ffsubsync/speech_transformers.py:390-390]()
*   [tests/test_max_duration.py:20-23]()
*   [tests/test_max_duration.py:25-33]()
*   [tests/test_max_duration.py:44-51]()
*   [tests/test_max_duration.py:54-60]()

## Skip Intro/Outro Optimizations

Many videos have non-speech segments at the beginning (intro) and end (outro), such as studio logos, title sequences, or credits. Including these segments in speech detection can sometimes skew the alignment or introduce noise. The `--skip-intro-outro` option instructs `ffsubsync` to avoid sampling these initial and final portions of the video when performing multi-segment synchronization.

The `MultiSegmentVideoSpeechTransformer` [ffsubsync/speech_transformers.py:1000-1000]() implements this by defining `START_MARGIN_SECONDS` [ffsubsync/speech_transformers.py:1006-1006]() and `END_MARGIN_SECONDS` [ffsubsync/speech_transformers.py:1007-1007](). When `--skip-intro-outro` is enabled, the `_segment_starts` method [ffsubsync/speech_transformers.py:1040-1040]() adjusts the range from which segments are chosen, ensuring that no segments fall within these margin periods.

### CLI Options for Skip Intro/Outro

*   `--skip-intro-outro`: Enables skipping of intro and outro segments during multi-segment sampling.

Sources:
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1006-1006]()
*   [ffsubsync/speech_transformers.py:1007-1007]()
*   [ffsubsync/speech_transformers.py:1040-1040]()
*   [tests/test_multi_segment.py:42-47]()
*   [tests/test_multi_segment.py:172-185]()

## System Architecture for Speech Extraction with Performance Options

The following diagram illustrates the data flow and key components involved in speech extraction, incorporating the multi-segment and performance options.

```mermaid
graph TD
    subgraph "User Input"
        A[CLI Arguments] --> B{ffsubsync.ffsubsync.make_parser}
    end

    subgraph "Pipeline Construction"
        B --> C{ffsubsync.ffsubsync.make_reference_pipe}
        C --> D[sklearn.pipeline.Pipeline]
    end

    subgraph "Speech Extraction Stage"
        D -- "named_steps['speech_extract']" --> E{ffsubsync.speech_transformers.MultiSegmentVideoSpeechTransformer}
        E -- "if not multi-segment" --> F{ffsubsync.speech_transformers.VideoSpeechTransformer}
    end

    subgraph "Multi-Segment Logic (if enabled)"
        E -- "Video Duration" --> G[ffsubsync.speech_transformers.MultiSegmentVideoSpeechTransformer._segment_starts]
        G -- "Segment Start Times" --> H[concurrent.futures.ThreadPoolExecutor]
        H -- "Parallel Workers" --> I(ffsubsync.speech_transformers.MultiSegmentVideoSpeechTransformer._extract_segment_speech)
        I -- "Segment Audio Data" --> J[ffmpeg (via ffsubsync.ffmpeg_utils)]
        J -- "Raw Audio Bytes" --> K{VAD Detector (e.g., _make_webrtcvad_detector)}
        K -- "Speech Activity (np.ndarray)" --> I
        I -- "Segment Speech Data" --> L[Sparse Speech Signal Assembly]
        L --> M[Full Sparse Speech Signal]
    end

    subgraph "Single-Segment Logic (if multi-segment disabled)"
        F -- "Video Duration" --> N[ffmpeg (via ffsubsync.ffmpeg_utils)]
        N -- "Raw Audio Bytes" --> O{VAD Detector (e.g., _make_webrtcvad_detector)}
        O -- "Speech Activity (np.ndarray)" --> P[Full Speech Signal]
    end

    subgraph "Max Duration Logic"
        Q[--max-duration-seconds] --> R{ffsubsync.speech_transformers.VideoSpeechTransformer._build_ffmpeg_args}
        R -- "-t <duration> -i <file>" --> J
        R -- "-t <duration> -i <file>" --> N
    end

    subgraph "Skip Intro/Outro Logic"
        S[--skip-intro-outro] --> G
    end

    M --> T[Alignment Algorithm]
    P --> T[Alignment Algorithm]

    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Title: Speech Extraction Pipeline with Performance Options
Sources:
*   [ffsubsync/speech_transformers.py:3-4]()
*   [ffsubsync/speech_transformers.py:15-28]()
*   [ffsubsync/speech_transformers.py:29-30]()
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1040-1040]()
*   [ffsubsync/speech_transformers.py:1053-1053]()
*   [ffsubsync/speech_transformers.py:1060-1060]()
*   [ffsubsync/speech_transformers.py:390-390]()
*   [ffsubsync/ffsubsync.py:100-100]()
*   [ffsubsync/ffsubsync.py:110-110]()
*   [tests/test_multi_segment.py:188-193]()
*   [tests/test_max_duration.py:54-60]()

## `MultiSegmentVideoSpeechTransformer` Class Details

The `MultiSegmentVideoSpeechTransformer` class [ffsubsync/speech_transformers.py:1000-1000]() is a key component for handling large video files efficiently. It inherits from `VideoSpeechTransformer` [ffsubsync/speech_transformers.py:1000-1000]() and `TransformerMixin` [ffsubsync/speech_transformers.py:31-31](), allowing it to be integrated into `scikit-learn` style pipelines.

```mermaid
classDiagram
    class TransformerMixin {
        +fit(X, y=None)
        +transform(X)
    }
    class VideoSpeechTransformer {
        -vad: str
        -sample_rate: int
        -frame_rate: int
        -non_speech_label: float
        -max_duration_seconds: Optional[float]
        +fit(filepath: str)
        +transform() np.ndarray
        -_build_ffmpeg_args(filepath: str) List[str]
        -_extract_speech(filepath: str, start_seconds: float, duration_seconds: Optional[float]) np.ndarray
    }
    class MultiSegmentVideoSpeechTransformer {
        -segment_count: int
        -segment_duration: int
        -skip_intro_outro: bool
        -parallel_workers: int
        -START_MARGIN_SECONDS: int
        -END_MARGIN_SECONDS: int
        +fit(filepath: str)
        +transform() np.ndarray
        -_segment_starts(total_duration: float) List[int]
        -_extract_segment_speech(filepath: str, start_seconds: float) Tuple[float, np.ndarray]
    }

    TransformerMixin <|-- VideoSpeechTransformer
    VideoSpeechTransformer <|-- MultiSegmentVideoSpeechTransformer
```
Title: Class Diagram for Speech Transformers
Sources:
*   [ffsubsync/speech_transformers.py:31-31]()
*   [ffsubsync/speech_transformers.py:390-390]()
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1006-1007]()
*   [ffsubsync/speech_transformers.py:1040-1040]()
*   [ffsubsync/speech_transformers.py:1050-1050]()
*   [ffsubsync/speech_transformers.py:1060-1060]()

The `MultiSegmentVideoSpeechTransformer` overrides the `fit` method [ffsubsync/speech_transformers.py:1050-1050]() to implement the sparse sampling logic. It first probes the video for its total duration. Then, it determines the start times for each segment using `_segment_starts` [ffsubsync/speech_transformers.py:1040-1040](). These segments are then processed in parallel using `ThreadPoolExecutor` [ffsubsync/speech_transformers.py:1053-1053](), calling `_extract_segment_speech` [ffsubsync/speech_transformers.py:1060-1060]() for each. The results are then assembled into a single sparse speech signal.

Sources:
*   [ffsubsync/speech_transformers.py:1000-1000]()
*   [ffsubsync/speech_transformers.py:1040-1040]()
*   [ffsubsync/speech_transformers.py:1050-1050]()
*   [ffsubsync/speech_transformers.py:1053-1053]()
*   [ffsubsync/speech_transformers.py:1060-1060]()

---

