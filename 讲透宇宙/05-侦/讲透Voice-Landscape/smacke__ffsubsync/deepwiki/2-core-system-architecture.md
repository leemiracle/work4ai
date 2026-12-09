<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 2 Core System Architecture · fetched 2026-12-09 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffsubsync/constants.py](ffsubsync/constants.py)
- [ffsubsync/ffsubsync.py](ffsubsync/ffsubsync.py)
- [ffsubsync/sklearn_shim.py](ffsubsync/sklearn_shim.py)

</details>



This document explains the overall architecture of FFSubSync, focusing on the core subsystems that enable subtitle synchronization. FFSubSync is built using a pipeline-based architecture inspired by scikit-learn, which provides a flexible and modular approach to speech detection, subtitle processing, and alignment calculations. For specific details about the speech detection system, see [Speech Detection](#2.1), and for information about the alignment algorithm, see [Alignment Algorithm](#2.3).

## System Overview

FFSubSync synchronizes subtitles with video by treating the problem as a signal processing challenge. The system extracts speech patterns from both the reference (video/audio) and the subtitles, then finds the optimal time offset that aligns these patterns.

```mermaid
flowchart TB
    subgraph "FFSubSync Core System"
        Input1["Video/Audio Reference"] --> SpeechExtraction1["Speech Extraction"]
        Input2["Subtitle File"] --> SpeechExtraction2["Speech Extraction"]
        
        SpeechExtraction1 --> |"Binary Speech Pattern"| Alignment["Alignment Algorithm"]
        SpeechExtraction2 --> |"Binary Speech Pattern"| Alignment
        
        Alignment --> |"Calculate Offset"| SubtitleTransformation["Subtitle Transformation"]
        SubtitleTransformation --> Output["Synchronized Subtitle File"]
    end
```

Sources: [README.md:100-120](), [ffsubsync/ffsubsync.py:124-219]()

## Pipeline-Based Architecture

FFSubSync implements a pipeline architecture inspired by scikit-learn's `Pipeline` and `TransformerMixin` classes. This allows for modular data processing where each step in the process implements a standardized interface with `fit()` and `transform()` methods.

```mermaid
classDiagram
    class TransformerMixin {
        +fit(X)
        +transform(X)
        +fit_transform(X, y)
    }
    
    class Pipeline {
        +steps: List[Tuple[str, Transformer]]
        +fit(X, y)
        +transform(X)
        +fit_transform(X, y)
    }
    
    class VideoSpeechTransformer {
        +vad: VoiceActivityDetector
        +fit(video_path)
        +transform(video_path)
    }
    
    class SubtitleSpeechTransformer {
        +parser: SubtitleParser
        +fit(subtitle_path)
        +transform(subtitle_path)
    }
    
    class FFTAligner {
        +fit(reference_speech)
        +transform(subtitle_speech)
    }
    
    class SubtitleShifter {
        +offset_seconds: float
        +fit(subtitles)
        +transform(subtitles)
    }
    
    TransformerMixin <|-- VideoSpeechTransformer
    TransformerMixin <|-- SubtitleSpeechTransformer
    TransformerMixin <|-- FFTAligner
    TransformerMixin <|-- SubtitleShifter
    
    Pipeline *-- TransformerMixin
```

Sources: [ffsubsync/sklearn_shim.py:44-52](), [ffsubsync/sklearn_shim.py:89-336](), [ffsubsync/ffsubsync.py:222-266]()

## Reference Pipeline

The reference pipeline is responsible for processing the video/audio source or a pre-existing subtitle file that serves as the reference for synchronization. The system constructs the appropriate pipeline based on the reference type. For details on the various reference input types, see [Reference Input Types](#2.1.1).

```mermaid
flowchart LR
    Input["Reference Input"] --> Decision{"Reference Type?"}
    
    Decision -->|"Video/Audio"| VideoPath["VideoSpeechTransformer"]
    Decision -->|"Subtitle"| SubPath["make_subtitle_speech_pipeline"]
    Decision -->|"NPZ Speech Data"| DeserializePath["DeserializeSpeechTransformer"]
    Decision -->|"PGS Stream"| PGSPath["PGSSpeechTransformer"]
    Decision -->|"Whisper Transcription"| WhisperPath["WhisperSpeechTransformer"]
    
    VideoPath -->|"Binary Speech Pattern"| Output["Speech Pattern"]
    SubPath -->|"Binary Speech Pattern"| Output
    DeserializePath -->|"Binary Speech Pattern"| Output
    PGSPath -->|"Binary Speech Pattern"| Output
    WhisperPath -->|"Binary Speech Pattern"| Output
    
    subgraph "Video Speech Pipeline"
        VideoSpeechTransformer -->|"Extract Audio"| FFmpeg
        FFmpeg -->|"Audio Stream"| VAD["Voice Activity Detection"]
        VAD -->|"Speech Segments"| BinarySpeech["Binary Speech Pattern"]
    end
    
    subgraph "Subtitle Speech Pipeline"
        Parser["make_subtitle_parser"] --> Scaler["SubtitleScaler"]
        Scaler --> SubSpeechTransform["SubtitleSpeechTransformer"]
        SubSpeechTransform --> BinarySub["Binary Speech Pattern"]
    end
```

Sources: [ffsubsync/ffsubsync.py:38-46](), [ffsubsync/ffsubsync.py:135-138]()

## Subtitle Processing Pipeline

The subtitle processing pipeline handles parsing, scaling, and transforming subtitle files into speech patterns that can be aligned with the reference. For more information on subtitle parsing and internal representation, see [Subtitle Processing](#2.2).

```mermaid
flowchart LR
    Input["Subtitle Input"] --> Parser["make_subtitle_parser"]
    Parser --> Scaler["SubtitleScaler"]
    Scaler --> SpeechTransform["SubtitleSpeechTransformer"]
    SpeechTransform -->|"Binary Speech Pattern"| Aligner["FFTAligner"]
    
    Reference["Reference Speech Pattern"] --> Aligner
    Aligner -->|"Optimal Offset"| Shifter["SubtitleShifter"]
    Shifter --> Output["Synchronized Subtitles"]
```

Sources: [ffsubsync/ffsubsync.py:48-53](), [ffsubsync/ffsubsync.py:135-138]()

## Alignment Process

The alignment process attempts to find the optimal offset between reference and subtitle speech patterns. It can also correct for framerate differences between video and subtitles. The core alignment logic is handled by `FFTAligner` and `MaxScoreAligner`. For a detailed explanation of these algorithms, see [Alignment Algorithm](#2.3).

```mermaid
flowchart TB
    Reference["Reference Speech Pattern"] --> Aligner["MaxScoreAligner"]
    SrtPipes["Multiple SRT Pipelines\nwith Different\nFramerate Ratios"] --> Aligner
    
    Aligner --> |"Best Score + Offset"| BestPipe["Best SRT Pipeline"]
    Aligner --> |"Framerate Scale Factor"| BestPipe
    
    BestPipe --> |"Subtitles"| Shifter["SubtitleShifter"]
    Shifter --> |"Offset Subtitles"| Output["Output Subtitles"]
    
    subgraph "Optional"
        Output --> Merger["SubtitleMerger"]
        ReferenceSubtitles["Reference Subtitles"] --> Merger
        Merger --> MergedOutput["Merged Output"]
    end
```

Sources: [ffsubsync/ffsubsync.py:14-14]()

## Framerate Correction

FFSubSync can correct for framerate differences between the video and subtitle file, which is a common issue with subtitles sourced from different video versions. This involves trying a set of predefined `FRAMERATE_RATIOS` and optionally using a golden-section search (`--gss`) for finer adjustments.

```mermaid
flowchart LR
    Input["Subtitle Input"] --> MultipleScalers["Multiple Subtitle Pipelines"]
    
    subgraph "Multiple Scale Factor Attempts"
        Scale1["Scale Factor: 1.0"] 
        Scale2["Scale Factor: Common Ratios (FRAMERATE_RATIOS)"]
        Scale3["Scale Factor: 1/Common Ratios"]
        Scale4["Scale Factor: GSS (Optional)"]
    end
    
    MultipleScalers --> Scale1
    MultipleScalers --> Scale2
    MultipleScalers --> Scale3
    MultipleScalers --> Scale4
    
    Scale1 --> Alignment["MaxScoreAligner"]
    Scale2 --> Alignment
    Scale3 --> Alignment
    Scale4 --> Alignment
    
    Alignment --> |"Best Scale Factor"| BestPipeline["Best Pipeline"]
```

Sources: [ffsubsync/ffsubsync.py:141-153](), [ffsubsync/constants.py:9-9]()

## Core Data Flow

The overall data flow in FFSubSync follows a consistent pattern from input through transformation to synchronized output.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant RefPipe as "Reference Pipeline"
    participant SrtPipe as "Subtitle Pipeline"
    participant Aligner as "FFTAligner / MaxScoreAligner"
    participant SubShifter as "SubtitleShifter"
    
    User->>CLI: Run with arguments
    CLI->>RefPipe: Create reference pipeline (e.g., VideoSpeechTransformer)
    CLI->>SrtPipe: Create subtitle pipeline maker (get_srt_pipe_maker)
    
    RefPipe->>RefPipe: Extract reference speech pattern
    SrtPipe->>SrtPipe: Extract subtitle speech pattern (for each framerate ratio)
    
    RefPipe->>Aligner: Provide reference speech
    SrtPipe->>Aligner: Provide subtitle speech (for each ratio)
    
    Aligner->>Aligner: Calculate optimal offset and score for each ratio
    Aligner->>Aligner: Determine best framerate ratio and overall offset
    
    Aligner->>SubShifter: Provide best offset and scale factor
    SrtPipe->>SubShifter: Provide parsed subtitles
    
    SubShifter->>SubShifter: Apply offset and scale to subtitles
    SubShifter->>CLI: Return synchronized subtitles
    
    CLI->>User: Output synchronized subtitles
```

Sources: [ffsubsync/ffsubsync.py:124-219](), [ffsubsync/ffsubsync.py:141-153]()

## Key Components and Their Relationships

The system consists of several key components that work together to perform subtitle synchronization.

```mermaid
classDiagram
    class FFSubSync {
        +run()
        +make_reference_pipe()
        +try_sync()
        +get_srt_pipe_maker()
    }
    
    class VideoSpeechTransformer {
        +vad: str
        +sample_rate: int
        +ffmpeg_path: str
        +fit()
        +transform()
    }
    
    class MultiSegmentVideoSpeechTransformer {
        +fit()
        +transform()
    }

    class DeserializeSpeechTransformer {
        +fit()
        +transform()
    }

    class PGSSpeechTransformer {
        +fit()
        +transform()
    }

    class WhisperSpeechTransformer {
        +fit()
        +transform()
    }
    
    class SubtitleSpeechTransformer {
        +parser: SubtitleParser
        +sample_rate: int
        +max_subtitle_seconds: float
        +fit()
        +transform()
    }
    
    class FFTAligner {
        +reference_speech: array
        +fit()
        +transform()
    }
    
    class MaxScoreAligner {
        +aligner_cls: Class
        +max_offset_seconds: float
        +fit_transform()
    }
    
    class SubtitleShifter {
        +offset_seconds: float
        +fit()
        +transform()
    }

    class VariableSubtitleShifter {
        +fit()
        +transform()
    }
    
    class SubtitleParser {
        +encoding: str
        +parse()
        +fit()
        +transform()
    }
    
    FFSubSync --> VideoSpeechTransformer: creates
    FFSubSync --> MultiSegmentVideoSpeechTransformer: creates
    FFSubSync --> DeserializeSpeechTransformer: creates
    FFSubSync --> PGSSpeechTransformer: creates
    FFSubSync --> WhisperSpeechTransformer: creates
    FFSubSync --> SubtitleSpeechTransformer: creates
    FFSubSync --> FFTAligner: uses
    FFSubSync --> MaxScoreAligner: uses
    FFSubSync --> SubtitleShifter: creates
    FFSubSync --> VariableSubtitleShifter: creates
    
    VideoSpeechTransformer --> "VAD Systems": uses
    SubtitleSpeechTransformer --> SubtitleParser: uses
    MaxScoreAligner --> FFTAligner: wraps
```

Sources: [ffsubsync/ffsubsync.py:14-53]()

## Error Handling and Fallback Mechanisms

FFSubSync includes several fallback mechanisms to handle synchronization failures, including trying different framerate ratios and Voice Activity Detection (VAD) methods. The `assess_alignment_quality` function provides quality gates to determine if an alignment is trustworthy.

```mermaid
flowchart TD
    Start["Start Sync (try_sync)"] --> InitialAttempt["Try Standard Sync (1.0 scale)"]
    
    InitialAttempt --> CheckQuality1{"Alignment Quality OK?"}
    
    CheckQuality1 -->|"Yes"| Success["Return Synchronized Subtitles"]
    
    CheckQuality1 -->|"No"| TryFramerateRatios["Try Predefined FRAMERATE_RATIOS"]
    TryFramerateRatios --> CheckQuality2{"Alignment Quality OK?"}
    
    CheckQuality2 -->|"Yes"| Success
    
    CheckQuality2 -->|"No"| TryGSS["Try Golden Section Search (--gss)"]
    TryGSS --> CheckQuality3{"Alignment Quality OK?"}
    
    CheckQuality3 -->|"Yes"| Success
    
    CheckQuality3 -->|"No"| TryAlternativeVAD["Try Alternative VAD (if configured)"]
    TryAlternativeVAD --> CheckQuality4{"Alignment Quality OK?"}
    
    CheckQuality4 -->|"Yes"| Success
    
    CheckQuality4 -->|"No"| FailureNotice["Report Synchronization Failure"]
```

Sources: [ffsubsync/ffsubsync.py:155-184](), [ffsubsync/ffsubsync.py:187-197](), [ffsubsync/constants.py:73-76]()

## Dependencies and Key Technologies

FFSubSync relies on several key external libraries and technologies to perform its core functions.

| Component | Technology | Purpose |
|-----------|------------|---------|
| Audio Extraction | FFmpeg | Extracts audio from video files |
| Voice Activity Detection | WebRTC VAD | Detects speech in audio |
| Voice Activity Detection (Alternative) | Auditok | Alternative speech detection approach |
| Voice Activity Detection (Alternative) | Silero | Modern deep learning-based VAD |
| Voice Activity Detection (Alternative) | Whisper | Transcription-based VAD via ffmpeg filter |
| Subtitle Parsing | srt, pysubs2 | Parse various subtitle formats |
| Signal Processing | numpy, FFTPACK | Fast Fourier Transform for alignment |
| Pipeline Architecture | sklearn_shim | Provides Pipeline and TransformerMixin |

Sources: [requirements.txt:1-13](), [README.md:147-152](), [ffsubsync/constants.py:41-57](), [ffsubsync/constants.py:63-66]()

## Extensibility Points

The pipeline architecture allows for easy extensions to the system in several key areas:

1.  **Voice Activity Detection**: New VAD systems can be added by implementing the interface and registering them in the command-line options.
2.  **Subtitle Formats**: New subtitle formats can be supported by extending the subtitle parser.
3.  **Alignment Algorithms**: Alternative alignment algorithms can be implemented following the `TransformerMixin` pattern.

```mermaid
flowchart LR
    Core["Core System"] --> |"Extension Points"| VAD["Voice Activity Detection"]
    Core --> |"Extension Points"| SubtitleFormats["Subtitle Formats"]
    Core --> |"Extension Points"| AlignmentAlgorithms["Alignment Algorithms"]
    
    VAD --> WebRTC["WebRTC VAD"]
    VAD --> Auditok["Auditok"]
    VAD --> Silero["Silero VAD"]
    VAD --> Whisper["Whisper VAD"]
    VAD --> NewVAD["New VAD Implementation"]
    
    SubtitleFormats --> SRT["SRT Format"]
    SubtitleFormats --> ASS["ASS/SSA Format"]
    SubtitleFormats --> SUB["MicroDVD/MPlayer SUB"]
    SubtitleFormats --> NewFormat["New Format Implementation"]
    
    AlignmentAlgorithms --> FFT["FFT-based Aligner"]
    AlignmentAlgorithms --> MaxScore["Max Score Aligner"]
    AlignmentAlgorithms --> SplitAligner["Split Aligner"]
    AlignmentAlgorithms --> NewAligner["New Aligner Implementation"]
```

Sources: [ffsubsync/ffsubsync.py:14-37](), [ffsubsync/ffsubsync.py:644-655](), [ffsubsync/constants.py:29-30](), [ffsubsync/constants.py:41-57]()

## Conclusion

The FFSubSync core architecture provides a flexible, pipeline-based approach to subtitle synchronization. By breaking down the process into modular components (speech extraction, alignment, subtitle transformation), the system can handle a variety of input formats and scenarios while providing multiple fallback mechanisms for challenging synchronization cases.

Sources: [README.md:100-120](), [ffsubsync/ffsubsync.py:1-724]()

---

