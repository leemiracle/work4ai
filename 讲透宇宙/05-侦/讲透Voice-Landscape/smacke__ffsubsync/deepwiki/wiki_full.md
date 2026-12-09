# Page: FFSubSync Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [Dockerfile](Dockerfile)
- [docs/installation.rst](docs/installation.rst)
- [docs/library.rst](docs/library.rst)
- [docs/usage.rst](docs/usage.rst)
- [setup.py](setup.py)

</details>



This page details how to install `ffsubsync` and perform your first subtitle synchronization. It covers installation via `pip` and Docker, required dependencies, and basic command-line usage.

## Installation

`ffsubsync` is a Python package that relies on `ffmpeg` for audio extraction from video files [docs/installation.rst:4-5](). Therefore, installation involves two main steps: installing `ffmpeg` and then installing the `ffsubsync` Python package.

### Install `ffmpeg`

`ffmpeg` (and its companion `ffprobe`) must be available in your system's `PATH` for `ffsubsync` to process video or audio references [docs/installation.rst:9-11]().

*   **macOS (with Homebrew):**
    ```bash
    $ brew install ffmpeg
    ```
    [docs/installation.rst:15-17]()

*   **Debian/Ubuntu:**
    ```bash
    $ sudo apt install ffmpeg
    ```
    [docs/installation.rst:20-22]()

*   **Windows:** Ensure `ffmpeg` is on your system's `PATH`. If `ffmpeg` is installed in a non-standard location, you can specify its path using the `--ffmpeg-path` option [docs/installation.rst:24-26]().

Note that `ffmpeg` is only required when the reference is a video or audio file. If you are synchronizing against an already-correct subtitle file, `ffmpeg` is not needed [docs/installation.rst:29-33]().

Sources:
* [docs/installation.rst:4-33]()

### Install `ffsubsync`

`ffsubsync` is compatible with Python 3.6 and newer [docs/installation.rst:36]().

*   **From PyPI:**
    ```bash
    $ pip install ffsubsync
    ```
    [docs/installation.rst:40-42]()
    This installs the package and registers three equivalent console commands: `ffs`, `subsync`, and `ffsubsync` [docs/installation.rst:44-45]().

*   **From GitHub (bleeding edge):**
    ```bash
    $ pip install git+https://github.com/smacke/ffsubsync@latest
    ```
    [docs/installation.rst:50-52]()

#### Optional `torch` extra

The `silero` and `fused` voice-activity detectors (VADs) require `PyTorch`, which is not installed by default due to its size [docs/installation.rst:55-57](). To enable these VADs, install `ffsubsync` with the `torch` extra:
```bash
$ pip install "ffsubsync[torch]"
```
[docs/installation.rst:61-63]()
Alternatively, you can install `torch` separately alongside a plain `ffsubsync` installation [docs/installation.rst:63-64](). The default WebRTC detector does not require `torch` [docs/installation.rst:64-65]().

Sources:
* [docs/installation.rst:36-65]()
* [setup.py:36-39]()

## Docker Installation

Prebuilt `ffsubsync` images are available on the GitHub Container Registry [docs/installation.rst:77-78]().

*   **Pull and Run:**
    ```bash
    $ docker pull ghcr.io/smacke/ffsubsync:latest
    $ docker run --rm -v "$PWD":/video ghcr.io/smacke/ffsubsync:latest \
        video.mp4 -i unsynchronized.srt -o synchronized.srt
    ```
    [docs/installation.rst:82-84]()
    When running, mount the directory containing your video and subtitle files into the `/video` directory within the container [docs/installation.rst:86-87]().

*   **Build from Source:**
    You can also build the Docker image yourself from a checkout of the repository:
    ```bash
    $ docker build -t ffsubsync .
    ```
    [docs/installation.rst:87-88]()
    To pin a specific released version during the build, use the `--build-arg FFSUBSYNC_VERSION` option:
    ```bash
    $ docker build -t ffsubsync --build-arg FFSUBSYNC_VERSION=0.4.31 .
    ```
    [docs/installation.rst:88-90]()

### Docker Image Build Process

The `Dockerfile` defines a multi-stage build process [Dockerfile:1-45]().

#### Docker Build Stages
```mermaid
graph TD
    A[base] --> B[builder]
    B --> C[runtime]

    subgraph "base Stage"
        A_py[Python 3.14-slim] --> A_apt[apt-get update & install ffmpeg]
    end

    subgraph "builder Stage"
        B_from[FROM base] --> B_apt[apt-get update & install build-essential, git, python3-dev]
        B_venv[Create Python venv at /opt/venv] --> B_pip_upgrade[pip install --upgrade pip setuptools wheel]
        B_copy[COPY . .] --> B_pip_install[pip install ffsubsync]
        B_version[ffs --version]
    end

    subgraph "runtime Stage"
        C_from[FROM base] --> C_copy[COPY --from=builder /opt/venv /opt/venv]
        C_workdir[WORKDIR /video] --> C_entrypoint[ENTRYPOINT ["ffs"]]
    end
```
**Diagram: Docker Build Stages**

The `base` stage initializes a `python:3.14-slim` image and installs `ffmpeg` [Dockerfile:1-10](). The `builder` stage, starting from `base`, installs build dependencies, creates a Python virtual environment, and installs `ffsubsync` [Dockerfile:12-34](). The `runtime` stage, also starting from `base`, copies the virtual environment from the `builder` stage, sets the working directory to `/video`, and defines `ffs` as the entrypoint [Dockerfile:36-45]().

The `.dockerignore` file specifies files and directories to exclude from the Docker build context, ensuring only necessary files are copied [.dockerignore:1-18]().

Sources:
* [docs/installation.rst:77-90]()
* [Dockerfile:1-45]()
* [.dockerignore:1-18]()

## First Synchronization Run

`ffsubsync` takes a **reference** (correctly timed) and an **input subtitle** (mistimed), then outputs a new, shifted subtitle [docs/usage.rst:4-6](). The commands `ffs`, `subsync`, and `ffsubsync` are interchangeable entry points [docs/usage.rst:6-7]().

### Sync against a video

This is the most common scenario: you have a video and an out-of-sync subtitle file [docs/usage.rst:10-11]().
```bash
$ ffs video.mp4 -i unsynchronized.srt -o synchronized.srt
```
[docs/usage.rst:14-16]()
`ffsubsync` extracts audio from `video.mp4`, performs voice-activity detection to identify speech intervals, and calculates the optimal offset to align the input subtitle's timings with the detected speech [docs/usage.rst:18-21]().

### Sync against another subtitle

If you have a correctly timed subtitle (e.g., in another language) and an out-of-sync subtitle in your language, you can use the correct subtitle as the reference [docs/usage.rst:25-28]().
```bash
$ ffs reference.srt -i unsynchronized.srt -o synchronized.srt
```
[docs/usage.rst:30-32]()
When the reference is a subtitle file (e.g., `.srt`, `.ass`, `.ssa`, `.sub`), `ffsubsync` skips audio extraction and derives speech information directly from the reference subtitle's timings [docs/usage.rst:34-37](). This process is significantly faster, often completing in under a second [docs/usage.rst:37-38]().

### Let `ffsubsync` find the input for you

If the `-i` option is omitted, `ffsubsync` will search for subtitle files in the same directory as the reference that share its name [docs/usage.rst:43-45]().
```bash
$ ffs video.mp4
```
[docs/usage.rst:48-50]()
For `video.mp4`, it might pick up `video.srt` and `video.en.srt`. The synced results are written to new files like `video.synced.srt`, leaving the originals untouched [docs/usage.rst:50-53](). Previously generated `*.synced.srt` files are skipped on subsequent runs [docs/usage.rst:53-54](). To overwrite the original files, use `--overwrite-input` [docs/usage.rst:54-55](). This auto-detection feature is local-only and does not apply to piped input or remote references [docs/usage.rst:57-58]().

### Reading and writing standard streams

`ffsubsync` defaults to reading from `stdin` for input (`-i`) and writing to `stdout` for output (`-o`), allowing it to be used effectively in shell pipelines [docs/usage.rst:61-63]().
```bash
$ cat unsynchronized.srt | ffs video.mp4 > synchronized.srt
```
[docs/usage.rst:66-68]()
Progress and log messages are directed to `stderr` to prevent corruption of piped subtitle output [docs/usage.rst:70-71]().

### Remote references

The reference can be a remote URL that `ffmpeg` can read (for video/audio) or a remote subtitle file [docs/usage.rst:75-77]().
```bash
$ ffs "https://example.com/video.mp4" -i unsynchronized.srt -o synchronized.srt
$ ffs "https://example.com/reference.srt" -i unsynchronized.srt -o synchronized.srt
```
[docs/usage.rst:80-82]()
Supported protocols include `http(s)://`, `rtmp://`, `rtsp://`, and `ftp://` [docs/usage.rst:84](). Processing streams the reference over the network, so reliability depends on the connection [docs/usage.rst:85-86](). Options like `--max-duration-seconds`, `--extract-audio-first`, and `--multi-segment-sync` can be used for large or unreliable sources [docs/usage.rst:86-88]().

### Output and Programmatic Use

Upon successful synchronization, `ffsubsync` writes the shifted subtitle and reports the offset (and framerate scale factor, if adjusted) to `stderr` [docs/usage.rst:92-94]().

For programmatic use within Python, the `ffsubsync.run` function is available [docs/library.rst:4-5](). It accepts an `argparse.Namespace` object, which can be created using `ffsubsync.ffsubsync.make_parser` [docs/library.rst:5-6]().

#### `ffsubsync.run` Usage
```mermaid
graph TD
    A["User/Script"] --> B["Call ffsubsync.ffsubsync.make_parser()"]
    B --> C["Parse arguments into argparse.Namespace"]
    C --> D["Call ffsubsync.run(args, progress_handler=...)"]
    D --> E["Returns dict: {sync_was_successful, offset_seconds, framerate_scale_factor}"]
```
**Diagram: Programmatic Flow with `ffsubsync.run`**

Example Python code:
```python
import ffsubsync
from ffsubsync.ffsubsync import make_parser

args = make_parser().parse_args(["ref.mkv", "-i", "in.srt", "-o", "out.srt"])
result = ffsubsync.run(args)

print(result["sync_was_successful"])
print(result["offset_seconds"], result["framerate_scale_factor"])
```
[docs/library.rst:10-17]()
The `run` function returns a dictionary containing `retval`, `sync_was_successful`, `offset_seconds`, and `framerate_scale_factor` [docs/library.rst:19-20]().

#### Progress Reporting

A `progress_handler` can be passed to `ffsubsync.run` to receive updates during audio decoding [docs/library.rst:24-25](). The handler is called with a `ffsubsync.ProgressInfo` object [docs/library.rst:26-27]().

Example `progress_handler`:
```python
import ffsubsync
from ffsubsync.ffsubsync import make_parser

def on_progress(info: ffsubsync.ProgressInfo) -> None:
    # info.processed_seconds / info.total_seconds (total may be None);
    # info.fraction is a 0.0-1.0 ratio (None when the total is unknown).
    if info.fraction is not None:
        print(f"{info.fraction:.0%}")

args = make_parser().parse_args(["ref.mkv", "-i", "in.srt", "-o", "out.srt"])
result = ffsubsync.run(args, progress_handler=on_progress)
```
[docs/library.rst:33-43]()
The `ProgressInfo` object provides `processed_seconds`, `total_seconds`, and `fraction` [docs/library.rst:35-36](). This handler is only invoked for video/audio reference paths, as subtitle-reference processing is nearly instantaneous [docs/library.rst:45-46](). Exceptions within the handler are logged and swallowed to prevent sync abortion [docs/library.rst:46-47]().

Sources:
* [docs/usage.rst:4-94]()
* [docs/library.rst:4-47]()

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [requirements.txt](requirements.txt)

</details>



This page summarizes the feature evolution of `ffsubsync` across its various releases, as documented in `HISTORY.rst` [HISTORY.rst:1-293](). It provides an overview of significant additions, improvements, and bug fixes, offering insights into the project's development trajectory and the introduction of key functionalities.

## Major Releases and Feature Milestones

The `ffsubsync` project has seen continuous development, with several releases introducing significant features that enhance its capabilities and usability.

### Version 0.5.1 (2026-07-23)

This release focused on dependency management and web integration.
*   `faust-cchardet` became a required dependency, indicating its stability and cross-platform compatibility [HISTORY.rst:6-6]().
*   A WebAssembly-powered website was launched, enabling in-browser subtitle synchronization [HISTORY.rst:7-7]().

### Version 0.5.0 (2026-06-16)

Version 0.5.0 was a substantial release, introducing numerous features for automation, flexibility, and robustness.

#### Input and Output Enhancements
*   **Automatic Input Subtitle Detection**: The tool gained the ability to auto-detect input subtitles from the reference's name when the `-i` option is omitted, generating `<name>.synced.srt` files or overwriting in place with `--overwrite-input` [HISTORY.rst:11-12]().
*   **Remote URL References**: Support was added for remote URLs as references for both video/audio and subtitles [HISTORY.rst:13-13]().
*   **Audio Extraction**: The `--extract-audio-first` option was introduced to copy a remote reference's audio locally before syncing, improving performance for remote sources [HISTORY.rst:14-14]().
*   **Max Duration**: Users can now cap the processed reference duration using `--max-duration-seconds` [HISTORY.rst:15-15]().

#### Voice Activity Detection (VAD) Improvements
*   **Fused VAD**: A new `--vad=fused` option combines `webrtc` and `silero` VAD methods, with `silero`/`torch` remaining optional dependencies [HISTORY.rst:16-17]().

#### Alignment and Quality Control
*   **Multi-Segment Sync**: The `--multi-segment-sync` feature, along with `--segment-count`, `--skip-intro-outro`, and `--parallel-workers`, allows for alignment using a sparse, sampled reference signal while preserving framerate-ratio correction [HISTORY.rst:18-19]().
*   **Quality Gates**: A `--skip-sync-on-low-quality` safety net was added, using `--min-score`, `--quality-max-offset-seconds`, and `--max-framerate-deviation` to prevent writing untrustworthy alignments [HISTORY.rst:20-21]().
*   **PGS Subtitle Streams**: `ffsubsync` can now use PGS subtitle streams as a reference, with automatic detection via `--pgs-ref-stream` [HISTORY.rst:22-22]().
*   **Non-Dialogue Cue Recognition**: Improved recognition of non-dialogue cues (music symbols, markup-wrapped cues, CJK brackets) when building the speech signal [HISTORY.rst:23-23]().
*   **FFT Aligner Guard**: The FFT aligner was guarded against empty speech input to prevent errors [HISTORY.rst:24-24]().

#### Usability and Infrastructure
*   **Progress Handler Callback**: A `progress_handler` callback was added to expose synchronization progress [HISTORY.rst:25-25]().
*   **Embedded Subtitle Extraction**: All embedded subtitles can now be extracted in a single `ffmpeg` pass [HISTORY.rst:26-26]().
*   **Dockerfile**: A Dockerfile was added for containerized execution [HISTORY.rst:27-27]().

#### Diagram: 0.5.0 Feature Overview
```mermaid
graph TD
    subgraph "Input Processing"
        A[("Input Subtitles (Local/Remote)")] --> B{{"Auto-Detect Input Subtitles"}}
        C[("Reference (Video/Audio/PGS Stream)")] --> D{{"Remote URL Support"}}
        D --> E{{"--extract-audio-first"}}
        C --> F{{"--max-duration-seconds"}}
        C --> G{{"--pgs-ref-stream"}}
    end

    subgraph "Speech Detection & Signal Generation"
        H{{"VAD Selection"}} --> I{{"--vad=fused (webrtc + silero)"}}
        J{{"Subtitle Text"}} --> K{{"Recognize Non-Dialogue Cues"}}
        L{{"Embedded Subtitles"}} --> M{{"Extract All in Single Pass"}}
    end

    subgraph "Alignment Core"
        N{{"FFT Aligner"}} --> O{{"Guard Against Empty Speech"}}
        P{{"Multi-Segment Sync"}} --> Q{{"--segment-count"}}
        P --> R{{"--skip-intro-outro"}}
        P --> S{{"--parallel-workers"}}
    end

    subgraph "Quality Control & Output"
        T{{"Alignment Result"}} --> U{{"--skip-sync-on-low-quality"}}
        U --> V{{"--min-score"}}
        U --> W{{"--quality-max-offset-seconds"}}
        U --> X{{"--max-framerate-deviation"}}
        Y{{"Output Subtitles"}} --> Z{{"<name>.synced.srt"}}
        Z --> AA{{"--overwrite-input"}}
    end

    subgraph "Developer & User Experience"
        BB{{"Progress Reporting"}} --> CC{{"progress_handler callback"}}
        DD{{"Deployment"}} --> EE{{"Dockerfile"}}
    end

    B --> H
    K --> H
    M --> H
    H --> N
    N --> P
    P --> T
    T --> Y
```
Sources: [HISTORY.rst:11-27]()

### Version 0.4.32 (2026-05-24)
*   Standardized `webrtcvad-wheels` usage across all platforms, removing a runtime `setuptools` dependency [HISTORY.rst:28-28]().

### Version 0.4.31 (2025-11-23)
*   Added support for Python 3.14 [HISTORY.rst:30-30]().

### Version 0.4.30 (2025-09-01)
*   Removed `faust-cchardent` dependency on Python 3.13 [HISTORY.rst:32-32]().

### Version 0.4.29 (2025-02-18)
*   Removed `six` dependency [HISTORY.rst:34-34]().

### Version 0.4.28 (2025-02-16)
*   Added support for Python 3.13 [HISTORY.rst:36-36]().

### Version 0.4.27 (2024-12-23)
*   Added support for WebVTT format [HISTORY.rst:47-47]().
*   Made `setuptools` an explicit requirement for improved Python 3.12+ support [HISTORY.rst:48-48]().

### Version 0.4.26 (2024-10-15)
*   Improved progress reporting for multiple syncs, even if some alignments fail [HISTORY.rst:51-51]().
*   Allowed specifying `ffmpeg` executable path via `--ffmpeg-path` [HISTORY.rst:52-52]().
*   Updated for Python 3.12 compatibility [HISTORY.rst:53-53]().
*   Prevented reporting successful syncs if the best score is negative [HISTORY.rst:54-54]().
*   Enabled Audio Sync for the audio extraction process [HISTORY.rst:55-55]().

### Version 0.4.25 (2023-03-26)
*   Replaced `cchardet` with `faust-cchardet` [HISTORY.rst:60-60]().

### Version 0.4.23 (2023-01-17)
*   Bugfix for `waitpid` on Windows [HISTORY.rst:64-64]().

### Version 0.4.22 (2022-12-31)
*   Miscellaneous maintenance and compatibility fixes [HISTORY.rst:68-68]().

### Version 0.4.19 (2022-01-07)
*   Code formatted with Black and `future_annotations` dependency removed [HISTORY.rst:72-72]().

### Version 0.4.18 (2021-11-07)
*   Allowed `--apply-offset-seconds` when only subtitles are specified [HISTORY.rst:76-76]().
*   Made golden section search over scale factors option (`--gss`) available from help [HISTORY.rst:77-77]().
*   Used `-inf` as objective for invalid offsets [HISTORY.rst:78-78]().

### Version 0.4.17 (2021-10-03)
*   Prevented log file removal if `--log-dir-path` is explicitly requested [HISTORY.rst:81-81]().
*   Added `--suppress-output-if-offset-less-than` argument to suppress output for small syncs [HISTORY.rst:82-82]().

### Version 0.4.16 (2021-07-22)
*   Fixed validation bugs preventing certain uncommon command-line options [HISTORY.rst:86-86]().

### Version 0.4.15 (2021-05-25)
*   Made `typing_extensions` a requirement [HISTORY.rst:91-91]().

### Version 0.4.14 (2021-05-10)
*   Hotfix for `pysubs2` on Python 3.6 [HISTORY.rst:95-95]().

### Version 0.4.13 (2021-05-10)
*   Supported SSA embedded fonts using new `pysubs2` 'opaque_fonts' metadata [HISTORY.rst:99-99]().
*   Set minimum required `pysubs2` version to 1.2.0 [HISTORY.rst:100-100]().

### Version 0.4.12 (2021-04-13)
*   Pinned `auditok` to 0.1.5 to avoid API-breaking changes [HISTORY.rst:104-104](). This is reflected in `requirements.txt` [requirements.txt:1-1]().

### Version 0.4.11 (2021-01-29)
*   **Misc sync improvements**:
    *   `webrtcvad` now uses '0' as the non-speech label instead of 0.5 [HISTORY.rst:109-109]().
    *   Allowed specifying the VAD non-speech label via `--non-speech-label` [HISTORY.rst:110-110]().
    *   Disabled framerate ratio inference based on first/last speech frames for non-subtitle speech detection [HISTORY.rst:111-112]().

### Version 0.4.10 (2021-01-18)
This release included significant contributions from @alucryd.
*   **ASS Styles**: Retained ASS styles during synchronization [HISTORY.rst:116-116]().
*   **Multiple Subtitle Sync**: Supported syncing several subtitles against the same reference via `--overwrite-input` [HISTORY.rst:117-117]().
*   **Post-processing Offset**: Added `--apply-offset-seconds` post-process option to shift alignment by a pre-specified amount [HISTORY.rst:118-118]().
*   **Metadata Filtering**: Filtered out metadata in subtitles when extracting speech [HISTORY.rst:119-119]().
*   **Experimental Golden Section Search**: Added experimental `--golden-section-search` over framerate ratio (off by default) [HISTORY.rst:120-120]().
*   **Framerate Ratio Inference**: Improved sync by inferring framerate ratio based on relative duration of synced vs. unsynced content [HISTORY.rst:121-121]().

#### Diagram: 0.4.10 Alignment Enhancements
```mermaid
graph TD
    subgraph "Input Subtitles"
        A[("Subtitle File (e.g., ASS)")] --> B{{"Retain ASS Styles"}}
        C[("Multiple Subtitle Files")] --> D{{"--overwrite-input"}}
    end

    subgraph "Speech Extraction"
        E{{"Subtitle Content"}} --> F{{"Filter Metadata"}}
    end

    subgraph "Alignment Process"
        G{{"Initial Alignment"}} --> H{{"Infer Framerate Ratio"}}
        H --> I{{"Experimental --golden-section-search"}}
    end

    subgraph "Post-Processing"
        J{{"Aligned Subtitles"}} --> K{{"--apply-offset-seconds"}}
    end

    B --> G
    D --> G
    F --> G
    I --> J
```
Sources: [HISTORY.rst:116-121]()

### Version 0.4.9 (2020-10-11)
*   Set default max offset seconds to 60 and enforced it during alignment [HISTORY.rst:125-126]().
*   Added experimental section for using golden section search to find framerate ratio [HISTORY.rst:127-127]().
*   Restored ability to read stdin and write stdout after a buggy permissions check [HISTORY.rst:128-128]().
*   Fixed mistaken suppression of exceptions during syncing [HISTORY.rst:129-129]().

### Version 0.4.8 (2020-09-22)
*   Used `webrtcvad-wheels` on Windows to eliminate compiler dependency [HISTORY.rst:132-132]().

### Version 0.4.7 (2020-09-05)
*   Miscellaneous bugfixes and stability improvements [HISTORY.rst:136-136]().

### Version 0.4.6 (2020-06-10)
*   Bugfix for writing subtitles to stdout [HISTORY.rst:140-140]().

### Version 0.4.5 (2020-06-09)
*   Allowed MicroDVD input format [HISTORY.rst:143-143]().
*   Used output extension to determine output format [HISTORY.rst:144-144]().

### Version 0.4.4 (2020-06-08)
*   Used rich formatting for Python >= 3.6 [HISTORY.rst:148-148]().
*   Integrated `versioneer` for version management [HISTORY.rst:149-149]().

### Version 0.4.3 (2020-06-07)
*   Fixed regression where stdout was not used for default output [HISTORY.rst:153-153]().
*   Added ability to specify path to `ffmpeg` / `ffprobe` binaries [HISTORY.rst:154-154]().
*   Added `--overwrite-input` flag to overwrite the input / unsynced srt [HISTORY.rst:155-155]().

### Version 0.4.2 (2020-06-06)
*   Fixed Python 2 compatibility bug [HISTORY.rst:159-159]().

### Version 0.4.1 (2020-06-06)
*   Added `--reference-stream` option for selecting the stream / track from the video reference for speech detection [HISTORY.rst:163-163]().

### Version 0.4.0 (2020-06-02)
*   Removed dependency on `scikit-learn` [HISTORY.rst:167-167]().
*   Implemented PyInstaller / Gooey build process for a graphical application on MacOS and Windows [HISTORY.rst:168-169]().

### Version 0.3.7 (2020-05-11)
*   Fixed PyPI issues [HISTORY.rst:173-173]().

### Version 0.3.5 (2020-05-08)
*   Fixed a corner case bug that occurred when multiple sync attempts were scored the same [HISTORY.rst:177-177]().

### Version 0.3.4 (2020-03-20)
*   (Details not provided in the excerpt)

Sources: [HISTORY.rst:28-180]()

---

# Page: Core System Architecture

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

# Page: Speech Detection

# Speech Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference_types.rst](docs/reference_types.rst)
- [ffsubsync/ffmpeg_utils.py](ffsubsync/ffmpeg_utils.py)
- [ffsubsync/ffsubsync_gui.py](ffsubsync/ffsubsync_gui.py)
- [ffsubsync/golden_section_search.py](ffsubsync/golden_section_search.py)
- [ffsubsync/speech_transformers.py](ffsubsync/speech_transformers.py)
- [tests/test_vad_fused.py](tests/test_vad_fused.py)
- [tests/test_whisper.py](tests/test_whisper.py)

</details>



