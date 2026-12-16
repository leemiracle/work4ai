<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 2 Architecture & Processing Pipeline · fetched 2026-11-19 -->

# Architecture & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/watch/scripts/watch.py](skills/watch/scripts/watch.py)

</details>



The `/watch` system is designed to transform unstructured video data (URLs or local files) into a structured multimodal report that an LLM can ingest. The pipeline is linear, beginning with input resolution and ending with a Markdown report containing frame paths and a timestamped transcript.

### High-Level Flow

The pipeline follows a strict sequence:
1.  **Preflight**: Environment validation via `setup.py` [skills/watch/scripts/watch.py:71]().
2.  **Ingestion**: Fetching video and native subtitles via `yt-dlp` wrappers [skills/watch/scripts/watch.py:97-129]().
3.  **Analysis**: Determining optimal frame budgets and FPS based on duration and detail mode [skills/watch/scripts/watch.py:155-162]().
4.  **Extraction & Dedup**: Generating JPEG frames via `ffmpeg` and collapsing visually identical frames [skills/watch/scripts/watch.py:173-195]().
5.  **Transcription**: Parsing native captions or generating them via Whisper API [skills/watch/scripts/watch.py:202-218]().
6.  **Reporting**: Aggregating all data into a Markdown format for the LLM [skills/watch/scripts/watch.py:226-267]().

### System Architecture Diagram

This diagram maps the logical processing stages to the specific Python modules and external binaries responsible for them.

```mermaid
graph TD
    User["User Input (URL/Path)"] --> Watch["scripts/watch.py (Orchestrator)"]
    
    subgraph "Ingestion Layer"
        Watch --> DL["scripts/download.py"]
        DL --> YTDLP["yt-dlp (Binary)"]
    end
    
    subgraph "Visual Processing"
        Watch --> FR["scripts/frames.py"]
        FR --> FFPROBE["ffprobe (Metadata)"]
        FR --> FFMPEG["ffmpeg (Extraction)"]
    end
    
    subgraph "Textual Processing"
        Watch --> TR["scripts/transcribe.py"]
        TR --> WH["scripts/whisper.py (Fallback)"]
        WH --> API["Groq / OpenAI API"]
    end
    
    Watch --> Report["Markdown Report (stdout)"]
    Report --> LLM["Claude (Read Tool)"]
```

**Sources:**
- [skills/watch/scripts/watch.py:25-69]()
- [skills/watch/scripts/watch.py:97-105]()
- [skills/watch/scripts/watch.py:173-195]()

---

### 2.1 Orchestrator: `watch.py`
The `scripts/watch.py` script serves as the central controller. It manages the lifecycle of a single `/watch` command, including temporary directory creation [skills/watch/scripts/watch.py:83-87](), sequencing calls to the download and extraction modules, and calculating the final frame budget based on the selected `--detail` mode (`transcript`, `efficient`, `balanced`, or `token-burner`) [skills/watch/scripts/watch.py:35-40](). It also handles the "Focus Mode" logic which densifies frame extraction when `--start` or `--end` flags are provided [skills/watch/scripts/watch.py:155-156]().

For details, see [Orchestrator: watch.py](#2.1).

**Sources:**
- [skills/watch/scripts/watch.py:1-22]()
- [skills/watch/scripts/watch.py:72-81]()
- [skills/watch/scripts/watch.py:150-162]()

---

### 2.2 Video Download: `download.py`
The `scripts/download.py` module abstracts the complexity of fetching remote content. It wraps `yt-dlp` to handle a wide variety of video platforms and is specifically tuned to extract "native" subtitles (both manual and auto-generated) during the download process to avoid expensive transcription fallbacks [skills/watch/scripts/watch.py:98-100](). It resolves local file paths and returns a structured dictionary containing metadata and filesystem paths [skills/watch/scripts/watch.py:91]().

For details, see [Video Download: download.py](#2.2).

**Sources:**
- [skills/watch/scripts/watch.py:19-19]()
- [skills/watch/scripts/watch.py:91-91]()
- [CHANGELOG.md:32-33]()

---

### 2.3 Frame Extraction: `frames.py`
This module handles the conversion of video to images. It uses `ffprobe` to determine video duration and then applies the `auto_fps` or `auto_fps_focus` algorithms to select a frame rate that stays within the mode's frame budget while maximizing visual coverage [skills/watch/scripts/watch.py:155-162](). It also performs frame deduplication by comparing 16x16 grayscale thumbnails to ensure the budget is spent on distinct visual content [CHANGELOG.md:9-9]().

For details, see [Frame Extraction: frames.py](#2.3).

**Sources:**
- [skills/watch/scripts/watch.py:20-20]()
- [skills/watch/scripts/watch.py:131-137]()
- [CHANGELOG.md:8-9]()

---

### 2.4 Transcription Pipeline: `transcribe.py` & `whisper.py`
The system employs a two-tier transcription strategy. `transcribe.py` first attempts to parse WebVTT files retrieved during the download phase [skills/watch/scripts/watch.py:100-104](). If no native captions exist and the `--no-whisper` flag is not set, the orchestrator hands off to `whisper.py` [skills/watch/scripts/watch.py:204-207](). This module extracts audio, handles auto-chunking for large files, and sends segments to Groq or OpenAI [CHANGELOG.md:10-10]().

For details, see [Transcription Pipeline: transcribe.py & whisper.py](#2.4).

**Sources:**
- [skills/watch/scripts/watch.py:21-22]()
- [skills/watch/scripts/watch.py:204-218]()
- [CHANGELOG.md:10-10]()

---

### Entity Mapping: Logic to Code

This diagram bridges the conceptual "Pipeline Stages" with the internal function calls and data structures used in the codebase.

```mermaid
graph LR
    subgraph "watch.py (Main Loop)"
        A["main()"] --> B["download()"]
        B --> C["get_metadata()"]
        C --> D["auto_fps() / auto_fps_focus()"]
        D --> E["merge_frames()"]
        E --> F["parse_vtt() / transcribe_video()"]
        F --> G["format_transcript()"]
    end

    subgraph "Data Entities"
        B -.->|"dl dict"| VideoFile["video_path"]
        C -.->|"meta dict"| Duration["duration_seconds"]
        E -.->|"frames list"| JPEG["Path to JPEGs"]
        F -.->|"segments list"| Text["transcript_segments"]
    end
```

**Sources:**
- [skills/watch/scripts/watch.py:91-91]()
- [skills/watch/scripts/watch.py:121-129]()
- [skills/watch/scripts/watch.py:131-131]()
- [skills/watch/scripts/watch.py:156-158]()
- [skills/watch/scripts/watch.py:184-184]()
- [skills/watch/scripts/watch.py:204-210]()

---

