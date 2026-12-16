<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/watch/SKILL.md](skills/watch/SKILL.md)
- [skills/watch/scripts/config.py](skills/watch/scripts/config.py)
- [skills/watch/scripts/frames.py](skills/watch/scripts/frames.py)
- [skills/watch/scripts/setup.py](skills/watch/scripts/setup.py)
- [skills/watch/scripts/whisper.py](skills/watch/scripts/whisper.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the `claude-video` repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the video processing pipeline.

## System Overview & Data Flow

The following diagram illustrates the transition from user input (Natural Language Space) to the internal processing entities (Code Entity Space).

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    User["User Input (URL/Path)"] -- "Invokes" --> WatchPy["scripts/watch.py (main)"]
    
    subgraph "Processing Pipeline"
        WatchPy -- "Downloads" --> DownloadPy["scripts/download.py (download)"]
        WatchPy -- "Extracts Frames" --> FramesPy["scripts/frames.py (extract)"]
        WatchPy -- "Transcript (Tier 1)" --> TranscribePy["scripts/transcribe.py (parse_vtt)"]
        WatchPy -- "Transcript (Tier 2 Fallback)" --> WhisperPy["scripts/whisper.py (transcribe_video)"]
    end

    DownloadPy -- "Wraps" --> YTDLP["yt-dlp (External)"]
    FramesPy -- "Wraps" --> FFMPEG["ffmpeg / ffprobe (External)"]
    WhisperPy -- "Calls" --> GroqAPI["Groq / OpenAI API"]

    WatchPy -- "Produces" --> Markdown["Markdown Report"]
    Markdown -- "Consumed by" --> Claude["Claude (Multimodal LLM via Read tool)"]
```
**Sources:** [skills/watch/scripts/watch.py:24-105](), [skills/watch/scripts/download.py:1-10](), [skills/watch/scripts/frames.py:1-8](), [skills/watch/scripts/whisper.py:1-10]()

---

## Core Definitions

### Auto-FPS (Budgeting)
A duration-aware algorithm that calculates the optimal Frames Per Second (FPS) to stay within a specific token/frame budget. Instead of a fixed rate, it scales inversely with video duration to ensure short videos are dense and long videos remain within the specified cap.
*   **Implementation:** Found in `scripts/frames.py` via `auto_fps()` [skills/watch/scripts/frames.py:122-138]() and `auto_fps_focus()` [skills/watch/scripts/frames.py:141-159]().
*   **Hard Caps:** The system default is 100 frames for `balanced` mode [skills/watch/scripts/config.py:68-69](), clamped to a maximum of 2.0 FPS [skills/watch/scripts/frames.py:19-19]().

### Detail Dial
A user-configurable setting that controls the intensity of frame extraction and transcription.
*   **Modes:** `transcript` (no frames), `efficient` (keyframes, cap 50), `balanced` (scene-aware, cap 100), and `token-burner` (scene-aware, uncapped) [CHANGELOG.md:8-8](), [skills/watch/scripts/config.py:14-14]().
*   **Configuration:** Stored as `WATCH_DETAIL` in `~/.config/watch/.env` [skills/watch/scripts/config.py:51-58]().

### Frame Deduplication
A process that removes near-identical frames (e.g., static slides in a screen recording) before they reach the LLM to save tokens.
*   **Implementation:** Each frame is downscaled to a 16x16 grayscale thumbnail; if the mean per-pixel difference from the last *kept* frame is $\le 2.0$, it is dropped [CHANGELOG.md:9-9](), [skills/watch/scripts/frames.py:31-38]().

### Focused Mode
A state triggered when a user provides `--start` or `--end` timestamps. In this mode, the `auto_fps_focus` algorithm is used to provide a denser frame budget for the specified segment, and transcripts are filtered to match the range.
*   **Code Pointer:** Triggered in `scripts/watch.py` when `args.start` or `args.end` is present [skills/watch/scripts/watch.py:81-86]().
*   **Logic:** Uses `filter_range()` in `scripts/transcribe.py` [skills/watch/scripts/transcribe.py:70-80]() to prune the text output.

### Preflight System
A set of checks performed before the main pipeline runs to ensure the environment is ready (binaries installed, API keys configured).
*   **Implementation:** `scripts/setup.py` [skills/watch/scripts/setup.py:1-18]().
*   **States:** The `is_first_run()` function checks for the `SETUP_COMPLETE` marker [skills/watch/scripts/setup.py:124-127]().

### Rolling Duplicates
A common artifact in YouTube auto-generated WebVTT subtitles where text appears multiple times as it "scrolls" on screen. The codebase includes a deduplication engine to clean these into a readable transcript.
*   **Implementation:** `_dedupe()` in `scripts/transcribe.py` [skills/watch/scripts/transcribe.py:55-67]().

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **.skill file** | A zipped bundle used to install the tool into the claude.ai web interface. | [skills/watch/scripts/build-skill.sh:1-15]() |
| **Fast Seek** | Placing the `-ss` flag before `-i` in ffmpeg to snap to keyframes quickly rather than decoding from the start. | [skills/watch/scripts/frames.py:187-188]() |
| **Groq Preference** | The system prefers the Groq Whisper backend over OpenAI due to speed and cost. | [skills/watch/scripts/whisper.py:65-66](), [skills/watch/scripts/setup.py:38-47]() |
| **Native Captions** | Subtitles extracted directly from the video source (e.g., YouTube VTT) without using AI transcription. | [skills/watch/scripts/watch.py:110-115]() |
| **Setup Marker** | The `SETUP_COMPLETE=true` flag in `~/.config/watch/.env` that suppresses the installer wizard on subsequent runs. | [skills/watch/scripts/setup.py:124-127]() |
| **Whisper Fallback** | The process of extracting audio and sending it to a speech-to-text API when no native captions are found. | [skills/watch/scripts/whisper.py:1-10]() |
| **Whisper Auto-chunking** | Splitting audio into ~24MB chunks to bypass the 25MB API upload limit. | [CHANGELOG.md:10-10](), [skills/watch/scripts/whisper.py:37-44]() |

**Sources:** [skills/watch/scripts/watch.py:119-131](), [skills/watch/scripts/transcribe.py:55-67](), [skills/watch/scripts/setup.py:31-49](), [skills/watch/scripts/frames.py:187-193]()

---

## Component Interaction Diagram

This diagram shows how the internal scripts and functions interact during a standard `/watch` execution.

### Execution Flow: watch.py to Claude
```mermaid
sequenceDiagram
    participant CLI as "watch.py (main)"
    participant Setup as "setup.py (is_first_run)"
    participant DL as "download.py (download)"
    participant FR as "frames.py (extract)"
    participant TR as "transcribe.py (parse_vtt)"
    participant WH as "whisper.py (transcribe_video)"

    CLI->>Setup: is_first_run() check
    CLI->>DL: download(source, work_dir)
    DL-->>CLI: Result dict {video_path, subtitle_path}
    CLI->>FR: get_metadata(video_path)
    CLI->>FR: extract(fps, resolution, max_frames)
    FR-->>CLI: list[frame_paths]
    
    alt Subtitles Exist
        CLI->>TR: parse_vtt(subtitle_path)
    else No Subtitles
        CLI->>WH: transcribe_video(video_path)
    end
    
    CLI->>CLI: format_markdown_report()
    Note over CLI: Report prints frame paths and transcript
```
**Sources:** [skills/watch/scripts/watch.py:24-105](), [skills/watch/scripts/watch.py:107-145](), [skills/watch/scripts/setup.py:124-127](), [skills/watch/scripts/frames.py:162-170]()

---

## Environment & Configuration

### Config Directory
The persistent storage for user configuration and API keys.
*   **Path:** `~/.config/watch/` [skills/watch/scripts/config.py:9-9]().
*   **Primary File:** `.env` [skills/watch/scripts/config.py:10-10]().

### API Backends
The two supported Whisper providers:
1.  **Groq:** Uses `whisper-large-v3` [skills/watch/scripts/whisper.py:29-30]().
2.  **OpenAI:** Uses `whisper-1` [skills/watch/scripts/whisper.py:32-33]().

**Sources:** [skills/watch/scripts/config.py:9-15](), [skills/watch/scripts/whisper.py:29-33]()