This page documents the speech detection system in FFSubSync, which is responsible for identifying when speech occurs in both video/audio files and subtitle files. This detection is a critical component of the synchronization process, as it generates the binary speech patterns that are subsequently aligned by the alignment algorithm. For information about the alignment process itself, see [Alignment Algorithm](#2.3).

## Purpose and Role in Synchronization

The speech detection system serves to convert both video audio and subtitle text into binary speech fingerprints - essentially time series data where each point indicates whether speech is occurring at that moment. These fingerprints are then compared to find the optimal synchronization offset between the video and subtitles.

```mermaid
flowchart TD
    subgraph "Speech Detection System"
        VideoInput["Video/Audio Input"] --> VideoTransformer["VideoSpeechTransformer"]
        VideoTransformer --> VAD["Voice Activity Detection (VAD)"]
        VAD --> BinaryVideoPattern["Binary Speech Pattern (Audio)"]
        
        SubtitleInput["Subtitle Input"] --> SubtitleTransformer["SubtitleSpeechTransformer"]
        SubtitleTransformer --> BinarySubPattern["Binary Speech Pattern (Subtitles)"]
        
        BinaryVideoPattern --> Alignment["Alignment Algorithm"]
        BinarySubPattern --> Alignment
    end
```

Sources: [ffsubsync/speech_transformers.py:228-440](), [README.md:100-113]()

## Reference Input Types

FFSubSync supports various types of reference inputs, each with its own method for extracting speech information. The choice of reference significantly impacts performance and accuracy. For details, see [Reference Input Types](#2.1.1).

```mermaid
graph TD
    A[Reference Input] --> B{Is it a media file (video/audio)?}
    B -- Yes --> C{Does it have embedded text subtitles?}
    C -- Yes --> D[Extract speech from embedded text subtitles]
    C -- No --> E{Is `--whisper-weights` specified?}
    E -- Yes --> F[Transcribe audio using Whisper]
    E -- No --> G{Is `--pgs-ref-stream` specified?}
    G -- Yes --> H[Extract speech from PGS image subtitles]
    G -- No --> I[Apply Voice Activity Detection (VAD) to audio]
    B -- No --> J{Is it a subtitle file (.srt, .ass, etc.)?}
    J -- Yes --> K[Extract speech from subtitle timings]
    J -- No --> L{Is it a serialized speech file (.npy, .npz)?}
    L -- Yes --> M[Load pre-computed speech signal]
    L -- No --> N[Error: Unknown reference type]

    D --> P[Speech Signal]
    F --> P
    H --> P
    I --> P
    K --> P
    M --> P
```
Sources: [docs/reference_types.rst:10-120]()

## Voice Activity Detection (VAD) Methods

When the reference is a media file and no embedded subtitles or Whisper transcription is used, FFSubSync employs Voice Activity Detection (VAD) to identify speech segments in the audio. Several VAD methods are available, each with different characteristics and trade-offs:

| VAD Method | Implementation | Characteristics | Use Case |
|------------|----------------|-----------------|----------|
| WebRTC VAD | `webrtcvad` library | Fast, conservative speech detection, good for clear audio. | Default option, `_make_webrtcvad_detector()` [ffsubsync/speech_transformers.py:158-187]() |
| Auditok | `auditok` library | Detects all audio activity, not just speech, useful for low-quality audio. | Alternative option, `_make_auditok_detector()` [ffsubsync/speech_transformers.py:104-155]() |
| Silero | PyTorch model | Neural network-based, high accuracy, advanced option for difficult audio. | Requires PyTorch, `_make_silero_detector()` [ffsubsync/speech_transformers.py:189-204]() |
| Fused | Combination of WebRTC and Silero | Combines multiple VADs for improved robustness. Strategies include `intersection`, `union`, and `weighted`. | `_make_fused_detector()` [ffsubsync/speech_transformers.py:206-225](), [tests/test_vad_fused.py:21-44]() |

The VAD method can be selected using the `--vad` command-line argument.

```mermaid
flowchart TD
    subgraph "VAD Implementation"
        AudioInput["Raw Audio"] --> VADSelector["VAD Selector (ffsubsync.speech_transformers._make_vad_detector)"]
        
        VADSelector -->|"vad=webrtc"| WebRTCVAD["_make_webrtcvad_detector()"]
        VADSelector -->|"vad=auditok"| AuditokVAD["_make_auditok_detector()"]
        VADSelector -->|"vad=silero"| SileroVAD["_make_silero_detector()"]
        VADSelector -->|"vad=fused*"| FusedVAD["_make_fused_detector()"]
        
        WebRTCVAD --> BinarySpeech["Binary Speech Pattern"]
        AuditokVAD --> BinarySpeech
        SileroVAD --> BinarySpeech
        FusedVAD --> BinarySpeech
    end
```

Sources: [ffsubsync/speech_transformers.py:79-225](), [tests/test_vad_fused.py:21-44]()

## Speech Transformer Components

FFSubSync uses the scikit-learn transformer pattern to implement speech detection components. Each transformer has `fit()` and `transform()` methods that enable them to be chained in a pipeline.

### VideoSpeechTransformer

The `VideoSpeechTransformer` handles extraction of speech patterns from video or audio files:

1. Uses FFmpeg to extract audio from the video file [ffsubsync/speech_transformers.py:377-437]()
2. Processes the audio stream in chunks [ffsubsync/speech_transformers.py:377-437]()
3. Applies the selected VAD method to identify speech segments [ffsubsync/speech_transformers.py:340-342]()
4. Produces a binary array indicating speech presence at each time step [ffsubsync/speech_transformers.py:340-342]()

```mermaid
classDiagram
    class TransformerMixin {
        +fit(X, y=None)
        +transform(X)
    }
    
    class VideoSpeechTransformer {
        +vad: str
        +sample_rate: int
        +frame_rate: int
        +_non_speech_label: float
        +start_seconds: int
        +ffmpeg_path: Optional[str]
        +ref_stream: Optional[str]
        +video_speech_results_: Optional[np.ndarray]
        +fit(fname: str)
        +transform()
        +try_fit_using_embedded_subs(fname: str)
    }
    
    TransformerMixin <|-- VideoSpeechTransformer
```

Sources: [ffsubsync/speech_transformers.py:228-440]()

### SubtitleSpeechTransformer

The `SubtitleSpeechTransformer` converts subtitle timing information into a binary speech pattern:

1. Takes a list of subtitle objects as input [ffsubsync/speech_transformers.py:490]()
2. Creates a time series where each subtitle's duration is marked as speech [ffsubsync/speech_transformers.py:492-500]()
3. Filters out metadata subtitles (e.g., credits, notes) to improve accuracy [ffsubsync/speech_transformers.py:443-467]()
4. Accounts for framerate adjustments via the `framerate_ratio` parameter [ffsubsync/speech_transformers.py:480]()

```mermaid
classDiagram
    class TransformerMixin {
        +fit(X, y=None)
        +transform(X)
    }
    
    class ComputeSpeechFrameBoundariesMixin {
        +start_frame_: Optional[int]
        +end_frame_: Optional[int]
        +num_frames: Optional[int]
        +fit_boundaries(speech_frames: np.ndarray)
    }
    
    class SubtitleSpeechTransformer {
        +sample_rate: int
        +start_seconds: int
        +framerate_ratio: float
        +subtitle_speech_results_: Optional[np.ndarray]
        +max_time_: Optional[int]
        +fit(subs: List[GenericSubtitle])
        +transform()
    }
    
    TransformerMixin <|-- SubtitleSpeechTransformer
    ComputeSpeechFrameBoundariesMixin <|-- SubtitleSpeechTransformer
```

Sources: [ffsubsync/speech_transformers.py:470-508]()

### WhisperSpeechTransformer

The `WhisperSpeechTransformer` leverages `ffmpeg`'s `whisper` filter to transcribe audio and extract speech timings. This is particularly useful when no existing subtitles are available.

1. Requires `ffmpeg` compiled with `--enable-whisper` [ffsubsync/speech_transformers.py:510-511](), [tests/test_whisper.py:158-164]()
2. Uses a `whisper.cpp` GGML model for transcription [ffsubsync/speech_transformers.py:510-511](), [tests/test_whisper.py:151-155]()
3. Infers language from the model path or uses a specified language [ffsubsync/speech_transformers.py:510-511](), [tests/test_whisper.py:36-48]()
4. Outputs an SRT file from which speech timings are extracted [ffsubsync/speech_transformers.py:510-511](), [tests/test_whisper.py:186-188]()

```mermaid
classDiagram
    class TransformerMixin {
        +fit(X, y=None)
        +transform(X)
    }
    
    class WhisperSpeechTransformer {
        +model_path: str
        +language: Optional[str]
        +vad_model_path: Optional[str]
        +extra_opts: Optional[str]
        +ffmpeg_path: Optional[str]
        +whisper_speech_results_: Optional[np.ndarray]
        +fit(fname: str)
        +transform()
    }
    
    TransformerMixin <|-- WhisperSpeechTransformer
```

Sources: [ffsubsync/speech_transformers.py:510-511](), [tests/test_whisper.py:10-16]()

## Speech Detection Process

The speech detection process follows these steps:

1.  **Extract Audio**: For video files, extract the audio stream using FFmpeg.
2.  **Apply VAD or Transcription**: Process the audio using one of the VAD methods or Whisper transcription to identify speech segments.
3.  **Process Subtitles**: Convert subtitle timing information into a binary speech pattern.
4.  **Generate Fingerprints**: Produce binary arrays where 1 indicates speech and a lower value (default 0.0) indicates non-speech.
5.  **Optional Framerate Adjustment**: Apply framerate correction if needed.

```mermaid
flowchart TB
    subgraph "Speech Detection Process"
        Video["Video File"] --> FFmpeg["FFmpeg Audio Extraction"]
        FFmpeg --> AudioStream["Raw Audio Stream"]
        AudioStream --> VAD_or_Whisper["VAD or Whisper Transcription"]
        VAD_or_Whisper --> VideoSpeech["Video Speech Pattern"]
        
        Subtitles["Subtitle File"] --> Parser["Subtitle Parser"]
        Parser --> SubtitleList["List of GenericSubtitle Objects"]
        SubtitleList --> SubtitleSpeech["Subtitle Speech Pattern"]
        
        VideoSpeech --> Alignment["Alignment Algorithm"]
        SubtitleSpeech --> Alignment
    end
```

Sources: [ffsubsync/speech_transformers.py:34-76](), [README.md:100-113]()

## Implementation Details

### VAD Implementations

Each VAD method is implemented as a function that returns a detector function:

1.  **WebRTC VAD**: Uses the WebRTC Voice Activity Detector with aggressiveness mode 3 (most aggressive).
    ```python
    def _make_webrtcvad_detector(sample_rate, frame_rate, non_speech_label):
        # Initialize WebRTC VAD and return detector function
    ```
    Sources: [ffsubsync/speech_transformers.py:158-187]()

2.  **Auditok VAD**: Uses the Auditok audio detection library.
    ```python
    def _make_auditok_detector(sample_rate, frame_rate, non_speech_label):
        # Initialize Auditok detector and return detector function
    ```
    Sources: [ffsubsync/speech_transformers.py:104-155]()

3.  **Silero VAD**: Uses a pre-trained PyTorch model from the Silero project.
    ```python
    def _make_silero_detector(sample_rate, frame_rate, non_speech_label):
        # Load Silero model and return detector function
    ```
    Sources: [ffsubsync/speech_transformers.py:189-204]()

4.  **Fused VAD**: Combines WebRTC and Silero VADs using different strategies (intersection, union, weighted).
    ```python
    def _make_fused_detector(sample_rate, frame_rate, non_speech_label, strategy="weighted"):
        # Combines WebRTC and Silero detectors
    ```
    Sources: [ffsubsync/speech_transformers.py:206-225]()

### Embedded Subtitle Detection

The `VideoSpeechTransformer` can also use embedded subtitles from a video file as the speech reference:

1.  Checks for subtitle streams in the video file using FFmpeg [ffsubsync/speech_transformers.py:253-302]().
2.  Extracts subtitles from the stream and processes them with `SubtitleSpeechTransformer` [ffsubsync/speech_transformers.py:286-299]().
3.  Uses the resulting binary pattern as the speech reference.
4.  Activated with `vad=subs_then_webrtc`, `vad=subs_then_auditok`, or `vad=subs_then_silero` options [docs/reference_types.rst:25-34]().

This is useful when you want to synchronize external subtitles to match the timing of embedded subtitles.

Sources: [ffsubsync/speech_transformers.py:253-302]()

## Speech Transformer Pipeline

The speech transformers are combined in a pipeline inspired by scikit-learn. The `make_subtitle_speech_pipeline` function constructs a pipeline for processing subtitles, including parsing, scaling, and speech extraction.

```mermaid
flowchart LR
    subgraph "Subtitle Speech Pipeline (make_subtitle_speech_pipeline)"
        SubFile["Subtitle File"] --> Parser["make_subtitle_parser()"]
        Parser --> Scaler["SubtitleScaler"]
        Scaler --> SpeechTransformer["SubtitleSpeechTransformer"]
        SpeechTransformer --> BinaryPattern["Binary Speech Pattern"]
    end
    
    subgraph "Video Speech Pipeline"
        VideoFile["Video File"] --> VideoTransformer["VideoSpeechTransformer"]
        VideoTransformer --> VAD_or_Whisper["VAD or Whisper Transcription"]
        VAD_or_Whisper --> VideoBinaryPattern["Binary Speech Pattern"]
    end
```

Sources: [ffsubsync/speech_transformers.py:59-101]()

## Metadata Filtering

The speech detection system includes methods to filter out metadata subtitles (like credits or notes) to improve synchronization accuracy:

```python
def _is_metadata(content: str, is_beginning_or_end: bool) -> bool:
    # Determines if a subtitle is metadata rather than actual dialogue
```
This function, defined in `ffsubsync/speech_transformers.py`, helps avoid false positives from subtitles that don't correspond to actual speech.

Sources: [ffsubsync/speech_transformers.py:443-467]()

## Configuring Speech Detection

Speech detection can be configured using various command-line options. For details on these and other performance-related options, see [Multi-Segment and Performance Options](#2.1.2).

| Option | Description | Default |
|--------|-------------|---------|
| `--vad` | Voice activity detection algorithm (webrtc, auditok, silero, fused, subs_then_webrtc, etc.) | `webrtc` |
| `--start-seconds` | Start N seconds into the video for processing. | `0` |
| `--non-speech-label` | Value for non-speech segments (between 0 and 1). | `0.0` |
| `--reference-stream` | Which stream/track in the video file to use as reference. | `None` |
| `--whisper-weights` | Path to a `whisper.cpp` GGML model file for transcription. | `None` |
| `--language` | Language for Whisper transcription (e.g., `en`, `es`, `auto`). | `auto` (for multilingual models) |
| `--whisper-args` | Extra `key=value` options for the `ffmpeg` whisper filter. | `None` |
| `--pgs-ref-stream` | Use a PGS image subtitle track as reference. | `None` |

Sources: [ffsubsync/ffsubsync_gui.py:102-111](), [docs/reference_types.rst:10-120]()

## Performance Considerations

The speech detection process includes progress reporting and performance optimizations:

1.  Processes audio in chunks to minimize memory usage [ffsubsync/speech_transformers.py:377-437]().
2.  Uses `tqdm` for progress indication during lengthy processing [ffsubsync/speech_transformers.py:16]().
3.  Provides special VLC mode for integration with VLC media player.
4.  Outputs detailed logging information for troubleshooting [ffsubsync/speech_transformers.py:37-38]().

For more advanced performance options, such as sparse multi-segment sampling and parallel workers, refer to [Multi-Segment and Performance Options](#2.1.2).

Sources: [ffsubsync/speech_transformers.py:377-437]()

---

# Page: Reference Input Types

# Reference Input Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_embedded_subs.py](tests/test_embedded_subs.py)
- [tests/test_extract_audio.py](tests/test_extract_audio.py)
- [tests/test_pgs.py](tests/test_pgs.py)

</details>



This page details the various types of reference inputs that `ffsubsync` can process for speech detection. These inputs serve as the source material from which speech activity is extracted to synchronize subtitles. We will cover video/audio files, embedded text subtitles, PGS streams, Whisper transcriptions, serialized NumPy arrays, and remote URLs.

## Video and Audio Files

The primary reference input for `ffsubsync` is a video or audio file. The system uses `ffmpeg` to extract audio from video files or directly process audio files. This extracted audio is then passed through a Voice Activity Detection (VAD) pipeline to identify speech segments.

The `VideoSpeechTransformer` class [ffsubsync/speech_transformers.py:19-21]() is responsible for handling video and audio inputs. When `fit` is called on a video or audio file path, it orchestrates the audio extraction and VAD process.

```mermaid
graph TD
    A[Video/Audio File Path] --> B{Is Remote URL?};
    B -- Yes --> C[Extract Audio to Temp File];
    B -- No --> D[Use Local File Directly];
    C --> E[Audio File];
    D --> E;
    E --> F[VAD Pipeline];
    F --> G[Speech Activity Results];
```
**Figure 1: Video/Audio File Processing Flow**

Sources:
* [ffsubsync/speech_transformers.py:19-21]()
* [tests/test_extract_audio.py:12-21]()
* [tests/test_extract_audio.py:40-56]()
* [tests/test_extract_audio.py:85-101]()

### Remote URLs

`ffsubsync` can directly process video or audio files hosted at remote URLs. When a remote URL is provided as input, `ffsubsync` first downloads or streams the audio portion to a temporary local file. This temporary file is then used for speech detection, and subsequently removed.

The `_extract_audio_to_temp` method of `VideoSpeechTransformer` handles this process [tests/test_extract_audio.py:43-43](). It uses `ffmpeg` with the `-vn` (drop video) and `-acodec copy` (copy audio codec) options to efficiently extract the audio stream [tests/test_extract_audio.py:49-50]().

```mermaid
graph TD
    A[Remote URL] --> B{VideoSpeechTransformer._extract_audio_to_temp};
    B --> C[ffmpeg subprocess.call];
    C -- "-i URL -vn -acodec copy -t DURATION TEMP_FILE" --> D[Temporary Audio File];
    D --> E[VAD Pipeline];
    E --> F[Speech Activity Results];
    F --> G[Remove Temporary File];
```
**Figure 2: Remote URL Audio Extraction**

Sources:
* [tests/test_extract_audio.py:9]()
* [tests/test_extract_audio.py:43-43]()
* [tests/test_extract_audio.py:49-50]()
* [tests/test_extract_audio.py:85-101]()

## Embedded Text Subtitles

`ffsubsync` can extract speech timings directly from text-based subtitle streams embedded within a video file. This is often faster than performing VAD on the audio, as it leverages existing timing information.

The `VideoSpeechTransformer.try_fit_using_embedded_subs` method [tests/test_embedded_subs.py:131-131]() attempts to extract embedded subtitle streams. It uses `ffprobe` to enumerate available subtitle streams and `ffmpeg` to extract them as SRT format. The longest text-based subtitle stream is typically chosen [tests/test_embedded_subs.py:137-137]().

```mermaid
graph TD
    A[Video File Path] --> B{VideoSpeechTransformer.try_fit_using_embedded_subs};
    B --> C[ffprobe to list streams];
    C -- "index,codec_name" --> D{Filter for text subtitles};
    D --> E[ffmpeg to extract SRT];
    E -- "-map STREAM -f srt -" --> F[SRT Bytes];
    F --> G[SubtitleSpeechPipeline];
    G --> H[Speech Activity Results];
```
**Figure 3: Embedded Text Subtitle Extraction**

Sources:
* [tests/test_embedded_subs.py:19]()
* [tests/test_embedded_subs.py:72-75]()
* [tests/test_embedded_subs.py:89-93]()
* [tests/test_embedded_subs.py:131-131]()
* [tests/test_embedded_subs.py:137-137]()

## PGS Streams (Bitmap Subtitles)

PGS (Presentation Graphics Stream) subtitles are bitmap-based, meaning they are images rather than text. While `ffsubsync` cannot directly extract text from PGS streams, it can infer speech timings by detecting the presence of these subtitle images.

The `_get_pgs_timings_via_ffprobe` function [ffsubsync/speech_transformers.py:100-100]() uses `ffprobe` to analyze PGS streams. It looks for packets with `pts_time` (presentation timestamp) and `duration_time`, filtering out small packets (size <= 50) which are typically "clear events" rather than actual subtitle displays [tests/test_pgs.py:51-61]().

```mermaid
graph TD
    A[Video File Path] --> B{_get_pgs_timings_via_ffprobe};
    B --> C[ffprobe to list packets for PGS stream];
    C -- "pts_time, duration_time, size" --> D{Filter packets: size > 50, valid duration};
    D --> E[Calculate (start, end) timings];
    E --> F[Speech Activity Results];
```
**Figure 4: PGS Stream Timing Extraction**

Sources:
* [ffsubsync/speech_transformers.py:100-100]()
* [tests/test_pgs.py:16-27]()
* [tests/test_pgs.py:51-61]()
* [tests/test_pgs.py:65-74]()

## Whisper Transcription

`ffsubsync` can leverage transcriptions generated by OpenAI's Whisper model. If a Whisper transcription (e.g., in SRT format) is available, it can be used as a direct source of speech timings, bypassing the VAD process. This is particularly useful for languages where VAD might be less accurate or when high-quality transcriptions are already present.

The `SubtitleSpeechPipeline` [ffsubsync/speech_transformers.py:200-200]() is designed to process subtitle files (including those from Whisper) and convert them into speech activity results.

Sources:
* [ffsubsync/speech_transformers.py:200-200]()

## Serialized NumPy Arrays (`.npy`/`.npz`)

For advanced users or debugging, `ffsubsync` allows direct input of pre-computed speech activity arrays. These arrays are typically NumPy `.npy` or `.npz` files, representing the speech activity over time. This bypasses all audio extraction and VAD steps, directly feeding the alignment algorithm with speech data.

The `NumpySpeechTransformer` class [ffsubsync/speech_transformers.py:24-24]() is responsible for loading and processing these serialized NumPy arrays.

```mermaid
graph TD
    A[Numpy File Path (.npy/.npz)] --> B[NumpySpeechTransformer];
    B --> C[Load NumPy Array];
    C --> D[Speech Activity Results];
```
**Figure 5: Serialized NumPy Array Input**

Sources:
* [ffsubsync/speech_transformers.py:24-24]()

---

# Page: Multi-Segment and Performance Options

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

# Page: Subtitle Processing

# Subtitle Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/encoding.rst](docs/encoding.rst)
- [ffsubsync/generic_subtitles.py](ffsubsync/generic_subtitles.py)
- [ffsubsync/subtitle_parser.py](ffsubsync/subtitle_parser.py)
- [ffsubsync/subtitle_preprocessor.py](ffsubsync/subtitle_preprocessor.py)
- [ffsubsync/subtitle_transformers.py](ffsubsync/subtitle_transformers.py)

</details>



This page documents how FFSubSync handles subtitle files: parsing them from different formats, detecting character encodings, representing them internally via `GenericSubtitle` and `GenericSubtitlesFile`, and applying transformations or preprocessing steps as part of the synchronization pipeline. For information about speech detection from subtitles, see [Speech Detection](#2.1), and for details on how subtitles are aligned with reference audio, see [Alignment Algorithm](#2.3).

## Internal Subtitle Representation

FFSubSync uses a format-agnostic internal representation for subtitle data, enabling it to work with various subtitle formats while providing a unified interface for the synchronization pipeline.

```mermaid
classDiagram
    class "GenericSubtitle" {
        +start: timedelta
        +end: timedelta
        +inner: Subtitle or SSAEvent
        +content()
        +resolve_inner_timestamps()
        +merge_with()
        +wrap_inner_subtitle()
    }
    
    class "GenericSubtitlesFile" {
        +subs_: List[GenericSubtitle]
        +_sub_format: str
        +_encoding: str
        +_styles: Dict
        +offset()
        +write_file()
        +clone_props_for_subs()
    }
    
    class "SubsMixin" {
        +subs_: GenericSubtitlesFile
        +set_encoding()
    }
    
    "GenericSubtitlesFile" --> "GenericSubtitle" : "contains"
    "SubsMixin" --> "GenericSubtitlesFile" : "references"
```

Sources: [ffsubsync/generic_subtitles.py:17-81](), [ffsubsync/generic_subtitles.py:83-162](), [ffsubsync/generic_subtitles.py:164-170]()

### GenericSubtitle

The `GenericSubtitle` class serves as a wrapper around platform-specific subtitle objects [ffsubsync/generic_subtitles.py:17-81]():

- It can wrap both `srt.Subtitle` and `pysubs2.SSAEvent` objects [ffsubsync/generic_subtitles.py:73-80]().
- Provides uniform access to subtitle timing and content [ffsubsync/generic_subtitles.py:32-42]().
- Handles timestamp resolution to maintain consistent timing across formats [ffsubsync/generic_subtitles.py:44-56]().

Key properties and methods:
- `start` and `end`: Subtitle timing as Python `timedelta` objects [ffsubsync/generic_subtitles.py:18-20]().
- `content`: Property returning the text content of the subtitle [ffsubsync/generic_subtitles.py:33-42]().
- `resolve_inner_timestamps()`: Updates the inner subtitle object with current timing [ffsubsync/generic_subtitles.py:44-56]().
- `merge_with()`: Combines content from two subtitle cues [ffsubsync/generic_subtitles.py:58-69]().

Sources: [ffsubsync/generic_subtitles.py:17-81]()

### GenericSubtitlesFile

The `GenericSubtitlesFile` class manages a collection of subtitles and file metadata [ffsubsync/generic_subtitles.py:83-162]():

- Stores a list of `GenericSubtitle` objects [ffsubsync/generic_subtitles.py:91]().
- Maintains format (`_sub_format`) and encoding (`_encoding`) information [ffsubsync/generic_subtitles.py:92-93]().
- For SSA/ASS formats, preserves styles, fonts, and header info [ffsubsync/generic_subtitles.py:94-96]().
- Provides methods for subtitle manipulation and file output [ffsubsync/generic_subtitles.py:128-161]().

Key methods:
- `offset()`: Creates a new subtitle collection with an applied `timedelta` offset [ffsubsync/generic_subtitles.py:128-132]().
- `write_file()`: Serializes and writes subtitles to a file or stdout in the appropriate format [ffsubsync/generic_subtitles.py:134-161]().
- `clone_props_for_subs()`: Creates a new file wrapper sharing metadata with a modified list of subtitles [ffsubsync/generic_subtitles.py:112-122]().

Sources: [ffsubsync/generic_subtitles.py:83-162]()

## Subtitle Parsing and Encoding Detection

The parsing subsystem handles loading subtitle files, detecting character encodings, parsing format-specific syntaxes, and running initial preprocessing.

```mermaid
flowchart TD
    subgraph "Parsing Subsystem"
        SubFile["Raw Subtitle File / Stream"] --> EncodingDetection["GenericSubtitleParser.fit() encoding inference"]
        EncodingDetection --> FormatParsing["srt.parse() or pysubs2.SSAFile.from_string()"]
        FormatParsing --> Preprocessing["_preprocess_subs()"]
        Preprocessing --> InternalRep["GenericSubtitlesFile (subs_)"]
    end

    subgraph "Encodings & Libraries"
        Infer["--encoding infer"]
        CC["cchardet"]
        CN["charset_normalizer"]
        CD["chardet"]
        Infer --> CC
        CC -->|Fallback| CN
        CN -->|Fallback| CD
    end
    
    subgraph "Code Entities"
        GSP["GenericSubtitleParser"]
        MSP["make_subtitle_parser()"]
        PP["_preprocess_subs()"]
    end
    
    MSP --> GSP
    GSP --> EncodingDetection
    GSP --> FormatParsing
    PP --> Preprocessing
```

Sources: [ffsubsync/subtitle_parser.py:34-64](), [ffsubsync/subtitle_parser.py:67-156](), [ffsubsync/subtitle_parser.py:159-175](), [docs/encoding.rst:1-133]()

### Encoding Detection

Subtitle files in the wild frequently use legacy encodings. FFSubSync handles encoding detection automatically when `--encoding infer` is specified [docs/encoding.rst:12-18]():
- Consults up to three detectors in preference order: `cchardet`, `charset_normalizer`, and `chardet` [docs/encoding.rst:20-25]().
- Decodes bytes using Python's `errors="replace"` mode to prevent crashes on ambiguous files [docs/encoding.rst:31-33]().
- Supports explicit overrides via `--encoding` and separate output encoding control via `--output-encoding` [docs/encoding.rst:44-68]().

Sources: [ffsubsync/subtitle_parser.py:93-110](), [docs/encoding.rst:1-133]()

### Format-Specific Parsing

`GenericSubtitleParser` parses various subtitle formats into internal structures [ffsubsync/subtitle_parser.py:67-156]():
- **SRT**: Parsed using the `srt` library [ffsubsync/subtitle_parser.py:115-118]().
- **ASS / SSA / VTT / SUB**: Parsed using `pysubs2` [ffsubsync/subtitle_parser.py:119-120]().
- Preprocessing via `_preprocess_subs()` filters out cues prior to `start_seconds` and clips overly long subtitles [ffsubsync/subtitle_parser.py:34-64]().

Sources: [ffsubsync/subtitle_parser.py:34-156]()

## Subtitle Preprocessing

Before alignment or downstream use, subtitles can undergo advanced preprocessing to filter out non-dialogue elements and merge fragmented short cues [ffsubsync/subtitle_preprocessor.py:122-172]().

- **Non-Dialogue Filtering**: `is_non_dialogue()` detects music notes (`♪`, `♫`), sound effect brackets (`[music]`, `(applause)`), and pure punctuation [ffsubsync/subtitle_preprocessor.py:42-65]().
- **Short Subtitle Merging**: `merge_short_subtitles()` combines short cues or those separated by very brief gaps to improve alignment performance [ffsubsync/subtitle_preprocessor.py:68-120]().

Sources: [ffsubsync/subtitle_preprocessor.py:1-172]()

## Subtitle Transformations

FFSubSync includes several transformers adhering to the scikit-learn transformer pattern (`fit()` and `transform()`) for manipulating subtitle timing and merging streams [ffsubsync/subtitle_transformers.py:13-158]().

```mermaid
classDiagram
    class "TransformerMixin" {
        +fit()
        +transform()
    }
    
    class "SubsMixin" {
        +subs_: GenericSubtitlesFile
        +set_encoding()
    }
    
    class "SubtitleShifter" {
        +td_seconds: timedelta
        +fit()
        +transform()
    }
    
    class "VariableSubtitleShifter" {
        +offsets: List[timedelta]
        +fit()
        +transform()
    }
    
    class "SubtitleScaler" {
        +scale_factor: float
        +fit()
        +transform()
    }
    
    class "SubtitleMerger" {
        +reference_subs: GenericSubtitlesFile
        +first: str
        +fit()
        +transform()
    }
    
    "TransformerMixin" <|-- "SubtitleShifter"
    "TransformerMixin" <|-- "VariableSubtitleShifter"
    "TransformerMixin" <|-- "SubtitleScaler"
    "TransformerMixin" <|-- "SubtitleMerger"
    "SubsMixin" <|-- "SubtitleShifter"
    "SubsMixin" <|-- "VariableSubtitleShifter"
    "SubsMixin" <|-- "SubtitleScaler"
    "SubsMixin" <|-- "SubtitleMerger"
```

Sources: [ffsubsync/subtitle_transformers.py:13-158]()

### SubtitleShifter

`SubtitleShifter` applies a constant time offset (`td_seconds`) across all cues in a `GenericSubtitlesFile` [ffsubsync/subtitle_transformers.py:14-28]().

Sources: [ffsubsync/subtitle_transformers.py:14-28]()

### VariableSubtitleShifter

`VariableSubtitleShifter` applies per-cue offsets (alass-style piecewise alignment), shifting each subtitle cue by a distinct time delta provided in `offsets_seconds` [ffsubsync/subtitle_transformers.py:30-60]().

Sources: [ffsubsync/subtitle_transformers.py:30-60]()

### SubtitleScaler

`SubtitleScaler` scales all subtitle start and end timestamps by a numeric `scale_factor` (useful for frame-rate conversions such as 25fps to 24fps) [ffsubsync/subtitle_transformers.py:62-84]().

Sources: [ffsubsync/subtitle_transformers.py:62-84]()

### SubtitleMerger

`SubtitleMerger` combines reference subtitles with output subtitles, handling overlaps and priority sorting according to the configured `first` parameter (`reference` or `output`) [ffsubsync/subtitle_transformers.py:86-158]().

Sources: [ffsubsync/subtitle_transformers.py:86-158]()

## Integration with Synchronization Pipeline

Subtitle processing coordinates closely with speech detection and alignment algorithms within the overarching execution pipeline [ffsubsync/subtitle_parser.py:159-175](), [ffsubsync/subtitle_transformers.py:13-158]().

```mermaid
flowchart LR
    subgraph "Execution Pipeline"
        Input["Input Subfile"] --> Parser["GenericSubtitleParser"]
        Parser --> |"GenericSubtitlesFile"| Preprocessor["preprocess_subtitles()"]
        Preprocessor --> Aligner["FFTAligner / MaxScoreAligner"]
        
        Ref["Reference Audio/Video"] --> VAD["Voice Activity Detection"]
        VAD --> Aligner
        
        Aligner --> |"Offset / Scaling"| Shifter["SubtitleShifter / VariableSubtitleShifter"]
        Shifter --> Output["Synchronized Subtitle File"]
    end
```

Sources: [ffsubsync/subtitle_parser.py:159-175](), [ffsubsync/subtitle_transformers.py:13-158](), [ffsubsync/subtitle_preprocessor.py:122-172]()

## Summary

| Component | Primary Role | Key Features |
|-----------|--------------|--------------|
| `GenericSubtitle` | Internal subtitle cue wrapper | Format-agnostic wrapper, uniform timing access [ffsubsync/generic_subtitles.py:17-81]() |
| `GenericSubtitlesFile` | Subtitle collection management | Format/metadata preservation, file I/O [ffsubsync/generic_subtitles.py:83-162]() |
| `GenericSubtitleParser` | Loading and parsing subtitles | Encoding detection, format support, preprocessing [ffsubsync/subtitle_parser.py:67-156]() |
| `preprocess_subtitles` | Cleanup and filtering | Non-dialogue removal, short cue merging [ffsubsync/subtitle_preprocessor.py:122-172]() |
| `SubtitleShifter` | Constant timing offset | Global synchronization adjustment [ffsubsync/subtitle_transformers.py:14-28]() |
| `VariableSubtitleShifter` | Piecewise timing offset | Alass-style per-cue alignment [ffsubsync/subtitle_transformers.py:30-60]() |
| `SubtitleScaler` | Scaling subtitle timing | Frame-rate correction [ffsubsync/subtitle_transformers.py:62-84]() |
| `SubtitleMerger` | Combining subtitle files | Advanced stream merging [ffsubsync/subtitle_transformers.py:86-158]() |

Sources: [ffsubsync/generic_subtitles.py:17-162](), [ffsubsync/subtitle_parser.py:67-156](), [ffsubsync/subtitle_preprocessor.py:122-172](), [ffsubsync/subtitle_transformers.py:13-158]()

---

# Page: Alignment Algorithm

# Alignment Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_it_works.rst](docs/how_it_works.rst)
- [ffsubsync/aligners.py](ffsubsync/aligners.py)
- [tests/test_alignment.py](tests/test_alignment.py)
- [tests/test_quality_gate.py](tests/test_quality_gate.py)
- [tests/test_remote_url.py](tests/test_remote_url.py)

</details>



## Purpose and Scope

The Alignment Algorithm is a core component of FFSubSync that determines the optimal temporal offset between a reference audio track (typically from a video) and a subtitle file. This page explains the FFT-based alignment approach used to synchronize subtitles with their corresponding audio.

For information about how speech is detected and extracted from videos and subtitles, see [Speech Detection](#2.1). For details on subtitle parsing and representation, see [Subtitle Processing](#2.2).

## Alignment Process Overview

The fundamental challenge in subtitle synchronization is to find the time offset between two "speech patterns" - one extracted from the video's audio track and one derived from the subtitle timing. FFSubSync transforms this problem into a signal processing domain where efficient correlation techniques can be applied.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        direction LR
        video["Video File"] --> |"Extract Speech Features"| bin1["Binary Speech Pattern"]
        subtitle["Subtitle File"] --> |"Convert Timestamps to Binary Pattern"| bin2["Binary Speech Pattern"]
    end

    subgraph "Code Entity Space"
        direction LR
        bin1 --> |"FFTAligner.fit()"| fft["FFT-based Cross Correlation"]
        bin2 --> |"FFTAligner.fit()"| fft
        fft --> |"FFTAligner.transform()"| offset["Best Offset"]
        
        offset --> |"SubtitleShifter"| synced["Synchronized Subtitles"]
    end
```

Sources: [ffsubsync/aligners.py:24-77]()

The alignment process is mathematically elegant:

1. Speech patterns are converted to binary signals (1 for speech, 0 for silence)
2. These signals are transformed to arrays of -1 and 1 values
3. Fast Fourier Transform (FFT) is used to efficiently compute cross-correlation between signals
4. The position of maximum correlation indicates the optimal offset

### FFT-Based Correlation

```mermaid
flowchart TD
    subgraph "FFTAligner Implementation"
        direction TB
        refSignal["Reference Signal (-1/1 array)"] --> |"FFT"| refFT["Reference FFT"]
        subSignal["Subtitle Signal (-1/1 array)"] --> |"FFT"| subFT["Subtitle FFT"]
        
        refFT --> |"Complex Multiplication"| product["Product of FFTs"]
        subFT --> |"Complex Multiplication"| product
        
        product --> |"Inverse FFT"| correlation["Correlation Function"]
        correlation --> |"Find Maximum"| maxPos["Position of Maximum"]
        maxPos --> |"Convert to Offset"| offset["Subtitle Offset"]
    end
```

Sources: [ffsubsync/aligners.py:50-71]()

## FFTAligner Class

The `FFTAligner` class implements the FFT-based alignment algorithm, which is the primary method used to find the optimal offset between reference and subtitle speech patterns.

### Key Parameters and Methods

| Parameter/Method | Description |
|------------------|-------------|
| `max_offset_samples` | Maximum allowed offset in samples, used to constrain the search range |
| `fit()` | Performs the FFT-based alignment between reference and subtitle signals |
| `transform()` | Returns either the best offset or a tuple of (score, offset) |
| `best_offset_` | Stores the calculated optimal offset after fitting |
| `best_score_` | Stores the correlation score of the best offset |

Sources: [ffsubsync/aligners.py:24-77]()

### Algorithm Details

The alignment algorithm works as follows:

1. Convert input signals to -1/1 arrays (instead of 0/1) to improve correlation properties
2. Pad signals to a power of 2 length for efficient FFT computation
3. Compute FFT of both signals
4. Multiply the FFTs (with one signal flipped) to perform correlation in frequency domain
5. Apply inverse FFT to get correlation function in time domain
6. Find the maximum value in the correlation function
7. Convert the position of the maximum to an offset value

```mermaid
sequenceDiagram
    participant Caller
    participant FFTAligner
    participant NumPy as "numpy.fft"
    
    Caller->>FFTAligner: fit(reference_signal, subtitle_signal)
    FFTAligner->>FFTAligner: Convert signals to -1/1 arrays
    FFTAligner->>FFTAligner: Calculate required padding
    FFTAligner->>NumPy: fft(padded_reference)
    FFTAligner->>NumPy: fft(padded_subtitle)
    NumPy-->>FFTAligner: reference_fft
    NumPy-->>FFTAligner: subtitle_fft
    FFTAligner->>NumPy: ifft(subtitle_fft * reference_fft)
    NumPy-->>FFTAligner: correlation
    FFTAligner->>FFTAligner: _eliminate_extreme_offsets_from_solutions()
    FFTAligner->>FFTAligner: _compute_argmax()
    FFTAligner-->>Caller: return self
    
    Caller->>FFTAligner: transform()
    FFTAligner-->>Caller: best_offset_ or (best_score_, best_offset_)
```

Sources: [ffsubsync/aligners.py:50-77]()

### Limiting Search Range

When `max_offset_samples` is specified, the algorithm excludes offsets beyond this limit by setting their correlation scores to negative infinity:

```python
# Exclude offsets beyond the maximum allowed range
convolve[: _offset_to_index(-self.max_offset_samples)] = float("-inf")
convolve[_offset_to_index(self.max_offset_samples) :] = float("-inf")
```

Sources: [ffsubsync/aligners.py:31-43]()

## MaxScoreAligner Class

The `MaxScoreAligner` adds flexibility by trying multiple alignment approaches and selecting the best one based on correlation score.

```mermaid
flowchart TB
    subgraph "MaxScoreAligner System"
        direction TB
        input["Reference Signal + Subtitle(s)"] --> |"fit()"| try["Try Multiple Alignments"]
        
        subgraph "Multiple Alignment Attempts"
            attempt1["Base Alignment"]
            attempt2["Framerate Correction 1"]
            attempt3["Framerate Correction 2"]
            attempt4["Framerate Correction N"]
        end
        
        try --> attempt1
        try --> attempt2
        try --> attempt3
        try --> attempt4
        
        attempt1 --> |"Store Score"| scores["Score Collection"]
        attempt2 --> |"Store Score"| scores
        attempt3 --> |"Store Score"| scores
        attempt4 --> |"Store Score"| scores
        
        scores --> |"Select Maximum"| best["Best Alignment"]
        best --> |"transform()"| output["Final Offset + Pipeline"]
    end
```

Sources: [ffsubsync/aligners.py:80-158]()

### Framerate Correction

A key feature of `MaxScoreAligner` is framerate correction, which addresses synchronization issues caused by different framerates between the reference video and the subtitles. This is implemented through Golden Section Search:

```mermaid
flowchart LR
    subgraph "Framerate Correction Process"
        direction LR
        gss["Golden Section Search"] --> |"Try Ratio"| ratio1["Framerate Ratio 1"]
        gss --> |"Try Ratio"| ratio2["Framerate Ratio 2"]
        gss --> |"Try Ratio"| ratio3["Framerate Ratio N"]
        
        ratio1 --> |"Scale Subtitles"| scaled1["Scaled Subtitle Timings"]
        ratio2 --> |"Scale Subtitles"| scaled2["Scaled Subtitle Timings"]
        ratio3 --> |"Scale Subtitles"| scaled3["Scaled Subtitle Timings"]
        
        scaled1 --> |"Align"| score1["Alignment Score 1"]
        scaled2 --> |"Align"| score2["Alignment Score 2"]
        scaled3 --> |"Align"| score3["Alignment Score N"]
        
        score1 --> |"Update"| gss
        score2 --> |"Update"| gss
        score3 --> |"Update"| gss
        
        gss --> |"Converge"| best["Best Framerate Ratio"]
    end
```

Sources: [ffsubsync/aligners.py:102-119]()

The search explores framerate ratios between `MIN_FRAMERATE_RATIO` (0.9) and `MAX_FRAMERATE_RATIO` (1.1), calculating an alignment score for each ratio and selecting the one with the highest score.
Sources: [ffsubsync/aligners.py:16-17]()

### Key Parameters and Methods

| Parameter/Method | Description |
|------------------|-------------|
| `base_aligner` | The underlying aligner (typically `FFTAligner`) |
| `max_offset_seconds` | Maximum allowed offset in seconds |
| `fit()` | Tries multiple alignment approaches and stores their scores |
| `fit_gss()` | Performs golden section search for optimal framerate ratio |
| `transform()` | Returns the best score, offset, and the corresponding pipeline |

Sources: [ffsubsync/aligners.py:80-158]()

## Quality Gates

FFSubSync includes quality gates to prevent applying alignments that are likely incorrect. After an alignment is computed, its quality is assessed based on several criteria:

*   **Minimum Score**: The correlation score must exceed a predefined threshold (`DEFAULT_MIN_SCORE`).
*   **Maximum Offset**: The calculated offset must not exceed `DEFAULT_QUALITY_MAX_OFFSET_SECONDS`.
*   **Maximum Framerate Deviation**: If framerate correction was applied, the resulting framerate ratio should not deviate too much from 1.0 (`DEFAULT_MAX_FRAMERATE_DEVIATION`).

If an alignment fails these quality checks and the `--skip-sync-on-low-quality` flag is enabled, FFSubSync will not apply the synchronization and will instead output the original, unshifted subtitles.

For more details on the quality assessment logic, see the `assess_alignment_quality` function.
Sources: [tests/test_quality_gate.py:35-72](), [ffsubsync/constants.py:9-11]()

## Error Handling

When the algorithm fails to find a suitable alignment within the specified constraints, it raises a `FailedToFindAlignmentException` with a helpful message suggesting to increase the `max_offset_seconds` parameter:

```python
raise FailedToFindAlignmentException(
    "Synchronization failed; consider passing "
    "--max-offset-seconds with a number larger than "
    "{}".format(self.max_offset_seconds)
)
```

Sources: [ffsubsync/aligners.py:152-156]()

## Integration with FFSubSync Pipeline

The alignment algorithm integrates into the broader FFSubSync pipeline through the scikit-learn inspired `TransformerMixin` interface, which provides standardized `fit()` and `transform()` methods.

```mermaid
flowchart TB
    subgraph "FFSubSync Pipeline Integration"
        direction TB
        video["Video File"] --> |"VideoSpeechTransformer"| refSpeech["Reference Speech Pattern"]
        subtitle["Subtitle File"] --> |"SubtitleParser"| parsed["Parsed Subtitles"]
        parsed --> |"SubtitleSpeechTransformer"| subSpeech["Subtitle Speech Pattern"]
        
        refSpeech --> |"FFTAligner/MaxScoreAligner"| aligner["Aligner"]
        subSpeech --> |"FFTAligner/MaxScoreAligner"| aligner
        
        aligner --> |"Offset + Optional Framerate"| shifter["SubtitleShifter"]
        parsed --> shifter
        shifter --> output["Synchronized Subtitle File"]
    end
```

Sources: [ffsubsync/aligners.py:24-25, 80-81]()

## Performance Considerations

The FFT-based approach is computationally efficient, with O(n log n) complexity compared to the O(n²) complexity of naive correlation methods. This efficiency enables the system to handle long videos and subtitle files. The golden section search for framerate correction is also relatively efficient, typically converging in a few iterations.

Key optimizations include:
- Using FFT for fast correlation calculation
- Padding signals to power-of-2 lengths for efficient FFT computation
- Constraining the search space with `max_offset_samples`
- Using golden section search for efficient framerate optimization

Sources: [ffsubsync/aligners.py:58-65, 102-119]()

## Piecewise Split Alignment

While the primary alignment algorithm focuses on a global offset and framerate correction, FFSubSync also supports piecewise split alignment. This advanced feature allows for synchronization of subtitles even when there are internal breaks or cuts in the video that are not present in the subtitles (or vice versa).

For a detailed explanation of how this is implemented, see [Piecewise Split Alignment](#2.3.1).

---

# Page: Piecewise Split Alignment

# Piecewise Split Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffsubsync/split_aligner.py](ffsubsync/split_aligner.py)
- [tests/test_split_aligner.py](tests/test_split_aligner.py)

</details>



This page details the "alass-style" piecewise split alignment implemented in `ffsubsync`. Unlike the default `FFTAligner` which applies a single global offset, split alignment allows different parts of the subtitle file to have different offsets. This is crucial for handling scenarios like commercial breaks, inserted/removed scenes, or concatenated video files where a single offset is insufficient. The core idea is to find an optimal set of offsets for each subtitle cue by maximizing a score function that balances the alignment quality of individual cues with a penalty for introducing "splits" (changes in offset between consecutive cues).

## Core Concept: Dynamic Programming with Split Penalty

The piecewise split alignment algorithm, inspired by `alass`, aims to maximize the following objective function:

`sum_i rating(cue_i @ offset_i) - split_penalty * (number of splits)`

Here, `rating(cue_i @ offset_i)` quantifies how well subtitle cue `i` aligns with the reference speech signal when shifted by `offset_i`. A "split" occurs when `offset_i` differs from `offset_{i-1}`. The `split_penalty` is a configurable cost, in *overlap samples*, charged for each such split.

*   **Large `split_penalty`**: Encourages fewer splits, eventually collapsing to a single global offset, similar to the default `FFTAligner` behavior.
*   **Small `split_penalty`**: Allows for more frequent offset changes, adapting to localized timing discrepancies.

This maximization problem is solved using dynamic programming, resulting in a piecewise-constant offset function. The overall complexity of the dynamic programming approach is `O(n_cues * n_offsets)`, where `n_cues` is the number of subtitle cues and `n_offsets` is the number of candidate offsets considered. The implementation leverages NumPy for vectorization, ensuring efficiency [ffsubsync/split_aligner.py:40-42]().

Sources:
* ffsubsync/split_aligner.py

## Rating Mechanism

The `rating` of a cue `[start, end]` at offset `o` against the reference speech signal is primarily based on the overlap length. Given a prefix sum of the reference speech, this overlap can be computed in `O(1)` time [ffsubsync/split_aligner.py:20-22]().

`rating(cue, o) = ref_cumsum[end + o] - ref_cumsum[start + o]`

Two key refinements enhance the accuracy and precision of this rating:

### 1. Length / Edge Penalty ("Standard Scoring")

Pure overlap can be ambiguous. For instance, if a short cue is entirely contained within a long reference speech block, pure overlap doesn't help localize the cue precisely or prefer a same-length block. To address this, `ffsubsync` introduces a length/edge penalty [ffsubsync/split_aligner.py:26-32](). This penalty subtracts a fraction of the reference speech found in a "guard band" just *outside* the cue's edges. This mechanism rewards cues whose boundaries align well with speech boundaries, favoring reference blocks of similar duration over longer ones. This refinement requires two additional prefix-sum lookups per cue and remains `O(1)`.

The guard band's length is typically the cue's own duration, but it's clamped by `_MAX_GUARD_SAMPLES` (200 samples, or 2 seconds at 100Hz) to prevent very long cues from penalizing good placements due to distant dialogue [ffsubsync/split_aligner.py:57-61]().

Sources:
* ffsubsync/split_aligner.py

### 2. Sub-sample (Piecewise-Linear) Offsets

The reference speech signal is a 0/1 step function. Its prefix sum can be accurately recovered at fractional positions using linear interpolation [ffsubsync/split_aligner.py:34-38](). This allows evaluating the rating on an offset grid finer than one sample, yielding sub-`1/sample_rate` offset precision. The `offset_step_samples` parameter controls the spacing of this candidate offset grid; values less than 1 provide sub-sample precision.

Sources:
* ffsubsync/split_aligner.py

## Implementation Details

The core logic for piecewise split alignment resides in the `ffsubsync.split_aligner` module.

### `compute_split_offsets` Function

The primary function is `compute_split_offsets` [ffsubsync/split_aligner.py:88-126](). This function takes the reference speech signal, subtitle cues, and various parameters to calculate the optimal offset for each cue.

```mermaid
graph TD
    A[Input: reference, cues, sample_rate, start_seconds, split_penalty, max_offset_samples, length_penalty, offset_step_samples] --> B{n == 0?};
    B -- Yes --> C[Return empty list or ([], 0.0)];
    B -- No --> D[Call _cue_sample_bounds to get starts, ends, is_speech arrays];
    D --> E[Calculate guards based on cue durations and _MAX_GUARD_SAMPLES];
    E --> F[Determine offset grid: offsets array based on max_offset_samples and offset_step_samples];
    F --> G[Compute padded prefix sum of reference speech (cumsum)];
    G --> H[Initialize DP table: scores and backpointers];
    H --> I{Iterate through cues (i from 0 to n-1)};
    I --> J[Calculate ratings for cue_i across all candidate offsets];
    J --> K[Apply length_penalty if specified];
    K --> L[Update DP table for cue_i considering previous cue's scores and split_penalty];
    I -- End Loop --> M[Backtrack through DP table to find optimal offsets];
    M --> N[Convert offsets from samples to seconds];
    N --> O[Log segments if log_segments is True];
    O --> P[Return list of offsets (and score if return_score is True)];

    subgraph "Helper Functions"
        D -- Calls --> Q[_cue_sample_bounds];
        Q -- Uses --> R[_is_metadata];
        G -- Uses --> S[_interp];
    end
```
Title: `compute_split_offsets` Data Flow
Sources:
* ffsubsync/split_aligner.py

#### `_cue_sample_bounds`

This helper function [ffsubsync/split_aligner.py:64-86]() processes the `GenericSubtitle` objects to extract their start and end times in samples, relative to `start_seconds`. It also determines if a cue represents speech using `_is_metadata` [ffsubsync/split_aligner.py:84](). Non-dialogue cues (e.g., blank lines, bracketed sound cues) are marked as non-speech, meaning they contribute no rating to the alignment and are effectively "carried" by the offset of an adjacent speech cue.

#### `_is_metadata`

This function, imported from `ffsubsync.speech_transformers` [ffsubsync/split_aligner.py:51](), checks if a subtitle's content is considered metadata (e.g., `[MUSIC]`, `(Laughter)`). Such cues are ignored for speech detection and alignment purposes.

#### Prefix Sum and Interpolation

The `reference` speech signal (a binary array indicating speech presence) is converted into a prefix sum (`cumsum`) [ffsubsync/split_aligner.py:146](). This allows for `O(1)` calculation of overlap. The `cumsum` array is padded at both ends to handle lookups that extend beyond the original reference boundaries due to shifting or guard bands [ffsubsync/split_aligner.py:147-148]().

The `_interp` function [ffsubsync/split_aligner.py:151]() performs linear interpolation on this prefix sum. This is crucial for achieving sub-sample precision when `offset_step_samples` is less than 1.0.

### Key Parameters

*   `reference`: The binary speech signal (1.0 for speech, 0.0 otherwise) at `sample_rate` Hz.
*   `cues`: A list of `GenericSubtitle` objects to be aligned.
*   `split_penalty`: The cost (in overlap samples) for each offset change between consecutive cues. A higher value discourages splits.
*   `max_offset_samples`: The maximum allowed offset in either direction (positive or negative), defining the search window.
*   `length_penalty`: A weighting factor for the edge/length term in the rating calculation. A value of 0.0 means pure overlap scoring.
*   `offset_step_samples`: The granularity of the offset search grid. Values less than 1.0 enable sub-sample precision.
*   `return_score`: If `True`, the function also returns the total maximized objective score, useful for comparing alignments across different framerate scales.

## Example Usage and Behavior

The `tests/test_split_aligner.py` file provides several test cases demonstrating the behavior of the `compute_split_offsets` function.

### Recovering Mid-File Breaks

The `test_recovers_mid_file_break` test [tests/test_split_aligner.py:44-57]() illustrates how the split aligner can correctly identify and apply different offsets to different parts of a subtitle file. In this scenario, the first half of the cues aligns at offset 0, while the second half requires a +6 second offset. The aligner correctly identifies a single split and applies the appropriate offsets.

```python
# Example from test_recovers_mid_file_break
reference = _reference(
    [(1.0, 1.4), (3.0, 3.9), (17.0, 17.6), (19.0, 20.0)], total_seconds=22
)
cues = [_cue(1.0, 1.4), _cue(3.0, 3.9), _cue(11.0, 11.6), _cue(13.0, 14.0)]
offsets = _align(reference, cues, split_penalty=0.5 * SAMPLE_RATE)
assert offsets == [0, 0, 6 * SAMPLE_RATE, 6 * SAMPLE_RATE]
```

### Collapsing to a Single Offset

When the `split_penalty` is very large, the algorithm effectively collapses to finding a single global offset, as shown in `test_collapses_to_single_offset` [tests/test_split_aligner.py:59-69](). This demonstrates that the split aligner can replicate the behavior of a global aligner under appropriate penalty settings.

```python
# Example from test_collapses_to_single_offset
reference = _reference(
    [(6.0, 6.4), (8.0, 8.9), (10.0, 10.6), (12.0, 13.0)], total_seconds=14
)
cues = [_cue(1.0, 1.4), _cue(3.0, 3.9), _cue(5.0, 5.6), _cue(7.0, 8.0)]
offsets = _align(reference, cues, split_penalty=1e9) # Large penalty
assert offsets == [5 * SAMPLE_RATE] * 4
```

### Length Penalty Effect

The `test_length_penalty_prefers_matching_block` test [tests/test_split_aligner.py:79-101]() highlights the importance of the `length_penalty`. Without it, a cue might align to a longer reference speech block that contains it, even if a perfectly matching block exists elsewhere. With the `length_penalty`, the aligner correctly prefers the reference block that closely matches the cue's duration.

```python
# Example from test_length_penalty_prefers_matching_block
reference = _reference([(3.0, 8.0), (10.0, 11.0)], total_seconds=13)
cues = [_cue(0.0, 1.0)]

# Without length_penalty, it aligns to the longer block at 3s
pure = _align(reference, cues, split_penalty=1e9, max_offset_seconds=12)
assert pure == [3 * SAMPLE_RATE]

# With length_penalty, it aligns to the matching block at 10s
penalized = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, length_penalty=0.25, max_offset_samples=12 * SAMPLE_RATE,
)
assert penalized == [10 * SAMPLE_RATE]
```

### Sub-sample Precision

`test_subsample_improves_fractional_offset` [tests/test_split_aligner.py:103-127]() demonstrates how `offset_step_samples < 1.0` allows for more precise alignment. When the ideal offset is not an integer number of samples, sub-sample search yields a higher score and a more accurate fractional offset compared to whole-sample search.

```python
# Example from test_subsample_improves_fractional_offset
reference = _reference([(5.0, 6.0)], total_seconds=13)
cues = [_cue(0.003, 1.007)]

# Whole-sample search
whole, whole_score = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, max_offset_samples=10 * SAMPLE_RATE, return_score=True,
)

# Sub-sample search
fine, fine_score = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, max_offset_samples=10 * SAMPLE_RATE,
    offset_step_samples=0.1, return_score=True,
)

assert fine_score > whole_score + 0.2 # Sub-sample score is significantly better
fine_seconds = fine[0] / float(SAMPLE_RATE)
assert 4.99 <= fine_seconds <= 5.0 # Offset is fractional
```

Sources:
* tests/test_split_aligner.py

---

# Page: Command Line Interface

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

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/synchronization-problem.md](.github/ISSUE_TEMPLATE/synchronization-problem.md)
- [README.md](README.md)
- [docs/installation.rst](docs/installation.rst)
- [docs/library.rst](docs/library.rst)
- [docs/usage.rst](docs/usage.rst)

</details>



This page documents common usage scenarios, examples, and troubleshooting tips for FFSubSync. For information about available command-line options and their detailed descriptions, see [Command Line Interface](#3). For information about the core synchronization algorithm, see [Alignment Algorithm](#2.3).

## Basic Usage Examples

FFSubSync provides multiple ways to synchronize subtitles depending on your source materials and requirements.

### Synchronizing Subtitles with a Video

The most common use case is synchronizing out-of-sync subtitle files with their corresponding video:

```console
ffs video.mp4 -i unsynchronized.srt -o synchronized.srt
```

This command performs voice activity detection on the video's audio track and aligns it with the speech patterns extracted from the subtitles.
Sources: [README.md:63-64](), [docs/usage.rst:12-20]()

### Synchronizing Using a Reference Subtitle

If you have a correctly synchronized subtitle in another language, you can use it as a reference:

```console
ffsubsync reference.srt -i unsynchronized.srt -o synchronized.srt
```

This approach is typically faster than using a video reference since it skips the audio extraction step.
Sources: [README.md:72-73](), [docs/usage.rst:28-36]()

### Processing Multiple Subtitle Files

If you omit `-i`, `ffsubsync` auto-detects input subtitles sitting next to the reference that share its name. For example, for `video.mp4`, it might pick up `video.srt` and `video.en.srt`.

```console
ffs video.mp4
```

This will write the synced result for each to a `<name>.synced.srt` alongside it (e.g., `video.synced.srt`), leaving the originals untouched. Previously-synced `*.synced.srt` outputs are skipped, so re-running is safe. To overwrite the detected file(s) in place instead, use `--overwrite-input`.
Sources: [README.md:79-86](), [docs/usage.rst:40-55]()

### Reading and Writing Standard Streams

`ffsubsync` can also be used in a pipeline by reading from stdin and writing to stdout. `-i` defaults to stdin and `-o` defaults to stdout.

```console
cat unsynchronized.srt | ffs video.mp4 > synchronized.srt
```

Progress and log messages are written to stderr, ensuring they do not corrupt the piped subtitle output.
Sources: [docs/usage.rst:60-71]()

### Remote References

The reference can be a remote URL instead of a local file. This works for both video/audio references and remote subtitle files.

```console
ffs "https://example.com/video.mp4" -i unsynchronized.srt -o synchronized.srt
ffs "https://example.com/reference.srt" -i unsynchronized.srt -o synchronized.srt
```

Supported protocols include `http(s)://`, `rtmp://`, `rtsp://`, and `ftp://`. For large or flaky sources, consider using `--max-duration-seconds`, `--extract-audio-first`, or `--multi-segment-sync` for better reliability.
Sources: [README.md:91-98](), [docs/usage.rst:74-88]()

## Common Use Cases

### Working with Different Subtitle Formats

FFSubSync supports various subtitle formats. The output format is determined by the output file extension.

Example of synchronizing an ASS file:

```console
ffsubsync video.mkv -i subtitles.ass -o synced.ass
```

Sources: [README.md:74-75]() (implicitly, as it mentions `.srt` as an example, and the tool is language-agnostic for subtitle formats)

### Creating Bilingual Subtitles

The provided file contents do not explicitly mention a `--merge-with-reference` option or a direct feature for creating bilingual subtitles. The previous content might be based on an older version or an external feature.

### Manual Offset Adjustments

The provided file contents do not explicitly mention an `--apply-offset-seconds` option. The previous content might be based on an older version or an external feature.

### Handling Embedded Subtitles in Videos

The provided file contents do not explicitly mention a `--reference-stream` option. The previous content might be based on an older version or an external feature.

## Subtitle Synchronization Workflow

This diagram illustrates the high-level data flow and processing steps involved in `ffsubsync`.

```mermaid
flowchart TD
    subgraph "Input Sources"
        VideoFile["Video File (e.g., video.mp4)"]
        AudioFile["Audio File (e.g., audio.mp3)"]
        ReferenceSubtitle["Reference Subtitle (e.g., reference.srt)"]
        UnsynchronizedSubtitle["Unsynchronized Subtitle (e.g., unsynchronized.srt)"]
    end

    subgraph "FFSubSync Core"
        A[("ffsubsync entrypoint")]
        B{{"Reference Type?"}}
        C["Audio Extraction (ffmpeg)"]
        D["Voice Activity Detection (VAD)"]
        E["Speech Pattern Extraction (from Subtitle)"]
        F["Alignment Algorithm (FFT-based, GSS)"]
        G["Apply Offset & Framerate Scale"]
    end

    subgraph "Output"
        SynchronizedSubtitle["Synchronized Subtitle (e.g., synchronized.srt)"]
    end

    VideoFile -- "Reference" --> A
    AudioFile -- "Reference" --> A
    ReferenceSubtitle -- "Reference" --> A
    UnsynchronizedSubtitle -- "-i" --> A

    A --> B
    B -- "Video/Audio" --> C
    B -- "Subtitle" --> E

    C --> D
    D --> F
    E --> F
    UnsynchronizedSubtitle -- "Input for Alignment" --> F

    F --> G
    G --> SynchronizedSubtitle
```
Sources: [README.md:63-73](), [docs/usage.rst:12-36]()

## VAD Method Selection Guide

This diagram helps in choosing the appropriate Voice Activity Detection (VAD) method based on common scenarios.

```mermaid
graph TD
    start["Start VAD Selection"]
    q1{"Is audio quality high and clear speech?"}
    q2{"Are there CPU performance constraints?"}
    q3{"Is high accuracy paramount, even if slower?"}
    
    webrtc["Use Default: --vad webrtcvad\n(Good balance of speed and accuracy)"]
    auditok["Use: --vad auditok\n(Better for low-quality audio, less speech-specific)"]
    silero["Use: --vad silero\n(Neural network-based, highest accuracy, slower)"]
    
    start --> q1
    q1 -- "Yes" --> webrtc
    q1 -- "No" --> q2
    q2 -- "Yes" --> auditok
    q2 -- "No" --> q3
    q3 -- "Yes" --> silero
    q3 -- "No" --> webrtc
```
Sources: [docs/installation.rst:55-65]()

## Advanced Options

### Voice Activity Detection Methods

FFSubSync supports multiple VAD methods, which can be selected using the `--vad` option.

```console
ffsubsync video.mp4 -i subtitles.srt -o synced.srt --vad auditok
```

Available VAD options:
*   `webrtc` (default): Provides a good balance of speed and accuracy.
*   `auditok`: Can be better for low-quality audio but is less specific to speech, detecting any significant audio activity.
*   `silero`: A neural network-based VAD offering higher accuracy, but it is generally slower and requires the optional `torch` extra to be installed (`pip install "ffsubsync[torch]"`).
Sources: [docs/installation.rst:55-65]()

### Framerate Correction

For videos where the subtitle drift indicates a framerate mismatch, `ffsubsync` can attempt to correct it. The `--gss` option enables a golden-section search to find the optimal framerate ratio.

```console
ffsubsync video.mp4 -i subtitles.srt -o synced.srt --gss
```

Alternatively, if you are certain there is no framerate issue or wish to prevent `ffsubsync` from attempting to correct it, you can use `--no-fix-framerate`.

```console
ffsubsync video.mp4 -i subtitles.srt -o synced.srt --no-fix-framerate
```
Sources: [README.md:127-129]() (implicitly, as `--multi-segment-sync` still detects framerate mismatch)

### Handling Long and Remote References

For long video/audio references, especially remote ones, `ffsubsync` offers several options to improve performance and reliability:

*   `--max-duration-seconds N`: Processes only the first `N` seconds of the reference. This is useful for remote references as `ffmpeg` stops downloading once the duration is reached.
    ```console
    ffs "https://example.com/video.mp4" -i unsynchronized.srt -o synchronized.srt --max-duration-seconds 600
    ```
*   `--extract-audio-first`: For remote references, this option first copies the remote audio track to a local temporary file (without re-encoding) before running speech detection. This can be more reliable on flaky connections.
    ```console
    ffs "https://example.com/video.mp4" -i unsynchronized.srt -o synchronized.srt --extract-audio-first
    ```
*   `--multi-segment-sync`: Instead of processing the entire reference, this samples several short segments spread across the whole reference. Speech detection is run only on these segments. This is useful when `--max-duration-seconds` might miss desync that appears later in the video. It can be tuned with `--segment-count N` (default 8) and `--parallel-workers N` (default 4). `--skip-intro-outro` can also be used to avoid segments often lacking dialogue.
    ```console
    ffs "https://example.com/video.mp4" -i unsynchronized.srt -o synchronized.srt --multi-segment-sync
    ```
Sources: [README.md:104-132]()

## Troubleshooting Guide

### Common Synchronization Issues and Solutions

| Issue | Possible Solution | Command Example |
|-------|------------------|-----------------|
| Sync fails with default settings | Try a different VAD method | `ffsubsync video.mp4 -i sub.srt -o synced.srt --vad auditok` |
| Subtitles drift over time | Try framerate correction | `ffsubsync video.mp4 -i sub.srt -o synced.srt --gss` |
| Large offset between video and subs | Increase max offset (not explicitly in current README, but a common need) | `ffsubsync video.mp4 -i sub.srt -o synced.srt --max-offset-seconds 120` |
| Poor alignment with dubbed audio | Use a reference subtitle instead | `ffsubsync reference.srt -i sub.srt -o synced.srt` |
| Need to fine-tune the result | Manually adjust the output subtitle file | (No direct CLI option for post-sync adjustment in current README) |
Sources: [README.md:63-73](), [README.md:104-132]()

### Diagnosing Synchronization Problems

```mermaid
flowchart TD
    start["Synchronization Failed"]
    check1["Verify Input Files (exist, readable)"]
    check2["Try Different VAD Method (--vad auditok/silero)"]
    check3["Consider Long/Remote Reference Options (--max-duration-seconds, --multi-segment-sync)"]
    check4["Try Framerate Correction (--gss)"]
    check5["Generate Debugging Tarball (--make-test-case)"]
    report["Report Issue (GitHub)"]
    
    start --> check1
    check1 -- "Still failing" --> check2
    check2 -- "Still failing" --> check3
    check3 -- "Still failing" --> check4
    check4 -- "Still failing" --> check5
    check5 --> report
```

When persistent issues occur, you can create a test case for debugging. This is highly encouraged for reporting issues, as it helps developers reproduce and fix problems.

```console
subsync ref.mkv -i in.srt -o failed.srt --make-test-case
```

This command will produce a tarball (e.g., `ref.mkv.$timestamp.tar.gz`) containing all necessary debugging information. This file can then be uploaded when reporting a synchronization problem on GitHub.
Sources: [.github/ISSUE_TEMPLATE/synchronization-problem.md:10-15]()

## Performance Considerations

FFSubSync's performance largely depends on the reference type. Using a reference subtitle file is almost instantaneous, as it avoids the computationally intensive audio extraction and VAD steps. When using a video/audio reference, the duration of the reference significantly impacts processing time.

For long video files, especially remote ones, the advanced options discussed above (`--max-duration-seconds`, `--extract-audio-first`, `--multi-segment-sync`) are crucial for managing performance and reliability.

Sources: [README.md:104-132]()

## Command Line Reference Map

This diagram provides a high-level overview of the main command-line arguments and their categories.

```mermaid
graph LR
    subgraph "FFSubSync Command Structure"
        cmd["ffs / subsync / ffsubsync"]
        ref["Reference Source"]
        input["Input Subtitle(s)"]
        output["Output Options"]
        process["Processing Options"]
        perf["Performance Options"]
        debug["Debugging Options"]
    end
    
    cmd --> ref
    cmd --> input
    cmd --> output
    cmd --> process
    cmd --> perf
    cmd --> debug
    
    subgraph "Reference Types"
        video["video.mp4 (local/remote)"]
        audio["audio.mp3 (local/remote)"]
        subtitle["reference.srt (local/remote)"]
    end
    
    subgraph "Input Options"
        srtin["-i / --srtin <file(s)>"]
        auto_detect["(no -i for auto-detection)"]
    end
    
    subgraph "Output Options"
        srtout["-o / --srtout <file>"]
        overwrite["--overwrite-input"]
    end
    
    subgraph "Processing Options"
        vad["--vad <method>"]
        gss["--gss (framerate correction)"]
        nofix["--no-fix-framerate"]
    end

    subgraph "Performance Options"
        max_duration["--max-duration-seconds <N>"]
        extract_audio_first["--extract-audio-first"]
        multi_segment_sync["--multi-segment-sync"]
        segment_count["--segment-count <N>"]
        parallel_workers["--parallel-workers <N>"]
        skip_intro_outro["--skip-intro-outro"]
    end

    subgraph "Debugging Options"
        make_test_case["--make-test-case"]
    end
    
    ref --> video
    ref --> audio
    ref --> subtitle
    
    input --> srtin
    input --> auto_detect
    
    output --> srtout
    output --> overwrite
    
    process --> vad
    process --> gss
    process --> nofix

    perf --> max_duration
    perf --> extract_audio_first
    perf --> multi_segment_sync
    perf --> segment_count
    perf --> parallel_workers
    perf --> skip_intro_outro

    debug --> make_test_case
```
Sources: [README.md:63-132](), [docs/usage.rst:12-88]()

---

# Page: Python Library API

# Python Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/installation.rst](docs/installation.rst)
- [docs/library.rst](docs/library.rst)
- [docs/usage.rst](docs/usage.rst)
- [ffsubsync/__init__.py](ffsubsync/__init__.py)
- [tests/test_progress.py](tests/test_progress.py)

</details>



This page details how to use `ffsubsync` programmatically as a Python library. It covers the primary entry point `ffsubsync.run()`, how to construct arguments using `ffsubsync.ffsubsync.make_parser()`, and how to implement custom progress reporting via `progress_handler` callbacks and the `ffsubsync.speech_transformers.ProgressInfo` class.

Sources: [ffsubsync/__init__.py:21](), [docs/library.rst:1-55]()

## Programmatic Synchronization with `ffsubsync.run`

The core functionality of `ffsubsync` is exposed through the `ffsubsync.run()` function. This function mirrors the command-line interface's behavior, accepting an `argparse.Namespace` object as its primary argument. This allows for direct translation of command-line options into programmatic calls.

To prepare the `argparse.Namespace` object, you should use `ffsubsync.ffsubsync.make_parser()` to create an argument parser, and then call its `parse_args()` method with a list of strings, just as if they were command-line arguments.

The `ffsubsync.run()` function returns a dictionary containing the outcome of the synchronization process. This dictionary includes:
*   `retval`: An integer representing a process-style exit code.
*   `sync_was_successful`: A boolean indicating whether the synchronization completed successfully.
*   `offset_seconds`: The calculated time offset applied to the subtitles, in seconds.
*   `framerate_scale_factor`: The framerate scale factor applied, if any was corrected.

```python
import ffsubsync
from ffsubsync.ffsubsync import make_parser

# Simulate command-line arguments
args = make_parser().parse_args(["ref.mkv", "-i", "in.srt", "-o", "out.srt"])

# Run the synchronization
result = ffsubsync.run(args)

# Access the results
print(f"Sync successful: {result['sync_was_successful']}")
print(f"Offset: {result['offset_seconds']} seconds")
print(f"Framerate scale factor: {result['framerate_scale_factor']}")
```

Sources: [ffsubsync/__init__.py:21](), [docs/library.rst:4-21](), [ffsubsync/ffsubsync.py:110]()

### `ffsubsync.run` Data Flow

The following diagram illustrates the data flow when using `ffsubsync.run()`:

```mermaid
graph TD
    A[Python Script] --> B{make_parser().parse_args()};
    B --> C[argparse.Namespace];
    C --> D{ffsubsync.run(args)};
    D --> E{Internal Processing Pipeline};
    E --> F[Synchronization Result Dictionary];
    F --> A;
```
Sources: [docs/library.rst:10-15]()

## Progress Reporting with `progress_handler`

For applications requiring real-time feedback on the synchronization process, `ffsubsync.run()` accepts an optional `progress_handler` callback. This handler is invoked repeatedly during the audio decoding phase of the synchronization, which is typically the most time-consuming part.

The `progress_handler` function should accept a single argument of type `ffsubsync.speech_transformers.ProgressInfo`.

```python
import ffsubsync
from ffsubsync.ffsubsync import make_parser
from ffsubsync.speech_transformers import ProgressInfo # Explicit import for type hinting

def on_progress(info: ProgressInfo) -> None:
    """
    Callback function to report synchronization progress.
    """
    if info.fraction is not None:
        print(f"Progress: {info.fraction:.1%}")
    else:
        print(f"Processed {info.processed_seconds:.1f} seconds...")

args = make_parser().parse_args(["ref.mkv", "-i", "in.srt", "-o", "out.srt"])
result = ffsubsync.run(args, progress_handler=on_progress)
```

It's important to note that exceptions raised within the `progress_handler` are logged but swallowed, ensuring that a buggy handler does not interrupt the synchronization process [docs/library.rst:46-47](). The handler is only called for video/audio reference paths, as subtitle-based synchronization is nearly instantaneous [docs/library.rst:44-45]().

Sources: [ffsubsync/__init__.py:22](), [docs/library.rst:24-47](), [tests/test_progress.py:30-37](), [tests/test_progress.py:107-115]()

### `ffsubsync.speech_transformers.ProgressInfo`

The `ProgressInfo` class provides details about the current state of the audio processing.

```python
class ProgressInfo:
    processed_seconds: float
    total_seconds: Optional[float]
    fraction: Optional[float]
```

*   `processed_seconds`: The number of seconds of audio that have been processed so far.
*   `total_seconds`: The total duration of the audio reference in seconds. This may be `None` if the total duration is unknown (e.g., for certain streaming inputs).
*   `fraction`: A float between `0.0` and `1.0` representing the completion ratio (`processed_seconds / total_seconds`). This will be `None` if `total_seconds` is `None` or zero [tests/test_progress.py:16-19](). The `fraction` is clamped to `1.0` even if `processed_seconds` exceeds `total_seconds` [tests/test_progress.py:22-23]().

Sources: [ffsubsync/__init__.py:22](), [docs/library.rst:28-29](), [docs/library.rst:54-55](), [tests/test_progress.py:12-23]()

### Progress Handler Integration

The `progress_handler` is threaded through the `make_reference_pipe` function to the `VideoSpeechTransformer` instance responsible for speech extraction.

```mermaid
graph TD
    A[ffsubsync.run()] --> B{make_reference_pipe(args, progress_handler)};
    B --> C[Pipeline];
    C --> D[VideoSpeechTransformer];
    D -- "Calls progress_handler with ProgressInfo" --> E[User-defined progress_handler];
    E -- "Returns None (exceptions swallowed)" --> D;
```
Sources: [tests/test_progress.py:27-37]()

---

# Page: Browser (WebAssembly) Application

# 4. Browser (WebAssembly) Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/browser.rst](docs/browser.rst)
- [web/README.md](web/README.md)
- [web/index.html](web/index.html)
- [web/src/main.js](web/src/main.js)

</details>



The `ffsubsync` browser application, located in the `web/` directory, provides a client-side, backendless solution for synchronizing subtitles. It leverages WebAssembly and Pyodide to run the core `ffsubsync` Python logic directly in the user's browser, ensuring that no subtitle or video/audio files are ever uploaded to a server. This page provides a high-level overview of its architecture, key components, and build process.

The application supports two main synchronization modes:
1.  **Subtitle-vs-subtitle alignment**: This mode performs pure numeric computation by cross-correlating speech patterns between two subtitle files.
2.  **Video/audio reference alignment**: This mode decodes audio from a video or audio file using `ffmpeg.wasm` and then applies a Voice Activity Detector (VAD) to build a reference speech signal, similar to the command-line tool.

For details on the user interface, worker communication, and the Python bridge, see [Web UI and Worker Bridge](#4.1). For information on how the application is built and packaged, refer to [Web Build and Vendoring Pipeline](#4.2). To understand the audio decoding process and testing methodology, consult [Browser Audio Decoding and Web Tests](#4.3).

## Architecture Overview

The browser application operates within a Web Worker to prevent blocking the main UI thread. The core `ffsubsync` Python logic runs inside a Pyodide environment within this worker. Audio decoding for video/audio references is handled by `ffmpeg.wasm` on the main thread, with the resulting PCM data transferred to the Pyodide worker.

The overall flow involves:
1.  User interaction with `index.html` and `src/main.js` to select files and options.
2.  `src/main.js` communicates with `src/worker.js` via `postMessage` [web/src/main.js:46-63]().
3.  `src/worker.js` initializes Pyodide and loads the `ffsubsync` engine.
4.  For video/audio references, `src/main.js` uses `ffmpeg.wasm` to decode audio [web/src/main.js:145-157]().
5.  The Pyodide worker executes the `ffsubsync` logic, potentially using the decoded PCM data.
6.  Results are sent back to `src/main.js` for display and download.

```mermaid
graph TD
    User["User (Browser)"] -->|Interacts with| UI[("index.html + src/main.js")]
    UI -->|Posts messages to| WebWorker[("Web Worker (src/worker.js)")]
    WebWorker -->|Initializes| PyodideEnv[("Pyodide Environment")]
    PyodideEnv -->|Loads & Runs| FFSyncEngine[("ffsubsync Python Engine")]

    subgraph Audio Decoding (Main Thread)
        UI -->|Imports & Calls| FFMpegDecode[("src/ffmpeg_decode.mjs")]
        FFMpegDecode -->|Uses| FFMpegWasm[("ffmpeg.wasm")]
        FFMpegWasm -->|Decodes audio from| UserFile[("User's Video/Audio File")]
        FFMpegDecode -->|Transfers PCM data to| WebWorker
    end

    FFSyncEngine -->|Processes| UserSubtitle[("User's Subtitle File")]
    FFSyncEngine -->|Processes| UserReference[("User's Reference (Subtitle or PCM)")]
    FFSyncEngine -->|Generates| SyncedSubtitle[("Synced Subtitle Data")]
    WebWorker -->|Posts results to| UI
    UI -->|Displays & Allows Download of| SyncedSubtitle
```
Sources:
- [web/src/main.js:1-4]()
- [web/src/main.js:46-63]()
- [web/src/main.js:145-157]()
- [web/README.md:1-5]()
- [web/README.md:17-22]()
- [web/README.md:31-38]()
- [docs/browser.rst:1-7]()
- [docs/browser.rst:23-27]()

### Pyodide Worker and Python Bridge

The core `ffsubsync` logic runs within a Pyodide environment inside a Web Worker (`src/worker.js`). This worker is responsible for loading the Pyodide runtime, installing necessary Python packages (like `numpy`, `pysubs2`, `srt`), and executing the `ffsubsync` code. The `ffsubsync` Python code itself is bundled from the local repository and written into Pyodide's in-memory filesystem at runtime [web/README.md:28-30]().

A Python bridge module, `src/ffsubsync_bridge.py`, acts as a thin, runtime-agnostic entry point. It drives the main `ffsubsync.run(...)` function, mirroring how the command-line interface operates [web/README.md:34-36](). This bridge handles the communication between the JavaScript worker and the Python `ffsubsync` library.

For details, see [Web UI and Worker Bridge](#4.1).
Sources:
- [web/README.md:28-30]()
- [web/README.md:34-36]()
- [web/src/worker.js]()

### `ffmpeg.wasm` for Audio Decoding

When a video or audio file is provided as a reference, its audio track needs to be decoded into PCM (Pulse Code Modulation) data. This process is handled by `ffmpeg.wasm`, which runs on the main browser thread to avoid issues with nested workers [web/src/main.js:138-142](). `ffmpeg.wasm` can lazily mount large files via WORKERFS, meaning the entire file is not loaded into memory at once, allowing for multi-gigabyte movies to be processed efficiently [docs/browser.rst:29-32](). The decoded PCM data is then transferred to the Pyodide worker for Voice Activity Detection (VAD) and alignment [web/src/main.js:168-181]().

For details, see [Browser Audio Decoding and Web Tests](#4.3).
Sources:
- [web/src/main.js:138-142]()
- [web/src/main.js:168-181]()
- [web/README.md:17-22]()
- [docs/browser.rst:23-27]()
- [docs/browser.rst:29-32]()

### Build and Vendoring Pipeline

The browser application is a static site built from the `web/` directory. The build process involves bundling the `ffsubsync` Python sources, cross-compiling C-extension dependencies (like `webrtcvad` and `cchardet`) into WebAssembly wheels, and assembling the final `dist/site` directory. This is managed by a `Makefile` in the `web/` directory [web/README.md:44-45](). The `scripts/vendor.mjs` script plays a crucial role in bundling the local `ffsubsync/` package into `vendor/py_sources.json`, which is then used by Pyodide [web/README.md:28-30]().

```mermaid
graph TD
    A[("ffsubsync Python Source (local)")] -->|scripts/vendor.mjs| B[("vendor/py_sources.json")]
    C[("C-Extension Dependencies (e.g., webrtcvad, cchardet)")] -->|make wheels (scripts/build_wheels.sh)| D[("WASM Wheels (.whl)")]
    D -->|Stored in| E[("vendor/wheels/")]
    F[("web/src/")] -->|Bundled by| G[("web/Makefile")]
    G -->|Assembles| H[("dist/site/")]
    H -->|Served as| StaticSite[("Static Web Site")]
```
Sources:
- [web/README.md:28-30]()
- [web/README.md:44-45]()
- [web/README.md:65-81]()

For details, see [Web Build and Vendoring Pipeline](#4.2).
Sources:
- [web/README.md:44-45]()
- [web/README.md:65-81]()

### Web Tests

The browser application includes a comprehensive testing suite to ensure functionality across different environments. This includes:
*   **Native tests**: These verify subtitle-vs-subtitle alignment and the audio path (PCM to VAD to alignment) using `uv` offline [web/README.md:56-57]().
*   **Browser tests**: These run the full Pyodide path in a headless Chromium browser using Playwright, requiring network access [web/README.md:58]().

These tests are integrated into the Continuous Integration (CI) workflow, which also handles cross-compilation of `webrtcvad` and deployment to GitHub Pages [web/README.md:60-63]().

For details, see [Browser Audio Decoding and Web Tests](#4.3).
Sources:
- [web/README.md:56-58]()
- [web/README.md:60-63]()

---

# Page: Web UI and Worker Bridge

# Web UI and Worker Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/index.html](web/index.html)
- [web/src/ffsubsync_bridge.py](web/src/ffsubsync_bridge.py)
- [web/src/ffsubsync_engine.mjs](web/src/ffsubsync_engine.mjs)
- [web/src/main.js](web/src/main.js)
- [web/src/worker.js](web/src/worker.js)
- [web/tests/native_audio_test.py](web/tests/native_audio_test.py)
- [web/tests/native_bridge_test.py](web/tests/native_bridge_test.py)

</details>



This page details the implementation of the browser-based ffsubsync application, focusing on the interaction between the main thread UI, the Web Worker, and the Python bridge. It covers the `index.html` markup, `main.js` event handling, the message protocol used by `worker.js`, and the `ffsubsync_bridge.py` module that interfaces with the Pyodide runtime.

## UI Markup (`index.html`)

The `index.html` file [web/index.html:1-225]() provides the user interface for the ffsubsync web application. It includes input fields for selecting reference and input subtitle/video files, checkboxes for various synchronization options, and elements to display status, progress, and results.

Key UI elements and their corresponding JavaScript IDs (`els` object in `main.js` [web/src/main.js:5-20]()) include:

*   **Reference File Input**: `ref-file` [web/index.html:171]() (for video/audio or reference subtitles).
*   **Input Subtitle File Input**: `input-file` [web/index.html:176]() (the subtitle file to be synced).
*   **Reference Type Radio Buttons**: `ref-type` [web/index.html:164]() (to switch between "Subtitle file" and "Video / audio file" reference types).
*   **Synchronization Options**:
    *   `no-fix-framerate` [web/index.html:182]()
    *   `gss` [web/index.html:183]()
    *   `split-sync` [web/index.html:184]()
*   **Sync Button**: `sync-btn` [web/index.html:186]()
*   **Status Message**: `status` [web/index.html:93]()
*   **Progress Bar**: `progress`, `progress-fill`, `progress-pct` [web/index.html:95-116]()
*   **Result Display**: `result`, `offset`, `download` [web/index.html:129-132]()

The page also includes basic styling and integrates Google Analytics for usage tracking [web/index.html:7-15]().

Sources:
* [web/index.html:1-225]()
* [web/src/main.js:5-20]()

## Main Thread Logic (`main.js`)

The `main.js` script [web/src/main.js:1-263]() is responsible for handling user interactions, managing the UI state, and communicating with the Web Worker.

### Element References and Constants

The script begins by caching references to various DOM elements in the `els` object [web/src/main.js:5-20]() and defining constants for accepted file types [web/src/main.js:22-23](). It also includes a cache-busting mechanism to ensure fresh module loading [web/src/main.js:27-28]() and a `track` function for Google Analytics events [web/src/main.js:31-34]().

### Web Worker Initialization and Communication

A `Worker` instance is created, loading `worker.js` [web/src/main.js:37-40](). The `main.js` script then sets up an `onmessage` handler [web/src/main.js:46-63]() to process messages from the worker:

*   `status`: Updates the UI status message [web/src/main.js:48-50]().
*   `ready`: Indicates the Pyodide engine is loaded and ready, updates capabilities, and enables the sync button [web/src/main.js:51-55]().
*   `result`: Renders the synchronization result and disables the busy state [web/src/main.js:56-58]().
*   `error`: Displays an error message and disables the busy state [web/src/main.js:59-62]().

Error handlers for the worker are also defined [web/src/main.js:65-67]().

The worker is initialized by sending an `init` message with configuration URLs [web/src/main.js:70-74]().

### Event Listeners

Event listeners are attached to input fields and buttons:

*   `change` events on file inputs (`els.ref`, `els.input`) trigger `refreshButton` [web/src/main.js:76-77]().
*   `change` events on reference type radio buttons trigger `onRefTypeChange` [web/src/main.js:78-80]().
*   `click` on the sync button (`els.syncBtn`) triggers `onSync` [web/src/main.js:81]().
*   `click` on the download button (`els.download`) tracks a GA4 event [web/src/main.js:82]().

### UI State Management Functions

*   `refType()`: Returns the currently selected reference type ("subtitle" or "video") [web/src/main.js:85-87]().
*   `onRefTypeChange()`: Updates the `accept` attribute of the reference file input and its label based on the selected reference type [web/src/main.js:89-97]().
*   `refreshButton()`: Enables or disables the sync button based on whether the engine is ready and both file inputs have files selected [web/src/main.js:99-101]().
*   `setStatus(msg, isError)`: Updates the status message displayed to the user [web/src/main.js:200-205]().
*   `setBusy(busy)`: Manages the busy state of the UI, enabling/disabling the sync button and showing/hiding the progress indicator [web/src/main.js:207-215]().
*   `showProgress()`: Displays the progress bar in an indeterminate state [web/src/main.js:217-220]().
*   `hideProgress()`: Hides the progress bar [web/src/main.js:222-224]().
*   `setProgress(pct)`: Updates the progress bar fill and percentage text [web/src/main.js:226-230]().
*   `renderResult(result)`: Displays the synchronization result, including offset, framerate scale factor, and a download link for the synced subtitle file [web/src/main.js:232-259]().

### `onSync` Function

The `onSync` asynchronous function [web/src/main.js:103-192]() is the core logic for initiating synchronization:

1.  It retrieves the selected reference and input files [web/src/main.js:104-105]().
2.  Sets the UI to a busy state [web/src/main.js:107]().
3.  Collects selected synchronization options [web/src/main.js:110-115]().
4.  Tracks a `sync_start` GA4 event [web/src/main.js:117-122]().
5.  Reads the input subtitle file into a `Uint8Array` [web/src/main.js:125-126]().
6.  **If reference type is "video"**:
    *   Checks if WebRTC VAD capabilities are available [web/src/main.js:129-137]().
    *   Imports `decodeAudioToPcm` from `ffmpeg_decode.mjs` [web/src/main.js:145-147]().
    *   Decodes the audio from the reference video/audio file to PCM on the main thread using `ffmpeg.wasm` [web/src/main.js:148-157](). This is done on the main thread because `ffmpeg.wasm` spawns its own worker, and nesting workers can cause issues [web/src/main.js:2-3]().
    *   Sends a `syncAudioPcm` message to the worker with the decoded PCM data and other parameters, transferring the `pcm.buffer` and `inBytes.buffer` to avoid copying [web/src/main.js:168-181]().
7.  **If reference type is "subtitle"**:
    *   Reads the reference subtitle file into a `Uint8Array` [web/src/main.js:184-185]().
    *   Sends a `sync` message to the worker with both subtitle files and options, transferring the `refBytes.buffer` and `inBytes.buffer` [web/src/main.js:186-192]().

Sources:
* [web/src/main.js:1-263]()

## Web Worker (`worker.js`)

The `worker.js` script [web/src/worker.js:1-52]() runs in a dedicated Web Worker thread, keeping the main UI responsive. Its primary role is to load the Pyodide runtime and the ffsubsync engine, then execute synchronization tasks based on messages from the main thread.

### Worker Initialization

The worker maintains two global variables: `eng` (the engine module) and `engine` (the booted Pyodide engine instance) [web/src/worker.js:10-11]().

The `self.onmessage` handler [web/src/worker.js:13-48]() processes messages from the main thread:

*   **`type: "init"`**:
    *   Imports the `ffsubsync_engine.mjs` module using the provided `engineUrl` [web/src/worker.js:17]().
    *   Calls `eng.bootEngine` to initialize the Pyodide runtime and ffsubsync, passing a callback to report status back to the main thread [web/src/worker.js:18-21]().
    *   Sends a `ready` message back to the main thread, including capabilities (e.g., `webrtcvad` availability) and `ffmpeg` configuration [web/src/worker.js:22-26]().
*   **`type: "sync"`**:
    *   Checks if the engine is initialized [web/src/worker.js:28]().
    *   Sends a status message "syncing…" [web/src/worker.js:29]().
    *   Calls `eng.syncWithEngine` with the provided payload (reference and input subtitle bytes, options) [web/src/worker.js:30]().
    *   Sends the result back to the main thread [web/src/worker.js:30]().
*   **`type: "syncAudioPcm"`**:
    *   Checks if the engine is initialized [web/src/worker.js:32]().
    *   Sends a status message "detecting speech + aligning…" [web/src/worker.js:33]().
    *   Extracts PCM data and other parameters from the payload [web/src/worker.js:34]().
    *   Calls `eng.syncAudioWithEngine` with the PCM data and other parameters [web/src/worker.js:35-41]().
    *   Sends the result back to the main thread [web/src/worker.js:42]().

Error handling is included to catch exceptions during processing and send an `error` message back to the main thread [web/src/worker.js:45-47]().

### `post` Function

A helper `post` function [web/src/worker.js:50-52]() simplifies sending messages back to the main thread using `self.postMessage`.

Sources:
* [web/src/worker.js:1-52]()

## Pyodide Engine (`ffsubsync_engine.mjs`)

The `ffsubsync_engine.mjs` module [web/src/ffsubsync_engine.mjs:1-152]() is responsible for booting the Pyodide runtime and providing JavaScript functions to interact with the Python `ffsubsync_bridge`. It is designed to be independent of DOM or worker specifics, making it reusable.

### `bootEngine` Function

The `bootEngine` asynchronous function [web/src/ffsubsync_engine.mjs:5-98]() performs the following steps:

1.  **Fetches Configuration**: Loads `build.config.json` to get Pyodide CDN URL, wheel manifest, and other build-time configurations [web/src/ffsubsync_engine.mjs:15]().
2.  **Loads Pyodide**: Dynamically imports `pyodide.mjs` and initializes the Pyodide runtime [web/src/ffsubsync_engine.mjs:18-19]().
3.  **Loads Core Packages**: Installs essential Python packages (e.g., `numpy`, `micropip`) from the Pyodide CDN [web/src/ffsubsync_engine.mjs:21-24]().
4.  **Installs Vendored Wheels**:
    *   Fetches the `wheelManifest` to get a list of vendored Python wheels [web/src/ffsubsync_engine.mjs:33-36]().
    *   Uses `micropip.install` to install these wheels from the application's own origin, ensuring `deps=False` to prevent external PyPI calls [web/src/ffsubsync_engine.mjs:41-46]().
    *   Probes for `webrtcvad` and `cchardet` to determine and report capabilities [web/src/ffsubsync_engine.mjs:49-78]().
5.  **Loads ffsubsync Sources**:
    *   Fetches the `pySourcesManifest` which contains the Python source files for ffsubsync [web/src/ffsubsync_engine.mjs:82-84]().
    *   Writes these Python files into Pyodide's in-memory file system (`MEMFS`) under `/lib` [web/src/ffsubsync_engine.mjs:85-91]().
    *   Adds `/lib` to `sys.path` [web/src/ffsubsync_engine.mjs:92]().
    *   Performs a warm import of `ffsubsync_bridge` to surface any load errors early [web/src/ffsubsync_engine.mjs:94]().
6.  Returns the `pyodide` instance, `config`, and `capabilities` [web/src/ffsubsync_engine.mjs:97-98]().

### `syncWithEngine` Function

This function [web/src/ffsubsync_engine.mjs:100-122]() is called by the worker for subtitle-to-subtitle synchronization:

1.  It converts JavaScript options to a Pyodide-compatible Python dictionary [web/src/ffsubsync_engine.mjs:102]().
2.  Sets input data (names, bytes) and options as global variables in the Pyodide runtime [web/src/ffsubsync_engine.mjs:103-107]().
3.  Executes Python code to call `ffsubsync_bridge.sync_subtitles` [web/src/ffsubsync_engine.mjs:111-115]().
4.  Converts the Python result back to a JavaScript object [web/src/ffsubsync_engine.mjs:117]().
5.  Cleans up Pyodide proxy objects [web/src/ffsubsync_engine.mjs:119-121]().

### `syncAudioWithEngine` Function

This function [web/src/ffsubsync_engine.mjs:126-152]() is called by the worker for audio-to-subtitle synchronization:

1.  Similar to `syncWithEngine`, it converts JavaScript options to a Python dictionary [web/src/ffsubsync_engine.mjs:131]().
2.  Sets PCM data, frame rate, input name, input bytes, VAD type, and options as global variables in Pyodide [web/src/ffsubsync_engine.mjs:132-137]().
3.  Executes Python code to call `ffsubsync_bridge.sync_with_audio` [web/src/ffsubsync_engine.mjs:141-146]().
4.  Converts the Python result back to a JavaScript object [web/src/ffsubsync_engine.mjs:148]().
5.  Cleans up Pyodide proxy objects [web/src/ffsubsync_engine.mjs:150-151]().

Sources:
* [web/src/ffsubsync_engine.mjs:1-152]()

## Python Bridge (`ffsubsync_bridge.py`)

The `ffsubsync_bridge.py` module [web/src/ffsubsync_bridge.py:1-229]() acts as the interface between the JavaScript environment (Pyodide) and the core ffsubsync Python library. It provides JSON-friendly entry points for synchronization tasks.

### Design Principles

*   **JSON-friendly**: Functions accept and return data types easily convertible to/from JSON.
*   **Two Sync Paths**:
    *   `sync_subtitles`: For subtitle-vs-subtitle synchronization (Phase 1).
    *   `sync_with_audio`: For video/audio reference synchronization (Phase 2), where PCM audio is provided by the browser.
*   **Delegation**: Both paths delegate the actual alignment to the core ffsubsync library, ensuring consistency with the CLI.
*   **In-memory File System**: Input/output files are handled within Pyodide's in-memory `MEMFS` [web/src/ffsubsync_bridge.py:14]().

### Helper Functions

*   `_ensure_workdir()`: Creates a temporary working directory (`/work`) in `MEMFS` [web/src/ffsubsync_bridge.py:32-33]().
*   `_as_bytes(data)`: Coerces input data (which might be a JavaScript `Uint8Array` proxy) into Python `bytes` [web/src/ffsubsync_bridge.py:36-48]().
*   `_write(name, data)`: Writes data to a file in the working directory and returns its path [web/src/ffsubsync_bridge.py:51-55]().
*   `_synced_name(in_name)`: Generates a default output filename for synced subtitles (e.g., `input.synced.srt`) [web/src/ffsubsync_bridge.py:58-60]().
*   `_common_argv(...)`: Constructs common command-line arguments for `ffsubsync.run` based on provided options [web/src/ffsubsync_bridge.py:63-77]().
*   `_run_and_collect(argv, out_path, in_name)`: Executes `ffsubsync.run` with the given arguments, captures the result, reads the output subtitle file, and packages it into a dictionary suitable for JavaScript [web/src/ffsubsync_bridge.py:80-108](). It also includes error handling to catch exceptions during synchronization.

### `sync_subtitles` Function

This function [web/src/ffsubsync_bridge.py:111-137]() handles subtitle-to-subtitle synchronization:

1.  Ensures the working directory exists [web/src/ffsubsync_bridge.py:125]().
2.  Writes the reference and input subtitle bytes to temporary files in `MEMFS` [web/src/ffsubsync_bridge.py:126-127]().
3.  Constructs the `argv` list for `ffsubsync.run`, including the common options and reference-specific encoding [web/src/ffsubsync_bridge.py:129-136]().
4.  Calls `_run_and_collect` to execute the synchronization and format the result [web/src/ffsubsync_bridge.py:137]().

### `_pcm_to_speech_signal` Function

This internal helper function [web/src/ffsubsync_bridge.py:148-180]() converts raw PCM audio data into ffsubsync's internal speech signal representation:

1.  Selects the appropriate VAD detector (`webrtc` or `auditok`) based on the `vad` parameter [web/src/ffsubsync_bridge.py:158-164]().
2.  Processes the PCM data in chunks, feeding each chunk to the VAD detector [web/src/ffsubsync_bridge.py:166-177]().
3.  Concatenates the results from each chunk to form the final speech signal `numpy.ndarray` [web/src/ffsubsync_bridge.py:178]().
This process mirrors `VideoSpeechTransformer._fit_using_audio` from the core library, but operates on pre-decoded PCM [web/src/ffsubsync_bridge.py:153-157]().

### `sync_with_audio` Function

This function [web/src/ffsubsync_bridge.py:182-229]() handles synchronization using a video/audio reference, where PCM data is provided:

1.  Ensures the working directory exists [web/src/ffsubsync_bridge.py:200]().
2.  Converts the input subtitle bytes to a temporary file [web/src/ffsubsync_bridge.py:201]().
3.  Calls `_pcm_to_speech_signal` to convert the raw PCM data into a speech signal [web/src/ffsubsync_bridge.py:203]().
4.  Writes the generated speech signal to a temporary `.npz` file, which ffsubsync can use as a reference [web/src/ffsubsync_bridge.py:204-205]().
5.  Constructs the `argv` list for `ffsubsync.run`, using the `.npz` file as the reference and including common options [web/src/ffsubsync_bridge.py:207-213]().
6.  Calls `_run_and_collect` to execute the synchronization and format the result [web/src/ffsubsync_bridge.py:214]().

### Native Tests

The `web/tests/native_bridge_test.py` [web/tests/native_bridge_test.py:1-138]() and `web/tests/native_audio_test.py` [web/tests/native_audio_test.py:1-106]() files provide native Python tests for the `ffsubsync_bridge` module. These tests verify the core synchronization logic and the bridge's ability to correctly pass data and options to `ffsubsync.run` without needing the full Pyodide environment. They simulate the inputs (subtitle bytes, PCM audio) that the browser environment would provide.

Sources:
* [web/src/ffsubsync_bridge.py:1-229]()
* [web/tests/native_bridge_test.py:1-138]()
* [web/tests/native_audio_test.py:1-106]()

## Data Flow and Architecture

The browser application employs a client-worker architecture to keep the main UI thread responsive while performing computationally intensive tasks like Pyodide initialization and subtitle synchronization.

### Diagram: Web UI and Worker Bridge Architecture

```mermaid
graph TD
    subgraph "Main Thread (Browser)"
        UI[("index.html (DOM)")]
        main_js(main.js)
        ffmpeg_decode_mjs(ffmpeg_decode.mjs)
        UI -- User Interaction --> main_js
        main_js -- "init, sync, syncAudioPcm messages" --> Worker
        Worker -- "status, ready, result, error messages" --> main_js
        main_js -- "decodeAudioToPcm(refFile)" --> ffmpeg_decode_mjs
        ffmpeg_decode_mjs -- "Decoded PCM" --> main_js
    end

    subgraph "Web Worker Thread"
        Worker(worker.js)
        ffsubsync_engine_mjs(ffsubsync_engine.mjs)
        PyodideRuntime(Pyodide Runtime)
        ffsubsync_bridge_py(ffsubsync_bridge.py)
        ffsubsync_core(ffsubsync core library)

        Worker -- "import(engineUrl)" --> ffsubsync_engine_mjs
        ffsubsync_engine_mjs -- "bootEngine()" --> PyodideRuntime
        PyodideRuntime -- "micropip.install(wheels)" --> PyodideRuntime
        PyodideRuntime -- "FS.writeFile(pySources)" --> PyodideRuntime
        PyodideRuntime -- "import ffsubsync_bridge" --> ffsubsync_bridge_py
        ffsubsync_engine_mjs -- "syncWithEngine() / syncAudioWithEngine()" --> ffsubsync_bridge_py
        ffsubsync_bridge_py -- "make_parser(), run()" --> ffsubsync_core
        ffsubsync_core -- "Result" --> ffsubsync_bridge_py
        ffsubsync_bridge_py -- "Result" --> ffsubsync_engine_mjs
        ffsubsync_engine_mjs -- "Result" --> Worker
    end

    style UI fill:#f9f,stroke:#333,stroke-width:2px
    style main_js fill:#ccf,stroke:#333,stroke-width:2px
    style ffmpeg_decode_mjs fill:#ccf,stroke:#333,stroke-width:2px
    style Worker fill:#cfc,stroke:#333,stroke-width:2px
    style ffsubsync_engine_mjs fill:#cfc,stroke:#333,stroke-width:2px
    style PyodideRuntime fill:#ffc,stroke:#333,stroke-width:2px
    style ffsubsync_bridge_py fill:#ffc,stroke:#333,stroke-width:2px
    style ffsubsync_core fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
* [web/index.html:1-225]()
* [web/src/main.js:1-263]()
* [web/src/worker.js:1-52]()
* [web/src/ffsubsync_engine.mjs:1-152]()
* [web/src/ffsubsync_bridge.py:1-229]()

### Diagram: Synchronization Data Flow

```mermaid
sequenceDiagram
    participant User
    participant MainThread as "main.js (UI)"
    participant FfmpegWasm as "ffmpeg.wasm (Main Thread)"
    participant WorkerThread as "worker.js (Web Worker)"
    participant Pyodide as "Pyodide Runtime"
    participant Bridge as "ffsubsync_bridge.py"
    participant Core as "ffsubsync Core"

    User->>MainThread: Select files, click Sync
    MainThread->>MainThread: Read input subtitle (inBytes)
    alt Reference is Video/Audio
        MainThread->>MainThread: showProgress()
        MainThread->>FfmpegWasm: decodeAudioToPcm(refFile)
        FfmpegWasm-->>MainThread: Decoded PCM audio (pcm)
        MainThread->>MainThread: hideProgress()
        MainThread->>WorkerThread: postMessage({type: "syncAudioPcm", payload: {pcm, inBytes, ...}})
        Note over MainThread,WorkerThread: Transferable objects (pcm.buffer, inBytes.buffer)
        WorkerThread->>Pyodide: Call syncAudioWithEngine(pcm, inBytes, ...)
        Pyodide->>Bridge: sync_with_audio(pcm, inBytes, ...)
        Bridge->>Bridge: _pcm_to_speech_signal(pcm)
        Bridge->>Core: run(args_with_npz_ref)
        Core-->>Bridge: Sync Result
        Bridge-->>Pyodide: Sync Result
        Pyodide-->>WorkerThread: Sync Result
    else Reference is Subtitle
        MainThread->>MainThread: Read reference subtitle (refBytes)
        MainThread->>WorkerThread: postMessage({type: "sync", payload: {refBytes, inBytes, ...}})
        Note over MainThread,WorkerThread: Transferable objects (refBytes.buffer, inBytes.buffer)
        WorkerThread->>Pyodide: Call syncWithEngine(refBytes, inBytes, ...)
        Pyodide->>Bridge: sync_subtitles(refBytes, inBytes, ...)
        Bridge->>Core: run(args_with_srt_ref)
        Core-->>Bridge: Sync Result
        Bridge-->>Pyodide: Sync Result
        Pyodide-->>WorkerThread: Sync Result
    end
    WorkerThread->>MainThread: postMessage({type: "result", result: Sync Result})
    MainThread->>MainThread: renderResult(Sync Result)
    MainThread->>User: Display synced subtitles / download link
```
Sources:
* [web/src/main.js:103-192]()
* [web/src/worker.js:27-44]()
* [web/src/ffsubsync_engine.mjs:100-152]()
* [web/src/ffsubsync_bridge.py:111-137]()
* [web/src/ffsubsync_bridge.py:182-229]()

---

# Page: Web Build and Vendoring Pipeline

# Web Build and Vendoring Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-site.yml](.github/workflows/build-site.yml)
- [web/Makefile](web/Makefile)
- [web/build.config.json](web/build.config.json)
- [web/scripts/build_wheels.sh](web/scripts/build_wheels.sh)
- [web/scripts/vendor.mjs](web/scripts/vendor.mjs)
- [web/tests/wheel_probe.mjs](web/tests/wheel_probe.mjs)

</details>



This page details the build and vendoring process for the FFSubSync web application, located under the `web/` directory. It covers the `web/Makefile`, `web/build.config.json`, the Pyodide WebAssembly (WASM) wheel building, vendoring scripts, and the `build-site` GitHub Actions CI workflow. The goal is to explain how the Python codebase is packaged and made available for execution in a web browser environment using Pyodide.

## Build Configuration

The `web/build.config.json` file [web/build.config.json:1-23]() serves as the central configuration for the web build process. It specifies critical versions, CDN paths, and package lists for Pyodide and other dependencies.

```json
{
  "pyodideVersion": "0.28.1",
  "pyodideCdn": "https://cdn.jsdelivr.net/pyodide/v0.28.1/full/",
  "corePackages": ["numpy", "micropip", "charset-normalizer", "typing-extensions", "tqdm", "setuptools"],
  "vendorPypi": ["pysubs2", "ffmpeg-python"],
  "pySourcesManifest": "vendor/py_sources.json",
  "wheelDir": "vendor/wheels/",
  "wheelManifest": "vendor/wheels/manifest.json",
  "pyWebrtcvadRef": "2.0.10",
  "faustCchardetRef": "v2.1.20",
  "pyodideAbiTag": "pyodide_2025_0_wasm32",
  "ffmpeg": {
    "ffmpegPkg": "@ffmpeg/ffmpeg@0.12.15",
    "utilPkg": "@ffmpeg/util@0.12.2",
    "coreCdn": "https://cdn.jsdelivr.net/npm/@ffmpeg/core@0.12.10/dist/esm/",
    "module": "vendor/ffmpeg/index.js",
    "util": "vendor/util/index.js",
    "frameRate": 16000
  },
  "audioVad": {
    "default": "webrtc"
  }
}
```

Key fields in `build.config.json` include:
*   `pyodideVersion`: The specific version of Pyodide to use [web/build.config.json:2]().
*   `pyodideCdn`: The CDN URL from which Pyodide will be loaded [web/build.config.json:3]().
*   `corePackages`: A list of Python packages that are part of the Pyodide distribution or are essential for the application [web/build.config.json:4]().
*   `vendorPypi`: Python packages that need to be downloaded as wheels from PyPI during the `vendor-pypi` step [web/build.config.json:5]().
*   `pySourcesManifest`: The output file for the vendored Python source code [web/build.config.json:6]().
*   `wheelDir`: Directory for custom-built WASM wheels [web/build.config.json:7]().
*   `wheelManifest`: Manifest file listing available WASM wheels [web/build.config.json:8]().
*   `pyWebrtcvadRef` and `faustCchardetRef`: Git references (tags/branches) for `py-webrtcvad` and `faust-cchardet` used during WASM wheel building [web/build.config.json:9-10]().
*   `pyodideAbiTag`: The ABI tag expected by the Pyodide runtime for WASM wheels [web/build.config.json:11]().
*   `ffmpeg`: Configuration for the `@ffmpeg/ffmpeg` and `@ffmpeg/util` JavaScript packages, including their versions and CDN paths [web/build.config.json:12-19]().

Sources:
*   [web/build.config.json:1-23]()

## Web Build Automation with `web/Makefile`

The `web/Makefile` [web/Makefile:1-103]() orchestrates the entire web build process, from vendoring Python sources and dependencies to assembling the final static site.

### Makefile Targets

*   `help`: Displays available `make` targets and their descriptions [web/Makefile:26-39]().
*   `vendor`: A meta-target that runs `vendor-pypi` and then `scripts/vendor.mjs` [web/Makefile:40-41](). This bundles local Python sources and bridge code.
*   `vendor-pypi`: Downloads pure-Python PyPI dependencies as wheels into `web/vendor/pypi_wheels` using `scripts/vendor_pypi.sh` [web/Makefile:44-45](). This ensures the runtime doesn't need to access PyPI directly.
*   `site`: Assembles the deployable static bundle in `web/dist/site` [web/Makefile:47-61](). This involves copying `index.html`, `build.config.json`, `src/`, and `vendor/` directories. It also performs cache-busting by appending a version query parameter to `main.js` [web/Makefile:55]().
*   `serve`: Serves the `web/dist/site` directory using Python's `http.server` module for local testing [web/Makefile:63-64]().
*   `test`: Runs native correctness tests for the subtitle-to-subtitle alignment path using `uv` [web/Makefile:69-70](). This verifies the core logic independently of Pyodide.
*   `test-audio`: Runs native correctness tests for the audio path (PCM -> VAD -> align) using `uv` [web/Makefile:73-74]().
*   `test-browser`: Executes headless browser tests using Playwright, loading Pyodide from CDN and installing wheels [web/Makefile:77-80](). This is primarily for CI.
*   `clean`: Removes generated build artifacts, including `web/dist` and `web/vendor/py_sources.json` [web/Makefile:82-83]().
*   `wheels`: Builds both `webrtcvad` and `cchardet` Pyodide WASM wheels [web/Makefile:93-94]().
*   `webrtcvad-wheel`: Builds only the `webrtcvad` WASM wheel [web/Makefile:96-97]().
*   `cchardet-wheel`: Builds only the `cchardet` WASM wheel [web/Makefile:99-100]().

### Diagram: Web Build Process Overview

```mermaid
graph TD
    A[Start Build] --> B{make site};
    B --> C[make vendor];
    C --> D[make vendor-pypi];
    D --> E[scripts/vendor_pypi.sh];
    E --> F[Download PyPI wheels to web/vendor/pypi_wheels];
    C --> G[scripts/vendor.mjs];
    G --> H[Bundle local ffsubsync Python sources];
    H --> I[Bundle web/src/ffsubsync_bridge.py];
    I --> J[Generate ffsubsync/_frozen_version.py];
    J --> K[Bundle web/vendor/pysrc/*.py];
    K --> L[Vendor @ffmpeg/ffmpeg and @ffmpeg/util JS modules];
    L --> M[Generate web/vendor/py_sources.json];
    M --> N[Generate web/vendor/wheels/manifest.json];
    N --> O[Copy index.html, build.config.json to dist/site];
    O --> P[Copy src/ to dist/site/src];
    P --> Q[Copy vendor/ to dist/site/vendor];
    Q --> R[Cache-bust main.js in index.html];
    R --> S[Remove raw bridge source and bytecode];
    S --> T[End Build];

    subgraph "WASM Wheel Building (Optional)"
        W[make wheels] --> X[scripts/build_wheels.sh all];
        X --> Y[setup_toolchain];
        Y --> Z[build_webrtcvad];
        Z --> AA[build_cchardet];
        AA --> BB[Retag and publish wheels to web/vendor/wheels];
    end

    B -- depends on --> C;
    C -- depends on --> D;
    C -- depends on --> G;
    G -- reads --> web/build.config.json;
    G -- reads --> ffsubsync/;
    G -- reads --> web/src/ffsubsync_bridge.py;
    G -- reads --> web/vendor/pysrc/;
    G -- reads --> web/vendor/wheels/;
    E -- reads --> web/build.config.json;
    X -- reads --> web/build.config.json;
    X -- uses --> pyodide-build;
    X -- uses --> emsdk;
    X -- clones --> py-webrtcvad;
    X -- clones --> faust-cchardet;
    X -- writes --> web/vendor/wheels/*.whl;
```
Sources:
*   [web/Makefile:1-103]()
*   [web/build.config.json:1-23]()
*   [web/scripts/vendor.mjs:1-120]()
*   [web/scripts/build_wheels.sh:1-148]()

## Vendoring Scripts

The vendoring process is crucial for making Python code and JavaScript dependencies available to the Pyodide runtime in the browser.

### `scripts/vendor.mjs`

This Node.js script [web/scripts/vendor.mjs:1-120]() performs several key tasks:
1.  **Bundles local `ffsubsync` Python sources**: It reads all `.py` files from the main `ffsubsync/` package directory and the `web/src/ffsubsync_bridge.py` file [web/scripts/vendor.mjs:31-41]().
2.  **Handles versioning**: Since `git` is not available in the browser, it generates a `ffsubsync/_frozen_version.py` module with the current git version (or a placeholder) [web/scripts/vendor.mjs:43-57](). This ensures `ffsubsync.get_version()` works correctly in the browser.
3.  **Bundles pure-Python dependencies**: It includes any `.py` files found in `web/vendor/pysrc/` [web/scripts/vendor.mjs:59-68]().
4.  **Creates `py_sources.json`**: All collected Python source code is written into `web/vendor/py_sources.json` as a JSON object where keys are file paths and values are file contents [web/scripts/vendor.mjs:70-72]().
5.  **Vendors `@ffmpeg/ffmpeg` and `@ffmpeg/util`**: It downloads specific versions of these JavaScript modules from CDN and places them in `web/vendor/ffmpeg/` and `web/vendor/util/` respectively [web/scripts/vendor.mjs:75-101](). This is necessary because `ffmpeg.wasm`'s worker uses relative imports that break when loaded cross-origin.
6.  **Generates `wheels/manifest.json`**: It scans `web/vendor/wheels/` for `.whl` files and creates a `manifest.json` listing them [web/scripts/vendor.mjs:103-110](). This manifest informs the browser which WASM wheels are available.

### `scripts/vendor_pypi.sh`

This bash script, invoked by `make vendor-pypi`, is responsible for downloading pure-Python PyPI packages specified in `build.config.json`'s `vendorPypi` list [web/build.config.json:5]() as wheels. These wheels are stored in `web/vendor/pypi_wheels/`. This pre-vendoring step ensures that Pyodide can install these dependencies without needing to access PyPI at runtime, which can be slow or unreliable in a browser context.

Sources:
*   [web/scripts/vendor.mjs:1-120]()
*   [web/build.config.json:5]()
*   [web/Makefile:44-45]()

## Pyodide WASM Wheel Building

For optimal performance and feature parity with the native CLI, FFSubSync leverages C-extension Python packages like `webrtcvad` (for Voice Activity Detection) and `cchardet` (for encoding detection). These packages need to be cross-compiled to WebAssembly (WASM) for use with Pyodide. This process is handled by `scripts/build_wheels.sh` [web/scripts/build_wheels.sh:1-148]().

### `scripts/build_wheels.sh`

This script automates the cross-compilation of `webrtcvad` and `cchardet` into Pyodide-compatible WASM wheels.

1.  **Configuration Reading**: It reads Pyodide version, `py-webrtcvad` and `faust-cchardet` Git references, and the `pyodideAbiTag` from `web/build.config.json` [web/scripts/build_wheels.sh:25-30]().
2.  **Toolchain Setup (`setup_toolchain`)**:
    *   Installs `pyodide-build` and `wheel` Python packages [web/scripts/build_wheels.sh:43]().
    *   Installs the Emscripten SDK (EMS SDK) matching the pinned Pyodide version using `pyodide xbuildenv install` [web/scripts/build_wheels.sh:44-51]().
    *   Activates the EMS SDK environment [web/scripts/build_wheels.sh:52]().
3.  **`webrtcvad` Wheel Building (`build_webrtcvad`)**:
    *   Clones the `py-webrtcvad` repository at the specified reference [web/scripts/build_wheels.sh:74-75]().
    *   **Patches `typedefs.h`**: `webrtcvad`'s C source code has architecture-specific `#error` directives. The script patches `cbits/webrtc/typedefs.h` to explicitly support `__wasm__`, `__wasm32__`, or `__EMSCRIPTEN__` as a 32-bit, little-endian architecture [web/scripts/build_wheels.sh:78-82]().
    *   Invokes `pyodide build` within the cloned repository to compile the wheel [web/scripts/build_wheels.sh:85]().
4.  **`cchardet` Wheel Building (`build_cchardet`)**:
    *   Clones the `faust-cchardet` repository at the specified reference [web/scripts/build_wheels.sh:92-93]().
    *   **Submodule Initialization**: `faust-cchardet` uses a git submodule for `uchardet`'s C++ sources. The script ensures this submodule is initialized and updated [web/scripts/build_wheels.sh:98-100]().
    *   Invokes `pyodide build` [web/scripts/build_wheels.sh:110]().
5.  **Retagging and Publishing (`retag_and_publish`)**:
    *   Pyodide-build might tag wheels with `pyemscripten_2025_0_wasm32`. The script renames the wheel's platform tag to `pyodide_2025_0_wasm32` [web/scripts/build_wheels.sh:57-62]() to match the ABI tag expected by the pinned Pyodide runtime [web/build.config.json:11]().
    *   Copies the retagged wheel to `web/vendor/wheels/` [web/scripts/build_wheels.sh:63]().
6.  **Error Handling**: The `cchardet` build is treated as best-effort; if it fails, a warning is issued, but the overall wheel build process continues, ensuring the critical `webrtcvad` wheel is still produced [web/scripts/build_wheels.sh:131-139]().

### Diagram: WASM Wheel Building Process

```mermaid
graph TD
    A[Start build_wheels.sh] --> B{Read build.config.json};
    B --> C[Get PYODIDE_VERSION, PY_WEBRTCVAD_REF, FAUST_CCHARDET_REF, PYODIDE_ABI_TAG];
    C --> D[Create web/vendor/wheels directory];
    D --> E[setup_toolchain];
    E --> F[Install pyodide-build, wheel];
    F --> G[pyodide xbuildenv install PYODIDE_VERSION];
    G --> H[Install and activate Emscripten SDK];
    H --> I{Build webrtcvad wheel};
    I --> J[Clone py-webrtcvad repo];
    J --> K[Patch cbits/webrtc/typedefs.h for WASM];
    K --> L[pyodide build in py-webrtcvad];
    L --> M[retag_and_publish webrtcvad wheel];
    M --> N{Build cchardet wheel (best-effort)};
    N --> O[Clone faust-cchardet repo];
    O --> P[git submodule update --init --recursive];
    P --> Q[pyodide build in faust-cchardet];
    Q --> R[retag_and_publish cchardet wheel];
    R --> S[End build_wheels.sh];

    style N fill:#fff,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5;
```
Sources:
*   [web/scripts/build_wheels.sh:1-148]()
*   [web/build.config.json:23]()
*   [web/scripts/build_wheels.sh:43-52]()
*   [web/scripts/build_wheels.sh:74-85]()
*   [web/scripts/build_wheels.sh:92-110]()
*   [web/scripts/build_wheels.sh:57-63]()
*   [web/scripts/build_wheels.sh:131-139]()

## `build-site` CI Workflow

The `build-site.yml` GitHub Actions workflow [web/Makefile:1-103]() automates the building and deployment of the FFSubSync web application to GitHub Pages. It's triggered manually or on pushes to `master` that affect `web/` or `ffsubsync/` directories.

### Workflow Jobs

1.  **`test-native`**:
    *   Runs native correctness tests (`make -C web test` and `make -C web test-audio`) [web/Makefile:69-74]() on an Ubuntu runner [web/Makefile:28-36]().
    *   Ensures the core Python logic works outside the browser environment.
2.  **`build-wheels`**:
    *   Runs on Ubuntu with Python 3.13 (required by Pyodide 0.28.x cross-build environment) [web/Makefile:38-47]().
    *   Executes `make -C web wheels` to build `webrtcvad` and `cchardet` WASM wheels [web/Makefile:48]().
    *   `continue-on-error: true` [web/Makefile:40]() ensures that a failure in wheel building does not block the site deployment, allowing fallback VAD/encoding detection.
    *   Uploads the built wheels as an artifact named `wasm-wheels` [web/Makefile:49-53]().
3.  **`test-browser`**:
    *   Depends on `build-wheels` to potentially fetch WASM wheels [web/Makefile:58-59]().
    *   Downloads the `wasm-wheels` artifact if available [web/Makefile:68-72]().
    *   Installs Playwright and runs headless browser tests (`make -C web test-browser`) [web/Makefile:73-79](). This verifies the Pyodide integration and functionality in a browser.
4.  **`build-site`**:
    *   Depends on `test-native` and `build-wheels` [web/Makefile:83]().
    *   Downloads the `wasm-wheels` artifact [web/Makefile:92-96]().
    *   Executes `make -C web site` to assemble the static web application bundle [web/Makefile:99]().
    *   Uploads the `web/dist/site` directory as a GitHub Pages artifact [web/Makefile:100-102]().
5.  **`deploy`**:
    *   Depends on `build-site` and `test-browser` [web/Makefile:103]().
    *   Only runs on `workflow_dispatch` or pushes to `master` [web/Makefile:103]().
    *   Uses `actions/deploy-pages@v4` to deploy the uploaded artifact to GitHub Pages [web/Makefile:103]().

### Diagram: `build-site` CI Workflow

```mermaid
graph TD
    A[Trigger: Push to master or workflow_dispatch] --> B(test-native);
    A --> C(build-wheels);
    C --> D(test-browser);
    B --> E(build-site);
    C --> E;
    D --> F(deploy);
    E --> F;

    subgraph "test-native Job"
        B1[Checkout code] --> B2[Setup uv] --> B3[make web test];
        B3 --> B4[make web test-audio];
    end

    subgraph "build-wheels Job"
        C1[Checkout code] --> C2[Setup Python 3.13];
        C2 --> C3[make web wheels];
        C3 --> C4[Upload wasm-wheels artifact];
        style C stroke-dasharray: 5 5;
    end

    subgraph "test-browser Job"
        D1[Checkout code] --> D2[Setup Node.js] --> D3[Setup Python];
        D3 --> D4[Download wasm-wheels artifact];
        D4 --> D5[Install Playwright];
        D5 --> D6[make web test-browser];
    end

    subgraph "build-site Job"
        E1[Checkout code] --> E2[Setup Node.js] --> E3[Setup Python];
        E3 --> E4[Download wasm-wheels artifact];
        E4 --> E5[make web site];
        E5 --> E6[Upload pages artifact];
    end

    subgraph "deploy Job"
        F1[Deploy to GitHub Pages];
    end
```
Sources:
*   [.github/workflows/build-site.yml:1-114]()
*   [web/Makefile:69-74]()
*   [web/Makefile:38-47]()
*   [web/Makefile:48]()
*   [web/Makefile:40]()
*   [web/Makefile:49-53]()
*   [web/Makefile:58-59]()
*   [web/Makefile:68-72]()
*   [web/Makefile:73-79]()
*   [web/Makefile:83]()
*   [web/Makefile:92-96]()
*   [web/Makefile:99]()
*   [web/Makefile:100-102]()
*   [web/Makefile:103]()
*   [web/Makefile:103]()
*   [web/Makefile:103]()

---

# Page: Browser Audio Decoding and Web Tests

# Browser Audio Decoding and Web Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/scripts/vendor_pypi.sh](web/scripts/vendor_pypi.sh)
- [web/src/ffmpeg_decode.mjs](web/src/ffmpeg_decode.mjs)
- [web/tests/browser_audio.mjs](web/tests/browser_audio.mjs)
- [web/tests/browser_sync.mjs](web/tests/browser_sync.mjs)
- [web/vendor/pysrc/README.md](web/vendor/pysrc/README.md)
- [web/vendor/pysrc/srt.py](web/vendor/pysrc/srt.py)

</details>



This page details the implementation of PCM audio decoding in the browser using `ffmpeg.wasm` and the associated web-based test harnesses. It covers the `ffmpeg_decode.mjs` module, which handles audio decoding on the main thread, and the `web/tests` directory, which contains both browser-based and native test suites for the web application.

## Browser Audio Decoding with `ffmpeg.wasm`

The `ffmpeg_decode.mjs` module [web/src/ffmpeg_decode.mjs:1-81]() provides functionality to decode local video or audio files into mono s16le PCM format directly within the browser. This is achieved by leveraging `ffmpeg.wasm`, a WebAssembly port of FFmpeg. A key feature of this implementation is its ability to handle large files without loading the entire content into memory, thanks to `WORKERFS` and `File.slice()`.

### Implementation Details

The core logic resides in two asynchronous functions: `getFfmpeg` and `decodeAudioToPcm`.

#### `getFfmpeg`

The `getFfmpeg` function [web/src/ffmpeg_decode.mjs:12-30]() is responsible for lazily loading and initializing the `ffmpeg.wasm` instance.

```mermaid
graph TD
    A[Call getFfmpeg(cfg, status)] --> B{_ffmpegPromise exists?};
    B -- Yes --> C[Return _ffmpegPromise];
    B -- No --> D[Initialize _ffmpegPromise];
    D --> E[status("loading ffmpeg.wasm…")];
    E --> F[Import FFmpeg from cfg.module];
    F --> G[Import toBlobURL from cfg.util];
    G --> H[Create new FFmpeg instance];
    H --> I[Resolve coreURL and wasmURL from CDN];
    I --> J[ffmpeg.load({ coreURL, wasmURL })];
    J --> K[Return ffmpeg instance];
    K --> C;
```

**Diagram: `getFfmpeg` Initialization Flow**

This function ensures that `ffmpeg.wasm` is loaded only once and memoized for subsequent calls. It fetches the FFmpeg core JavaScript and WebAssembly files from a CDN, converting them to Blob URLs to ensure they are treated as same-origin resources. This is crucial because `@ffmpeg/ffmpeg`'s worker uses relative imports [web/src/ffmpeg_decode.mjs:17-18]().

Sources:
- [web/src/ffmpeg_decode.mjs:12-30]()

#### `decodeAudioToPcm`

The `decodeAudioToPcm` function [web/src/ffmpeg_decode.mjs:32-81]() performs the actual audio decoding.

```mermaid
graph TD
    A[Call decodeAudioToPcm(cfg, file, options)] --> B[Get ffmpeg instance via getFfmpeg];
    B --> C[Define frameRate, mountDir, outPath];
    C --> D[Construct mounted path for file];
    D --> E[status("decoding audio…")];
    E --> F{onProgress callback?};
    F -- Yes --> G[Attach progress listener to ffmpeg];
    F -- No --> H[Continue];
    G --> H;
    H --> I[Try to create mountDir];
    I --> J[Mount file to WORKERFS];
    J --> K[Construct ffmpeg arguments];
    K --> L[Execute ffmpeg.exec(args)];
    L -- Success (code 0) --> M[Read decoded data from outPath];
    L -- Failure (code != 0) --> N[Throw Error];
    M --> O[Return data (Uint8Array)];
    O --> P[Finally block];
    N --> P;
    P --> Q{onProgress callback?};
    Q -- Yes --> R[Remove progress listener];
    Q -- No --> S[Continue];
    R --> S;
    S --> T[Delete outPath];
    T --> U[Unmount mountDir];
```

**Diagram: `decodeAudioToPcm` Data Flow**

This function takes a `File` object and configuration, then orchestrates the decoding process:
1.  **FFmpeg Instance**: It first obtains the `ffmpeg` instance using `getFfmpeg` [web/src/ffmpeg_decode.mjs:33]().
2.  **Configuration**: It sets the target `frameRate` (defaulting to 16000 Hz) [web/src/ffmpeg_decode.mjs:34]().
3.  **WORKERFS Mounting**: The input `File` is mounted into FFmpeg's virtual filesystem (`WORKERFS`) at `/mnt` [web/src/ffmpeg_decode.mjs:51](). This allows FFmpeg to access the file lazily using `File.slice()`, preventing large files from being fully loaded into memory [web/src/ffmpeg_decode.mjs:1-4]().
4.  **Progress Reporting**: An optional `onProgress` callback can be provided to receive updates on the decoding progress [web/src/ffmpeg_decode.mjs:43-44]().
5.  **FFmpeg Execution**: It constructs a series of FFmpeg command-line arguments [web/src/ffmpeg_decode.mjs:53-63]() to:
    *   Disable standard input (`-nostdin`).
    *   Specify the input file (`-i mounted`).
    *   Optionally map a specific stream (`-map stream`).
    *   Disable video output (`-vn`).
    *   Set audio channels to mono (`-ac 1`).
    *   Resample audio asynchronously (`-af aresample=async=1`).
    *   Set the audio sample rate (`-ar frameRate`).
    *   Specify output format as signed 16-bit little-endian PCM (`-f s16le`).
    *   Set the audio codec to PCM s16le (`-acodec pcm_s16le`).
    *   Define the output path (`outPath`).
6.  **Result Retrieval**: After `ffmpeg.exec()` completes, the decoded PCM data is read from `outPath` as a `Uint8Array` [web/src/ffmpeg_decode.mjs:66]().
7.  **Cleanup**: A `finally` block ensures that the progress listener is removed, the output file is deleted, and the mounted directory is unmounted, regardless of success or failure [web/src/ffmpeg_decode.mjs:68-79]().

Sources:
- [web/src/ffmpeg_decode.mjs:32-81]()

## Web Test Harnesses

The `web/tests` directory contains two primary test suites for the browser application: `browser_sync.mjs` and `browser_audio.mjs`. Both use Playwright to drive a headless Chromium browser, simulating user interaction and asserting expected outcomes. They rely on a local HTTP server to serve the `dist/site` content.

### `browser_sync.mjs`: Full Pyodide Path Test

The `browser_sync.mjs` script [web/tests/browser_sync.mjs:1-124]() performs an end-to-end test of the Pyodide-based subtitle synchronization. It simulates a scenario where two synthetic SRT files, offset by a known amount, are provided to the web UI, and the detected offset is then verified.

#### Test Flow

```mermaid
graph TD
    A[Start browser_sync.mjs] --> B[Initialize Playwright Chromium];
    B --> C[Create temporary directory];
    C --> D[Generate reference.srt (offset 0.0s)];
    D --> E[Generate input.srt (offset 5.0s)];
    E --> F[Start local HTTP server for dist/site];
    F --> G[Launch headless Chromium browser];
    G --> H[Open new page];
    H --> I[Navigate to http://localhost:PORT/index.html];
    I --> J[Wait for Pyodide engine to be "Ready"];
    J --> K[Set #ref-file input to reference.srt];
    K --> L[Set #input-file input to input.srt];
    L --> M[Click #sync-btn];
    M --> N[Wait for #result to be visible];
    N --> O[Extract offset from #offset textContent];
    O --> P{Detected offset matches EXPECTED_OFFSET?};
    P -- Yes --> Q[Log "PASS"];
    P -- No --> R[Log "FAIL" and throw error];
    Q --> S[Cleanup: close browser, stop server, remove temp files];
    R --> S;
    S --> T[Exit with status 0 (pass) or 1 (fail)];
```

**Diagram: `browser_sync.mjs` Test Flow**

Key aspects:
*   **Synthetic SRT Generation**: The `makeSrt` function [web/tests/browser_sync.mjs:37-44]() creates SRT content with a specified time offset.
*   **Local Server**: A simple Node.js HTTP server [web/tests/browser_sync.mjs:46-61]() serves files from the `dist/site` directory, mimicking a deployed web application.
*   **Playwright Interaction**: Playwright is used to:
    *   Launch a browser [web/tests/browser_sync.mjs:81]().
    *   Navigate to the local server's `index.html` [web/tests/browser_sync.mjs:88]().
    *   Wait for the Pyodide engine to report "Ready" [web/tests/browser_sync.mjs:92-100]().
    *   Upload the synthetic SRT files to the UI's file input elements [web/tests/browser_sync.mjs:101-102]().
    *   Click the "Sync" button [web/tests/browser_sync.mjs:103]().
    *   Wait for the synchronization result to appear [web/tests/browser_sync.mjs:104]().
    *   Extract and parse the detected offset from the UI [web/tests/browser_sync.mjs:105-108]().
*   **Assertion**: The extracted offset is compared against `EXPECTED_OFFSET` (-5.0 seconds) with a tolerance of 0.25 seconds [web/tests/browser_sync.mjs:109-112]().
*   **Error Handling**: Includes robust error handling and cleanup [web/tests/browser_sync.mjs:114-120]().

Sources:
- [web/tests/browser_sync.mjs:1-124]()
- [web/tests/browser_sync.mjs:37-44]()
- [web/tests/browser_sync.mjs:46-61]()
- [web/tests/browser_sync.mjs:81]()
- [web/tests/browser_sync.mjs:88]()
- [web/tests/browser_sync.mjs:92-100]()
- [web/tests/browser_sync.mjs:101-102]()
- [web/tests/browser_sync.mjs:103]()
- [web/tests/browser_sync.mjs:104]()
- [web/tests/browser_sync.mjs:105-108]()
- [web/tests/browser_sync.mjs:109-112]()
- [web/tests/browser_sync.mjs:114-120]()

### `browser_audio.mjs`: Full Audio Path Test

The `browser_audio.mjs` script [web/tests/browser_audio.mjs:1-105]() extends the browser testing to include the audio decoding path. It verifies the entire pipeline: `ffmpeg.wasm` decoding, `webrtcvad` (WebAssembly wheel) for Voice Activity Detection (VAD), and the final alignment.

#### Test Flow

```mermaid
graph TD
    A[Start browser_audio.mjs] --> B[Initialize Playwright Chromium];
    B --> C[Start local HTTP server for dist/site];
    C --> D[Launch headless Chromium browser];
    D --> E[Open new page];
    E --> F[Navigate to http://localhost:PORT/index.html];
    F --> G[Wait for Pyodide engine to be "Ready"];
    G --> H[Check "video" radio button for reference type];
    H --> I[Generate synthetic WAV audio (reference.wav)];
    I --> J[Set #ref-file input to reference.wav];
    J --> K[Generate synthetic SRT (input.srt, offset 5.0s)];
    K --> L[Set #input-file input to input.srt];
    L --> M[Click #sync-btn];
    M --> N[Wait for #result to be visible];
    N --> O[Extract offset from #offset textContent];
    O --> P{Detected offset matches EXPECTED (-5.0s)?};
    P -- Yes --> Q[Log "PASS"];
    P -- No --> R[Log "FAIL" and throw error];
    Q --> S[Cleanup: close browser, stop server];
    R --> S;
    S --> T[Exit with status 0 (pass) or 1 (fail)];
```

**Diagram: `browser_audio.mjs` Test Flow**

Key aspects:
*   **Synthetic WAV Generation**: The `makeWav` function [web/tests/browser_audio.mjs:32-51]() creates a WAV file with speech-band energy during known cue intervals. This WAV file serves as the audio reference.
*   **SRT Generation**: Similar to `browser_sync.mjs`, `makeSrt` [web/tests/browser_audio.mjs:27-30]() generates a synthetic SRT with a known offset.
*   **Playwright Interaction**:
    *   It checks the "video" radio button to indicate an audio/video reference [web/tests/browser_audio.mjs:85]().
    *   The generated WAV and SRT files are provided as input [web/tests/browser_audio.mjs:86-87]().
    *   The script monitors the status text on the page to track the Pyodide engine's readiness and overall progress [web/tests/browser_audio.mjs:71-76]().
*   **Assertion**: The detected offset is compared against `EXPECTED` (-5.0 seconds) with a tolerance of 0.3 seconds [web/tests/browser_audio.mjs:94-96]().
*   **Dependencies**: This test requires the `webrtcvad` wheel to be present in `dist/site` (built via `make wheels`) and network access for Pyodide CDN resources [web/tests/browser_audio.mjs:5-6]().

Sources:
- [web/tests/browser_audio.mjs:1-105]()
- [web/tests/browser_audio.mjs:5-6]()
- [web/tests/browser_audio.mjs:27-30]()
- [web/tests/browser_audio.mjs:32-51]()
- [web/tests/browser_audio.mjs:71-76]()
- [web/tests/browser_audio.mjs:85]()
- [web/tests/browser_audio.mjs:86-87]()
- [web/tests/browser_audio.mjs:94-96]()

### Vendored Pure-Python Modules

The `web/vendor/pysrc` directory [web/vendor/pysrc/README.md:1-12]() contains pure-Python modules that are dependencies of `ffsubsync` but are published on PyPI as `sdist` (source distribution) only. Since `micropip` (used by Pyodide) installs wheels, these modules cannot be fetched at runtime. Therefore, their source code is bundled directly into the Pyodide filesystem during the build process via `scripts/vendor.mjs`.

An example is `srt.py` [web/vendor/pysrc/srt.py:1-191](), which is a single-module SRT parser/composer.

The `vendor_pypi.sh` script [web/scripts/vendor_pypi.sh:1-39]() downloads pure-Python PyPI dependencies and their transitive dependencies as universal wheels into `vendor/wheels/`. This ensures that the site can install them offline via `micropip`, avoiding runtime PyPI access.

Sources:
- [web/vendor/pysrc/README.md:1-12]()
- [web/vendor/pysrc/srt.py:1-191]()
- [web/scripts/vendor_pypi.sh:1-39]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Makefile](Makefile)
- [ffsubsync/file_utils.py](ffsubsync/file_utils.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/blacken.sh](scripts/blacken.sh)
- [scripts/bump-version.py](scripts/bump-version.py)
- [scripts/deploy.sh](scripts/deploy.sh)

</details>



This page documents how to set up and configure a development environment for contributing to the FFSubSync project. It covers the prerequisites, installation steps, development tools, and workflow recommendations for effective development. For information about the testing framework, see [Testing Framework](#5.1), and for CI/CD configuration, see [Continuous Integration](#5.2).

## Prerequisites

Before setting up the development environment, ensure you have the following prerequisites installed:

1. **Python**: Version 3.6 or higher (supports Python 3.6-3.13)
2. **ffmpeg**: Required for audio extraction functionality
3. **Git**: Required for version control

### Installing Prerequisites

#### FFmpeg Installation

Install ffmpeg according to your operating system:

```bash
# macOS (using Homebrew)
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html and add to PATH
```

> **Note**: For Windows users, make sure `ffmpeg` is on your system PATH and can be referenced from the command line.

```mermaid
flowchart LR
    subgraph "Prerequisites"
        Python["Python 3.6+"] --> DevEnv["Development Environment"]
        FFmpeg["ffmpeg binary"] --> DevEnv
        Git["Git"] --> DevEnv
    end
```

Sources: []()

## Getting the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/smacke/ffsubsync.git
cd ffsubsync
```

## Development Environment Setup

It's recommended to use a virtual environment for development to isolate dependencies. Here's how to set up the development environment:

```mermaid
flowchart TD
    Clone["Clone Repository"] --> CreateVenv["Create Virtual Environment"]
    CreateVenv --> InstallDev["Install Development Dependencies"]
    InstallDev --> InstallPkg["Install Package in Development Mode"]
    InstallPkg --> Ready["Ready for Development"]
```

### Setting Up a Virtual Environment

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Installing Dependencies

FFSubSync has two types of dependencies:
1. Runtime dependencies (required for the application to run)
2. Development dependencies (required for development, testing, etc.)

```bash
# Install runtime dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Install the package in development mode
pip install -e .
```

The primary runtime dependencies include:

| Dependency | Purpose |
|------------|---------|
| ffmpeg-python | Interface with FFmpeg for audio extraction |
| webrtcvad or webrtcvad-wheels | Voice Activity Detection |
| auditok | Alternative audio detection method |
| numpy | Numerical processing and FFT-based alignment |
| srt | Processing SRT subtitle files |
| pysubs2 | Additional subtitle format support |
| rich | Terminal formatting and UI |
| tqdm | Progress bars |

Sources: []()

## Development Tools

FFSubSync uses several tools to maintain code quality and consistency. These tools are listed in `requirements-dev.txt` [requirements-dev.txt:1-9]() and integrated into the `Makefile` for easy execution.

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        Black["black: Code Formatter"] --> CodeQuality["Code Quality Checks"]
        Mypy["mypy: Type Checker"] --> CodeQuality
        Pytest["pytest: Testing Framework"] --> CodeQuality
        Flake8["flake8: Linter"] --> CodeQuality
    end

    CodeQuality --> CI["GitHub Actions CI"]
```

### Code Formatting

The project uses [black](https://github.com/psf/black) for code formatting. The `Makefile` provides targets for formatting and checking:

```bash
# Format all Python files in the project
make black

# Check if files are formatted correctly without changing them
make blackcheck
```
The `black` target executes `scripts/blacken.sh` [Makefile:16](), which in turn runs `black` on the `ffsubsync` and `tests` directories [scripts/blacken.sh:6-7]().

Sources: [requirements-dev.txt:1](), [Makefile:16-20](), [scripts/blacken.sh:1-7]()

### Type Checking

FFSubSync uses [mypy](http://mypy-lang.org/) for static type checking. The `Makefile` includes a target for this:

```bash
# Run type checking
make typecheck
```
This command executes `mypy ffsubsync` [Makefile:26]().

Sources: [requirements-dev.txt:3](), [Makefile:25-27]()

### Linting

Use [flake8](https://flake8.pycqa.org/en/latest/) to lint the code. The `Makefile` provides a `lint` target:

```bash
make lint
```
This target simply runs `flake8` [Makefile:23]().

Sources: [requirements-dev.txt:2](), [Makefile:22-24]()

## Development Workflow

The typical development workflow involves:

1. Creating a feature branch
2. Making code changes
3. Running tests locally
4. Submitting a pull request

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CreateBranch["Create Feature Branch"] --> MakeChanges["Make Code Changes"]
        MakeChanges --> RunTests["Run Tests (make check_no_typing)"]
        RunTests --> Formatting["Run Code Formatting (make black)"]
        Formatting --> TypeChecking["Run Type Checking (make typecheck)"]
        TypeChecking --> Linting["Run Linting (make lint)"]
        Linting --> SubmitPR["Submit Pull Request"]
        SubmitPR --> CI["CI Runs Checks"]
        CI --> Review["Code Review"]
        Review --> Merge["Merge to main"]
    end
```

### Running Tests

Run the test suite to ensure your changes don't break existing functionality. The `Makefile` provides targets for running tests:

```bash
# Run all tests and checks (blackcheck, typecheck, check_no_typing)
make test

# Run tests with coverage report, omitting specific files
make check_no_typing
```
The `check_no_typing` target runs `pytest --cov-config=.coveragerc --cov=ffsubsync` [Makefile:29](). The `.coveragerc` file specifies files to omit from coverage reports, such as `ffsubsync/ffsubsync_gui.py` and version files [.coveragerc:2](). For more details, see [Testing Framework](#5.1).

Sources: [requirements-dev.txt:4-5](), [Makefile:28-34](), [.coveragerc:1-2]()

### Running the Application in Development Mode

When developing, you can run the application directly from your development environment:

```bash
# Run using Python
python -m ffsubsync.main video.mp4 -i unsynchronized.srt -o synchronized.srt

# Or use the development version of the entry points
python -m ffsubsync.main --help
```

Sources: []()

## Package Structure and Components

Understanding the package structure helps navigate the codebase:

```mermaid
graph TD
    subgraph "Development Package Structure"
        Root["ffsubsync/"] --> Main["main.py: CLI Entry Point"]
        Root --> Speech["speech_transformers.py: Speech Detection"]
        Root --> Subtitles["subtitle_parser.py: Subtitle Processing"]
        Root --> Aligners["aligners.py: Alignment Algorithms"]
        Root --> VAD["vad.py: Voice Activity Detection"] 
        Root --> FileUtils["file_utils.py: File Handling"]
        
        Main --> CLI["CLI Handling"]
        Speech --> VideoTransformer["VideoSpeechTransformer: Extract Speech from Video"]
        Speech --> SubTransformer["SubtitleSpeechTransformer: Extract Speech from Subtitles"]
        VAD --> WebRTC["WebRTCVAD"]
        VAD --> Auditok["AuditokVAD"]
        VAD --> Silero["SileroVAD"]
        
        Aligners --> FFTAligner["FFTAligner: FFT-Based Alignment"]
        Aligners --> MaxScoreAligner["MaxScoreAligner"]
        
        Subtitles --> GenericParser["GenericSubtitleParser"]
        Subtitles --> SubtitleShifting["Subtitle Offset Application"]

        FileUtils --> OpenFileContextManager["open_file: Context Manager for File/URL Handling"]
    end
```

The `ffsubsync/file_utils.py` module provides the `open_file` context manager [ffsubsync/file_utils.py:8-11](), which handles opening local files, standard input/output streams, and remote URLs [ffsubsync/file_utils.py:15-28](). This utility simplifies file access across various input types.

Sources: [ffsubsync/file_utils.py:1-37]()

## Entry Points and Integration

FFSubSync provides multiple entry points that all invoke the same main function:

```mermaid
flowchart TD
    subgraph "Development Entry Points"
        FFS["ffs command"] --> Main["ffsubsync.main.main()"]
        SubSync["subsync command"] --> Main
        FFSubSync["ffsubsync command"] --> Main
        DevRun["python -m ffsubsync.main"] --> Main
    end
    
    Main --> Execution["Command Execution"]
```

When developing new features or fixing bugs, understanding how these entry points connect to the core functionality is essential.

Sources: []()

## Versioning

FFSubSync uses [versioneer](https://github.com/python-versioneer/python-versioneer) for version management, which automatically extracts version information from git tags. This is important to understand when making releases or when testing different versions of the package during development. The `scripts/bump-version.py` script [scripts/bump-version.py:1-19]() is used to increment the version and create a git tag. The `Makefile` includes a `bump` target to execute this script [Makefile:10-11]().

For more details on version management, see [Version Management](#6.1).

Sources: [requirements-dev.txt:9](), [scripts/bump-version.py:1-19](), [Makefile:10-11]()

## Contribution Workflow

Contributions are welcome! Please adhere to the [CODE_OF_CONDUCT.md]() [CODE_OF_CONDUCT.md:1-76]() and follow these general steps:

1.  **Fork the repository** and create a new branch for your feature or bug fix.
2.  **Implement your changes**, ensuring they align with the project's coding standards (checked by `black`, `flake8`, `mypy`).
3.  **Write or update tests** to cover your changes.
4.  **Run all local checks** (`make test`) to ensure everything passes.
5.  **Commit your changes** with a clear and concise message.
6.  **Push your branch** to your fork.
7.  **Open a Pull Request** against the `main` branch of the original repository.

The `scripts/deploy.sh` script [scripts/deploy.sh:1-43]() is used for releasing new versions, which includes checks for a clean working tree and a tagged revision before uploading to PyPI. This script also handles updating the `latest` branch.

Sources: [CODE_OF_CONDUCT.md:1-76](), [scripts/deploy.sh:1-43]()

## Troubleshooting Development Issues

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Ensure ffmpeg is installed and available on PATH |
| Missing dependencies | Run `pip install -r requirements.txt` and `pip install -r requirements-dev.txt` |
| Tests failing | Check output for specific errors, ensure all dependencies are installed |
| Type errors | Run `make typecheck` to identify type issues |
| Code formatting issues | Run `make black` to fix formatting |

## Additional Resources

For developers, these additional resources may be helpful:

1.  [Testing Framework](#5.1) — Unit and integration test architecture, pytest markers, test-data submodule, and per-feature test modules.
2.  [Continuous Integration](#5.2) — GitHub Actions workflows: CI matrix, build, docker-publish, and coverage reporting.
3.  [Core System Architecture](#2) - Understand the overall system design
4.  [Speech Detection](#2.1) - Details on the speech detection subsystem
5.  [Alignment Algorithm](#2.3) - Information about the FFT-based alignment algorithm
6.  [Package Structure and Distribution](#6) - Documentation on the package structure

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [pytest.ini](pytest.ini)
- [tests/test_autodetect.py](tests/test_autodetect.py)
- [tests/test_integration.py](tests/test_integration.py)
- [tests/test_metadata.py](tests/test_metadata.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_subtitles.py](tests/test_subtitles.py)

</details>



This page documents the testing architecture and infrastructure used in the FFSubSync project. It covers the organization of unit and integration tests, test execution, and how the continuous integration system validates code quality. For information about the development environment setup and tools, see [Browser (WebAssembly) Application](#4), and for CI/CD workflow details, see [Web Build and Vendoring Pipeline](#4.2).

## Overview

FFSubSync employs a comprehensive testing framework based on pytest. The testing strategy includes both unit tests that verify isolated components and integration tests that validate the system's end-to-end functionality against real-world examples.

```mermaid
flowchart TD
    subgraph "Testing Framework Overview"
        UT["Unit Tests"] --> SUB["Subtitle Processing"]
        UT --> ALG["Alignment Algorithms"]
        UT --> SPE["Speech Extraction"]
        UT --> AUTODETECT["Auto-detection Logic"]
        UT --> METADATA["Metadata Filtering"]
        
        IT["Integration Tests"] --> CONFIG["YAML Configuration"]
        IT --> TESTDATA["Test Data Repository"]
        
        CI["Continuous Integration"] --> PYTEST["pytest"]
        PYTEST --> UT
        PYTEST --> IT
        
        COV["Coverage Reporting"] --> CODECOV["Codecov Service"]
    end
```

Sources: [tests/test_subtitles.py](), [tests/test_integration.py](), [tests/test_autodetect.py](), [tests/test_metadata.py]()

## Unit Testing Structure

The unit testing framework focuses on validating individual components of the synchronization pipeline in isolation. Each test file corresponds to a core functionality area in the codebase.

```mermaid
flowchart LR
    subgraph "Unit Tests"
        direction TB
        SUB["tests/test_subtitles.py"] --> |"Tests"| GenericSubtitleParser["GenericSubtitleParser"]
        SUB --> |"Tests"| SubtitleShifter["SubtitleShifter"]
        SUB --> |"Tests"| SubtitleSpeechTransformer["SubtitleSpeechTransformer"]
        
        ALG["tests/test_alignment.py"] --> |"Tests"| FFTAligner["FFTAligner"]
        ALG --> |"Tests"| MaxScoreAligner["MaxScoreAligner"]

        AUTODETECT["tests/test_autodetect.py"] --> |"Tests"| _detect_srtin_from_reference["_detect_srtin_from_reference"]
        AUTODETECT --> |"Tests"| _resolve_srtout["_resolve_srtout"]
        AUTODETECT --> |"Tests"| validate_args["validate_args"]

        METADATA["tests/test_metadata.py"] --> |"Tests"| _is_metadata["_is_metadata"]
        METADATA --> |"Tests"| SubtitleSpeechTransformer_metadata["SubtitleSpeechTransformer (metadata handling)"]
        
        MISC["tests/test_misc.py"] --> |"Tests"| make_version_tuple["make_version_tuple"]
    end
    
    subgraph "Test Fixtures"
        FAKE_SRT["fake_srt (BytesIO)"]
        MEDIA_DIR["media_dir (tmp_path)"]
        PARAM["Parameterized Test Cases"]
    end
    
    FAKE_SRT --> SUB
    FAKE_SRT --> METADATA
    MEDIA_DIR --> AUTODETECT
    PARAM --> SUB
    PARAM --> ALG
    PARAM --> AUTODETECT
    PARAM --> METADATA
    PARAM --> MISC
```

Sources: [tests/test_subtitles.py](), [tests/test_alignment.py](), [tests/test_autodetect.py](), [tests/test_metadata.py](), [tests/test_misc.py]()

### Subtitle Processing Tests

The subtitle processing tests verify the correct parsing, transformation, and manipulation of subtitle files. These tests focus on the functionality of `GenericSubtitleParser` [ffsubsync/subtitle_parser.py](), `SubtitleShifter` [ffsubsync/subtitle_transformers.py](), and `SubtitleSpeechTransformer` [ffsubsync/speech_transformers.py]() classes.

Key aspects tested include:

- Subtitle parsing with different start time offsets (`start_seconds` parameter) [tests/test_subtitles.py:35-47]()
- Maximum subtitle duration filtering (`max_subtitle_seconds` parameter) [tests/test_subtitles.py:49-55]()
- Character encoding detection and handling [tests/test_subtitles.py:58-68]()
- Subtitle time shifting functionality [tests/test_subtitles.py:70-89]()
- Speech extraction from subtitle timing information [tests/test_subtitles.py:91-116]()

Test cases use a sample SRT string and are parameterized to test various configurations:

```python
fake_srt = b"""1
00:00:00,178 --> 00:00:01,1416
<i>Previously on "Your favorite TV show..."</i>

2
00:00:01,1828 --> 00:00:04,549
Oh hi, Mark.

3
00:00:04,653 --> 00:00:03,3062
You are tearing me apart, Lisa!
"""
```

Sources: [tests/test_subtitles.py:14-25]()

### Alignment Algorithm Tests

The alignment tests verify the core synchronization algorithms that determine the time offset between video and subtitle speech patterns. Tests focus on the `FFTAligner` and `MaxScoreAligner` classes.

Tests use parameterized simple binary patterns to verify that the aligners correctly detect offsets:

```python
@pytest.mark.parametrize(
    "s1, s2, true_offset",
    [("111001", "11001", -1), ("1001", "1001", 0), ("10010", "01001", 1)],
)
def test_fft_alignment(s1, s2, true_offset):
    assert FFTAligner().fit_transform(s2, s1) == true_offset
    assert MaxScoreAligner(FFTAligner).fit_transform(s2, s1)[0][1] == true_offset
    assert MaxScoreAligner(FFTAligner()).fit_transform(s2, s1)[0][1] == true_offset
```

Sources: [tests/test_alignment.py:1-14]()

### Auto-detection Logic Tests

The `tests/test_autodetect.py` module focuses on validating the automatic subtitle detection and output resolution logic. This includes functions like `_detect_srtin_from_reference` [ffsubsync/ffsubsync.py:200-230](), `_resolve_srtout` [ffsubsync/ffsubsync.py:233-247](), and `validate_args` [ffsubsync/ffsubsync.py:250-290]().

Key test scenarios include:
- Detecting matching SRT files based on filename [tests/test_autodetect.py:36-41]()
- Independence of detection from the current working directory [tests/test_autodetect.py:44-51]()
- Excluding the reference file itself if it's an SRT [tests/test_autodetect.py:54-59]()
- Handling cases where no matching SRTs are found [tests/test_autodetect.py:62-67]()
- Validation of command-line arguments, including `overwrite_input` and `auto_srtout` [tests/test_autodetect.py:77-94]()
- Behavior when `stdin` is piped [tests/test_autodetect.py:102-108]()

A `media_dir` pytest fixture [tests/test_autodetect.py:20-33]() is used to create a temporary directory structure with various media and subtitle files for these tests.

Sources: [tests/test_autodetect.py]()

### Metadata Filtering Tests

The `tests/test_metadata.py` module verifies the functionality of identifying and handling non-dialogue metadata within subtitles. This is primarily handled by the `_is_metadata` function [ffsubsync/speech_transformers.py:100-119]() and its integration with `SubtitleSpeechTransformer` [ffsubsync/speech_transformers.py:122-130]().

Tests cover:
- Detection of common non-dialogue cues like `[music]`, `(applause)`, `{laughter}` [tests/test_metadata.py:13-34]()
- Ensuring actual dialogue, even with markup, is not flagged as metadata [tests/test_metadata.py:37-45]()
- Specific boundary-only heuristics for certain phrases [tests/test_metadata.py:48-57]()
- Verifying that non-dialogue lines contribute no speech signal but are not dropped from the subtitle list [tests/test_metadata.py:70-81]()

Sources: [tests/test_metadata.py]()

## Integration Testing

Integration tests validate the end-to-end functionality of FFSubSync by running the complete subtitle synchronization process on real media and subtitle files. These tests are configuration-driven and use a dedicated test data repository.

```mermaid
flowchart TD
    subgraph "Integration Test Flow"
        CONFIG["test-data/integration-testing-config.yaml"] --> gen_synctest_configs["gen_synctest_configs()"]
        gen_synctest_configs --> PARAMETRIZE["@pytest.mark.parametrize"]
        PARAMETRIZE --> test_sync_matches_ground_truth["test_sync_matches_ground_truth()"]
        
        test_sync_matches_ground_truth --> ffsubsync_run["ffsubsync.run()"]
        
        subgraph "Inputs"
            REF_MEDIA["Reference Media (test-data)"]
            UNSYNCED_SRT["Unsynchronized SRT (test-data)"]
            EXTRA_ARGS["CLI Arguments"]
        end
        
        REF_MEDIA --> ffsubsync_run
        UNSYNCED_SRT --> ffsubsync_run
        EXTRA_ARGS --> ffsubsync_run
        
        ffsubsync_run --> TEMP_SRTOUT["Temporary Output SRT"]
        
        subgraph "Validation"
            GROUND_TRUTH_SRT["Expected Synchronized SRT (test-data)"]
            timestamps_roughly_match["timestamps_roughly_match()"]
            detected_encoding["detected_encoding()"]
        end
        
        TEMP_SRTOUT --> timestamps_roughly_match
        GROUND_TRUTH_SRT --> timestamps_roughly_match
        UNSYNCED_SRT --> detected_encoding
        
        timestamps_roughly_match --> ASSERT_TIMESTAMPS["Assert Timestamps Match"]
        detected_encoding --> ASSERT_ENCODING["Assert Encoding Detected"]
        
        ASSERT_TIMESTAMPS & ASSERT_ENCODING --> TEST_PASS_FAIL["Test Pass/Fail"]
    end
```

Sources: [tests/test_integration.py]()

### Configuration-Driven Testing

Integration tests are defined in a YAML configuration file (`test-data/integration-testing-config.yaml`) that specifies test cases with:

- Reference media files (video/audio)
- Unsynchronized subtitle files
- Expected synchronized subtitle files
- Additional command-line arguments
- Optional settings like encoding detection validation

The test framework parses this configuration and generates pytest test cases dynamically using `gen_synctest_configs` [tests/test_integration.py:30-55]():

```python
def gen_synctest_configs():
    def test_path(fname):
        return os.path.join("test-data", fname)

    if INTEGRATION not in os.environ or os.environ[INTEGRATION] == 0:
        return
    with open("test-data/integration-testing-config.yaml", "r") as f:
        config = yaml.load(f, yaml.SafeLoader)
    parser = ffsubsync.make_parser()
    for test in config[SYNC_TESTS]:
        if SKIP in test and test[SKIP]:
            continue
        unparsed_args = [test_path(test[REF]), "-i", test_path(test[UNSYNCED])]
        if EXTRA_ARGS in test:
            for extra_key, extra_value in test[EXTRA_ARGS].items():
                unparsed_args.extend(["--{}".format(extra_key), str(extra_value)])
        if EXTRA_NO_VALUE_ARGS in test:
            for extra_key in test[EXTRA_NO_VALUE_ARGS]:
                unparsed_args.append("--{}".format(extra_key))
        args = parser.parse_args(unparsed_args)
        truth = test_path(test[SYNCED])
        should_detect_encoding = None
        if SHOULD_DETECT_ENCODING in test:
            should_detect_encoding = test[SHOULD_DETECT_ENCODING]
        yield args, truth, should_detect_encoding
```

The `test_sync_matches_ground_truth` function [tests/test_integration.py:72-87]() then:
1. Creates a temporary directory for output files [tests/test_integration.py:76]()
2. Runs FFSubSync with the configured arguments via `ffsubsync.run(args)` [tests/test_integration.py:82]()
3. Verifies that the output matches the expected synchronized subtitles using `timestamps_roughly_match` [tests/test_integration.py:83]()
4. Optionally verifies encoding detection using `detected_encoding` [tests/test_integration.py:84-85]()

Sources: [tests/test_integration.py:30-87]()

## Test Execution

Tests can be run locally by developers and are automatically executed in the CI pipeline for all commits and pull requests.

### Local Test Execution

Developers can run tests using pytest with various configurations:

- Run all unit tests: `pytest -m "not integration" tests/` [travis.yml:32]()
- Run integration tests: `INTEGRATION=1 pytest -m "integration" tests/` (requires setting the `INTEGRATION` environment variable)
- Run with coverage: `pytest --cov=ffsubsync tests/`

The `pytest.ini` file [pytest.ini:1-3]() defines the `integration` marker.

### Test Dependencies

Testing requires additional dependencies beyond the runtime requirements. These are specified in `requirements-dev.txt` and include:

- pytest
- pytest-cov (for coverage reporting)
- flake8 (for linting)
- PyYAML (for integration test configuration)

These are installed during the CI process via `pip install -r requirements-dev.txt` [travis.yml:21]().

Sources: [pytest.ini:1-3](), [travis.yml:21](), [travis.yml:32]()

## Continuous Integration

The project uses GitHub Actions for continuous integration, running tests on multiple operating systems and Python versions to ensure broad compatibility.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        PUSH["Push/PR Event"] --> ACTIONS["GitHub Actions"]
        ACTIONS --> MATRIX["Build Matrix"]
        
        subgraph "Matrix"
            OS["Operating Systems"] --> |"Includes"| UBUNTU["Ubuntu 22.04"]
            OS --> |"Includes"| WINDOWS["Windows"]
            OS --> |"Includes"| MACOS["macOS"]
            
            PY["Python Versions"] --> |"Includes"| PY36["Python 3.6"]
            PY --> |"Includes"| PY37["Python 3.7"]
            PY --> |"Includes"| PY38["Python 3.8"]
            PY --> |"Includes"| PY39["Python 3.9"]
        end
        
        MATRIX --> CHECKOUT["Checkout Code"]
        CHECKOUT --> SETUP["Setup Python"]
        SETUP --> DEPS["Install Dependencies"]
        DEPS --> LINT["Run Linting (flake8)"]
        LINT --> UNITTEST["Run Unit Tests (pytest -m 'not integration')"]
        
        UNITTEST --> INTTEST["Run Integration Tests (INTEGRATION=1 pytest -m 'integration')"]
        INTTEST --> COVERAGE["Upload Coverage"]
        
        COVERAGE --> CODECOV["Codecov Dashboard"]
    end
```

Sources: [.travis.yml]()

### CI Workflow Configuration

The CI workflow is configured in `.travis.yml` and includes:

1. A build matrix that tests on:
   - Linux (xenial)
   - Python versions 3.6, 3.7, 3.8, 3.9

2. Workflow steps:
   - Install runtime dependencies (`requirements.txt`) [travis.yml:20]()
   - Install development dependencies (`requirements-dev.txt`) [travis.yml:21]()
   - Install the package in editable mode (`pip install -e .`) [travis.yml:22]()
   - Run unit tests with `pytest -v -m 'not integration' tests/` [travis.yml:32]()
   - Run linting with `flake8 . --exit-zero` [travis.yml:33]()

Note: The provided `.travis.yml` does not explicitly show integration tests being run, but the `INTEGRATION` environment variable mechanism [tests/test_integration.py:35]() is in place for them to be enabled. The GitHub Actions workflow (not provided in full) would typically handle the full matrix and integration test execution.

Sources: [.travis.yml:1-33]()

### Test Coverage

Code coverage is tracked using pytest-cov and reported to Codecov. Coverage reports are generated for both unit and integration tests. The CI workflow configures pytest to:

1. Use `.coveragerc` for coverage configuration
2. Generate XML coverage reports
3. Upload reports to Codecov

This provides visibility into which parts of the codebase are well-tested and which may need additional test coverage.

Sources: (Information about Codecov configuration is typically in `.github/workflows/ci.yml` or `.coveragerc`, which were not fully provided. The general practice is described.)

## Validation Approaches

The testing framework employs several validation strategies:

1.  **Exact Comparison**: Simple assertions that verify exact matches (used in alignment tests)

2.  **Approximate Comparison**: For subtitle synchronization, tests use `timestamps_roughly_match()` [tests/test_integration.py:57-63]() which verifies that timestamps match within a 99% threshold, accommodating minor differences in processing:

    ```python
    def timestamps_roughly_match(f1, f2):
        parser = GenericSubtitleParser(skip_ssa_info=True)
        extractor = SubtitleSpeechTransformer(sample_rate=ffsubsync.DEFAULT_FRAME_RATE)
        pipe = make_pipeline(parser, extractor)
        f1_bitstring = pipe.fit_transform(f1).astype(bool)
        f2_bitstring = pipe.fit_transform(f2).astype(bool)
        return np.sum(f1_bitstring == f2_bitstring) / len(f1_bitstring) >= 0.99
    ```

3.  **Pipeline Testing**: Many tests use scikit-learn style pipelines (`make_pipeline` [ffsubsync/sklearn_shim.py:1-2]()) to test the full transformation chain, validating that components work correctly together. For example, in `test_speech_extraction` [tests/test_subtitles.py:91-116](), a pipeline of `GenericSubtitleParser` and `SubtitleSpeechTransformer` is used.

Sources: [tests/test_integration.py:57-63](), [tests/test_subtitles.py:90-116]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [gui/build.spec](gui/build.spec)
- [scripts/write-version.py](scripts/write-version.py)

</details>



This document describes the continuous integration (CI) systems and workflows used in the FFSubSync project. It covers the configuration, build matrices, test execution, and code quality checks implemented to ensure reliability and stability of the codebase. For information about local testing setup and test framework design, see [Testing Framework]().

## CI Overview

FFSubSync uses GitHub Actions as its primary CI platform, running builds across multiple operating systems and Python versions to ensure cross-platform compatibility. The CI system automatically runs on every push and pull request, executing unit tests, linting, and (conditionally) integration tests.

```mermaid
flowchart TD
    subgraph "CI Trigger Events"
        push["Push to Repository"]
        pr["Pull Request"]
    end

    subgraph "Build Matrix"
        osMatrix["Operating Systems:
        - Ubuntu 22.04
        - Windows latest
        - macOS versions"]

        pythonMatrix["Python Versions:
        3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13, 3.14"]
    end

    subgraph "CI Pipeline Steps"
        checkout["Code Checkout"]
        submoduleCheckout["Conditional Submodule Checkout"]
        setupPython["Setup Python Environment"]
        installDeps["Install Dependencies"]
        linting["Linting with flake8"]
        unitTests["Run Unit Tests"]
        integrationTests["Run Integration Tests
        (conditional)"]
        coverage["Upload Coverage Reports"]
    end

    push --> osMatrix
    pr --> osMatrix
    osMatrix --- pythonMatrix
    pythonMatrix --> checkout
    checkout --> submoduleCheckout
    submoduleCheckout --> setupPython
    setupPython --> installDeps
    installDeps --> linting
    linting --> unitTests
    unitTests --> integrationTests
    integrationTests --> coverage
```

Sources: [.github/workflows/ci.yml:1-77]()

## GitHub Actions Configuration

The CI pipeline is defined in the GitHub Actions workflow file and creates a comprehensive test matrix across operating systems and Python versions.

### Build Matrix

The build strategy creates combinations of operating systems and Python versions to ensure the codebase works in diverse environments:

```mermaid
graph TD
    subgraph "OS Matrix"
        ubuntu["Ubuntu 22.04"]
        windows["Windows latest"]
        macosIntel["macOS 15-intel"]
        macosLatest["macOS latest"]
    end

    subgraph "Python Versions"
        py37["Python 3.7"]
        py38["Python 3.8"]
        py39["Python 3.9"]
        py310["Python 3.10"]
        py311["Python 3.11"]
        py312["Python 3.12"]
        py313["Python 3.13"]
        py314["Python 3.14"]
    end

    ubuntu --> allPythonVersions["All Python versions\n(3.7-3.14)"]
    windows --> allPythonVersions
    macosIntel --> py37
    macosIntel --> py38
    macosIntel --> py39
    macosLatest --> py310
    macosLatest --> py311
    macosLatest --> py312
    macosLatest --> py313
    macosLatest --> py314
```

Sources: [.github/workflows/ci.yml:10-30]()

### CI Pipeline Steps

The workflow performs the following steps for each matrix combination:

1.  **Repository Checkout**: Retrieves the codebase with a shallow fetch depth [.github/workflows/ci.yml:32-34]()
2.  **Submodule Checkout**: Conditionally checks out submodules for test data (only on certain environments) [.github/workflows/ci.yml:35-38]()
3.  **Python Setup**: Configures the specified Python version [.github/workflows/ci.yml:39-42]()
4.  **Dependency Installation**: Installs required packages from requirements files [.github/workflows/ci.yml:43-48]()
5.  **Code Linting**: Runs `flake8` to check code style and quality [.github/workflows/ci.yml:49-56]()
6.  **Unit Tests**: Executes unit tests with `pytest` [.github/workflows/ci.yml:57-64]()
7.  **Integration Tests**: Conditionally runs integration tests on selected environments [.github/workflows/ci.yml:65-68]()
8.  **Coverage Reporting**: Uploads test coverage data to Codecov [.github/workflows/ci.yml:69-77]()

The following table details the environment-specific behavior of the CI pipeline:

| Environment | Unit Tests | Integration Tests | Coverage Report |
| :---------- | :--------- | :---------------- | :-------------- |
| Ubuntu 22.04 | Yes (with coverage) | Yes (except on Python 3.10) | Yes |
| Windows | Yes | No | No |
| macOS | Yes | No | No |

Sources: [.github/workflows/ci.yml:29-76]()

## Test Execution

FFSubSync separates unit tests from integration tests using pytest markers, allowing different execution strategies for each type.

```mermaid
flowchart LR
    subgraph "Test Organization"
        allTests["All Tests"]
        unitTests["Unit Tests"]
        integrationTests["Integration Tests"]
    end

    subgraph "Execution Commands"
        unitCommand["pytest -m 'not integration'"]
        integCommand["INTEGRATION=1 pytest -m 'integration'"]
    end

    allTests --> unitTests
    allTests --> integrationTests
    unitTests --> unitCommand
    integrationTests --> integCommand

    subgraph "Coverage Reporting"
        direction LR
        covXML["Coverage XML Report"]
        codecov["Codecov Upload"]
    end

    unitCommand --> covXML
    integCommand --> covXML
    covXML --> codecov
```

Sources: [.github/workflows/ci.yml:55-76]()

### Unit vs Integration Tests

The test separation strategy works as follows:

-   **Unit Tests**: Fast tests that don't require external dependencies, marked implicitly by not having the 'integration' marker [.github/workflows/ci.yml:57-64]()
-   **Integration Tests**: Tests that may require external resources or take longer to run, explicitly marked with the 'integration' marker [.github/workflows/ci.yml:65-68]()

This separation allows the CI to run unit tests on all environments while limiting resource-intensive integration tests to specific environments only.

Sources: [.github/workflows/ci.yml:55-66]()

## Code Quality Checks

Linting with `flake8` ensures code quality and consistency across the codebase. The current configuration runs `flake8` with the `--exit-zero` flag, which means it reports issues but doesn't fail the build, allowing for incremental improvement of code quality.

Sources: [.github/workflows/ci.yml:49-56]()

## Test Coverage Tracking

Test coverage is tracked using pytest's coverage plugin and uploaded to Codecov for visualization and tracking over time. Coverage reports are generated in XML format and uploaded only from Ubuntu environments to avoid duplicate reports.

The coverage tracking includes:
-   Coverage configuration defined in `.coveragerc`
-   XML reports generated during test runs [.github/workflows/ci.yml:62]()
-   Upload to Codecov with environment-specific metadata [.github/workflows/ci.yml:69-77]()

Sources: [.github/workflows/ci.yml:59-76]()

## Build PyInstaller Binary Workflow

The `build.yml` workflow is responsible for creating standalone executable binaries using PyInstaller for various operating systems and architectures. This workflow is triggered on `release` events (when a new release is published) or manually via `workflow_dispatch`.

```mermaid
graph TD
    A[Release Published] --> B{Trigger build.yml};
    C[Manual Workflow Dispatch] --> B;
    B --> D{Resolve Build Parameters};
    D --> E{Install UPX (Conditional)};
    E --> F{Setup Python};
    F --> G{Install Dependencies};
    G --> H{Build Executable with PyInstaller};
    H --> I{Smoke Test};
    I --> J{Package Binary};
    J --> K{Upload Binaries to GitHub Release (Conditional)};

    subgraph "Build Parameters"
        direction LR
        version[Version Tag]
        upload[Upload to Release?]
        isVersionTag[Is Version Tag?]
    end

    D -- "Outputs" --> version
    D -- "Outputs" --> upload
    D -- "Outputs" --> isVersionTag

    subgraph "PyInstaller Build Matrix"
        direction LR
        linuxX64[ubuntu-22.04 x86_64]
        linuxARM64[ubuntu-24.04-arm arm64]
        macosX64[macos-15-intel x86_64]
        macosARM64[macos-latest arm64]
        windowsX64[windows-latest x86_64]
    end

    H -- "Targets" --> linuxX64
    H -- "Targets" --> linuxARM64
    H -- "Targets" --> macosX64
    H -- "Targets" --> macosARM64
    H -- "Targets" --> windowsX64
```

Sources: [.github/workflows/build.yml:1-160]()

### Workflow Triggers and Inputs

-   **`on: release: types: [published]`**: Automatically triggers when a new GitHub release is published. [.github/workflows/build.yml:4-5]()
-   **`on: workflow_dispatch`**: Allows manual triggering, with an optional `upload_to_release` boolean input. [.github/workflows/build.yml:10-17]()

### Build Matrix for Binaries

The `build-binaries` job runs on a matrix of operating systems and architectures to produce binaries for different platforms:

| OS | OS Name | Python Version | Architecture |
| :----------------- | :------ | :------------- | :--------- |
| `ubuntu-22.04` | `linux` | `3.11` | `x86_64` |
| `ubuntu-24.04-arm` | `linux` | `3.11` | `arm64` |
| `macos-15-intel` | `macos` | `3.11` | `x86_64` |
| `macos-latest` | `macos` | `3.11` | `arm64` |
| `windows-latest` | `windows` | `3.11` | `x86_64` |

Sources: [.github/workflows/build.yml:20-55]()

### Key Steps in `build.yml`

1.  **Check-out repository**: Fetches the code, using the ref that triggered the workflow. [.github/workflows/build.yml:59-60]()
2.  **Resolve build parameters**: Determines the version, whether to upload, and if the ref is a version tag. This step uses `github.ref_name` and `github.event_name`. [.github/workflows/build.yml:62-83]()
3.  **Install UPX**: Conditionally installs UPX (a UPX executable packer) on Linux and Windows to compress the final binary. It's skipped on macOS due to potential code-signing issues. [.github/workflows/build.yml:84-94]()
4.  **Set up Python**: Configures Python 3.11 and caches pip dependencies. [.github/workflows/build.yml:95-101]()
5.  **Install dependencies**: Installs `requirements.txt` and `pyinstaller`. It also includes a Python script to create a metadata alias for `webrtcvad-wheels` to resolve a PyInstaller hook issue. [.github/workflows/build.yml:102-121]()
6.  **Build executable with PyInstaller**: Invokes `pyinstaller --onefile --name ffsubsync ffsubsync/ffsubsync.py`. The `--noupx` flag is used on macOS. A `_frozen_version.py` file is created to bake the version into the frozen binary. [.github/workflows/build.yml:123-132](), [.gitignore:14]()
7.  **Smoke test**: Runs `dist/ffsubsync --version` (or `ffsubsync.exe` on Windows) to verify the binary was created successfully. [.github/workflows/build.yml:134-142]()
8.  **Package binary**: Compresses the executable into a `.zip` (Windows) or `.tar.gz` (Linux/macOS) archive. [.github/workflows/build.yml:144-151]()
9.  **Upload binaries to GitHub Release**: If the `upload` parameter is true, the packaged binaries are uploaded as assets to the corresponding GitHub release using `softprops/action-gh-release@v2`. [.github/workflows/build.yml:153-160]()

## Docker Publish Workflow

The `docker-publish.yml` workflow builds and publishes Docker images to GitHub Container Registry (GHCR). It supports multi-architecture builds (linux/amd64, linux/arm64).

```mermaid
graph TD
    A[Push Tag (e.g., 0.4.32)] --> B{Trigger docker-publish.yml};
    C[Manual Workflow Dispatch] --> B;
    B --> D{Resolve Build Parameters};
    D --> E{Set up QEMU};
    E --> F{Set up Docker Buildx};
    F --> G{Log in to GHCR};
    G --> H{Extract Image Metadata};
    H --> I{Build and Push Docker Image};

    subgraph "Build Parameters"
        direction LR
        versionDocker[Version Tag/Branch Name]
        pushDocker[Push Image?]
        isVersionTagDocker[Is Version Tag?]
        safeTag[Sanitized Tag]
    end

    D -- "Outputs" --> versionDocker
    D -- "Outputs" --> pushDocker
    D -- "Outputs" --> isVersionTagDocker
    D -- "Outputs" --> safeTag

    subgraph "Image Tags"
        direction LR
        semverTag[Semver: {{version}}, {{major}}.{{minor}}]
        latestTag[Raw: latest (if version tag)]
        branchTag[Raw: sanitized branch name (if not version tag)]
    end

    H -- "Generates" --> semverTag
    H -- "Generates" --> latestTag
    H -- "Generates" --> branchTag
```

Sources: [.github/workflows/docker-publish.yml:1-98]()

### Workflow Triggers and Inputs

-   **`on: push: tags: [ '[0-9]+.[0-9]+.[0-9]+' ]`**: Triggers when a semantic version tag (e.g., `0.4.32`) is pushed. [.github/workflows/docker-publish.yml:4-6]()
-   **`on: workflow_dispatch`**: Allows manual triggering, with an optional `push_image` boolean input to control whether the image is pushed or just built. [.github/workflows/docker-publish.yml:7-18]()

### Key Steps in `docker-publish.yml`

1.  **Checkout**: Fetches the repository, including full history and tags, which is necessary for `versioneer` to compute the version. [.github/workflows/docker-publish.yml:33-37]()
2.  **Resolve build parameters**: Determines the version, whether to push the image, and if the ref is a version tag. It also sanitizes branch names for use as Docker tags. [.github/workflows/docker-publish.yml:39-58]()
3.  **Set up QEMU**: Enables multi-architecture builds by setting up QEMU. [.github/workflows/docker-publish.yml:60-61]()
4.  **Set up Docker Buildx**: Configures Docker Buildx for advanced build capabilities. [.github/workflows/docker-publish.yml:63-64]()
5.  **Log in to GitHub Container Registry**: Authenticates with GHCR using `GITHUB_TOKEN`. [.github/workflows/docker-publish.yml:66-71]()
6.  **Extract image metadata**: Uses `docker/metadata-action@v5` to generate Docker tags and labels based on the resolved build parameters.
    -   For version tags, it generates `{{version}}`, `{{major}}.{{minor}}`, and `latest`.
    -   For branch names, it generates a sanitized branch name. [.github/workflows/docker-publish.yml:73-85]()
7.  **Build and push**: Builds the Docker image using the `Dockerfile` and pushes it to GHCR if `push` is enabled. It targets `linux/amd64` and `linux/arm64` platforms and uses GitHub Actions cache for layers. [.github/workflows/docker-publish.yml:87-98](), [Dockerfile:1-45]()

The `Dockerfile` itself defines a multi-stage build process:
-   **`base` stage**: Starts from `python:3.14-slim` and installs `ffmpeg`. [Dockerfile:1-10]()
-   **`builder` stage**: Installs build tools, creates a Python virtual environment, copies the source code, and installs `ffsubsync` into the venv. [Dockerfile:12-33]()
-   **`runtime` stage**: Copies the virtual environment from the `builder` stage and sets `ffs` as the entrypoint. [Dockerfile:36-45]()

The `.dockerignore` file specifies which files and directories should be excluded from the Docker build context to optimize build speed and image size. [.dockerignore:1-18]()

## Integration with GitHub

The CI workflow is tightly integrated with the GitHub workflow:

```mermaid
flowchart TD
    developer["Developer"] --> pr["Create Pull Request"]
    pr --> ciTrigger["CI Automatically Triggered"]
    ciTrigger --> testExecution["Test Execution"]
    testExecution --> |Pass| merge["Ready for Review/Merge"]
    testExecution --> |Fail| fixes["Required Fixes"]
    fixes --> developer

    subgraph "GitHub Integration"
        direction LR
        prChecks["PR Status Checks"]
        testStatus["Test Status Badge"]
        covBadge["Coverage Badge"]
    end

    testExecution --> prChecks
    testExecution --> testStatus
    coverage["Coverage Report"] --> covBadge
```

Sources: [.github/workflows/ci.yml:3-4](), [.github/workflows/ci.yml:67-76]()

## CI Best Practices in FFSubsync

The FFSubsync CI implementation follows several best practices:

1.  **Comprehensive testing across environments**: Testing on multiple operating systems and Python versions [.github/workflows/ci.yml:10-30]()
2.  **Fast feedback**: Unit tests run on all environments for quick validation [.github/workflows/ci.yml:57-64]()
3.  **Resource optimization**: Integration tests run only on specific environments [.github/workflows/ci.yml:65-68]()
4.  **Code quality checks**: Linting enforces coding standards [.github/workflows/ci.yml:49-56]()
5.  **Coverage tracking**: Test coverage is monitored to maintain quality [.github/workflows/ci.yml:69-77]()
6.  **Conditional execution**: Different steps run only when appropriate [.github/workflows/ci.yml:35-38](), [.github/workflows/ci.yml:57-68]()

This ensures the project maintains high quality across all supported platforms and Python versions.

Sources: [.github/workflows/ci.yml:1-77]()

---

# Page: Package Structure and Distribution

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [ffsubsync/_version.py](ffsubsync/_version.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [versioneer.py](versioneer.py)

</details>



## Introduction

This document describes the organizational structure of the FFSubSync package, its installation process, and entry points. It covers the file layout, module relationships, and how the package is installed and executed. For information on the core synchronization algorithms, see [Core System Architecture](#2). For details on command-line options, see [Command Line Interface](#3).

## Package Organization

FFSubSync follows a modular Python package structure where components implement a pipeline architecture inspired by scikit-learn, allowing components to be chained together to process video and subtitle data.

### Package File Structure

```mermaid
graph TD
    subgraph "ffsubsync Package Structure"
        init["__init__.py - Entry points and version"]
        ffsubsyncFile["ffsubsync.py - Main module and CLI"]
        constants["constants.py - Configuration constants"]
        version_py["_version.py - Versioneer-managed version"]
        
        subgraph "Subtitle Processing"
            subtitle_parsers["subtitle_parsers.py - Multiple format parsers"]
            subtitle_transformers["subtitle_transformers.py - Timing adjustments"]
        end
        
        subgraph "Speech Processing"
            speech_transformers["speech_transformers.py - Extract speech patterns"]
            vad["vad.py - Voice activity detection methods"]
        end
        
        subgraph "Alignment"
            alignment["alignment.py - FFT and other aligners"]
            sklearn_transform["sklearn_transform.py - Pipeline components"]
        end
    end
    
    subgraph "Project Configuration"
        setupPy["setup.py - Installation and package metadata"]
        setupCfg["setup.cfg - Versioneer and build config"]
        pyprojectToml["pyproject.toml - Project metadata and tool config"]
        requirements["requirements.txt - Runtime dependencies"]
        requirements_dev["requirements-dev.txt - Development dependencies"]
        manifest["MANIFEST.in - Package file inclusion rules"]
        versioneerPy["versioneer.py - Versioneer script"]
    end
    
    setupPy --> init
    setupPy --> versioneerPy
    setupPy --> setupCfg
    setupPy --> pyprojectToml
    init --> ffsubsyncFile
    init --> version_py
    ffsubsyncFile --> subtitle_parsers
    ffsubsyncFile --> speech_transformers
    ffsubsyncFile --> alignment
    speech_transformers --> vad
    subtitle_parsers --> subtitle_transformers
    alignment --> sklearn_transform
```

Sources: [setup.py:23-61](), [ffsubsync/_version.py:1-5](), [setup.cfg:1-12](), [pyproject.toml:1-8]()

### Core Modules and Their Functions

The package contains several core modules, each responsible for a specific aspect of the subtitle synchronization process:

| Module | Description | Key Components |
|--------|-------------|----------------|
| `ffsubsync.py` | Main entry point and CLI handling | `main()` function, argument parsing |
| `subtitle_parsers.py` | Handles different subtitle formats | `GenericSubtitleParser`, format detection |
| `subtitle_transformers.py` | Transforms subtitle timing | `SubtitleScaler`, `SubtitleShifter` |
| `speech_transformers.py` | Extracts speech patterns | `VideoSpeechTransformer`, `SubtitleSpeechTransformer` |
| `vad.py` | Voice activity detection | Wrappers for WebRTC VAD, Auditok, Silero |
| `alignment.py` | Alignment algorithms | `FFTAligner`, `MaxScoreAligner` |
| `sklearn_transform.py` | Pipeline components | scikit-learn compatible transformers |
| `constants.py` | Configuration constants | Default values and settings |
| `_version.py` | Version information | Generated and managed by Versioneer |

Sources: [setup.py:23-61](), [ffsubsync/_version.py:1-5]()

## Installation Process

FFSubSync can be installed through various methods, with dependencies managed through requirements files.

### Installation Methods

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pypi["pip install ffsubsync"]
        git["git clone + pip install -e ."]
    end
    
    subgraph "Dependencies"
        runtime["Runtime Dependencies"]
        dev["Development Dependencies"]
        optional_torch["Optional Torch Dependencies"]
    end
    
    subgraph "Runtime Dependencies"
        ffmpeg["ffmpeg-python: Video processing"]
        numpy["numpy: Numerical operations"]
        scipy["scipy: Signal processing & FFT"]
        srt["srt: Subtitle parsing"]
        webrtcvad["webrtcvad/auditok/silero: Voice detection"]
        tqdm["tqdm: Progress bars"]
        rich["rich: Terminal formatting"]
    end
    
    subgraph "Development Dependencies"
        pytest["pytest: Testing framework"]
        flake8["flake8: Code linting"]
        coverage["coverage: Test coverage"]
        twine["twine: Package distribution"]
        versioneer["versioneer: Version management"]
    end

    subgraph "Optional Torch Dependencies"
        torch["torch: For Silero/fused VAD backends"]
    end
    
    pypi --> runtime
    pypi --> optional_torch
    git --> runtime
    git --> dev
    git --> optional_torch
    
    runtime --> ffmpeg
    runtime --> numpy
    runtime --> scipy
    runtime --> srt
    runtime --> webrtcvad
    runtime --> tqdm
    runtime --> rich
    
    dev --> pytest
    dev --> flake8
    dev --> coverage
    dev --> twine
    dev --> versioneer

    optional_torch --> torch
    
    subgraph "Configuration Files"
        requirements["requirements.txt defines runtime dependencies"]
        requirements_dev["requirements-dev.txt defines development dependencies"]
        setupPy["setup.py defines optional dependencies"]
    end
    
    requirements --> runtime
    requirements_dev --> dev
    setupPy --> optional_torch
```

Sources: [setup.py:21-22](), [setup.py:35-39]()

### Standard Installation
For end users, the recommended installation method is via pip:

```bash
pip install ffsubsync
```

This installs the package and all required dependencies defined in `requirements.txt` [setup.py:35](). Optional dependencies, such as `torch` for certain VAD backends, can be installed using `pip install ffsubsync[torch]` [setup.py:36-39]().

### Development Installation
For development purposes, you can install the package in editable mode:

```bash
git clone https://github.com/smacke/ffsubsync.git
cd ffsubsync
pip install -e .
pip install -r requirements-dev.txt
```

This installs the package in development mode, allowing changes to the code to take effect immediately without reinstallation.

Sources: [setup.py:68-69]()

## Entry Points and Command Flow

FFSubSync provides multiple command-line entry points for ease of use, all invoking the same main functionality.

```mermaid
flowchart LR
    subgraph "Command-Line Interface"
        ffs["ffs command"]
        subsync["subsync command"]
        ffsubsync_cli["ffsubsync command"]
    end
    
    subgraph "setup.py Entry Points Configuration"
        entry_points["entry_points = {
            'console_scripts': [
                'ffs = ffsubsync:main',
                'subsync = ffsubsync:main',
                'ffsubsync = ffsubsync:main'
            ]
        }"]
    end
    
    subgraph "Package Entry Point"
        init["ffsubsync/__init__.py imports main"]
        main_func["ffsubsync.main() function"]
    end
    
    subgraph "Processing Pipeline"
        parseArgs["Parse command-line arguments"]
        validateInput["Validate input files"]
        createPipeline["Create processing pipeline"]
        processVideo["Process video/reference file"]
        processSubs["Process subtitle file"]
        align["Align subtitle timings"]
        writeOutput["Write synchronized subtitles"]
    end
    
    entry_points -.-> ffs
    entry_points -.-> subsync
    entry_points -.-> ffsubsync_cli
    
    ffs --> init
    subsync --> init
    ffsubsync_cli --> init
    
    init --> main_func
    main_func --> parseArgs
    parseArgs --> validateInput
    validateInput --> createPipeline
    createPipeline --> processVideo
    createPipeline --> processSubs
    processVideo --> align
    processSubs --> align
    align --> writeOutput
```

Sources: [setup.py:41-45]()

### Command Line Interfaces

The following CLI commands are defined in `setup.py` [setup.py:41-45]():

| Command | Function | Description |
|---------|----------|-------------|
| `ffs` | `ffsubsync:main` | Short alias command |
| `subsync` | `ffsubsync:main` | Alias focused on subtitle functionality |
| `ffsubsync` | `ffsubsync:main` | Full package name command |

All commands provide identical functionality and accept the same arguments. For details on command-line options, see [Command Line Interface](#3).

Sources: [setup.py:41-45]()

## Package Configuration and Metadata

FFSubSync uses `setuptools` for package configuration, with metadata defined in `setup.py` and `pyproject.toml`. `versioneer` is integrated for automatic version management.

| Configuration Item | Value | Description |
|--------------------|-------|-------------|
| Package Name | `ffsubsync` | The name used for pip installation [setup.py:24]() |
| Version Management | `versioneer` | Automatic version detection from Git tags [setup.py:6](), [setup.cfg:5]() |
| License | MIT | Open source license [setup.py:46]() |
| Python Support | 3.6-3.14 | Supported Python versions [setup.py:55-61]() |
| Dependencies | `requirements.txt` | Runtime dependencies [setup.py:35]() |
| Optional Dependencies | `torch` | For specific VAD backends [setup.py:36-39]() |
| Entry Points | `console_scripts` | CLI command definitions [setup.py:41-45]() |
| `pyproject.toml` | `dynamic` fields | Specifies fields managed dynamically by `setuptools` [pyproject.toml:3]() |

The package includes all non-Python files specified in `MANIFEST.in` [MANIFEST.in:1-3](), ensuring that configuration files and resources are properly included in distributions.

Sources: [setup.py:23-61](), [setup.cfg:1-12](), [pyproject.toml:1-8](), [MANIFEST.in:1-3]()

## Build and Distribution

The package can be built and distributed using standard Python packaging tools.

```bash
python setup.py sdist  # Create source distribution
twine upload dist/*    # Upload to PyPI
```

These commands create a source distribution package and upload it to the Python Package Index (PyPI), making it available for installation via pip. The `setup.py` script also integrates `versioneer` to ensure the correct version is embedded in the distribution [setup.py:10](), [setup.py:25]().

Sources: [setup.py:68-69](), [setup.py:10](), [setup.py:25]()

For information about build and deployment processes, see [Build and Deployment](#6.2).

## Version Management

The project uses `versioneer` for automated version management, ensuring that the package version is consistently derived from Git tags. This system handles `__version__` string generation, update checking, and provides scripts for version bumping. For details, see [Version Management](#6.1).

## Build and Deployment

The `Makefile` defines various targets for building, testing, and deploying the `ffsubsync` package and its associated artifacts, including Docker images. Release procedures are also documented. For details, see [Build and Deployment](#6.2).

## Desktop GUI Packaging

The `gui/` directory contains the necessary files and scripts for packaging the `ffsubsync` desktop GUI application using `PyInstaller`. This includes the `.spec` file, custom hooks, and platform-specific build scripts for macOS and Windows, creating the `ffsubsync_gui` entry point. For details, see [Desktop GUI Packaging](#6.3).

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [ffsubsync/_version.py](ffsubsync/_version.py)
- [ffsubsync/version.py](ffsubsync/version.py)
- [scripts/bump-version.py](scripts/bump-version.py)
- [scripts/deploy.sh](scripts/deploy.sh)
- [setup.cfg](setup.cfg)
- [versioneer.py](versioneer.py)

</details>



This page documents the version management system used in FFSubSync, including how versions are determined, extracted, and updated. The system uses a combination of Git-based version tracking with [versioneer](https://github.com/python-versioneer/python-versioneer) and custom scripts for version handling. For information about the build and deployment process, see [Continuous Integration](#5.2).

## Version Extraction Architecture

FFSubSync uses versioneer to automatically extract version information from Git, ensuring consistent versioning across the codebase, package metadata, and release artifacts.

```mermaid
flowchart TD
    subgraph "Version Extraction System"
        VersioneerConfig["Versioneer Config\n(setup.cfg)"] --> Versioneer["versioneer.py"]
        Versioneer --> VersionFile["_version.py\n(Generated)"]
        VersionFile --> MainVersionVar["__version__\nvariable"]
        
        MainVersionVar --> GetVersion["get_version()\nfunction"]
        MainVersionVar --> VersionTuple["make_version_tuple()\nfunction"]
        
        GitRepo["Git Repository"] --> |"Provides Tags"| Versioneer
        GitRepo --> |"Commit Info"| Versioneer
    end
    
    subgraph "Usage Points"
        GetVersion --> CLI["Command Line\nInterface"]
        GetVersion --> UpdateCheck["Update Checker"]
        VersionTuple --> VersionBump["Version Bumping"]
    end
```

Sources: [ffsubsync/version.py:5-17](), [setup.cfg:5-11](), [versioneer.py:1-155]()

## Version Configuration

The versioning system is configured in `setup.cfg` to use Git for extracting version information. The configuration specifies how version numbers are formatted and where version information is stored.

| Configuration | Value | Description |
|---------------|-------|-------------|
| VCS | git | Version control system used |
| style | pep440 | Version string format following PEP 440 |
| versionfile_source | ffsubsync/_version.py | Location of the version file |
| versionfile_build | ffsubsync/_version.py | Location of the built version file |
| tag_prefix | (empty) | Prefix for Git tags, empty means no prefix |
| parentdir_prefix | ffsubsync- | Prefix for parent directory versioning |

Sources: [setup.cfg:5-11]()

## Version Generation Process

The version is determined through a series of fallback mechanisms, ensuring that a valid version is always available.

```mermaid
flowchart TD
    Start["get_version()"] --> VersioneerGetVersions["versioneer.get_versions()"]
    VersioneerGetVersions --> __version__["__version__ (from _version.py)"]
    __version__ --> IsUnknown["Is __version__ 'unknown'?"]
    IsUnknown -- "Yes" --> TryFrozenVersion["Try ffsubsync._frozen_version.FFSUBSYNC_VERSION"]
    TryFrozenVersion -- "Success" --> ReturnFrozen["Return FFSUBSYNC_VERSION"]
    TryFrozenVersion -- "Failure" --> ReadResourceFile["Read __version__ from resource file\n(os.environ[SUBSYNC_RESOURCES_ENV_MAGIC]/__version__)"]
    ReadResourceFile --> ReturnResource["Return content of resource file"]
    IsUnknown -- "No" --> Return__version__["Return __version__"]
```

The `get_version()` function in `ffsubsync/version.py` handles these fallbacks. Initially, it attempts to use the `__version__` variable, which is populated by `versioneer.get_versions()` [ffsubsync/version.py:6](). If `__version__` is "unknown" (which can happen in frozen environments like PyInstaller builds), it first tries to import `FFSUBSYNC_VERSION` from `ffsubsync._frozen_version` [ffsubsync/version.py:17-18](). If that fails, it reads the version from a `__version__` file located in a directory specified by the `SUBSYNC_RESOURCES_ENV_MAGIC` environment variable [ffsubsync/version.py:22-24]().

Sources: [ffsubsync/version.py:10-27]()

## Version String Format

FFSubSync follows the PEP 440 versioning scheme for Python packages. The version string format depends on the current state of the repository:

| Repository State | Version Format | Example |
|------------------|----------------|---------|
| Tagged commit | TAG | 0.4.11 |
| Commits after tag | TAG+N.gHEX | 0.4.11+3.g1a2b3c4 |
| Dirty working tree | TAG+N.gHEX.dirty | 0.4.11+3.g1a2b3c4.dirty |
| No tags | 0+untagged.N.gHEX | 0+untagged.42.g1a2b3c4 |

Where:
- TAG: Git tag
- N: Number of commits since the tag
- HEX: Git commit hash (shortened)

Sources: [versioneer.py:138-149]()

## Version API

FFSubSync provides several functions in `ffsubsync/version.py` for interacting with the version:

```mermaid
classDiagram
    class VersionAPI {
        __version__: str
        get_version(): str
        make_version_tuple(vstr): tuple
        update_available(): bool
    }
```

1. `__version__`: The raw version string from versioneer [ffsubsync/version.py:6]().
2. `get_version()`: Returns the version string, handling special cases for frozen binaries and resource files [ffsubsync/version.py:10-27]().
3. `make_version_tuple(vstr)`: Converts a version string (or `__version__` if `vstr` is `None`) into a tuple of integers, stripping any 'v' prefix and post-release metadata [ffsubsync/version.py:29-40]().
4. `update_available()`: Checks if a newer version is available on GitHub by comparing the current version with the latest release tag from the GitHub API [ffsubsync/version.py:43-57]().

Sources: [ffsubsync/version.py:6-57]()

## Version Bumping Workflow

The process for bumping the version and releasing a new version involves the following steps:

```mermaid
sequenceDiagram
    participant Developer
    participant BumpScript as "scripts/bump-version.py"
    participant Git
    participant DeployScript as "scripts/deploy.sh"
    participant PyPI

    Developer->>BumpScript: make bump
    BumpScript->>BumpScript: Call make_version_tuple() to get current version components
    BumpScript->>BumpScript: Increment last component
    BumpScript->>Git: Create new tag (e.g., "git tag 0.4.12")
    Developer->>Git: git push --tags
    Developer->>DeployScript: make deploy
    DeployScript->>Git: Check if working tree is clean
    DeployScript->>Git: Check if current revision is tagged
    DeployScript->>Git: Check if current tag is latest
    DeployScript->>PyPI: Upload package (via twine)
    DeployScript->>Git: Update "latest" branch
```

The `scripts/bump-version.py` script is executed via `make bump` [Makefile:11](). It uses `ffsubsync.version.make_version_tuple()` to get the current version, increments the last component, and then creates a new Git tag [scripts/bump-version.py:11-14](). The `scripts/deploy.sh` script, invoked by `make deploy` [Makefile:13](), performs checks on the Git repository state (clean working tree, tagged revision, latest tag) before uploading the package to PyPI [scripts/deploy.sh:6-25]().

Sources: [scripts/bump-version.py:1-21](), [scripts/deploy.sh:1-43](), [Makefile:10-14]()

## Update Checking

FFSubSync can check if a newer version is available by querying the GitHub API:

```mermaid
flowchart LR
    UpdateCheck["update_available()"] -->|"HTTP GET request to API_RELEASE_URL"| GitHubAPI["GitHub API\n(api.github.com/repos/smacke/ffsubsync/releases/latest)"]
    GitHubAPI -->|"JSON Response (tag_name)"| ParseTag["Extract 'tag_name'"]
    ParseTag --> CurrentVersionTuple["make_version_tuple(get_version())"]
    ParseTag --> LatestVersionTuple["make_version_tuple(latest_vstr)"]
    CurrentVersionTuple & LatestVersionTuple --> CompareVersion["Compare version tuples (<)"]
    CompareVersion -->|"True/False"| Result["Return result"]
```

The `update_available()` function in `ffsubsync/version.py` makes an HTTP GET request to `API_RELEASE_URL` (which points to the latest GitHub release) [ffsubsync/version.py:47](). It then parses the `tag_name` from the JSON response and uses `make_version_tuple()` to compare it with the current application version [ffsubsync/version.py:50-56](). This allows the application to notify users when a new version is available, encouraging users to stay on the latest version with bug fixes and improvements.

Sources: [ffsubsync/version.py:43-57]()

## Development Versioning

During development between releases, version numbers automatically include information about the distance from the last release tag and the current commit hash. This helps with debugging and tracking which specific code version is being used.

| Development State | Example Version |
|-------------------|-----------------|
| Clean checkout, 3 commits after 0.4.11 | 0.4.11+3.ga1b2c3d |
| Dirty checkout, 3 commits after 0.4.11 | 0.4.11+3.ga1b2c3d.dirty |
| Checkout with no tags | 0+untagged.42.ga1b2c3d |

The development versioning system ensures that every build can be traced back to a specific point in the Git history, aiding in troubleshooting and reproduction of issues.

Sources: [versioneer.py:138-149]()

## Version Management Tools

FFSubSync includes several tools for version management:

1.  **Versioneer Integration**: 
    *   `versioneer.py` in the project root [versioneer.py:1-155]()
    *   Generated `ffsubsync/_version.py` in the package [ffsubsync/_version.py:1-183]()

2.  **Custom Scripts**:
    *   `scripts/bump-version.py`: Bumps the version by incrementing the last component and creating a Git tag [scripts/bump-version.py:11-14]().
    *   `scripts/deploy.sh`: Manages deployment, ensuring proper versioning and uploading to PyPI [scripts/deploy.sh:6-43]().

3.  **Makefile Targets**:
    *   `make bump`: Executes `scripts/bump-version.py` [Makefile:11]().
    *   `make deploy`: Executes `scripts/deploy.sh` after building the package [Makefile:13]().

These tools work together to provide a smooth workflow for version management and releases.

Sources: [Makefile:10-14](), [scripts/bump-version.py:1-21](), [scripts/deploy.sh:1-43]()

## Release Process

The complete release process for FFSubSync integrates version management with build and deployment:

```mermaid
flowchart TD
    Start["Start Release Process"] --> Develop["Development Complete"]
    Develop --> RunTests["Run Tests\n(make test)"]
    RunTests --> BumpVersion["Bump Version\n(make bump)"]
    BumpVersion --> PushTag["Push Tag\n(git push --tags)"]
    PushTag --> Build["Build Package\n(make build)"]
    Build --> Deploy["Deploy to PyPI\n(make deploy)"]
    Deploy --> UpdateDocs["Update Documentation"]
    UpdateDocs --> End["Release Complete"]
```

This process ensures that each release has a unique, incrementing version number that is correctly reflected in the package metadata and can be traced back to a specific commit in the Git repository.

Sources: [Makefile:3-14](), [scripts/deploy.sh:1-43]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [gui/build.spec](gui/build.spec)
- [scripts/bump-version.py](scripts/bump-version.py)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/write-version.py](scripts/write-version.py)

</details>



This document details the build and deployment processes for FFSubSync, including package creation, version management, and release procedures. For information about package structure and installation, see [Development Environment](#5), and for version management details, see [Testing Framework](#5.1).

## Overview

FFSubSync uses standard Python packaging tools combined with custom scripts to manage the build and deployment process. The system supports building both Python packages (for PyPI distribution) and standalone GUI applications (for Windows and macOS).

```mermaid
flowchart TD
    subgraph "Build & Deploy System"
        direction LR
        Make["Makefile Targets"] --> Build["build"]
        Make --> Bump["bump"]
        Make --> Deploy["deploy"]
        
        Build --> |"python setup.py"| Dist["Source & Wheel Distributions"]
        Bump --> |"bump-version.py"| Version["Version Tag"]
        Deploy --> |"deploy.sh"| PyPI["PyPI Repository"]
        
        GUI["GUI Build Process"] --> |"PyInstaller"| WinExe["Windows Executable"]
        GUI --> |"PyInstaller"| MacApp["macOS Application"]

        Docker["Docker Image Build"] --> DockerHub["GitHub Container Registry"]
    end
    
    subgraph "External Tools"
        direction LR
        setuptools["setuptools"]
        wheel["wheel"]
        twine["twine"]
        PyInstaller["PyInstaller"]
        Git["git"]
        DockerCLI["Docker CLI"]
    end
    
    setuptools --> Build
    wheel --> Build
    twine --> Deploy
    Git --> Version
    Git --> Deploy
    PyInstaller --> GUI
    DockerCLI --> Docker
```

Sources: [setup.py:1-65](), [Makefile:1-42](), [scripts/deploy.sh:1-43](), [gui/build.spec:1-69](), [Dockerfile:1-45](), [.github/workflows/docker-publish.yml:1-98]()

## Package Building

FFSubSync uses the standard Python `setuptools` package for building distributions. The build process is managed through a `Makefile` that provides convenience targets.

### Source and Wheel Distributions

The primary build process creates both source distributions (sdist) and wheel packages (bdist_wheel) for PyPI:

```mermaid
flowchart LR
    subgraph "Python Package Build Process"
        direction TB
        Setup["setup.py"] --> |"define metadata"| Package["ffsubsync Package"]
        Package --> |"python setup.py sdist"| SDist["Source Distribution"]
        Package --> |"python setup.py bdist_wheel"| Wheel["Wheel Package"]
        
        Makefile["Makefile build target"] --> SDist
        Makefile --> Wheel
        
        Requirements["requirements.txt"] --> |"runtime dependencies"| Setup
        Version["__version__"] --> |"package version"| Setup
    end
```

The build process can be executed with:

```bash
make build
```

This command:
1. Cleans any existing build artifacts [Makefile:5]()
2. Builds both source and wheel packages with universal wheel support [Makefile:8]()

Sources: [setup.py:23-61](), [Makefile:7-8]()

### Entry Points

FFSubSync defines three command-line entry points in `setup.py`, all pointing to the same main function:

- `ffs`
- `subsync`
- `ffsubsync`

These entry points are created during installation to provide command-line access to the synchronization functionality.

Sources: [setup.py:36-41]()

### GUI Application Builds

For end-users who prefer graphical interfaces, FFSubSync can be built into standalone applications for Windows and macOS using PyInstaller:

```mermaid
flowchart TD
    subgraph "GUI Application Build"
        BuildSpec["gui/build.spec"] --> |"PyInstaller"| BuildProcess["Build Process"]
        
        BuildProcess --> |"Windows"| WindowsExe["FFsubsync.exe"]
        BuildProcess --> |"macOS"| MacOSBundle["FFsubsync.app"]
        
        Resources["Resources"] --> BuildProcess
        Gooey["Gooey Library"] --> BuildProcess
        FFmpeg["FFmpeg Binaries"] --> BuildProcess
    end
    
    subgraph "Platform-Specific Resources"
        Icons["Program Icons"]
        FFmpegWin["Windows FFmpeg"]
        FFmpegMac["macOS FFmpeg"]
        VCRuntime["VCRUNTIME140_1.dll (Win64)"]
    end
    
    Icons --> Resources
    FFmpegWin --> FFmpeg
    FFmpegMac --> FFmpeg
    VCRuntime --> |"Windows 64-bit only"| BuildProcess
```

The GUI build is configured through a PyInstaller spec file (`gui/build.spec`) that:
1. Bundles the correct FFmpeg binary for the target platform [gui/build.spec:19-25]()
2. Includes necessary resources (icons, runtime libraries) [gui/build.spec:15-16](), [gui/build.spec:26-27]()
3. Configures platform-specific packaging (executable for Windows, app bundle for macOS) [gui/build.spec:43-58](), [gui/build.spec:61-69]()
4. Integrates Gooey library resources for the graphical interface [gui/build.spec:28-29](), [gui/build.spec:49-50]()

Standalone binaries are also built via GitHub Actions using the `build.yml` workflow. This workflow compiles `ffsubsync.py` into a single executable for Linux, macOS, and Windows across `x86_64` and `arm64` architectures. It uses `PyInstaller` with `UPX` for compression (except on macOS where it can corrupt code-signed executables) [build.yml:84-94](), [build.yml:129-131](). The workflow also includes a metadata alias for `webrtcvad-wheels` to ensure PyInstaller's hook resolves it correctly [build.yml:108-121]().

Sources: [gui/build.spec:1-69](), [.github/workflows/build.yml:1-160]()

## Version Management

FFSubSync uses a combination of `versioneer` for git-based version detection and custom scripts for version bumping.

### Version Detection

The version is determined in this order:
1. Using `versioneer.get_version()` to extract the version from git tags
2. Falling back to reading `__version__` file if git information is unavailable

```mermaid
flowchart TD
    subgraph "Version Detection"
        Versioneer["versioneer.get_version()"] --> |"Extract from git tags"| Version["Package Version"]
        FallbackFile["__version__ file"] --> |"Fallback if git info unavailable"| Version
        
        Version --> |"Used in"| Setup["setup.py"]
        Version --> |"Used in"| CLI["Command-line interface"]
        Version --> |"Used in"| GUI["GUI application"]
    end
```

Sources: [setup.py:9-13](), [scripts/write-version.py:1-8]()

### Version Bumping

Version bumping is automated through a custom script that:
1. Retrieves the current version [scripts/bump-version.py:11]()
2. Increments the patch number [scripts/bump-version.py:12]()
3. Creates a new git tag [scripts/bump-version.py:14]()

This process can be triggered with:

```bash
make bump
```

Sources: [Makefile:10-11](), [scripts/bump-version.py:1-21]()

## Deployment Process

FFSubSync uses a carefully orchestrated deployment process to ensure consistent releases.

```mermaid
flowchart TD
    subgraph "Deployment Process"
        MakeDeploy["make deploy"] --> |"Calls"| DeployScript["scripts/deploy.sh"]
        
        DeployScript --> CheckClean["Check Working Tree Clean"]
        CheckClean --> CheckTagged["Verify Current Revision Tagged"]
        CheckTagged --> CheckLatest["Ensure Current Version is Latest"]
        CheckLatest --> UploadPyPI["Upload to PyPI via twine"]
        UploadPyPI --> UpdateBranches["Update git branches"]
        UpdateBranches --> PushTags["Push tags"]
    end
```

### Pre-deployment Checks

The deployment script (`scripts/deploy.sh`) performs several validation checks before proceeding:
1. Verifies the working tree is clean (no uncommitted changes) [scripts/deploy.sh:6-9]()
2. Ensures the current revision is tagged with a version [scripts/deploy.sh:11-14]()
3. Confirms the current version is the latest version tag [scripts/deploy.sh:16-25]()

These checks prevent accidental deployments of incorrect or outdated versions.

### PyPI Upload

After validation, the script:
1. Uses `twine` to upload the distribution packages to PyPI [scripts/deploy.sh:30]()
2. Manages authentication using stored credentials [scripts/deploy.sh:32-33]()

### Branch Management

Finally, the script updates the `latest` branch to point to the current release and pushes all tags to the remote repository [scripts/deploy.sh:37-43]().

Sources: [scripts/deploy.sh:1-43](), [Makefile:13-14]()

## Docker Image Publishing

FFSubSync provides Docker images for easy deployment in containerized environments. The Docker image build and publish process is automated via GitHub Actions.

```mermaid
graph TD
    subgraph "Docker Image Publishing Workflow"
        A[".github/workflows/docker-publish.yml"] --> B{Trigger: Push Tag or Manual Dispatch};
        B -- "Tag Push" --> C[Resolve Parameters: Version Tag, Push Enabled];
        B -- "Manual Dispatch" --> D[Resolve Parameters: User Input for Push];
        C --> E[Checkout Repository (fetch-depth: 0)];
        D --> E;
        E --> F[Set up QEMU & Buildx];
        F --> G[Log in to GitHub Container Registry];
        G --> H[Extract Image Metadata & Tags];
        H --> I[Build and Push Docker Image];
        I -- "Platforms: linux/amd64, linux/arm64" --> J[ghcr.io/smacke/ffsubsync];
    end

    subgraph "Dockerfile Stages"
        K[FROM python:3.14-slim AS base] --> L[Install ffmpeg];
        L --> M[FROM base AS builder];
        M --> N[Install build-essential, git, python3-dev];
        N --> O[Create VIRTUAL_ENV];
        O --> P[Install pip, setuptools, wheel];
        P --> Q[COPY . .];
        Q --> R[pip install ffsubsync];
        R --> S[ffs --version (smoke test)];
        S --> T[FROM base AS runtime];
        T --> U[COPY --from=builder VIRTUAL_ENV];
        U --> V[Set WORKDIR /video];
        V --> W[ENTRYPOINT ["ffs"]];
    end

    I -- "Uses" --> K;
```

The `docker-publish.yml` workflow is triggered on new version tags or via manual dispatch [docker-publish.yml:3-14](). It performs the following steps:
1. **Checkout Repository**: Fetches the full git history to allow `versioneer` to correctly determine the version [docker-publish.yml:33-37]().
2. **Resolve Build Parameters**: Determines the version from the git ref and whether to push the image based on the trigger event or user input [docker-publish.yml:39-58]().
3. **Set up QEMU and Buildx**: Configures Docker Buildx for multi-platform builds (linux/amd64, linux/arm64) [docker-publish.yml:60-64]().
4. **Log in to GitHub Container Registry**: Authenticates with `ghcr.io` using a GitHub token [docker-publish.yml:66-70]().
5. **Extract Image Metadata**: Uses `docker/metadata-action` to generate appropriate Docker tags. For version tags (e.g., `0.5.0`), it creates tags like `0.5.0`, `0.5`, and `latest`. For branches, it uses the sanitized branch name [docker-publish.yml:72-85]().
6. **Build and Push**: Builds the Docker image using the `Dockerfile` and pushes it to `ghcr.io/smacke/ffsubsync`. The `push` action is conditional based on the resolved parameters [docker-publish.yml:87-99]().

The `Dockerfile` defines a multi-stage build process:
- **`base` stage**: Starts from `python:3.14-slim` and installs `ffmpeg` as a core dependency [Dockerfile:1-11]().
- **`builder` stage**: Installs build tools (`build-essential`, `git`, `python3-dev`), creates a Python virtual environment, and installs `ffsubsync` from the local source code [Dockerfile:12-33](). A smoke test (`ffs --version`) is run to verify the installation [Dockerfile:34]().
- **`runtime` stage**: Copies the virtual environment from the `builder` stage into a minimal `base` image, setting `/video` as the working directory and `ffs` as the entrypoint [Dockerfile:36-45]().

The `.dockerignore` file ensures that only necessary files are included in the Docker build context, minimizing image size [!.dockerignore:1-19]().

Sources: [Dockerfile:1-45](), [.github/workflows/docker-publish.yml:1-98](), [.dockerignore:1-18]()

## Complete Build and Release Workflow

The following diagram illustrates the complete build and release workflow, from development to deployment:

```mermaid
flowchart LR
    subgraph "Development"
        Code["Code Changes"] --> Test["Testing"]
        Test --> |"Pass"| VersionBump["Version Bump"]
    end
    
    subgraph "Build"
        VersionBump --> |"make bump"| GitTag["Git Tag Created"]
        GitTag --> |"make build"| BuildPackages["Build Packages (sdist, wheel)"]
        BuildPackages --> Artifacts["Build Artifacts"]
    end
    
    subgraph "Deployment"
        Artifacts --> |"make deploy"| DeployChecks["Deployment Checks"]
        DeployChecks --> |"Pass"| PyPIUpload["PyPI Upload"]
        PyPIUpload --> BranchUpdate["Update latest Branch"]
        BranchUpdate --> TagPush["Push Tags"]
    end
    
    subgraph "Automated Releases (GitHub Actions)"
        GitTag -- "on release published" --> BinaryBuild["Build PyInstaller Binaries"]
        BinaryBuild --> ReleaseAssets["Upload to GitHub Release Assets"]
        GitTag -- "on tag push" --> DockerBuild["Build & Publish Docker Image"]
        DockerBuild --> GHCR["Push to GitHub Container Registry"]
    end

    subgraph "GUI Release (Manual/Local)"
        GitTag --> |"PyInstaller (local)"| GUIBuild["Build GUI Applications"]
        GUIBuild --> |"Manual Distribution"| GUIRelease["Windows/macOS Apps"]
    end
```

Sources: [Makefile:1-42](), [scripts/deploy.sh:1-43](), [scripts/bump-version.py:1-21](), [setup.py:1-65](), [gui/build.spec:1-69](), [.github/workflows/build.yml:1-160](), [.github/workflows/docker-publish.yml:1-98]()

## Development Build Commands

For developers working on FFSubSync, the following Makefile targets are available:

| Command | Description |
|---------|-------------|
| `make clean` | Remove build artifacts [Makefile:4-5]() |
| `make build` | Build source and wheel packages [Makefile:7-8]() |
| `make bump` | Increment version and create git tag [Makefile:10-11]() |
| `make deploy` | Deploy to PyPI [Makefile:13-14]() |
| `make black` | Format code using Black [Makefile:16-17]() |
| `make blackcheck` | Check code formatting [Makefile:19-20]() |
| `make lint` | Run code linting (flake8) [Makefile:22-23]() |
| `make typecheck` | Run type checking (mypy) [Makefile:25-26]() |
| `make check_no_typing` | Run pytest with coverage, excluding typing checks [Makefile:28-29]() |
| `make check` | Run all code quality checks (blackcheck, typecheck, check_no_typing) [Makefile:31]() |
| `make test` / `make tests` | Run all tests and checks [Makefile:33-34]() |
| `make deps` | Install runtime dependencies [Makefile:36-37]() |
| `make devdeps` | Install development dependencies [Makefile:39-41]() |

Sources: [Makefile:1-42]()

## Summary

FFSubSync uses a comprehensive build and deployment system that:
1. Ensures consistency through automated versioning and validation
2. Supports both Python package and standalone application distribution
3. Provides multiple deployment targets for different use cases, including PyPI, GitHub Releases (binaries), and GitHub Container Registry (Docker images).
4. Implements safeguards to prevent deployment mistakes

The combination of standard Python packaging tools with custom scripts and GitHub Actions creates a robust system for managing the release process.

---

# Page: Desktop GUI Packaging

# Desktop GUI Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/README.md](gui/README.md)
- [gui/build-windows.sh](gui/build-windows.sh)
- [gui/entrypoint-windows.sh](gui/entrypoint-windows.sh)
- [gui/ffsubsync-gui.py](gui/ffsubsync-gui.py)
- [gui/hooks/hook-webrtcvad.py](gui/hooks/hook-webrtcvad.py)
- [gui/requirements.txt](gui/requirements.txt)
- [resources/img/program_icon.png](resources/img/program_icon.png)

</details>



This page details the packaging process for the desktop Graphical User Interface (GUI) version of `ffsubsync`, focusing on the contents of the `gui/` directory. It covers the PyInstaller specification, custom hooks, macOS and Windows build scripts, and the `ffsubsync_gui` entry point. The goal is to explain how the Python application is bundled into standalone executables for distribution.

## GUI Entry Point

The GUI application is launched via the `ffsubsync-gui.py` script [gui/ffsubsync-gui.py:1-5](). This script simply imports and calls the `main` function from `ffsubsync.ffsubsync_gui` [gui/ffsubsync-gui.py:4-5](). This design separates the entry point from the core GUI logic, which resides within the main `ffsubsync` package.

Sources:
* [gui/ffsubsync-gui.py:1-5]()

## PyInstaller Configuration

PyInstaller is used to bundle the Python application and its dependencies into a single executable. The `gui/` directory contains the necessary files for this process.

### Requirements

The `gui/requirements.txt` file lists the Python packages required for building the GUI application [gui/requirements.txt:1-3](). Key dependencies include:
* `gooey`: Used for automatically generating a GUI from a command-line interface.
* `pyinstaller`: The tool used for packaging the application. A specific version `pyinstaller>=3.6` is required [gui/requirements.txt:2]().
* `requests`: A general-purpose HTTP library.

Sources:
* [gui/requirements.txt:1-3]()

### Custom PyInstaller Hooks

Custom PyInstaller hooks are sometimes necessary to ensure all required files and modules are correctly bundled, especially for packages with complex dependencies or dynamic imports.

#### `webrtcvad` Hook

A custom hook for `webrtcvad` is provided in `gui/hooks/hook-webrtcvad.py` [gui/hooks/hook-webrtcvad.py:1-3](). This hook is specifically designed to handle the `webrtcvad-wheels` package, which is used on Windows. The `README.md` explains that PyInstaller versions `>=3.6` introduce a `webrtcvad` hook that conflicts with `webrtcvad-wheels` on Windows [gui/README.md:3-10](). For macOS, the vanilla `webrtcvad` package works with the built-in PyInstaller hook, but for Windows, this custom hook is needed to correctly bundle the `webrtcvad-wheels` metadata [gui/hooks/hook-webrtcvad.py:3]().

Sources:
* [gui/hooks/hook-webrtcvad.py:1-3]()
* [gui/README.md:3-10]()

### Program Icon

The GUI application uses `resources/img/program_icon.png` as its icon [resources/img/program_icon.png:1-36](). This image file is bundled with the application by PyInstaller.

Sources:
* [resources/img/program_icon.png:1-36]()

## Windows Build Process

The Windows build process is orchestrated using a Docker container to provide a consistent build environment.

### `build-windows.sh`

The `gui/build-windows.sh` script automates the Windows packaging process [gui/build-windows.sh:1-9]().
1. It takes an optional argument `nbits` (defaulting to 64) to specify the target architecture (32-bit or 64-bit) [gui/build-windows.sh:2]().
2. It uses a Docker image `cdrx/pyinstaller-windows` to run the build [gui/build-windows.sh:7]().
3. Inside the Docker container, it first installs the `ffsubsync` package in editable mode (`-e /ffsubsync`) [gui/build-windows.sh:7]().
4. It then executes `gui/entrypoint-windows.sh` within the container to perform the PyInstaller build [gui/build-windows.sh:7]().
5. After the build, it renames the output directory from `./dist/windows` to `./dist/win${nbits}` [gui/build-windows.sh:8-9]().

Sources:
* [gui/build-windows.sh:1-9]()

### `entrypoint-windows.sh`

The `gui/entrypoint-windows.sh` script is executed inside the Docker container during the Windows build [gui/entrypoint-windows.sh:1-47]().
1. It ensures that `.bashrc` is sourced [gui/entrypoint-windows.sh:7]().
2. It allows the working directory to be customized via the `SRCDIR` environment variable [gui/entrypoint-windows.sh:12]().
3. It handles custom PyPI URLs by configuring `pip.ini` if `PYPI_URL` or `PYPI_INDEX_URL` are set [gui/entrypoint-windows.sh:18-30]().
4. It installs dependencies from `requirements.txt` if present [gui/entrypoint-windows.sh:34-36]().
5. **Crucially, it removes the default PyInstaller hook for `webrtcvad.py`** [gui/entrypoint-windows.sh:38](). This is done to prevent conflicts with the `webrtcvad-wheels` package and allow the custom hook (described above) to be used.
6. Finally, it runs PyInstaller with the `--clean`, `-y`, `--dist ./dist/windows`, and `--workpath /tmp` options, using the `.spec` file in the current directory [gui/entrypoint-windows.sh:42]().
7. It then changes the ownership of the output directory [gui/entrypoint-windows.sh:43]().

Sources:
* [gui/entrypoint-windows.sh:1-47]()

### Scikit-Learn Note

The `gui/README.md` mentions an issue with a DLL not being bundled for Scikit-Learn in the Windows PyInstaller build [gui/README.md:13-15](). The solution implemented was to remove the dependency and include a shim for `Pipeline`/`Transformer` functionality [gui/README.md:15]().

Sources:
* [gui/README.md:13-15]()

## Build Process Flow

The following diagram illustrates the Windows build process:

```mermaid
graph TD
    A[Start build-windows.sh] --> B{Determine nbits (32/64)};
    B --> C[Run Docker Container: cdrx/pyinstaller-windows];
    C --> D[Mount /src and /ffsubsync volumes];
    C --> E[Execute entrypoint-windows.sh inside container];

    E --> F[Source .bashrc];
    E --> G{Check for custom PYPI_URL};
    G -- Yes --> H[Configure pip.ini];
    G -- No --> I[Proceed without custom pip.ini];
    H --> J[Change directory to /src (WORKDIR)];
    I --> J;

    J --> K{requirements.txt exists?};
    K -- Yes --> L[pip install -r requirements.txt];
    K -- No --> M[Skip pip install];
    L --> N[Remove PyInstaller's default hook-webrtcvad.py];
    M --> N;

    N --> O[Run PyInstaller with *.spec];
    O --> P[Chown output directory];
    P --> Q[Exit entrypoint-windows.sh];

    Q --> R[Move ./dist/windows to ./dist/win${nbits}];
    R --> S[End build-windows.sh];

    subgraph Docker Container
        F
        G
        H
        I
        J
        K
        L
        M
        N
        O
        P
        Q
    end
```
**Diagram 1: Windows GUI Build Process**

Sources:
* [gui/build-windows.sh:1-9]()
* [gui/entrypoint-windows.sh:1-47]()

## PyInstaller Hook Data Flow

The following diagram illustrates how the custom `webrtcvad` hook integrates into the PyInstaller bundling process.

```mermaid
graph TD
    A[PyInstaller Build Process] --> B{Detect webrtcvad-wheels dependency};
    B -- On Windows --> C[entrypoint-windows.sh removes default hook-webrtcvad.py];
    C --> D[PyInstaller loads custom hook-webrtcvad.py];
    D --> E[hook-webrtcvad.py calls copy_metadata('webrtcvad-wheels')];
    E --> F[Metadata for webrtcvad-wheels is collected];
    F --> G[Bundled Application includes correct webrtcvad-wheels metadata];
    B -- On macOS --> H[PyInstaller uses its built-in hook for vanilla webrtcvad];
    H --> G;
```
**Diagram 2: PyInstaller `webrtcvad` Hook Data Flow**

Sources:
* [gui/hooks/hook-webrtcvad.py:1-3]()
* [gui/README.md:3-10]()
* [gui/entrypoint-windows.sh:38]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [web/package.json](web/package.json)

</details>



This page provides a high-level overview of the documentation system for the `ffsubsync` project. It covers the structure of the Sphinx documentation site, how it is built, and the standards followed for documentation. Detailed information on specific documentation topics can be found in the linked child pages.

## Documentation Structure and Purpose

The `ffsubsync` project uses Sphinx to generate its official documentation, which is hosted on Read the Docs. This documentation serves as the primary source of truth for users and developers, covering installation, usage, advanced features, and internal workings of the project.

The documentation is organized into several key sections, each addressing a specific aspect of `ffsubsync`. The main entry point for the Sphinx documentation is `docs/index.rst` [docs/index.rst:1-4](), which includes a table of contents (`toctree`) linking to all other documentation pages [docs/index.rst:43-55]().

### Documentation Content Map

The documentation is structured to guide users from initial setup to advanced topics and internal details. Each `.rst` file in the `docs/` directory corresponds to a specific section of the documentation.

For a detailed guide to each documentation page and its content, see [Docs Content Map](#7.1).

Sources: [docs/index.rst:43-55]()

## Building the Documentation

The `ffsubsync` documentation is built using Sphinx. The build process is configured to generate HTML documentation, which is then hosted on Read the Docs.

### Build Dependencies

Building the documentation requires specific Python packages, which are listed in `docs/requirements-docs.txt` [docs/requirements-docs.txt:1-4](). These include:
*   `sphinx`: The core documentation generator.
*   `sphinx-argparse`: An extension to automatically document command-line arguments.
*   `sphinx-rtd-theme`: The Read the Docs theme for Sphinx.

### Read the Docs Configuration

The `.readthedocs.yml` file [.readthedocs.yml:1-29]() specifies how Read the Docs should build the documentation. Key configurations include:
*   `version: 2` [.readthedocs.yml:6](): Specifies the configuration file version.
*   `build`: Defines the operating system and tools (e.g., Python version) used for the build environment [.readthedocs.yml:9-12]().
*   `sphinx`: Points to the Sphinx configuration file `docs/conf.py` [.readthedocs.yml:16]().
*   `python.install`: Specifies how to install project dependencies, including the `ffsubsync` package itself and the documentation-specific requirements from `docs/requirements-docs.txt` [.readthedocs.yml:23-26]().

### Sphinx Configuration

The `docs/conf.py` file [docs/conf.py:1-58]() contains the main configuration for Sphinx. It defines project metadata, enables Sphinx extensions, and sets the HTML theme.
*   `project`, `copyright`, `author`: Basic project information [docs/conf.py:19-21]().
*   `extensions`: Lists the Sphinx extensions used, such as `sphinx.ext.autodoc` for documenting Python code, `sphinxarg.ext` for CLI documentation, and `sphinx_rtd_theme` for the theme [docs/conf.py:33-37]().
*   `html_theme`: Sets the documentation theme to `sphinx_rtd_theme` [docs/conf.py:52]().

### Build Process

The documentation can be built locally using `make` commands defined in `docs/Makefile` [docs/Makefile:1-20](). The `Makefile` provides targets for various output formats, such as HTML.

For detailed instructions on building the documentation locally and the Read the Docs configuration, see [Docs Build and Hosting](#7.2).

Sources: [docs/requirements-docs.txt:1-4](), [.readthedocs.yml:1-29](), [docs/conf.py:1-58](), [docs/Makefile:1-20]()

## Documentation Standards

The `ffsubsync` project adheres to several documentation standards to ensure consistency, clarity, and maintainability.

### Sphinx and reStructuredText

All documentation pages are written in reStructuredText (`.rst`) format, which is processed by Sphinx. This allows for rich formatting, cross-referencing, and integration with Python docstrings.

### Command-Line Interface Documentation

The `sphinxarg.ext` extension [docs/conf.py:35]() is used to automatically generate documentation for the command-line interface (CLI) from the `argparse` definitions in the `ffsubsync` codebase. This ensures that the CLI documentation is always up-to-date with the available options.

### Python Docstrings

Python modules, classes, functions, and methods are expected to have comprehensive docstrings. While `sphinx.ext.autodoc` [docs/conf.py:34]() is enabled, explicit `.. automodule::`, `.. autoclass::`, and `.. autofunction::` directives are used in the `.rst` files to pull in these docstrings.

### Read the Docs Theme

The `sphinx_rtd_theme` [docs/conf.py:36]() is used to provide a consistent and user-friendly visual style for the documentation, matching the standard Read the Docs appearance.

### Documentation Workflow

```mermaid
graph TD
    A["Source Code (.py)"] --> B["Python Docstrings"]
    C["CLI Argument Parsing (argparse)"] --> D["sphinxarg.ext"]
    E["reStructuredText (.rst) Files"] --> F["Sphinx Directives (e.g., .. automodule::)"]
    B --> F
    D --> F
    F --> G["Sphinx Build (sphinx-build)"]
    G --> H["HTML Output (_build/html)"]
    H --> I["Read the Docs Hosting"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Documentation Generation Workflow**

Sources: [docs/conf.py:34-36]()

---

# Page: Docs Content Map

# Docs Content Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced.rst](docs/advanced.rst)
- [docs/browser.rst](docs/browser.rst)
- [docs/cli.rst](docs/cli.rst)
- [docs/encoding.rst](docs/encoding.rst)
- [docs/how_it_works.rst](docs/how_it_works.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/library.rst](docs/library.rst)
- [docs/usage.rst](docs/usage.rst)

</details>



This page serves as a guide to the various documentation pages for `ffsubsync`, outlining their purpose and the content they cover. It acts as a central map to help users and developers navigate the project's documentation.

## Installation

The `installation` page (`docs/installation.rst`) details how to set up `ffsubsync`. It covers the prerequisites, primarily the `ffmpeg` tool, and provides instructions for installing `ffmpeg` on different operating systems like macOS and Debian/Ubuntu [docs/installation.rst:8-26](). It also explains how to install the `ffsubsync` Python package using `pip` [docs/installation.rst:37-41]() and how to install the bleeding-edge version directly from GitHub [docs/installation.rst:48-52](). Special attention is given to the optional `torch` extra for advanced VADs [docs/installation.rst:54-64]() and the nuances of character encoding detectors [docs/installation.rst:67-74](). Finally, it provides instructions for using `ffsubsync` via Docker images [docs/installation.rst:76-90]().

Sources:
- `docs/installation.rst`

## Usage

The `usage` page (`docs/usage.rst`) provides practical examples and common use cases for `ffsubsync`. It starts by explaining the core concept: taking a reference and an input subtitle to produce a synchronized output [docs/usage.rst:4-6](). It demonstrates how to sync subtitles against a video file [docs/usage.rst:9-17]() and against another subtitle file [docs/usage.rst:22-38](). The page also covers features like automatic input subtitle detection based on file names [docs/usage.rst:40-55](), reading from and writing to standard streams for pipeline integration [docs/usage.rst:60-71](), and using remote URLs as references [docs/usage.rst:73-88](). It concludes by explaining the output information provided by `ffsubsync` [docs/usage.rst:90-96]().

Sources:
- `docs/usage.rst`

## CLI Reference

The `cli` page (`docs/cli.rst`) is an exhaustive reference for all command-line options available in `ffsubsync`. It states that the options are generated directly from `ffsubsync`'s argument parser [docs/cli.rst:4-5]() and are available through any of the three entry points: `ffs`, `subsync`, or `ffsubsync` [docs/cli.rst:5-6](). The page uses `argparse` Sphinx extension to auto-generate the documentation from the `ffsubsync.ffsubsync.make_parser` function [docs/cli.rst:8-11]().

Sources:
- `docs/cli.rst`

## Advanced Options

The `advanced` page (`docs/advanced.rst`) delves into more specialized `ffsubsync` features and flags. It groups these options by the problem they solve.

### Framerate Correction

This section explains how `ffsubsync` handles progressive subtitle drift caused by framerate mismatches [docs/advanced.rst:10-16](). It details the default behavior of trying common framerate ratios and introduces the `--gss` flag for golden-section search for optimal ratios [docs/advanced.rst:21-25](). The `--no-fix-framerate` option to disable framerate correction and `--skip-infer-framerate-ratio` to skip heuristic ratio guessing are also covered [docs/advanced.rst:26-32]().

Sources:
- `docs/advanced.rst`

### Mid-file Breaks (Piecewise Sync)

This section addresses scenarios where a single global offset is insufficient due to mid-file changes like commercial breaks or scene insertions [docs/advanced.rst:36-41](). It introduces the `--split-penalty` flag, which enables an `alass`-style piecewise alignment using dynamic programming [docs/advanced.rst:43-49](). The `--split-length-penalty` and `--split-subsample` options for fine-tuning the split behavior are also explained [docs/advanced.rst:50-60]().

Sources:
- `docs/advanced.rst`

### Voice-Activity Detectors (`--vad`)

When the reference is video or audio, `ffsubsync` uses a Voice Activity Detector (VAD) to label speech [docs/advanced.rst:71-72](). This section describes the available VAD backends:
- `webrtc`: The default fallback, fast and dependency-light [docs/advanced.rst:76-78]().
- `auditok`: An energy-based detector, useful for low-quality audio [docs/advanced.rst:81-85]().
- `silero`: A neural VAD requiring PyTorch, more robust on noisy audio [docs/advanced.rst:88-92]().
- `fused` variants (`weighted`, `intersection`, `union`): Combine WebRTC and Silero detectors for different strategies [docs/advanced.rst:94-98]().
Each detector also has a `subs_then_` variant that prioritizes embedded subtitles [docs/advanced.rst:100-101]().

Sources:
- `docs/advanced.rst`

### The Quality Gate (Bulk Syncing)

This feature helps prevent confidently wrong synchronizations when processing many files [docs/advanced.rst:105-108](). The `--skip-sync-on-low-quality` flag leaves untrustworthy alignments untouched. Three thresholds define "untrustworthy":
- `--min-score`: Rejects alignments below a certain score [docs/advanced.rst:112-115]().
- `--quality-max-offset-seconds`: Rejects alignments with offsets exceeding a specified duration [docs/advanced.rst:116-118]().
- `--max-framerate-deviation`: Rejects alignments where the framerate scale factor deviates too much from 1.0 [docs/advanced.rst:119-122]().
If an alignment is rejected, the original subtitles are written, and the sync is reported as unsuccessful [docs/advanced.rst:125-126]().

Sources:
- `docs/advanced.rst`

### Long and Remote References

This section addresses the performance impact of long or remotely-streamed references [docs/advanced.rst:130-132](). It introduces flags to mitigate this cost:
- `--max-duration-seconds N`: Processes only the first `N` seconds of the reference, especially effective for remote references [docs/advanced.rst:135-144]().

Sources:
- `docs/advanced.rst`

## Character Encoding

The `encoding` page (`docs/encoding.rst`) explains how `ffsubsync` handles the complex issue of character encodings in subtitle files.

### Automatic Detection (`infer`)

By default, `ffsubsync` uses an `infer` mode for input encoding [docs/encoding.rst:15-16](). It reads subtitle files as raw bytes and employs a character-encoding detection library to guess the encoding [docs/encoding.rst:17-19](). A preference order for detectors is established: `cchardet` (fast C-based), `charset_normalizer` (pure-Python, always installed), and `chardet` (classic pure-Python) [docs/encoding.rst:22-26](). The detected encoding is logged, and decoding uses Python's `errors="replace"` mode for resilience [docs/encoding.rst:29-33]().

Sources:
- `docs/encoding.rst`

### Byte-order Marks (BOMs)

The page clarifies that no special BOM-stripping code is needed because BOMs are part of what the detector inspects, and Python's decoders handle them appropriately [docs/encoding.rst:37-42]().

Sources:
- `docs/encoding.rst`

### Forcing an Encoding

Users can explicitly specify an encoding using `--encoding` to bypass automatic detection [docs/encoding.rst:45-50](). Any codec name understood by Python is accepted [docs/encoding.rst:52-53]().

Sources:
- `docs/encoding.rst`

### Output Encoding

Output encoding is controlled separately by `--output-encoding`, which defaults to `utf-8` [docs/encoding.rst:57-58](). The special value `same` can be used to preserve the input's encoding [docs/encoding.rst:61-62]().

Sources:
- `docs/encoding.rst`

### Reference Encoding

When the reference is a subtitle file, its encoding is auto-detected similarly to the input. It can be overridden with `--reference-encoding` [docs/encoding.rst:76-79]().

Sources:
- `docs/encoding.rst`

### The `cchardet` Availability Caveat

This section details the availability of the `cchardet` detector, which is the fastest and often most accurate [docs/encoding.rst:85-87](). It explains that `ffsubsync` uses `faust-cchardet` (a maintained fork) which installs under the module name `cchardet` [docs/encoding.rst:90-96](). `faust-cchardet` is a dependency only for Python versions less than 3.13 [docs/encoding.rst:100-107](). This means on Python 3.13+, `cchardet` is not installed, and detection falls back to `charset_normalizer` and `chardet` [docs/encoding.rst:110-115](). Solutions for incorrect detection on Python 3.13+ are provided: explicit encoding or using an older Python version [docs/encoding.rst:118-124]().

Sources:
- `docs/encoding.rst`

## How It Works

The `how_it_works` page (`docs/how_it_works.rst`) explains the underlying algorithm `ffsubsync` uses for subtitle synchronization.

### Algorithm Steps

The core algorithm operates in three steps:
1.  **Discretize**: Both the reference (video audio or existing subtitle timings) and input subtitles are chopped into 10 ms windows [docs/how_it_works.rst:7-8]().
2.  **Label speech**: Each 10 ms window is labeled as containing speech or not. For subtitles, this is based on subtitle presence. For audio, a Voice Activity Detector (VAD) is used [docs/how_it_works.rst:10-14]().
3.  **Align**: The two binary strings (reference and subtitle speech labels) are aligned by searching for the shift that maximizes a score based on matched speech intervals [docs/how_it_works.rst:16-19]().
If framerate correction is enabled, this search is repeated across candidate framerate ratios [docs/how_it_works.rst:21-23]().

Sources:
- `docs/how_it_works.rst`

### Why the FFT

The page explains that scoring every possible shift for long binary strings is computationally expensive (O(n²)) [docs/how_it_works.rst:28-30](). The key insight is that "score all shifts" is a convolution, which can be computed efficiently in O(n log n) using the Fast Fourier Transform (FFT) [docs/how_it_works.rst:30-33](). The `numpy` library provides the FFT machinery [docs/how_it_works.rst:33-34]().

Sources:
- `docs/how_it_works.rst`

### Speed

A typical sync against a video takes 20-30 seconds, with audio extraction being the dominant cost. Syncing against an already-correct subtitle is much faster, often under a second [docs/how_it_works.rst:38-42]().

Sources:
- `docs/how_it_works.rst`

### Limitations

`ffsubsync` primarily corrects global offsets and framerate mismatches, which covers most desync issues [docs/how_it_works.rst:46-50](). It does not inherently handle mid-video splits or breaks that are present in one source but not the other, such as ad breaks [docs/how_it_works.rst:52-56]().

Sources:
- `docs/how_it_works.rst`

## Reference Input Types

This page is implicitly covered across `usage.rst` and `advanced.rst`. The `usage` page mentions that `ffsubsync` decides what to do based on the reference's file extension, allowing subtitle files (e.g., `.srt`, `.ass`) to skip audio extraction [docs/usage.rst:33-36](). It also notes that video/audio files and remote URLs can serve as references [docs/usage.rst:73-84](). The `installation` page also mentions that `ffmpeg` is only required when the reference is a video or audio file [docs/installation.rst:28-32]().

Sources:
- `docs/usage.rst`
- `docs/installation.rst`

## Browser (WebAssembly) Application

The `browser` page (`docs/browser.rst`) describes the in-browser version of `ffsubsync`.

### Overview

`ffsubsync` can run entirely in a web browser using WebAssembly, Pyodide, and `ffmpeg.wasm` [docs/browser.rst:4-6](). This client-side execution ensures privacy as files never leave the user's machine [docs/browser.rst:6-7](). The application is available at `https://smacke.github.io/ffsubsync` [docs/browser.rst:9]().

Sources:
- `docs/browser.rst`

### How to Use It

The usage steps involve opening the URL, picking a reference type (subtitle, video, or audio), choosing the reference and subtitles to sync, clicking "Sync subtitles," and downloading the result [docs/browser.rst:14-21](). It explains that subtitle references align files by cross-correlating speech patterns, while video/audio references are decoded by `ffmpeg.wasm` and processed by a VAD [docs/browser.rst:23-26]().

Sources:
- `docs/browser.rst`

### Large Video Files

The browser version handles large video files efficiently by not loading them entirely into memory. Instead, files are mounted into `ffmpeg.wasm` via `WORKERFS`, which reads lazily, so only downsampled audio occupies memory [docs/browser.rst:30-34]().

Sources:
- `docs/browser.rst`

### Voice-activity Detection

The browser version uses WebRTC VAD, compiled to WebAssembly, as its default [docs/browser.rst:37-39](). If unavailable, video/audio references are disabled, but subtitle references still work [docs/browser.rst:39-40]().

Sources:
- `docs/browser.rst`

### Privacy

All syncing occurs locally in the browser tab, ensuring subtitle and video/audio files are not uploaded [docs/browser.rst:48-50](). Network traffic is limited to a one-time download of the WebAssembly runtime and anonymous Google Analytics usage events (e.g., sync started/completed, output downloaded, options toggled) [docs/browser.rst:51-58](). Crucially, filenames, file contents, and file sizes are never sent over the network [docs/browser.rst:60-61](). The command-line tool makes no analytics calls [docs/browser.rst:61]().

Sources:
- `docs/browser.rst`

### For Developers

The site is a static bundle built from the `web/` directory of the repository [docs/browser.rst:66-67](). Instructions for building (`make site`), serving locally (`make serve`), and running tests (`make test`) are provided in `web/README.md` [docs/browser.rst:67-69]().

Sources:
- `docs/browser.rst`

## Python Library API

The `library` page (`docs/library.rst`) details how to use `ffsubsync` programmatically as a Python library.

### Programmatic Usage

The core functionality is exposed through `ffsubsync.run`, which accepts an `argparse.Namespace` object [docs/library.rst:4-6](). The `ffsubsync.ffsubsync.make_parser` function can be used to create this namespace from an argument list [docs/library.rst:6-14](). The `run` function returns a dictionary containing the outcome, including `retval`, `sync_was_successful`, `offset_seconds`, and `framerate_scale_factor` [docs/library.rst:19-21]().

```mermaid
graph TD
    A[Python Script] --> B{import ffsubsync};
    B --> C{from ffsubsync.ffsubsync import make_parser};
    C --> D[args = make_parser().parse_args(...)];
    D --> E[result = ffsubsync.run(args)];
    E --> F{Process result dictionary};
    F --> G[print(result["sync_was_successful"])];
    F --> H[print(result["offset_seconds"], result["framerate_scale_factor"])];
```
**Diagram 1: Programmatic Usage Flow**

Sources:
- `docs/library.rst`

### Reporting Progress

To display progress in a custom UI, a `progress_handler` can be passed to `ffsubsync.run` [docs/library.rst:25-26](). This handler is called repeatedly with a `ffsubsync.speech_transformers.ProgressInfo` object during audio decoding [docs/library.rst:27-30](). The `ProgressInfo` object provides `processed_seconds`, `total_seconds`, and `fraction` [docs/library.rst:32-33](). Exceptions within the handler are logged and swallowed to prevent sync abortion [docs/library.rst:45-47]().

```mermaid
sequenceDiagram
    participant P as "Python Script"
    participant F as "ffsubsync.run()"
    participant A as "Audio Decoding"
    participant H as "progress_handler"

    P->F: Call ffsubsync.run(args, progress_handler=on_progress)
    F->A: Start audio processing
    loop During audio decoding
        A-->F: Update progress
        F->H: Call on_progress(info: ProgressInfo)
        H-->F: (Return)
    end
    A-->F: Audio processing complete
    F-->P: Return result dictionary
```
**Diagram 2: Progress Reporting Flow**

Sources:
- `docs/library.rst`

### API Reference

The page includes an API reference for `ffsubsync.run` and `ffsubsync.ProgressInfo` using Sphinx `autofunction` and `autoclass` directives [docs/library.rst:52-55]().

Sources:
- `docs/library.rst`

---

# Page: Docs Build and Hosting

# Docs Build and Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/_templates/.keep](docs/_templates/.keep)
- [docs/make.bat](docs/make.bat)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)

</details>



This page details the configuration and processes involved in building and hosting the `ffsubsync` documentation. It covers the Read the Docs configuration, the documentation-specific Python dependencies, and the `Makefile`/`make.bat` targets used for local documentation builds.

## Read the Docs Configuration

The `ffsubsync` documentation is hosted on Read the Docs, and its build process is configured via the `.readthedocs.yml` file [./readthedocs.yml:1-30](). This YAML file specifies the environment and steps Read the Docs uses to build the Sphinx documentation.

### Configuration Details

*   **Version**: The configuration uses version `2` of the Read the Docs configuration file format [./readthedocs.yml:6]().
*   **Build Environment**:
    *   **Operating System**: The documentation is built on `ubuntu-24.04` [./readthedocs.yml:10]().
    *   **Python Version**: Python `3.12` is used for the build process [./readthedocs.yml:12]().
*   **Sphinx Configuration**:
    *   The main Sphinx configuration file is located at `docs/conf.py` [./readthedocs.yml:16]().
*   **Output Formats**: In addition to HTML, the documentation is configured to be built into a PDF format [./readthedocs.yml:19]().
*   **Python Dependencies**:
    *   The `ffsubsync` package itself is installed in editable mode (`-e .`) [./readthedocs.yml:25-26](). This ensures that any modules or scripts within the main project directory are available during the documentation build.
    *   Additional documentation-specific requirements are installed from `docs/requirements-docs.txt` [./readthedocs.yml:27]().
*   **Submodules**: All Git submodules are excluded from the build process [./readthedocs.yml:29-30]().

### Read the Docs Build Process
```mermaid
graph TD
    A[Read the Docs Trigger] --> B{Read .readthedocs.yml};
    B --> C[Set OS: ubuntu-24.04];
    B --> D[Set Python: 3.12];
    B --> E[Install Project: pip install -e .];
    B --> F[Install Docs Requirements: pip install -r docs/requirements-docs.txt];
    B --> G[Run Sphinx Build: sphinx-build -M html docs/ _build];
    G --> H[Generate PDF: sphinx-build -M pdf docs/ _build];
    H --> I[Host Documentation];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style D fill:#bbf,stroke:#333,stroke-width:2px;
    style E fill:#bbf,stroke:#333,stroke-width:2px;
    style F fill:#bbf,stroke:#333,stroke-width:2px;
    style G fill:#bbf,stroke:#333,stroke-width:2px;
    style H fill:#bbf,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Read the Docs Build Workflow**

Sources:
- [./readthedocs.yml:1-30]()

## Documentation Requirements

The documentation build process relies on a specific set of Python packages, which are listed in `docs/requirements-docs.txt` [./docs/requirements-docs.txt:1-4]().

### `docs/requirements-docs.txt` Contents

```
# docs
sphinx
sphinx-argparse
sphinx-rtd-theme
```

*   **`sphinx`**: The core documentation generator [./docs/requirements-docs.txt:2]().
*   **`sphinx-argparse`**: An extension for Sphinx that automatically documents `argparse` command-line interfaces [./docs/requirements-docs.txt:3](). This is crucial for generating documentation for `ffsubsync`'s CLI.
*   **`sphinx-rtd-theme`**: The Read the Docs theme for Sphinx, providing the visual styling for the documentation [./docs/requirements-docs.txt:4]().

Sources:
- [./docs/requirements-docs.txt:1-4]()

## Local Documentation Build Targets

The `ffsubsync` project provides `Makefile` and `make.bat` files within the `docs/` directory to facilitate local building of the documentation. These scripts wrap the `sphinx-build` command, making it easier to generate various output formats.

### `Makefile` (Linux/macOS)

The `docs/Makefile` [./docs/Makefile:1-20]() is a standard GNU Make file for Sphinx projects.

*   **Variables**:
    *   `SPHINXOPTS`: Options passed directly to `sphinx-build` [./docs/Makefile:6]().
    *   `SPHINXBUILD`: Path to the `sphinx-build` executable, defaulting to `sphinx-build` [./docs/Makefile:7]().
    *   `SOURCEDIR`: The directory containing the Sphinx source files, set to `.` (the `docs/` directory itself) [./docs/Makefile:8]().
    *   `BUILDDIR`: The output directory for the built documentation, set to `_build` [./docs/Makefile:9]().
*   **`help` Target**:
    *   The default target, executed when `make` is run without arguments [./docs/Makefile:12]().
    *   It calls `sphinx-build -M help` to display available Sphinx build targets (e.g., `html`, `latex`, `pdf`) [./docs/Makefile:13]().
*   **Catch-all Target**:
    *   The `%: Makefile` rule [./docs/Makefile:19]() acts as a catch-all. Any target not explicitly defined (e.g., `html`, `clean`) will be passed directly to `sphinx-build -M $@` [./docs/Makefile:20](). This allows users to run `make html` or `make clean` directly.

### `make.bat` (Windows)

The `docs/make.bat` [./docs/make.bat:1-35]() provides similar functionality for Windows environments.

*   **Environment Setup**:
    *   It sets `SPHINXBUILD` to `sphinx-build` if not already defined [./docs/make.bat:7-9]().
    *   `SOURCEDIR` and `BUILDDIR` are set to `.` and `_build` respectively [./docs/make.bat:10-11]().
*   **Error Handling**:
    *   It checks if `sphinx-build` is available in the system's PATH [./docs/make.bat:15-26](). If not, it prints an informative error message and exits.
*   **Build Command**:
    *   Similar to the `Makefile`, it calls `sphinx-build -M %1 %SOURCEDIR% %BUILDDIR% %SPHINXOPTS% %O%` [./docs/make.bat:28](), where `%1` is the target (e.g., `html`).
*   **`help` Target**:
    *   If no argument is provided, it jumps to the `:help` label [./docs/make.bat:13, 31]() and executes `sphinx-build -M help` [./docs/make.bat:32]().

### Local Build Workflow
```mermaid
graph TD
    A[User executes "make html" (Linux/macOS) or "make.bat html" (Windows)] --> B{Check OS};
    B -- Linux/macOS --> C[docs/Makefile];
    B -- Windows --> D[docs/make.bat];

    C --> C1[Set SPHINXOPTS, SPHINXBUILD, SOURCEDIR, BUILDDIR];
    C1 --> C2[Execute: sphinx-build -M html docs/ _build];

    D --> D1[Set SPHINXBUILD, SOURCEDIR, BUILDDIR];
    D1 --> D2{Check if sphinx-build is in PATH};
    D2 -- Yes --> D3[Execute: sphinx-build -M html docs/ _build];
    D2 -- No --> D4[Display error and exit];

    C2 --> E[Generated HTML documentation in docs/_build/html];
    D3 --> E;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style D fill:#bbf,stroke:#333,stroke-width:2px;
    style C1 fill:#bbf,stroke:#333,stroke-width:2px;
    style C2 fill:#bbf,stroke:#333,stroke-width:2px;
    style D1 fill:#bbf,stroke:#333,stroke-width:2px;
    style D2 fill:#f9f,stroke:#333,stroke-width:2px;
    style D3 fill:#bbf,stroke:#333,stroke-width:2px;
    style D4 fill:#fbb,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Local Documentation Build Process**

Sources:
- [./docs/Makefile:1-20]()
- [./docs/make.bat:1-35]()
- [./docs/.gitignore:1-1]()

---

# Page: Glossary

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