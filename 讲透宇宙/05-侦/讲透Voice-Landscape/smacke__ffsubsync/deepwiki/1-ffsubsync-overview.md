<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 1 FFSubSync Overview · fetched 2026-12-09 -->

# FFSubSync Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [requirements.txt](requirements.txt)
- [web/package.json](web/package.json)

</details>



FFSubSync is an automatic subtitle synchronization tool designed to align out-of-sync subtitles with the correct timing of their corresponding video or audio. This overview page introduces the repository’s purpose, key capabilities, and high-level architecture to provide a foundational understanding of the system. More detailed technical topics are covered in dedicated child pages referenced herein.

---

## Purpose and Problem Statement

Subtitles often become out-of-sync from their video sources due to framerate mismatches, edits in the video (like removed intros or credits), or differing subtitle versions. Manually fixing these issues is tedious and error-prone. FFSubSync solves this by automatically detecting the correct timing offset and adjusting subtitles accordingly, ensuring speech and subtitle text align accurately without manual intervention.

The tool is **language-agnostic**, relying solely on speech presence patterns rather than audio recognition or language processing, allowing it to work universally regardless of subtitle language.

Sources: [README.md:14-19]()

---

## Key Features

- **Language-Agnostic Sync**  
  Relies on speech activity patterns, not language-dependent ASR, enabling broad applicability.

- **Multiple Reference Inputs**  
  Accepts video/audio files or correctly synced subtitle files as references, including local and remote URLs.

- **Diverse Subtitle Format Support**  
  Handles formats such as SRT, ASS/SSA, WebVTT, and MicroDVD, including embedded fonts and metadata.

- **Multiple Voice Activity Detectors**  
  Supports WebRTC VAD (default), Auditok, Silero VAD (Torch-based), plus fused modes combining detectors for robust speech detection.

- **Framerate Correction**  
  Automatically detects and corrects framerate differences between video and subtitles using golden-section search optimization.

- **Efficient Processing**  
  Typically completes synchronization in under 30 seconds for average-length videos; supports multi-segment sampling and parallelization for large/remote files.

- **Flexible CLI and GUI**  
  Comes with a command-line interface usable via `ffs`, `subsync`, or `ffsubsync` commands, plus an optional GUI for Windows/macOS.

- **Browser Version**  
  A fully client-side sync tool running in-browser via WebAssembly, requiring no install and preserving privacy by keeping all data local.

- **Docker Image**  
  For easy deployment and use in containerized environments.

Sources: [README.md:14-15](), [README.md:32-147](), [HISTORY.rst:10-20]()

---

## How FFSubSync Works (High Level)

The synchronization workflow can be summarized as follows:

```mermaid
flowchart TD
  subgraph Speech_Detection
    A["Discretize audio/video & subtitles into 10ms windows"] --> B["Detect speech presence per window"]
    B --> C["Generate binary speech activity patterns"]
  end
  
  subgraph Alignment
    C --> D["Cross-correlate speech patterns using FFT"]
    D --> E["Find offset & framerate ratio maximizing alignment score"]
    E --> F["Apply calculated offset and correction to subtitles"]
  end

  subgraph Optional_Postprocessing
    G["Post-process subtitles, e.g., merging cues, formatting"] -.-> F
  end
```

1. **Discretization:** Both reference (video/audio or synced subtitles) and unsynchronized subtitles are converted into a time-binned representation, typically 10ms per bin.

2. **Speech Detection:** Speech activity detection on audio is done by VAD algorithms, while subtitle speech activity is inferred from cues present in each bin.

3. **Alignment:** The system computes the best temporal offset and framerate scaling factor that aligns the speech presence patterns using Fast Fourier Transform (FFT)–based algorithms for efficiency.

4. **Apply Correction:** The derived parameters are used to shift and scale the subtitle timings, producing synchronized subtitles.

Sources: [README.md:99-120]()

---

## System Architecture Overview

The FFSubSync core design uses a modular, pipeline-style architecture with components implementing transformer-like interfaces (`fit()`, `transform()`). These allow chaining processing steps for parsing, speech extraction, alignment, and subtitle shifting.

```mermaid
graph TD
  CLI["Command Line Interface (ffs, subsync, ffsubsync)"] --> Core["Sync Core Engine"]
  Core --> SubIO["Subtitle I/O (parsing & writing)"]
  Core --> SpeechEx["Speech Extraction & VAD"]
  Core --> Aligner["Alignment Engine (FFTAligner, MaxScoreAligner)"]
  Core --> PostProc["Subtitle Post-Processing"]

  SubIO --> Parser["GenericSubtitleParser (pysubs2)"]
  SpeechEx --> VAD["VAD modules (WebRTC, Auditok, Silero)"]
  Aligner --> GoldenSection["Golden Section Search for Framerate Ratio"]
  PostProc --> Shifter["SubtitleShifter"]
```

### Data Flow Pipeline

```mermaid
flowchart LR
  VideoOrSubtitleRef["Reference: Video/Audio or Correctly Synced Subtitle"] --> ExtractSpeechRef["Extract Reference Speech Pattern"]
  UnsyncedSubs["Input: Unsynchronized Subtitle"] --> ExtractSpeechUnsynced["Extract Subtitle Speech Pattern"]

  ExtractSpeechRef --> Align["FFT-based Alignment Algorithm"]
  ExtractSpeechUnsynced --> Align

  Align --> Offset["Calculate Optimal Offset & Framerate Correction"]
  Offset --> Apply["Apply Offset & Framerate Correction to Subtitles"]
  Apply --> OutputSubs["Output Synchronized Subtitles"]
```

