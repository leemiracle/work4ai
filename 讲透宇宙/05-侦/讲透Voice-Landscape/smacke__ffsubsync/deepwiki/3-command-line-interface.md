<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 3 Command Line Interface · fetched 2026-12-09 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced.rst](docs/advanced.rst)
- [docs/cli.rst](docs/cli.rst)
- [ffsubsync/ffsubsync.py](ffsubsync/ffsubsync.py)

</details>



This document details the command-line interface for FFSubSync, covering all available options, their usage patterns, and command-line execution flow. For specific usage examples and case studies, see [Examples and Use Cases](#3.1).

## Command Invocation

FFSubSync provides three equivalent command-line entry points that all invoke the same functionality:

```
ffs [reference] [options]
subsync [reference] [options]
ffsubsync [reference] [options]
```

The `reference` argument can be:
- A video file (speech will be extracted from audio)
- An audio file (speech will be extracted directly)
- A subtitle file (used as reference for synchronization)
- A previously serialized numpy array containing speech patterns

Sources: [ffsubsync/ffsubsync.py:717-719]()

## Basic Usage Pattern

The most common usage pattern is synchronizing input subtitles with a video reference:

```bash
ffs video.mp4 -i unsynchronized.srt -o synchronized.srt
```

For using a correctly synchronized subtitle file as reference:

```bash
ffs reference.srt -i unsynchronized.srt -o synchronized.srt
```

## Command Processing Flow

The following diagram illustrates how commands flow through the system:

```mermaid
flowchart TD
    Input[/"CLI Command\nffs, subsync, ffsubsync"/] --> Parser["Parse Arguments\nmake_parser()"]
    Parser --> Validate["Validate Arguments\nvalidate_args()\nvalidate_file_permissions()"]
    
    Validate --> ReferenceDecision{"Reference Type?"}
    ReferenceDecision -->|"Video/Audio"| VideoRef["Extract Speech\nVideoSpeechTransformer"]
    ReferenceDecision -->|"Subtitle"| SubtitleRef["Parse Subtitles\nmake_subtitle_speech_pipeline()"]
    ReferenceDecision -->|".npy/.npz"| DeserializeRef["Deserialize Speech\nDeserializeSpeechTransformer"]
    ReferenceDecision -->|"PGS"| PGSRef["PGSSpeechTransformer"]
    ReferenceDecision -->|"Whisper"| WhisperRef["WhisperSpeechTransformer"]
    
    Validate --> InputSubs["Parse Input Subtitles\nget_srt_pipe_maker()"]
    
    VideoRef --> RefPattern["Reference Speech Pattern"]
    SubtitleRef --> RefPattern
    DeserializeRef --> RefPattern
    PGSRef --> RefPattern
    WhisperRef --> RefPattern
    
    InputSubs --> SubsPattern["Subtitle Speech Pattern"]
    
    RefPattern --> Aligner["Align Patterns\nFFTAligner / MaxScoreAligner"]
    SubsPattern --> Aligner
    
    Aligner --> |"Calculate offset"| Shifter["Shift Subtitles\nSubtitleShifter / VariableSubtitleShifter"]
    Shifter --> OutputDecision{"Merge with reference?"}
    OutputDecision -->|"Yes"| Merger["Merge Subtitles\nSubtitleMerger"]
    OutputDecision -->|"No"| Output[/"Write Output\nSynchronized Subtitles"/]
    Merger --> Output
```

Sources: [ffsubsync/ffsubsync.py:124-219](), [ffsubsync/ffsubsync.py:486-514](), [ffsubsync/ffsubsync.py:40-53]()

## Core Arguments

The following table lists the most commonly used arguments. For a complete, auto-generated list, refer to the `cli` reference in the documentation.

| Argument | Description | Default |
|----------|-------------|---------|
| `reference` | Video, audio, subtitle, or numpy array to use as reference | Required (except with `--apply-offset-seconds`) |
| `-i`, `--srtin` | Input subtitles file(s) to synchronize | stdin |
| `-o`, `--srtout` | Output file for synchronized subtitles | stdout |
| `--vad` | Voice activity detector to use (`webrtc`, `auditok`, `silero`, etc.) | `webrtc` |
| `--max-offset-seconds` | Maximum allowed offset for subtitle synchronization | 60 |
| `--gss` | Use golden-section search for optimal framerate ratio | False |
| `--no-fix-framerate` | Disable framerate correction | False |
| `--split-penalty` | Enable piecewise alignment with a penalty for each split | Disabled |

Sources: [ffsubsync/ffsubsync.py:516-560](), [docs/advanced.rst:21-23](), [docs/advanced.rst:52-56]()

## Complete Argument Reference

This section provides a high-level overview of argument categories. For detailed descriptions of each argument, including their types and specific effects, please refer to the auto-generated `cli` reference in the official documentation.

### Reference and Input/Output Arguments

These arguments control how FFSubSync takes in reference material and input subtitles, and how it outputs the synchronized results.

| Argument | Description | Default |
|----------|-------------|---------|
| `reference` | Video, audio, subtitle, or numpy array to use as reference | Required (with exceptions) |
| `-i`, `--srtin` | Input subtitles file(s) to synchronize | stdin |
| `-o`, `--srtout` | Output file for synchronized subtitles | stdout |
| `--overwrite-input` | Overwrite input subtitle instead of creating new file | False |
| `--merge-with-reference`, `--merge` | Merge reference subtitles with synced output | False |
| `--reference-stream`, `--refstream` | Stream/track in video to use (e.g., `s:0`, `a:3`) | None |
| `--extract-subs-from-stream` | Extract subtitles from reference instead of syncing | None |

Sources: [ffsubsync/ffsubsync.py:516-560](), [ffsubsync/ffsubsync.py:561-573](), [ffsubsync/ffsubsync.py:667-673]()

### Synchronization Control Arguments

These arguments fine-tune the synchronization process, including framerate correction and piecewise alignment.

| Argument | Description | Default |
|----------|-------------|---------|
| `--max-offset-seconds` | Maximum allowed offset in seconds | 60 |
| `--apply-offset-seconds` | Apply a predefined offset in seconds | 0 |
| `--no-fix-framerate` | Disable framerate mismatch correction | False |
| `--gss` | Use golden-section search for framerate ratio | False |
| `--skip-infer-framerate-ratio` | Don't infer framerate ratio from duration | False |
| `--split-penalty` | Enable piecewise alignment; value is cost of each split | Disabled |
| `--split-length-penalty` | Weights edge term for piecewise alignment | 0.25 |
| `--split-subsample` | Refines offset search below one sample for piecewise alignment | 1 |

For details on framerate correction, see the [Framerate Correction](docs/advanced.rst#framerate-correction)() section in the advanced documentation. For piecewise alignment, refer to [Mid-file breaks (piecewise sync)](docs/advanced.rst#mid-file-breaks)().

Sources: [ffsubsync/ffsubsync.py:598-606](), [ffsubsync/ffsubsync.py:656-662](), [ffsubsync/ffsubsync.py:674-678](), [ffsubsync/constants.py:21-23]()

### Speech Detection Arguments

These arguments control the Voice Activity Detection (VAD) process, which is crucial for extracting speech segments from audio or video.

| Argument | Description | Default |
|----------|-------------|---------|
| `--vad` | Voice activity detector to use | `webrtc` |
| `--frame-rate` | Frame rate for audio extraction | 48000 |
| `--start-seconds` | Start time for processing | 0 |
| `--non-speech-label` | Label for non-speech frames | 0.0 |
| `--max-duration-seconds` | Process only the first N seconds of the reference | None |
| `--skip-intro-seconds` | Skip the first N seconds of the reference | 0 |
| `--skip-outro-seconds` | Skip the last N seconds of the reference | 0 |
| `--multi-segment-inference` | Enable sparse multi-segment sampling for long references | False |
| `--n-workers` | Number of parallel workers for multi-segment inference | 1 |

For more information on VAD backends, see [Voice-activity detectors (`--vad`)](docs/advanced.rst#vad-backends)(). For multi-segment and performance options, refer to [Multi-Segment and Performance Options](#2.1.2).

Sources: [ffsubsync/ffsubsync.py:592-629](), [ffsubsync/ffsubsync.py:641-655](), [docs/advanced.rst:135-144]()

### Quality Gate Arguments

These arguments allow users to define criteria for accepting or rejecting an alignment, which is particularly useful for bulk processing.

| Argument | Description | Default |
|----------|-------------|---------|
| `--skip-sync-on-low-quality` | Skip writing output if alignment quality is low | False |
| `--min-score` | Minimum alignment score to accept | 0.0 |
| `--quality-max-offset-seconds` | Maximum absolute offset to accept | 30.0 |
| `--max-framerate-deviation` | Maximum framerate deviation from 1.0 to accept | 0.1 |

For a detailed explanation of the quality gate, see [The quality gate (bulk syncing)](docs/advanced.rst#quality-gate)().

Sources: [ffsubsync/constants.py:30-32](), [ffsubsync/ffsubsync.py:155-184]()

### File Encoding Arguments

These arguments manage character encodings for subtitle files.

| Argument | Description | Default |
|----------|-------------|---------|
| `--encoding` | Encoding for input subtitles | `utf-8` |
| `--output-encoding` | Encoding for output subtitles | `utf-8` |
| `--reference-encoding` | Encoding for reference subtitles | Inferred |
| `--max-subtitle-seconds` | Maximum duration for subtitle display | 10.0 |
| `--strict` | Reject malformatted subtitle files | False |

Sources: [ffsubsync/ffsubsync.py:578-591](), [ffsubsync/ffsubsync.py:630-640](), [ffsubsync/ffsubsync.py:701-704]()

### Utility Arguments

Miscellaneous arguments for version information, debugging, and path configurations.

| Argument | Description | Default |
|----------|-------------|---------|
| `-v`, `--version` | Show version information and exit | N/A |
| `--make-test-case` | Create test archive with inputs and outputs | False |
| `--serialize-speech` | Save reference speech to numpy array | False |
| `--ffmpeg-path` | Path to ffmpeg and ffprobe binaries | System PATH |
| `--log-dir-path` | Directory to save log file | None |

Sources: [ffsubsync/ffsubsync.py:561-569](), [ffsubsync/ffsubsync.py:536-545](), [ffsubsync/ffsubsync.py:662-666](), [ffsubsync/ffsubsync.py:680-693]()

## Pipeline Architecture

FFSubSync implements a pipeline architecture inspired by scikit-learn's transformers and pipelines. Each component in the system implements a common interface with `fit()` and `transform()` methods.

```mermaid
graph LR
    subgraph "FFSubSync Pipeline Architecture"
        direction LR
        
        CLI["Command Line Interface\nmain()"] --> Parser["ArgumentParser\nmake_parser()"]
        Parser --> Runner["run() Function"]
        
        Runner --> ReferencePipe["make_reference_pipe()"]
        Runner --> SRTPipe["get_srt_pipe_maker()"]
        
        ReferencePipe --> |"Reference = Video"| VideoSpeech["VideoSpeechTransformer\nffsubsync/speech_transformers.py"]
        ReferencePipe --> |"Reference = Subtitle"| RefSubSpeech["make_subtitle_speech_pipeline()\nffsubsync/speech_transformers.py"]
        ReferencePipe --> |"Reference = .npy/.npz"| Deserialize["DeserializeSpeechTransformer\nffsubsync/speech_transformers.py"]
        ReferencePipe --> |"Reference = PGS"| PGSSpeech["PGSSpeechTransformer\nffsubsync/speech_transformers.py"]
        ReferencePipe --> |"Reference = Whisper"| WhisperSpeech["WhisperSpeechTransformer\nffsubsync/speech_transformers.py"]
        
        SRTPipe --> SubParser["make_subtitle_parser()\nffsubsync/subtitle_parser.py"]
        SubParser --> SubSpeechPipeline["make_subtitle_speech_pipeline()\nffsubsync/speech_transformers.py"]
        
        VideoSpeech --> |"Speech Pattern"| Aligner["FFTAligner / MaxScoreAligner\nffsubsync/aligners.py"]
        RefSubSpeech --> |"Speech Pattern"| Aligner
        Deserialize --> |"Speech Pattern"| Aligner
        PGSSpeech --> |"Speech Pattern"| Aligner
        WhisperSpeech --> |"Speech Pattern"| Aligner
        SubSpeechPipeline --> |"Speech Pattern"| Aligner
        
        Aligner --> SubShift["SubtitleShifter / VariableSubtitleShifter\nffsubsync/subtitle_transformers.py"]
        SubShift --> |"--merge-with-reference"| SubMerge["SubtitleMerger\nffsubsync/subtitle_transformers.py"]
        SubShift --> Writer["Write Output Subtitles"]
        SubMerge --> Writer
    end
```

Sources: [ffsubsync/ffsubsync.py:222-266](), [ffsubsync/ffsubsync.py:97-107](), [ffsubsync/sklearn_shim.py:52-81](), [ffsubsync/sklearn_shim.py:89-336](), [ffsubsync/speech_transformers.py:39-46]()

## Relationships Between Options

Several command-line options have specific relationships and dependencies:

```mermaid
graph TD
    Reference["reference\n(positional argument)"] --- |"Required unless"| ApplyOffset["--apply-offset-seconds"]
    
    Reference --- |"Determines behavior of"| VAD["--vad"]
    Reference --- |"Can extract from"| ExtractSubs["--extract-subs-from-stream"]
    
    VAD --- |"Used only with"| VideoAudioRef["Video/Audio References"]
    
    SrtIn["--srtin"] --- |"Cannot specify multiple with"| SrtOut["--srtout"]
    SrtIn --- |"Can specify multiple with"| Overwrite["--overwrite-input"]
    
    NoFix["--no-fix-framerate"] --- |"Disables"| FramerateCorrection["Framerate Correction"]
    GSS["--gss"] --- |"Enables advanced"| FramerateCorrection
    SplitPenalty["--split-penalty"] --- |"Enables"| PiecewiseAlignment["Piecewise Alignment"]
    
    Merge["--merge-with-reference"] --- |"Only works with"| SubtitleRef["Subtitle Reference"]
    
    MakeTest["--make-test-case"] --- |"Requires"| SrtIn
    MakeTest --- |"Requires"| SrtOut
    MakeTest --- |"Cannot use with"| ExtractSubs
    
    Encoding["--encoding"] --- |"Applies to"| SrtIn
    OutputEncoding["--output-encoding"] --- |"Applies to"| SrtOut
    ReferenceEncoding["--reference-encoding"] --- |"Applies to"| SubtitleRef

    SkipLowQuality["--skip-sync-on-low-quality"] --- MinScore["--min-score"]
    SkipLowQuality --- QualityMaxOffset["--quality-max-offset-seconds"]
    SkipLowQuality --- MaxFramerateDeviation["--max-framerate-deviation"]
```

Sources: [ffsubsync/ffsubsync.py:315-369](), [ffsubsync/ffsubsync.py:370-405](), [ffsubsync/ffsubsync.py:453-483](), [ffsubsync/ffsubsync.py:155-184]()

## Validation Flow

Before processing begins, FFSubSync performs validation to ensure inputs and arguments are valid:

```mermaid
flowchart TD
    Start["Command Invocation"] --> Parse["Parse Arguments"]
    Parse --> ArgValidation["validate_args()\nChecks argument consistency"]
    ArgValidation --> PermissionCheck["validate_file_permissions()\nChecks file read/write access"]
    PermissionCheck --> MergeCheck{"Merging with reference?"}
    
    MergeCheck -->|"Yes"| RefCheck{"Is reference a subtitle?"}
    RefCheck -->|"Yes"| Setup["_setup_logging()\nPrepare logging"]
    RefCheck -->|"No"| Error["Error: Cannot merge with non-subtitle reference"]
    
    MergeCheck -->|"No"| Setup
    Setup --> Processing["Begin processing"]
```

Sources: [ffsubsync/ffsubsync.py:315-405](), [ffsubsync/ffsubsync.py:407-419](), [ffsubsync/ffsubsync.py:487-513]()

## Troubleshooting Common Issues

If synchronization fails, try these approaches:

1.  **For framerate mismatch issues:**
    *   Try `--no-fix-framerate` to assume identical video/subtitle framerates.
    *   Try `--gss` to use golden-section search to find optimal ratio.
    *   For more details, see [Framerate correction](docs/advanced.rst#framerate-correction)().

2.  **For large offsets:**
    *   Increase `--max-offset-seconds` beyond the default 60 seconds.

3.  **For speech detection issues:**
    *   Try alternate VAD methods with `--vad=auditok` or `--vad=silero`.
    *   Adjust starting position with `--start-seconds`.
    *   For more details, see [Voice-activity detectors (`--vad`)](docs/advanced.rst#vad-backends)().

4.  **For encoding issues:**
    *   Specify input encoding with `--encoding`.
    *   Use `--output-encoding=same` to maintain input encoding.

5.  **For mid-file breaks or complex shifts:**
    *   Enable piecewise alignment with `--split-penalty`.
    *   For more details, see [Mid-file breaks (piecewise sync)](docs/advanced.rst#mid-file-breaks)().

6.  **For unattended bulk syncing where quality is critical:**
    *   Use `--skip-sync-on-low-quality` along with `--min-score`, `--quality-max-offset-seconds`, and `--max-framerate-deviation` to prevent writing poor alignments.
    *   For more details, see [The quality gate (bulk syncing)](docs/advanced.rst#quality-gate)().

Sources: [docs/advanced.rst:1-127]()

## See Also

For real-world usage examples and specific use cases, see [Examples and Use Cases](#3.1).

For information about programmatic use of FFSubSync, see [Python Library API](#3.2).

For information about the speech detection system, see [Speech Detection](#2.1).

For details on subtitle file handling, see [Subtitle Processing](#2.2).

---