Sources: [README.md:14-19](), [README.md:99-145]()

---

## Common Usage Scenarios

| Scenario                          | Command Example                                              | Description                                         |
|----------------------------------|--------------------------------------------------------------|-----------------------------------------------------|
| Basic sync with video reference  | `ffs video.mp4 -i unsynced.srt -o synced.srt`                 | Sync subtitles using video/audio as the reference.  |
| Sync using synced subtitles       | `ffsubsync reference.srt -i unsynced.srt -o synced.srt`       | Use another subtitle file as timing reference.       |
| Sync remote video/audio/reference | `ffs "https://example.com/video.mp4" -i unsynced.srt -o synced.srt` | Sync using remote URL references.                    |
| Use multi-segment sync for long references | `ffs video.mp4 -i unsynced.srt --multi-segment-sync`        | Sample multiple short segments for better coverage. |
| Extract remote audio first for flaky connections | `ffs https://example.com/video.mp4 -i unsynced.srt --extract-audio-first` | Download audio before syncing to improve stability. |

If `-i` input options are omitted, FFSubSync will auto-detect subtitles adjacent to the reference files, syncing each found.

Sources: [README.md:60-89](), [README.md:104-132]()

---

## Command Line Interface (CLI) Highlights

FFSubSync exposes a consistent CLI interface with three interchangeable command entry points: `ffs`, `subsync`, and `ffsubsync`. Key options include:

| Option                          | Description                                                                    |
|--------------------------------|--------------------------------------------------------------------------------|
| `-i, --input`                  | Subtitle file to synchronize                                                  |
| `-o, --output`                 | Output destination for synchronized subtitles; defaults to stdout             |
| `--reference`                  | Reference video/audio or subtitle file (local path or URL)                    |
| `--vad`                       | Voice Activity Detection method (`webrtc`, `auditok`, `silero`, `fused`)       |
| `--max-duration-seconds`      | Limit reference processing duration (useful for long or remote files)         |
| `--extract-audio-first`       | Extract remote audio locally first to improve reliability                      |
| `--multi-segment-sync`        | Enable sampled segments sync for efficiency and robustness                    |
| `--segment-count`              | Number of segments to sample in multi-segment sync (default is 8)             |
| `--skip-intro-outro`          | Skip first 30s and last 60s segments in multi-segment sync                     |
| `--parallel-workers`          | Number of parallel workers for segment processing                             |
| `--no-fix-framerate`          | Disable automatic framerate ratio correction                                  |
| `--gss`                      | Use golden section search to find best framerate ratio                        |
| `--overwrite-input`           | Overwrite input subtitles instead of creating new output                      |
| `--apply-offset-seconds`      | Apply extra fixed offset to synced subtitles                                  |

For a full list of supported CLI options and usage examples, see the child page: [Getting Started](#1.1).

Sources: [README.md:50-90]()

---

## Limitations and Usage Notes

FFSubSync works best when desync issues concentrate near the start or end of the video, such as missing intros or credits. It may struggle with videos that have significant mid-content editing or broken segments unmatched by subtitles.

Network stability affects syncing of remote files; options like `--extract-audio-first` and `--max-duration-seconds` help mitigate this. The multi-segment sync mode increases robustness over long or complex reference files.

---

## Child Pages

This overview serves as the high-level introduction. Detailed topic areas are covered in dedicated child pages:

- **[Getting Started](#1.1)** — Installation steps, dependencies, running your first sync, and details on CLI usage.
- **[Release History](#1.2)** — Evolution of features over time, summarizing major changes per release documented in HISTORY.rst.

For further technical architecture insights, see the [Core System Architecture](#2) and subsequent pages.

---

# Appendix: Terminology and Code Entity Mapping

The following diagrams bridge key natural-language concepts to core code entities for clarity.

```mermaid
graph LR
  "Natural Language Concept" --> "Codebase Component"
  "Speech Detection" --> "core.speech:VideoSpeechTransformer, SubtitleSpeechTransformer"
  "Voice Activity Detection" --> "core.vad:WebRTCVad, AuditokVad, SileroVad"
  "Subtitle Parsing" --> "subtitle.parser:GenericSubtitleParser"
  "Alignment Algorithm (FFT)" --> "core.aligner:FFTAligner, MaxScoreAligner"
  "Framerate Correction" --> "core.aligner:GoldenSectionSearch"
  "CLI Entry Points" --> "cli:main_subsync, main_ffs, main_ffsubsync"
```

```mermaid
graph TD
  CLI["CLI entrypoints (ffs, subsync, ffsubsync)"] --> Core["core.sync:SyncEngine"]
  Core --> Parse["subtitle.parser:GenericSubtitleParser"]
  Core --> SpeechExtract["core.speech:VideoSpeechTransformer"]
  Core --> Align["core.aligner:FFTAligner"]
  Align --> GSS["core.aligner:GoldenSectionSearch"]
  Core --> Shift["core.shift:SubtitleShifter"]
  CLI --> Output["subtitle.writer:SaveSyncedSubs"]
```

Sources: [README.md:14-19](), [README.md:99-145]()

---

**This page is part of a multi-page technical documentation set. Navigate to child pages for detailed instructions and architecture explanations.**

---

